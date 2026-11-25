#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 dual-breakpoint (640px + 600px)
mobile/dark-mode SVG parity, desktop and mobile directional arrowhead connectors,
claim-first openings, duplicate-word-free and zero-contrast prose invariants, and
complete 63-term five-primitive Base Thesis researcher disclosures and 9 canonical
primary source footnote URLs across the remaining eight national and multilateral
sovereign governance papers and the Sovereign Authorities Atlas (D-2337):
- site/content/labs/sovereign-authorities.html (#ex-sovereign-authorities-topology)
- site/content/labs/sovereign-papers/brics-south-coop.html (#ex-sp-brics-south-coop)
- site/content/labs/sovereign-papers/ilo-tripartite.html (#ex-sp-ilo-tripartite)
- site/content/labs/sovereign-papers/itu-telecom.html (#ex-sp-itu-telecom)
- site/content/labs/sovereign-papers/kenya-african-union.html (#ex-sp-kenya-african-union)
- site/content/labs/sovereign-papers/mexico-latam.html (#ex-sp-mexico-latam)
- site/content/labs/sovereign-papers/nordic-baltic.html (#ex-sp-nordic-baltic)
- site/content/labs/sovereign-papers/switzerland.html (#ex-sp-switzerland)
- site/content/labs/sovereign-papers/un-multilateral.html (#ex-sp-un-multilateral)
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
    ("labs/sovereign-authorities.html", "ex-sovereign-authorities-topology"),
    ("labs/sovereign-papers/brics-south-coop.html", "ex-sp-brics-south-coop"),
    ("labs/sovereign-papers/ilo-tripartite.html", "ex-sp-ilo-tripartite"),
    ("labs/sovereign-papers/itu-telecom.html", "ex-sp-itu-telecom"),
    ("labs/sovereign-papers/kenya-african-union.html", "ex-sp-kenya-african-union"),
    ("labs/sovereign-papers/mexico-latam.html", "ex-sp-mexico-latam"),
    ("labs/sovereign-papers/nordic-baltic.html", "ex-sp-nordic-baltic"),
    ("labs/sovereign-papers/switzerland.html", "ex-sp-switzerland"),
    ("labs/sovereign-papers/un-multilateral.html", "ex-sp-un-multilateral"),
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
    "Public Attestation & Escrow Ledger",
    "Public Attestation and Escrow Ledger",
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
    "10.1017/cbo9780511807763",
)

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation & Escrow Ledger",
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
)


def _extract_visible_paragraphs(raw_html: str) -> list[str]:
    body = re.sub(r"^---.*?---\s*", "", raw_html, flags=re.DOTALL)
    body = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
    body = re.sub(r"<figure\b[^>]*>.*?</figure>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<style\b[^>]*>.*?</style>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<script\b[^>]*>.*?</script>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<div\b[^>]*\bhidden\b[^>]*>.*?</div>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<nav\b[^>]*>.*?</nav>", " ", body, flags=re.DOTALL)
    paras: list[str] = []
    for m in re.finditer(r"<p(\s+[^>]*)?>(.*?)</p>", body, flags=re.DOTALL):
        attrs = m.group(1) or ""
        if any(cls in attrs for cls in ("lp-sec-kicker", "eyebrow", "label", "sa-count-status")):
            continue
        p_html = re.sub(r"<sup>.*?</sup>", "", m.group(2), flags=re.DOTALL)
        p_text = html.unescape(re.sub(r"<[^>]+>", " ", p_html))
        p_text = re.sub(r"\s+", " ", p_text).strip()
        if p_text:
            paras.append(p_text)
    return paras


def _extract_visible_prose(raw_html: str) -> str:
    return " ".join(_extract_visible_paragraphs(raw_html))


class SitecriticRemainingEightSovereignPapersAndAtlasSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts: dict[str, str] = {}
        for rel_path, _ in PAGE_CASES:
            path = CONTENT_DIR / rel_path
            assert path.exists(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_dual_breakpoint_dark_mode_and_directional_svg_arrowheads(self) -> None:
        """All nine pages must define Spec 05 dark-mode CSS (#8FD4B6/#F09D82) under both
        prefers-color-scheme: dark and :root[data-theme='dark'], dual 640px and 600px
        responsive media queries, and >= 3 <line> connectors and >= 3 directional <polygon>
        arrowheads in both desktop and mobile SVGs."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(1)

            for token in (
                "background: transparent",
                "text-align: left",
                "@media (prefers-color-scheme: dark)",
                f':root[data-theme="dark"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
                'class="diagram-desktop"',
                'class="diagram-mobile"',
            ):
                self.assertIn(token, fig_html, f"{rel_path} #{fig_id} missing Spec 05 token '{token}'")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{rel_path} {view_name} SVG missing role='img'")
                self.assertIsNotNone(root.find("title"), f"{rel_path} {view_name} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{rel_path} {view_name} SVG missing <desc>")

                lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                texts = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertGreaterEqual(
                    len(lines),
                    3,
                    f"{rel_path} #{fig_id} {view_name} SVG has {len(lines)} <line> connectors (expected >= 3)",
                )
                self.assertGreaterEqual(
                    len(polys),
                    3,
                    f"{rel_path} #{fig_id} {view_name} SVG has {len(polys)} <polygon> arrowheads (expected >= 3)",
                )
                self.assertLess(
                    len(texts),
                    28,
                    f"{rel_path} #{fig_id} {view_name} SVG has {len(texts)} <text> nodes (must be < 28)",
                )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs),
                        11.0,
                        f"{rel_path} #{fig_id} {view_name} SVG has font-size={fs} < 11px",
                    )

                if view_name == "mobile":
                    vb = root.attrib.get("viewBox", "0 0 999 0").split()
                    self.assertLessEqual(
                        float(vb[2]),
                        330.0,
                        f"{rel_path} #{fig_id} mobile viewBox width {vb[2]} > 330",
                    )
                    for el in root.iter():
                        if el.tag.split("}")[-1] == "rect" and "x" in el.attrib and "width" in el.attrib:
                            right_edge = float(el.attrib["x"]) + float(el.attrib["width"])
                            self.assertLessEqual(
                                right_edge,
                                310.0,
                                f"{rel_path} #{fig_id} mobile rect right edge {right_edge} > 310",
                            )

    def test_63_term_base_thesis_and_nine_canonical_primary_sources(self) -> None:
        """All nine pages must reference all 63 canonical five-primitive Base Thesis terms
        and 9 researcher citations inside <aside class='for-researchers'>, include all 9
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
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")
            if rel_path.startswith("labs/sovereign-papers/"):
                self.assertEqual(len(asides), 5, f"{rel_path} must contain 5 researcher asides")

            for aside_idx, aside_block in enumerate(asides, 1):
                paras = [
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", aside_block, flags=re.DOTALL)
                ]
                self.assertEqual(
                    len(paras),
                    len(set(paras)),
                    f"{rel_path} aside #{aside_idx} contains duplicated paragraph text",
                )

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

    def test_zero_contrast_no_duplicate_words_and_sentence_length_invariants(self) -> None:
        """All nine pages must eliminate negative contrast constructions and duplicated-word
        typos ('physical physical', 'signed signed'), contain zero em-dashes or stock AI words,
        and maintain median <= 20w and max <= 35w."""
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely|not just)\b", re.IGNORECASE)
        dup_word_re = re.compile(r"\b(?:physical|signed)\s+(?:physical|signed)\b", re.IGNORECASE)
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
            body_without_payload = re.sub(r"<div\b[^>]*\bhidden\b[^>]*>.*?</div>", "", body, flags=re.DOTALL)
            self.assertIsNone(
                contrast_re.search(body_without_payload),
                f"{rel_path} body contains negative contrast phrasing: {contrast_re.findall(body_without_payload)}",
            )
            self.assertIsNone(
                dup_word_re.search(body_without_payload),
                f"{rel_path} body contains duplicate word typo: {dup_word_re.findall(body_without_payload)}",
            )

            prose = _extract_visible_prose(raw)
            self.assertNotIn("—", prose, f"{rel_path} contains em-dash in body prose")
            lower = prose.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertIsNone(
                    re.search(rf"\b{word}\b", lower),
                    f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                )

            sentences = []
            for p_text in _extract_visible_paragraphs(raw):
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', p_text):
                    if len(s.strip().split()) > 3:
                        sentences.append(s.strip())
            self.assertGreaterEqual(len(sentences), 14, f"{rel_path} has too few sentences")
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
