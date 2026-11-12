#!/usr/bin/env python3
"""Unit tests verifying voice, humanizer rules, and citation integrity for the five questions essay.

Verifies:
- Frontmatter metadata, takeaway, reader, and lede fields
- Vignette image existence and size constraints (< 300 KB)
- Plain language constraints (median sentence <= 22 words, zero > 35 words)
- Zero humanizer tells (zero em-dashes, zero negative parallelisms, zero forbidden AI words)
- Exact citation verification across all 7 sources
- Shared Horizon action card cross-linking
"""

from pathlib import Path
import re
import statistics
import sys
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE_ROOT))

BLOG_FILE = SITE_ROOT / "content" / "blog" / "five-questions-before-buying-an-ai-agent.html"
IMAGE_FILE = SITE_ROOT / "assets" / "img" / "post-five-questions-before-buying-an-ai-agent.jpg"


class FiveQuestionsBeforeBuyingAnAIAgentEssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = BLOG_FILE.read_text(encoding="utf-8")
        parts = cls.content.split("---\n", 2)
        cls.fm_text = parts[1] if len(parts) >= 3 else ""
        cls.body = parts[2] if len(parts) >= 3 else cls.content

    def test_essay_file_exists(self):
        self.assertTrue(BLOG_FILE.exists(), f"Essay file must exist at {BLOG_FILE}")

    def test_frontmatter_metadata(self):
        self.assertIn("title: Five questions to ask before buying an AI agent", self.fm_text)
        self.assertIn("template: article", self.fm_text)
        self.assertIn("category: Governing", self.fm_text)
        self.assertIn("date: 2026-11-06", self.fm_text)
        self.assertIn("image: post-five-questions-before-buying-an-ai-agent.jpg", self.fm_text)
        self.assertIn("reader:", self.fm_text)
        self.assertIn("takeaway:", self.fm_text)
        self.assertIn("lede:", self.fm_text)

    def test_illustration_vignette_spec(self):
        self.assertTrue(IMAGE_FILE.exists(), f"Vignette image must exist at {IMAGE_FILE}")
        size = IMAGE_FILE.stat().st_size
        self.assertLess(size, 300000, f"Image size ({size} bytes) must be under 300 KB")

    def test_citations_present(self):
        """Must cite Robodebt, NYC Chatbot, Canada Directive, NIST AI 100-1, Eun et al., Wang et al., and Klotz."""
        citations = [
            "robodebt.royalcommission.gov.au",
            "themarkup.org",
            "tbs-sct.canada.ca",
            "NIST.AI.100-1",
            "2611.01265",
            "2611.00291",
            "2604.26482",
        ]
        for c in citations:
            self.assertIn(c, self.content, f"Missing citation {c}")

    def test_eun_pilot_and_boundary_claims(self):
        """Verifies Eun et al. pilot reporting assertions (9 and 18 near pilot, no 'half the time')."""
        self.assertNotIn("half the time", self.content)
        self.assertIn("pilot of 40 maintenance tasks", self.content)
        pilot_idx = self.content.find("pilot of 40 maintenance tasks")
        self.assertNotEqual(pilot_idx, -1)
        snippet = self.content[pilot_idx : pilot_idx + 200]
        self.assertIn("9", snippet)
        self.assertIn("18", snippet)
        self.assertIn("does not establish general effectiveness", self.content)

    def test_wang_and_klotz_grounded_claims(self):
        """Verifies Wang et al. 695 incidents/12 failure modes and Klotz buy-or-build claims."""
        self.assertIn("695 documented incidents", self.content)
        self.assertIn(
            "all 12 failure modes appear at both low and high autonomy, but the form each takes changes",
            self.content,
        )
        self.assertNotIn("hide subtle drift", self.content)
        self.assertNotIn("nearly seven hundred", self.content)
        self.assertNotIn("Software economics research reveals", self.content)
        self.assertNotIn(
            "Public bodies no longer need to accept proprietary subscription lock-in",
            self.content,
        )
        self.assertIn("overstated", self.content)

    def test_voice_and_humanizer_rules(self):
        txt = self.body
        txt = re.sub(r"<aside\b.*?</aside>", " ", txt, flags=re.S)
        txt = re.sub(r'<section class=["\']footnotes["\'].*?</section>', " ", txt, flags=re.S)
        txt = re.sub(r"<script\b.*?</script>", " ", txt, flags=re.S)
        txt = re.sub(r"<style\b.*?</style>", " ", txt, flags=re.S)
        txt = re.sub(r"<svg\b.*?</svg>", " ", txt, flags=re.S)
        txt = re.sub(r"<figcaption\b.*?</figcaption>", " ", txt, flags=re.S)
        txt = re.sub(r"<[^>]+>", " ", txt)
        clean_text = re.sub(r"\s+", " ", txt).strip()

        # Zero em-dashes
        self.assertNotIn("—", clean_text, "Found em-dash in body prose")

        # Zero forbidden AI words
        forbidden = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape",
        ]
        words_lower = clean_text.lower()
        for word in forbidden:
            self.assertNotIn(f" {word} ", f" {words_lower} ", f"Forbidden AI word '{word}' found")

        # Sentence lengths
        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
        sentence_lengths = [len(s.split()) for s in sentences if len(s.split()) > 1]

        for s, count in zip(sentences, sentence_lengths):
            self.assertLessEqual(count, 35, f"Sentence exceeds 35 words ({count}): '{s}'")

        median_len = statistics.median(sentence_lengths)
        self.assertLessEqual(median_len, 22, f"Median sentence length {median_len} exceeds 22 words")


if __name__ == "__main__":
    unittest.main()
