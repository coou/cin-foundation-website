#!/usr/bin/env python3
"""Unit tests for 'Why code still needs a mentor' blog essay (Spec 03/05/09 / Lane editor)."""

import os
from pathlib import Path
import re
import sys
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE_ROOT))
import build as site_build

BLOG_FILE = SITE_ROOT / "content" / "blog" / "why-code-still-needs-a-mentor.html"
IMAGE_FILE = SITE_ROOT / "assets" / "img" / "post-why-code-still-needs-a-mentor.jpg"


class WhyCodeStillNeedsAMentorEssayTests(unittest.TestCase):
    def test_essay_file_exists(self):
        self.assertTrue(BLOG_FILE.exists(), f"Essay file must exist at {BLOG_FILE}")

    def test_frontmatter_metadata(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\n"), "File must start with YAML frontmatter")
        parts = content.split("---\n", 2)
        self.assertGreaterEqual(len(parts), 3, "Frontmatter must be enclosed by --- delimiters")
        fm_text = parts[1]

        self.assertIn("title: Why code still needs a mentor", fm_text)
        self.assertIn("template: article", fm_text)
        self.assertIn("category: Cooperation", fm_text)
        self.assertIn("date: 2026-11-07", fm_text)
        self.assertIn("image: post-why-code-still-needs-a-mentor.jpg", fm_text)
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
            (r"\bL-[0-9]{4}\b", "ticket id"),
        ]
        for pattern, label in forbidden:
            match = re.search(pattern, body, re.IGNORECASE)
            self.assertIsNone(match, f"Found forbidden {label} in essay body: {match}")

        # Check sentence lengths in paragraphs outside aside/details/figure
        clean_body = re.sub(r"<aside class=\"for-researchers\">.*?</aside>", "", body, flags=re.DOTALL)
        clean_body = re.sub(r"<section class=\"footnotes\">.*?</section>", "", clean_body, flags=re.DOTALL)
        clean_body = re.sub(r"<figure.*?</figure>", "", clean_body, flags=re.DOTALL)
        clean_body = re.sub(r"<[^>]+>", " ", clean_body)

        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_body) if s.strip()]
        lengths = [len(s.split()) for s in sentences if len(s.split()) > 0]
        self.assertTrue(lengths, "Must contain sentences")
        lengths.sort()
        median = lengths[len(lengths) // 2]
        self.assertLessEqual(median, 22, f"Median sentence length {median} exceeds 22 words")
        for s in sentences:
            w_count = len(s.split())
            self.assertLessEqual(w_count, 35, f"Sentence exceeds 35 words ({w_count}w): {s}")

    def test_primary_source_citations(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        self.assertIn("arXiv:2610.38167", content)
        self.assertIn("Ruizhe Xing", content)
        self.assertIn("doi:10.1145/3674805.3686667", content)
        self.assertIn("arXiv:2611.08456", content)
        self.assertIn("Margaret-Anne Storey", content)
        self.assertIn("arXiv:2611.01265", content)
        self.assertIn("Heeyong Eun", content)

    def test_explainer_diagram_and_accessibility(self):
        content = BLOG_FILE.read_text(encoding="utf-8")
        self.assertIn('id="ex-mentorship-budget"', content)
        self.assertIn('role="img"', content)
        self.assertIn('<figcaption>', content)
        self.assertIn("@media (prefers-color-scheme: dark)", content)
        self.assertIn("#8FD4B6", content)
        self.assertIn("#F09D82", content)
        self.assertIn('class="diagram-mobile"', content)
        self.assertIn('viewBox="0 0 330 550"', content)
        self.assertNotIn("not merely", content.lower())
        self.assertNotIn("does not mean banning", content.lower())


if __name__ == "__main__":
    unittest.main()
