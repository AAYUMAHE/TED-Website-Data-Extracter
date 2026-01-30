from playwright.sync_api import sync_playwright
import pandas as pd
import time

BASE_URL = (
    "https://ted.europa.eu/en/search/result?"
    "contract-nature=works&"
    "search-scope=ACTIVE&"
    "scope=ACTIVE&"
    "onlyLatestVersions=false&"
    "sortColumn=publication-number&"
    "sortOrder=DESC&"
    "page={page}"
)
MAX_PAGES = 280
DELAY = 6  # seconds
LAST_PAGES = 160

data = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    for page_no in range(LAST_PAGES  , LAST_PAGES + MAX_PAGES + 1):
        url = BASE_URL.format(page=page_no)
        print(f"Scraping page {page_no}: {url}")

        page.goto(url, timeout=60000)

        # ✅ Wait for table rows, not articles
        page.wait_for_selector("table tbody tr", timeout=60000)

        rows = page.query_selector_all("table tbody tr")
        print(f"  Found {len(rows)} rows")

        for row in rows:
            try:
                # 🔹 Reference link
                link_el = row.query_selector("a")
                ref_link = link_el.get_attribute("href") if link_el else ""

                if ref_link and not ref_link.startswith("http"):
                    ref_link = "https://ted.europa.eu" + ref_link

                # 🔹 Country (usually one of the <td>)
                cells = row.query_selector_all("td")
                country = cells[3].inner_text().strip() if cells else ""

                data.append({
                    "page": page_no,
                    "country": country,
                    "notice_url": ref_link
                })

            except Exception as e:
                print("  Skipped row:", e)

        time.sleep(DELAY)

    browser.close()

df = pd.DataFrame(data)
df.to_csv("ted_refs_country8.csv", index=False)

print(f"\nSaved {len(df)} rows to ted_refs_country.csv")
