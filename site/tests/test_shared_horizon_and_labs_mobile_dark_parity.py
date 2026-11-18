#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity and
the personal-boundaries coalition case across /labs/shared-horizon/ and /labs/.
"""

from pathlib import Path
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
SH_HTML = SITE_ROOT / "content" / "labs" / "shared-horizon.html"
LABS_HTML = SITE_ROOT / "content" / "labs" / "index.html"
DIST_SH_HTML = SITE_ROOT / "dist" / "labs" / "shared-horizon" / "index.html"
DIST_LABS_HTML = SITE_ROOT / "dist" / "labs" / "index.html"

CANONICAL_ROLES = ("citizen", "official", "researcher", "lab", "builder", "civil-society")


class SharedHorizonAndLabsMobileDarkParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sh_raw = SH_HTML.read_text(encoding="utf-8")
        cls.labs_raw = LABS_HTML.read_text(encoding="utf-8")
        cls.hex_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-horizon-hexagon["\'][^>]*>(.*?)</figure>',
            cls.sh_raw,
            re.DOTALL,
        )
        cls.sandbox_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-sandbox-safety["\'][^>]*>(.*?)</figure>',
            cls.labs_raw,
            re.DOTALL,
        )
        cls.case_match = re.search(
            r"<h2>Case study: personal boundaries and shared work</h2>(.*?)(?=<aside\b[^>]*class=[\"']for-researchers[\"'])",
            cls.sh_raw,
            re.DOTALL,
        )

    @staticmethod
    def _parse_svg(svg_str: str) -> ET.Element:
        xml_src = (
            svg_str
            if "xmlns=" in svg_str
            else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        )
        return ET.fromstring(xml_src)

    def _assert_dual_spec05_svgs(self, fig_content: str, expected_mobile_vb: str):
        self.assertIn("border-radius: 0", fig_content)
        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn("@media (max-width: 640px)", fig_content)
        for token in ("#221F2A", "#EDE6DC", "#8FD4B6", "#F09D82"):
            self.assertIn(token, fig_content, f"Missing dark-mode token {token}")

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Must provide both .diagram-desktop and .diagram-mobile SVGs")

        roots = [self._parse_svg(s) for s in svgs]
        for svg_str, root in zip(svgs, roots):
            self.assertEqual(root.attrib.get("role"), "img")
            title_el = root.find("{http://www.w3.org/2000/svg}title")
            if title_el is None:
                title_el = root.find("title")
            desc_el = root.find("{http://www.w3.org/2000/svg}desc")
            if desc_el is None:
                desc_el = root.find("desc")
            self.assertIsNotNone(title_el)
            self.assertIsNotNone(desc_el)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28, f"SVG exceeds 28 text nodes ({len(text_nodes)})")
            for fs in re.findall(r'font-size[:=]\s*["\']?([0-9.]+)', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"SVG font-size {fs} < 11px")

        desktop_root, mobile_root = roots
        self.assertIn("diagram-desktop", desktop_root.attrib.get("class", ""))
        self.assertIn("diagram-mobile", mobile_root.attrib.get("class", ""))
        self.assertEqual(mobile_root.attrib.get("viewBox"), expected_mobile_vb)

        for text_el in mobile_root.iter():
            if not text_el.tag.endswith("text"):
                continue
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.56)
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
        return desktop_root, mobile_root

    def test_shared_horizon_hexagon_dual_svg_and_interactive_roles(self):
        """#ex-horizon-hexagon must provide Spec 05 desktop + mobile SVGs with all 6 interactive .sh-node roles."""
        self.assertIsNotNone(self.hex_match, "Missing #ex-horizon-hexagon in shared-horizon.html")
        desktop_root, mobile_root = self._assert_dual_spec05_svgs(
            self.hex_match.group(1), "0 0 330 436"
        )
        for root_name, root in (("desktop", desktop_root), ("mobile", mobile_root)):
            roles_found = {
                el.attrib.get("data-role")
                for el in root.iter()
                if "sh-node" in el.attrib.get("class", "")
            }
            self.assertEqual(
                roles_found,
                set(CANONICAL_ROLES),
                f"{root_name} SVG must expose all 6 interactive .sh-node data-role targets",
            )

    def test_labs_index_sandbox_safety_dual_svg_and_dark_mode(self):
        """#ex-sandbox-safety on /labs/ must provide Spec 05 desktop + mobile SVGs and full dark-mode rect/text overrides."""
        self.assertIsNotNone(self.sandbox_match, "Missing #ex-sandbox-safety in labs/index.html")
        fig_content = self.sandbox_match.group(1)
        self._assert_dual_spec05_svgs(fig_content, "0 0 330 620")
        self.assertIn('rect[fill="#FAF3EA"]', fig_content)
        self.assertIn('text[fill="#131014"]', fig_content)

    def test_case_study_voice_and_humanizer_compliance(self):
        """Personal-boundaries case study prose must obey <= 22 median words, 0 > 35 words, and 0 internal leaks."""
        self.assertIsNotNone(
            self.case_match,
            "Missing 'Case study: personal boundaries and shared work' in shared-horizon.html",
        )
        raw_section = self.case_match.group(1)
        clean = re.sub(r"<sup>.*?</sup>", "", raw_section, flags=re.DOTALL)
        clean = re.sub(r"<[^>]+>", " ", clean)
        clean = re.sub(r"\s+", " ", clean).strip()
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
        lengths = [len(s.split()) for s in sentences]
        self.assertGreaterEqual(len(lengths), 8)
        self.assertLessEqual(statistics.median(lengths), 22.0)
        self.assertLessEqual(max(lengths), 35)
        self.assertNotIn("\u2014", raw_section)
        for forbidden in ("Base Thesis", "Markov blanket", "exocortex", "Private Ledger", "Public Ledger"):
            self.assertNotIn(forbidden.lower(), clean.lower())

    def test_researcher_grounding_and_preserved_invariants(self):
        """Shared Horizon must cite verified audience-boundary and contextual-integrity sources while preserving deck invariants."""
        for expected in (
            "https://arxiv.org/abs/2608.17148",
            "https://arxiv.org/abs/2611.08284",
            "https://arxiv.org/abs/2405.05175",
            "https://doi.org/10.1145/3359591.3359737",
            "https://doi.org/10.1257/aer.100.3.641",
            "https://doi.org/10.1145/3176402",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "over 850 verified real-world moves and encounters",
        ):
            self.assertIn(expected, self.sh_raw, f"Missing expected content in shared-horizon.html: {expected}")
        self.assertEqual(self.sh_raw.count("Evidence grade A"), 6)

    def test_built_dist_includes_mobile_and_dark_upgrades(self):
        """Built dist pages must contain the mobile SVG titles and dark-mode overrides."""
        if DIST_SH_HTML.exists():
            dist_sh = DIST_SH_HTML.read_text(encoding="utf-8")
            self.assertIn('id="ex-horizon-hexagon-m-title"', dist_sh)
            self.assertIn("Case study: personal boundaries and shared work", dist_sh)
        if DIST_LABS_HTML.exists():
            dist_labs = DIST_LABS_HTML.read_text(encoding="utf-8")
            self.assertIn('id="ex-sandbox-safety-m-title"', dist_labs)
            self.assertIn('rect[fill="#FAF3EA"]', dist_labs)


if __name__ == "__main__":
    unittest.main()
