import pandas as pd
import time
from deep_translator import GoogleTranslator

INPUT_CSV = "ted_notice_structured2.csv"
OUTPUT_CSV = "ted_notice_structured_en.csv"

# Load CSV
df = pd.read_csv(INPUT_CSV)

translator = GoogleTranslator(source="auto", target="en")

def should_translate(value: str) -> bool:
    """
    Decide whether a cell should be translated
    """
    if not isinstance(value, str):
        return False

    value = value.strip()

    if value == "":
        return False

    # Skip emails
    if "@" in value and "." in value:
        return False

    # Skip URLs
    if value.startswith("http"):
        return False

    # Skip pure numbers / currency-like
    if value.replace(".", "").replace(",", "").isdigit():
        return False

    return True

def translate_safe(text):
    try:
        return translator.translate(text)
    except Exception as e:
        print("Translation failed, keeping original:", e)
        return text


# Columns to translate (auto-detect text columns)
TEXT_COLUMNS = [
    col for col in df.columns
    if df[col].dtype == "object"
]

print("Text columns detected:", TEXT_COLUMNS)

for col in TEXT_COLUMNS:
    print(f"\nTranslating column: {col}")

    translated_values = []

    for idx, val in enumerate(df[col]):
        if should_translate(val):
            translated = translate_safe(val)
            translated_values.append(translated)
            time.sleep(0.3)  # ⚠️ rate limit protection
        else:
            translated_values.append(val)

    df[col] = translated_values

# Save translated CSV
df.to_csv(OUTPUT_CSV, index=False)

print(f"\n✅ Translated CSV saved as: {OUTPUT_CSV}")
