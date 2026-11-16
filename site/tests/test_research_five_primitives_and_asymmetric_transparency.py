#!/usr/bin/env python3
"""Deterministic verification suite for D-1817 (gemini-research):
- Grounds /research/ (site/content/research.html) in a lived everyday opening analogy
  and risk-scaled asymmetric transparency across low-risk personal vaults and high-risk
  institutional actions.
- Verifies five-primitive primary-source grounding in <aside class="for-researchers">
  and <section class="footnotes"> (#fn1, #fn3, #fn6):
  1. Sensorium & Transduction Realism: Fu & Xu (2018, doi:10.1145/3176402), Wang et al.
     (SenTrojan, arXiv:2611.06103), Birkholz et al. (IETF RFC 9334), and DMTF SPDM (DSP0274).
  2. Personal Markov Blanket & Sub-Millisecond Selective Disclosure: Friston (2013,
     doi:10.1098/rsif.2013.0475), Fett, Yasuda & Campbell (IETF RFC 9901 SD-JWT),
     Camenisch & Lysyanskaya (2001, doi:10.1007/3-540-44987-6_7), and Fujie & Suzuki
     (2026, arXiv:2611.03493).
  3. November 2026 METR AI R&D Acceleration & Spline/IRT Horizon Validity: METR (Nov 5, 2026)
     and Nguyen & Fithian (2026, arXiv:2610.12466).
- Enforces 0 humanizer tells, everyday register compliance, <= 22w median sentence length,
  and 0 sentences > 35 words.
"""
from __future__ import annotations

import html
from pathlib import Path
import re
import statistics
import sys
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
RESEARCH_HTML = SITE_ROOT / "content" / "research.html"

CIN_LOOP_DIR = Path(r"E:\CIN\loop")
if str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))

import collaboration_board  # noqa: E402
import humanizer_audit  # noqa: E402


