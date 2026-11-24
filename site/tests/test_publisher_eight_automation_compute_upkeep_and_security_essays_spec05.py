#!/usr/bin/env python3
"""Deterministic regression suite for eight automation, public-compute, upkeep, and security
blog essays upgraded to claim-first opening sentences, Spec 05 desktop/mobile directional
arrowhead parity, deduplicated 62-term and 9-citation Base Thesis foundations, 8-source URL
provenance, and eleven watched YouTube podcast concern reflections (D-2296):
- site/content/blog/when-the-cider-press-runs-itself.html (#ex-coop-press-loop)
- site/content/blog/public-computing-explained.html (#ex-public-computing-layers)
- site/content/blog/keeping-the-story-behind-what-we-build.html (#ex-cognitive-tours)
- site/content/blog/who-gets-credit-for-upkeep.html (#ex-maintenance-receipts)
- site/content/blog/when-an-ai-pretends-to-be-simpler-than-it-is.html (#ex-eval-evasion)
- site/content/blog/why-autonomous-agents-lie-by-omission.html (#ex-agent-fraud-omission)
- site/content/blog/who-should-own-intelligence.html (#ex-public-compute)
- site/content/blog/why-code-still-needs-a-mentor.html (#ex-mentorship-budget)
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
IMG_DIR = SITE_DIR / "assets" / "img"

PAGE_CASES: tuple[tuple[str, str], ...] = (
    ("blog/when-the-cider-press-runs-itself.html", "ex-coop-press-loop"),
    ("blog/public-computing-explained.html", "ex-public-computing-layers"),
    ("blog/keeping-the-story-behind-what-we-build.html", "ex-cognitive-tours"),
    ("blog/who-gets-credit-for-upkeep.html", "ex-maintenance-receipts"),
    ("blog/when-an-ai-pretends-to-be-simpler-than-it-is.html", "ex-eval-evasion"),
    ("blog/why-autonomous-agents-lie-by-omission.html", "ex-agent-fraud-omission"),
    ("blog/who-should-own-intelligence.html", "ex-public-compute"),
    ("blog/why-code-still-needs-a-mentor.html", "ex-mentorship-budget"),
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


class PublisherEightAutomationComputeUpkeepAndSecurityEssaysSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_claim_first_openers_and_eleven_watched_podcast_reflections(self) -> None:
        """All eight essays must open sentence 1 with their front-matter takeaway claim
        and integrate timestamped reflections across eleven watched YouTube podcast briefs."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()

            body = raw.split("---\n", 2)[2]
            first_p = re.search(r"<p>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening paragraph")
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} does not open sentence 1 with its direct takeaway claim",
            )

        podcast_assertions = (
            ("blog/when-the-cider-press-runs-itself.html", ("N6kzEOdzSus", "RZ4BBkSZ3io")),
            ("blog/public-computing-explained.html", ("7FIufJFQpIE", "vUfUzCJDmow", "RwYz8XhZiu0", "kziBrxxE0U0")),
            ("blog/keeping-the-story-behind-what-we-build.html", ("4Cjb7691GJ8",)),
            ("blog/who-gets-credit-for-upkeep.html", ("0NE89Nzfk20", "4Cjb7691GJ8")),
            ("blog/when-an-ai-pretends-to-be-simpler-than-it-is.html", ("vNxdVCgyH78", "JLcCYvUawsM", "7FIufJFQpIE")),
            ("blog/why-autonomous-agents-lie-by-omission.html", ("kziBrxxE0U0", "7iWhYNAf09c", "RwYz8XhZiu0")),
            ("blog/who-should-own-intelligence.html", ("N6kzEOdzSus", "RZ4BBkSZ3io")),
            ("blog/why-code-still-needs-a-mentor.html", ("0NE89Nzfk20", "4Cjb7691GJ8")),
        )
        for rel_path, video_ids in podcast_assertions:
            html_text = self.texts[rel_path]
            for vid in video_ids:
                self.assertIn(
                    f"https://www.youtube.com/watch?v={vid}",
                    html_text,
                    f"{rel_path} missing reflection link for video {vid}",
                )

    def test_all_eight_explainers_satisfy_spec05_desktop_mobile_arrowheads_and_dark_mode(self) -> None:
        """Every explainer across all 8 pages must provide dual diagram-desktop and diagram-mobile
        SVGs that parse cleanly as XML, expose dark-mode CSS variables (#8FD4B6 / #F09D82),
        maintain >= 11px font sizes and <= 310px mobile bounds, and render >= 3 explicit <line>
        connectors and >= 3 directional <polygon> arrowheads in both desktop and mobile views."""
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
                    fig_html,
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
                root = ET.fromstring(svg_str)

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

                if view_name == "mobile":
                    for text_el in root.iter():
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

    def test_deduplicated_researcher_asides_and_full_base_thesis_grounding(self) -> None:
        """All 8 pages must have zero duplicate paragraphs inside <aside class='for-researchers'>,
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
        """All 8 pages must keep everyday prose free of em-dashes and leaked internal labels,
        and obey <= 22-word median and <= 35-word maximum sentence lengths."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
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
