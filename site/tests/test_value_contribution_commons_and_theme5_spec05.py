#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity,
five-primitive Base Thesis grounding, and verified citation cache integrity across
value, attribution, Ostrom commons, and Research Theme 5 pages (D-1960):
- blog/who-gets-credit-for-upkeep.html (#ex-maintenance-receipts)
- blog/giving-credit-when-many-hands-build.html (#ex-counterfactual-credit)
- blog/how-groups-govern-a-shared-resource.html (#ex-ostrom-commons, #ex-commons-governance)
- blog/hearing-care-not-just-volume.html (#ex-care-vs-volume)
- blog/paying-for-words-instead-of-the-repair.html (#ex-verifiable-work)
- blog/pooling-orders-without-showing-your-books.html (#ex-buyer-pool)
- research.html (#ex-research-status and Theme 5 / fn5)
"""
from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


CONTENT_DIR = pathlib.Path(__file__).resolve().parents[1] / "content"

PAGE_FIGURES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("blog/who-gets-credit-for-upkeep.html", ("ex-maintenance-receipts",)),
    ("blog/giving-credit-when-many-hands-build.html", ("ex-counterfactual-credit",)),
    (
        "blog/how-groups-govern-a-shared-resource.html",
        ("ex-ostrom-commons", "ex-commons-governance"),
    ),
    ("blog/hearing-care-not-just-volume.html", ("ex-care-vs-volume",)),
    ("blog/paying-for-words-instead-of-the-repair.html", ("ex-verifiable-work",)),
    ("blog/pooling-orders-without-showing-your-books.html", ("ex-buyer-pool",)),
    ("research.html", ("ex-research-status",)),
)


class ValueContributionCommonsAndTheme5Spec05Tests(unittest.TestCase):
    """Verify Spec 05 unboxed dark-mode/mobile SVG parity and five-primitive
    Base Thesis grounding across six value/cooperation essays and research.html.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_FIGURES
        }

    @staticmethod
    def _extract_figure(html: str, fig_id: str) -> str:
        match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
            html,
            re.DOTALL,
        )
        if not match:
            raise AssertionError(f"Missing figure #{fig_id}")
        return match.group(0)

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self) -> None:
        """All eight explainers across the seven pages must define prefers-color-scheme: dark
        and [data-theme='dark'] #<fig_id> with #8FD4B6/#F09D82, unboxed transparent containers,
        paired desktop/mobile SVGs, >=11px text, <28 text nodes, and <=310px mobile text bounds.
        """
        for rel_path, fig_ids in PAGE_FIGURES:
            page_html = self.texts[rel_path]
            for fig_id in fig_ids:
                fig_html = self._extract_figure(page_html, fig_id)
                self.assertIn("background: transparent", fig_html, f"{rel_path} #{fig_id} must be unboxed")
                self.assertIn("border-radius: 0", fig_html, f"{rel_path} #{fig_id} must use border-radius: 0")
                self.assertIn("@media (prefers-color-scheme: dark)", fig_html)
                self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_html)
                self.assertNotIn(f':root[data-theme="dark"] #{fig_id}', fig_html)
                self.assertIn("#8FD4B6", fig_html)
                self.assertIn("#F09D82", fig_html)
                self.assertNotIn("text-transform: uppercase", fig_html, f"{rel_path} #{fig_id} uses uppercase CSS transform")
                self.assertIn("diagram-desktop", fig_html)
                self.assertIn("diagram-mobile", fig_html)
                self.assertIn("@media (max-width: 640px)", fig_html)
                self.assertIn("@media (max-width: 600px)", fig_html)

                svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.DOTALL)
                self.assertEqual(len(svg_blocks), 2, f"{rel_path} #{fig_id} must provide desktop + mobile SVGs")

                roots: list[ET.Element] = []
                for svg_raw in svg_blocks:
                    xml_src = (
                        svg_raw
                        if "xmlns=" in svg_raw
                        else svg_raw.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                    )
                    root = ET.fromstring(xml_src)
                    roots.append(root)
                    self.assertEqual(root.attrib.get("role"), "img", f"{rel_path} #{fig_id} SVG must have role='img'")
                    text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                    self.assertLess(len(text_nodes), 28, f"{rel_path} #{fig_id} SVG exceeds 28 text nodes")
                    for elem in text_nodes:
                        fs = elem.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} #{fig_id} has SVG <text> below 11px: {fs}",
                            )

                desktop_root, mobile_root = roots
                self.assertIn("diagram-desktop", desktop_root.attrib.get("class", ""))
                self.assertIn("diagram-mobile", mobile_root.attrib.get("class", ""))
                vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
                self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} #{fig_id} mobile viewBox width > 330")

                for text_el in mobile_root.iter():
                    if text_el.tag.split("}")[-1] != "text":
                        continue
                    content = (text_el.text or "").strip()
                    if not content:
                        continue
                    x = float(text_el.attrib.get("x", "0"))
                    fs = float(text_el.attrib.get("font-size", "11"))
                    anchor = text_el.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.58)
                    right_edge = (
                        x + (est_w / 2.0)
                        if anchor == "middle"
                        else (x if anchor == "end" else x + est_w)
                    )
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"{rel_path} #{fig_id} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                    )

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self) -> None:
        """All seven pages must disclose CIN's five Base Thesis primitives inside
        <aside class='for-researchers'> while keeping everyday prose free of leaked internal labels.
        """
        required_researcher_terms = (
            "Device Time",
            "TCG DICE",
            "DMTF SPDM",
            "IETF RATS",
            "IEC 61508",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "Private Autobiographical Ledger",
            "Public Attestation and Escrow Ledger",
            "IETF SCITT",
            "Wide Network Ledger",
            "Universal Basic Services",
            "Meidner",
            "Ostrom",
        )
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
            "MMCT",
        )
        for rel_path, _ in PAGE_FIGURES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertTrue(len(asides) >= 1, f"{rel_path} missing <aside class='for-researchers'>")
            combined_aside = " ".join(asides)
            for term in required_researcher_terms:
                self.assertIn(term, combined_aside, f"{rel_path} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_research_theme5_verified_citations(self) -> None:
        """Research Theme 5 and footnote fn5 must cite verified arXiv/DOI sources for
        in-run Shapley attribution, AI slop burden, PR mortality, failed agentic PRs,
        and type-aware issue triage.
        """
        research_html = self.texts["research.html"]
        for expected_ref in (
            "1902.10275",
            "2602.00329",
            "2603.27249",
            "2609.07919",
            "2605.11844",
            "2601.15195",
            "2611.02721",
            "2605.02436",
        ):
            self.assertIn(expected_ref, research_html, f"research.html missing citation {expected_ref}")

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        """All seven pages must pass median <= 22 words, max <= 35 words, and zero em-dashes."""
        for rel_path, _ in PAGE_FIGURES:
            text = self.texts[rel_path]
            self.assertNotIn('<div class="callout">', text)
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r'<section class="footnotes">.*?</section>',
                " ",
                body,
                flags=re.DOTALL,
            )
            clean = re.sub(
                r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>",
                " ",
                clean,
                flags=re.DOTALL,
            )
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{rel_path} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
