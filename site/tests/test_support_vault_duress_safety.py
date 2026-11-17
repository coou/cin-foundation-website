#!/usr/bin/env python3
"""Deterministic verification suite for stolen-device, side-channel, and personal-duress
safety guidance and Spec 05 responsive SVG explainer (#ex-vault-duress-safety) on support.html.
"""

from pathlib import Path
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"
DIST_SUPPORT_HTML = SITE_ROOT / "dist" / "support" / "index.html"


class SupportVaultDuressSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_content = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.qa_match = re.search(
            r"<h3>What happens if my phone or wearable is stolen, or someone pressures me in person to unlock my personal assistant\?</h3>(.*?)(?=<figure\b[^>]*id=[\"']ex-vault-duress-safety[\"'])",
            cls.raw_content,
            re.DOTALL,
        )
        cls.fig_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-vault-duress-safety["\'][^>]*>(.*?)</figure>',
            cls.raw_content,
            re.DOTALL,
        )

    def test_qa_and_explainer_exist(self):
        """Support page must contain both the stolen-device/duress Q&A and #ex-vault-duress-safety figure."""
        self.assertIsNotNone(
            self.qa_match,
            "Missing stolen-device and personal-duress Q&A in site/content/support.html",
        )
        self.assertIsNotNone(
            self.fig_match,
            "Missing <figure class='explainer' id='ex-vault-duress-safety'> in site/content/support.html",
        )

    def test_plain_language_voice_and_humanizer_gates(self):
        """Q&A prose and figcaption must obey <= 22 median words, zero > 35 words, and zero humanizer or internal-label leaks."""
        body_html = self.qa_match.group(1)
        plain_text = re.sub(r"<[^>]+>", " ", body_html)
        sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[.!?]+", plain_text)
            if len(s.strip().split()) >= 2
        ]
        self.assertGreaterEqual(
            len(sentences),
            10,
            f"Expected at least 10 explanatory sentences in stolen-device/duress Q&A, got {len(sentences)}",
        )

        lengths = [len(s.split()) for s in sentences]
        median_len = statistics.median(lengths)
        self.assertLessEqual(
            median_len,
            22.0,
            f"Median sentence length {median_len:.1f} exceeds 22 words: {lengths}",
        )
        for s in sentences:
            words = s.split()
            self.assertLessEqual(
                len(words),
                35,
                f"Sentence exceeds 35-word ceiling ({len(words)}w): '{s}'",
            )

        cap_m = re.search(r"<figcaption>(.*?)</figcaption>", self.fig_match.group(1), re.DOTALL)
        self.assertIsNotNone(cap_m, "Missing <figcaption> in #ex-vault-duress-safety")
        cap_sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[.!?]+", cap_m.group(1))
            if len(s.strip().split()) >= 2
        ]
        self.assertLessEqual(statistics.median([len(s.split()) for s in cap_sentences]), 22.0)
        for s in cap_sentences:
            self.assertLessEqual(len(s.split()), 35)

        combined = body_html + " " + cap_m.group(1)
        self.assertNotIn("—", combined, "Found forbidden em-dash")
        self.assertNotIn("–", combined, "Found forbidden en-dash")
        for leaked in ("Base Thesis", "Markov Blanket", "Exocortex", "MMCT", "Vector 6", "D-1845"):
            self.assertNotIn(leaked, combined, f"Found leaked internal label '{leaked}'")

        lower_body = combined.lower()
        for word in (
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon", "harness",
        ):
            self.assertNotIn(f" {word} ", lower_body, f"Found stock AI word '{word}'")
        self.assertIsNone(
            re.search(r"\bnot (?:just|only|merely)\b.*?\bbut\b", lower_body),
            "Found negative parallelism in Q&A prose",
        )

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """Explainer must implement Spec 05 planar hairlines, dark-mode tokens, dual SVGs, >=11px fonts, <28 text nodes, and <=310px mobile bounds."""
        fig_content = self.fig_match.group(1)
        self.assertIn("border-radius: 0", fig_content)
        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn("#8FD4B6", fig_content)
        self.assertIn("#F09D82", fig_content)
        self.assertIn("#0B3F30", fig_content)
        self.assertIn("#B85C38", fig_content)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Must provide both .diagram-desktop and .diagram-mobile SVGs")

        for svg_str in svgs:
            xml_src = (
                svg_str
                if "xmlns=" in svg_str
                else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            root = ET.fromstring(xml_src)
            self.assertEqual(root.attrib.get("role"), "img")
            title_el = root.find("{http://www.w3.org/2000/svg}title")
            if title_el is None:
                title_el = root.find("title")
            desc_el = root.find("{http://www.w3.org/2000/svg}desc")
            if desc_el is None:
                desc_el = root.find("desc")
            self.assertIsNotNone(title_el)
            self.assertIsNotNone(desc_el)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28, f"SVG exceeds 28 text nodes ({len(text_nodes)})")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"SVG font-size {fs} < 11px")

        desktop_xml = (
            svgs[0]
            if "xmlns=" in svgs[0]
            else svgs[0].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        )
        mobile_xml = (
            svgs[1]
            if "xmlns=" in svgs[1]
            else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        )
        desktop_root = ET.fromstring(desktop_xml)
        mobile_root = ET.fromstring(mobile_xml)
        self.assertIn("diagram-desktop", desktop_root.attrib.get("class", ""))
        self.assertIn("diagram-mobile", mobile_root.attrib.get("class", ""))
        self.assertEqual(mobile_root.attrib.get("viewBox"), "0 0 330 468")

        for text_el in mobile_root.iter():
            if not text_el.tag.endswith("text"):
                continue
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = (
                x + (est_width / 2)
                if anchor == "middle"
                else (x if anchor == "end" else x + est_width)
            )
            self.assertLessEqual(
                right_edge,
                310.0,
                f"Mobile SVG text '{content}' overflows card (right_edge={right_edge:.1f})",
            )

    def test_researcher_grounding_citations(self):
        """For-researchers block must cite verified side-channel, constant-time, PUF, forward-secrecy, Shamir, and RATS sources."""
        for expected in (
            "https://arxiv.org/abs/2610.10909",
            "https://arxiv.org/abs/2610.20171",
            "https://doi.org/10.1145/586110.586132",
            "https://doi.org/10.1007/3-540-36563-X_1",
            "https://doi.org/10.1145/359168.359176",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "FreeSBee",
            "11 of 16",
        ):
            self.assertIn(expected, self.raw_content, f"Missing expected citation detail: {expected}")

    def test_present_in_built_dist(self):
        """Built dist/support/index.html must include the new Q&A and explainer."""
        if DIST_SUPPORT_HTML.exists():
            dist_text = DIST_SUPPORT_HTML.read_text(encoding="utf-8")
            self.assertIn('id="ex-vault-duress-safety"', dist_text)
            self.assertIn('id="ex-vault-duress-m-title"', dist_text)


if __name__ == "__main__":
    unittest.main()
