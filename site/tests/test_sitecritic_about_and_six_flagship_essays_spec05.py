#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 dual-breakpoint (640px + 600px)
mobile/dark-mode SVG parity, desktop and mobile directional arrowhead connectors,
claim-first openings, <= 70-word paragraph bounds, duplicate-word-free and zero-contrast
prose invariants, outbound body navigation, and complete 63-term five-primitive Base Thesis
researcher disclosures and 9 canonical primary-source footnote URLs across /about/ and six
flagship front-door, sensor-realism, buyer-checklist, and safeguard essays (D-2359):
- site/content/about/index.html (#ex-independent-workshop)
- site/content/blog/the-internet-needs-a-second-road.html (#ex-two-roads)
- site/content/blog/who-is-actually-acting.html (#ex-action-receipt)
- site/content/blog/who-should-own-intelligence.html (#ex-public-compute)
- site/content/blog/why-a-signed-sensor-can-still-be-fooled.html (#ex-sensor-cross-check)
- site/content/blog/five-questions-before-buying-an-ai-agent.html (#ex-procurement-rubric)
- site/content/blog/when-the-person-building-the-safeguards-tells-you-to-be-angry.html (#ex-safeguards-town-dam)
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

FIGURE_CASES: tuple[tuple[str, str], ...] = (
    ("about/index.html", "ex-independent-workshop"),
    ("blog/the-internet-needs-a-second-road.html", "ex-two-roads"),
    ("blog/who-is-actually-acting.html", "ex-action-receipt"),
    ("blog/who-should-own-intelligence.html", "ex-public-compute"),
    ("blog/why-a-signed-sensor-can-still-be-fooled.html", "ex-sensor-cross-check"),
    ("blog/five-questions-before-buying-an-ai-agent.html", "ex-procurement-rubric"),
    ("blog/when-the-person-building-the-safeguards-tells-you-to-be-angry.html", "ex-safeguards-town-dam"),
)

PAGE_PATHS: tuple[str, ...] = tuple(dict.fromkeys(p for p, _ in FIGURE_CASES))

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
    "c2pa.org/specifications/specifications/2.1/specs/c2pa_specification.html",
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


def _extract_public_body(raw_html: str) -> str:
    body = re.sub(r"^---.*?---\s*", "", raw_html, flags=re.DOTALL)
    body = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
    body = re.sub(r"<figure\b[^>]*>.*?</figure>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<style\b[^>]*>.*?</style>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<script\b[^>]*>.*?</script>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<form\b[^>]*>.*?</form>", " ", body, flags=re.DOTALL)
    body = re.sub(r"<nav\b[^>]*>.*?</nav>", " ", body, flags=re.DOTALL)
    return body


def _extract_visible_blocks(raw_html: str) -> list[str]:
    body = _extract_public_body(raw_html)
    blocks: list[str] = []
    for m in re.finditer(r"<(?:p|li)(\s+[^>]*)?>(.*?)</(?:p|li)>", body, flags=re.DOTALL):
        attrs = m.group(1) or ""
        if any(cls in attrs for cls in ("eyebrow", "label", "sim-field-hint")):
            continue
        inner = re.sub(r"<sup\b[^>]*>.*?</sup>", "", m.group(2), flags=re.DOTALL)
        text = html.unescape(re.sub(r"<[^>]+>", " ", inner))
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            blocks.append(text)
    return blocks


class SitecriticAboutAndSixFlagshipEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts: dict[str, str] = {}
        for rel_path in PAGE_PATHS:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_dual_breakpoint_dark_mode_and_directional_svg_arrowheads(self) -> None:
        """All seven inline SVG figures across /about/ and the six flagship essays must define
        Spec 05 dark-mode CSS (#8FD4B6/#F09D82) under both prefers-color-scheme: dark and
        data-theme='dark', dual 640px and 600px responsive breakpoints, role='img' with <title>
        and <desc>, and >= 3 <line> connectors and >= 3 directional <polygon> arrowheads in
        both desktop and mobile views (< 28 <text> nodes, >= 11px font sizes, <= 330px mobile
        viewBox and <= 310px mobile rect bounds)."""
        for rel_path, fig_id in FIGURE_CASES:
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
            ):
                self.assertIn(token, fig_html, f"{rel_path} #{fig_id} missing Spec 05 CSS token '{token}'")

            self.assertIn('class="diagram-desktop"', fig_html)
            self.assertIn('class="diagram-mobile"', fig_html)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                svg_no_comments = re.sub(r"<!--.*?-->", "", svg_str, flags=re.DOTALL)
                self.assertNotIn("->", svg_no_comments, f"{rel_path} #{fig_id} {view_name} SVG contains ASCII arrow '->'")
                self.assertNotIn("-&gt;", svg_no_comments, f"{rel_path} #{fig_id} {view_name} SVG contains ASCII arrow '-&gt;'")
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                self.assertEqual(root.attrib.get("role"), "img", f"{rel_path} #{fig_id} {view_name} SVG missing role='img'")
                self.assertIsNotNone(
                    next((el for el in root if el.tag.endswith("title")), None),
                    f"{rel_path} #{fig_id} {view_name} SVG missing <title>",
                )
                self.assertIsNotNone(
                    next((el for el in root if el.tag.endswith("desc")), None),
                    f"{rel_path} #{fig_id} {view_name} SVG missing <desc>",
                )

                lines = [el for el in root.iter() if el.tag.endswith("line")]
                polys = [el for el in root.iter() if el.tag.endswith("polygon")]
                texts = [el for el in root.iter() if el.tag.endswith("text")]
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
                        if el.tag.endswith("rect") and "x" in el.attrib and "width" in el.attrib:
                            right_edge = float(el.attrib["x"]) + float(el.attrib["width"])
                            self.assertLessEqual(
                                right_edge,
                                310.0,
                                f"{rel_path} #{fig_id} mobile rect right edge {right_edge} > 310",
                            )

    def test_63_term_base_thesis_and_nine_canonical_primary_sources(self) -> None:
        """All seven pages must reference all 63 canonical five-primitive Base Thesis terms
        and 9 researcher citations inside <aside class='for-researchers'>, include all 9
        canonical primary-source links inside <section class='footnotes'>, open claim-first,
        and include at least one outbound internal link in public body prose."""
        for rel_path in PAGE_PATHS:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} contains internal 'Base Thesis' label")
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', raw, flags=re.DOTALL)
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")

            aside_unescaped = html.unescape("\n".join(asides))
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(
                    term,
                    aside_unescaped,
                    f"{rel_path} <aside class='for-researchers'> missing Base Thesis term '{term}'",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    aside_unescaped,
                    f"{rel_path} <aside class='for-researchers'> missing canonical citation '{cite}'",
                )

            footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', raw, flags=re.DOTALL)
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing <section class='footnotes'>")
            footnotes_lower = footnotes_m.group(1).lower()
            for src in CANONICAL_PRIMARY_SOURCES:
                self.assertIn(
                    src,
                    footnotes_lower,
                    f"{rel_path} footnotes missing canonical primary source '{src}'",
                )

            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing frontmatter takeaway")
            takeaway = takeaway_m.group(1).strip().strip('"').strip("'")
            body = re.split(r"---\r?\n", raw, maxsplit=2)[2]
            first_p = re.search(r"<p(?:\s+class=\"big\")?>(.*?)</p>", body, flags=re.DOTALL)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening paragraph")
            first_p_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", first_p.group(1))).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} opening paragraph does not begin with takeaway",
            )

            public_body = _extract_public_body(raw)
            self.assertIsNotNone(
                re.search(r'href=["\']/((?!#)[a-z0-9-]+)', public_body),
                f"{rel_path} public body prose has zero outbound internal links (dead-end page)",
            )

    def test_everyday_readability_paragraph_and_humanizer_invariants(self) -> None:
        """All seven pages must obey <= 70-word paragraphs/blocks, <= 20-word median and <= 35-word
        maximum sentence lengths, zero negative contrast phrases, zero duplicate-word typos,
        zero em-dashes, and zero leaked internal framework labels."""
        contrast_re = re.compile(
            r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)",
            flags=re.I,
        )
        dup_word_re = re.compile(r"\b([a-z]{3,})\s+\1\b", flags=re.I)

        for rel_path in PAGE_PATHS:
            raw = self.texts[rel_path]
            blocks = _extract_visible_blocks(raw)
            prose = " ".join(blocks)

            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, prose, f"{rel_path} leaked internal label '{leak}'")
            self.assertNotIn("—", prose, f"{rel_path} contains em-dash in body prose")
            self.assertIsNone(
                contrast_re.search(prose),
                f"{rel_path} body contains negative contrast phrase: {contrast_re.findall(prose)}",
            )
            self.assertIsNone(
                dup_word_re.search(prose),
                f"{rel_path} body contains duplicate-word typo: {dup_word_re.findall(prose)}",
            )

            lower = prose.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertIsNone(
                    re.search(rf"\b{word}\b", lower),
                    f"{rel_path} body contains forbidden humanizer word '{word}'",
                )

            sentences: list[str] = []
            for blk in blocks:
                self.assertLessEqual(
                    len(blk.split()),
                    70,
                    f"{rel_path} block exceeds 70 words ({len(blk.split())}): {blk}",
                )
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', blk):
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
