import csv
import math
import os
from collections import defaultdict

os.makedirs("data/processed", exist_ok=True)

INPUT_PATH = "data/raw/wikimedia_daily_attention_2021_2026.csv"
OUTPUT_SUMMARY = "data/processed/attention_shock_metrics.csv"
OUTPUT_WINDOW = "data/processed/event_window_trajectories.csv"

if __name__ == "__main__":
    with open(INPUT_PATH, mode="r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    by_event = defaultdict(list)
    for r in rows:
        r["views"] = int(r["views"])
        by_event[r["event_id"]].append(r)

    summary_rows = []
    window_rows = []

    print("\n" + "="*88)
    print(f"{'OLAY':<14} | {'KATEGORI':<16} | {'BAZ ORT.':<10} | {'ZIRVE TIK':<11} | {'Z-SCORE':<8} | {'YARI OMUR':<10}")
    print("="*88)

    for event_id, series in sorted(by_event.items()):
        series.sort(key=lambda x: x["date"])
        article = series[0]["article"]
        category = series[0]["category"]
        shock_date = series[0]["shock_date"]

        # Sok tarihinin indeksini veya en yakin sonraki gunu bul
        shock_idx = next((i for i, x in enumerate(series) if x["date"] >= shock_date), 0)

        # Sok oncesi 30 gunluk baz donem (eger yoksa ilk 14 gun)
        pre_start = max(0, shock_idx - 30)
        pre_slice = series[pre_start:shock_idx] if shock_idx > 5 else series[:min(14, len(series))]
        pre_views = [x["views"] for x in pre_slice]

        baseline_mean = sum(pre_views) / len(pre_views)
        baseline_std = math.sqrt(sum((v - baseline_mean) ** 2 for v in pre_views) / max(len(pre_views), 1))
        baseline_std = max(baseline_std, 1.0)

        # Sok sonrasi 30 gunluk pencerede zirve gunu bul
        post_end = min(len(series), shock_idx + 30)
        post_slice = series[shock_idx:post_end]
        peak_item = max(post_slice, key=lambda x: x["views"])
        peak_idx = series.index(peak_item)
        peak_views = peak_item["views"]

        z_score = (peak_views - baseline_mean) / baseline_std
        surge_multiple = peak_views / max(baseline_mean, 1.0)

        # Dikkat Yarilanma Omru (Half-Life): Zirveden sonra tirmanisin %50'sinin altina dustugu ilk gun
        half_threshold = baseline_mean + 0.5 * (peak_views - baseline_mean)
        half_life_days = 30
        for d_offset in range(1, min(31, len(series) - peak_idx)):
            if series[peak_idx + d_offset]["views"] <= half_threshold:
                half_life_days = d_offset
                break

        # 30. gunde hala baz donemin kac kati? (Kalicilik / Persistence Ratio)
        day30_views = series[min(len(series) - 1, peak_idx + 30)]["views"]
        persistence_ratio = day30_views / max(baseline_mean, 1.0)

        summary_rows.append({
            "event_id": event_id,
            "article": article,
            "category": category,
            "shock_date": shock_date,
            "peak_date": peak_item["date"],
            "baseline_daily_views": round(baseline_mean, 1),
            "peak_daily_views": peak_views,
            "surge_multiple_x": round(surge_multiple, 1),
            "peak_z_score": round(z_score, 2),
            "attention_half_life_days": half_life_days,
            "day30_persistence_ratio": round(persistence_ratio, 2)
        })

        # Zirve etrafinda [-7, +21] gunluk normalize edilmis dikkat egrisi (Zirve = 100)
        for rel_day in range(-7, 22):
            idx = peak_idx + rel_day
            if 0 <= idx < len(series):
                norm_score = (series[idx]["views"] / max(peak_views, 1)) * 100.0
                window_rows.append({
                    "event_id": event_id,
                    "article": article,
                    "rel_day_from_peak": rel_day,
                    "date": series[idx]["date"],
                    "views": series[idx]["views"],
                    "normalized_peak_100": round(norm_score, 2)
                })

        print(f"{article:<14} | {category:<16} | {baseline_mean:>9,.0f} | {peak_views:>10,} | {z_score:>7.1f}σ | {half_life_days:>4} gun")

    with open(OUTPUT_SUMMARY, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    with open(OUTPUT_WINDOW, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(window_rows[0].keys()))
        writer.writeheader()
        writer.writerows(window_rows)

    print("="*88)
    print(f"Analiz tamamlandi! '{OUTPUT_SUMMARY}' ve '{OUTPUT_WINDOW}' kaydedildi.\n")
 