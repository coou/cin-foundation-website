#!/usr/bin/env python3
"""Deterministic regression suite for the claim-first shared room speaker essay
('Why a shared room speaker cannot keep your secrets', D-2452):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-room-speaker-boundary) with dark-mode
  #8FD4B6/#F09D82 CSS variables, >= 11px typography, < 28 text nodes per SVG, mobile right-edge
  <= 310px, and >= 4 directional <line> and <polygon> connectors in both views
- Seven verified November 2026 arXiv primary sources and three watched YouTube podcast reflections
- Claim-first everyday prose invariants (<= 20-word median, <= 35-word max, zero em-dashes,
  zero leaked internal labels) and full 62-term + 9-citation + 8-URL five-primitive researcher grounding.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_DIR / "content" / "blog" / "why-a-shared-room-speaker-cannot-keep-your-secrets.html"
IMG_PATH = SITE_DIR / "assets" / "img" / "post-why-a-shared-room-speaker-cannot-keep-your-secrets.jpg"

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "arXiv:2611.34920",
    "arXiv:2611.08284",
    "arXiv:2611.34603",
    "arXiv:2611.26983",
    "arXiv:2611.16492",
    "arXiv:2611.17115",
    "arXiv:2611.26966",
)

REQUIRED_PODCAST_VIDEOS: tuple[str, ...] = (
    "youtube.com/watch?v=VoAPg8Fj6-c",
    "youtube.com/watch?v=_iTbNy5aOR0",
    "youtube.com/watch?v=Fa2HWrfesrM",
)

REQUIRED_FIVE_PRIMITIVE_TERMS: tuple[str, ...] = (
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


class PublisherSharedRoomSpeakerEssaySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")

    def test_artwork_primary_sources_and_podcast_reflections(self) -> None:
        """Essay must ship with a < 300 KB Spec 05 watercolor vignette JPEG, 7 verified arXiv
        citations, exact empirical statistics, and 3 watched YouTube podcast reflections."""
        self.assertTrue(IMG_PATH.is_file(), "Missing Spec 05 watercolor vignette JPEG")
        size = IMG_PATH.stat().st_size
        self.assertGreater(size, 20_000, "Vignette JPEG unexpectedly tiny")
        self.assertLess(size, 300_000, f"Vignette JPEG exceeds 300 KB ({size} bytes)")

        for token in REQUIRED_ARXIV_IDS + REQUIRED_PODCAST_VIDEOS + (
            "62.24",
            "65.44",
            "33,200",
            "61.93",
            "68.71",
            "92.65",
            "340,079",
            "190,271",
            "68 percent",
            "0.261",
            "/labs/safety-papers/metr/",
            "/labs/safety-papers/apollo-research/",
            "/labs/safety-papers/redwood-research/",
            "/labs/safety-papers/eleutherai/",
            "/blog/why-an-assistant-needs-an-audience-boundary/",
        ):
            self.assertIn(token, self.html, f"Shared-room-speaker essay missing {token!r}")

        audience_essay = (SITE_DIR / "content" / "blog" / "why-an-assistant-needs-an-audience-boundary.html").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "/blog/why-a-shared-room-speaker-cannot-keep-your-secrets/",
            audience_essay,
            "Audience-boundary essay must link inbound to /blog/why-a-shared-room-speaker-cannot-keep-your-secrets/",
        )

    def test_spec05_dual_svg_arrowheads_dark_mode_and_text_budget(self) -> None:
        """#ex-room-speaker-boundary must render valid desktop and mobile SVGs with dark-mode
        variables (#8FD4B6/#F09D82), >= 11px text, < 28 text nodes, and >= 4 line/polygon connectors."""
        fig_m = re.search(
            r'<figure\b[^>]*id=["\']ex-room-speaker-boundary["\'][^>]*>(.*?)</figure>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-room-speaker-boundary figure")
        fig_html = fig_m.group(1)

        for dark_token in ("#8FD4B6", "#F09D82", "prefers-color-scheme: dark", 'data-theme="dark"'):
            self.assertIn(dark_token, fig_html, f"Explainer missing dark-mode token {dark_token!r}")

        for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
            svg_m = re.search(
                rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                fig_html,
                flags=re.S,
            )
            self.assertIsNotNone(svg_m, f"Missing {view_cls} SVG")
            svg_str = svg_m.group(0)
            root = ET.fromstring(svg_str)

            lines = re.findall(r"<line\b", svg_str)
            polys = re.findall(r"<polygon\b", svg_str)
            texts = re.findall(r"<text\b", svg_str)
            self.assertGreaterEqual(len(lines), 4, f"{view_name} SVG needs >= 4 <line> connectors")
            self.assertGreaterEqual(len(polys), 4, f"{view_name} SVG needs >= 4 <polygon> arrowheads")
            self.assertLess(len(texts), 28, f"{view_name} SVG exceeds 28-node text wall cap ({len(texts)})")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"{view_name} SVG font-size {fs} < 11px")

            if view_name == "mobile":
                for text_el in root.iter("text"):
                    content = (text_el.text or "").strip()
                    if not content:
                        continue
                    x = float(text_el.attrib.get("x", "0"))
                    fs_val = float(text_el.attrib.get("font-size", "11"))
                    anchor = text_el.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs_val * 0.58)
                    right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"mobile SVG text '{content}' overflows 310px bound ({right_edge:.1f})",
                    )

    def test_deduplicated_researcher_asides_and_five_primitive_grounding(self) -> None:
        """Researcher disclosures must have zero duplicate paragraphs, zero leaked framework labels,
        all 62 five-primitive terms, 9 canonical citations, and 8 canonical source URLs."""
        self.assertNotIn("base thesis", self.html.lower(), "HTML leaked internal framework label")
        asides = re.findall(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
            self.html,
            flags=re.S,
        )
        self.assertEqual(len(asides), 1)
        paras = [
            re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
            for p in re.findall(r"<p\b[^>]*>(.*?)</p>", asides[0], flags=re.S)
        ]
        self.assertEqual(len(paras), len(set(paras)), "Duplicate paragraph inside researcher aside")

        combined = "\n".join(asides)
        for term in REQUIRED_FIVE_PRIMITIVE_TERMS:
            self.assertIn(term.lower(), combined.lower(), f"Researcher aside missing {term!r}")
        for cite in REQUIRED_NINE_CITATIONS:
            self.assertIn(cite, combined, f"Researcher aside missing citation {cite!r}")

        footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', self.html, flags=re.S)
        self.assertIsNotNone(footnotes_m)
        for url_token in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_token, footnotes_m.group(1), f"Footnotes missing {url_token!r}")

    def test_everyday_prose_and_anti_leak_invariants(self) -> None:
        """Public body prose must open with the takeaway, have zero em-dashes or leaked labels,
        and maintain <= 20-word median and <= 35-word max sentence length."""
        _, fm, body = self.html.split("---", 2)
        tk_m = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
        self.assertIsNotNone(tk_m)
        takeaway = tk_m.group(1).strip()

        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()

        self.assertIn(takeaway[:80], plain, "Takeaway must open the article directly")
        self.assertNotIn("—", plain, "Public prose contains em-dash")
        for forbidden in ("Base Thesis", "Markov blanket", "Exocortex", "Private Autobiographical Ledger"):
            self.assertIsNone(re.search(rf"\b{re.escape(forbidden)}\b", plain, flags=re.I))

        blocks = re.findall(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", public_body, flags=re.S)
        lengths = []
        for blk in blocks:
            blk_clean = re.sub(r"<sup>.*?</sup>", "", blk, flags=re.S)
            blk_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", blk_clean)).strip()
            for sent in re.split(r"(?<=[.!?])\s+", blk_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence > 35 words ({len(words)}): {sent}")
        self.assertLessEqual(statistics.median(lengths), 20.0, f"Median sentence > 20 words: {statistics.median(lengths)}")


if __name__ == "__main__":
    unittest.main()
