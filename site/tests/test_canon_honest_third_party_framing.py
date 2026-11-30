#!/usr/bin/env python3
"""Regression tests for D-2517: honest proposal framing across safety-institute papers and constitution."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import sys
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
SAFETY_DIR = CONTENT_DIR / "labs" / "safety-papers"
SOVEREIGN_DIR = CONTENT_DIR / "labs" / "sovereign-papers"
CONSTITUTION_PATH = CONTENT_DIR / "about" / "constitution.html"
SCRIPTS_DIR = SITE_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prose  # type: ignore  # noqa: E402

FORBIDDEN_CONTENT_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("operating_as_our", re.compile(r"\boperating\s+as\s+our\b", re.I)),
    ("in_our_proposal_not_theirs", re.compile(r"\bin\s+our\s+proposal,\s+not\s+theirs\b", re.I)),
    ("integrated_dot", re.compile(r"Integrated\s*·")),
    ("cin_verification_role_label", re.compile(r">\s*CIN\s+verification\s+role\s*<", re.I)),
    ("codesign_scorecard", re.compile(r"\bco-designs?\b[^.]{0,120}\bScorecard\b", re.I)),
    ("contributes_scorecard", re.compile(r"\bcontributes?\b[^.]{0,140}\bScorecard\b", re.I)),
)


class CanonHonestThirdPartyFramingTests(unittest.TestCase):
    def test_zero_operating_as_our_or_not_theirs_across_all_site_content(self) -> None:
        violations: list[str] = []
        for page in sorted(CONTENT_DIR.rglob("*.html")):
            raw = page.read_text(encoding="utf-8")
            stripped = re.sub(r'data-payload="[^"]*"', "", raw)
            for name, rx in FORBIDDEN_CONTENT_PATTERNS:
                m = rx.search(stripped)
                if m:
                    rel = page.relative_to(CONTENT_DIR)
                    violations.append(f"{rel} [{name}]: {m.group(0)!r}")
        self.assertEqual(violations, [], f"Third-party framing violations found: {violations}")

    def test_all_32_safety_papers_use_what_we_propose_dossier_and_honest_sec2_framing(self) -> None:
        safety_pages = sorted(SAFETY_DIR.glob("*.html"))
        self.assertEqual(len(safety_pages), 32)
        proposal_cue_re = re.compile(
            r"\b(?:we\s+propose|our\s+proposed|our\s+local-first|our\s+harness|our\s+attestation|gain\s+real\s+sovereignty\s+when|lives\s+inside\s+a\s+local-first\s+vault)\b",
            re.I,
        )
        for page in safety_pages:
            raw = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertIn('<span class="lp-dossier-label">What we propose</span>', raw)
                self.assertNotIn("CIN verification role", raw)
                self.assertNotIn("Second Road", raw)
                self.assertIn("Independent reading, no affiliation", raw)

                sec2_m = re.search(
                    r'id="sec-2".*?<div class="prose wrap-narrow">\s*<p>(.*?)</p>',
                    raw,
                    flags=re.S,
                )
                self.assertIsNotNone(sec2_m, f"{page.name}: missing #sec-2 opening paragraph")
                sec2_first_p = re.sub(r"<[^>]+>", "", sec2_m.group(1)).strip()
                self.assertIsNotNone(
                    proposal_cue_re.search(sec2_first_p),
                    f"{page.name}: #sec-2 opening lacks explicit proposal cue: {sec2_first_p!r}",
                )

                counts = prose.measure(raw)
                for k, v in counts.items():
                    self.assertEqual(v, 0, f"{page.name}: nonzero prose.py {k}={v}")

    def test_sovereign_papers_have_zero_in_our_proposal_or_operating_as_our(self) -> None:
        sovereign_pages = [p for p in sorted(SOVEREIGN_DIR.glob("*.html")) if p.name != "index.html"]
        self.assertEqual(len(sovereign_pages), 30)
        for page in sovereign_pages:
            raw = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertNotIn("In our proposal, not theirs", raw)
                self.assertNotIn("Operating as our", raw)
                self.assertIn("Independent reading, no affiliation", raw)

    def test_constitution_preamble_removes_implied_joint_cross_testing(self) -> None:
        raw = CONSTITUTION_PATH.read_text(encoding="utf-8")
        self.assertNotIn("cross-test these safeguards openly with AI labs", raw)
        self.assertIn(
            "while anyone, including independent lab teams and safety researchers, can test these open safeguards.",
            raw,
        )
        counts = prose.measure(raw)
        for k, v in counts.items():
            self.assertEqual(v, 0, f"constitution.html: nonzero prose.py {k}={v}")

        _, _, body = raw.split("---", 2)
        public_body = re.sub(r"<(style|script|figure|svg|aside|table)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
        lengths: list[int] = []
        for p in paragraphs:
            p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
            p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
            for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"constitution.html >35w: {sent}")
        self.assertLessEqual(statistics.median(lengths), 22.0)


if __name__ == "__main__":
    unittest.main()
