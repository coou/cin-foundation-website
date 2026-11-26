#!/usr/bin/env python3
"""Deterministic regression suite for the claim-first memory-citation slant essay
('When saved memories slant what your assistant cites'), custom < 300 KB Spec 05
pastel watercolor vignette JPEG, Spec 05 desktop/mobile/dark-mode SVG parity,
62-term five-primitive Base Thesis grounding, and three November 26 YouTube
podcast handoff reflections across cintnet.org/blog/."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

TARGET_PAGES: tuple[tuple[str, str], ...] = (
    ("blog/when-saved-memories-slant-what-your-assistant-cites.html", "ex-memory-citation-slant"),
    ("blog/why-your-ai-workspace-should-not-belong-to-the-model-vendor.html", "ex-portable-workspace-boundary"),
    ("blog/why-ai-safety-rules-do-not-need-a-private-cartel.html", "ex-public-safety-floor-vs-private-pact"),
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
    "Fu &amp; Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark &amp; David Chalmers",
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
    "ZK",
    "IETF SCITT",
    "9943",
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

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "SCITT",
    "IEC 61508",
)


class PublisherMemoryCitationSlantAndThreePodcastHandoffsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_new_essay_spec05_watercolor_asset_and_dual_svg_explainers(self) -> None:
        img_path = IMG_DIR / "post-when-saved-memories-slant-what-your-assistant-cites.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        for rel_path, fig_id in TARGET_PAGES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(1)

            for token in (
                "@media (prefers-color-scheme: dark)",
                f':root:not([data-theme="light"]) #{fig_id}',
                f':root[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
                "background: transparent",
                'class="diagram-desktop"',
                'class="diagram-mobile"',
            ):
                self.assertIn(token, fig_content, f"{rel_path} #{fig_id} missing {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                root = ET.fromstring(svg_str)
                self.assertGreaterEqual(len(list(root.iter("line"))), 3)
                self.assertGreaterEqual(len(list(root.iter("polygon"))), 3)
                if idx == 1:
                    mobile_texts = list(root.iter("text"))
                    self.assertLess(len(mobile_texts), 28)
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
                        self.assertLessEqual(right_edge, 310.0, f"{rel_path} mobile overflow: {content}")

    def test_base_thesis_arxiv_citations_and_three_nov26_podcast_handoffs(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            self.assertNotIn("base thesis", text.lower())
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1)
            aside_combined = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), aside_combined.lower(), f"{rel_path} missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}'")

        mem_html = self.texts["blog/when-saved-memories-slant-what-your-assistant-cites.html"]
        for expected in (
            "date: 2026-11-03",
            "arXiv:2611.03939",
            "arXiv:2610.34673",
            "arXiv:2610.18684",
            "arXiv:2611.03223",
            "33 to 39 percentage points",
            "6.3 percentage points",
            "10 to 31 points",
        ):
            self.assertIn(expected, mem_html)

        ws_html = self.texts["blog/why-your-ai-workspace-should-not-belong-to-the-model-vendor.html"]
        self.assertIn("https://www.youtube.com/watch?v=_iTbNy5aOR0", ws_html)
        self.assertIn("/blog/when-saved-memories-slant-what-your-assistant-cites/", ws_html)

        cartel_html = self.texts["blog/why-ai-safety-rules-do-not-need-a-private-cartel.html"]
        self.assertIn("https://www.youtube.com/watch?v=UGSSg8vv8vg", cartel_html)
        self.assertIn("https://www.youtube.com/watch?v=_iVIugwpiUI", cartel_html)

    def test_claim_first_voice_and_sentence_bounds(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(takeaway_m)
            takeaway = takeaway_m.group(1).strip()

            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside)

            first_p = re.search(r"<p>(.*?)</p>", body_no_aside, flags=re.S)
            self.assertIsNotNone(first_p)
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(first_p_plain.startswith(takeaway[:45]), f"{rel_path} not claim-first")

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
                        self.assertLessEqual(len(words), 35, f"{rel_path} >35w: {sent}")
            self.assertLessEqual(statistics.median(word_counts), 20.0)


if __name__ == "__main__":
    unittest.main()
