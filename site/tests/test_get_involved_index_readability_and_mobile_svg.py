"""Tests for get-involved hub page readability, responsive mobile SVG explainer, and voice compliance."""

import os
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE.parent
INDEX_HTML = SITE_ROOT / "content" / "get-involved" / "index.html"


class TestGetInvolvedIndexReadabilityAndMobileSvg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not INDEX_HTML.is_file():
            raise FileNotFoundError(f"Missing {INDEX_HTML}")
        cls.content = INDEX_HTML.read_text(encoding="utf-8")

    def test_get_involved_index_exists_and_loads(self):
        self.assertTrue(len(self.content) > 1000)
        self.assertIn("Find your part.", self.content)
        self.assertIn("How the five roles reinforce each other", self.content)
        self.assertIn("Where things honestly stand", self.content)
        # Check links to all six paths
        self.assertIn("/get-involved/policy/", self.content)
        self.assertIn("/get-involved/researchers/", self.content)
        self.assertIn("/get-involved/labs/", self.content)
        self.assertIn("/get-involved/builders/", self.content)
        self.assertIn("/get-involved/civil-society/", self.content)
        self.assertIn("/get-involved/everyone/", self.content)

    def test_desktop_and_mobile_svg_presence_and_accessibility(self):
        """Explainer must contain both desktop and mobile SVGs with accessible titles and descriptions."""
        match = re.search(r'<figure class="explainer" id="ex-five-roles-cycle">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-five-roles-cycle explainer figure")
        fig = match.group(0)

        # Desktop SVG
        self.assertIn('class="diagram-desktop"', fig)
        self.assertIn('viewBox="0 0 720 440"', fig)
        self.assertIn('aria-labelledby="ex-five-roles-title ex-five-roles-desc"', fig)
        self.assertIn('<title id="ex-five-roles-title">', fig)
        self.assertIn('<desc id="ex-five-roles-desc">', fig)

        # Mobile SVG
        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('viewBox="0 0 330 760"', fig)
        self.assertIn('aria-labelledby="ex-five-roles-m-title ex-five-roles-m-desc"', fig)
        self.assertIn('<title id="ex-five-roles-m-title">', fig)
        self.assertIn('<desc id="ex-five-roles-m-desc">', fig)

    def test_svg_is_well_formed_xml(self):
        """All inline SVGs inside #ex-five-roles-cycle must be valid XML."""
        match = re.search(r'<figure class="explainer" id="ex-five-roles-cycle">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', match.group(0), re.DOTALL)
        self.assertGreaterEqual(len(svgs), 2, "Expected at least desktop and mobile SVGs in explainer")
        for svg_code in svgs:
            try:
                root = ET.fromstring(svg_code)
                self.assertEqual(root.tag, "svg")
            except ET.ParseError as e:
                self.fail(f"SVG is not valid XML: {e}")

    def test_responsive_media_query_and_layout_switching(self):
        """Explainer must define responsive media queries switching between desktop and mobile SVGs."""
        self.assertIn("@media (max-width: 600px)", self.content)
        self.assertIn(".diagram-desktop", self.content)
        self.assertIn(".diagram-mobile", self.content)

    def test_mobile_font_size_readability_at_343px(self):
        """At 375px screen width (343px rendered container), the active mobile SVG text
        must compute min(font-size) * (rendered width / viewBox width) >= 11px."""
        match = re.search(r'<figure class="explainer" id="ex-five-roles-cycle">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        # Locate the mobile SVG
        m_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(m_match, "Could not find mobile SVG in explainer")
        mobile_svg_inner = m_match.group(0)

        # Extract viewBox width
        vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', mobile_svg_inner)
        self.assertIsNotNone(vb_match, "Missing or invalid viewBox in mobile SVG")
        vb_width = float(vb_match.group(3))

        # Extract font sizes declared on text elements
        font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', mobile_svg_inner)]
        self.assertTrue(len(font_sizes) > 0, "No explicit font-size attributes found in mobile SVG text elements")

        rendered_width = 343.0
        min_font_size = min(font_sizes)
        rendered_min_font = min_font_size * (rendered_width / vb_width)

        # Must render at 11px or more at 375px screen width
        self.assertGreaterEqual(
            rendered_min_font,
            11.0,
            f"Smallest mobile SVG text renders at {rendered_min_font:.2f}px in a 343px container (fails below 11px)"
        )

        # Verify that desktop SVG would fail this phone readability test if not switched
        d_match = re.search(r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-desktop\b[^"\']*["\'][^>]*>(.*?)</svg>', fig, re.DOTALL)
        self.assertIsNotNone(d_match, "Could not find desktop SVG in explainer")
        desktop_svg_inner = d_match.group(0)
        d_vb_match = re.search(r'viewBox=["\']\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s*["\']', desktop_svg_inner)
        d_vb_width = float(d_vb_match.group(3))
        d_font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', desktop_svg_inner)]
        desktop_rendered_min_font = min(d_font_sizes) * (rendered_width / d_vb_width)

        self.assertLess(
            desktop_rendered_min_font,
            11.0,
            f"Desktop SVG unexpectedly passed mobile threshold: {desktop_rendered_min_font:.2f}px"
        )

    def test_five_roles_and_cycle_content(self):
        """Verifies that all five roles and the reinforcement cycle are present in both diagrams."""
        match = re.search(r'<figure class="explainer" id="ex-five-roles-cycle">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match)
        fig = match.group(0)

        for role_label in ["BUILDERS", "RESEARCHERS", "LAB TEAMS", "POLICY MAKERS", "CITIZENS"]:
            self.assertIn(role_label, fig, f"Missing role label {role_label} in figure")

        self.assertIn("REINFORCEMENT CYCLE", fig)
        self.assertIn("CLOSED CIVIC LOOP", fig)

    def test_voice_and_sentence_length_bounds(self):
        """Body prose must respect sentence length rules: median <= 22 words, zero > 35 words."""
        body = self.content
        if body.startswith("---"):
            _, _, body = body.split("---", 2)
        body = re.sub(r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>', '', body, flags=re.DOTALL)
        body = re.sub(r'<(aside|style|svg|figcaption).*?</\1>', '', body, flags=re.DOTALL)
        body = re.sub(r'</(h\d|p|li)>', '. ', body)
        body = re.sub(r'<[^>]+>', ' ', body)

        sentences = [s.strip() for s in re.split(r'[\.!?]\s+', body) if len(s.strip().split()) > 2]
        self.assertTrue(len(sentences) > 0)
        word_counts = [len(s.split()) for s in sentences]
        sorted_counts = sorted(word_counts)
        median_len = sorted_counts[len(sorted_counts) // 2]
        max_len = max(word_counts)

        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22 words")
        self.assertLessEqual(max_len, 35, f"Maximum sentence length {max_len} exceeds 35 words")

    def test_all_seven_get_involved_guides_four_pillar_grounding_and_unique_ledes(self):
        """All 7 /get-involved/* guides must ground all 4 objective pillars in body prose and have unique ledes."""
        import sys
        cin_loop = Path(r"E:\CIN\loop")
        if cin_loop.exists() and str(cin_loop) not in sys.path:
            sys.path.insert(0, str(cin_loop))
            import sitemap_ux_ontology_auditor as auditor

            rep = auditor.audit_site(SITE_ROOT)
            gi_pages = [p for p in rep["pages"] if p["route"].startswith("/get-involved")]
            self.assertEqual(len(gi_pages), 7)
            for page in gi_pages:
                for pillar_key, pillar_val in page["objective_coverage"]["pillars"].items():
                    self.assertEqual(
                        pillar_val["score"],
                        1.0,
                        f"{page['route']} scored {pillar_val['score']} on {pillar_key} (missing {pillar_val['missing_subfacets']})",
                    )
            gi_defects = [d for d in rep["entryway_and_consistency_defects"] if "get-involved" in d["route"]]
            self.assertEqual(gi_defects, [], f"Unexpected entryway/consistency defects on /get-involved/*: {gi_defects}")

        # Verify Shared Horizon (348 organisations) vs lab overlays (90) scope separation and clean h3 headings
        self.assertIn("<h3>Open now</h3>", self.content)
        self.assertIn("<h3>Not yet</h3>", self.content)
        self.assertNotIn("<h3>Open now.</h3>", self.content)
        self.assertNotIn("<h3>Not yet.</h3>", self.content)
        for guide_name in ("builders.html", "researchers.html", "index.html"):
            guide_text = (SITE_ROOT / "content" / "get-involved" / guide_name).read_text(encoding="utf-8")
            self.assertNotIn("90 labs in Shared Horizon", guide_text)
            self.assertIn("348 organisations in Shared Horizon", guide_text)
        labs_text = (SITE_ROOT / "content" / "get-involved" / "labs.html").read_text(encoding="utf-8")
        self.assertNotIn("Across our 90 labs and safety groups", labs_text)
        self.assertIn("Across the 90 labs and safety groups tracked in our lab overlays", labs_text)


if __name__ == "__main__":
    unittest.main()
