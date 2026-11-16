#!/usr/bin/env python3
"""Deterministic verification suite for D-1794:
- Four-pillar five-primitive deliverable grounding across the seven core Value,
  Owning, Cooperation, and Governing essays (/blog/who-gets-credit-for-upkeep/,
  /blog/who-should-own-intelligence/, /blog/giving-credit-when-many-hands-build/,
  /blog/hearing-care-not-just-volume/, /blog/how-groups-govern-a-shared-resource/,
  /blog/pooling-orders-without-showing-your-books/,
  /blog/when-pricing-bots-bid-on-public-contracts/, and
  /blog/why-pricing-bots-learn-not-to-compete/).
- Spec 05 unboxed dark-mode and >= 11px SVG typography parity across all nine
  inline SVG explainers in those essays.
- Resolution of the pricing-bot thesis cannibalization pair (< 0.20 overlap).
- Zero humanizer tells, zero register violations, and zero leaked architecture labels.
"""
from __future__ import annotations

import pathlib
import re
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CIN_LOOP_DIR = pathlib.Path(r"E:\CIN\loop")
if str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))

import collaboration_board  # noqa: E402
import humanizer_audit  # noqa: E402
import sitemap_ux_ontology_auditor as auditor  # noqa: E402


TARGET_ROUTES = (
    "/blog/who-gets-credit-for-upkeep/",
    "/blog/who-should-own-intelligence/",
    "/blog/giving-credit-when-many-hands-build/",
    "/blog/hearing-care-not-just-volume/",
    "/blog/how-groups-govern-a-shared-resource/",
    "/blog/pooling-orders-without-showing-your-books/",
    "/blog/when-pricing-bots-bid-on-public-contracts/",
    "/blog/why-pricing-bots-learn-not-to-compete/",
)

TARGET_FILES = (
    SITE_DIR / "content" / "blog" / "who-gets-credit-for-upkeep.html",
    SITE_DIR / "content" / "blog" / "who-should-own-intelligence.html",
    SITE_DIR / "content" / "blog" / "giving-credit-when-many-hands-build.html",
    SITE_DIR / "content" / "blog" / "hearing-care-not-just-volume.html",
    SITE_DIR / "content" / "blog" / "how-groups-govern-a-shared-resource.html",
    SITE_DIR / "content" / "blog" / "pooling-orders-without-showing-your-books.html",
    SITE_DIR / "content" / "blog" / "when-pricing-bots-bid-on-public-contracts.html",
    SITE_DIR / "content" / "blog" / "why-pricing-bots-learn-not-to-compete.html",
)


class ValueAndCommonsEssaysPillarsTests(unittest.TestCase):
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

    def test_02_spec_05_unboxed_dark_mode_and_11px_svg_parity(self) -> None:
        for path in TARGET_FILES:
            raw = path.read_text(encoding="utf-8")
            self.assertIn("<svg", raw, f"{path.name} missing inline SVG explainer")
            self.assertIn(
                "prefers-color-scheme: dark",
                raw,
                f"{path.name} inline SVG explainer must include @media (prefers-color-scheme: dark)",
            )
            self.assertIn("#FAF3EA", raw, f"{path.name} must reference #FAF3EA warm cream")
            self.assertNotIn("border-radius: 18px", raw, f"{path.name} still has legacy boxed border-radius: 18px")
            self.assertNotIn("border-radius: 20px", raw, f"{path.name} still has legacy boxed border-radius: 20px")
            sub_11 = re.findall(r'font-size=["\'](10(?:\.\d+)?|[0-9](?:\.\d+)?)["\']', raw)
            self.assertEqual(
                sub_11,
                [],
                f"{path.name} contains SVG font-size below 11px: {sub_11}",
            )

    def test_03_pricing_bot_cannibalization_resolved(self) -> None:
        blog_pairs = self.report["cannibalization"]["blog_pairs"]
        pricing_pairs = [
            p
            for p in blog_pairs
            if {p["route_a"], p["route_b"]}
            == {
                "/blog/when-pricing-bots-bid-on-public-contracts/",
                "/blog/why-pricing-bots-learn-not-to-compete/",
            }
        ]
        self.assertEqual(
            pricing_pairs,
            [],
            f"Pricing-bot essays still exceed cannibalization threshold: {pricing_pairs}",
        )

    def test_04_humanizer_register_and_anti_leak_invariants(self) -> None:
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
