#!/usr/bin/env python3
"""Unit tests for the conversational ad-auction, intent-disclosure, and
2028 scenario extension on blog/an-assistant-that-works-only-for-you.html,
including Spec 05 dual desktop/mobile light/dark SVG explainer, verified
primary citations, and five-primitive Base Thesis grounding on cintnet.org."""

from __future__ import annotations

import html
from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

ESSAY_REL = "blog/an-assistant-that-works-only-for-you.html"
FIG_ID = "ex-conversational-ad-auction"

REQUIRED_BASE_THESIS_TERMS = (
    "multimodal egocentric",
    "perceptual sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "1:1",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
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
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Dennis &amp; Van Horn",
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

REQUIRED_CITATIONS = (
    "2610.14646",
    "2611.11955",
    "2608.11794",
    "2509.21712",
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
)

FORBIDDEN_BODY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
)


class FuturesConversationalAdAuctionsEssayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.essay_path = CONTENT_DIR / ESSAY_REL
        assert cls.essay_path.is_file(), f"Missing essay: {cls.essay_path}"
        cls.text = cls.essay_path.read_text(encoding="utf-8")

    def test_01_spec05_dual_svg_explainer_and_futures_section(self) -> None:
        self.assertIn("<h2>When the ad auction moves inside the chat</h2>", self.text)
        self.assertIn("Baseline path (45 percent)", self.text)
        self.assertIn("Friction path (25 percent)", self.text)
        self.assertIn("Shift path (30 percent)", self.text)

        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(FIG_ID)}["\'][^>]*>(.*?)</figure>',
            self.text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{FIG_ID}")
        fig_content = fig_match.group(1)

        for token in (
            f':root[data-theme="dark"] #{FIG_ID}',
            '@media (prefers-color-scheme: dark)',
            f':root:not([data-theme="light"]) #{FIG_ID}',
            f':root[data-theme="light"] #{FIG_ID}',
            "#8FD4B6",
            "#F09D82",
            "background: transparent",
            'class="diagram-desktop"',
            'class="diagram-mobile"',
        ):
            self.assertIn(token, fig_content, f"Missing Spec 05 token: {token}")

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Expected paired desktop and mobile SVGs")

        for view_name, svg_raw in (("desktop", svgs[0]), ("mobile", svgs[1])):
            self.assertNotIn("->", svg_raw)
            self.assertNotIn("-&gt;", svg_raw)
            root = ET.fromstring(svg_raw)
            self.assertGreaterEqual(len(list(root.iter("line"))), 3)
            self.assertGreaterEqual(len(list(root.iter("polygon"))), 2)
            for t_el in root.iter("text"):
                fs = float(t_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0, f"SVG text below 11px: {ET.tostring(t_el, encoding='unicode')}")
            if view_name == "mobile":
                vb = root.attrib.get("viewBox", "0 0 999 0").split()
                self.assertLessEqual(float(vb[2]), 310.0)

    def test_02_everyday_body_anti_leak_and_sentence_bounds(self) -> None:
        _, _, body_html = self.text.split("---", 2)
        everyday_html = re.sub(r'<aside\s+class="for-researchers">.*?</aside>', "", body_html, flags=re.DOTALL)
        everyday_html = re.sub(r'<section\s+class="footnotes">.*?</section>', "", everyday_html, flags=re.DOTALL)
        everyday_html = re.sub(r"<figure\b.*?</figure>", "", everyday_html, flags=re.DOTALL)

        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, everyday_html, f"Internal label leaked into everyday body: {leak}")
        self.assertNotIn("—", self.text, "Em-dash forbidden in prose")

        contrast_re = re.compile(r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)", flags=re.I)
        self.assertIsNone(contrast_re.search(everyday_html))

        sentences: list[str] = []
        for m in re.finditer(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", everyday_html, flags=re.S):
            inner = re.sub(r"<sup\b[^>]*>.*?</sup>", "", m.group(1), flags=re.S)
            txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
            for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', txt):
                if len(s.strip().split()) > 3:
                    sentences.append(s.strip())
        lengths = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(lengths), 22.0)
        self.assertLessEqual(max(lengths), 34)

    def test_03_verified_citations_and_five_primitive_grounding(self) -> None:
        aside_match = re.search(
            r'<aside\s+class="for-researchers">(.*?)</aside>',
            self.text,
            re.DOTALL,
        )
        self.assertIsNotNone(aside_match, "Missing for-researchers aside")
        aside_html = aside_match.group(1)

        for term in REQUIRED_BASE_THESIS_TERMS:
            self.assertIn(term, aside_html, f"Missing Base Thesis term in researcher box: {term}")
        for cite in REQUIRED_CITATIONS:
            self.assertIn(cite, self.text, f"Missing primary citation: {cite}")


if __name__ == "__main__":
    unittest.main()
