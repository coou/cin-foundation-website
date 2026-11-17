#!/usr/bin/env python3
"""Unit tests for /labs/ (site/content/labs/index.html) UX, Spec 05 dark-mode/mobile
SVG parity on #ex-sandbox-safety, and 15 sandbox lessons including omission-fraud
affirmative disclosure gates and analog-hole sensor corroboration + abstention.
"""
from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
LABS_HTML = SITE_DIR / "content" / "labs" / "index.html"
DIST_LABS_HTML = SITE_DIR / "dist" / "labs" / "index.html"


class LabsIndexUxAndSandboxSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = LABS_HTML.read_text(encoding="utf-8")
        m = re.search(
            r'<figure\b[^>]*id="ex-sandbox-safety"[^>]*>(.*?)</figure>',
            cls.raw,
            flags=re.S,
        )
        assert m is not None, "Missing #ex-sandbox-safety in labs/index.html"
        cls.fig = m.group(1)

    def test_top_workbench_cards_include_sensor_and_protocol_benches(self) -> None:
        """Top .cols workbench grid on /labs/ must expose all interactive labs directly."""
        cols_m = re.search(r'<div class="cols reveal"[^>]*>(.*?)</div>', self.raw, flags=re.S)
        self.assertIsNotNone(cols_m, "Missing top .cols workbench grid in labs/index.html")
        cols_html = cols_m.group(1)
        for href in (
            "/labs/shared-horizon/",
            "/labs/observatory/",
            "/labs/sensor-boundary/",
            "/labs/protocol-inspector/",
            "#simulations-findings",
        ):
            self.assertIn(f'href="{href}"', cols_html, f"Missing {href} card in top /labs/ grid")

    def test_spec05_dark_mode_and_dual_responsive_svgs(self) -> None:
        """#ex-sandbox-safety must enforce Spec 05 planar hairlines, dark-mode SVG overrides, dual SVGs, >=11px fonts, <28 text nodes, and <=310px mobile bounds."""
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
            xml_src = (
                svg_str
                if "xmlns=" in svg_str
                else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            root = ET.fromstring(xml_src)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28, f"SVG exceeds 28 text nodes ({len(text_nodes)})")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"SVG font-size {fs} < 11px")

        mobile_xml = (
            svgs[1]
            if "xmlns=" in svgs[1]
            else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        )
        mobile_root = ET.fromstring(mobile_xml)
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

    def test_fifteen_lessons_and_primary_source_citations(self) -> None:
        """Sandbox section must include 15 lessons, 20 researcher mechanisms, and verified citations for FraudBench, Fu & Xu, RATS, and Informed Abstention."""
        self.assertIn("<h3>Fifteen lessons from our sandbox</h3>", self.raw)
        self.assertIn("We evaluate twenty structural mechanisms in our testbed:", self.raw)
        for expected in (
            "14. Silence costs more than truth; affirmative gates catch what models leave out.",
            "15. A digital signature proves who signed a reading, never whether the physical room was faked.",
            "https://arxiv.org/abs/2611.12167",
            "https://doi.org/10.1145/3176402",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://arxiv.org/abs/2606.02965",
        ):
            self.assertIn(expected, self.raw, f"Missing expected content or citation: {expected}")

        if DIST_LABS_HTML.exists():
            dist_txt = DIST_LABS_HTML.read_text(encoding="utf-8")
            self.assertIn("Fifteen lessons from our sandbox", dist_txt)
            self.assertIn('id="sensor-wind-tunnel"', dist_txt)


if __name__ == "__main__":
    unittest.main()
