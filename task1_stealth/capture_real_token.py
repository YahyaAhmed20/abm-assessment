# task1_stealth/capture_real_token_clean.py
# 🎯 الحل النهائي: جلسة نظيفة مثل الـ Incognito

import asyncio
import os
import random
from playwright.async_api import async_playwright

URL = "https://cd.captchaaiplus.com/turnstile.html"
VIDEO_DIR = "./videos"
os.makedirs(VIDEO_DIR, exist_ok=True)

async def simulate_human(page):
    """محاكاة حركة ماوس بشرية خفيفة"""
    for _ in range(3):
        await page.mouse.move(
            random.randint(400, 1500),
            random.randint(400, 900),
            steps=random.randint(20, 40)
        )
        await asyncio.sleep(random.uniform(0.5, 1.2))

async def extract_token(page):
    """استخراج التوكن من الـ textarea"""
    try:
        # الطريقة 1: من الـ DOM الرئيسي
        token = await page.locator("textarea[name='cf-turnstile-response']").first.input_value(timeout=3000)
        if token and len(token) > 40:
            return token
    except:
        pass
    
    try:
        # الطريقة 2: من داخل iframe
        for frame in page.frames:
            if "challenges.cloudflare.com" in frame.url:
                token = await frame.locator("textarea[name='cf-turnstile-response']").first.input_value(timeout=3000)
                if token and len(token) > 40:
                    return token
    except:
        pass
    
    return None

async def main():
    print("="*70)
    print("🎯 استخراج توكن حقيقي - جلسة نظيفة (مثل Incognito)")
    print("="*70)
    
    async with async_playwright() as p:
        
        # ✅ إطلاق متصفح نظيف تماماً مثل الـ Incognito
        browser = await p.chromium.launch(
            headless=False,  # ظاهر عشان تشوف العلامة الخضراء
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        
        # ✅ إنشاء سياق نظيف: بدون كوكيز، بدون كاش، بدون localStorage
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="en-US",
            timezone_id="UTC",
            # ✅ لا تخزن أي شيء: مثل الـ Incognito
            storage_state=None,  # لا تحمل أي حالة مخزنة
            record_video_dir=VIDEO_DIR,
            record_video_size={"width": 1280, "height": 720}
        )
        
        page = await context.new_page()
        
        # 🎯 الاستماع لرسائل الكونسول (قد تحتوي على التوكن)
        page.on("console", lambda msg: print(f"📝 Console: {msg.text}") if "token" in msg.text.lower() or "03" in msg.text else None)
        
        print("\n[1/4] جاري تحميل الصفحة في جلسة نظيفة...")
        await page.goto(URL, wait_until="networkidle", timeout=45000)
        print("   -> ✓ الصفحة حُمّلت")
        
        print("\n[2/4] جاري محاكاة السلوك البشري...")
        await simulate_human(page)
        await asyncio.sleep(2)
        
        print("\n[3/4] 🟢 راقب الشاشة: انتظر ظهور العلامة الخضراء ✓")
        print("   -> 💡 بمجرد ما تظهر ✓، الكود هيلتقط التوكن تلقائياً")
        
        # انتظار ذكي: نحاول استخراج التوكن كل 2 ثانية لمدة 30 ثانية
        token = None
        for attempt in range(15):  # 15 × 2 ثانية = 30 ثانية
            await asyncio.sleep(2)
            
            # محاولة استخراج التوكن
            token = await extract_token(page)
            if token:
                print(f"\n🎉 ✅ تم العثور على التوكن الحقيقي!")
                print(f"🔑 التوكن:\n{token}\n")
                
                # حفظ التوكن
                with open(f"{VIDEO_DIR}/latest_token.txt", "w") as f:
                    f.write(token)
                print(f"💾 تم الحفظ في: {VIDEO_DIR}/latest_token.txt")
                
                # حفظ لقطة شاشة للتأكيد
                await page.screenshot(path=f"{VIDEO_DIR}/token_captured.png")
                print(f"📸 لقطة شاشة محفوظة: token_captured.png")
                
                await browser.close()
                
                print("\n" + "="*70)
                print("🚀 جاهز لـ Task 2!")
                print("="*70)
                print(f'VALID_TOKEN = "{token}"')
                print("="*70)
                return token
            
            # طباعة حالة للتقدم
            if (attempt + 1) % 5 == 0:
                print(f"   -> ⏳ لا يزال في الانتظار... ({(attempt+1)*2} ثانية)")
        
        # إذا لم نجد التوكن بعد 30 ثانية
        print("\n❌ لم يتم العثور على التوكن بعد 30 ثانية")
        
        # ديباج: طباعة معلومات الصفحة
        try:
            content = await page.content()
            has_success = "success" in content.lower() or "verified" in content.lower()
            has_error = "error" in content.lower() or "failed" in content.lower()
            print(f"   • رسالة نجاح في الصفحة: {has_success}")
            print(f"   • رسالة خطأ في الصفحة: {has_error}")
        except:
            pass
        
        # حفظ للتحليل
        await page.screenshot(path=f"{VIDEO_DIR}/no_token.png")
        with open(f"{VIDEO_DIR}/debug_page.html", "w", encoding="utf-8") as f:
            f.write(await page.content())
        print(f"📁 ملفات الديباج محفوظة في: {VIDEO_DIR}/")
        
        await browser.close()
        return None

if __name__ == "__main__":
    token = asyncio.run(main())
    if not token:
        print("\n⚠️ إذا ظهرت ✓ خضراء يدوياً لكن الكود لم يلتقط التوكن:")
        print("   1. افتح: videos/debug_page.html")
        print("   2. ابحث عن: 03. أو 0x4")
        print("   3. انسخ التوكن يدوياً وضعه في task2.py")