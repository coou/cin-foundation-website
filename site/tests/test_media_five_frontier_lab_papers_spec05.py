#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 dual-breakpoint (640px + 600px)
mobile/dark-mode SVG parity, desktop and mobile directional arrowhead connectors,
claim-first openings, zero-contrast prose invariants, and complete 63-term
five-primitive Base Thesis researcher disclosures and 9 canonical primary source
citations across five flagship frontier lab technical papers (D-2335):
- site/content/labs/lab-papers/anthropic.html (#ex-lp-anthropic)
- site/content/labs/lab-papers/deepseek.html (#ex-lp-deepseek)
- site/content/labs/lab-papers/google-deepmind.html (#ex-lp-google-deepmind)
- site/content/labs/lab-papers/openai.html (#ex-lp-openai)
- site/content/labs/lab-papers/safe-superintelligence.html (#ex-lp-safe-superintelligence)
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
    ("labs/lab-papers/anthropic.html", "ex-lp-anthropic"),
    ("labs/lab-papers/deepseek.html", "ex-lp-deepseek"),
    ("labs/lab-papers/google-deepmind.html", "ex-lp-google-deepmind"),
    ("labs/lab-papers/openai.html", "ex-lp-openai"),
    ("labs/lab-papers/safe-superintelligence.html", "ex-lp-safe-superintelligence"),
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
    "MMCT",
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
    body = re.sub(
        r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
        " ",
        body,
        flags=re.DOTALL,
    )
    body = re.sub(
        r"<(style|script|figure|svg|aside|nav)[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.DOTALL,
    )
    body = re.sub(r"</(h[1-6]|p|li|div|span|a)>", ". ", body)
    text = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", text).strip()


class MediaFiveFrontierLabPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_spec05_dual_breakpoints_dark_mode_and_directional_svgs(self) -> None:
        """All five frontier lab architecture explainers must define both 640px and 600px
        responsive breakpoints, prefers-color-scheme: dark and [data-theme='dark'] with
        #8FD4B6/#F09D82, dual desktop/mobile SVGs, >=11px text, <=310px mobile bounds,
        and >=3 directional <line> and <polygon> connectors in both desktop and mobile views."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"Missing figure #{fig_id} in {rel_path}")
            fig_html = fig_m.group(0)

            for token in (
                "background: transparent",
                "border-top: 1px solid",
                "border-bottom: 1px solid",
                "@media (prefers-color-scheme: dark)",
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
                ':root[data-theme="dark"]',
                '[data-theme="dark"]',
                "diagram-desktop",
                "diagram-mobile",
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(token, fig_html, f"{rel_path} (#{fig_id}) missing Spec 05 token: {token}")

            self.assertIsNone(
                re.search(r"<svg\b[^>]*\bheight=", fig_html),
                f"{rel_path} (#{fig_id}) contains invalid height attribute on <svg>",
            )

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} (#{fig_id}) must contain desktop + mobile SVGs")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertIsNotNone(root.find("title"), f"{rel_path} {view_name} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{rel_path} {view_name} SVG missing <desc>")
                lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
                polygons = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                self.assertGreaterEqual(
                    len(lines),
                    3,
                    f"{rel_path} {view_name} SVG must contain >=3 directional <line> connectors",
                )
                self.assertGreaterEqual(
                    len(polygons),
                    3,
                    f"{rel_path} {view_name} SVG must contain >=3 directional <polygon> arrowheads",
                )
                for elem in root.iter():
                    if elem.tag.split("}")[-1] == "text":
                        fs = elem.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} {view_name} SVG has <text> below 11px: {fs}",
                            )

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 310.0, f"{rel_path} mobile viewBox width > 310")
            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11").replace("px", ""))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = (
                    x + (est_w / 2)
                    if anchor == "middle"
                    else (x if anchor == "end" else x + est_w)
                )
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound ({right_edge:.1f})",
                )

    def test_base_thesis_63_term_grounding_and_nine_primary_sources(self) -> None:
        """All five frontier lab papers must reference all 63 canonical five-primitive Base Thesis
        terms and 9 researcher citations inside <aside class='for-researchers'>, include all 9
        canonical primary source identifiers in <section class='footnotes'>, open claim-first,
        and leak zero internal architecture labels into everyday prose."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} contains internal 'Base Thesis' label")
            asides = re.findall(
                r'<aside class="for-researchers">(.*?)</aside>',
                raw,
                flags=re.DOTALL,
            )
            self.assertEqual(len(asides), 5, f"{rel_path} must contain 5 researcher asides")
            aside_html = html.unescape("\n".join(asides))
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(
                    term,
                    aside_html,
                    f"{rel_path} <aside class='for-researchers'> missing Base Thesis term '{term}'",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    aside_html,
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

            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing frontmatter takeaway")
            takeaway = takeaway_m.group(1).strip().strip('"').strip("'")
            body = re.split(r"---\r?\n", raw, maxsplit=2)[2]
            first_p = re.search(r'<p class="big">(.*?)</p>', body, flags=re.DOTALL)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening <p class='big'>")
            first_p_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", first_p.group(1))).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} opening <p class='big'> does not begin with takeaway",
            )

            prose = _extract_visible_prose(raw)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(
                    leak,
                    prose,
                    f"{rel_path} leaked internal architecture label '{leak}' into everyday prose",
                )

    def test_zero_contrast_prose_and_sentence_length_invariants(self) -> None:
        """All five frontier lab papers must eliminate negative contrast constructions,
        contain zero em-dashes or stock AI words, and maintain median <= 20w and max <= 35w."""
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely|not just)\b", re.IGNORECASE)
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
            self.assertIsNone(
                contrast_re.search(body),
                f"{rel_path} body contains negative contrast phrasing: {contrast_re.findall(body)}",
            )

            prose = _extract_visible_prose(raw)
            self.assertNotIn("—", prose, f"{rel_path} contains em-dash in body prose")
            lower = prose.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertIsNone(
                    re.search(rf"\b{word}\b", lower),
                    f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                )

            sentences = [
                s.strip()
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', prose)
                if len(s.strip().split()) > 2
            ]
            self.assertGreaterEqual(len(sentences), 20, f"{rel_path} has too few sentences")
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
