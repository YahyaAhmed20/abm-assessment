# task3_scraping/task3_fixed.py
# 🎯 Task 3: DOM Scraping - النسخة المصححة (بدون أخطاء)
# ✅ كل الدوال تُستدعى بشكل صحيح + معالجة بسيطة للأرقام

import asyncio
import os
import json
import base64
import re
from playwright.async_api import async_playwright

# ✅ رابط نظيف بدون مسافات زائدة
TARGET_URL = "https://egypt.blsspainglobal.com/Global/CaptchaPublic/GenerateCaptcha?data=4CDiA9odF2%2b%2bsWCkAU8htqZkgDyUa5SR6waINtJfg1ThGb6rPIIpxNjefP9UkAaSp%2fGsNNuJJi5Zt1nbVACkDRusgqfb418%2bScFkcoa1F0I%3d"
OUTPUT_DIR = "./output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

async def extract_required_numbers(page) -> list[str]:
    """استخراج الأرقام المطلوبة من النصوص"""
    content = await page.content()
    numbers = re.findall(r'number\s+(\d+)', content)
    return list(set(numbers))

async def detect_boxes_via_js(page) -> list[dict]:
    """اكتشاف المربعات باستخدام JavaScript"""
    boxes = await page.evaluate("""
        () => {
            const boxes = [];
            const seen = new Set();
            const allElements = document.querySelectorAll('*');
            
            for (const el of allElements) {
                const rect = el.getBoundingClientRect();
                const style = window.getComputedStyle(el);
                
                if (rect.width < 50 || rect.height < 50) continue;
                if (rect.width > 400 || rect.height > 400) continue;
                if (style.display === 'none' || style.visibility === 'hidden') continue;
                if (parseFloat(style.opacity) === 0) continue;
                
                const key = `${Math.round(rect.left)}-${Math.round(rect.top)}-${Math.round(rect.width)}-${Math.round(rect.height)}`;
                if (seen.has(key)) continue;
                seen.add(key);
                
                const isInteractive = 
                    el.onclick !== null ||
                    style.cursor === 'pointer' ||
                    el.getAttribute('role') === 'button' ||
                    el.getAttribute('tabindex') !== null ||
                    style.border.includes('solid') ||
                    el.classList.toString().includes('box') ||
                    el.classList.toString().includes('captcha') ||
                    el.classList.toString().includes('image') ||
                    el.classList.toString().includes('tile') ||
                    el.classList.toString().includes('grid');
                
                if (!isInteractive) continue;
                
                boxes.push({
                    x: Math.round(rect.left),
                    y: Math.round(rect.top),
                    width: Math.round(rect.width),
                    height: Math.round(rect.height),
                    id: el.id || '',
                    className: el.className || '',
                    tagName: el.tagName.toLowerCase(),
                    hasClick: el.onclick !== null || style.cursor === 'pointer',
                    innerText: (el.innerText || '').substring(0, 50)
                });
            }
            
            // تقسيم Canvas إلى شبكة
            const canvases = document.querySelectorAll('canvas');
            for (const canvas of canvases) {
                const rect = canvas.getBoundingClientRect();
                if (rect.width > 100 && rect.height > 100) {
                    const cols = 4;
                    const rows = Math.ceil((rect.height / rect.width) * cols);
                    const cellW = rect.width / cols;
                    const cellH = rect.height / rows;
                    
                    for (let r = 0; r < rows; r++) {
                        for (let c = 0; c < cols; c++) {
                            boxes.push({
                                x: Math.round(rect.left + c * cellW),
                                y: Math.round(rect.top + r * cellH),
                                width: Math.round(cellW),
                                height: Math.round(cellH),
                                id: '',
                                className: 'canvas-cell',
                                tagName: 'canvas-cell',
                                hasClick: true,
                                innerText: '',
                                canvas: true
                            });
                        }
                    }
                }
            }
            
            boxes.sort((a, b) => a.y - b.y || a.x - b.x);
            return boxes;
        }
    """)
    return boxes

