#!/usr/bin/env python3
"""Deterministic regression suite for claim-first openings, zero negative contrasts,
deduplicated 62-term Base Thesis researcher provenance, and November 2026 oversight
and audience-boundary primary-source credits across /about/others/, /get-involved/builders/,
and /research/ (gemini-editor)."""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

TARGET_PAGES: tuple[str, ...] = (
    "about/others.html",
    "get-involved/builders.html",
    "research.html",
)

REQUIRED_62_BASE_THESIS_TERMS: tuple[str, ...] = (
    "multimodal egocentric",
    "perceptual sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "9334",
    "optical data diode",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu",
    "Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Michael Levin",
    "cognitive light cone",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
    "Object-Capability",
    "capability lease",
    "Dennis",
    "Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_NINE_CITATIONS: tuple[str, ...] = (
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark &amp; Chalmers, 1998",
    "Thompson, 1984",
    "Conant &amp; Ashby, 1970",
    "Dennis &amp; Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)


class EditorOthersBuildersResearchZeroContrastAndOversightCreditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path in TARGET_PAGES
        }

    def test_claim_first_openings_and_zero_negative_contrasts(self) -> None:
        for rel_path in TARGET_PAGES:
            raw = self.texts[rel_path]
            _, fm, body = raw.split("---", 2)
            m_takeaway = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(m_takeaway, f"{rel_path} missing takeaway front-matter")
            takeaway = m_takeaway.group(1).strip()

            m_first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(m_first_p, f"{rel_path} missing opening <p>")
            first_p = re.sub(r"<[^>]+>", "", m_first_p.group(1)).strip()
            self.assertTrue(
                first_p.startswith(takeaway[:45]),
                f"{rel_path} opening paragraph must begin with takeaway claim: {first_p[:80]}",
            )

            html_no_urls = re.sub(r'href="[^"]*"', "", body)
            text_only = re.sub(r"<[^>]+>", " ", html_no_urls)
            for forbidden in ("rather than", "instead of", "not just", "not only", "not merely"):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(forbidden)}\b", text_only, flags=re.I),
                    f"{rel_path} contains negative contrast {forbidden!r}",
                )
            self.assertIsNone(
                re.search(r"(?:^|[.!?]\s+)Instead,", text_only),
                f"{rel_path} contains sentence-initial 'Instead,'",
            )

    def test_oversight_capacity_intervention_utility_and_audience_boundary_credits(self) -> None:
        for rel_path in ("about/others.html", "get-involved/builders.html"):
            raw = self.texts[rel_path]
            for token in (
                "2611.25599",
                "2606.21399",
                "2606.08919",
                "2608.17148",
                "2611.01620",
                "Meghana Aparna Sistla",
                "Chubin Zhang",
                "Emre Turan",
                "Sibo Liu",
                "Sichao Li",
                "Tether",
            ):
                self.assertIn(token, raw, f"{rel_path} missing primary-source credit {token!r}")

    def test_62_term_base_thesis_deduplicated_asides_and_sentence_bounds(self) -> None:
        for rel_path in TARGET_PAGES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked internal 'Base Thesis' label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")
            combined_asides = "\n".join(asides)
            self.assertNotIn(
                "Five-primitive architectural provenance summary:",
                combined_asides,
                f"{rel_path} contains duplicate researcher provenance summary paragraph",
            )
            self.assertNotIn(
                "Andy Clark &amp; David Chalmers, Andy Clark and David Chalmers",
                combined_asides,
                f"{rel_path} contains duplicated Clark & Chalmers author string",
            )
            for term in REQUIRED_62_BASE_THESIS_TERMS:
                self.assertIn(
                    term.lower(),
                    combined_asides.lower(),
                    f"{rel_path} researcher asides missing Base Thesis term {term!r}",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    combined_asides,
                    f"{rel_path} researcher asides missing canonical citation {cite!r}",
                )

            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()
            self.assertNotIn("—", plain, f"{rel_path} contains em-dash in public prose")

            paragraphs = re.findall(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35 words: {sent}")
            self.assertLessEqual(
                statistics.median(lengths),
                20.0,
                f"{rel_path} median sentence length {statistics.median(lengths)} > 20 words",
            )


if __name__ == "__main__":
    unittest.main()
