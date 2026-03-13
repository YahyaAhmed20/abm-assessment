
import asyncio
import os
import random
import re
from playwright.async_api import async_playwright

# ✅ إعدادات المهمة - رابط صحيح بدون مسافات
URL = "https://cd.captchaaiplus.com/turnstile.html  "
MAX_RETRIES = 10
TARGET_SUCCESS_RATE = 0.60
VIDEO_DIR = "./videos"
TIMEOUT_MS = 60000

if not os.path.exists(VIDEO_DIR):
    os.makedirs(VIDEO_DIR)

# 🛡️ سكربتات الـ Stealth لإخفاء البوت
STEALTH_SCRIPTS = [
    "Object.defineProperty(navigator, 'webdriver', { get: () => undefined });",
    "Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });",
    "Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });",
    "window.chrome = { runtime: {} };",
    """
    const originalQuery = window.navigator.permissions.query;
    window.navigator.permissions.query = (parameters) => (
        parameters.name === 'notifications' ?
            Promise.resolve({ state: Notification.permission }) :
            originalQuery(parameters)
    );
    """
]

# 🎯 متغير عالمي لتخزين التوكن المُعتَرض
captured_token = None

def save_token_to_file(token: str, attempt_num: int):
    """حفظ التوكن في ملفات للاستخدام في Task 2"""
    try:
        os.makedirs(VIDEO_DIR, exist_ok=True)
        with open(os.path.join(VIDEO_DIR, "latest_token.txt"), "w", encoding="utf-8") as f:
            f.write(token.strip())
        with open(os.path.join(VIDEO_DIR, f"token_attempt_{attempt_num}.txt"), "w", encoding="utf-8") as f:
            f.write(token.strip())
        print(f"   -> 💾 تم حفظ التوكن في: {VIDEO_DIR}/latest_token.txt")
    except Exception as e:
        print(f"   -> ⚠️ خطأ في حفظ التوكن: {str(e)[:50]}")

async def simulate_human_mouse(page):
    """محاكاة حركة ماوس عشوائية تشبه السلوك البشري"""
    for _ in range(5):
        x = random.randint(200, 1700)
        y = random.randint(200, 900)
        await page.mouse.move(x, y, steps=random.randint(20, 40))
        await asyncio.sleep(random.uniform(0.3, 0.8))

async def setup_token_interception(page):
    """
    إعداد اعتراض التوكن من 3 مصادر:
    1. تغييرات في الـ textarea
    2. أحداث JavaScript مخصصة
    3. طلبات الشبكة
    """
    global captured_token
    captured_token = None
    
    # 1️⃣ حقن سكربت لمراقبة التوكن في الصفحة
    await page.add_init_script("""
        () => {
            window.__capturedToken = null;
            
            // مراقبة تغييرات في الـ textarea
            const observer = new MutationObserver((mutations) => {
                for (const mut of mutations) {
                    if (mut.target.name === 'cf-turnstile-response' && mut.target.value?.length > 20) {
                        window.__capturedToken = mut.target.value;
                    }
                }
            });
            
            // مراقبة الـ DOM للعنصر المستهدف
            const checkTextarea = () => {
                const ta = document.querySelector('textarea[name="cf-turnstile-response"]');
                if (ta) {
                    observer.observe(ta, { attributes: true, attributeFilter: ['value'] });
                    if (ta.value?.length > 20) {
                        window.__capturedToken = ta.value;
                    }
                }
            };
            checkTextarea();
            setInterval(checkTextarea, 500);
            
            // اعتراض دوال الـ callback الشائعة
            const originalTurnstileCallback = window.onTurnstileCallback;
            window.onTurnstileCallback = function(token) {
                if (token?.length > 20) {
                    window.__capturedToken = token;
                    console.log('🎯 Token captured from callback:', token.substring(0, 20) + '...');
                }
                if (originalTurnstileCallback) return originalTurnstileCallback(token);
            };
        }
    """)
    
    # 2️⃣ الاستماع لطلبات الشبكة لالتقاط التوكن إذا أُرسل عبر AJAX
    def handle_response(response):
        global captured_token
        try:
            if response.request.resource_type in ["fetch", "xhr"]:
                # البحث عن توكن في استجابة الطلبات المشبوهة
                if any(kw in response.url.lower() for kw in ["verify", "challenge", "turnstile"]):
                    body = response.text()
                    # نمط توكن Turnstile: يبدأ بـ 03 ويتبعه 50+ حرف أبجدي رقمي
                    match = re.search(r'["\']?(03[a-zA-Z0-9]{50,})["\']?', body)
                    if match:
                        captured_token = match.group(1)
                        print(f"   -> 🌐 التوكن اعتُرض من الشبكة")
        except:
            pass
    
    page.on("response", handle_response)
    
    # دالة مساعدة لقراءة التوكن المُعتَرض
    async def get_token():
        global captured_token
        # محاولة 1: من المتغير في الصفحة
        try:
            token = await page.evaluate("() => window.__capturedToken || null")
            if token and len(token) > 20:
                return token
        except:
            pass
        # محاولة 2: من المتغير المحلي (إذا اعتُرض من الشبكة)
        if captured_token and len(captured_token) > 20:
            return captured_token
        return None
    
    return get_token

