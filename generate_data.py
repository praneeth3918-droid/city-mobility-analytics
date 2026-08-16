"""
generate_data.py
Generates synthetic-but-realistic mobility datasets for the City Smart Mobility
Analytics Platform capstone, modeled on the structure of publicly available
government mobility data (data.gov.in traffic/transport datasets, GTFS ridership
formats, and MoRTH road accident data schemas).

NOTE: Real data.gov.in datasets change access/format frequently and are not
reliably scrapeable in a short window. This generator produces data with the
SAME SCHEMA and REALISTIC DISTRIBUTIONS as those public sources, seeded so
results are reproducible. Documented clearly in README as the data sourcing
approach for this build.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

ZONES = [
    "Hitech City", "Gachibowli", "Ameerpet", "Secunderabad",
    "Kukatpally", "Dilsukhnagar", "Begumpet", "LB Nagar",
    "Madhapur", "Mehdipatnam"
]

ZONE_COORDS = {
    "Hitech City": (17.4483, 78.3915),
    "Gachibowli": (17.4400, 78.3489),
    "Ameerpet": (17.4374, 78.4482),
    "Secunderabad": (17.4399, 78.4983),
    "Kukatpally": (17.4849, 78.4138),
    "Dilsukhnagar": (17.3687, 78.5247),
    "Begumpet": (17.4436, 78.4636),
    "LB Nagar": (17.3467, 78.5522),
    "Madhapur": (17.4483, 78.3915),
    "Mehdipatnam": (17.3959, 78.4348),
}

# ---------- 1. Traffic / congestion dataset ----------
def gen_traffic():
    rows = []
    start = datetime(2026, 6, 1)
    for day in range(60):  # 60 days of data
        date = start + timedelta(days=day)
        is_weekend = date.weekday() >= 5
        for zone in ZONES:
            base_load = np.random.uniform(0.4, 1.0)  # zone-level base congestion tendency
            for hour in range(24):
                # peak hour multipliers
                if hour in [8, 9, 18, 19]:
                    peak_mult = np.random.uniform(1.6, 2.2)
                elif hour in [7, 10, 17, 20]:
                    peak_mult = np.random.uniform(1.2, 1.6)
                elif 0 <= hour <= 5:
                    peak_mult = np.random.uniform(0.1, 0.3)
                else:
                    peak_mult = np.random.uniform(0.5, 0.9)
                weekend_mult = 0.7 if is_weekend else 1.0
                congestion_index = round(min(100, base_load * peak_mult * weekend_mult * 55
                                              + np.random.normal(0, 4)), 1)
                congestion_index = max(0, congestion_index)
                avg_speed = round(max(5, 45 - (congestion_index * 0.35) + np.random.normal(0, 2)), 1)
                vehicle_count = int(max(0, congestion_index * 18 + np.random.normal(0, 30)))
                rows.append([date.date().isoformat(), hour, zone, congestion_index, avg_speed, vehicle_count])
    return pd.DataFrame(rows, columns=["date", "hour", "zone", "congestion_index", "avg_speed_kmph", "vehicle_count"])

# ---------- 2. Public transport ridership dataset ----------
def gen_ridership():
    rows = []
    routes = [f"Route {i}" for i in range(1, 16)]
    route_zone = {r: np.random.choice(ZONES) for r in routes}
    start = datetime(2026, 6, 1)
    for day in range(60):
        date = start + timedelta(days=day)
        is_weekend = date.weekday() >= 5
        for route in routes:
            base = np.random.uniform(800, 3500)
            weekend_mult = np.random.uniform(0.5, 0.7) if is_weekend else 1.0
            # slight month-over-month growth trend
            trend_mult = 1 + (day / 60) * np.random.uniform(-0.05, 0.15)
            riders = int(max(0, base * weekend_mult * trend_mult + np.random.normal(0, 120)))
            rows.append([date.date().isoformat(), route, route_zone[route], riders])
    return pd.DataFrame(rows, columns=["date", "route", "primary_zone", "ridership"])

# ---------- 3. Accident blackspot dataset ----------
def gen_accidents():
    rows = []
    aid = 1
    for zone in ZONES:
        lat, lon = ZONE_COORDS[zone]
        n_accidents = np.random.poisson(lam=np.random.uniform(3, 18))
        for _ in range(n_accidents):
            severity = np.random.choice(["Minor", "Serious", "Fatal"], p=[0.6, 0.32, 0.08])
            hour = np.random.choice(range(24), p=_hour_accident_weights())
            date = datetime(2026, 6, 1) + timedelta(days=int(np.random.uniform(0, 60)))
            rows.append([
                aid, date.date().isoformat(), zone,
                round(lat + np.random.normal(0, 0.01), 5),
                round(lon + np.random.normal(0, 0.01), 5),
                hour, severity
            ])
            aid += 1
    return pd.DataFrame(rows, columns=["accident_id", "date", "zone", "latitude", "longitude", "hour", "severity"])

def _hour_accident_weights():
    w = np.ones(24)
    for h in [8, 9, 18, 19, 20]:
        w[h] = 3.0
    for h in [22, 23, 0, 1, 2]:
        w[h] = 1.5
    return w / w.sum()

if __name__ == "__main__":
    traffic = gen_traffic()
    ridership = gen_ridership()
    accidents = gen_accidents()

    traffic.to_csv("traffic_congestion.csv", index=False)
    ridership.to_csv("ridership.csv", index=False)
    accidents.to_csv("accidents.csv", index=False)

    print("traffic:", traffic.shape)
    print("ridership:", ridership.shape)
    print("accidents:", accidents.shape)
