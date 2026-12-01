#!/usr/bin/env python3
"""Deterministic regression suite for D-2575 upgrade to /get-involved/policy/:
- Verifies primary arXiv grounding and arxiv_cache.json parity for credential-bound
  clinical relays (2611.40996), layered gateway attestation (2611.41714), fail-closed
  policy-decision commits (2611.40782), HMDA adverse-action reason-code fairness audits
  (2611.35677), and multi-agent coalition stop capture (2611.41026).
- Enforces everyday body prose cadence (median <= 20 words, max <= 34 words), zero
  em-dashes, zero leaked internal architecture labels, zero token/money promises, and
  five-primitive researcher grounding.
- Includes an adversarial check verifying the leak and sentence-ceiling detectors reject
  injected internal jargon and >35-word body sentences.
"""

from __future__ import annotations

import json
import pathlib
import re
import statistics
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
POLICY_PATH = SITE_DIR / "content" / "get-involved" / "policy.html"
ARXIV_CACHE_PATH = SITE_DIR / "scripts" / "arxiv_cache.json"

NEW_ARXIV_SPECS: dict[str, tuple[str, str]] = {
    "2611.40996": ("Alzahrani", "Can the Audit Trail Be Trusted"),
    "2611.41714": ("Mavroeidis", "Controlled Autonomy for Agentic AI"),
    "2611.40782": ("Animesh Shaw", "No Decision Without a Record"),
    "2611.35677": ("Nishtha Agarwal", "Hidden in the Reasons"),
    "2611.41026": ("Subramanyam Sahoo", "Compute-Sovereignty Capture"),
}

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base " + "Thesis",
    "Markov " + "Blanket",
    "Markov " + "blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "SCITT",
    "IEC 61508",
    "C2PA",
    "PUF",
    "Contribution Token",
    "MMCT",
)


def extract_everyday_body(html: str) -> str:
    body = html.split("---\n", 2)[2]
    body = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
    body = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.S)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.S)
    return body


def audit_everyday_body_problems(body_clean: str) -> list[str]:
    problems: list[str] = []
    for leak in FORBIDDEN_BODY_LEAKS:
        if leak in body_clean:
            problems.append(f"leaked internal label: {leak}")
    if "\u2014" in body_clean:
        problems.append("em-dash in everyday body")
    sup_re = re.compile(r"<sup\b[^>]*>.*?</sup>", flags=re.S)
    tag_re = re.compile(r"<[^>]+>")
    blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S)
    lengths: list[int] = []
    for blk in blocks:
        txt = tag_re.sub(" ", sup_re.sub("", blk)).strip()
        for sent in re.split(r"[.!?]+(?:\s+|$)", txt):
            words = sent.split()
            if words:
                lengths.append(len(words))
    if not lengths:
        problems.append("no body sentences found")
    else:
        if statistics.median(lengths) > 20.0:
            problems.append(f"median sentence words {statistics.median(lengths):.1f} > 20.0")
        if max(lengths) > 34:
            problems.append(f"max sentence words {max(lengths)} > 34")
    return problems


class PolicyFailClosedReceiptsAndReasonAuditsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.policy_html = POLICY_PATH.read_text(encoding="utf-8")
        cls.cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))

    def test_five_new_primary_arxiv_sources_and_cache_parity(self) -> None:
        for aid, (author_sub, title_sub) in NEW_ARXIV_SPECS.items():
            self.assertIn(f"arXiv:{aid}", self.policy_html, f"Missing arXiv:{aid} in policy.html")
            self.assertIn(author_sub, self.policy_html, f"Missing author '{author_sub}' for {aid}")
            self.assertIn(title_sub, self.policy_html, f"Missing title '{title_sub}' for {aid}")
            self.assertIn(aid, self.cache, f"arxiv_cache.json missing entry for {aid}")
            self.assertIn(title_sub.lower(), self.cache[aid]["title"].lower())

    def test_empirical_figures_and_scope_limits_in_researcher_aside(self) -> None:
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.policy_html, flags=re.S)
        self.assertEqual(len(asides), 1)
        aside = asides[0]
        for expected in (
            "1,200",
            "0.53 ms",
            "88.9%",
            "91",
            "155,946",
            "HTTP 503",
            "58.5",
            "20.6",
            "HMDA",
            "10",
            "31",
            "7",
            "16",
            "synthetic and replayed tool calls",
            "empirical learned-agent composition tests remain open",
        ):
            self.assertIn(expected, aside, f"Researcher aside missing '{expected}'")

    def test_everyday_body_cadence_and_zero_internal_leakage(self) -> None:
        body_clean = extract_everyday_body(self.policy_html)
        for fn_id in ("#fn52", "#fn53", "#fn54", "#fn55", "#fn56"):
            self.assertIn(fn_id, body_clean, f"Body safeguard missing footnote link {fn_id}")
        self.assertEqual(audit_everyday_body_problems(body_clean), [])

    def test_adversarial_body_leak_and_overlong_sentence_rejected(self) -> None:
        body_clean = extract_everyday_body(self.policy_html)
        mutated = (
            body_clean
            + "<p>This injected Markov Blanket Base Thesis sentence deliberately runs far past the "
            "thirty-four word ceiling by stacking extra bureaucratic filler words onto a single "
            "administrative clause without stopping for breath at any point during the public hearing today.</p>"
        )
        probs = audit_everyday_body_problems(mutated)
        self.assertTrue(any("Base Thesis" in p for p in probs), probs)
        self.assertTrue(any("Markov Blanket" in p for p in probs), probs)
        self.assertTrue(any("max sentence words" in p for p in probs), probs)


if __name__ == "__main__":
    unittest.main()
