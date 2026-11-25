#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 dual-breakpoint (640px + 600px)
mobile/dark-mode SVG parity, zero <svg height='auto'> attributes, claim-first
openings matching front-matter takeaway, live contact@cintnet.org and GitHub
Discussions errata intake, and complete 63-term / 9-citation / 9-source five-primitive
Base Thesis grounding across the Canon and Founder pages on cintnet.org (D-2339):
- site/content/about/principles.html (#ex-principles-floor)
- site/content/about/governance.html (#ex-governance-stages)
- site/content/corrections.html (#ex-corrections-lifecycle)
- site/content/about/constitution.html (#ex-constitutional-stack)
- site/content/about/founder.html (#ex-cellular-coordination)
"""

from __future__ import annotations

import html
from pathlib import Path
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_DIR = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

PAGE_CASES: tuple[tuple[str, str], ...] = (
    ("about/principles.html", "ex-principles-floor"),
    ("about/governance.html", "ex-governance-stages"),
    ("corrections.html", "ex-corrections-lifecycle"),
    ("about/constitution.html", "ex-constitutional-stack"),
    ("about/founder.html", "ex-cellular-coordination"),
)

CLAIM_FIRST_PAGES: tuple[str, ...] = (
    "about/principles.html",
    "about/governance.html",
    "corrections.html",
    "about/constitution.html",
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
    "RFC 9334",
    "optical data diode",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "transduction realism",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu & Xu",
    "Kevin Fu",
    "Wenyuan Xu",
    "1:1",
    "exocortex",
    "Bach",
    "Joscha Bach",
    "Extended Mind",
    "Clark & Chalmers",
    "Andy Clark",
    "David Chalmers",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Balkin",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Friston",
    "Karl Friston",
    "Private Autobiographical Ledger",
    "Public Attestation and Escrow Ledger",
    "Public Attestation & Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Dennis",
    "Van Horn",
    "3f + 1",
    "Byzantine",
    "polycentric",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Meluso",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "Stodder",
    "James Stodder",
    "Meidner",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Ostrom",
    "Elinor Ostrom",
    "Levin",
    "Michael Levin",
    "cognitive light cone",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_NINE_CITATIONS: tuple[str, ...] = (
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark & Chalmers, 1998",
    "Thompson, 1984",
    "Conant & Ashby, 1970",
    "Dennis & Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)

CANONICAL_PRIMARY_SOURCES: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
    "CBO9780511807763",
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
)

FORBIDDEN_HUMANIZER_WORDS: tuple[str, ...] = (
    "delve",
    "tapestry",
    "testament",
    "underscore",
    "showcase",
    "foster",
    "pivotal",
    "intricate",
    "realm",
    "vibrant",
    "seamless",
    "crucial",
    "landscape",
)


def _extract_visible_prose(raw: str) -> str:
    body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
    body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<section\b[^>]*class=["\']footnotes["\'].*?</section>', " ", body, flags=re.DOTALL)
    body = re.sub(r"<sup>.*?</sup>", "", body, flags=re.DOTALL)
    body = re.sub(r"</(h[1-6]|p|li|ol|ul|div)>", ". ", body)
    text = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


class CanonFourPagesSpec05AndBaseThesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_claim_first_openings_and_live_cross_links(self) -> None:
        """All four Canon pages must open with a <p class='big'> matching takeaway[:45] (<= 45 words)
        and link /about/constitution/, contact@cintnet.org, and GitHub Discussions."""
        for rel_path in CLAIM_FIRST_PAGES:
            raw = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing frontmatter takeaway")
            takeaway = takeaway_m.group(1).strip().strip('"').strip("'")

            big_m = re.search(r'<p class="big">(.*?)</p>', raw, flags=re.DOTALL)
            self.assertIsNotNone(big_m, f"{rel_path} missing <p class='big'> opener")
            big_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", big_m.group(1))).strip()
            self.assertTrue(
                big_plain.startswith(takeaway[:45]),
                f"{rel_path} <p class='big'> does not begin with takeaway[:45]: {big_plain!r} vs {takeaway[:45]!r}",
            )
            self.assertLessEqual(
                len(big_plain.split()),
                45,
                f"{rel_path} <p class='big'> exceeds 45-word claim-first bound",
            )

        self.assertIn('href="/about/constitution/"', self.texts["about/principles.html"])
        self.assertIn('href="/about/constitution/"', self.texts["about/governance.html"])
        self.assertIn('href="/labs/lab-overlays/"', self.texts["about/governance.html"])
        self.assertIn("mailto:contact@cintnet.org", self.texts["corrections.html"])
        self.assertIn("https://github.com/cintnet/cin-site/discussions", self.texts["corrections.html"])

    def test_spec05_dual_breakpoint_dark_mode_and_zero_height_auto_svgs(self) -> None:
        """All five Canon and Founder SVG explainers must have zero <svg height='auto'> attributes,
        define both 640px and 600px responsive breakpoints, dark-mode #8FD4B6/#F09D82 contrast
        tokens, >= 3 <line> and >= 3 <polygon> arrowheads, and >= 11px text."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertIsNone(
                re.search(r'<svg\b[^>]*\bheight=["\']auto["\']', raw),
                f"{rel_path} contains invalid <svg height='auto'> attribute",
            )
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(0)

            for token in (
                "background: transparent",
                "#8FD4B6",
                "#F09D82",
                "@media (prefers-color-scheme: dark)",
                'data-theme="dark"',
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
                "diagram-desktop",
                "diagram-mobile",
            ):
                self.assertIn(token, fig_html, f"{rel_path} #{fig_id} missing Spec 05 token: {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                view_name = "desktop" if idx == 0 else "mobile"
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertGreaterEqual(
                    len(re.findall(r"<line\b", svg_str)),
                    3,
                    f"{rel_path} #{fig_id} {view_name} SVG must have >= 3 <line> connectors",
                )
                self.assertGreaterEqual(
                    len(re.findall(r"<polygon\b", svg_str)),
                    3,
                    f"{rel_path} #{fig_id} {view_name} SVG must have >= 3 <polygon> arrowheads",
                )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs),
                        11.0,
                        f"{rel_path} #{fig_id} {view_name} SVG has font-size={fs} < 11px",
                    )

    def test_63_term_five_primitive_base_thesis_and_nine_primary_sources(self) -> None:
        """All five pages must disclose all 63 canonical five-primitive Base Thesis terms and
        9 canonical citations inside <aside class='for-researchers'> and 9 primary source URLs
        in <section class='footnotes'>, with zero internal label leaks in everyday prose."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.DOTALL,
            )
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} missing <aside class='for-researchers'>")
            combined_aside = html.unescape("\n".join(asides))

            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(
                    term,
                    combined_aside,
                    f"{rel_path} <aside class='for-researchers'> missing Base Thesis term '{term}'",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    combined_aside,
                    f"{rel_path} <aside class='for-researchers'> missing canonical citation '{cite}'",
                )

            footnotes_m = re.search(
                r'<section class="footnotes">(.*?)</section>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing <section class='footnotes'>")
            footnotes_html = footnotes_m.group(1).lower()
            for src in CANONICAL_PRIMARY_SOURCES:
                self.assertIn(
                    src.lower(),
                    footnotes_html,
                    f"{rel_path} footnotes missing canonical primary source '{src}'",
                )

            prose = _extract_visible_prose(raw)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(
                    leak,
                    prose,
                    f"{rel_path} leaked internal architecture label '{leak}' into everyday prose",
                )

    def test_voice_humanizer_and_sentence_length_invariants(self) -> None:
        """All five pages must contain zero em-dashes or stock AI words, zero 'instead of',
        'not only', 'not merely', or 'not just' constructions, median sentence length <= 20w,
        and max sentence length <= 35w."""
        contrast_re = re.compile(r"\b(?:instead of|not only|not merely|not just)\b", re.IGNORECASE)
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            prose = _extract_visible_prose(raw)
            self.assertNotIn("—", prose, f"{rel_path} contains em-dash in body prose")
            self.assertIsNone(
                contrast_re.search(prose),
                f"{rel_path} body prose contains negative contrast phrasing: {contrast_re.findall(prose)}",
            )

            lower = prose.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertIsNone(
                    re.search(rf"\b{word}\b", lower),
                    f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                )

            sentences = [
                s.strip()
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', prose)
                if len(s.strip().split()) > 3
            ]
            self.assertGreaterEqual(len(sentences), 18, f"{rel_path} has too few sentences")
            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(lengths),
                20.0,
                f"{rel_path} median sentence length {statistics.median(lengths)} > 20.0 words",
            )
            self.assertLessEqual(
                max(lengths),
                35,
                f"{rel_path} max sentence length {max(lengths)} > 35 words",
            )


if __name__ == "__main__":
    unittest.main()
