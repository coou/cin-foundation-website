#!/usr/bin/env python3
"""Deterministic verification suite for sub-70-word everyday paragraphs, claim-first
openings, Spec 05 responsive/accessibility parity, blinded-sabotage and API-relay citation
grounding, and five-primitive Base Thesis provenance across six cintnet.org essays:
- blog/when-every-assistant-agrees.html (#ex-deliberation-diversity)
- blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html (#ex-scoped-memory-resolution)
- blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html (#ex-attachment-parity-scorecard-locks)
- blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html (#ex-rehearsal-diff-airlock)
- blog/beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html (#ex-dystopian-offramp)
- blog/one-election-cycle-for-the-industrial-revolution.html (#ex-election-cycle-clock)
"""
from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

CONTENT_DIR = pathlib.Path(__file__).resolve().parents[1] / "content"

PAGE_CASES = (
    ("blog/when-every-assistant-agrees.html", "ex-deliberation-diversity"),
    (
        "blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html",
        "ex-scoped-memory-resolution",
    ),
    (
        "blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html",
        "ex-attachment-parity-scorecard-locks",
    ),
    (
        "blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html",
        "ex-rehearsal-diff-airlock",
    ),
    (
        "blog/beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html",
        "ex-dystopian-offramp",
    ),
    (
        "blog/one-election-cycle-for-the-industrial-revolution.html",
        "ex-election-cycle-clock",
    ),
)

FIVE_BASE_THESIS_PAGES = PAGE_CASES[1:]

REQUIRED_63_BASE_THESIS_TERMS = (
    "egocentric",
    "sensorium",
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
    "Endel Tulving",
    "Tulving",
    "Signed Is Not True",
    "analog hole",
    "Kevin Fu",
    "Wenyuan Xu",
    "Fu &amp; Xu, 2018",
    "1:1",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Clark &amp; Chalmers, 1998",
    "Good Regulator",
    "Conant &amp; Ashby, 1970",
    "do(x)",
    "Pearl, 2009",
    "Thompson, 1984",
    "information fiduciary",
    "Jack Balkin",
    "Balkin, 2016",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Friston, 2010",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
    "Object-Capability",
    "capability lease",
    "Jack B. Dennis",
    "Earl C. Van Horn",
    "Dennis &amp; Van Horn, 1966",
    "3f + 1",
    "Byzantine",
    "polycentric",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "Meidner, 1978",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)


class EditorSixOversightMemoryAndDeliberationEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_01_claim_first_openings_and_sub_70_word_everyday_paragraphs(self) -> None:
        for rel_path, _ in PAGE_CASES:
            text = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway")
            takeaway = takeaway_m.group(1).strip()

            body = re.split(r"---\r?\n", text, maxsplit=2)[2]
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening <p>")
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} opening <p> must start with takeaway claim",
            )

            everyday = re.sub(
                r"<(aside|section|style|script|figure|svg)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.S,
            )
            for m_p in re.finditer(r"<p(?:\s+[^>]*)?>(.*?)</p>", everyday, flags=re.S):
                words = re.sub(r"<[^>]+>", " ", m_p.group(1)).split()
                self.assertLessEqual(
                    len(words),
                    70,
                    f"{rel_path} has paragraph > 70 words ({len(words)}w): {' '.join(words[:14])}...",
                )

            clean = re.sub(r"</(h[1-6]|p|li|div)>", ". ", everyday, flags=re.I)
            clean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", clean)).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash")
            sentences = [
                s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3
            ]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median > 20w")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35w")

    def test_02_spec05_dual_svgs_breakpoints_and_deliberation_group_role(self) -> None:
        self.assertIn(
            '<figure class="explainer" id="ex-deliberation-diversity" role="group">',
            self.texts["blog/when-every-assistant-agrees.html"],
        )
        for rel_path, fig_id in PAGE_CASES:
            text = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>.*?</figure>', text, flags=re.S
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(0)
            for token in (
                "background: transparent",
                "@media (prefers-color-scheme: dark)",
                '[data-theme="dark"]',
                "#8FD4B6",
                "#F09D82",
                "diagram-desktop",
                "diagram-mobile",
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
            ):
                self.assertIn(token, fig_html, f"{rel_path} #{fig_id} missing {token!r}")

            svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svg_blocks), 2, f"{rel_path} must have desktop + mobile SVGs")
            for svg_raw in svg_blocks:
                root = ET.fromstring(svg_raw)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertGreaterEqual(len(re.findall(r"<polygon\b", svg_raw)), 2)

    def test_03_sabotage_relay_citations_and_63_term_base_thesis_provenance(self) -> None:
        for sab_rel in (
            "blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html",
            "blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html",
        ):
            t = self.texts[sab_rel]
            self.assertIn("arXiv:2611.21832", t, f"{sab_rel} missing Shenoy sabotage study")
            self.assertIn("arXiv:2611.07650", t, f"{sab_rel} missing Wu relay study")
            self.assertIn("/labs/simulations/", t, f"{sab_rel} missing Simulations link")

        for rel_path, _ in FIVE_BASE_THESIS_PAGES:
            text = self.texts[rel_path]
            aside_m = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, flags=re.S
            )
            self.assertIsNotNone(aside_m, f"{rel_path} missing researcher aside")
            aside = aside_m.group(1)
            for term in REQUIRED_63_BASE_THESIS_TERMS:
                self.assertIn(term, aside, f"{rel_path} aside missing Base Thesis term {term!r}")


if __name__ == "__main__":
    unittest.main()
