import csv
import re

INPUT_CSV = "ted_contractor_organisations7.csv"      # your original CSV file
OUTPUT_FILE = "emails7.txt"  # output file with only emails

# simple email validation regex
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

emails = set()  # use set to avoid duplicates

with open(INPUT_CSV, newline="", encoding="utf-8") as csvfile:
    reader = csv.DictReader(csvfile)

    for row in reader:
        email = row.get("email", "").strip().lower()

        if email and EMAIL_REGEX.match(email):
            emails.add(email)

# write emails to file
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    for email in sorted(emails):
        f.write(email + "\n")

print(f"✅ Extracted {len(emails)} emails into {OUTPUT_FILE}")
