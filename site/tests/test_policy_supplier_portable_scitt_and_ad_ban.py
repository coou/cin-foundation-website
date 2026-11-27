#!/usr/bin/env python3
"""Deterministic regression tests for supplier-portable idempotency gates,
three-valued SCITT delegation continuity, off-internet HR/medical portal passes,
cover-bidding procurement screens, and fiduciary conversational ad-auction bans
on site/content/get-involved/policy.html."""

from __future__ import annotations

import json
from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
POLICY_HTML = SITE_ROOT / "content" / "get-involved" / "policy.html"
ARXIV_CACHE = SITE_ROOT / "scripts" / "arxiv_cache.json"
FIG_ID = "ex-policy-procurement-gates"

NEW_ARXIV_IDS = (
    "2611.25985",
    "2610.14646",
    "2611.11955",
    "2608.11794",
    "2611.26966",
    "2611.20527",
)

NEW_STANDARDS_AND_REPORTS = (
    "scientificadvice.eu/scientific-outputs/the-next-phase-of-artificial-intelligence-governing-for-safety-security-and-human-agency-joint-ege-gcsa-statement/",
    "cert.europa.eu/blog/from-penetration-testing-to-cyber-threat-beware-of-artex",
    "ic3.gov/CSA/2026/261113.pdf",
    "datatracker.ietf.org/doc/draft-thaha-scitt-agent-execution-evidence/",
    "datatracker.ietf.org/doc/draft-stafordtituss-agentic-mandate-evidence/",
)

FORBIDDEN_BODY_TOKENS = (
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
    "SD-JWT",
)


class PolicySupplierPortableScittAndAdBanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not POLICY_HTML.is_file():
            raise FileNotFoundError(f"Missing {POLICY_HTML}")
        cls.raw = POLICY_HTML.read_text(encoding="utf-8")
        _, _, cls.after_front = cls.raw.split("---", 2)
        cls.body_only = re.sub(
            r"<(aside|section|figure|style|svg|figcaption)\b.*?</\1>",
            "",
            cls.after_front,
            flags=re.DOTALL,
        )

    def test_01_everyday_procurement_portal_and_fiduciary_ad_ban_prose(self) -> None:
        """Body prose covers off-internet HR/medical portals, contractor attribution,
        fiduciary ad-auction bans, supplier-swap keys, three-state handoffs, and cover bidding
        within everyday sentence and paragraph bounds."""
        for phrase in (
            "fifteen-minute session passes",
            "named human officer or chartered entity",
            "ban live ad auctions and hidden sponsor prompts",
            "plain disclosure of persuasive intent",
            "supplier-swap drills and unique action keys",
            "verified, broken, or unresolved",
            "cover bidding",
        ):
            self.assertIn(phrase, self.body_only)

        self.assertNotIn(("base " + "thesis"), self.raw.lower())
        for tok in FORBIDDEN_BODY_TOKENS:
            self.assertNotIn(tok, self.body_only, f"Leaked internal or technical token in body: {tok}")

        paragraphs = re.findall(r"<p\b[^>]*>(.*?)</p>", self.body_only, flags=re.DOTALL)
        self.assertGreaterEqual(len(paragraphs), 12)
        sentences: list[str] = []
        for p_html in paragraphs:
            clean = re.sub(r"<sup>.*?</sup>", "", p_html, flags=re.DOTALL)
            clean = re.sub(r"<[^>]+>", " ", clean)
            clean = re.sub(r"\s+", " ", clean).strip()
            p_words = clean.split()
            self.assertLessEqual(len(p_words), 75, f"Paragraph too long ({len(p_words)} words): {clean}")
            for s in re.split(r"(?<=[.!?])\s+", clean):
                if len(s.split()) >= 4:
                    sentences.append(s)

        word_counts = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(word_counts), 20.0)
        self.assertLessEqual(max(word_counts), 35)

    def test_02_epistemic_qualification_and_verified_citations(self) -> None:
        """Researcher aside states exact OPCP scripted/synthetic limits without overclaiming,
        contains zero duplicate paragraphs, and anchors footnotes fn33..fn41 in arxiv_cache.json."""
        aside_match = re.search(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
            self.raw,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(aside_match)
        aside = aside_match.group(1)

        paras = [
            re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
            for p in re.findall(r"<p\b[^>]*>(.*?)</p>", aside, flags=re.DOTALL)
        ]
        self.assertEqual(len(paras), len(set(paras)), "Duplicate paragraph in for-researchers aside")

        for epistemic_phrase in (
            "scripted requests and synthetic suppliers",
            "live language-model evaluation",
            "prompt-injection resistance",
            "real-vendor model portability",
            "2,400",
            "160",
            "1,500",
            "13.1",
            "6.3",
            "200,065",
        ):
            self.assertIn(epistemic_phrase, aside)

        footnotes_match = re.search(
            r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>(.*?)</section>',
            self.raw,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(footnotes_match)
        footnotes = footnotes_match.group(1)

        for fn_num in range(33, 42):
            self.assertIn(f'id="fn{fn_num}"', footnotes)
        for url_part in NEW_STANDARDS_AND_REPORTS:
            self.assertIn(url_part, footnotes)

        cache = json.loads(ARXIV_CACHE.read_text(encoding="utf-8"))
        for arxiv_id in NEW_ARXIV_IDS:
            self.assertIn(arxiv_id, footnotes)
            self.assertIn(arxiv_id, cache, f"arXiv:{arxiv_id} missing from arxiv_cache.json")

    def test_03_spec05_light_and_dark_svg_parity(self) -> None:
        """#ex-policy-procurement-gates preserves OS dark mode, explicit dark/light theme selectors,
        valid dual SVGs, directional arrowheads, and >= 11px typography."""
        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(FIG_ID)}["\'][^>]*>(.*?)</figure>',
            self.raw,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(fig_match)
        fig = fig_match.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig)
        self.assertIn('[data-theme="dark"]', fig)
        self.assertIn('[data-theme="light"]', fig)
        self.assertIn("#8FD4B6", fig)
        self.assertIn("#F09D82", fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.DOTALL)
        self.assertEqual(len(svgs), 2)
        for svg_str in svgs:
            root = ET.fromstring(svg_str)
            lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
            polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(lines), 3)
            self.assertGreaterEqual(len(polys), 3)
            font_sizes = [float(fs) for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str)]
            self.assertGreaterEqual(min(font_sizes), 11.0)


if __name__ == "__main__":
    unittest.main()
