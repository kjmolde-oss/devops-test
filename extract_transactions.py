#!/usr/bin/env python3
import json
import re
import os

# ------------------------------
# Configuration
# ------------------------------
DATA_ROOT = "/data"
OUTPUT_ROOT = "/data"
PROCESSED_FILE = os.path.join(OUTPUT_ROOT, ".processed_folders.txt")  # tracks already processed folders

required_keys = {
    "isReceiving", "accountNumber", "senderAccountNumber",
    "senderAccountName", "referenceNumber", "status",
    "amount", "type", "referenceLabel", "date"
}
json_pattern = re.compile(r'\{.*?\}', re.DOTALL)

# ------------------------------
# Helpers
# ------------------------------
def get_all_folders():
    return sorted([f for f in os.listdir(DATA_ROOT) if os.path.isdir(os.path.join(DATA_ROOT, f))])

def get_processed_folders():
    if not os.path.exists(PROCESSED_FILE):
        return set()
    with open(PROCESSED_FILE, "r") as f:
        return set(line.strip() for line in f)

def mark_folder_processed(folder_name):
    with open(PROCESSED_FILE, "a") as f:
        f.write(folder_name + "\n")

def clean_and_parse(raw_obj: str):
    """Convert log-style dict to JSON object safely."""
    try:
        cleaned = raw_obj.replace("'", '"')  # single → double quotes
        obj = json.loads(cleaned)
        return obj
    except Exception:
        return None

def extract_folder_transactions(folder_name):
    folder_path = os.path.join(DATA_ROOT, folder_name)
    output_file = os.path.join(OUTPUT_ROOT, f"filtered_transactions-{folder_name}.ndjson")
    count = 0
    print(f"🚀 Processing folder: {folder_path}")

    with open(output_file, "w", encoding="utf-8") as out:
        for root, _, files in os.walk(folder_path):
            for file in files:
                if file.endswith(".log") or ".log." in file:
                    full_path = os.path.join(root, file)
                    print(f"📂 Reading: {full_path}")
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        for content in f:
                            for match in json_pattern.finditer(content):
                                obj = clean_and_parse(match.group())
                                if not obj:
                                    continue

                                if required_keys.issubset(obj.keys()):
                                    # keep signature if exists
                                    if "signature" not in obj:
                                        obj["signature"] = None
                                    out.write(json.dumps(obj, ensure_ascii=False) + "\n")
                                    count += 1

    print(f"✅ Done! Extracted {count} transactions from {folder_name}")
    print(f"💾 Saved to: {output_file}")
    return output_file

# ------------------------------
# Main
# ------------------------------
def main():
    all_folders = get_all_folders()
    processed_folders = get_processed_folders()

    new_folders = [f for f in all_folders if f not in processed_folders]
    if not new_folders:
        print("ℹ️ No new folders to process.")
        return

    for folder in new_folders:
        ndjson_file = extract_folder_transactions(folder)
        mark_folder_processed(folder)
        print(f"📄 NDJSON ready for workflow: {ndjson_file}")

if __name__ == "__main__":
    main()
