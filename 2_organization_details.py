import pandas as pd
import re

INPUT_CSV = "ted_notice_details7.csv"
OUTPUT_CSV = "ted_contractor_organisations7.csv"

df = pd.read_csv(INPUT_CSV)

# Roles we WANT
CONTRACTOR_ROLES = {
    "tenderer",
    "winner",
    "economic operator",
    "contractor"
}

# Roles we EXPLICITLY SKIP
BLOCKED_ROLES = {
    "buyer",
    "review organisation",
    "review organization",
    "organisation providing additional information",
    "organisation providing additional information about the procurement procedure",
    "mediation organisation",
    "esender"
}

def split_org_blocks(text):
    """
    Split text into ORG-XXXX blocks
    """
    return re.split(r"\n\s*8\.1\.\s*ORG-\d+\s*\n", text)[1:]

def extract_field(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else ""

rows = []

for _, row in df.iterrows():
    notice_text = row["notice_text"]

    org_blocks = split_org_blocks(notice_text)

    for block in org_blocks:
        org_name = extract_field(r"Official name:\s*(.+)", block)
        email = extract_field(r"Email:\s*([^\s]+)", block)
        phone = extract_field(r"Telephone:\s*(.+)", block)
        website = extract_field(r"Internet address:\s*(.+)", block)
        roles_raw = extract_field(r"Roles of this organisation:\s*(.+)", block)

        if not org_name or not roles_raw:
            continue

        roles = {r.strip().lower() for r in re.split(r",|\n", roles_raw)}

        # ❌ Skip buyers / authorities / courts
        if roles & BLOCKED_ROLES:
            continue

        # ✅ Keep only contractor-type orgs
        if not roles & CONTRACTOR_ROLES:
            continue

        rows.append({
            "notice_url": row["notice_url"],
            "country": row["country"],
            "organisation_name": org_name,
            "roles": ", ".join(roles),
            "email": email if email else "NOT_PROVIDED",
            "phone": phone if phone else "NOT_PROVIDED",
            "website": website if website else "NOT_PROVIDED"
        })

out_df = pd.DataFrame(rows).drop_duplicates()
out_df.to_csv(OUTPUT_CSV, index=False)

print(f"✅ Saved {len(out_df)} contractor organisations to {OUTPUT_CSV}")
