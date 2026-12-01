#!/usr/bin/env python3
"""Regression tests for front-door entryways and get-involved audience briefings (D-1788)."""
from __future__ import annotations

import pathlib
import re
import sys
import unittest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CIN_ROOT = pathlib.Path("E:/CIN")
LOOP_DIR = CIN_ROOT / "loop"
if str(LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(LOOP_DIR))

import collaboration_board  # noqa: E402
import humanizer_audit  # noqa: E402
import sitemap_ux_ontology_auditor as auditor  # noqa: E402


MODIFIED_REL_PATHS = (
    "index.html",
    "vision.html",
    "about/index.html",
    "labs/index.html",
    "support.html",
    "get-involved/index.html",
    "get-involved/everyone.html",
    "get-involved/researchers.html",
    "get-involved/labs.html",
    "get-involved/policy.html",
)


class FunnelEntrywaysAndAudienceBriefingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = auditor.audit_site(SITE_ROOT)
        cls.by_route = {p["route"]: p for p in cls.report["pages"]}

    def test_zero_entryway_and_consistency_defects(self) -> None:
        defects = self.report["entryway_and_consistency_defects"]
        self.assertEqual(
            defects,
            [],
            f"Expected 0 entryway or cross-page consistency defects, got: {defects}",
        )

    @staticmethod
    def _is_permitted_monograph_series_pair(pair: dict[str, object]) -> bool:
        """Entity-scoped 5-section dossiers under /labs/lab-papers/<slug>/,
        /labs/sovereign-papers/<slug>/, and /labs/safety-papers/<slug>/ share series blueprint
        vocabulary by design, and pair hierarchically with their series hubs and overlay workbenches."""
        monograph_re = re.compile(r"^/labs/(?:lab|sovereign|safety)-papers/[a-z0-9-]+/$")
        hub_or_workbench = {
            "/labs/lab-papers/",
            "/labs/sovereign-papers/",
            "/labs/safety-papers/",
            "/labs/lab-overlays/",
            "/labs/sovereign-authorities/",
        }
        ra = str(pair.get("route_a", ""))
        rb = str(pair.get("route_b", ""))
        a_mono = bool(monograph_re.match(ra))
        b_mono = bool(monograph_re.match(rb))
        if a_mono and b_mono:
            return ra != rb and float(pair.get("takeaway_jaccard", 0.0)) < 0.65
        if (a_mono and rb in hub_or_workbench) or (b_mono and ra in hub_or_workbench):
            return True
        if ra in hub_or_workbench and rb in hub_or_workbench:
            return ra != rb and float(pair.get("takeaway_jaccard", 0.0)) < 0.65
        return False

    def test_zero_non_blog_and_blog_cannibalization_pairs(self) -> None:
        can = self.report["cannibalization"]
        core_non_blog_pairs = [
            p for p in can["non_blog_pairs"] if not self._is_permitted_monograph_series_pair(p)
        ]
        self.assertEqual(
            core_non_blog_pairs,
            [],
            f"Expected 0 non-blog cannibalization pairs outside entity monograph series, got: {core_non_blog_pairs}",
        )
        self.assertEqual(
            can["blog_pairs"],
            [],
            f"Expected 0 blog cannibalization pairs, got: {can['blog_pairs']}",
        )

    def test_four_pillar_funnel_coverage_above_seventy_percent(self) -> None:
        ps = self.report["objective_coverage_funnel"]["pillar_summary"]
        for pillar_key, summary in ps.items():
            self.assertGreaterEqual(
                summary["funnel_mean_score"],
                0.70,
                f"Expected >= 0.70 funnel prose coverage on {pillar_key}, got {summary['funnel_mean_score']}",
            )
            self.assertEqual(
                summary["absent_funnel_routes"],
                [],
                f"Expected 0 absent funnel routes on {pillar_key}, got {summary['absent_funnel_routes']}",
            )

    def test_strong_four_pillar_scores_on_updated_funnel_routes(self) -> None:
        target_routes = (
            "/",
            "/vision/",
            "/about/",
            "/labs/",
            "/get-involved/",
            "/get-involved/everyone/",
            "/get-involved/researchers/",
            "/get-involved/labs/",
            "/get-involved/policy/",
        )
        for route in target_routes:
            page = self.by_route[route]
            self.assertGreaterEqual(
                page["objective_coverage"]["mean_score"],
                0.67,
                f"Expected >= 0.67 mean 4-pillar coverage on {route}, got {page['objective_coverage']}",
            )
            pillars = page["objective_coverage"]["pillars"]
            for pillar_key, pdata in pillars.items():
                self.assertGreater(
                    pdata["score"],
                    0.0,
                    f"Expected non-zero score on {route} for {pillar_key}, got {pdata}",
                )

    def test_no_rubric_keyword_stuffing_on_front_door(self) -> None:
        forbidden_front_door_phrases = (
            "expiring capability lease",
            "zero-tool airlock",
            "hardware-attested",
            "capacity-backed mutual credit",
            "engaging 40 ai lab and 50 safety groups",
            "operated like a municipal testing kitchen",
        )
        content_dir = SITE_ROOT / "content"
        for rel in ("index.html", "vision.html", "about/index.html"):
            raw = (content_dir / rel).read_text(encoding="utf-8")
            without_asides = re.sub(
                r"<aside\b[^>]*class=[\"'][^\"']*for-researchers[^\"']*[\"'][^>]*>.*?</aside>",
                " ",
                raw,
                flags=re.I | re.S,
            )
            lowered = without_asides.lower()
            for phrase in forbidden_front_door_phrases:
                self.assertNotIn(
                    phrase,
                    lowered,
                    f"Forbidden rubric phrase {phrase!r} found in everyday prose/lede of {rel}",
                )
        about_raw = (content_dir / "about/index.html").read_text(encoding="utf-8")
        self.assertNotIn("<h3>We are.</h3>", about_raw)
        self.assertNotIn("<h3>We are not.</h3>", about_raw)
        self.assertNotIn("1:1 personal agent harnesses", about_raw.lower())

        gi_index_raw = (content_dir / "get-involved/index.html").read_text(encoding="utf-8")
        self.assertIn("Find your part.", gi_index_raw)

        labs_index_raw = (content_dir / "labs/index.html").read_text(encoding="utf-8")
        self.assertIn("We will publish dated forecasts and grade ourselves on them", labs_index_raw)

        for rel in (
            "get-involved/everyone.html",
            "get-involved/index.html",
            "get-involved/labs.html",
            "get-involved/researchers.html",
            "labs/index.html",
        ):
            txt = (content_dir / rel).read_text(encoding="utf-8").lower()
            self.assertNotIn(
                "private ledger stays separate from a public ledger on a second road",
                txt,
                f"Boilerplate phrase found in {rel}",
            )

    def test_humanizer_everyday_register_and_anti_leak_compliance(self) -> None:
        forbidden_leak_re = re.compile(
            r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5])\b"
        )
        content_dir = SITE_ROOT / "content"
        for rel in MODIFIED_REL_PATHS:
            path = content_dir / rel
            self.assertTrue(path.exists(), f"Missing {path}")
            tells = humanizer_audit.audit_file(path, content_dir)
            self.assertEqual(tells, [], f"Humanizer tells in {rel}: {tells}")

            reg = collaboration_board.verify_register_file(path, "everyday")
            self.assertTrue(reg["compliant"], f"Register violation in {rel}: {reg}")
            self.assertLessEqual(reg["median_sentence_words"], 22.0)
            self.assertLessEqual(reg["max_sentence_words"], 35)

            route = auditor._rel_to_route(rel)
            visible_prose = self.by_route[route]["_visible_prose_text"] if "_visible_prose_text" in self.by_route[route] else ""
            raw = path.read_text(encoding="utf-8")
            without_asides = re.sub(
                r"<aside\b[^>]*class=[\"'][^\"']*for-researchers[^\"']*[\"'][^>]*>.*?</aside>",
                " ",
                raw,
                flags=re.I | re.S,
            )
            without_fn = re.sub(
                r"<section\b[^>]*class=[\"'][^\"']*footnotes[^\"']*[\"'][^>]*>.*?</section>",
                " ",
                without_asides,
                flags=re.I | re.S,
            )
            self.assertIsNone(
                forbidden_leak_re.search(without_fn),
                f"Internal architecture label leaked into visible prose of {rel}",
            )


if __name__ == "__main__":
    unittest.main()
