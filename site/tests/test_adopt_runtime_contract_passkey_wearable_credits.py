#!/usr/bin/env python3
"""Deterministic verification suite for /about/others/ runtime contract, passkey-grade auth,
multi-agent social privacy contagion, AskWearables, System 1 tool compiler, Memoro 2,
Waypoint, and PhoneBench researcher credits (D-2579 / gemini-adopt).
"""
from __future__ import annotations

import html
import json
import re
import statistics
import sys
import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parents[1]
OTHERS_FILE = SITE_ROOT / "content" / "about" / "others.html"
ARXIV_CACHE_FILE = SITE_ROOT / "scripts" / "arxiv_cache.json"
SCRIPTS_DIR = SITE_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import prose  # noqa: E402

CITED_SPECS: dict[str, tuple[str, str]] = {
    "2608.11274": ("Ng", "Runtime Contract"),
    "2611.21053": ("Tzanis", "System 1 agents"),
    "2611.19536": ("Ganesan", "Agent Authenticator"),
    "2611.40996": ("Alzahrani", "Audit Trail Be Trusted"),
    "2611.40782": ("Shaw", "No Decision Without a Record"),
    "2605.27766": ("Priyanshu", "Got a Secret"),
    "2611.36646": ("Kodathala", "AskWearables"),
    "2611.41402": ("Zulfikar", "Always-On, But Worth It"),
    "2611.36197": ("Felder", "Waypoint"),
    "2611.41383": ("Aijaz", "PhoneBench"),
}

FORBIDDEN_EVERYDAY_LEAKS: tuple[str, ...] = (
    "Base " + "Thesis",
    "Markov " + "Blanket",
    "Exocortex",
    "Private Autobiographical Ledger",
    "Wide Network Ledger",
    "MMCT",
    "D-2579",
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


class TestAdoptRuntimeContractPasskeyWearableCredits(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.content = OTHERS_FILE.read_text(encoding="utf-8")
        cls.cache = json.loads(ARXIV_CACHE_FILE.read_text(encoding="utf-8"))

    def test_arxiv_provenance_and_cache_parity(self) -> None:
        for aid, (author_sub, title_sub) in CITED_SPECS.items():
            self.assertIn(f"arXiv:{aid}", self.content, f"others.html missing arXiv:{aid}")
            self.assertIn(author_sub, self.content, f"others.html missing author '{author_sub}'")
            self.assertIn(title_sub, self.content, f"others.html missing title '{title_sub}'")
            self.assertIn(aid, self.cache, f"arxiv_cache.json missing {aid}")
            self.assertIn(title_sub.lower(), self.cache[aid]["title"].lower())

    def test_exact_primary_metrics_and_non_endorsement(self) -> None:
        self.assertIn("citing or building on someone's work never implies partnership, endorsement, funding or affiliation", self.content.lower())
        for expected in (
            "#fn200",
            "#fn201",
            "#fn202",
            "#fn203",
            "#fn204",
            "#fn205",
            "#fn206",
            "#fn207",
            "28,560",
            "97.0 percent",
            "6,056",
            "Agent Authenticator",
            "600 impersonation",
            "155,946 requests",
            "19.95 percent to 45.30 percent",
            "eightfold",
            "AskWearables",
            "1 in 300 runs",
            "40 percent against 47 percent",
            "Memoro 2",
            "96 percent",
            "PhoneBench-Hard",
            "10.5 percent",
            "2.8 percent",
        ):
            self.assertIn(expected, self.content, f"Missing expected credit token: {expected}")

    def test_everyday_prose_cadence_and_zero_tells(self) -> None:
        self.assertEqual(audit_everyday_problems(self.content), [])
        metrics = prose.measure(self.content)
        for key in prose.NEW_PAGE_LIMITS:
            self.assertEqual(metrics[key], 0, f"others.html triggered prose metric {key}={metrics[key]}")

    def test_adversarial_leak_and_ceiling_detector(self) -> None:
        mutated = self.content.replace(
            "<h2>Tell us what we have missed</h2>",
            "<p>This synthetic Base Thesis Markov Blanket sentence intentionally stretches far "
            "beyond the strict thirty-five word readability limit by piling extra clauses onto "
            "a single long paragraph so that our automated audit reliably catches structural "
            "regressions before submission.</p>\n<h2>Tell us what we have missed</h2>",
            1,
        )
        probs = audit_everyday_problems(mutated)
        self.assertTrue(any("Base Thesis" in p for p in probs), probs)
        self.assertTrue(any("Markov Blanket" in p for p in probs), probs)
        self.assertTrue(any("max sentence length" in p for p in probs), probs)


if __name__ == "__main__":
    unittest.main()
