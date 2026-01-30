from playwright.sync_api import sync_playwright
import pandas as pd
import time

# Input CSV from previous step
INPUT_CSV = "ted_refs_country7.csv"
OUTPUT_CSV = "ted_notice_details7.csv"

df = pd.read_csv(INPUT_CSV)

results = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    for idx, row in df.iterrows():
        url = row["notice_url"]
        country = row["country"]

        print(f"Scraping notice {idx+1}: {url}")

        try:
            page.goto(url, timeout=60000)

            # ✅ Wait for the real content
            page.wait_for_selector("section#summary", timeout=60000)

            # 🔹 Extract SUMMARY (recommended)
            summary_html = page.locator("section#summary").inner_html()
            summary_text = page.locator("section#summary").inner_text()

            # 🔹 Extract FULL NOTICE (optional but powerful)
            notice_html = ""
            notice_text = ""
            if page.locator("div#notice").count() > 0:
                notice_html = page.locator("div#notice").inner_html()
                notice_text = page.locator("div#notice").inner_text()

            results.append({
                "notice_url": url,
                "country": country,
                "summary_text": summary_text,
                "notice_text": notice_text
            })

            time.sleep(5)  # ⚠️ be gentle

        except Exception as e:
            print(f"Failed: {url} → {e}")

    browser.close()

out_df = pd.DataFrame(results)
out_df.to_csv(OUTPUT_CSV, index=False)

print(f"\nSaved {len(out_df)} notices to {OUTPUT_CSV}")
