"""Regression tests for Canon and Observatory Spec 05 SVG dark-mode/mobile parity,
zero legacy callout boxes, and Base Thesis five-primitive + post-transduction humility foundations."""
from __future__ import annotations

import pathlib
import re
import sys
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))

from scripts import prose

CONTENT_DIR = SITE_DIR / "content"

CANON_OBSERVATORY_PAGES = (
    "about/governance.html",
    "about/founder.html",
    "corrections.html",
    "labs/observatory.html",
)

BASE_THESIS_CITATION_MARKERS = (
    "10.1145/3176402",
    "rfc9334",
    "rfc9943",
    "C2PA_Specification.html",
    "10.1145/365230.365252",
    "10.1098/rsif.2013.0475",
    "information-fiduciaries-and-first-amendment",
    "10.1257/aer.100.3.641",
)


class CanonObservatorySpec05AndBaseThesisTests(unittest.TestCase):
    def test_dark_mode_tokens_and_dual_responsive_svgs(self) -> None:
        for rel in CANON_OBSERVATORY_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("prefers-color-scheme: dark", raw, f"Missing dark-mode CSS in {rel}")
            self.assertIn("#8FD4B6", raw, f"Missing #8FD4B6 sage dark-mode token in {rel}")
            self.assertIn("#F09D82", raw, f"Missing #F09D82 clay dark-mode token in {rel}")
            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", raw, flags=re.S)
            self.assertGreaterEqual(len(svgs), 2, f"Expected dual desktop/mobile SVGs in {rel}")
            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.tag, "svg")
                for elem in root.iter():
                    self.assertNotIn("style", elem.attrib, f"Inline style= found in SVG of {rel}")
                    fs = elem.attrib.get("font-size")
                    if fs is not None:
                        val = float(re.sub(r"[^0-9.]", "", fs))
                        self.assertGreaterEqual(val, 11.0, f"Sub-11px SVG font-size {fs} in {rel}")

    def test_zero_legacy_callout_boxes_and_zero_em_dashes(self) -> None:
        for rel in CANON_OBSERVATORY_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn('<div class="callout">', raw, f"Legacy div.callout remaining in {rel}")
            self.assertNotIn("—", raw, f"Em-dash found in {rel}")

    def test_base_thesis_five_primitive_citations_and_anti_leak_gate(self) -> None:
        for rel in CANON_OBSERVATORY_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for marker in BASE_THESIS_CITATION_MARKERS:
                self.assertIn(marker, raw, f"Missing Base Thesis source marker {marker} in {rel}")
            m = prose.measure(raw, name=rel)
            self.assertEqual(m["internal_leak"], 0, f"Internal label leak in {rel}")
            self.assertEqual(m["rubric_stuffing"], 0, f"Rubric stuffing in {rel}")


if __name__ == "__main__":
    unittest.main()
