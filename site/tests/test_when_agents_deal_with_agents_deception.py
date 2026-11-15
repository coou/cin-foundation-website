#!/usr/bin/env python3
"""Unit tests verifying the unprompted multi-agent deception section in when-agents-deal-with-agents.html.

Ensures strict compliance with:
- Plain language and steward voice constraints (<= 22 words median, zero > 35 words)
- Humanizer rules (zero em-dashes, zero negative parallelisms, zero shallow -ing riders, zero stock AI words)
- Grounded scholarly references (Four Bridges, Casey et al., arXiv:2611.03600)
- Presence of internal cross-link to Shared Horizon lab
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_ROOT / "content" / "blog" / "when-agents-deal-with-agents.html"


class WhenAgentsDealWithAgentsDeceptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assertTrue(ESSAY_PATH.exists(), f"Missing blog post: {ESSAY_PATH}")
        cls.raw_content = ESSAY_PATH.read_text(encoding="utf-8")
        cls.section_match = re.search(
            r"<h3>4\.\s*Misleading each other under task pressure</h3>(.*?)(?=<figure|<h[23])",
            cls.raw_content,
            re.DOTALL,
        )

    def test_section_exists(self):
        """The essay must contain the 4th failure mode on misleading partner agents under task pressure."""
        self.assertIsNotNone(
            self.section_match,
            "Missing '4. Misleading each other under task pressure' section in when-agents-deal-with-agents.html",
        )

    def test_plain_language_voice_gates(self):
        """Failure mode body prose must obey <= 22 words median sentence length and zero > 35 words."""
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
            f"Median sentence length {median_len:.1f} exceeds 22 words: {lengths}",
        )

        for s in sentences:
            words = s.split()
            self.assertLessEqual(
                len(words),
                35,
                f"Sentence exceeds 35-word ceiling ({len(words)}w): '{s}'",
            )

    def test_humanizer_tells_absent(self):
        """Prose must not contain em-dashes, negative parallelisms, or stock AI vocabulary."""
        body_html = self.section_match.group(1)
        self.assertNotIn("—", body_html, "Found em-dash in deception failure mode prose")
        self.assertNotIn("–", body_html, "Found en-dash in deception failure mode prose")

        forbidden_ai_words = [
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon", "harness"
        ]
        lower_body = body_html.lower()
        for word in forbidden_ai_words:
            self.assertNotIn(
                f" {word} ",
                lower_body,
                f"Found stock AI word '{word}' in deception failure mode prose",
            )

        self.assertIsNone(
            re.search(r"\bnot (?:just|only|merely)\b.*?\bbut\b", lower_body),
            "Found negative parallelism 'not just/only/merely X but Y' in deception failure mode prose",
        )

    def test_researcher_grounding_present(self):
        """Research grounding must cite Four Bridges (Casey et al., 2026, arXiv:2611.03600)."""
        researcher_blocks = re.findall(
            r'<aside class="for-researchers">.*?<details>.*?(.*?)</details>.*?</aside>',
            self.raw_content,
            re.DOTALL,
        )
        self.assertGreater(len(researcher_blocks), 0, "Missing for-researchers block")
        all_researcher_text = " ".join(researcher_blocks)

        self.assertIn("2611.03600", all_researcher_text)
        self.assertIn("Casey et al.", all_researcher_text)
        self.assertIn("Four Bridges", all_researcher_text)

        # Footnote 7 check
        self.assertIn('id="fn7"', self.raw_content)
        self.assertIn("2611.03600", self.raw_content)

    def test_shared_horizon_crosslink_present(self):
        """Must link to Shared Horizon lab for deception propensity auditing."""
        self.assertIn("/labs/shared-horizon/", self.raw_content)


if __name__ == "__main__":
    unittest.main()
