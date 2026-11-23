#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 desktop/mobile directional arrowhead parity,
deduplicated researcher disclosures, 38+14-term and 9-citation Base Thesis foundations,
Michael Levin cognitive light-cone and multimodal perceptual sensorium grounding, and
8-source Base Thesis URL provenance across the seven untouched cintnet.org pages:
- site/content/labs/lab-papers/anthropic.html (#ex-lp-anthropic)
- site/content/labs/lab-papers/deepseek.html (#ex-lp-deepseek)
- site/content/labs/lab-papers/google-deepmind.html (#ex-lp-google-deepmind)
- site/content/labs/lab-papers/openai.html (#ex-lp-openai)
- site/content/labs/lab-papers/safe-superintelligence.html (#ex-lp-safe-superintelligence)
- site/content/labs/lab-overlays.html (#ex-lab-overlays-topology)
- site/content/blog/why-shared-ai-servers-leak-across-tenants.html (#ex-shared-server-isolation)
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
    ("labs/lab-papers/anthropic.html", "ex-lp-anthropic"),
    ("labs/lab-papers/deepseek.html", "ex-lp-deepseek"),
    ("labs/lab-papers/google-deepmind.html", "ex-lp-google-deepmind"),
    ("labs/lab-papers/openai.html", "ex-lp-openai"),
    ("labs/lab-papers/safe-superintelligence.html", "ex-lp-safe-superintelligence"),
    ("labs/lab-overlays.html", "ex-lab-overlays-topology"),
    ("blog/why-shared-ai-servers-leak-across-tenants.html", "ex-shared-server-isolation"),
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


class SitecriticFiveFlagshipLabPapersOverlaysAndSharedServersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_spec05_desktop_and_mobile_directional_arrowheads_and_dark_mode(self) -> None:
        """All seven explainers must define dark-mode #8FD4B6/#F09D82 tokens, pair .diagram-desktop
        and .diagram-mobile SVGs with >= 3 directional <polygon> arrowheads in both views, keep
        < 28 <text> nodes, and enforce >= 11px text."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(0)

            for token in (
                "background: transparent",
                '[data-theme="dark"]',
                "#8FD4B6",
                "#F09D82",
                "diagram-desktop",
                "diagram-mobile",
            ):
                self.assertIn(token, fig_html, f"{rel_path} (#{fig_id}) missing token {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                view_name = "desktop" if idx == 0 else "mobile"
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} {view_name} SVG exceeds 27 <text> nodes")
                for el in text_nodes:
                    fs = el.attrib.get("font-size")
                    if fs is not None:
                        self.assertGreaterEqual(
                            float(fs.replace("px", "")),
                            11.0,
                            f"{rel_path} {view_name} SVG has text below 11px: {fs}",
                        )
                polys = re.findall(r"<polygon\b", svg_str)
                self.assertGreaterEqual(
                    len(polys),
                    3,
                    f"{rel_path} {view_name} SVG must have >= 3 directional <polygon> arrowheads (found {len(polys)})",
                )

    def test_deduplicated_researcher_asides_and_full_base_thesis_grounding(self) -> None:
        """All seven pages must have zero duplicate paragraphs inside <aside class='for-researchers'>,
        anchor all 38+14 Base Thesis terms and 9 canonical citations, and include all 8 canonical
        Base Thesis primary source URLs in <section class='footnotes'>."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', raw, flags=re.S)
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")

            for aside_idx, aside_block in enumerate(asides, 1):
                paras = [
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                    for p in re.findall(r"<p>(.*?)</p>", aside_block, flags=re.S)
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

    def test_claim_first_openings_and_everyday_prose_invariants(self) -> None:
        """All seven pages must open sentence 1 with their takeaway claim, keep everyday prose
        free of leaked internal labels and negative contrasts, and obey sentence-length bounds."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            _, fm, body = raw.split("---", 2)
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()

            first_p = re.search(r'<p(?:\s+class="big")?>(.*?)</p>', body, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening paragraph")
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} opening paragraph does not start with takeaway claim",
            )

            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            public_body = re.sub(r'<div id="lab-overlays-data"[^>]*>.*?</div>', " ", public_body, flags=re.S)
            plain = re.sub(r"<[^>]+>", " ", public_body)
            plain = re.sub(r"\s+", " ", plain).strip()

            self.assertNotIn("—", plain, f"{rel_path} contains em-dash in public prose")
            for forbidden in ("rather than", "instead of", "not only", "not merely", "Base Thesis", "Markov blanket", "Exocortex"):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(forbidden)}\b", plain, flags=re.I),
                    f"{rel_path} public prose contains forbidden phrase {forbidden!r}",
                )

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel_path} median sentence > 22 words")


if __name__ == "__main__":
    unittest.main()
