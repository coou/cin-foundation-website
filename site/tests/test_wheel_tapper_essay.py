#!/usr/bin/env python3
"""Unit tests for 'The wheel-tapper's hammer' blog essay (Spec 03/05/09 / Lane value)."""

from pathlib import Path
import re
import statistics
import sys
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE_ROOT))
import build as site_build

BLOG_FILE = SITE_ROOT / "content" / "blog" / "the-wheel-tappers-hammer.html"
IMAGE_FILE = SITE_ROOT / "assets" / "img" / "post-the-wheel-tappers-hammer.jpg"
RESEARCH_FILE = SITE_ROOT / "content" / "research.html"


class WheelTappersHammerEssayTests(unittest.TestCase):
    def test_essay_file_exists(self):
        self.assertTrue(BLOG_FILE.exists(), f"Essay file must exist at {BLOG_FILE}")

    def test_frontmatter_metadata(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\n"), "File must start with YAML frontmatter")
        parts = content.split("---\n", 2)
        self.assertGreaterEqual(len(parts), 3, "Frontmatter must be enclosed by --- delimiters")
        fm_text = parts[1]

        self.assertIn("title: The wheel-tapper's hammer", fm_text)
        self.assertIn("template: article", fm_text)
        self.assertIn("category: Value", fm_text)
        self.assertIn("date: 2026-11-08", fm_text)
        self.assertIn("image: post-the-wheel-tappers-hammer.jpg", fm_text)
        self.assertIn("reader:", fm_text)
        self.assertIn("takeaway:", fm_text)
        self.assertIn("lede:", fm_text)

    def test_illustration_vignette_spec(self):
        self.assertTrue(IMAGE_FILE.exists(), f"Vignette image must exist at {IMAGE_FILE}")
        size = IMAGE_FILE.stat().st_size
        self.assertLess(size, 300000, f"Image size ({size} bytes) must be under 300 KB")
        self.assertGreater(size, 10000, f"Image size ({size} bytes) must be substantial")

        dims = site_build.image_dimensions(IMAGE_FILE)
        self.assertIsNotNone(dims, "Image dimensions must be extractable")
        w, h = dims
        self.assertGreaterEqual(w, 1200, "Width should be at least 1200px")
        self.assertGreaterEqual(h, 700, "Height should be at least 700px")

    def test_voice_rules_and_forbidden_terms(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        body = content.split("---\n", 2)[2]

        forbidden = [
            (r"\bContribution\s+Tokens?\b", "token framing"),
            (r"\bMMCT\b", "token ticker"),
            (r"\$\s?[0-9][0-9,]*(\.[0-9]+)?\s*(k|K|/|per)\s*(yr|year|month)?", "dollar figure"),
            (r"\broyalt(y|ies)\b", "royalty claim"),
            (r"\bD-[0-9]{4}\b", "ticket id"),
            (r"\b(?:Moreover|Crucially|It is worth noting that|Delve into|A testament to|A beacon of|Tapestry of)\b", "AI cliche"),
            (r"\b(?:magic bullet|panacea)\b", "magic solution"),
            (r"\b(?:As an AI|In summary,|In conclusion,)\b", "robotic summary"),
        ]
        for pattern, label in forbidden:
            match = re.search(pattern, body, re.IGNORECASE)
            self.assertIsNone(match, f"Found forbidden {label} in essay body: {match}")

    def test_sentence_lengths_plain_language(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        body = content.split("---\n", 2)[2]

        clean_body = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body, flags=re.DOTALL)
        clean_body = re.sub(r'<section class="footnotes">.*?</section>', "", clean_body, flags=re.DOTALL)
        clean_body = re.sub(r'<figure.*?</figure>', "", clean_body, flags=re.DOTALL)
        clean_body = re.sub(r'<style.*?</style>', "", clean_body, flags=re.DOTALL)
        clean_body = re.sub(r'<[^>]+>', " ", clean_body)

        raw_sentences = re.split(r'(?<=[.!?])\s+', clean_body)
        sentences = [s.strip() for s in raw_sentences if s.strip() and len(s.strip().split()) > 1]
        word_counts = [len(s.split()) for s in sentences]

        self.assertGreaterEqual(len(sentences), 40, "Essay should contain substantial sentences")
        med = statistics.median(word_counts)
        mx = max(word_counts)
        self.assertLessEqual(med, 22.0, f"Median sentence length ({med}) must be <= 22 words")
        self.assertLessEqual(mx, 35, f"Maximum sentence length ({mx}) must be <= 35 words")

    def test_cross_linked_in_research_theme_5(self):
        self.assertTrue(RESEARCH_FILE.exists(), "research.html must exist")
        r_text = RESEARCH_FILE.read_text(encoding="utf-8")
        self.assertIn("/blog/the-wheel-tappers-hammer/", r_text)
        self.assertIn("3686667", r_text)

    def test_primary_citations_and_explainer(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        self.assertIn('id="ex-wheel-tapper"', content)
        self.assertIn('doi.org/10.1145/3674805.3686667', content)
        self.assertIn('arxiv.org/abs/2401.06889', content)
        self.assertIn('doi.org/10.1017/CBO9780511807763', content)


if __name__ == "__main__":
    unittest.main()
