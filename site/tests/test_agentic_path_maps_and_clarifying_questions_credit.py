#!/usr/bin/env python3
"""Unit tests for research credit curation on Agentic Path Maps and Clarifying Questions (D-1646 / gemini-partners).

Grounded in:
- Zheng et al. (arXiv:2611.01087, Oct 2026):
  Is That Clear? The Impacts of Clarifying Questions on Human-LLM Interaction
- Grunde-McLaughlin et al. (arXiv:2611.04183, Nov 2026):
  Agentic Path Maps: Exposing an Agent's Traversal Through the Garden of Forking Paths
"""
from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
OTHERS_FILE = SITE_ROOT / "content" / "about" / "others.html"
RESEARCHERS_FILE = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestAgenticPathMapsAndClarifyingQuestionsCredit(unittest.TestCase):
    def test_files_exist(self):
        self.assertTrue(OTHERS_FILE.exists(), f"others.html must exist: {OTHERS_FILE}")
        self.assertTrue(RESEARCHERS_FILE.exists(), f"researchers.html must exist: {RESEARCHERS_FILE}")

    def test_others_html_contains_grounded_provenance(self):
        content = OTHERS_FILE.read_text(encoding="utf-8")
        self.assertIn("Chengbo Zheng", content)
        self.assertIn("Yujie Zheng", content)
        self.assertIn("Qian Zhu", content)
        self.assertIn("Shuai Ma", content)
        self.assertIn("2611.01087", content)
        self.assertIn('href="#fn118"', content)
        self.assertIn('id="fn118"', content)

        self.assertIn("Madeleine Grunde-McLaughlin", content)
        self.assertIn("Jeffrey Heer", content)
        self.assertIn("Daniel S. Weld", content)
        self.assertIn("Agentic Path Maps", content)
        self.assertIn("2611.04183", content)
        self.assertIn('href="#fn119"', content)
        self.assertIn('id="fn119"', content)

    def test_researchers_html_contains_grounded_provenance(self):
        content = RESEARCHERS_FILE.read_text(encoding="utf-8")
        self.assertIn("2611.01087", content)
        self.assertIn('href="#fn52"', content)
        self.assertIn('id="fn52"', content)
        self.assertIn("Zheng et al., 2026", content)

        self.assertIn("2611.04183", content)
        self.assertIn('href="#fn53"', content)
        self.assertIn('id="fn53"', content)
        self.assertIn("Grunde-McLaughlin et al., 2026", content)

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
        self._check_rhythm_and_voice(OTHERS_FILE)
        self._check_rhythm_and_voice(RESEARCHERS_FILE)

    def test_no_forbidden_promises(self):
        for path in (OTHERS_FILE, RESEARCHERS_FILE):
            content = path.read_text(encoding="utf-8").lower()
            for phrase in ("guaranteed profit", "royalty", "tokenomics", "mmct", "investment return", "yield guarantee"):
                self.assertNotIn(phrase, content, f"Forbidden phrase '{phrase}' found in {path.name}")


if __name__ == "__main__":
    unittest.main()
