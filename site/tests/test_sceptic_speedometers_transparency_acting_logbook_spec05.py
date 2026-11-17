#!/usr/bin/env python3
"""Deterministic verification suite for four sceptic / trajectory / provenance essays and Spec 05 SVG explainers:
- site/content/blog/why-speedometers-dont-steer.html (#ex-two-dials)
- site/content/blog/transparency-you-can-actually-use.html (#ex-pluralistic-transparency)
- site/content/blog/who-is-actually-acting.html (#ex-action-receipt)
- site/content/blog/why-an-assistant-needs-an-open-logbook.html (#ex-open-logbook)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_DIR / "content" / "blog"


class ScepticSpeedometersTransparencyActingLogbookSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.speed_text = (BLOG_DIR / "why-speedometers-dont-steer.html").read_text(encoding="utf-8")
        cls.trans_text = (BLOG_DIR / "transparency-you-can-actually-use.html").read_text(encoding="utf-8")
        cls.acting_text = (BLOG_DIR / "who-is-actually-acting.html").read_text(encoding="utf-8")
        cls.logbook_text = (BLOG_DIR / "why-an-assistant-needs-an-open-logbook.html").read_text(encoding="utf-8")
        cls.essays = (
            ("why-speedometers-dont-steer", cls.speed_text, "ex-two-dials"),
            ("transparency-you-can-actually-use", cls.trans_text, "ex-pluralistic-transparency"),
            ("who-is-actually-acting", cls.acting_text, "ex-action-receipt"),
            ("why-an-assistant-needs-an-open-logbook", cls.logbook_text, "ex-open-logbook"),
        )

    def test_no_legacy_callout_boxes_and_no_internal_label_leakage(self):
        """Everyday body prose must have zero legacy callouts, zero Family A/C/F codes, and zero leaked architecture terms."""
        forbidden_everyday = (
            "Base Thesis",
            "Markov blanket",
            "Markov Blanket",
            "Exocortex",
            "exocortex",
            "Object-Capability",
            "IEC 61508",
            "IETF",
            "SCITT",
            "RATS",
            "MMCT",
        )
        for name, text, _ in self.essays:
            self.assertNotIn('class="callout"', text, f"{name} still has legacy div.callout")
            for fam in ("Family A", "Family C", "Family F"):
                self.assertNotIn(fam, text, f"{name} leaks internal family code '{fam}'")
            body = text.split("---\n", 2)[2]
            everyday = re.sub(r"<(aside|section)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            for term in forbidden_everyday:
                self.assertNotIn(term, everyday, f"{name} leaks '{term}' into everyday prose")

    def test_spec05_svg_explainers_dark_mode_mobile_bounds_and_legibility(self):
        """All four SVG explainers must use Spec 05 #8FD4B6/#F09D82 dark-mode tokens, dual SVGs, >= 11px fonts, and <= 310px mobile bounds."""
        for name, text, fig_id in self.essays:
            fig_match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', text, re.DOTALL)
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {name}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{name} #{fig_id} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{name} #{fig_id} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{name} #{fig_id} missing #F09D82 clay dark-mode token")
            self.assertNotIn("text-transform: uppercase", fig_content, f"{name} #{fig_id} uses uppercase CSS transform")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{name} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"), f"{name} #{fig_id} SVG[{idx}] must have role='img' or 'group'")
                self.assertIsNotNone(root.find("title"), f"{name} #{fig_id} SVG[{idx}] missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{name} #{fig_id} SVG[{idx}] missing <desc>")
                text_nodes = list(root.iter("text"))
                self.assertLess(len(text_nodes), 28, f"{name} #{fig_id} SVG[{idx}] has {len(text_nodes)} >= 28 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{name} #{fig_id} SVG[{idx}] has font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            self.assertIn("330", mobile_root.attrib.get("viewBox", ""))
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_width = len(content) * (fs * 0.58)
                right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{name} #{fig_id} mobile SVG text '{content}' overflows card (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_and_epistemic_redteam_citations_present(self):
        """Researcher disclosures and footnotes must anchor in Base Thesis attestation, fiduciary, Markov-boundary, and deception sources."""
        expected_refs = {
            "why-speedometers-dont-steer": (
                "2503.14499",
                "2609.15293",
                "2611.03575",
                "1520-0493",
                "10.1145/3176402",
                "rfc9334",
                "10.1098/rsif.2013.0475",
                "10.1145/365230.365252",
                "10.7551/mitpress/8179.001.0001",
            ),
            "transparency-you-can-actually-use": (
                "2611.05549",
                "2611.12167",
                "information-fiduciaries-and-first-amendment",
                "10.1098/rsif.2013.0475",
                "10.1145/365230.365252",
                "10.1145/3176402",
                "rfc9334",
                "10.1017/CBO9780511807763",
            ),
            "who-is-actually-acting": (
                "2604.04522",
                "2610.00327",
                "10.1145/365230.365252",
                "10.1145/263699.263712",
                "information-fiduciaries-and-first-amendment",
                "10.1098/rsif.2013.0475",
                "10.1145/3176402",
                "rfc9334",
                "10.1145/357172.357176",
            ),
            "why-an-assistant-needs-an-open-logbook": (
                "2611.04507",
                "2610.14146",
                "2610.00327",
                "2611.12167",
                "C2PA_Specification.html",
                "information-fiduciaries-and-first-amendment",
                "10.1098/rsif.2013.0475",
                "10.1145/365230.365252",
                "10.1145/3176402",
                "rfc9334",
            ),
        }
        for name, text, _ in self.essays:
            self.assertIn('<aside class="for-researchers">', text, f"{name} missing researcher aside")
            self.assertIn('<section class="footnotes">', text, f"{name} missing footnotes section")
            for ref in expected_refs[name]:
                self.assertIn(ref, text, f"{name} missing primary citation '{ref}'")

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, zero 'not just', and zero em-dashes in body prose."""
        for name, text, _ in self.essays:
            body = text.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            self.assertNotIn("—", clean_text, f"{name} contains em-dash in body prose")
            self.assertNotIn("not just", clean_text.lower(), f"{name} contains 'not just' negative parallelism")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(counts),
                22.0,
                f"{name} median sentence length {statistics.median(counts)} > 22",
            )
            over = [(len(s.split()), s) for s in sentences if len(s.split()) > 35]
            self.assertEqual(over, [], f"{name} has sentence(s) > 35 words: {over}")


if __name__ == "__main__":
    unittest.main()
