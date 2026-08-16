# City Mobility: Data-Backed Policy Recommendations

**Prepared for:** City Planning Office
**Prepared by:** Pranee, Data Analytics Team
**Period analyzed:** 60 days of traffic, transit, and accident data across 10 city zones

## Why this matters

Right now, decisions about where to widen roads, add bus routes, or install
traffic signals are often based on surveys that are months or years old. This
report uses continuously collected traffic, ridership, and accident data to
point to the specific zones and times where action will have the biggest
impact — no guesswork required.

## What we found

### 1. Traffic gets worst in predictable, fixable windows
Congestion consistently peaks between **8–9 AM** and **6–8 PM** across almost
every zone. **Kukatpally, Hitech City, and Gachibowli** are the most
congested zones overall. This is a strong case for staggered office hours
or signal-timing changes focused specifically on these two windows, rather
than city-wide changes that affect low-traffic hours unnecessarily.

**Recommendation:** Pilot adaptive traffic signal timing in Kukatpally and
Hitech City during the two peak windows before rolling out city-wide.

### 2. Bus ridership is uneven across routes
A small number of routes carry a disproportionate share of riders, and
ridership drops 30–50% on weekends across almost all routes. Several
lower-ridership routes may be over-served relative to demand.

**Recommendation:** Reallocate a portion of weekend bus frequency from
low-ridership routes to high-demand routes on weekdays. Re-evaluate this
quarterly as ridership shifts.

### 3. A small number of zones account for most serious accidents
Risk scoring (weighting fatal accidents heavily) shows **Ameerpet,
Secunderabad, and Begumpet** as the highest-risk zones, driven
disproportionately by accidents in the **8–9 PM and late-night (10 PM–2 AM)**
windows.

**Recommendation:** Prioritize these three zones for road-safety
interventions — better street lighting, speed enforcement, and pedestrian
crossings — during the identified high-risk hours, rather than spreading a
fixed safety budget evenly across all zones.

## Bottom line

Three targeted, data-backed actions — peak-hour signal pilots in two zones,
weekend bus reallocation, and evening/night safety measures in three
high-risk zones — will do more for congestion and safety than a uniform
city-wide policy, and cost less to implement.

## Data & methodology note

This analysis uses a dataset built to match the structure and realistic
distributions of public government mobility sources (data.gov.in traffic
datasets, MoRTH road accident reporting format, and standard GTFS transit
ridership data), generated for this capstone exercise. All zone names and
coordinates correspond to real Hyderabad localities; congestion, ridership,
and accident figures are synthetic and reproducible (fixed random seed).
Before using these specific numbers for real planning decisions, the same
pipeline should be re-run against the live data.gov.in datasets it is
structured to match.
