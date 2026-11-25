#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 dual-breakpoint (640px + 600px)
mobile/dark-mode SVG parity, desktop and mobile directional arrowhead connectors,
claim-first openings, zero-contrast prose invariants, interactive site.js hook
preservation, and complete 63-term five-primitive Base Thesis researcher disclosures
and 9 canonical primary source citations across four multi-agent organization,
civic deliberation, small-assistant, and pricing-collusion essays (D-2336):
- site/content/blog/when-every-assistant-agrees.html (#ex-deliberation-diversity)
- site/content/blog/why-civic-deliberation-needs-an-argument-map.html (#ex-argument-map)
- site/content/blog/why-many-small-assistants-beat-one-giant-mind.html (#ex-small-assistants)
- site/content/blog/why-pricing-bots-learn-not-to-compete.html (#ex-pricing-loop)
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
    ("blog/when-every-assistant-agrees.html", "ex-deliberation-diversity"),
    ("blog/why-civic-deliberation-needs-an-argument-map.html", "ex-argument-map"),
    ("blog/why-many-small-assistants-beat-one-giant-mind.html", "ex-small-assistants"),
    ("blog/why-pricing-bots-learn-not-to-compete.html", "ex-pricing-loop"),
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


class OrgsDeliberationArgumentAssistantsPricingSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_spec05_dual_breakpoints_dark_mode_and_directional_svgs(self) -> None:
        """All four orgs explainers must define both 640px and 600px responsive
        breakpoints, prefers-color-scheme: dark and [data-theme='dark'] with
        #8FD4B6/#F09D82, dual desktop/mobile SVGs, >=11px text, <=310px mobile
        text bounds, and >=3 directional <line> and <polygon> connectors in both
        desktop and mobile views."""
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

    def test_interactive_site_js_hooks_preserved(self) -> None:
        """Interactive DOM hooks bound in site/assets/js/site.js for
        #ex-deliberation-diversity and #ex-small-assistants must remain intact."""
        delib_raw = self.texts["blog/when-every-assistant-agrees.html"]
        for hook_id in (
            "ex-panel-toggle",
            "ex-panel-status",
            "ex-panel-arch",
            "ex-panel-spread",
            "ex-panel-coherence",
            "ex-panel-outcome",
            "ex-panel-btn-text",
        ):
            self.assertIn(f'id="{hook_id}"', delib_raw, f"Missing interactive hook #{hook_id}")

        small_raw = self.texts["blog/why-many-small-assistants-beat-one-giant-mind.html"]
        for hook_id in (
            "ex-assistants-toggle",
            "ex-assistants-status",
            "ex-assistants-left-note",
            "ex-assistants-right-note",
            "ex-assistants-left-badge",
            "ex-assistants-right-badge",
        ):
            self.assertIn(f'id="{hook_id}"', small_raw, f"Missing interactive hook #{hook_id}")

    def test_base_thesis_63_term_grounding_and_nine_primary_sources(self) -> None:
        """All four orgs essays must reference all 63 canonical five-primitive Base Thesis
        terms and 9 researcher citations inside <aside class='for-researchers'>, include all 9
        canonical primary source identifiers in <section class='footnotes'>, open claim-first,
        and leak zero internal architecture labels into everyday prose."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} contains internal 'Base Thesis' label")
            self.assertNotIn('<div class="callout">', raw, f"{rel_path} contains legacy callout box")
            asides = re.findall(
                r'<aside class="for-researchers">(.*?)</aside>',
                raw,
                flags=re.DOTALL,
            )
            self.assertEqual(len(asides), 1, f"{rel_path} must contain 1 researcher aside")
            aside_html = html.unescape(asides[0])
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
            first_p = re.search(r"<p\b[^>]*>(.*?)</p>", body, flags=re.DOTALL)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening <p>")
            first_p_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", first_p.group(1))).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} opening <p> does not begin with takeaway",
            )

            prose = _extract_visible_prose(raw)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(
                    leak,
                    prose,
                    f"{rel_path} leaked internal architecture label '{leak}' into everyday prose",
                )

    def test_zero_contrast_prose_and_sentence_length_invariants(self) -> None:
        """All four orgs essays must eliminate negative contrast constructions,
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
