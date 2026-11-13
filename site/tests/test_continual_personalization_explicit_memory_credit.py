#!/usr/bin/env python3
"""Unit tests verifying research credit for continual agent personalization and explicit memory on cintnet.org (D-1659).

Grounded in:
- Liang et al. (arXiv:2602.16173, Feb 2026):
  Learning Personalized Agents from Human Feedback
"""
from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest

ROOT = Path(__file__).resolve().parent.parent
OTHERS_HTML = ROOT / "content" / "about" / "others.html"
RESEARCHERS_HTML = ROOT / "content" / "get-involved" / "researchers.html"


class TestContinualPersonalizationExplicitMemoryCredit(unittest.TestCase):
    def setUp(self):
        self.assertTrue(OTHERS_HTML.exists(), f"others.html must exist: {OTHERS_HTML}")
        self.assertTrue(RESEARCHERS_HTML.exists(), f"researchers.html must exist: {RESEARCHERS_HTML}")
        self.others_text = OTHERS_HTML.read_text(encoding="utf-8")
        self.researchers_text = RESEARCHERS_HTML.read_text(encoding="utf-8")

    def test_others_html_citation_and_provenance(self):
        self.assertIn("https://arxiv.org/abs/2602.16173", self.others_text)
        self.assertIn('id="fn120"', self.others_text)
        self.assertIn('href="#fn120"', self.others_text)
        self.assertIn("Kaiqu Liang", self.others_text)
        self.assertIn("Saghar Hosseini", self.others_text)
        self.assertIn("Shuyan Zhou", self.others_text)
        self.assertIn("Personalized Agents from Human Feedback", self.others_text)
        self.assertIn("PAHF; Liang et al., 2026", self.others_text)

    def test_researchers_html_citation_and_open_problem(self):
        self.assertIn("https://arxiv.org/abs/2602.16173", self.researchers_text)
        self.assertIn('id="fn54"', self.researchers_text)
        self.assertIn('href="#fn54"', self.researchers_text)
        self.assertIn("Liang et al., 2026", self.researchers_text)
        self.assertIn("continual personalization", self.researchers_text)

    def _check_rhythm_and_voice(self, path: Path):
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

    def test_sentence_rhythm(self):
        self._check_rhythm_and_voice(OTHERS_HTML)
        self._check_rhythm_and_voice(RESEARCHERS_HTML)

    def test_no_forbidden_promises(self):
        for path, text in [(OTHERS_HTML, self.others_text), (RESEARCHERS_HTML, self.researchers_text)]:
            low = text.lower()
            for phrase in ("guaranteed profit", "royalty", "tokenomics", "mmct", "investment return", "d-0", "f1-f19"):
                self.assertNotIn(phrase, low, f"Forbidden phrase '{phrase}' found in {path.name}")


if __name__ == "__main__":
    unittest.main()
