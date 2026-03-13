# Task 3 – DOM Scraping Prompt

## Objective
Design a Python automation script using Playwright that extracts images and visible instructions from a CAPTCHA-style webpage.

## Requirements
The script must perform the following steps:

1. Open the provided CAPTCHA page.
2. Identify all image-like elements rendered on the page.
3. Convert each detected image into a Base64 encoded format.
4. Save all detected images into a JSON file named:
   - `allimages.json`

5. Detect the images that are **visible to a human user** (the tiles relevant to the CAPTCHA challenge).
6. Save only those visible images into:
   - `visible_images_only.json`

7. Extract the **visible instruction texts** presented to the user.
8. Save these instructions into:
   - `visible_texts.json`
   - `visible_texts.txt`

## Implementation Approach

Due to the nature of the CAPTCHA system (Cloudflare Turnstile + Canvas rendering), traditional DOM scraping is limited.

The implemented approach includes:

- Playwright automation with Python
- JavaScript DOM inspection via `page.evaluate`
- Canvas region detection using grid approximation
- Screenshot clipping to capture individual regions
- Conversion of screenshots to Base64
- Structured JSON output

## Technologies Used

- Python
- Playwright
- AsyncIO
- Base64 Encoding
- Regex Text Extraction
- JSON Data Serialization

## Notes

Modern CAPTCHA systems often render visual elements inside a `<canvas>` element instead of standard DOM nodes.  
This means that images may not exist as `<img>` elements and cannot be scraped using typical DOM selectors.

To handle this, the script approximates tile regions and captures screenshots programmatically.