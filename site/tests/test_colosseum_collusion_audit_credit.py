#!/usr/bin/env python3
"""Unit tests verifying external research credit for Colosseum multi-agent collusion auditing across cintnet.org (D-1690).

Grounded in:
- Mason Nakamura, Abhinav Kumar, Saswat Das, Sahar Abdelnabi, Saaduddin Mahmud, Ferdinando Fioretto, Shlomo Zilberstein, Eugene Bagdasarian (arXiv:2602.15198, Feb 2026):
  Colosseum: Auditing Collusion in Cooperative Multi-Agent Systems
"""
from __future__ import annotations

import re
import statistics
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OTHERS_HTML = ROOT / "content" / "about" / "others.html"
RESEARCHERS_HTML = ROOT / "content" / "get-involved" / "researchers.html"

FORBIDDEN_TOKENS = [
    "mmct",
    "token sale",
    "investment return",
    "yield guarantee",
    "financial reward",
    "d-0",
    "f1-f19",
    "—",
    "delve",
    "tapestry",
    "testament",
    "underscore",
    "showcase",
    "foster",
    "pivotal",
    "intricate",
    "realm",
    "vibrant",
    "seamless",
    "crucial",
    "landscape",
]


class TestColosseumCollusionAuditCredit(unittest.TestCase):
    def setUp(self):
        self.assertTrue(OTHERS_HTML.exists(), f"others.html must exist: {OTHERS_HTML}")
        self.assertTrue(RESEARCHERS_HTML.exists(), f"researchers.html must exist: {RESEARCHERS_HTML}")
        self.others_text = OTHERS_HTML.read_text(encoding="utf-8")
        self.researchers_text = RESEARCHERS_HTML.read_text(encoding="utf-8")

    def test_others_html_colosseum_citations_and_footnotes(self):
        self.assertIn("https://arxiv.org/abs/2602.15198", self.others_text)
        self.assertIn('id="fn124"', self.others_text)
        self.assertIn('href="#fn124"', self.others_text)
        self.assertIn("Colosseum", self.others_text)
        self.assertIn("Mason Nakamura", self.others_text)
        self.assertIn("cooperative optimum", self.others_text)

    def test_researchers_html_colosseum_citations_and_footnotes(self):
        self.assertIn('id="fn58"', self.researchers_text)
        self.assertIn('href="#fn58"', self.researchers_text)
        self.assertIn("https://arxiv.org/abs/2602.15198", self.researchers_text)
        self.assertIn("Colosseum; Nakamura et al., 2026", self.researchers_text)
        self.assertIn("action regret relative to the cooperative optimum", self.researchers_text)

    def _verify_prose_rules(self, para_html: str, label: str):
        para_text = re.sub(r"<[^>]+>", "", para_html).strip()
        low = para_text.lower()
        for token in FORBIDDEN_TOKENS:
            self.assertNotIn(token, low, f"Forbidden token '{token}' found in {label}")

        sentences = [s.strip() for s in re.split(r"[.!?]+", para_text) if s.strip()]
        self.assertGreaterEqual(len(sentences), 2, f"{label} must have multiple sentences")
        word_counts = [len(s.split()) for s in sentences]
        for wc, s in zip(word_counts, sentences):
            self.assertLessEqual(wc, 35, f"Sentence in {label} exceeds 35 words ({wc}): '{s}'")
        self.assertLessEqual(
            statistics.median(word_counts),
            22,
            f"Median sentence length in {label} exceeds 22 ({statistics.median(word_counts)})",
        )

    def test_plain_language_voice_rules(self):
        m_col = re.search(
            r"<p>(?:(?!</p>).)*?Colosseum.*?auditing framework(?:(?!</p>).)*?</p>",
            self.others_text,
            re.DOTALL,
        )
        self.assertIsNotNone(m_col, "Colosseum paragraph must be found in others.html")
        self._verify_prose_rules(m_col.group(0), "Colosseum paragraph in others.html")

    def _check_full_document_rhythm(self, path: Path):
        text = path.read_text(encoding="utf-8")
        if text.startswith("---"):
            parts = text.split("---", 2)
            if len(parts) >= 3:
                text = parts[2]
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
        text = re.sub(r"<(svg|script|style|aside)[^>]*>.*?</\1>", " ", text, flags=re.DOTALL)
        text = re.sub(r'<section class="footnotes"[^>]*>.*?</section>', " ", text, flags=re.DOTALL)
        text = re.sub(r"</(h[1-6]|p|li|div|figcaption|tr|td|th)>", ". ", text)
        text = re.sub(r"<[^>]+>", " ", text)
        sentences = [s.strip() for s in re.split(r'[\.\?\!]["\u2019\u201d\')\]]*(?:\s+|$)', text) if s.strip()]
        lengths = [len(s.split()) for s in sentences if len(s.split()) > 2]
        self.assertTrue(lengths, f"No sentences found in {path}")
        med = statistics.median(lengths)
        self.assertLessEqual(med, 22.0, f"{path.name} median sentence length {med:.1f} exceeds 22 words")
        over_35 = [s for s in sentences if len(s.split()) > 35]
        self.assertEqual(len(over_35), 0, f"{path.name} has {len(over_35)} sentences > 35 words: {over_35[:2]}")

    def test_document_rhythm_and_voice(self):
        self._check_full_document_rhythm(OTHERS_HTML)
        self._check_full_document_rhythm(RESEARCHERS_HTML)


if __name__ == "__main__":
    unittest.main()
