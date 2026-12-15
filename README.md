# City Smart Mobility Analytics Platform

**Week 4 Major Capstone — Data Analytics | Zelvora Industry Labs**
Industry: Government & Urban Planning

An analytics platform that turns raw city mobility data into decisions city
planners can act on: where congestion is worst and when, how bus ridership
is trending, which intersections are highest-risk for accidents, and a
plain-English policy report backed entirely by the data.

## Live demo
- Live app: https://city-mobility-analytics-hplesqgfms3a445gedbgav.streamlit.app/


## The problem

City planners currently make road and transport decisions based on outdated
manual surveys. Real-time mobility data exists but goes unanalyzed —
leading to congestion, poor bus route planning, and wasted civic budgets.

## Architecture

```
                    ┌─────────────────────┐
                    │  generate_data.py    │   (data sourcing layer)
                    │  synthetic dataset,  │
                    │  schema matches      │
                    │  data.gov.in / MoRTH │
                    └──────────┬───────────┘
                               │ writes
                               ▼
        ┌───────────────────────────────────────────┐
        │  traffic_congestion.csv                    │
        │  ridership.csv                              │
        │  accidents.csv                               │
        └──────────────────┬────────────────────────┘
                            │ read by
                            ▼
                  ┌──────────────────┐
                  │   analysis.py     │  ← core analytics
                  │ - congestion agg  │    (imported by both
                  │ - ridership trend │     the dashboard and
                  │ - risk scoring    │     the report script)
                  └───────┬───────────┘
                          │
             ┌────────────┴─────────────┐
             ▼                           ▼
     ┌───────────────┐         ┌─────────────────────┐
     │    app.py      │         │  weekly_report.py    │
     │  Streamlit     │         │  generates + emails   │
     │  dashboard     │         │  Monday summary        │
     │  (Deliverable  │         │  (Capstone Challenge)  │
     │   1, 2, 3, 4)  │         └──────────┬─────────────┘
     └───────────────┘                    │ triggered by
             │                            ▼
             │                 .github/workflows/weekly_report.yml
             ▼                 (GitHub Actions cron — no server,
     policy_report.md           no manual trigger, runs every Mon)
     (Deliverable 6)
```

## Capstone deliverables — status

| # | Deliverable | Status | Where |
|---|---|---|---|
| 1 | Peak-hour congestion heatmaps by zone | ✅ | `analysis.py` → `app.py` Tab 1 |
| 2 | Public transport ridership trend analysis | ✅ | `analysis.py` → `app.py` Tab 2 |
| 3 | Accident blackspot identification + risk scoring | ✅ | `analysis.py` → `app.py` Tab 3 |
| 4 | Interactive dashboard for city planners | ✅ | `app.py` (Streamlit) |
| 5 | Automated weekly report generation | ✅ | `weekly_report.py` |
| 6 | Policy recommendation report (plain English) | ✅ | `policy_report.md`, shown in Tab 4 |

## Capstone challenge

**Automated report that runs every Monday and emails the previous week's
summary — no manual trigger.**

Implemented via `.github/workflows/weekly_report.yml`, a GitHub Actions cron
job (`0 4 * * MON` UTC / 9:30 AM IST) that runs `weekly_report.py` on
GitHub's infrastructure — so it works with zero uptime requirement on any
personal machine. Email credentials are read from GitHub Actions secrets
(`REPORT_EMAIL_SENDER`, `REPORT_EMAIL_PASSWORD`), never hardcoded.

Locally, `python weekly_report.py` generates and prints/saves the report in
dry-run mode without needing real credentials, so it can be demoed live.

## Tech stack

Python · pandas · Streamlit · Plotly · Folium · GitHub Actions (scheduling)

## Data sourcing note

This build uses a synthetic dataset (`generate_data.py`, fixed random seed
for reproducibility) built to match the schema and realistic distributions
of public sources: data.gov.in traffic datasets, MoRTH road accident
reporting format, and standard GTFS transit ridership data. Zone names and
coordinates correspond to real Hyderabad localities. This was a deliberate
choice given the timeline — live data.gov.in datasets vary in access method
and completeness, and the pipeline here (`analysis.py`) is written to accept
any CSV with the same column schema, so swapping in the live government
dataset is a drop-in change, not a rewrite.

## Setup

```bash
pip install -r requirements.txt
python generate_data.py      # generates the 3 CSVs
streamlit run app.py         # launches the dashboard at localhost:8501
python weekly_report.py      # generates the weekly report (dry-run, no email)
```

## Deploy (Streamlit Community Cloud)

1. Push this folder to a public GitHub repo.
2. Go to share.streamlit.io → New app → point to the repo, branch `main`,
   file `app.py`.
3. Deploy. Add the resulting URL to the "Live demo" section above.

## Project structure

```
mobility_capstone/
├── generate_data.py         # data generation (sourcing layer)
├── analysis.py               # all core analytics functions
├── app.py                    # Streamlit dashboard (main deliverable)
├── weekly_report.py           # automated report + email (capstone challenge)
├── policy_report.md           # plain-English policy recommendations
├── requirements.txt
├── .github/workflows/
│   └── weekly_report.yml     # cron job for weekly_report.py
└── README.md
```


## Reproducibility and verification

The three checked-in datasets are **synthetic demonstration data** generated by `generate_data.py` (60 days beginning June 1, 2026). They are **not observed city-government traffic counts**. Zone-level scoring uses manually defined severity weights (Minor 1, Serious 2, Fatal 5); the 0–100 risk index is scaled relative to the highest zone in this sample, not a calibrated probability of an accident.

Run locally from the repository root:

```bash
python -m pip install -r requirements.txt
streamlit run app3.py
python -m unittest discover -s tests -v
python weekly_report.py
```

The weekly report defaults to **dry run** and does not send any email. Actual email delivery requires configured credentials and explicitly switching off dry run. The generated policy suggestions are illustrative, not validated city interventions. Tests cover congestion aggregation, ridership totals, risk weights, and hourly counts.
