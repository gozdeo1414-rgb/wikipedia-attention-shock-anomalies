import csv
import os
import time
import urllib.parse
import requests

os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)
os.makedirs("visuals", exist_ok=True)

HEADERS = {
    "User-Agent": "DataJournalismAttentionAudit/1.0 (https://github.com; contact@research.org)"
}

# 5 Kuresel Sok / Bilgi Arama Konusu (2021-2026 Gunluk Veri)
ARTICLES = [
    {"event_id": "CHATGPT", "article": "ChatGPT", "category": "AI_Shock", "shock_date": "2022-11-30"},
    {"event_id": "DEEPSEEK", "article": "DeepSeek", "category": "AI_Shock", "shock_date": "2025-01-27"},
    {"event_id": "SVB_BANK", "article": "Silicon_Valley_Bank", "category": "Financial_Shock", "shock_date": "2023-03-10"},
    {"event_id": "CROWDSTRIKE", "article": "CrowdStrike", "category": "Cyber_Outage", "shock_date": "2024-07-19"},
    {"event_id": "OPENAI", "article": "OpenAI", "category": "AI_Governance", "shock_date": "2023-11-17"},
]

def fetch_daily_pageviews(article_title, start="20210101", end="20261201"):
    encoded = urllib.parse.quote(article_title, safe="")
    host = "wikimedia.org"
    url = (
        f"https://{host}/api/rest_v1/metrics/pageviews/per-article/"
        f"en.wikipedia/all-access/user/{encoded}/daily/{start}/{end}"
    )
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    items = resp.json().get("items", [])
    
    rows = []
    for it in items:
        ts = it["timestamp"]  # YYYYMMDD00
        dt_str = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
        rows.append({
            "date": dt_str,
            "views": int(it["views"])
        })
    return rows

if __name__ == "__main__":
    all_records = []
    for item in ARTICLES:
        print(f"Gunluk tiklanma verisi cekiliyor: {item['article']} ({item['category']})...")
        try:
            daily = fetch_daily_pageviews(item["article"])
            print(f"  -> {len(daily)} gunluk gozlem alindi.")
            for d in daily:
                all_records.append({
                    "event_id": item["event_id"],
                    "article": item["article"],
                    "category": item["category"],
                    "shock_date": item["shock_date"],
                    "date": d["date"],
                    "views": d["views"]
                })
            time.sleep(0.6)
        except Exception as e:
            print(f"  -> Hata: {e}")

    out_path = "data/raw/wikimedia_daily_attention_2021_2026.csv"
    with open(out_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["event_id", "article", "category", "shock_date", "date", "views"])
        writer.writeheader()
        writer.writerows(all_records)

    print(f"\nTAMAMLANDI! Toplam {len(all_records)} gunluk gozlem '{out_path}' dosyasina kaydedildi.")
 