"""
app.py
City Smart Mobility Analytics Platform — Interactive Dashboard
Deliverable 4. Run with: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
from analysis import (
    load_data, congestion_heatmap_matrix, top_congested_zones,
    ridership_trend, ridership_by_route, weekday_vs_weekend_ridership,
    blackspot_risk_scores, accident_hour_distribution, build_weekly_summary
)

st.set_page_config(page_title="City Smart Mobility Analytics", layout="wide")

ZONE_COORDS = {
    "Hitech City": (17.4483, 78.3915), "Gachibowli": (17.4400, 78.3489),
    "Ameerpet": (17.4374, 78.4482), "Secunderabad": (17.4399, 78.4983),
    "Kukatpally": (17.4849, 78.4138), "Dilsukhnagar": (17.3687, 78.5247),
    "Begumpet": (17.4436, 78.4636), "LB Nagar": (17.3467, 78.5522),
    "Madhapur": (17.4483, 78.3915), "Mehdipatnam": (17.3959, 78.4348),
}

traffic, ridership, accidents = load_data()

st.title("🚦 City Smart Mobility Analytics Platform")
st.caption("Government & Urban Planning · Data-driven congestion, transit, and road-safety insights")

summary = build_weekly_summary(traffic, ridership, accidents)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg Congestion Index (7d)", summary["avg_congestion_index"])
c2.metric("Most Congested Zone", summary["most_congested_zone"])
c3.metric("Ridership (7d)", f"{summary['total_ridership']:,}")
c4.metric("Accidents (7d)", summary["accidents_this_period"],
          delta=f"{summary['fatal_accidents_this_period']} fatal", delta_color="inverse")

tab1, tab2, tab3, tab4 = st.tabs([
    "🔥 Congestion Heatmap", "🚌 Ridership Trends", "⚠️ Accident Blackspots", "📄 Policy Report"
])

# ---------------- Tab 1: Congestion ----------------
with tab1:
    st.subheader("Peak-Hour Congestion by Zone")
    matrix = congestion_heatmap_matrix(traffic)
    fig = px.imshow(matrix, aspect="auto", color_continuous_scale="YlOrRd",
                     labels=dict(x="Hour of Day", y="Zone", color="Congestion Index"))
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Top 5 most congested zones (avg)**")
        st.dataframe(top_congested_zones(traffic).reset_index().rename(
            columns={"congestion_index": "Avg Congestion Index"}), use_container_width=True)
    with col2:
        zone_pick = st.selectbox("Inspect a zone's hourly profile", matrix.index)
        fig2 = px.line(x=matrix.columns, y=matrix.loc[zone_pick],
                        labels={"x": "Hour", "y": "Congestion Index"},
                        title=f"{zone_pick} — Hourly Congestion Profile")
        st.plotly_chart(fig2, use_container_width=True)

# ---------------- Tab 2: Ridership ----------------
with tab2:
    st.subheader("Public Transport Ridership Trends")
    trend = ridership_trend(ridership)
    fig3 = px.line(trend, x="date", y="ridership", title="Daily Total Ridership (all routes)")
    st.plotly_chart(fig3, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Ridership by route**")
        fig4 = px.bar(ridership_by_route(ridership).head(10), x="route", y="ridership")
        st.plotly_chart(fig4, use_container_width=True)
    with col2:
        st.markdown("**Weekday vs Weekend avg daily ridership per route**")
        wv = weekday_vs_weekend_ridership(ridership)
        wv_df = pd.DataFrame({"Day type": ["Weekday", "Weekend"],
                               "Avg ridership": [wv.get(False, 0), wv.get(True, 0)]})
        fig5 = px.bar(wv_df, x="Day type", y="Avg ridership", color="Day type")
        st.plotly_chart(fig5, use_container_width=True)

# ---------------- Tab 3: Accident blackspots ----------------
with tab3:
    st.subheader("Accident Blackspot Identification & Risk Scoring")
    risk = blackspot_risk_scores(accidents)
    st.dataframe(risk, use_container_width=True)

    m = folium.Map(location=[17.42, 78.45], zoom_start=11, tiles="cartodbpositron")
    for _, row in risk.iterrows():
        lat, lon = ZONE_COORDS.get(row["zone"], (17.42, 78.45))
        color = {"High": "red", "Medium": "orange", "Low": "green"}[str(row["risk_tier"])]
        folium.CircleMarker(
            location=[lat, lon],
            radius=6 + row["risk_index_0_100"] / 8,
            color=color, fill=True, fill_opacity=0.7,
            popup=f"{row['zone']}: risk {row['risk_index_0_100']} ({row['risk_tier']}), "
                  f"{row['total_accidents']} accidents, {row['fatal_count']} fatal"
        ).add_to(m)
    st_folium(m, width=None, height=450)

    fig6 = px.bar(accident_hour_distribution(accidents),
                   labels={"index": "Hour of day", "value": "Accident count"},
                   title="Accidents by Hour of Day")
    st.plotly_chart(fig6, use_container_width=True)

# ---------------- Tab 4: Policy report ----------------
with tab4:
    st.subheader("Policy Recommendation Report")
    try:
        with open("policy_report.md") as f:
            st.markdown(f.read())
    except FileNotFoundError:
        st.warning("policy_report.md not found in this directory.")

st.divider()
st.caption("Data: synthetic dataset generated with realistic distributions modeled on public "
           "government mobility data schemas (data.gov.in / MoRTH road accident data / GTFS ridership). "
           "See README for full data sourcing and methodology notes.")
