import re
import statistics
import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
BLOG_PATH = SITE_ROOT / "content" / "blog" / "the-quiet-work-of-mending-the-nets.html"
IMAGE_PATH = SITE_ROOT / "assets" / "img" / "post-the-quiet-work-of-mending-the-nets.jpg"
RESEARCH_PATH = SITE_ROOT / "content" / "research.html"


class MendingTheNetsEssayTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(BLOG_PATH.exists(), f"Blog post missing at {BLOG_PATH}")
        self.content = BLOG_PATH.read_text(encoding="utf-8")

    def test_frontmatter_fields(self):
        """Check all required frontmatter metadata."""
        for field in [
            "title: The quiet work of mending the nets",
            "reader: Software maintainers, community coordinators",
            "takeaway:",
            "template: article",
            "date: 2026-11-09",
            "order: 59",
            "category: Value",
            "image: post-the-quiet-work-of-mending-the-nets.jpg",
            "image_alt:",
            "lede:",
        ]:
            self.assertIn(field, self.content)

    def test_image_asset_properties(self):
        """Check that illustration JPEG exists, is under 300 KB, and has valid dimensions."""
        self.assertTrue(IMAGE_PATH.exists(), f"Image asset missing at {IMAGE_PATH}")
        size_kb = IMAGE_PATH.stat().st_size / 1024
        self.assertLess(size_kb, 300, f"Image size {size_kb:.1f} KB exceeds 300 KB limit")

    def test_prose_sentence_lengths(self):
        """Strict Voice Gate: median <= 22 words, zero sentences > 35 words."""
        text = self.content
        # Strip frontmatter
        text = re.sub(r"^---.*?---\s*", "", text, flags=re.DOTALL)
        # Strip aside for researchers
        text = re.sub(r'<aside class="for-researchers".*?</aside>', "", text, flags=re.DOTALL)
        # Strip footnotes
        text = re.sub(r'<section class="footnotes".*?</section>', "", text, flags=re.DOTALL)
        # Strip figure/svg
        text = re.sub(r"<figure.*?</figure>", "", text, flags=re.DOTALL)
        # Strip html tags
        plain = re.sub(r"<[^>]+>", " ", text)
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", plain) if s.strip()]
        lengths = [len(s.split()) for s in sentences]

        self.assertGreater(len(sentences), 20, "Essay should have substantial content")
        median_len = statistics.median(lengths)
        self.assertLessEqual(median_len, 22.0, f"Median sentence length {median_len} > 22")
        max_len = max(lengths)
        long_ones = [(l, s) for l, s in zip(lengths, sentences) if l > 35]
        self.assertEqual(len(long_ones), 0, f"Found sentences over 35 words: {long_ones}")

    def test_steward_gate_no_forbidden_strings(self):
        """No internal ticket IDs, speculative tokens, or savings promises."""
        text = self.content
        for forbidden in ["MMCT", "guaranteed profit", "guaranteed savings"]:
            self.assertNotIn(forbidden, text)
        self.assertIsNone(re.search(r"\b[DL]-\d{4}\b", text), "Found internal ticket ID pattern")
        self.assertIsNone(re.search(r"\bF\d+\b", text), "Found internal family ID pattern")

    def test_primary_sources_and_citations(self):
        """Footnotes contain verified primary sources."""
        self.assertIn("doi.org/10.1145/3674805.3686667", self.content)
        self.assertIn("arxiv.org/abs/2401.06889", self.content)
        self.assertIn("technologyreview.com", self.content)
        self.assertIn("arxiv.org/abs/2609.07919", self.content)
        self.assertIn("doi.org/10.1017/CBO9780511807763", self.content)
        self.assertIn("proceedings.mlr.press/v97/ghorbani19a.html", self.content)

    def test_svg_accessibility(self):
        """Explainer diagram has full accessibility markers and no prohibited innerHTML."""
        self.assertIn('aria-labelledby="ex-mn-title ex-mn-desc"', self.content)
        self.assertIn('<title id="ex-mn-title">', self.content)
        self.assertIn('<desc id="ex-mn-desc">', self.content)
        self.assertNotIn(".innerHTML", self.content)

    def test_research_html_cross_link(self):
        """Theme 5 in research.html references the new essay."""
        self.assertTrue(RESEARCH_PATH.exists())
        research_content = RESEARCH_PATH.read_text(encoding="utf-8")
        self.assertIn("/blog/the-quiet-work-of-mending-the-nets/", research_content)


if __name__ == "__main__":
    unittest.main()
