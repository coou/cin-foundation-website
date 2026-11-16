#!/usr/bin/env python3
"""Deterministic verification suite for D-1792:
- Natural pillar coverage across /research/, /blog/, /get-involved/builders/,
  /get-involved/civil-society/, /labs/observatory/, /labs/protocol-inspector/,
  and /labs/shared-horizon/ without Goodhart four-pillar regex stuffing.
- Spec 05 unboxed dark-mode and >= 11px mobile SVG typography on #ex-blog-reading-map,
  #ex-civil-society-defense, #ex-oversight-gap, #ex-research-status, #ex-protocol-stack,
  and #ex-horizon-hexagon.
- Zero humanizer tells, register violations, or internal architecture leaks.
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


NATURAL_ROUTE_PILLARS = {
    "/research/": (
        "sensorium_and_local_vault",
        "one_to_one_personal_agent",
        "dual_private_public_ledgers",
        "collective_heartbeat_and_self_rule",
    ),
    "/blog/": (
        "sensorium_and_local_vault",
        "one_to_one_personal_agent",
        "dual_private_public_ledgers",
        "collective_heartbeat_and_self_rule",
    ),
    "/get-involved/builders/": (
        "sensorium_and_local_vault",
        "dual_private_public_ledgers",
    ),
    "/get-involved/civil-society/": (
        "collective_heartbeat_and_self_rule",
    ),
    "/labs/observatory/": (
        "dual_private_public_ledgers",
    ),
    "/labs/protocol-inspector/": (
        "collective_heartbeat_and_self_rule",
    ),
    "/labs/shared-horizon/": (
        "collective_heartbeat_and_self_rule",
    ),
}

TARGET_FILES = (
    SITE_DIR / "content" / "research.html",
    SITE_DIR / "content" / "blog" / "index.html",
    SITE_DIR / "content" / "get-involved" / "builders.html",
    SITE_DIR / "content" / "get-involved" / "civil-society.html",
    SITE_DIR / "content" / "labs" / "observatory.html",
    SITE_DIR / "content" / "labs" / "protocol-inspector.html",
    SITE_DIR / "content" / "labs" / "shared-horizon.html",
)

RUBRIC_STUFFING_PHRASES = (
    re.compile(r"\bcannot\s+verify\s+physical\s+truth\s+alone\b|\banalog\s+gap\b", re.I),
    re.compile(r"\bundivided\s+loyalty\b", re.I),
    re.compile(r"\bhonest\s+uncertainty\b", re.I),
    re.compile(r"\bprivate\s+ledger\b.*\bpublic\s+ledger\b|\bpublic\s+ledger\b.*\bprivate\s+ledger\b", re.I),
    re.compile(r"\bseparate\s+(?:agent\s+)?network(?:\s+for\s+agents)?\b|\bsecond\s+road\s+for\s+agent", re.I),
    re.compile(r"\bselective\s+disclosure\b", re.I),
    re.compile(r"\bzero-tool\s+(?:airlock|reader)\b|\bphysical\s+airlock\b|\bquarantine\s+reader\b", re.I),
    re.compile(r"\bexpiring\s+capability\s+lease\b", re.I),
    re.compile(r"\bdead-man\s+(?:relay|cutoff|interlock)\b", re.I),
    re.compile(r"\bcapacity-backed\s+mutual[- ]credit\b", re.I),
    re.compile(r"\b(?:40|forty)(?:\s+main)?\s+ai\s+labs?\s+and\s+(?:50|fifty)\s+safety\s+groups?\b", re.I),
    re.compile(r"\bemergent\s+self-rule\b|\bwithout\s+turning\s+it\s+into\s+a\s+currency\b", re.I),
)


class ResearchBlogLabsAndAudiencePillarsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = auditor.audit_site(SITE_DIR)
        cls.by_route = {p["route"]: p for p in cls.report["pages"]}

    def test_01_natural_topic_pillars_without_rubric_stuffing(self) -> None:
        for route, expected_pillars in NATURAL_ROUTE_PILLARS.items():
            self.assertIn(route, self.by_route, f"Missing route {route}")
            pillars = self.by_route[route]["objective_coverage"]["pillars"]
            for pillar_key in expected_pillars:
                self.assertGreater(
                    pillars[pillar_key]["score"],
                    0.0,
                    f"{route} did not cover natural topic pillar {pillar_key}",
                )

        for path in TARGET_FILES:
            raw = path.read_text(encoding="utf-8")
            prose_body = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
            for m in re.finditer(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", prose_body, flags=re.S | re.I):
                blk = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()
                hits = sum(1 for rx in RUBRIC_STUFFING_PHRASES if rx.search(blk))
                self.assertLess(
                    hits,
                    5,
                    f"Goodhart rubric-stuffed block ({hits} checklist phrases) in {path.name}: {blk[:120]}",
                )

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
