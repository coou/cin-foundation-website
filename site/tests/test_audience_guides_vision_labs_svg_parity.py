"""Unit tests verifying Spec 05 dark-mode and 375px mobile SVG parity across
get-involved audience guides, vision.html, and labs/index.html.
"""

from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

GET_INVOLVED_PAGES = (
    CONTENT_DIR / "get-involved" / "index.html",
    CONTENT_DIR / "get-involved" / "everyone.html",
    CONTENT_DIR / "get-involved" / "labs.html",
    CONTENT_DIR / "get-involved" / "policy.html",
    CONTENT_DIR / "get-involved" / "researchers.html",
)

ALL_TARGET_PAGES = (
    *GET_INVOLVED_PAGES,
    CONTENT_DIR / "vision.html",
    CONTENT_DIR / "labs" / "index.html",
)


class AudienceGuidesVisionLabsSvgParityTests(unittest.TestCase):
    def test_01_get_involved_frontmatter_section_and_distinct_ledes(self) -> None:
        ledes: dict[str, str] = {}
        for path in GET_INVOLVED_PAGES:
            raw = path.read_text(encoding="utf-8")
            sec_match = re.search(r"^section:\s*(\S+)\s*$", raw, flags=re.M)
            self.assertIsNotNone(sec_match, f"{path.name} is missing front-matter section")
            self.assertEqual(
                sec_match.group(1),
                "get-involved",
                f"{path.name} must declare section: get-involved",
            )
            lede_match = re.search(r"^lede:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(lede_match, f"{path.name} is missing front-matter lede")
            ledes[path.name] = lede_match.group(1).strip()

        self.assertNotEqual(
            ledes["index.html"],
            ledes["everyone.html"],
            "everyone.html must not duplicate get-involved/index.html lede verbatim",
        )
        self.assertIn("Six everyday habits", lede_text := ledes["everyone.html"])
        self.assertIn("protect your household", lede_text)

    def test_02_spec_05_unboxed_dark_mode_and_11px_svg_parity(self) -> None:
        for path in ALL_TARGET_PAGES:
            raw = path.read_text(encoding="utf-8")
            self.assertIn(
                "prefers-color-scheme: dark",
                raw,
                f"{path.name} inline SVG explainer must include @media (prefers-color-scheme: dark)",
            )
            self.assertNotIn(
                "border-radius: 20px",
                raw,
                f"{path.name} still has legacy boxed border-radius: 20px",
            )
            self.assertNotIn(
                "border-radius: 18px",
                raw,
                f"{path.name} still has legacy boxed border-radius: 18px",
            )
            sub_11 = re.findall(r'font-size=["\'](10(?:\.\d+)?|[0-9](?:\.\d+)?)["\']', raw)
            self.assertEqual(
                sub_11,
                [],
                f"{path.name} contains SVG font-size attribute below 11px: {sub_11}",
            )
            sub_11_css = re.findall(r"font-size:\s*(10(?:\.\d+)?|[0-9](?:\.\d+)?)px", raw)
            self.assertEqual(
                sub_11_css,
                [],
                f"{path.name} contains CSS font-size below 11px: {sub_11_css}",
            )

    def test_03_vision_and_labs_responsive_mobile_svg_at_343px(self) -> None:
        for path, fig_id in (
            (CONTENT_DIR / "vision.html", "ex-five-proposals"),
            (CONTENT_DIR / "labs" / "index.html", "ex-sandbox-safety"),
        ):
            raw = path.read_text(encoding="utf-8")
            fig_m = re.search(
                rf'<figure\b[^>]*id=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"Missing #{fig_id} in {path.name}")
            fig = fig_m.group(1)

            self.assertIn("@media (max-width: 600px)", fig)
            self.assertIn(".diagram-desktop", fig)
            self.assertIn(".diagram-mobile", fig)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
            self.assertEqual(len(svgs), 2, f"Expected desktop + mobile SVGs in {path.name}")
            for svg_xml in svgs:
                if "xmlns=" not in svg_xml:
                    svg_xml = svg_xml.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                root = ET.fromstring(svg_xml)
                self.assertTrue(root.tag.endswith("svg"))

            m_match = re.search(
                r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>.*?</svg>',
                fig,
                flags=re.S,
            )
            self.assertIsNotNone(m_match, f"Missing .diagram-mobile SVG in {path.name}")
            mobile_svg = m_match.group(0)
            vb_match = re.search(
                r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']',
                mobile_svg,
            )
            self.assertIsNotNone(vb_match)
            vb_width = float(vb_match.group(3))
            self.assertLessEqual(vb_width, 330.0)

            font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', mobile_svg)]
            self.assertTrue(len(font_sizes) > 0)
            rendered_min = min(font_sizes) * (343.0 / vb_width)
            self.assertGreaterEqual(
                rendered_min,
                11.0,
                f"{path.name} mobile SVG text renders at {rendered_min:.2f}px < 11px in 343px container",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
