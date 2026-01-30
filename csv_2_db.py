import csv
import psycopg2
from psycopg2.extras import execute_batch

# =====================
# DB CONFIG
# =====================
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "ted_db",
    "user": "ted_user",
    "password": "ted_pass"
}

CSV_FILE = "ted_refs_country3.csv"   # <-- your CSV filename

# =====================
# INSERT QUERY
# =====================
INSERT_QUERY = """
INSERT INTO ted_notice_queue (page, country, notice_url)
VALUES (%s, %s, %s)
ON CONFLICT (notice_url) DO NOTHING;
"""

def load_csv():
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    rows = []

    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append((
                int(row["page"]),
                row["country"].strip(),
                row["notice_url"].strip()
            ))

    if not rows:
        print("⚠️ No rows found in CSV")
        return

    execute_batch(cur, INSERT_QUERY, rows, page_size=100)
    conn.commit()

    print(f"✅ Inserted {cur.rowcount} new records into ted_notice_queue")

    cur.close()
    conn.close()


if __name__ == "__main__":
    load_csv()
