#!/usr/bin/env python3
"""Unit tests for /labs/observatory/ Spec 05 mobile/dark-mode SVG parity,
candidate 12-to-24-month Signpost & Brier Calibration Workbench, five-primitive
grounding, and forward navigation.
"""
from __future__ import annotations

import json
import pathlib
import re
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
OBS_HTML = SITE_DIR / "content" / "labs" / "observatory.html"
SITE_JS = SITE_DIR / "assets" / "js" / "site.js"
DIST_OBS_HTML = SITE_DIR / "dist" / "labs" / "observatory" / "index.html"


class ObservatoryWorkbenchAndSvgParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = OBS_HTML.read_text(encoding="utf-8")
        cls.js = SITE_JS.read_text(encoding="utf-8")
        m = re.search(
            r'<figure\b[^>]*id="ex-oversight-gap"[^>]*>(.*?)</figure>',
            cls.raw,
            flags=re.S,
        )
        assert m is not None, "Missing #ex-oversight-gap in observatory.html"
        cls.fig = m.group(1)

    def test_spec05_dark_mode_and_dual_responsive_svgs(self) -> None:
        """#ex-oversight-gap must enforce Spec 05 planar hairlines, dark-mode SVG overrides, dual SVGs, >=11px fonts, <28 text nodes, and <=310px mobile bounds."""
        self.assertIn("border-radius: 0", self.fig)
        self.assertIn("@media (prefers-color-scheme: dark)", self.fig)
        self.assertIn("#8FD4B6", self.fig)
        self.assertIn("#F09D82", self.fig)
        self.assertIn('rect[fill="#FAF3EA"]', self.fig)
        self.assertIn('text[fill="#131014"]', self.fig)
        self.assertIn("@media (max-width: 640px)", self.fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", self.fig, flags=re.S)
        self.assertEqual(len(svgs), 2, "Must provide both .diagram-desktop and .diagram-mobile SVGs")

        for svg_str in svgs:
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28, f"SVG exceeds 28 text nodes ({len(text_nodes)})")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"SVG font-size {fs} < 11px")

        mobile_root = ET.fromstring(svgs[1])
        self.assertIn("diagram-mobile", mobile_root.attrib.get("class", ""))
        for text_el in mobile_root.iter():
            if not text_el.tag.endswith("text"):
                continue
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = (
                x + (est_width / 2)
                if anchor == "middle"
                else (x if anchor == "end" else x + est_width)
            )
            self.assertLessEqual(
                right_edge,
                310.0,
                f"Mobile SVG text '{content}' overflows card (right_edge={right_edge:.1f})",
            )

    def test_candidate_signposts_dom_and_domain_parity(self) -> None:
        """DOM cards must expose 8 candidate 2027-2028 signposts across 4 domains with zero <script> tags."""
        self.assertNotIn("<script", self.raw)
        self.assertIn('data-brier-coin-flip="0.25"', self.raw)
        card_matches = re.findall(
            r'<div class="obs-signpost-card"[^>]*data-signpost="([^"]+)"[^>]*data-domain="([^"]+)"[^>]*data-prior="([0-9.]+)"',
            self.raw,
        )
        self.assertEqual(len(card_matches), 8)
        domains_seen = {dom for _, dom, _ in card_matches}
        self.assertEqual(domains_seen, {"horizon", "sensor", "loyalty", "commons"})
        for sp_id, _, prior_s in card_matches:
            pr = float(prior_s)
            self.assertGreater(pr, 0.0, sp_id)
            self.assertLess(pr, 1.0, sp_id)

        times = re.findall(r'<time datetime="(\d{4}-\d{2}-\d{2})">', self.raw)
        self.assertEqual(len(times), 8)
        for dt_str in times:
            self.assertTrue(dt_str.startswith(("2027-", "2028-")), dt_str)

        # Honest status: candidate signposts in pre-registration, never claiming Live · Scored
        self.assertNotIn("Live · Scored", self.raw)
        self.assertIn("active pre-registration review", self.raw)

    def test_brier_grader_and_progressive_js_wiring(self) -> None:
        """Brier calibration workbench and site.js must wire accessible controls with zero unsafe JS."""
        for elem_id in (
            "obs-ledger-panel",
            "obs-ledger-status",
            "obs-brier-inspector",
            "obs-brier-slider-slot",
            "obs-brier-marker",
            "obs-brier-score-val",
            "obs-brier-readout",
        ):
            self.assertIn(f'id="{elem_id}"', self.raw, f"Missing #{elem_id} in observatory.html")

        for js_token in (
            'document.getElementById("obs-ledger-panel")',
            ".obs-signpost-card[data-signpost]",
            "obs-brier-range",
            "obs-sp-grade-btn",
            "syncObsBrierUI",
            "syncObsFilterUI",
        ):
            self.assertIn(js_token, self.js, f"Missing {js_token} in site.js")

        self.assertNotIn(".innerHTML", self.js)
        self.assertNotIn("fetch(", self.js)

    def test_five_primitive_citations_and_forward_cta_row(self) -> None:
        """Observatory must cite primary sources across all five primitives and provide a forward .cta-row."""
        for expected in (
            "https://doi.org/10.1145/3176402",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://arxiv.org/abs/2606.02965",
            "https://lawreview.law.ucdavis.edu/archives/49/4/information-fiduciaries-and-first-amendment",
            "https://doi.org/10.1145/365230.365252",
            "https://doi.org/10.1257/aer.100.3.641",
            "https://doi.org/10.1016/j.jebo.2009.06.002",
            'href="/labs/sensor-boundary/"',
            'href="/labs/shared-horizon/"',
        ):
            self.assertIn(expected, self.raw, f"Missing expected citation or forward CTA: {expected}")

        if DIST_OBS_HTML.exists():
            dist_txt = DIST_OBS_HTML.read_text(encoding="utf-8")
            self.assertIn('id="obs-ledger-panel"', dist_txt)
            self.assertIn('class="diagram-mobile"', dist_txt)


if __name__ == "__main__":
    unittest.main()