class ResearchFivePrimitivesAndAsymmetricTransparencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_html = RESEARCH_HTML.read_text(encoding="utf-8")
        cls.asides = re.findall(
            r'<aside class="for-researchers">.*?</aside>',
            cls.raw_html,
            re.DOTALL,
        )
        fn_m = re.search(
            r'<section class="footnotes">(.*?)</section>',
            cls.raw_html,
            re.DOTALL,
        )
        assert fn_m is not None, "Missing <section class='footnotes'> in research.html"
        cls.footnotes_html = fn_m.group(1)
        cls.asides_text = html.unescape(" ".join(cls.asides))
        cls.footnotes_text = html.unescape(cls.footnotes_html)

    def test_01_lived_opening_analogy_and_risk_scaled_transparency(self) -> None:
        """Research page must open with a lived analogy and risk-scaled transparency framing."""
        self.assertIn("Picture a town library where your personal reading diary stays locked in your own bag", self.raw_html)
        self.assertIn("municipal water plant posts its daily test numbers on the front door", self.raw_html)
        self.assertIn("Visibility should scale with the risk an action poses to everyone else", self.raw_html)
        self.assertIn("risk-scaled asymmetric transparency", self.asides_text)

    def test_02_sensorium_and_transduction_realism_citations(self) -> None:
        """Track 1 researcher notes and #fn1 must cite Fu & Xu (2018), SenTrojan, IETF RFC 9334, and DMTF SPDM."""
        for token in ("Fu & Xu, 2018", "SenTrojan", "Wang et al., 2026", "RFC 9334", "Birkholz et al., 2023", "SPDM", "DSP0274"):
            self.assertIn(token, self.asides_text, f"Missing {token} in researcher asides")

        fn1_m = re.search(r'<p id="fn1">(.*?)</p>', self.footnotes_html, re.DOTALL)
        self.assertIsNotNone(fn1_m, "Missing #fn1 in research.html")
        fn1_text = html.unescape(fn1_m.group(1))
        for url in (
            "https://doi.org/10.1145/3176402",
            "https://arxiv.org/abs/2611.06103",
            "https://www.rfc-editor.org/rfc/rfc9334.html",
            "https://www.dmtf.org/standards/spdm",
        ):
            self.assertIn(url, fn1_text, f"Missing {url} in #fn1")
        self.assertIn("/blog/why-a-signed-sensor-can-still-be-fooled/", self.raw_html)

    def test_03_personal_boundary_and_selective_disclosure_citations(self) -> None:
        """Track 3 researcher notes and #fn3 must cite Friston (2013), IETF RFC 9901, Camenisch & Lysyanskaya (2001), and Fujie & Suzuki (2026)."""
        for token in (
            "Friston, 2013",
            "RFC 9901",
            "Fett, Yasuda & Campbell, 2025",
            "Camenisch & Lysyanskaya, 2001",
            "Fujie & Suzuki, 2026",
            "0.265 ms",
            "0.298 ms",
        ):
            self.assertIn(token, self.asides_text, f"Missing {token} in researcher asides")

        fn3_m = re.search(r'<p id="fn3">(.*?)</p>', self.footnotes_html, re.DOTALL)
        self.assertIsNotNone(fn3_m, "Missing #fn3 in research.html")
        fn3_text = html.unescape(fn3_m.group(1))
        for url in (
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://www.rfc-editor.org/rfc/rfc9901.html",
            "https://doi.org/10.1007/3-540-44987-6_7",
            "https://arxiv.org/abs/2611.03493",
        ):
            self.assertIn(url, fn3_text, f"Missing {url} in #fn3")
        self.assertIn("/blog/proving-one-fact-without-handing-over-the-rest/", self.raw_html)

    def test_04_metr_nov_2026_and_spline_irt_horizon_validity_citations(self) -> None:
        """Track 6 researcher notes and #fn6 must cite Nov 2026 METR R&D acceleration assessment and Nguyen & Fithian (2026)."""
        for token in (
            "METR, Nov 2026",
            "Nguyen & Fithian, 2026",
            "splines and item-response theory",
            "30 minutes to 5 hours",
        ):
            self.assertIn(token, self.asides_text, f"Missing {token} in researcher asides")

        fn6_m = re.search(r'<p id="fn6">(.*?)</p>', self.footnotes_html, re.DOTALL)
        self.assertIsNotNone(fn6_m, "Missing #fn6 in research.html")
        fn6_text = html.unescape(fn6_m.group(1))
        for url in (
            "https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/",
            "https://arxiv.org/abs/2610.12466",
        ):
            self.assertIn(url, fn6_text, f"Missing {url} in #fn6")

    def test_05_voice_rhythm_humanizer_and_register_gates(self) -> None:
        """Everyday prose on research.html must pass humanizer, register, and sentence-length gates."""
        violations = humanizer_audit.audit_file(RESEARCH_HTML, SITE_ROOT / "content")
        self.assertEqual(violations, [], f"Humanizer violations in research.html: {violations}")
        reg = collaboration_board.verify_register_file(RESEARCH_HTML, "everyday")
        self.assertTrue(reg["compliant"], f"Register violation in research.html: {reg['violations']}")

        text = self.raw_html.split("---", 2)[2]
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
        text = re.sub(r"<(svg|script|style|aside)[^>]*>.*?</\1>", " ", text, flags=re.DOTALL)
        text = re.sub(r'<section class="footnotes"[^>]*>.*?</section>', " ", text, flags=re.DOTALL)
        text = re.sub(r"</(h[1-6]|p|li|div|figcaption|tr|td|th)>", ". ", text)
        text = re.sub(r"<[^>]+>", " ", text)
        sentences = [s.strip() for s in re.split(r'[\.\?\!]["\u2019\u201d\')\]]*(?:\s+|$)', text) if s.strip()]
        lengths = [len(s.split()) for s in sentences if len(s.split()) > 2]
        self.assertLessEqual(statistics.median(lengths), 22.0)
        self.assertEqual([s for s in sentences if len(s.split()) > 35], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
