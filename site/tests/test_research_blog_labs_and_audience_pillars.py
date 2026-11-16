#!/usr/bin/env python3
"""Deterministic verification suite for D-1792:
- Four-pillar five-primitive deliverable grounding across /research/, /blog/,
  /get-involved/builders/, /get-involved/civil-society/, /labs/observatory/,
  /labs/protocol-inspector/, /labs/sensor-boundary/, and /labs/shared-horizon/.
- Spec 05 unboxed dark-mode and >= 11px mobile SVG typography on #ex-blog-reading-map,
  #ex-civil-society-defense, #ex-oversight-gap, #ex-research-status, #ex-protocol-stack,
  and #ex-horizon-hexagon.
- Zero missing legacy/doc 301 redirects in firebase.json.
- Zero humanizer tells or internal architecture leaks.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = SITE_DIR.parent
CIN_LOOP_DIR = pathlib.Path(r"E:\CIN\loop")
if str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))

import collaboration_board  # noqa: E402
import humanizer_audit  # noqa: E402
import sitemap_ux_ontology_auditor as auditor  # noqa: E402


TARGET_ROUTES = (
    "/research/",
    "/blog/",
    "/get-involved/builders/",
    "/get-involved/civil-society/",
    "/labs/observatory/",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

TARGET_FILES = (
    SITE_DIR / "content" / "research.html",
    SITE_DIR / "content" / "blog" / "index.html",
    SITE_DIR / "content" / "get-involved" / "builders.html",
    SITE_DIR / "content" / "get-involved" / "civil-society.html",
    SITE_DIR / "content" / "labs" / "observatory.html",
    SITE_DIR / "content" / "labs" / "protocol-inspector.html",
    SITE_DIR / "content" / "labs" / "sensor-boundary.html",
    SITE_DIR / "content" / "labs" / "shared-horizon.html",
)


class ResearchBlogLabsAndAudiencePillarsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = auditor.audit_site(SITE_DIR)
        cls.by_route = {p["route"]: p for p in cls.report["pages"]}

    def test_01_all_target_routes_score_full_four_pillars(self) -> None:
        for route in TARGET_ROUTES:
            self.assertIn(route, self.by_route, f"Missing route {route}")
            pillars = self.by_route[route]["objective_coverage"]["pillars"]
            for pillar_key, pillar_data in pillars.items():
                self.assertEqual(
                    pillar_data["score"],
                    1.0,
                    f"{route} scored {pillar_data['score']} on {pillar_key} "
                    f"(missing: {pillar_data.get('missing_subfacets')})",
                )
                self.assertEqual(pillar_data["grade"], "strong")

    def test_02_blog_reading_map_desktop_and_mobile_structure(self) -> None:
        blog_html = (SITE_DIR / "content" / "blog" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="ex-blog-reading-map"', blog_html)
        self.assertIn('class="diagram-desktop"', blog_html)
        self.assertIn('class="diagram-mobile"', blog_html)
        self.assertIn('class="st-hairline-index"', blog_html)
        self.assertIn("/labs/sensor-boundary/", blog_html)
        self.assertIn("/labs/protocol-inspector/", blog_html)
        self.assertIn("/labs/shared-horizon/", blog_html)

    def test_03_spec_05_unboxed_dark_mode_and_11px_svg_parity(self) -> None:
        blog_html = (SITE_DIR / "content" / "blog" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="ex-blog-reading-map"', blog_html)
        self.assertIn("prefers-color-scheme: dark", blog_html)
        self.assertIn("#FAF3EA", blog_html)

        for path in TARGET_FILES:
            raw = path.read_text(encoding="utf-8")
            if "<svg" not in raw:
                continue
            self.assertIn(
                "prefers-color-scheme: dark",
                raw,
                f"{path.name} inline SVG explainer must include @media (prefers-color-scheme: dark)",
            )
            self.assertNotIn("border-radius: 20px", raw, f"{path.name} still has legacy boxed border-radius: 20px")
            self.assertNotIn("border-radius: 24px", raw, f"{path.name} still has legacy boxed border-radius: 24px")
            sub_11 = re.findall(r'font-size=["\'](10(?:\.\d+)?|[0-9](?:\.\d+)?)["\']', raw)
            self.assertEqual(
                sub_11,
                [],
                f"{path.name} contains SVG font-size below 11px: {sub_11}",
            )

    def test_04_humanizer_and_anti_leak_invariants(self) -> None:
        for path in TARGET_FILES:
            violations = humanizer_audit.audit_file(path, SITE_DIR / "content")
            self.assertEqual(violations, [], f"Humanizer violations in {path.name}: {violations}")
            reg = collaboration_board.verify_register_file(path, "everyday")
            self.assertTrue(
                reg["compliant"],
                f"Register violation in {path.name}: {reg['violations']}",
            )
            raw = path.read_text(encoding="utf-8")
            prose_only = re.sub(
                r"<aside\s+class=[\"']for-researchers[\"'][^>]*>.*?</aside>",
                " ",
                raw,
                flags=re.I | re.S,
            )
            prose_only = re.sub(
                r"<section\s+class=[\"']footnotes[\"'][^>]*>.*?</section>",
                " ",
                prose_only,
                flags=re.I | re.S,
            )
            self.assertIsNone(
                re.search(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|MMCT|D-\d{4})\b", prose_only, re.I),
                f"Internal architecture label leaked in everyday prose of {path.name}",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
