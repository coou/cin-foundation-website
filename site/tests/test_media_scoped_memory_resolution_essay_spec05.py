#!/usr/bin/env python3
"""Unit tests for the Spec 05 illustrated essay on scoped episodic memory vs. overgeneralized
chore shortcuts (`why-a-chore-shortcut-should-not-become-a-standing-habit.html`, D-2273)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

ESSAY_REL_PATH = "blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html"
FIG_ID = "ex-scoped-memory-resolution"
IMG_FILENAME = "post-why-a-chore-shortcut-should-not-become-a-standing-habit.jpg"

REQUIRED_38_BASE_THESIS_TERMS = (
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
    "Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Bach",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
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
    "Meidner",
    "Ostrom",
    "Stodder",
    "Meluso",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_14_FULL_NAME_TERMS = (
    "observation confidence",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Jack Balkin",
    "unassisted competence",
    "Karl Friston",
    "Endel Tulving",
    "Elinor Ostrom",
    "Rudolf Meidner",
    "James Stodder",
    "Jacob Meluso",
    "Andy Clark &amp; David Chalmers",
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
    "IEC 61508",
)


class MediaScopedMemoryResolutionEssaySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.essay_path = CONTENT_DIR / ESSAY_REL_PATH
        assert cls.essay_path.is_file(), f"Missing essay: {cls.essay_path}"
        cls.text = cls.essay_path.read_text(encoding="utf-8")

    def test_spec05_watercolor_image_and_dual_svg_explainer(self) -> None:
        img_path = IMG_DIR / IMG_FILENAME
        self.assertTrue(img_path.is_file(), f"Missing vignette image: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 15_000, "Vignette image unexpectedly small")
        self.assertLess(size_bytes, 300_000, f"Vignette image exceeds 300 KB Spec 05 cap ({size_bytes} B)")

        self.assertIn(f"image: {IMG_FILENAME}", self.text)
        m_alt = re.search(r"^image_alt:\s*(.+)$", self.text, re.MULTILINE)
        self.assertIsNotNone(m_alt, "Missing image_alt front matter")
        self.assertGreaterEqual(len(m_alt.group(1).strip()), 40)

        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(FIG_ID)}["\'][^>]*>(.*?)</figure>',
            self.text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{FIG_ID}")
        fig_content = fig_match.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn(f':root[data-theme="dark"] #{FIG_ID}', fig_content)
        self.assertIn("#8FD4B6", fig_content)
        self.assertIn("#F09D82", fig_content)
        self.assertIn("background: transparent", fig_content)
        self.assertIn('class="diagram-desktop"', fig_content)
        self.assertIn('class="diagram-mobile"', fig_content)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Must contain desktop and mobile SVGs")

        desktop_root = ET.fromstring(svgs[0])
        self.assertGreaterEqual(len(list(desktop_root.iter("line"))), 4)
        self.assertGreaterEqual(len(list(desktop_root.iter("polygon"))), 4)

        mobile_root = ET.fromstring(svgs[1])
        self.assertGreaterEqual(len(list(mobile_root.iter("line"))), 4)
        self.assertGreaterEqual(len(list(mobile_root.iter("polygon"))), 4)

        mobile_texts = list(mobile_root.iter("text"))
        self.assertLess(len(mobile_texts), 28, "Mobile SVG exceeds 27 text nodes")
        for text_el in mobile_texts:
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            self.assertGreaterEqual(fs, 11.0, "Mobile SVG text below 11px")
            anchor = text_el.attrib.get("text-anchor", "start")
            est_w = len(content) * (fs * 0.58)
            right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
            self.assertLessEqual(
                right_edge,
                310.0,
                f"Mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
            )

    def test_primary_citations_and_base_thesis_grounding(self) -> None:
        for cite in (
            "https://arxiv.org/abs/2611.07554",
            "https://arxiv.org/abs/2611.15729",
            "https://arxiv.org/abs/2611.20144",
            "Liang",
            "Ahuja",
            "Goel",
            "DISCERN",
            "HEAMS",
            "0.924",
            "0.800",
        ):
            self.assertIn(cite, self.text, f"Missing primary citation or metric '{cite}'")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.text, re.DOTALL)
        self.assertEqual(len(asides), 1)
        aside_text = asides[0]
        for term in REQUIRED_38_BASE_THESIS_TERMS:
            self.assertIn(term, aside_text, f"Researcher aside missing '{term}'")
        for extra in REQUIRED_14_FULL_NAME_TERMS:
            self.assertIn(extra, aside_text, f"Researcher aside missing full-name term '{extra}'")

        body_only = self.text.split("---\n", 2)[2]
        body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
        body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
        body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_only, f"Leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        body = self.text.split("---\n", 2)[2]
        body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
        body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
        body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
        self.assertNotIn("—", body_no_aside, "Contains em-dash in body prose")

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
                    self.assertLessEqual(len(words), 35, f"Sentence exceeds 35 words ({len(words)}): {sent}")
        self.assertLessEqual(statistics.median(word_counts), 20.0, f"Median sentence length > 20.0")


if __name__ == "__main__":
    unittest.main()
