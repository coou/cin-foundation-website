#!/usr/bin/env python3
"""Deterministic regression suite for D-2578 upgrade to /get-involved/everyone/ and /get-involved/civil-society/:
- Verifies primary grounding and arxiv_cache.json parity for editable Waypoint plans (2611.36197),
  PhoneBench commit-state errand checks (2611.41383), Memoro 2 sensitive-moment wearable pause
  controls (2611.41402), Total Place 2.0 municipal selective-proof boundaries (Elgot, Dec 1, 2026;
  UK FCA, Nov 24, 2026; RFC 9901), multi-agent clinical relay key attribution and fail-closed PDP
  storage (2611.40996, 2611.40782), HMDA/LEDGER denial-reason parity (2611.35677, 2611.36355),
  and unlinkable workplace safety voice (Ferreras, Nov 19, 2026; RFC 9576 Privacy Pass; 48th GPA).
- Enforces everyday body prose cadence (median <= 19.0 words, max <= 34 words), zero prose tells,
  zero em-dashes, and zero leaked internal architecture or RFC codes in everyday body prose.
- Includes an adversarial check verifying the leak and sentence-ceiling detectors reject injected
  internal/RFC labels and >34-word body sentences.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import statistics
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
SCRIPTS_DIR = SITE_DIR / "scripts"
ARXIV_CACHE_PATH = SCRIPTS_DIR / "arxiv_cache.json"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import prose  # noqa: E402

EVERYONE_PATH = CONTENT_DIR / "get-involved" / "everyone.html"
CIVIL_SOCIETY_PATH = CONTENT_DIR / "get-involved" / "civil-society.html"

CITED_ARXIV_SPECS: dict[str, tuple[str, str]] = {
    "2611.36197": ("Felder", "Waypoint"),
    "2611.41383": ("Aijaz", "PhoneBench"),
    "2611.41402": ("Zulfikar", "Always-On, But Worth It"),
    "2611.35677": ("Agarwal", "Hidden in the Reasons"),
    "2611.36355": ("Badhe", "Why Policy Prompts Are Not Enough"),
    "2611.40996": ("Alzahrani", "Can the Audit Trail Be Trusted"),
    "2611.40782": ("Shaw", "No Decision Without a Record"),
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
    "RFC 9901",
    "RFC 9576",
    "RFC 9943",
    "Total Place 2.0",
    "Contribution Token",
    "MMCT",
    "D-2578",
)


def extract_everyday_body(raw: str) -> str:
    parts = raw.split("---", 2)
    body = parts[2] if len(parts) == 3 else raw
    clean = re.sub(
        r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.S | re.I,
    )
    clean = re.sub(
        r'<section class="footnotes".*?</section>',
        " ",
        clean,
        flags=re.S | re.I,
    )
    return clean


def audit_everyday_body_problems(raw: str) -> list[str]:
    clean = extract_everyday_body(raw)
    problems: list[str] = []
    for leak in FORBIDDEN_BODY_LEAKS:
        if leak in clean:
            problems.append(f"leaked label in everyday body: {leak}")
    if "\u2014" in clean:
        problems.append("em-dash in everyday body")
    blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S)
    lengths: list[int] = []
    for blk in blocks:
        plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
        plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
        plain = re.sub(r"\s+", " ", plain).strip()
        for sent in re.split(r"(?<=[.!?])\s+", plain):
            if len(sent.split()) > 3:
                lengths.append(len(sent.split()))
    if not lengths:
        problems.append("no body sentences found")
    else:
        med = statistics.median(lengths)
        mx = max(lengths)
        if med > 19.0:
            problems.append(f"median sentence words {med:.1f} > 19.0")
        if mx > 34:
            problems.append(f"max sentence words {mx} > 34")
    return problems


class CommunityMunicipalSelectiveProofAndWorkplaceVoiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.everyone_html = EVERYONE_PATH.read_text(encoding="utf-8")
        cls.civil_html = CIVIL_SOCIETY_PATH.read_text(encoding="utf-8")
        cls.combined = cls.everyone_html + "\n" + cls.civil_html
        cls.cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))

    def test_arxiv_sources_and_cache_parity(self) -> None:
        for aid, (author_sub, title_sub) in CITED_ARXIV_SPECS.items():
            self.assertIn(f"arXiv:{aid}", self.combined, f"Missing arXiv:{aid}")
            self.assertIn(author_sub, self.combined, f"Missing author '{author_sub}' for {aid}")
            self.assertIn(title_sub, self.combined, f"Missing title '{title_sub}' for {aid}")
            self.assertIn(aid, self.cache, f"arxiv_cache.json missing {aid}")
            self.assertIn(title_sub.lower(), self.cache[aid]["title"].lower())

    def test_everyone_guide_grounds_waypoint_phonebench_municipal_and_wearable_pause(self) -> None:
        body = extract_everyday_body(self.everyone_html)
        for fn_id in ("#fn34", "#fn35", "#fn36"):
            self.assertIn(fn_id, body, f"everyone.html body missing {fn_id}")
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.everyone_html, flags=re.S)
        self.assertEqual(len(asides), 1)
        aside = asides[0]
        for expected in (
            "Waypoint",
            "PhoneBench-Hard",
            "10.5%",
            "2.8%",
            "Total Place 2.0",
            "IETF RFC 9901",
            "Memoro 2",
            "144 hours",
            "464",
            "96%",
        ):
            self.assertIn(expected, aside, f"everyone.html researcher aside missing '{expected}'")
        self.assertIn(
            "theguardian.com/technology/2026/dec/01/ai-experts-to-be-embedded-england-public-services",
            self.everyone_html,
        )

    def test_civil_society_grounds_municipal_relays_and_unlinkable_workplace_voice(self) -> None:
        body = extract_everyday_body(self.civil_html)
        for fn_id in ("#fn29", "#fn30", "#fn31"):
            self.assertIn(fn_id, body, f"civil-society.html body missing {fn_id}")
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.civil_html, flags=re.S)
        self.assertEqual(len(asides), 1)
        aside = asides[0]
        for expected in (
            "Total Place 2.0",
            "IETF RFC 9901",
            "600 of 600",
            "1,200",
            "0.53 ms",
            "HTTP 503",
            "Hirschman, 1970",
            "Ferreras, 2026",
            "IETF RFC 9576",
            "Privacy Pass",
            "Ostrom, 2010",
        ):
            self.assertIn(expected, aside, f"civil-society.html researcher aside missing '{expected}'")
        self.assertIn(
            "theguardian.com/commentisfree/2026/nov/19/tech-workers-quit-jobs-raise-alarm-worry-ai-humanity-autocracies",
            self.civil_html,
        )
        self.assertIn("rfc-editor.org/rfc/rfc9576", self.civil_html)

    def test_everyday_cadence_zero_prose_tells_and_zero_leakage(self) -> None:
        for name, raw in (("everyone.html", self.everyone_html), ("civil-society.html", self.civil_html)):
            self.assertEqual(audit_everyday_body_problems(raw), [], f"Cadence/leak problems in {name}")
            metrics = prose.measure(raw)
            for key in prose.NEW_PAGE_LIMITS:
                self.assertEqual(metrics[key], 0, f"{name} triggered prose tell {key}={metrics[key]}")

    def test_adversarial_leak_and_overlong_sentence_rejected(self) -> None:
        mutated = self.everyone_html.replace(
            '<aside class="for-researchers">',
            "<p>This injected Markov Blanket RFC 9576 sentence deliberately runs far beyond the "
            "thirty-four word ceiling by stacking redundant bureaucratic clauses onto a single "
            "unbroken municipal welfare intake rule without pausing for breath anywhere at all during our public town meeting today.</p>"
            '<aside class="for-researchers">',
            1,
        )
        probs = audit_everyday_body_problems(mutated)
        self.assertTrue(any("Markov Blanket" in p for p in probs), probs)
        self.assertTrue(any("RFC 9576" in p for p in probs), probs)
        self.assertTrue(any("max sentence words" in p for p in probs), probs)


if __name__ == "__main__":
    unittest.main()
