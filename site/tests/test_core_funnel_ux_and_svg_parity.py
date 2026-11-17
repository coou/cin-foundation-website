"""Regression tests for core visitor-funnel 4-pillar prose parity
and Spec 05 SVG dark-mode + >=11px typography floor across core/utility pages."""
from __future__ import annotations

import pathlib
import re
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))

from scripts import prose

CONTENT_DIR = SITE_DIR / "content"

CORE_SVG_PAGES = (
    "index.html",
    "vision.html",
    "about/index.html",
    "about/principles.html",
    "about/others.html",
    "research.html",
    "labs/index.html",
    "privacy.html",
    "support.html",
    "blog/open-problems-we-would-love-help-with.html",
)


class CoreFunnelUxAndSvgParityTests(unittest.TestCase):
    def test_core_svg_pages_enforce_dark_mode_and_11px_typography_floor(self) -> None:
        for rel in CORE_SVG_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("<svg", raw, f"Expected inline SVG in {rel}")
            self.assertIn(
                "prefers-color-scheme: dark",
                raw,
                f"Expected dark-mode CSS parity for SVG explainer in {rel}",
            )
            font_sizes = [
                float(m.group(1))
                for m in re.finditer(r"font-size\s*[:=]\s*[\"']?(\d+(?:\.\d+)?)(?:px)?", raw)
            ]
            sub_11 = [fs for fs in font_sizes if 5.0 < fs < 11.0]
            self.assertEqual(
                sub_11,
                [],
                f"{rel} contains sub-11px font sizes in SVG/explainer styles: {sub_11}",
            )

    def test_about_workshop_explainer_has_responsive_mobile_svg(self) -> None:
        raw = (CONTENT_DIR / "about/index.html").read_text(encoding="utf-8")
        self.assertIn('id="ex-independent-workshop"', raw)
        self.assertIn('class="diagram-desktop"', raw)
        self.assertIn('class="diagram-mobile"', raw)
        self.assertNotIn("KEEPING PEOPLE IN THE LOOP", (CONTENT_DIR / "index.html").read_text(encoding="utf-8"))

    def test_updated_funnel_pages_pass_anti_rubric_stuffing_and_leak_gates(self) -> None:
        for rel in ("index.html", "vision.html", "about/index.html", "about/principles.html", "research.html", "labs/index.html"):
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertEqual(prose.stuffed_blocks_for(raw), [], f"Rubric-stuffed block in {rel}")
            m = prose.measure(raw, name=rel)
            self.assertEqual(m["internal_leak"], 0, f"Internal leak in {rel}")
            self.assertEqual(m["rubric_stuffing"], 0, f"Rubric stuffing in {rel}")


if __name__ == "__main__":
    unittest.main()
