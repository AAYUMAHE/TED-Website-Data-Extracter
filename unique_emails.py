input_file = "full_emails.txt"
output_file = "new.txt"

with open(input_file, "r", encoding="utf-8") as f:
    emails = {line.strip().lower() for line in f if line.strip()}

sorted_emails = sorted(emails)

with open(output_file, "w", encoding="utf-8") as f:
    for email in sorted_emails:
        f.write(email + "\n")

print(f"✅ {len(sorted_emails)} unique emails saved to {output_file}")
