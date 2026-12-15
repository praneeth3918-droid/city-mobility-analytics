# City Smart Mobility Analytics

**Interactive urban-mobility analysis using Python, Pandas, Plotly, Streamlit, and Folium.**

[View Streamlit demo](https://city-mobility-analytics-hplesqgfms3a445gedbgav.streamlit.app/) · [Source code](https://github.com/praneeth3918-droid/city-mobility-analytics)

> **Data transparency:** This project uses **synthetic Hyderabad mobility datasets**, not live municipal measurements. Risk scores and recommendations are illustrative rather than validated public-safety predictions.

## Project overview

This portfolio project explores three questions:

1. **Where and when is traffic congestion highest?** Zone-by-hour congestion heatmaps and hourly profiles.
2. **How is public transport used?** Daily ridership trends, route comparisons, and weekday/weekend averages.
3. **Which zones have the highest observed accident counts in the sample?** An illustrative severity-weighted risk index and map.

The dashboard also includes a separate policy-report tab and Python code for generating a text-based weekly summary.

## Quick start

```bash
python -m pip install -r requirements.txt
streamlit run app3.py
```

To reproduce the data generation and analytical reports:

```bash
python generate_data.py
python analysis.py
python weekly_report.py
python -m unittest discover -s tests -v
```

**Important:** Running `generate_data.py` overwrites the three generated CSV files in the working directory. If you want to retain the checked-in example, run it in a separate copy of the repository. Running `weekly_report.py` defaults to a dry run, printing and saving the report **without sending email**.

## How it works

```text
generate_data.py ──> traffic_congestion.csv ─┐
                 ├─> ridership.csv ──────────┼─> analysis.py
                 └─> accidents.csv ──────────┘       │
                                                     ├─> app3.py (Streamlit dashboard)
                                                     └─> weekly_report.py (report generator)
```

| File | Purpose |
| --- | --- |
| `app3.py` | Interactive dashboard and map |
| `analysis.py` | Grouping, aggregation, trends, and risk scoring |
| `generate_data.py` | Seeded synthetic data generator |
| `traffic_congestion.csv`, `ridership.csv`, `accidents.csv` | Demonstration data |
| `weekly_report.py` | Text report generation, optional SMTP email |
| `policy_report.md` | Illustrative policy report |
| `tests/test_analysis.py` | Unit tests for core analysis functions |
| `.github/workflows/analytics-tests.yml` | Automated pull-request test workflow |
| `weekly_report.yml` | **Workflow template**, not an active scheduled GitHub Actions workflow |

## Methodology and caveats

- Synthetic observations cover 60 days starting June 1, 2026, using a seeded random generator.
- The congestion index is an illustrative 0–100 index, not an externally validated measurement.
- Accident severity weighting is **Minor = 1**, **Serious = 2**, **Fatal = 5**. The highest sample score is normalized to 100; this is **not** an accident probability.
- The sample reflects generated scenarios, so conclusions must not be described as verified traffic or public-health outcomes.

## Automated reporting

`weekly_report.py` can generate a summary locally. The repository contains `weekly_report.yml` as an **example configuration at repository root**. It is **not an active GitHub Actions schedule**, because GitHub requires workflow YAML files inside `.github/workflows/`. The example also uses a placeholder recipient. Configure a real recipient and credentials safely **before** activating any outgoing email workflow.

## What this demonstrates

Pandas data manipulation, exploratory analysis, aggregation, interactive dashboard development, map-based communication, report generation, and automated unit testing.