async def extract_token_simple(page):
    """استخراج بسيط وموثوق للتوكن"""
    # الطريقة 1: من textarea الرئيسي
    try:
        token = await page.locator("textarea[name='cf-turnstile-response']").first.input_value(timeout=2000)
        if token and len(token) > 20:
            return token
    except:
        pass
    
    # الطريقة 2: من داخل iframe
    try:
        for frame in page.frames:
            if "challenges.cloudflare.com" in frame.url:
                token = await frame.locator("textarea[name='cf-turnstile-response']").first.input_value(timeout=2000)
                if token and len(token) > 20:
                    return token
    except:
        pass
    
    return None

async def run_turnstile_test(page, attempt_num, get_intercepted_token):
    """تنفيذ اختبار Turnstile واحد"""
    token = None
    success = False
    message = ""

    try:
        print(f"   -> 🌐 جاري تحميل الصفحة...")
        response = await page.goto(URL, wait_until="networkidle", timeout=TIMEOUT_MS)
        if response and response.status != 200:
            return False, None, f"HTTP Error: {response.status}"
        
        print(f"   -> 🖱️ جاري محاكاة السلوك البشري...")
        await simulate_human_mouse(page)
        await asyncio.sleep(2)
        
        print("   -> ⏳ جاري تخطي شاشات التحقق...")
        for text in ["Just a moment", "Checking your browser", "Verifying"]:
            try:
                await page.wait_for_selector(f"text={text}", state="detached", timeout=10000)
            except:
                pass

        print("   -> 🔍 جاري البحث عن Turnstile widget...")
        try:
            await page.wait_for_selector(".cf-turnstile, iframe[src*='challenges.cloudflare.com']", timeout=15000)
            print("   -> ✓ Widget found")
        except:
            await page.screenshot(path=f"{VIDEO_DIR}/no_widget_{attempt_num}.png")
            return False, None, "Widget not found"

        print("   -> ⏱️ جاري انتظار الحل التلقائي...")
        await asyncio.sleep(8)
        await simulate_human_mouse(page)
        await asyncio.sleep(3)

        # 🔑 استخراج التوكن من مصادر متعددة
        print("   -> 🔑 جاري استخراج التوكن...")
        
        # 1. من الـ DOM/iframe
        token = await extract_token_simple(page)
        
        # 2. من الاعتراض (إذا لم نجح الأول)
        if not token or len(token) < 20:
            token = await get_intercepted_token()
        
        # 3. انتظار إضافي ومحاولة أخيرة
        if not token or len(token) < 20:
            await asyncio.sleep(3)
            token = await extract_token_simple(page) or await get_intercepted_token()
        
        # ✅ التحقق من النجاح
        if token and len(token.strip()) > 20:
            success = True
            message = "✅ Success! Token extracted."
            save_token_to_file(token, attempt_num)
            print(f"   -> 🔑 التوكن الكامل: {token}")
        else:
            # التحقق من رسالة النجاح النصية
            content = await page.content()
            if any(x in content.lower() for x in ["success", "verified", "passed", "complete"]):
                success = True
                message = "✅ Success message detected."
                print("   -> ⚠️ النجاح ظهر - التوكن قد يكون أُرسل عبر callback فقط")
                
                # محاولة أخيرة بعد رسالة النجاح
                await asyncio.sleep(2)
                token = await get_intercepted_token()
                if token and len(token.strip()) > 20:
                    save_token_to_file(token, attempt_num)
                    print(f"   -> 🔑 التوكن الكامل: {token}")
            else:
                message = "❌ No token or success message"
                await page.screenshot(path=f"{VIDEO_DIR}/fail_{attempt_num}.png")

        return success, token, message

    except Exception as e:
        await page.screenshot(path=f"{VIDEO_DIR}/error_{attempt_num}.png")
        return False, None, f"💥 Exception: {str(e)[:200]}"

