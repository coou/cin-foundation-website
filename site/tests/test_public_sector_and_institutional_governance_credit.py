#!/usr/bin/env python3
"""Unit tests verifying external research credit for public sector benchmarks, institutional governance graphs,
and everyday protocol cryptography across cintnet.org (D-1676).

Grounded in:
- Jonathan Rystrøm, Chris Schmitz et al. (arXiv:2601.20617, Jan 2026):
  Agent Benchmarks Fail Public Sector Requirements
- Marcantonio Bracale Syrnikov, Federico Pierucci et al. (arXiv:2601.11369, Jan 2026):
  Institutional AI: Governing LLM Collusion in Multi-Agent Cournot Markets via Public Governance Graphs
- Marco De Rossi (arXiv:2602.01304, Feb 2026):
  Protocol Agent: What If Agents Could Use Cryptography In Everyday Life?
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


class TestPublicSectorAndInstitutionalGovernanceCredit(unittest.TestCase):
    def setUp(self):
        self.assertTrue(OTHERS_HTML.exists(), f"others.html must exist: {OTHERS_HTML}")
        self.assertTrue(RESEARCHERS_HTML.exists(), f"researchers.html must exist: {RESEARCHERS_HTML}")
        self.others_text = OTHERS_HTML.read_text(encoding="utf-8")
        self.researchers_text = RESEARCHERS_HTML.read_text(encoding="utf-8")

    def test_others_html_citations_and_footnotes(self):
        # Rystrøm & Schmitz
        self.assertIn("https://arxiv.org/abs/2601.20617", self.others_text)
        self.assertIn('id="fn121"', self.others_text)
        self.assertIn('href="#fn121"', self.others_text)
        self.assertIn("Jonathan Rystrøm", self.others_text)
        self.assertIn("Chris Schmitz", self.others_text)

        # Syrnikov & Pierucci
        self.assertIn("https://arxiv.org/abs/2601.11369", self.others_text)
        self.assertIn('id="fn122"', self.others_text)
        self.assertIn('href="#fn122"', self.others_text)
        self.assertIn("Marcantonio Bracale Syrnikov", self.others_text)
        self.assertIn("Federico Pierucci", self.others_text)

        # De Rossi
        self.assertIn("https://arxiv.org/abs/2602.01304", self.others_text)
        self.assertIn('id="fn123"', self.others_text)
        self.assertIn('href="#fn123"', self.others_text)
        self.assertIn("Marco De Rossi", self.others_text)

    def test_researchers_html_citations_and_footnotes(self):
        # Footnotes presence
        self.assertIn('id="fn55"', self.researchers_text)
        self.assertIn('href="#fn55"', self.researchers_text)
        self.assertIn("https://arxiv.org/abs/2601.20617", self.researchers_text)

        self.assertIn('id="fn56"', self.researchers_text)
        self.assertIn('href="#fn56"', self.researchers_text)
        self.assertIn("https://arxiv.org/abs/2601.11369", self.researchers_text)

        self.assertIn('id="fn57"', self.researchers_text)
        self.assertIn('href="#fn57"', self.researchers_text)
        self.assertIn("https://arxiv.org/abs/2602.01304", self.researchers_text)

        # Architectural synthesis mentions in aside
        self.assertIn("Rystrøm et al., 2026", self.researchers_text)
        self.assertIn("Syrnikov et al., 2026", self.researchers_text)
        self.assertIn("De Rossi, 2026", self.researchers_text)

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
        # Paragraph for Rystrøm & Schmitz in others.html
        m_ry = re.search(
            r"<p>(?:(?!</p>).)*?public sector agent requirements(?:(?!</p>).)*?</p>",
            self.others_text,
            re.DOTALL,
        )
        self.assertIsNotNone(m_ry, "Rystrøm paragraph must be found in others.html")
        self._verify_prose_rules(m_ry.group(0), "Rystrøm paragraph in others.html")

        # Paragraph for Syrnikov & Pierucci in others.html
        m_sy = re.search(
            r"<p>(?:(?!</p>).)*?institutional governance graphs(?:(?!</p>).)*?</p>",
            self.others_text,
            re.DOTALL,
        )
        self.assertIsNotNone(m_sy, "Syrnikov paragraph must be found in others.html")
        self._verify_prose_rules(m_sy.group(0), "Syrnikov paragraph in others.html")

        # Paragraph for De Rossi in others.html
        m_dr = re.search(
            r"<p>(?:(?!</p>).)*?everyday protocol agents(?:(?!</p>).)*?</p>",
            self.others_text,
            re.DOTALL,
        )
        self.assertIsNotNone(m_dr, "De Rossi paragraph must be found in others.html")
        self._verify_prose_rules(m_dr.group(0), "De Rossi paragraph in others.html")


if __name__ == "__main__":
    unittest.main()
