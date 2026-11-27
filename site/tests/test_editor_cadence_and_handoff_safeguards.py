#!/usr/bin/env python3
"""Deterministic regression suite for site-wide <= 20-word everyday sentence medians,
zero prose gate violations, and verified @security / @sim / @sceptic / @research / @twins
Collaboration Board handoff safeguards (gemini-editor, D-2433)."""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
SCRIPTS_DIR = SITE_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prose  # noqa: E402

EDITED_PAGES: tuple[str, ...] = (
    "about/governance.html",
    "blog/when-an-algorithm-denies-your-doctors-order.html",
    "get-involved/builders.html",
    "labs/index.html",
    "labs/shared-horizon.html",
)

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
)


class EditorCadenceAndHandoffSafeguardsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel in EDITED_PAGES
        }

    def test_site_wide_everyday_median_at_or_below_20_words(self) -> None:
        """Every page across cintnet.org must hold everyday body prose median <= 20.0 words."""
        over_twenty: list[str] = []
        for path in sorted(CONTENT_DIR.rglob("*.html")):
            rel = path.relative_to(CONTENT_DIR).as_posix()
            raw = path.read_text(encoding="utf-8")
            parts = raw.split("---", 2)
            body = parts[2] if len(parts) == 3 else raw
            clean = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
            clean = re.sub(r'<section class="footnotes".*?</section>', " ", clean, flags=re.S | re.I)
            blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S)
            sents: list[str] = []
            for blk in blocks:
                plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
                plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
                plain = re.sub(r"\s+", " ", plain).strip()
                for s in re.split(r"(?<=[.!?])\s+", plain):
                    if len(s.split()) > 3:
                        sents.append(s)
            if sents:
                med = statistics.median(len(s.split()) for s in sents)
                if med > 20.0:
                    over_twenty.append(f"{rel}={med:.1f}w")
        self.assertEqual(
            over_twenty,
            [],
            f"Expected all pages at <= 20.0w everyday median, found: {over_twenty}",
        )

    def test_edited_pages_sentence_bounds_and_zero_leaks(self) -> None:
        pages = dict(prose.all_pages())
        baseline = prose.load_baseline()
        errs: list[str] = []
        for name, text in pages.items():
            errs.extend(prose.check_text(name, text, baseline))
        self.assertEqual(errs, [], f"Prose gate errors: {errs}")

        for rel, raw in self.texts.items():
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked 'Base Thesis'")
            _, _, body = raw.split("---", 2)
            clean = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
            clean = re.sub(r'<section class="footnotes".*?</section>', " ", clean, flags=re.S | re.I)
            self.assertNotIn("—", clean, f"{rel} contains em-dash in body prose")
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, clean, f"{rel} leaked {leak!r} into body prose")

    def test_verified_handoff_primary_citations_and_findings(self) -> None:
        builders = self.texts["get-involved/builders.html"]
        for token in (
            "arXiv:2611.17115",
            "Zimo Xu, Wenzhuo Liu, and Hideki Nakayama",
            "13,935 attacked episodes",
            "arXiv:2611.11506",
            "Brijesh Dongol",
            "arXiv:2611.19417",
            "Joshua S. Gans and Richard T. Holden",
        ):
            self.assertIn(token, builders, f"builders.html missing {token!r}")

        labs = self.texts["labs/index.html"]
        for token in (
            "arxiv.org/abs/2610.14646",
            "Shiman Sheng and Mingyu Guo",
            "6.2 to 9.2 percent",
            "arxiv.org/abs/2611.20527",
            "Isabela Villamil",
            "200,065 works contracts",
            "8,728 cover-bidding links",
        ):
            self.assertIn(token, labs, f"labs/index.html missing {token!r}")

        sh = self.texts["labs/shared-horizon.html"]
        for token in (
            "arxiv.org/abs/2611.27567",
            "Collin MacDonald",
            "64 confirmed security bugs",
            "arxiv.org/abs/2611.34603",
            "Jinwei Hu",
            "arxiv.org/abs/2611.34920",
            "Qihao Lin",
            "arxiv.org/abs/2611.31806",
            "Jiayuan Du",
            "1,600 token-billing attacks",
        ):
            self.assertIn(token, sh, f"shared-horizon.html missing {token!r}")


if __name__ == "__main__":
    unittest.main()
