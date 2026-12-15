"""Focused tests for analytics functions using small synthetic frames.

Run: python -m unittest discover -s tests -v
"""
import unittest

import pandas as pd

from analysis import (
    accident_hour_distribution, blackspot_risk_scores,
    congestion_heatmap_matrix, ridership_by_route, top_congested_zones,
)


class MobilityAnalysisTests(unittest.TestCase):
    def test_congestion_zones(self):
        t = pd.DataFrame({
            "zone": ["A", "A", "B"], "hour": [8, 8, 8],
            "congestion_index": [20, 40, 10],
        })
        matrix = congestion_heatmap_matrix(t)
        self.assertEqual(float(matrix.loc["A", 8]), 30.0)
        self.assertEqual(top_congested_zones(t).index[0], "A")

    def test_ridership_grouping(self):
        r = pd.DataFrame({"route": ["R1", "R1", "R2"], "ridership": [5, 7, 3]})
        result = ridership_by_route(r).set_index("route")
        self.assertEqual(int(result.loc["R1", "ridership"]), 12)

    def test_accident_risk_and_hour_distribution(self):
        a = pd.DataFrame({
            "zone": ["A", "A", "B"],
            "severity": ["Fatal", "Minor", "Minor"],
            "hour": [8, 8, 9],
        })
        risk = blackspot_risk_scores(a).set_index("zone")
        self.assertEqual(float(risk.loc["A", "risk_index_0_100"]), 100.0)
        self.assertEqual(int(risk.loc["A", "fatal_count"]), 1)
        count = accident_hour_distribution(a)
        self.assertEqual(int(count.loc[8]), 2)
        self.assertEqual(int(count.loc[0]), 0)


if __name__ == "__main__":
    unittest.main()