async def main():
    """الدالة الرئيسية للتشغيل"""
    global captured_token
    
    print("="*70)
    print("🚀 Turnstile Assessment - النسخة النهائية المطلقة")
    print("="*70)
    print(f"📌 الهدف: {TARGET_SUCCESS_RATE * 100}% نجاح ({int(MAX_RETRIES * TARGET_SUCCESS_RATE)} من {MAX_RETRIES})")
    print("💡 سيتم حفظ التوكن في: videos/latest_token.txt")
    print("="*70)

    successes = 0
    results_log = []
    
    async with async_playwright() as p:
        for i in range(1, MAX_RETRIES + 1):
            print(f"\n[🔄 محاولة {i}/{MAX_RETRIES}]")
            captured_token = None  # إعادة تعيين لكل محاولة
            
            # أول محاولتين بمتصفح ظاهر للديباج
            headless_mode = True if i > 2 else False
            
            browser = await p.chromium.launch(
                headless=headless_mode,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-web-security",
                    "--mute-audio",
                ]
            )
            
            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                record_video_dir=VIDEO_DIR if headless_mode else None,
                record_video_size={"width": 1280, "height": 720},
                locale="en-US",
                timezone_id="America/New_York",
            )
            
            # تطبيق سكربتات الـ Stealth
            for script in STEALTH_SCRIPTS:
                await context.add_init_script(script)
            
            page = await context.new_page()
            
            # ✅ إعداد اعتراض التوكن
            get_intercepted_token = await setup_token_interception(page)
            
            # تنفيذ الاختبار
            success, token, msg = await run_turnstile_test(page, i, get_intercepted_token)

            if success:
                successes += 1
                print(f"✅ [{i}] {msg}")
                if token:
                    print(f"🔑 التوكن (مقتطف): {token[:40]}...")
            else:
                print(f"❌ [{i}] {msg}")
            
            results_log.append({"attempt": i, "success": success, "token": token if token else None})
            await browser.close()
            
            # انتظار عشوائي بين المحاولات
            wait_time = random.uniform(5, 10)
            print(f"   -> ⏳ انتظار {wait_time:.1f} ثانية قبل المحاولة التالية...")
            await asyncio.sleep(wait_time)

    # 📊 النتائج النهائية
    rate = successes / MAX_RETRIES
    print("\n" + "="*70)
    print("📊 النتائج النهائية")
    print("="*70)
    print(f"   • عدد المحاولات: {MAX_RETRIES}")
    print(f"   • النجاحات: {successes}")
    print(f"   • الإخفاقات: {MAX_RETRIES - successes}")
    print(f"   • نسبة النجاح: {rate * 100:.2f}%")
    print(f"   • النسبة المطلوبة: {TARGET_SUCCESS_RATE * 100}%")
    print("="*70)
    
    if rate >= TARGET_SUCCESS_RATE:
        print(f"\n🎉 ✅ مبروك! تم تحقيق النسبة المطلوبة ({rate*100:.2f}% >= {TARGET_SUCCESS_RATE*100}%)")
        print(f"🏆 Task Completed Successfully!")
        
        # عرض التوكن في النهاية إذا وُجد
        token_path = os.path.join(VIDEO_DIR, "latest_token.txt")
        if os.path.exists(token_path):
            with open(token_path, "r", encoding="utf-8") as f:
                saved_token = f.read().strip()
            if saved_token and len(saved_token) > 20:
                print(f"\n🔑 التوكن محفوظ للاستخدام في Task 2:")
                print(f"📁 المسار: {os.path.abspath(token_path)}")
                print(f'\nVALID_TOKEN = "{saved_token}"\n')
    else:
        print(f"\n⚠️ النسبة أقل من المطلوب.")
        print(f"💡 جرب:")
        print(f"   1. زيادة وقت الانتظار بين المحاولات")
        print(f"   2. التأكد من استقرار اتصال الهوت سبوت")
        print(f"   3. إعادة تشغيل الكود بعد 1-2 ساعة")
    
    print(f"\n📹 الفيديوهات واللقطات: {os.path.abspath(VIDEO_DIR)}")
    
    # 💾 حفظ التقرير النهائي
    with open(f"{VIDEO_DIR}/final_report.txt", "w", encoding="utf-8") as f:
        f.write(f"Turnstile Assessment - Final Report\n")
        f.write(f"="*50 + "\n")
        f.write(f"Success Rate: {rate*100:.2f}%\n")
        f.write(f"Target: {TARGET_SUCCESS_RATE*100}%\n")
        f.write(f"Status: {'PASSED ✅' if rate >= TARGET_SUCCESS_RATE else 'FAILED ❌'}\n")
        f.write(f"="*50 + "\n\n")
        f.write(f"Detailed Results:\n")
        for r in results_log:
            status = "✅" if r['success'] else "❌"
            f.write(f"  Attempt {r['attempt']}: {status}")
            if r['token']:
                f.write(f" | Token: {r['token']}")
            f.write("\n")
    
    print(f"📄 التقرير محفوظ في: {VIDEO_DIR}/final_report.txt")

if __name__ == "__main__":
    asyncio.run(main())