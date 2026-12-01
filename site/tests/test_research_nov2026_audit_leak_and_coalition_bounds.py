#!/usr/bin/env python3
"""Deterministic verification suite for /research/ late-November 2026 primary-source
synthesis across audit-trail identity & fail-closed completeness, subliminal secret
leakage & edge NPU verification, and IFC shells & coalition stop bounds (D-2583).
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import statistics
import sys
import unittest

SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SITE_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prose  # noqa: E402

RESEARCH_PATH = SITE_ROOT / "content" / "research.html"
ARXIV_CACHE_PATH = SCRIPTS_DIR / "arxiv_cache.json"

CITED_ARXIV_SPECS: dict[str, tuple[str, str]] = {
    "2611.40996": ("Alzahrani", "Audit Trail Be Trusted"),
    "2611.40782": ("Shaw", "No Decision Without a Record"),
    "2611.41785": ("Bhardwaj", "Leak Secrets Through Unrelated Outputs"),
    "2611.37400": ("Feretzakis", "Exact Embedding Verification on an Edge NPU"),
    "2611.41839": ("Kim", "Flowsh"),
    "2611.41026": ("Sahoo", "Compute-Sovereignty Capture"),
}

FORBIDDEN_EVERYDAY_LEAKS: tuple[str, ...] = (
    "Base " + "Thesis",
    "Markov " + "Blanket",
    "Exocortex",
    "Private Autobiographical Ledger",
    "Wide Network Ledger",
    "MMCT",
    "D-2583",
)


def extract_everyday_body(raw: str) -> str:
    body = raw.split("---", 2)[2] if raw.startswith("---") else raw
    clean = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    clean = re.sub(r'<section class="footnotes"[^>]*>.*?</section>', " ", clean, flags=re.S | re.I)
    return clean


def audit_everyday_problems(raw: str) -> list[str]:
    clean = extract_everyday_body(raw)
    problems: list[str] = []
    for leak in FORBIDDEN_EVERYDAY_LEAKS:
        if leak.lower() in clean.lower():
            problems.append(f"leaked internal label: {leak}")
    if "\u2014" in clean:
        problems.append("em-dash present in everyday prose")
    blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S)
    lengths: list[int] = []
    for blk in blocks:
        plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
        plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
        plain = re.sub(r"\s+", " ", plain).strip()
        for sent in re.split(r"(?<=[.!?])\s+", plain):
            words = sent.split()
            if len(words) > 2:
                lengths.append(len(words))
    if not lengths:
        problems.append("no body sentences extracted")
    else:
        med = statistics.median(lengths)
        mx = max(lengths)
        if med > 22.0:
            problems.append(f"median sentence length {med:.1f} > 22.0")
        if mx > 35:
            problems.append(f"max sentence length {mx} > 35")
    return problems


class TestResearchNov2026AuditLeakAndCoalitionBounds(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.content = RESEARCH_PATH.read_text(encoding="utf-8")
        cls.cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))

    def test_arxiv_provenance_and_cache_parity(self) -> None:
        for aid, (author_sub, title_sub) in CITED_ARXIV_SPECS.items():
            self.assertIn(f"arXiv:{aid}", self.content, f"research.html missing arXiv:{aid}")
            self.assertIn(f"arxiv.org/abs/{aid}", self.content, f"research.html missing URL for {aid}")
            self.assertIn(author_sub, self.content, f"research.html missing author '{author_sub}'")
            self.assertIn(title_sub, self.content, f"research.html missing title '{title_sub}'")
            self.assertIn(aid, self.cache, f"arxiv_cache.json missing {aid}")
            self.assertIn(title_sub.lower(), self.cache[aid]["title"].lower())

    def test_exact_primary_metrics_and_honest_caveats(self) -> None:
        expected_tokens = (
            "500 of 500",
            "600 of 600",
            "1,200 attempts",
            "0.53 ms",
            "155,946 requests",
            "HTTP 503",
            "7 acknowledged decisions in 5 of 5 runs",
            "287 unanswered and 4,548 late",
            "58.5 median decisions per second",
            "77.2% accuracy",
            "24 of 50 held-out PINs",
            "10,000 candidates",
            "Hailo-8L",
            "1.3%",
            "1,745 windows",
            "0.784",
            "0.75 to 0.35",
            "Flowsh",
            "5x to 23x",
            "Terminal-Bench",
            "10 of 31 coalitions",
            "7 of 16 delegation packages",
            "without learned-agent experiments",
        )
        for tok in expected_tokens:
            self.assertIn(tok, self.content, f"research.html missing expected metric or caveat: {tok}")

    def test_everyday_prose_cadence_and_zero_tells(self) -> None:
        self.assertEqual(audit_everyday_problems(self.content), [])
        metrics = prose.measure(self.content)
        for key in prose.NEW_PAGE_LIMITS:
            self.assertEqual(metrics[key], 0, f"research.html triggered prose metric {key}={metrics[key]}")

    def test_adversarial_leak_and_overlong_sentence_detector(self) -> None:
        mutated = self.content.replace(
            '<div class="split reveal">',
            "<p>This synthetic Base Thesis Markov Blanket sentence intentionally stretches far "
            "beyond the strict thirty-five word readability limit by stacking redundant clauses "
            "and bureaucratic padding onto one unbroken paragraph so our regression suite catches "
            "everyday register violations immediately.</p>\n<div class=\"split reveal\">",
            1,
        )
        probs = audit_everyday_problems(mutated)
        self.assertTrue(any("Base Thesis" in p for p in probs), probs)
        self.assertTrue(any("Markov Blanket" in p for p in probs), probs)
        self.assertTrue(any("max sentence length" in p for p in probs), probs)


if __name__ == "__main__":
    unittest.main()