async def screenshot_region_to_base64(page, region: dict, index: int) -> str | None:
    """أخذ لقطة لمنطقة وتحويلها لـ base64"""
    try:
        screenshot = await page.screenshot(
            type="png",
            clip={
                "x": region["x"],
                "y": region["y"],
                "width": region["width"],
                "height": region["height"]
            },
            timeout=15000
        )
        if screenshot:
            b64 = base64.b64encode(screenshot).decode('utf-8')
            return f"data:image/png;base64,{b64}"
    except Exception as e:
        print(f"   -> ⚠️ فشل لقطة #{index}: {str(e)[:50]}")
    return None

# ✅ دالة عادية (ليست async) لأنها لا تحتاج لـ await
def element_contains_number(region: dict, required_numbers: list[str]) -> bool:
    """التحقق مما إذا كانت المنطقة تحتوي على رقم مطلوب"""
    text = region.get("innerText", "") or ""
    for num in required_numbers:
        if num in text:
            return True
    return False

async def run_task3_fixed():
    """الدالة الرئيسية - نسخة مصححة"""
    print("="*70)
    print("🎯 Task 3: DOM Scraping - النسخة المصححة")
    print("="*70)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 2560, "height": 1600},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            locale="en-US",
            timezone_id="UTC"
        )
        page = await context.new_page()
        
        # 1️⃣ تحميل الصفحة
        print("\n[1/6] جاري تحميل الصفحة...")
        await page.goto(TARGET_URL, wait_until="networkidle", timeout=60000)
        await asyncio.sleep(5)
        print("   -> ✓ حُمّلت")
        
        # 2️⃣ التمرير
        print("\n[2/6] جاري التمرير...")
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(2)
        await page.evaluate("window.scrollTo(0, 0)")
        await asyncio.sleep(1)
        print("   -> ✓ تم التمرير")
        
        # 3️⃣ استخراج الأرقام
        print("\n[3/6] جاري استخراج الأرقام المطلوبة...")
        required_numbers = await extract_required_numbers(page)
        print(f"   -> 🔢 الأرقام المطلوبة ({len(required_numbers)}): {required_numbers[:10]}...")
        
        # 4️⃣ اكتشاف المربعات
        print("\n[4/6] جاري اكتشاف المربعات...")
        regions = await detect_boxes_via_js(page)
        print(f"   -> 📦 اكتشف {len(regions)} منطقة")
        
        # فلترة التكرار
        filtered_regions = []
        for region in regions:
            is_dup = False
            for ex in filtered_regions:
                if (abs(region["x"] - ex["x"]) < 10 and 
                    abs(region["y"] - ex["y"]) < 10 and
                    abs(region["width"] - ex["width"]) < 20 and
                    abs(region["height"] - ex["height"]) < 20):
                    is_dup = True
                    break
            if not is_dup:
                filtered_regions.append(region)
        print(f"   -> ✓ بعد الفلترة: {len(filtered_regions)} منطقة")
        
        # 5️⃣ أخذ لقطات وتحويل لـ base64
        print("\n[5/6] جاري أخذ لقطات وتحويلها لـ base64...")
        all_images = []
        visible_images = []
        
        for i, region in enumerate(filtered_regions[:200]):
            try:
                b64 = await screenshot_region_to_base64(page, region, i)
                if not b64:
                    continue
                
                # ✅ التصحيح: استدعاء الدالة العادية بدون await
                is_visible = element_contains_number(region, required_numbers)
                
                img_data = {
                    "index": i,
                    "position": {"x": region["x"], "y": region["y"]},
                    "size": {"width": region["width"], "height": region["height"]},
                    "type": region.get("tagName", "unknown"),
                    "visible": is_visible,
                    "base64": b64,
                    "base64_preview": b64[:100] + "..."
                }
                
                all_images.append(img_data)
                if is_visible:
                    visible_images.append(img_data)
                    if len(visible_images) <= 9:
                        print(f"   -> 👁️ مرئية #{len(visible_images)}")
                        
            except Exception as e:
                print(f"   -> ❌ خطأ في منطقة #{i}: {str(e)[:60]}")
                continue
        
        print(f"   -> ✅ عولج {len(all_images)} منطقة")
        print(f"   -> 👁️ مرئية: {len(visible_images)}")
        
        # 6️⃣ استخراج النصوص
        print("\n[6/6] جاري استخراج النصوص...")
        text_instructions = []
        seen_texts = set()
        content = await page.content()
        
        for match in re.finditer(r'Please select all boxes with number \d+', content):
            text = match.group(0).strip()
            if text not in seen_texts:
                text_instructions.append({"text": text, "visible": True})
                seen_texts.add(text)
        print(f"   -> 📝 وجد {len(text_instructions)} نص")
        
        # 💾 حفظ النتائج
        print("\n💾 جاري الحفظ...")
        
        # تنظيف البيانات قبل الحفظ (إزالة أي كائنات غير قابلة للـ JSON)
        def clean_for_json(obj):
            if isinstance(obj, dict):
                return {k: clean_for_json(v) for k, v in obj.items() if not callable(v)}
            elif isinstance(obj, list):
                return [clean_for_json(i) for i in obj]
            elif isinstance(obj, (str, int, float, bool, type(None))):
                return obj
            else:
                return str(obj)
        
        clean_images = clean_for_json(all_images)
        clean_visible = clean_for_json(visible_images[:9])
        
        with open(f"{OUTPUT_DIR}/allimages.json", "w", encoding="utf-8") as f:
            json.dump({
                "count": len(clean_images),
                "url": TARGET_URL,
                "method": "js_grid_detection",
                "images": clean_images
            }, f, indent=2, ensure_ascii=False)
        print(f"   -> 💾 {len(clean_images)} صورة → allimages.json")
        
        with open(f"{OUTPUT_DIR}/visible_images_only.json", "w", encoding="utf-8") as f:
            json.dump({
                "count": len(clean_visible),
                "url": TARGET_URL,
                "method": "required_number_filter",
                "images": clean_visible
            }, f, indent=2, ensure_ascii=False)
        print(f"   -> 💾 {len(clean_visible)} صورة مرئية → visible_images_only.json")
        
        with open(f"{OUTPUT_DIR}/visible_texts.json", "w", encoding="utf-8") as f:
            json.dump({
                "count": len(text_instructions),
                "texts": text_instructions
            }, f, indent=2, ensure_ascii=False)
        print(f"   -> 💾 {len(text_instructions)} نص → visible_texts.json")
        
        with open(f"{OUTPUT_DIR}/visible_texts.txt", "w", encoding="utf-8") as f:
            f.write(f"Task 3 - Visible Text Instructions\nURL: {TARGET_URL}\n{'='*70}\n\n")
            for i, t in enumerate(text_instructions, 1):
                f.write(f"[{i}] {t['text']}\n{'-'*50}\n")
        print(f"   -> 📄 نسخة نصية → visible_texts.txt")
        
        await page.screenshot(path=f"{OUTPUT_DIR}/full_page_debug.png")
        await browser.close()
    
    # 📊 الملخص
    print("\n" + "="*70)
    print("📊 النتائج النهائية")
    print("="*70)
    print(f"   • إجمالي الصور: {len(all_images)}")
    print(f"   • الصور المرئية: {len(visible_images)}")
    print(f"   • النصوص: {len(text_instructions)}")
    
    print("\n✅ متطلبات المهمة:")
    print(f"   {'✅' if len(all_images) >= 100 else '⚠️'} 100+ صور: {len(all_images)}")
    print(f"   {'✅' if len(visible_images) >= 9 else '⚠️'} 9 صور مرئية: {min(9, len(visible_images))}")
    print(f"   {'✅' if len(text_instructions) > 0 else '❌'} نصوص مرئية: {len(text_instructions)}")
    
    print(f"\n📁 الملفات: {os.path.abspath(OUTPUT_DIR)}/")
    print("="*70)
    
    return len(all_images) >= 100 and len(visible_images) >= 9

if __name__ == "__main__":
    success = asyncio.run(run_task3_fixed())
    exit(0 if success else 1)