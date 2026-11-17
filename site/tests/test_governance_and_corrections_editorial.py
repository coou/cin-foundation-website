#!/usr/bin/env python3
"""Unit tests verifying the editorial polish of /about/governance/ and /corrections/.

Ensures:
- Both /about/governance/ and /corrections/ open with a concise claim in <p class="big"> (<= 45 words)
- Both pages ground their accountability and errata standards across all 5 CIN functional-deliverable primitives
- /about/governance/ maintains channel-integrity seal coherence and lab engagement cross-links
- Sentence lengths stay within <= 22w median and <= 35w max, with 0 humanizer tells and 0 leaked internal labels
"""

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
GOVERNANCE_PATH = SITE_ROOT / "content" / "about" / "governance.html"
CORRECTIONS_PATH = SITE_ROOT / "content" / "corrections.html"

GOVERNANCE_CONCEPT_PHRASES = (
    "1:1 personal agent",
    "one person directs",
    "sealed local memory vault",
    "physical sensors can misread a room",
    "flags uncertainty rather than bluffing",
    "shares only narrow, revocable proofs",
    "signed action receipts",
    "shared horizon",
    "mutual-credit",
    "cooperative share",
    "40 ai labs",
    "50 safety groups",
    "ietf rats rfc 9334",
    "10.1145/3176402",
)

CORRECTIONS_CONCEPT_PHRASES = (
    "1:1 personal agent",
    "wearable and home sensors",
    "sealed local memory vault",
    "hardware signature",
    "physical sensor can still be fooled before a reading becomes digital",
    "states its uncertainty plainly",
    "people keep the final word",
    "shared ledger benchmarks",
    "shared horizon",
    "independent labs",
    "ietf rats rfc 9334",
    "10.1145/3176402",
)

FORBIDDEN_INTERNAL_LEAKS = (
    "base thesis",
    "markov blanket",
    "exocortex",
    "noisy wearable readings cannot verify physical truth alone",
)


class GovernanceAndCorrectionsEditorialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.governance_raw = GOVERNANCE_PATH.read_text(encoding="utf-8")
        cls.corrections_raw = CORRECTIONS_PATH.read_text(encoding="utf-8")

    def test_governance_claim_first_opener_and_five_primitives(self):
        """Opening paragraph of /about/governance/ must state the claim directly under 45 words."""
        m = re.search(r'<p class="big">(.*?)</p>', self.governance_raw, flags=re.S)
        self.assertIsNotNone(m, 'Missing <p class="big"> opener in about/governance.html')
        opener = re.sub(r"<[^>]+>", " ", m.group(1)).strip()
        opener_words = opener.split()
        self.assertLessEqual(
            len(opener_words),
            45,
            f"Governance opener exceeds 45-word claim-first bound ({len(opener_words)}w): {opener}",
        )
        self.assertIn("guardrails", opener.lower())
        self.assertIn("inspector", self.governance_raw.lower())

        lower_raw = self.governance_raw.lower()
        for phrase in GOVERNANCE_CONCEPT_PHRASES:
            self.assertIn(phrase, lower_raw, f"Missing functional-deliverable concept in governance.html: {phrase}")

        self.assertIn("nineteen channel-integrity seals", lower_raw)
        for href in (
            'href="/about/principles/"',
            'href="/about/others/"',
            'href="/labs/shared-horizon/"',
            'href="/get-involved/labs/"',
            'href="/corrections/"',
        ):
            self.assertIn(href, self.governance_raw, f"Missing cross-link in governance.html: {href}")

    def test_corrections_claim_first_opener_and_five_primitives(self):
        """Opening paragraph of /corrections/ must state the claim directly under 45 words."""
        m = re.search(r'<p class="big">(.*?)</p>', self.corrections_raw, flags=re.S)
        self.assertIsNotNone(m, 'Missing <p class="big"> opener in corrections.html')
        opener = re.sub(r"<[^>]+>", " ", m.group(1)).strip()
        opener_words = opener.split()
        self.assertLessEqual(
            len(opener_words),
            45,
            f"Corrections opener exceeds 45-word claim-first bound ({len(opener_words)}w): {opener}",
        )
        self.assertIn("plain daylight", opener.lower())
        self.assertIn("notice to mariners", self.corrections_raw.lower())

        lower_raw = self.corrections_raw.lower()
        for phrase in CORRECTIONS_CONCEPT_PHRASES:
            self.assertIn(phrase, lower_raw, f"Missing functional-deliverable concept in corrections.html: {phrase}")

        self.assertIn("hardware signature", lower_raw)

    def test_sentence_length_humanizer_and_anti_leak_bounds(self):
        """Both pages must obey <= 22w median, <= 35w max, zero em-dashes, and zero leaked internal labels."""
        for label, raw in (("governance.html", self.governance_raw), ("corrections.html", self.corrections_raw)):
            clean = re.sub(r"^---.*?---", "", raw, flags=re.S)
            clean = re.sub(r"<aside.*?</aside>", " ", clean, flags=re.S)
            clean = re.sub(r'<section class="footnotes">.*?</section>', " ", clean, flags=re.S)
            clean = re.sub(r"<(style|script|svg)\b[^>]*>.*?</\1>", " ", clean, flags=re.I | re.S)

            lower_clean = clean.lower()
            for leak in FORBIDDEN_INTERNAL_LEAKS:
                self.assertNotIn(leak, lower_clean, f"{label} leaked internal label: {leak}")

            blocks = re.findall(r"<(p|li|figcaption)\b[^>]*>(.*?)</\1>", clean, flags=re.I | re.S)
            sentences = []
            for _, blk in blocks:
                txt = re.sub(r"<[^>]+>", " ", blk)
                for s in re.split(r"[.?!]\s+", txt):
                    s_clean = re.sub(r"\s+", " ", s).strip()
                    if len(s_clean.split()) >= 2:
                        sentences.append(s_clean)

            self.assertGreaterEqual(len(sentences), 18, f"{label} must have substantial prose")
            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(lengths),
                22.0,
                f"{label} median sentence length exceeds 22 words: {statistics.median(lengths)}",
            )
            for s in sentences:
                self.assertLessEqual(
                    len(s.split()),
                    35,
                    f"{label} sentence exceeds 35-word ceiling ({len(s.split())}w): {s}",
                )

            self.assertNotIn("—", clean, f"{label} body prose contains forbidden em-dash")


if __name__ == "__main__":
    unittest.main()
