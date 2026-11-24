#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 desktop/mobile directional arrowhead parity,
deduplicated researcher disclosures, 38+14-term and 9-citation Base Thesis foundations,
Michael Levin cognitive light-cone and multimodal perceptual sensorium grounding,
8-source Base Thesis URL provenance, and zero leaked 'Base Thesis' strings across
the 15 core audience entryways, hubs, and labs workbenches on cintnet.org (D-2262):
- site/content/get-involved/index.html (#ex-five-roles-cycle)
- site/content/get-involved/everyone.html (#ex-everyday-checks)
- site/content/get-involved/builders.html (#ex-builder-circuits)
- site/content/get-involved/researchers.html (#ex-research-agenda)
- site/content/get-involved/policy.html (#ex-policy-procurement-gates)
- site/content/get-involved/labs.html (#ex-lab-safeguards)
- site/content/get-involved/civil-society.html (#ex-civil-society-defense)
- site/content/vision.html (#ex-five-proposals)
- site/content/research.html (#ex-research-status)
- site/content/about/others.html (#ex-connected-rooms)
- site/content/labs/index.html (#ex-sandbox-safety)
- site/content/labs/protocol-inspector.html (#ex-protocol-stack)
- site/content/labs/sensor-boundary.html (#ex-sensor-wind-tunnel)
- site/content/labs/sovereign-authorities.html (#ex-sovereign-authorities-topology)
- site/content/labs/lab-papers/cohere.html (#ex-lp-cohere)
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

PAGE_CASES: tuple[tuple[str, str], ...] = (
    ("get-involved/index.html", "ex-five-roles-cycle"),
    ("get-involved/everyone.html", "ex-everyday-checks"),
    ("get-involved/builders.html", "ex-builder-circuits"),
    ("get-involved/researchers.html", "ex-research-agenda"),
    ("get-involved/policy.html", "ex-policy-procurement-gates"),
    ("get-involved/labs.html", "ex-lab-safeguards"),
    ("get-involved/civil-society.html", "ex-civil-society-defense"),
    ("vision.html", "ex-five-proposals"),
    ("research.html", "ex-research-status"),
    ("about/others.html", "ex-connected-rooms"),
    ("labs/index.html", "ex-sandbox-safety"),
    ("labs/protocol-inspector.html", "ex-protocol-stack"),
    ("labs/sensor-boundary.html", "ex-sensor-wind-tunnel"),
    ("labs/sovereign-authorities.html", "ex-sovereign-authorities-topology"),
    ("labs/lab-papers/cohere.html", "ex-lp-cohere"),
)

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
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

REQUIRED_EIGHT_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
)


class SitecriticAudienceEntrywaysAndCoreWorkbenchesSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_spec05_desktop_and_mobile_directional_arrowheads_and_dark_mode(self) -> None:
        """All 15 explainers must define dark-mode rules, pair .diagram-desktop and .diagram-mobile
        SVGs with >= 3 <line> connectors and >= 3 directional <polygon> arrowheads in both views,
        and enforce >= 11px text."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(0)

            self.assertIn("@media (prefers-color-scheme: dark)", raw, f"{rel_path} missing dark-mode media query")
            self.assertIn("diagram-desktop", fig_html, f"{rel_path} missing diagram-desktop")
            self.assertIn("diagram-mobile", fig_html, f"{rel_path} missing diagram-mobile")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must have desktop + mobile SVGs")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                self.assertGreaterEqual(
                    len(lines),
                    3,
                    f"{rel_path} #{fig_id} {view_name} SVG must have >= 3 <line> connectors (found {len(lines)})",
                )
                self.assertGreaterEqual(
                    len(polys),
                    3,
                    f"{rel_path} #{fig_id} {view_name} SVG must have >= 3 directional <polygon> arrowheads (found {len(polys)})",
                )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs),
                        11.0,
                        f"{rel_path} #{fig_id} {view_name} SVG has font-size={fs} < 11px",
                    )

    def test_deduplicated_researcher_asides_and_full_base_thesis_grounding(self) -> None:
        """All 15 pages must have zero duplicate paragraphs inside <aside class='for-researchers'>,
        zero leaked 'Base Thesis' labels anywhere in the HTML, all 38+14 Base Thesis terms and
        9 canonical citations in researcher asides, and all 8 canonical Base Thesis primary source
        URLs in <section class='footnotes'>."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn(
                "base thesis",
                raw.lower(),
                f"{rel_path} contains internal 'Base Thesis' label",
            )
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")

            for aside_idx, aside_block in enumerate(asides, 1):
                paras = [
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", aside_block, flags=re.S)
                ]
                self.assertEqual(
                    len(paras),
                    len(set(paras)),
                    f"{rel_path} aside #{aside_idx} contains duplicated paragraph text",
                )

            combined_asides = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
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

            footnotes_m = re.search(
                r'<section class="footnotes">(.*?)</section>', raw, flags=re.S
            )
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing <section class='footnotes'>")
            footnotes_html = footnotes_m.group(1)
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(
                    url_token,
                    footnotes_html,
                    f"{rel_path} footnotes missing canonical Base Thesis source URL {url_token!r}",
                )

    def test_everyday_prose_and_anti_leak_invariants(self) -> None:
        """All 15 pages must keep everyday prose free of em-dashes and leaked internal labels,
        and obey <= 22-word median and <= 35-word maximum sentence lengths."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            public_body = re.sub(r'<div id="[a-z-]+-data"[^>]*>.*?</div>', " ", public_body, flags=re.S)
            plain = re.sub(r"<[^>]+>", " ", public_body)
            plain = re.sub(r"\s+", " ", plain).strip()

            self.assertNotIn("—", plain, f"{rel_path} contains em-dash in public prose")
            for forbidden in ("Base Thesis", "Markov blanket", "Exocortex", "Private Autobiographical Ledger"):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(forbidden)}\b", plain, flags=re.I),
                    f"{rel_path} public prose contains forbidden label {forbidden!r}",
                )

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel_path} median sentence > 22 words")


if __name__ == "__main__":
    unittest.main()
