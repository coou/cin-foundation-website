"""Unit test suite for 'Why long errands go off the rails' line-edited essay.

Verifies:
- Frontmatter schema, claim-first lede, and first-two-sentences claim grounding.
- Paragraph length <= 70 words across all body prose paragraphs (specs/org/voice.md rule 13).
- Sentence length invariants: median <= 20 words, max <= 30 words.
- Single-comparison discipline (stone trail cairns only; zero stacked boat/mason/baker metaphors, zero 'What this means' callouts, zero unsourced simulation claims).
- Responsive desktop and mobile SVGs inside #ex-errand-checkpoints with valid XML.
- Primary source citations (Ross et al. 2011, Sutton et al. 1999, Parasuraman et al. 2000, Rahman et al. arXiv:2609.17930, Li et al. arXiv:2610.14146, Islam et al. arXiv:2609.22248).
"""

import os
import re
import unittest
import xml.etree.ElementTree as ET


class TestHowLongErrandsStayOnTrackEssay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.html_path = os.path.join(cls.root_dir, "content", "blog", "how-long-errands-stay-on-track.html")
        cls.img_path = os.path.join(cls.root_dir, "assets", "img", "post-how-long-errands-stay-on-track.jpg")

        with open(cls.html_path, "r", encoding="utf-8") as f:
            cls.content = f.read()

    def test_frontmatter_and_claim_first_lede(self):
        """Frontmatter and opening paragraph must state the core claim in the first two sentences."""
        self.assertIn("title: Why long errands go off the rails", self.content)
        self.assertIn("category: Seeing", self.content)
        self.assertIn("image: post-how-long-errands-stay-on-track.jpg", self.content)

        match = re.search(r"^lede:\s*(.+)$", self.content, re.MULTILINE)
        self.assertIsNotNone(match, "Missing frontmatter lede")
        lede = match.group(1).strip()
        self.assertIn("AI assistant", lede)
        self.assertIn("checkpoints", lede)
        self.assertIn("expiring permissions", lede)

        body = re.sub(r"^---.*?---\s*", "", self.content, flags=re.DOTALL)
        first_p = re.search(r"<p>(.*?)</p>", body, re.DOTALL)
        self.assertIsNotNone(first_p)
        opening_text = re.sub(r"<[^>]+>", " ", first_p.group(1)).strip()
        self.assertIn("Software agents", opening_text)
        self.assertIn("verified checkpoints", opening_text)

    def test_paragraph_and_sentence_length_invariants(self):
        """Body paragraphs must stay <= 70 words and sentences <= 30 words max / <= 20 words median."""
        body = re.sub(r"^---.*?---\s*", "", self.content, flags=re.DOTALL)
        clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)

        paras = [
            re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip()
            for m in re.finditer(r"<p[^>]*>(.*?)</p>", clean, flags=re.DOTALL)
        ]
        self.assertGreaterEqual(len(paras), 10)
        for idx, p in enumerate(paras, 1):
            wc = len(p.split())
            self.assertLessEqual(wc, 70, f"Paragraph {idx} has {wc} words (> 70 limit): {p[:80]}...")

        clean_with_breaks = re.sub(r"</h[23]>", ". ", clean)
        clean_text = re.sub(r"<[^>]+>", " ", clean_with_breaks)
        raw_sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
        words_per_sentence = [len(s.split()) for s in raw_sentences if len(s.split()) > 3]

        median_len = sorted(words_per_sentence)[len(words_per_sentence) // 2]
        max_len = max(words_per_sentence)

        self.assertLessEqual(median_len, 20, f"Median sentence length {median_len} exceeds 20 words")
        self.assertLessEqual(max_len, 30, f"Max sentence length {max_len} exceeds 30 words")
        self.assertNotIn("—", clean_text, "Found em-dash in body prose")

    def test_single_analogy_and_no_decorative_callouts(self):
        """Must keep only the stone trail cairns analogy and cut stacked metaphors and What-this-means callouts."""
        self.assertNotIn("What this means", self.content)
        self.assertNotIn("stonemason", self.content.lower())
        self.assertNotIn("spirit level", self.content.lower())
        self.assertNotIn("village baker", self.content.lower())
        self.assertNotIn("sailing a small boat", self.content.lower())
        self.assertNotIn("more than two-thirds", self.content.lower())
        self.assertIn("stone trail cairns", self.content.lower())

    def test_explainer_diagram_and_responsive_svg_validity(self):
        """Explainer #ex-errand-checkpoints must contain valid desktop and mobile SVGs."""
        match = re.search(r'<figure class="explainer" id="ex-errand-checkpoints">.*?</figure>', self.content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-errand-checkpoints figure")
        fig = match.group(0)

        self.assertIn('class="diagram-desktop"', fig)
        self.assertIn('class="diagram-mobile"', fig)
        self.assertIn('viewBox="0 0 680 360"', fig)
        self.assertIn('viewBox="0 0 320 490"', fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, re.DOTALL)
        self.assertEqual(len(svgs), 2)
        for svg_str in svgs:
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img")

    def test_primary_source_citations(self):
        """Must cite foundational control papers and 2026 empirical long-horizon studies."""
        for ref in (
            "ross11a.html",
            "10.1016/S0004-3702(99)00052-1",
            "10.1109/3468.844354",
            "arXiv:2609.17930",
            "arXiv:2610.14146",
            "arXiv:2609.22248",
        ):
            self.assertIn(ref, self.content, f"Missing expected citation reference: {ref}")
        for fn_id in ("fn-1", "fn-2", "fn-3", "fn-4", "fn-5", "fn-6"):
            self.assertIn(f'id="{fn_id}"', self.content)


if __name__ == "__main__":
    unittest.main()
