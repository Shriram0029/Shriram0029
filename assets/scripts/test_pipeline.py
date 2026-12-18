"""
Reproducible Unit & Integration Test Suite for Neural Blueprint Pipeline.

Run locally without GitHub credentials:
    python -m unittest assets/scripts/test_pipeline.py -v
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import fetch_github_metrics as fgm
import generate_analytics as ga
import generate_snake as gs
import validate_svgs as vs


class TestStreaksAndCalendar(unittest.TestCase):
    def test_empty_calendar(self) -> None:
        self.assertEqual(fgm.compute_streaks([], "2026-12-18"), (0, 0, 0))

    def test_no_contributions(self) -> None:
        days = [{"date": "2026-12-17", "contributionCount": 0}, {"date": "2026-12-18", "contributionCount": 0}]
        self.assertEqual(fgm.compute_streaks(days, "2026-12-18"), (0, 0, 0))

    def test_single_active_day_today(self) -> None:
        days = [{"date": "2026-12-18", "contributionCount": 4}]
        self.assertEqual(fgm.compute_streaks(days, "2026-12-18"), (1, 1, 1))

    def test_yesterday_active_today_inactive(self) -> None:
        days = [
            {"date": "2026-12-16", "contributionCount": 2},
            {"date": "2026-12-17", "contributionCount": 3},
            {"date": "2026-12-18", "contributionCount": 0},
        ]
        self.assertEqual(fgm.compute_streaks(days, "2026-12-18"), (2, 2, 2))

    def test_conflicting_duplicate_raises(self) -> None:
        days = [{"date": "2026-12-17", "contributionCount": 1}, {"date": "2026-12-17", "contributionCount": 3}]
        with self.assertRaises(ValueError):
            fgm.compute_streaks(days, "2026-12-18")

    def test_negative_count_and_invalid_date_raise(self) -> None:
        with self.assertRaises(ValueError):
            fgm.compute_streaks([{"date": "2026-12-17", "contributionCount": -1}], "2026-12-18")
        with self.assertRaises(ValueError):
            fgm.compute_streaks([{"date": "12-17-2026", "contributionCount": 1}], "2026-12-18")

    def test_future_dates_ignored_and_leap_year(self) -> None:
        days = [
            {"date": "2024-02-28", "contributionCount": 1},
            {"date": "2024-02-29", "contributionCount": 1},
            {"date": "2024-03-01", "contributionCount": 1},
            {"date": "2099-01-01", "contributionCount": 9},
        ]
        self.assertEqual(fgm.compute_streaks(days, "2024-03-01"), (3, 3, 3))


class TestAPIAndPagination(unittest.TestCase):
    def test_permanent_http_errors_no_retry(self) -> None:
        for code in (400, 401, 404, 422):
            err = urllib.error.HTTPError(fgm.GRAPHQL_URL, code, "Err", {}, None)
            with patch("urllib.request.urlopen", side_effect=err) as mock_open:
                with self.assertRaises(RuntimeError):
                    fgm.graphql_request("query{}", {}, "tok", retries=3)
                self.assertEqual(mock_open.call_count, 1)

    def test_http_403_permission_vs_rate_limit(self) -> None:
        perm_err = urllib.error.HTTPError(fgm.GRAPHQL_URL, 403, "Forbidden", {}, None)
        with patch("urllib.request.urlopen", side_effect=perm_err) as mock_open:
            with self.assertRaises(RuntimeError):
                fgm.graphql_request("query{}", {}, "tok", retries=3)
            self.assertEqual(mock_open.call_count, 1)

        rl_err = urllib.error.HTTPError(fgm.GRAPHQL_URL, 403, "RateLimit", {"Retry-After": "1"}, None)
        ok_resp = io.BytesIO(json.dumps({"data": {"ok": True}}).encode("utf-8"))
        with patch("time.sleep") as mock_sleep, patch("urllib.request.urlopen", side_effect=[rl_err, ok_resp]):
            res = fgm.graphql_request("query{}", {}, "tok", retries=3)
            self.assertEqual(res, {"ok": True})
            mock_sleep.assert_called_once_with(1)

    def test_excessive_retry_after_aborts(self) -> None:
        err = urllib.error.HTTPError(fgm.GRAPHQL_URL, 429, "TooMany", {"Retry-After": "999"}, None)
        with patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(RuntimeError):
                fgm.graphql_request("query{}", {}, "tok", retries=3)

    def test_nested_language_pagination_and_other_bucket(self) -> None:
        page1 = {
            "user": {
                "followers": {"totalCount": 5},
                "contributionsCollection": {
                    "totalCommitContributions": 2,
                    "totalPullRequestContributions": 1,
                    "totalIssueContributions": 0,
                    "contributionCalendar": {
                        "totalContributions": 2,
                        "weeks": [{"contributionDays": [{"date": "2026-12-17", "contributionCount": 2}]}],
                    },
                },
                "repositories": {
                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                    "nodes": [
                        {
                            "name": "polyglot",
                            "isArchived": False,
                            "stargazerCount": 2,
                            "languages": {
                                "pageInfo": {"hasNextPage": True, "endCursor": "lc1"},
                                "edges": [
                                    {"size": 500, "node": {"name": "Python", "color": "#3572A5"}},
                                    {"size": 200, "node": {"name": "Go", "color": "#00ADD8"}},
                                    {"size": 100, "node": {"name": "Rust", "color": "#dea584"}},
                                    {"size": 100, "node": {"name": "C", "color": "#555555"}},
                                    {"size": 50, "node": {"name": "Java", "color": "#b07219"}},
                                ],
                            },
                        }
                    ],
                },
            }
        }
        lang_page2 = {
            "repository": {
                "languages": {
                    "pageInfo": {"hasNextPage": False, "endCursor": None},
                    "edges": [{"size": 50, "node": {"name": "Shell", "color": "#89e051"}}],
                }
            }
        }
        with patch("fetch_github_metrics.graphql_request", side_effect=[page1, lang_page2]):
            res = fgm.aggregate_metrics("Shriram0029", "tok", today_str="2026-12-18")
        self.assertEqual(len(res["languages"]), 6)
        self.assertEqual(res["languages"][-1]["name"], "Other")
        self.assertEqual(res["languages"][-1]["bytes"], 50)
        self.assertEqual(res["languages"][-1]["pct"], 5.0)


class TestSchemaAndValidator(unittest.TestCase):
    def test_invalid_metrics_schema_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ga.render_dashboard({"username": "x"}, "dark", ga.THEMES["dark"])

    def test_non_positive_viewbox_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.svg"
            p.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 0 100">' + " " * 80 + "</svg>", encoding="utf-8")
            with self.assertRaises(ValueError):
                vs.validate_svg_file(p)


if __name__ == "__main__":
    unittest.main()
