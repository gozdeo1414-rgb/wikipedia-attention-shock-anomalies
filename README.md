# The 72-Hour Attention Cliff: Measuring Information Shock Half-Life Across Global Crises

## Executive Summary & Key Findings

How fast does collective digital attention spike—and decay—when a major technological, financial, or cyber crisis hits? Analyzing **8,674 daily pageview observations** from the **Wikimedia REST API (`en.wikipedia.org`)** across five defining global shocks (2021–2026), this computational journalism study quantifies anomaly magnitude (**Z-Score**) and **Attention Half-Life** (days required for traffic to drop below 50% of its peak surge):

- **Universal 1-to-3 Day Attention Half-Life:** Across every crisis category, public information-seeking decays rapidly. The July 2024 **CrowdStrike** global IT outage registered an extreme statistical anomaly (**5,132.8σ**, surging **1,227x** from 735 to **901,667 daily views**) yet lost more than half of its peak traffic within **1 day**.
- **Financial & Governance Crises Follow Identical Decay Curves:** The March 2023 **Silicon Valley Bank** collapse (**147.6σ**, peaking at **319,625 views**) and the November 2023 **OpenAI** board crisis (**66.5σ**, peaking at **141,430 views**) both exhibited an attention half-life of exactly **3 days**.
- **AI Product Launches Show Higher Baseline Persistence:** Unlike acute infrastructure outages, **DeepSeek** (**37.1σ**, peaking at **860,907 views**, half-life **2 days**) and **ChatGPT** (peaking at **123,453 views**, half-life **2 days**) sustained elevated post-shock baseline traffic as users transitioned from breaking-news curiosity to ongoing tool adoption.

## Visual Evidence

### 1. The 72-Hour Attention Cliff: Post-Peak Decay Trajectories (Day 0 to Day +21)

![Attention Half-Life Curves](visuals/01_attention_half_life_curves.svg)

### 2. Peak Single-Day Information Shock Volume & Surge Multiples

![Peak Information Shock Volume](visuals/02_peak_information_shock_volume.svg)

## Repository Structure

```text
├── data/
│   ├── raw/          # Wikimedia REST API daily user pageviews (N = 8,674)
│   └── processed/    # Z-score shock metrics & normalized [-7, +21] event windows
├── scripts/
│   ├── 01_fetch_wikimedia_attention.py   # Wikimedia REST API ingestion pipeline
│   ├── 02_analyze_attention_half_life.py # Z-score anomaly & half-life decay calculator
│   └── 03_generate_attention_charts.py   # Dependency-free SVG editorial charts
└── visuals/          # Publication-ready vector graphics (SVG)
```

## Methodological Limitations & Caveats

* **Newly Created Article Baselines:** Because Wikipedia entries for *ChatGPT* and *DeepSeek* were created near their public launch windows, pre-event baselines rely on initial launch-week traffic rather than a full 30-day pre-shock window, attenuating their Z-scores compared to established entities like *CrowdStrike* or *Silicon Valley Bank*.
* **Encyclopedic Lookup vs. Social Media Velocity:** Wikipedia pageviews capture deliberate explanatory information-seeking ("What happened / What is this?") rather than passive social media impressions.
 