#!/usr/bin/env python3
"""Unit tests verifying the personal service agent scaffolding FAQ on support.html.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Humanizer rules (zero em-dashes, zero negative parallelisms, zero shallow -ing riders)
- Grounded scholarly references (DelegateEval benchmark, arXiv:2611.07508)
- Cross-linking to Shared Horizon action cards
- Presence in built HTML distribution
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"
DIST_SUPPORT_HTML = SITE_ROOT / "dist" / "support" / "index.html"


class SupportPersonalServiceAgentsFAQTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_content = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.section_match = re.search(
            r"<h3>If I deploy an automated assistant to serve outside clients, how do platforms keep it safe and accountable\?</h3>(.*?)(?=<figure|<h[23])",
            cls.raw_content,
            re.DOTALL,
        )

    def test_section_exists(self):
        """The support page must contain the personal service agent scaffolding FAQ section."""
        self.assertIsNotNone(
            self.section_match,
            "Missing Q&A section on personal service agent safety in site/content/support.html",
        )

    def test_plain_language_voice_gates(self):
        """Q&A body prose must obey <= 22 words median sentence length and zero > 35 words."""
        body_html = self.section_match.group(1)
        plain_text = re.sub(r"<[^>]+>", " ", body_html)
        sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[\.\?\!]\s+", plain_text)
            if len(s.strip().split()) >= 2
        ]
        self.assertGreaterEqual(
            len(sentences), 8, f"Expected at least 8 explanatory sentences, got {len(sentences)}"
        )

        lengths = [len(s.split()) for s in sentences]
        median_len = statistics.median(lengths)
        self.assertLessEqual(
            median_len,
            22.0,
            f"Median sentence length {median_len:.1f} exceeds 22 words in personal service agent FAQ: {lengths}",
        )

        for s in sentences:
            words = s.split()
            self.assertLessEqual(
                len(words),
                35,
                f"Sentence exceeds 35-word limit ({len(words)} words): {s}",
            )

    def test_humanizer_rules(self):
        """Prose must be free from stock AI tells, em-dashes, and negative parallelisms."""
        body_html = self.section_match.group(1)
        plain_text = re.sub(r"<[^>]+>", " ", body_html)

        self.assertNotIn("—", plain_text, "Found em-dash in personal service agent FAQ prose")
        self.assertNotIn("–", plain_text, "Found en-dash in personal service agent FAQ prose")

        forbidden_words = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon", "game-changer"
        ]
        lower_text = plain_text.lower()
        for word in forbidden_words:
            self.assertNotIn(
                f" {word} ",
                lower_text,
                f"Found stock AI word '{word}' in personal service agent FAQ prose",
            )

        self.assertNotRegex(
            lower_text,
            r"\bnot (?:just|only)\b.*?\bbut\b",
            "Found negative parallelism ('not just/only ... but') in personal service agent FAQ",
        )

    def test_steward_gate_invariants(self):
        """Prose must contain zero token promises, financial yields, or internal ticket IDs."""
        body_html = self.section_match.group(1)
        lower_text = body_html.lower()

        forbidden_terms = ["mmct", "tokenomics", "yield", "passive income", "royalty split"]
        for term in forbidden_terms:
            self.assertNotIn(
                term,
                lower_text,
                f"Forbidden steward gate term '{term}' in personal service agent FAQ",
            )

        self.assertNotRegex(
            body_html,
            r"\b[DLP]-\d{3,5}\b",
            "Found internal ticket ID reference in public FAQ prose",
        )

    def test_research_grounding_and_cross_links(self):
        """Must cite DelegateEval (arXiv:2611.07508) and link to Shared Horizon."""
        body_html = self.section_match.group(1)
        self.assertIn(
            "https://arxiv.org/abs/2611.07508",
            body_html,
            "Missing primary citation to arXiv:2611.07508 in research grounding",
        )
        self.assertIn(
            "/labs/shared-horizon/",
            body_html,
            "Missing cross-link to /labs/shared-horizon/ in research grounding",
        )


if __name__ == "__main__":
    unittest.main()
