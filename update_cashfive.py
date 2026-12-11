import os
import re
import requests
from bs4 import BeautifulSoup

CSV_FILE = "cashfive.csv"

def fetch_latest_draws():
    urls = [
        "https://www.texaslottery.com/export/sites/lottery/Games/Cash_Five/index.html",
        "https://www.texaslottery.com/export/sites/lottery/Games/Cash_Five/Winning_Numbers/index.html",
        "https://www.texaslottery.com/export/sites/lottery/Games/Cash_Five/Winning_Numbers/2026.html"
    ]
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    new_entries = []
    for url in urls:
        try:
            print(f"Fetching {url}...")
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            rows = soup.find_all("tr")
            print(f"Found {len(rows)} table rows on {url}")

            for row in rows:
                cols = row.find_all(['td', 'th'])
                if len(cols) < 2:
                    continue

                row_text = row.get_text()
                date_match = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', row_text)
                if not date_match:
                    continue

                m, d, y = int(date_match.group(1)), int(date_match.group(2)), int(date_match.group(3))
                print(f"Parsed Date: {m}/{d}/{y} from row: {row_text.strip().replace(chr(10), ' | ')}")

                numbers = []
                for col in cols[1:]:
                    found = re.findall(r'\b([1-9]|[1-2][0-9]|3[0-5])\b', col.get_text())
                    for f in found:
                        val = int(f)
                        if val <= 35 and val != m and val != d and val != y and val != (y % 100):
                            numbers.append(val)

                if len(numbers) >= 5:
                    nums = numbers[:5]
                    print(f"--> Extracted numbers for {m}/{d}/{y}: {nums}")
                    new_entries.append(((y, m, d), f"Cash Five,{m},{d},{y}," + ",".join(str(n) for n in nums)))
        except Exception as e:
            print(f"Error fetching {url}: {e}")

    return new_entries

def main():
    fetched = fetch_latest_draws()
    print(f"Total fetched entries: {len(fetched)}")

    all_draws = {}
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line_str = line.strip()
                if not line_str:
                    continue
                parts = line_str.split(",")
                if len(parts) >= 9:
                    try:
                        m, d, y = int(parts[1]), int(parts[2]), int(parts[3])
                        all_draws[(y, m, d)] = line_str
                    except ValueError:
                        continue

    added_count = 0
    for date_tuple, csv_line in fetched:
        if date_tuple not in all_draws:
            all_draws[date_tuple] = csv_line
            print(f"Added new draw: {csv_line}")
            added_count += 1

    sorted_dates = sorted(all_draws.keys(), reverse=True)

    with open(CSV_FILE, "w", encoding="utf-8") as f:
        for y, m, d in sorted_dates:
            f.write(all_draws[(y, m, d)] + "\n")

    print(f"Sync finished. Added {added_count} new draws. Total draws: {len(sorted_dates)}")

if __name__ == "__main__":
    main()
