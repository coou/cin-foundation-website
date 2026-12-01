#!/usr/bin/env python3
"""Unit tests for the Building essay on controller-protocol matching and whole-job
hardware dispatch gates, Spec 05 pastel watercolor vignette, dual desktop/mobile
WCAG AAA dark-mode SVG explainer, Base Thesis researcher grounding, and inbound
links on Research and Builders (D-2538)."""

from pathlib import Path
import re
import statistics
import sys
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
SCRIPTS_DIR = SITE_ROOT / "scripts"
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

if str(SITE_ROOT) not in sys.path:
    sys.path.insert(0, str(SITE_ROOT))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build  # noqa: E402
import prose  # noqa: E402

ESSAY_REL = "blog/why-valid-ai-code-can-still-drive-the-wrong-machine.html"
ESSAY_ROUTE = "/blog/why-valid-ai-code-can-still-drive-the-wrong-machine/"
FIG_ID = "ex-controller-dispatch-gate"

REQUIRED_BASE_THESIS_TERMS = (
    "Device Time",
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
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Joscha Bach",
    "Andy Clark &amp; David Chalmers",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "James Stodder",
    "Jacob Meluso",
    "Rudolf Meidner",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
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
    "Primitive 1",
    "SCITT",
    "IEC 61508",
)


class PublisherValidCodeWrongMachineSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.essay_path = CONTENT_DIR / ESSAY_REL
        assert cls.essay_path.is_file(), f"Missing essay: {cls.essay_path}"
        cls.essay_text = cls.essay_path.read_text(encoding="utf-8")
        cls.research_text = (CONTENT_DIR / "research.html").read_text(encoding="utf-8")
        cls.builders_text = (CONTENT_DIR / "get-involved" / "builders.html").read_text(encoding="utf-8")
        cls.baseline = prose.load_baseline()

    def test_spec05_watercolor_asset_and_dual_dark_mode_svg_explainer(self) -> None:
        img_path = IMG_DIR / "post-why-valid-ai-code-can-still-drive-the-wrong-machine.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(FIG_ID)}["\'][^>]*>(.*?)</figure>',
            self.essay_text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{FIG_ID}")
        fig_content = fig_match.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn(f':root:not([data-theme="light"]) #{FIG_ID}', fig_content)
        self.assertIn(f':root[data-theme="dark"] #{FIG_ID}', fig_content)
        self.assertIn(f':root[data-theme="light"] #{FIG_ID}', fig_content)
        self.assertIn("#8FD4B6", fig_content)
        self.assertIn("#F09D82", fig_content)
        self.assertIn("background: transparent", fig_content)
        self.assertIn('class="diagram-desktop"', fig_content)
        self.assertIn('class="diagram-mobile"', fig_content)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Must contain desktop and mobile SVGs")

        mobile_root = ET.fromstring(svgs[1])
        self.assertGreaterEqual(len(list(mobile_root.iter("line"))), 3)
        self.assertGreaterEqual(len(list(mobile_root.iter("polygon"))), 3)
        mobile_texts = list(mobile_root.iter("text"))
        self.assertLess(len(mobile_texts), 24)
        for text_el in mobile_texts:
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            self.assertGreaterEqual(fs, 11.0)
            anchor = text_el.attrib.get("text-anchor", "start")
            est_w = len(content) * (fs * 0.58)
            right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
            self.assertLessEqual(right_edge, 298.0, f"Mobile SVG text '{content}' overflows")

    def test_citations_base_thesis_grounding_and_inbound_links(self) -> None:
        meta = build.parse(self.essay_path)
        self.assertEqual(meta["template"], "article")
        self.assertEqual(meta["category"], "Building")
        self.assertEqual(meta["date"], "2026-11-28")

        for arxiv_id in (
            "arXiv:2611.33227",
            "arXiv:2611.33406",
            "arXiv:2605.12105",
            "arXiv:2611.31129",
            "arXiv:2611.26239",
            "arXiv:2611.06103",
        ):
            self.assertIn(arxiv_id, self.essay_text)

        for empirical_fact in ("883", "20.4 percent", "96.6 percent", "21,000", "14,700", "1.3 percent"):
            self.assertIn(empirical_fact, self.essay_text)

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.essay_text, re.DOTALL)
        self.assertEqual(len(asides), 1)
        for term in REQUIRED_BASE_THESIS_TERMS:
            self.assertIn(term, asides[0], f"Researcher aside missing '{term}'")

        body_only = self.essay_text.split("---\n", 2)[2]
        body_only = re.sub(r"<figure\b.*?</figure>", " ", body_only, flags=re.DOTALL)
        body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_only, flags=re.DOTALL)
        body_only = re.sub(r'<section class="footnotes">.*?</section>', " ", body_only, flags=re.DOTALL)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_only, f"Everyday body prose leaked '{leak}'")

        self.assertIn(ESSAY_ROUTE, self.research_text)
        self.assertIn(ESSAY_ROUTE, self.builders_text)

    def test_voice_prose_and_sentence_length_invariants(self) -> None:
        errs = prose.check_text(ESSAY_REL, self.essay_text, self.baseline)
        self.assertEqual(errs, [])

        takeaway_m = re.search(r"^takeaway:\s*(.+)$", self.essay_text, flags=re.M)
        self.assertIsNotNone(takeaway_m)
        takeaway = takeaway_m.group(1).strip()

        body = self.essay_text.split("---\n", 2)[2]
        body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
        body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
        body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
        self.assertNotIn("—", body_no_aside)
        self.assertNotIn("rather than", body_no_aside.lower())
        self.assertNotIn("instead of", body_no_aside.lower())

        first_p = re.search(r"<p>(.*?)</p>", body_no_aside, flags=re.S)
        self.assertIsNotNone(first_p)
        first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
        self.assertTrue(first_p_plain.startswith(takeaway[:45]))

        ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
        word_counts = []
        for p_html in ps:
            plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", p_html, flags=re.DOTALL)
            plain = re.sub(r"<[^>]+>", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            for sent in re.split(r"(?<=[.!?])\s+", plain):
                words = [w for w in sent.split() if w]
                if len(words) >= 3:
                    word_counts.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence exceeds 35 words: {sent}")
        self.assertLessEqual(statistics.median(word_counts), 20.0)


if __name__ == "__main__":
    unittest.main()
