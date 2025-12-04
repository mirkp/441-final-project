import requests
import time
import re
from datetime import datetime

BASE_URL = "https://api.stackexchange.com/2.3/answers"
OUTPUT_FILE = "human_python_samples.txt"

# Jan 1, 2021 Unix timestamp
CUTOFF_DATE = int(datetime(2021, 1, 1).timestamp())

PARAMS = {
    "order": "desc",
    "sort": "activity",
    "site": "stackoverflow",
    "filter": "withbody",
    "pagesize": 100
}

def extract_code_blocks(html):
    """Extract <code> blocks from StackOverflow HTML"""
    code_blocks = re.findall(r"<code>(.*?)</code>", html, re.DOTALL)
    clean_blocks = [re.sub(r"&lt;|&gt;|&amp;", "", block) for block in code_blocks]
    return clean_blocks

def is_valid_sample(code):
    """Ensure Python-looking code and 10+ lines"""
    lines = code.strip().split("\n")
    return len(lines) >= 10

def collect_samples(target_count=500):
    samples = []
    page = 1

    while len(samples) < target_count:
        print(f"Fetching page {page}...")
        PARAMS["page"] = page

        response = requests.get(BASE_URL, params=PARAMS)
        data = response.json()

        if "items" not in data:
            break

        for item in data["items"]:
            if item.get("last_activity_date", 0) >= CUTOFF_DATE:
                continue  # Skip anything after 2021

            if "python" not in item.get("tags", []) and "body" not in item:
                continue

            code_blocks = extract_code_blocks(item["body"])

            for code in code_blocks:
                if is_valid_sample(code):
                    samples.append(code)
                    print(f"Collected {len(samples)}/{target_count}")

                    if len(samples) >= target_count:
                        break

        if not data.get("has_more", False):
            break

        page += 1
        time.sleep(1.5)  # Prevent rate limiting

    return samples

def save_samples(samples):
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for i, sample in enumerate(samples):
            f.write(f"### SAMPLE {i+1} ###\n")
            f.write(sample)
            f.write("\n\n")

if __name__ == "__main__":
    print("Collecting human-generated Python samples from Stack Overflow...")
    data = collect_samples(target_count=500)
    save_samples(data)
    print(f"✅ Done! Saved {len(data)} samples to {OUTPUT_FILE}")
