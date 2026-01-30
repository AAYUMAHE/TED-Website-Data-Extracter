import pandas as pd
import re

INPUT_CSV = "ted_notice_details6.csv"
OUTPUT_CSV = "ted_notice_structured6.csv"

df = pd.read_csv(INPUT_CSV)

def extract_email(text):
    emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return emails[0] if emails else ""

def extract_websites(text):
    urls = re.findall(r"https?://[^\s,]+", text)
    return ", ".join(set(urls))

def extract_estimated_value(text):
    match = re.search(
        r"Estimated value excluding VAT:\s*([\d\s.,]+)\s*([A-Z]{3})",
        text
    )
    if match:
        value = match.group(1).replace(" ", "").replace(",", ".")
        currency = match.group(2)
        return value, currency
    return "", ""

def extract_duration(text):
    match = re.search(r"Duration:\s*([\d]+)\s*(Years|Months)", text)
    if match:
        return f"{match.group(1)} {match.group(2)}"
    return ""

def extract_start_date(text):
    match = re.search(r"Start date:\s*([\d/]+)", text)
    return match.group(1) if match else ""

def extract_cpv(text):
    match = re.search(r"Main classification\s*\(cpv\):\s*(\d+)", text)
    return match.group(1) if match else ""

def extract_buyer(text):
    match = re.search(r"Buyer:\s*(.+)", text)
    return match.group(1).strip() if match else ""

structured_rows = []

for _, row in df.iterrows():
    text = row["summary_text"]

    value, currency = extract_estimated_value(text)

    structured_rows.append({
        "notice_url": row["notice_url"],
        "country": row["country"],
        "buyer_name": extract_buyer(text),
        "email": extract_email(text),
        "website": extract_websites(text),
        "estimated_value": value,
        "currency": currency,
        "duration": extract_duration(text),
        "start_date": extract_start_date(text),
        "main_cpv": extract_cpv(text)
    })

out_df = pd.DataFrame(structured_rows)
out_df.to_csv(OUTPUT_CSV, index=False)

print(f"Structured data saved to {OUTPUT_CSV}")
