"""
analysis.py
Core analytics for the City Smart Mobility Analytics Platform.
Deliverables 1, 2, 3 live here: congestion heatmaps, ridership trends,
accident blackspot risk scoring. Imported by app.py and weekly_report.py.
"""
import pandas as pd
import numpy as np


def load_data(data_dir="."):
    traffic = pd.read_csv(f"{data_dir}/traffic_congestion.csv")
    ridership = pd.read_csv(f"{data_dir}/ridership.csv")
    accidents = pd.read_csv(f"{data_dir}/accidents.csv")
    traffic["date"] = pd.to_datetime(traffic["date"])
    ridership["date"] = pd.to_datetime(ridership["date"])
    accidents["date"] = pd.to_datetime(accidents["date"])
    return traffic, ridership, accidents


# ---------- Deliverable 1: Peak-hour congestion heatmap ----------
def congestion_heatmap_matrix(traffic):
    """Zone x Hour matrix of average congestion index."""
    pivot = traffic.pivot_table(index="zone", columns="hour",
                                 values="congestion_index", aggfunc="mean")
    return pivot.round(1)


def top_congested_zones(traffic, n=5):
    return (traffic.groupby("zone")["congestion_index"]
            .mean().round(1).sort_values(ascending=False).head(n))


# ---------- Deliverable 2: Ridership trend analysis ----------
def ridership_trend(ridership):
    return ridership.groupby("date")["ridership"].sum().reset_index()


def ridership_by_route(ridership):
    return (ridership.groupby("route")["ridership"].sum()
            .sort_values(ascending=False).reset_index())


def weekday_vs_weekend_ridership(ridership):
    r = ridership.copy()
    r["is_weekend"] = pd.to_datetime(r["date"]).dt.weekday >= 5
    return r.groupby("is_weekend")["ridership"].mean().round(0)


# ---------- Deliverable 3: Accident blackspot risk scoring ----------
def blackspot_risk_scores(accidents):
    """
    Risk score per zone = weighted count of accidents by severity,
    normalized to 0-100. Fatal=5x, Serious=2x, Minor=1x.
    """
    weights = {"Minor": 1, "Serious": 2, "Fatal": 5}
    a = accidents.copy()
    a["weight"] = a["severity"].map(weights)
    scores = a.groupby("zone")["weight"].sum().sort_values(ascending=False)
    max_score = scores.max()
    risk_pct = (scores / max_score * 100).round(1)
    result = pd.DataFrame({
        "zone": scores.index,
        "raw_score": scores.values,
        "risk_index_0_100": risk_pct.values,
        "total_accidents": a.groupby("zone").size().reindex(scores.index).values,
        "fatal_count": a[a.severity == "Fatal"].groupby("zone").size().reindex(scores.index).fillna(0).astype(int).values,
    })
    result["risk_tier"] = pd.cut(result["risk_index_0_100"],
                                  bins=[-1, 33, 66, 100],
                                  labels=["Low", "Medium", "High"])
    return result.reset_index(drop=True)


def accident_hour_distribution(accidents):
    return accidents.groupby("hour").size().reindex(range(24), fill_value=0)


# ---------- Combined summary for weekly report / policy report ----------
def build_weekly_summary(traffic, ridership, accidents, days=7):
    cutoff = traffic["date"].max() - pd.Timedelta(days=days)
    t_recent = traffic[traffic["date"] > cutoff]
    r_recent = ridership[ridership["date"] > cutoff]
    a_recent = accidents[accidents["date"] > cutoff]

    summary = {
        "period_start": cutoff.date().isoformat(),
        "period_end": traffic["date"].max().date().isoformat(),
        "avg_congestion_index": round(t_recent["congestion_index"].mean(), 1),
        "most_congested_zone": t_recent.groupby("zone")["congestion_index"].mean().idxmax(),
        "total_ridership": int(r_recent["ridership"].sum()),
        "busiest_route": r_recent.groupby("route")["ridership"].sum().idxmax() if len(r_recent) else "N/A",
        "accidents_this_period": len(a_recent),
        "fatal_accidents_this_period": int((a_recent["severity"] == "Fatal").sum()),
        "top_risk_zone": blackspot_risk_scores(accidents).iloc[0]["zone"],
    }
    return summary


if __name__ == "__main__":
    traffic, ridership, accidents = load_data()
    print("Top congested zones:\n", top_congested_zones(traffic))
    print("\nBlackspot risk scores:\n", blackspot_risk_scores(accidents))
    print("\nWeekly summary:\n", build_weekly_summary(traffic, ridership, accidents))
