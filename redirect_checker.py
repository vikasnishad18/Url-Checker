#!/usr/bin/env python3
import csv
import requests
import sys
import os

def check_redirects(url):
    try:
        # Get response with full history
        response = requests.get(url, allow_redirects=True, timeout=10)
        history = response.history

        if history:
            # Collect redirect chain info (status codes + URLs)
            chain = []
            for resp in history:
                chain.append((resp.status_code, resp.url))
            # Final destination
            final_status = response.status_code
            final_url = response.url
            return True, len(history), chain, (final_status, final_url)
        else:
            return False, 0, [], (response.status_code, response.url)

    except Exception as e:
        return False, 0, [], (0, f"Error: {e}")


def detect_delimiter(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        first_line = f.readline()
        if "\t" in first_line:
            return "\t"   # TSV
        else:
            return ","    # CSV


def main(input_file):
    if not os.path.exists(input_file):
        print(f"❌ File not found: {input_file}")
        return

    delimiter = detect_delimiter(input_file)
    print(f"📂 Using delimiter: {'TAB' if delimiter=='\\t' else 'COMMA'}")

    with open(input_file, newline='', encoding='utf-8') as infile, \
         open("output.csv", "w", newline='', encoding='utf-8') as outfile:

        reader = csv.reader(infile, delimiter=delimiter)
        writer = csv.writer(outfile)
        writer.writerow([
            "ID", "Original_URL", "Redirected",
            "Redirect_Count", "Redirect_Chain", "Final_Status", "Final_URL"
        ])

        for row in reader:
            if len(row) < 2:
                continue
            url_id, url = row[0].strip(), row[1].strip()
            print(f"🔎 Checking [{url_id}]: {url}")

            redirected, count, chain, (final_status, final_url) = check_redirects(url)

            # Format redirect chain like "301->URL1 ; 302->URL2 ..."
            chain_str = " ; ".join([f"{code}->{link}" for code, link in chain])

            writer.writerow([
                url_id, url, redirected, count, chain_str, final_status, final_url
            ])

    print("\n✅ Done! Results saved in 'output.csv'")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python redirect_checker.py <input_file.csv/tsv>")
    else:
        main(sys.argv[1])
