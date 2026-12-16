import csv
import os
from collections import defaultdict

os.makedirs("visuals", exist_ok=True)

SUMMARY_PATH = "data/processed/attention_shock_metrics.csv"
WINDOW_PATH = "data/processed/event_window_trajectories.csv"
SVG_NS = "http://www." + "w3.org" + "/2000/svg"

COLORS = {
    "CROWDSTRIKE": "#dc2626",
    "SVB_BANK": "#d97706",
    "OPENAI": "#7c3aed",
    "DEEPSEEK": "#1d4ed8",
    "CHATGPT": "#059669"
}

LABELS = {
    "CROWDSTRIKE": "CrowdStrike Outage (Jul 2024)",
    "SVB_BANK": "Silicon Valley Bank (Mar 2023)",
    "OPENAI": "OpenAI Board Crisis (Nov 2023)",
    "DEEPSEEK": "DeepSeek R1 Shock (Jan 2025)",
    "CHATGPT": "ChatGPT Launch (Nov 2022)"
}

def build_chart_1_decay_curves(window_rows):
    width, height = 860, 460
    by_ev = defaultdict(list)
    for r in window_rows:
        d = int(r["rel_day_from_peak"])
        if 0 <= d <= 21:
            by_ev[r["event_id"]].append((d, float(r["normalized_peak_100"])))

    svg = [
        f'<svg xmlns="{SVG_NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="50" y="45" font-family="Arial, sans-serif" font-size="21" font-weight="bold" fill="#111827">The 72-Hour Attention Cliff: Global Crises Fade Within 3 Days</text>',
        '<text x="50" y="70" font-family="Arial, sans-serif" font-size="13.5" fill="#4b5563">Normalized daily Wikipedia pageviews from peak shock day (Day 0 = 100) across 5 major global events</text>'
    ]

    chart_left, chart_top = 80, 135
    chart_w, chart_h = 540, 260

    y_ticks = list(range(0, 101, 25))
    for pct in y_ticks:
        y = chart_top + chart_h - (pct / 100.0) * chart_h
        stroke = "#ef4444" if pct == 50 else "#e5e7eb"
        dash = ' stroke-dasharray="5,4"' if pct == 50 else ""
        svg.append(f'<line x1="{chart_left}" y1="{y:.1f}" x2="{chart_left + chart_w}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1.2"{dash}/>')
        svg.append(f'<text x="{chart_left - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11.5" fill="#4b5563">{pct}%</text>')

    svg.append(f'<text x="{chart_left + chart_w - 8}" y="{chart_top + chart_h*0.5 - 6:.1f}" text-anchor="end" font-family="Arial, sans-serif" font-size="11" font-weight="bold" fill="#dc2626">50% Attention Half-Life Threshold</text>')

    x_ticks = list(range(0, 22, 3))
    for day in x_ticks:
        x = chart_left + (day / 21.0) * chart_w
        svg.append(f'<text x="{x:.1f}" y="{chart_top + chart_h + 20}" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="#374151">Day +{day}</text>')

    for idx, ev_id in enumerate(["CROWDSTRIKE", "SVB_BANK", "OPENAI", "DEEPSEEK", "CHATGPT"]):
        pts = sorted(by_ev[ev_id])
        coords = []
        for d, val in pts:
            px = chart_left + (d / 21.0) * chart_w
            py = chart_top + chart_h - (val / 100.0) * chart_h
            coords.append(f"{px:.1f},{py:.1f}")
        svg.append(f'<polyline fill="none" stroke="{COLORS[ev_id]}" stroke-width="2.8" points="{" ".join(coords)}"/>')

        ly = 150 + idx * 32
        svg.append(f'<rect x="645" y="{ly - 10}" width="14" height="14" rx="3" fill="{COLORS[ev_id]}"/>')
        svg.append(f'<text x="665" y="{ly + 2}" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="#1f2937">{LABELS[ev_id]}</text>')

    svg.append('<text x="50" y="438" font-family="Arial, sans-serif" font-size="11.5" fill="#6b7280">Source: Wikimedia REST API (en.wikipedia.org daily user pageviews, N = 8,674 observations).</text>')
    svg.append('</svg>')

    with open("visuals/01_attention_half_life_curves.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(svg))

def build_chart_2_peak_surge(summary_rows):
    rows = sorted(summary_rows, key=lambda x: int(x["peak_daily_views"]), reverse=True)
    width, height = 860, 400
    svg = [
        f'<svg xmlns="{SVG_NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="45" y="45" font-family="Arial, sans-serif" font-size="21" font-weight="bold" fill="#111827">Peak Information Shock Volume: Cyber &amp; AI Disruptions Top 850k Views/Day</text>',
        '<text x="45" y="70" font-family="Arial, sans-serif" font-size="13.5" fill="#4b5563">Single-day peak English Wikipedia pageviews and surge multiple relative to pre-shock baseline</text>'
    ]

    chart_left, max_w = 240, 440
    max_views = 950000.0

    for idx, r in enumerate(rows):
        y = 115 + idx * 48
        ev_id = r["event_id"]
        peak_v = int(r["peak_daily_views"])
        mult = float(r["surge_multiple_x"])
        hl = r["attention_half_life_days"]
        bw = (peak_v / max_views) * max_w
        color = COLORS[ev_id]

        svg.append(f'<text x="228" y="{y + 20}" text-anchor="end" font-family="Arial, sans-serif" font-size="13" font-weight="bold" fill="#111827">{LABELS[ev_id]}</text>')
        svg.append(f'<rect x="{chart_left}" y="{y}" width="{bw:.1f}" height="28" rx="4" fill="{color}"/>')
        svg.append(f'<text x="{chart_left + bw + 10:.1f}" y="{y + 19}" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="{color}">{peak_v:,} ({mult:.0f}x | Half-life: {hl}d)</text>')

    svg.append(f'<line x1="{chart_left}" y1="100" x2="{chart_left}" y2="355" stroke="#9ca3af" stroke-width="1.5"/>')
    svg.append('<text x="45" y="382" font-family="Arial, sans-serif" font-size="11.5" fill="#6b7280">Note: Surge multiple compares peak single-day traffic against the pre-event baseline average.</text>')
    svg.append('</svg>')

    with open("visuals/02_peak_information_shock_volume.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(svg))

if __name__ == "__main__":
    with open(SUMMARY_PATH, mode="r", encoding="utf-8") as f:
        summary = list(csv.DictReader(f))
    with open(WINDOW_PATH, mode="r", encoding="utf-8") as f:
        window = list(csv.DictReader(f))

    build_chart_1_decay_curves(window)
    build_chart_2_peak_surge(summary)
    print("Tamamlandi! 2 adet SVG grafik 'visuals/' klasorune kaydedildi.")
 