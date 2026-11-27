#!/usr/bin/env python3
"""Deterministic regression suite for primary-source synthesis on /research/ and /about/others/
covering WADJET atomic chip dispatch, PULSAR-V DMA attestation, TASK addressed memory steering,
AfterDeleteBench lineage deletion, FlashProve-Next verifiable API inference, zkARc policy proofs,
structured health risk communication, MirrorCode black-box reimplementation, joint audit sizing,
contrastive reward-seeking belief updates, and Isabelle/HOL + Verus proof checkers (D-2486)."""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest

SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
RESEARCH_FILE = SITE_ROOT / "content" / "research.html"
OTHERS_FILE = SITE_ROOT / "content" / "about" / "others.html"

EXPECTED_ARXIV_IDS: tuple[str, ...] = (
    "2611.33406",
    "2611.24135",
    "2611.34762",
    "2611.26983",
    "2611.31942",
    "2611.33741",
    "2611.10031",
    "2606.30182",
    "2611.31968",
    "2607.18966",
    "2611.28704",
)

EXPECTED_SYSTEMS_AND_AUTHORS: tuple[str, ...] = (
    "WADJET",
    "El-Hadedy",
    "PULSAR-V",
    "Lentini",
    "TASK Memory",
    "Zhao",
    "FlashProve-Next",
    "Liang Song",
    "zkARc",
    "Wyatt Benno",
    "Jiawei Zhou",
    "MirrorCode",
    "Adamczewski",
    "Salil Goyal",
    "jmark",
    "Tobias Philipp",
)


class ResearchAtomicDispatchAddressedMemoryAndVerifiableInferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.research = RESEARCH_FILE.read_text(encoding="utf-8")
        cls.others = OTHERS_FILE.read_text(encoding="utf-8")

    def test_primary_sources_present_in_research_and_others(self) -> None:
        for ax_id in EXPECTED_ARXIV_IDS:
            self.assertIn(ax_id, self.research, f"research.html missing arXiv:{ax_id}")
            self.assertIn(ax_id, self.others, f"others.html missing arXiv:{ax_id}")
        for token in EXPECTED_SYSTEMS_AND_AUTHORS:
            self.assertIn(token, self.research, f"research.html missing {token!r}")
            self.assertIn(token, self.others, f"others.html missing {token!r}")
        for fn_id in range(174, 183):
            self.assertIn(f'id="fn{fn_id}"', self.others, f"others.html missing footnote fn{fn_id}")
            self.assertIn(f'href="#fn{fn_id}"', self.others, f"others.html missing citation link #fn{fn_id}")

    def test_everyday_voice_zero_contrasts_and_anti_leakage(self) -> None:
        for label, raw in (("research.html", self.research), ("others.html", self.others)):
            self.assertNotIn("base thesis", raw.lower(), f"{label} leaked 'Base Thesis'")
            _, _, body = raw.split("---", 2)
            html_no_urls = re.sub(r'href="[^"]*"', "", body)
            text_only = re.sub(r"<[^>]+>", " ", html_no_urls)
            for forbidden in ("rather than", "instead of", "not just", "not only", "not merely"):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(forbidden)}\b", text_only, flags=re.I),
                    f"{label} contains negative contrast {forbidden!r}",
                )

            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()
            self.assertNotIn("—", plain, f"{label} contains em-dash in public prose")
            for leak in ("Markov blanket", "exocortex", "Private Autobiographical Ledger", "Wide Network Ledger"):
                self.assertNotIn(leak.lower(), plain.lower(), f"{label} leaked {leak!r} into everyday prose")

            paragraphs = re.findall(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{label} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 20.0, f"{label} median sentence > 20w")


if __name__ == "__main__":
    unittest.main()
