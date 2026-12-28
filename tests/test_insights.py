import io
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import insights  # noqa: E402

SAMPLE = ROOT / "data" / "sample_reviews.csv"


class InsightsTests(unittest.TestCase):
    def setUp(self):
        self.df = insights.load(SAMPLE)

    def test_load_fills_missing_columns(self):
        df = insights.load(io.StringIO("text\nOrder was late\nLove it\n"))
        self.assertEqual(list(df["review_id"]), ["R001", "R002"])
        self.assertIn("rating", df.columns)

    def test_offline_themes_tag_every_review(self):
        themes, _ = insights.offline_themes(self.df)
        self.assertEqual(len(themes), len(self.df))
        self.assertIn("Late deliveries", set(themes))

    def test_counts_are_computed_not_generated(self):
        themes, _ = insights.offline_themes(self.df)
        summary = insights.summarize(self.df, themes)
        self.assertEqual(summary["reviews"].sum(), len(self.df))
        self.assertAlmostEqual(summary["share"].sum(), 1.0)

    def test_ai_themes_ignore_invented_ids(self):
        fake = {"themes": [{"name": "Ads", "opportunity": "Cap ads", "review_ids": ["R001", "R999"]}]}
        with mock.patch("llm.ask_json", return_value=fake):
            themes, opportunity = insights.ai_themes(self.df, "key")
        self.assertEqual((themes == "Ads").sum(), 1)
        self.assertEqual(opportunity["Ads"], "Cap ads")

    def test_effort_changes_ranking(self):
        themes, opp = insights.offline_themes(self.df)
        plan = insights.backlog(insights.summarize(self.df, themes), opp, 100_000)
        leader = plan.iloc[0]["theme"]
        reranked = insights.rank(plan.assign(effort=[100.0 if t == leader else 1.0 for t in plan["theme"]]))
        self.assertNotEqual(reranked.iloc[0]["theme"], leader)
        self.assertNotIn("Other", set(plan["theme"]))

    def test_app_runs_offline(self):
        from streamlit.testing.v1 import AppTest

        for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            os.environ.pop(name, None)
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
        at.run()
        self.assertFalse(at.exception)
        self.assertTrue(any("Themes" in h.proto.body for h in at.get("html")))  # metric cards are shadcn components


if __name__ == "__main__":
    unittest.main()
