#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 desktop/mobile directional arrowhead parity,
deduplicated researcher disclosures, 62-term (38+14 Base Thesis + Michael Levin cognitive
light-cone + Endel Tulving episodic memory) and 9-citation Base Thesis foundations,
8-source Base Thesis URL provenance, and zero leaked 'Base Thesis' strings across
25 national sovereign papers, frontier lab papers, and safety/loyalty blog essays on cintnet.org (D-2275):
- site/content/blog/an-assistant-that-works-only-for-you.html (#ex-skin-not-glass)
- site/content/blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html (#ex-scoped-memory-resolution)
- site/content/blog/why-field-crews-need-portable-edge-ai-with-a-proof-gate.html (#ex-portable-edge-proof-gate)
- site/content/blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html (#ex-attachment-parity-scorecard-locks)
- site/content/blog/why-safety-checks-should-not-read-your-diary.html (#ex-encrypted-safety-audit)
- site/content/blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html (#ex-workplace-gateway-leases)
- site/content/blog/why-your-assistant-must-pin-your-allergies-and-fence-its-suggestions.html (#ex-pinned-rules-and-fences)
- site/content/blog/why-your-assistant-should-test-its-advice-in-a-local-notebook.html (#ex-local-hypothesis-vault)
- site/content/labs/lab-papers/magic.html (#ex-lp-magic)
- site/content/labs/lab-papers/poolside.html (#ex-lp-poolside)
- site/content/labs/lab-papers/reka-ai.html (#ex-lp-reka-ai)
- site/content/labs/lab-papers/writer.html (#ex-lp-writer)
- site/content/labs/sovereign-papers/australia.html (#ex-sp-australia)
- site/content/labs/sovereign-papers/brazil.html (#ex-sp-brazil)
- site/content/labs/sovereign-papers/canada.html (#ex-sp-canada)
- site/content/labs/sovereign-papers/china.html (#ex-sp-china)
- site/content/labs/sovereign-papers/european-union.html (#ex-sp-european-union)
- site/content/labs/sovereign-papers/france.html (#ex-sp-france)
- site/content/labs/sovereign-papers/india.html (#ex-sp-india)
- site/content/labs/sovereign-papers/israel.html (#ex-sp-israel)
- site/content/labs/sovereign-papers/japan.html (#ex-sp-japan)
- site/content/labs/sovereign-papers/taiwan.html (#ex-sp-taiwan)
- site/content/labs/sovereign-papers/united-arab-emirates.html (#ex-sp-united-arab-emirates)
- site/content/labs/sovereign-papers/united-kingdom.html (#ex-sp-united-kingdom)
- site/content/labs/sovereign-papers/united-states.html (#ex-sp-united-states)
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
    ("blog/an-assistant-that-works-only-for-you.html", "ex-skin-not-glass"),
    ("blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html", "ex-scoped-memory-resolution"),
    ("blog/why-field-crews-need-portable-edge-ai-with-a-proof-gate.html", "ex-portable-edge-proof-gate"),
    ("blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html", "ex-attachment-parity-scorecard-locks"),
    ("blog/why-safety-checks-should-not-read-your-diary.html", "ex-encrypted-safety-audit"),
    ("blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html", "ex-workplace-gateway-leases"),
    ("blog/why-your-assistant-must-pin-your-allergies-and-fence-its-suggestions.html", "ex-pinned-rules-and-fences"),
    ("blog/why-your-assistant-should-test-its-advice-in-a-local-notebook.html", "ex-local-hypothesis-vault"),
    ("labs/lab-papers/magic.html", "ex-lp-magic"),
    ("labs/lab-papers/poolside.html", "ex-lp-poolside"),
    ("labs/lab-papers/reka-ai.html", "ex-lp-reka-ai"),
    ("labs/lab-papers/writer.html", "ex-lp-writer"),
    ("labs/sovereign-papers/australia.html", "ex-sp-australia"),
    ("labs/sovereign-papers/brazil.html", "ex-sp-brazil"),
    ("labs/sovereign-papers/canada.html", "ex-sp-canada"),
    ("labs/sovereign-papers/china.html", "ex-sp-china"),
    ("labs/sovereign-papers/european-union.html", "ex-sp-european-union"),
    ("labs/sovereign-papers/france.html", "ex-sp-france"),
    ("labs/sovereign-papers/india.html", "ex-sp-india"),
    ("labs/sovereign-papers/israel.html", "ex-sp-israel"),
    ("labs/sovereign-papers/japan.html", "ex-sp-japan"),
    ("labs/sovereign-papers/taiwan.html", "ex-sp-taiwan"),
    ("labs/sovereign-papers/united-arab-emirates.html", "ex-sp-united-arab-emirates"),
    ("labs/sovereign-papers/united-kingdom.html", "ex-sp-united-kingdom"),
    ("labs/sovereign-papers/united-states.html", "ex-sp-united-states"),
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


class SitecriticSovereignLabAndSafetyEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_all_twenty_five_explainers_satisfy_spec05_desktop_mobile_arrowheads_and_dark_mode(self) -> None:
        """Every explainer across all 25 pages must provide dual diagram-desktop and diagram-mobile
        SVGs that parse cleanly as XML, expose dark-mode CSS variables (#8FD4B6 / #F09D82),
        maintain >= 11px font sizes, and render >= 3 explicit <line> connectors and >= 3
        directional <polygon> arrowheads in both desktop and mobile views."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*id=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(1)

            for dark_token in ("#8FD4B6", "#F09D82", "prefers-color-scheme: dark", 'data-theme="dark"'):
                self.assertIn(
                    dark_token,
                    raw,
                    f"{rel_path} #{fig_id} missing dark-mode CSS token {dark_token}",
                )

            for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
                svg_m = re.search(
                    rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                    fig_html,
                    flags=re.S,
                )
                self.assertIsNotNone(svg_m, f"{rel_path} #{fig_id} missing {view_cls} SVG")
                svg_str = svg_m.group(0)
                ET.fromstring(svg_str)

                lines = re.findall(r"<line\b", svg_str)
                polys = re.findall(r"<polygon\b", svg_str)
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
        """All 25 pages must have zero duplicate paragraphs inside <aside class='for-researchers'>,
        zero leaked 'Base Thesis' labels anywhere in the HTML, all 62 Base Thesis terms and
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
        """All 25 pages must keep everyday prose free of em-dashes and leaked internal labels,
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
