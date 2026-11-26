#!/usr/bin/env python3
"""Deterministic regression suite for the claim-first public safety floor essay
('Why AI safety rules do not need a private cartel', D-2404):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-public-safety-floor-vs-private-pact) with dark-mode
  #8FD4B6/#F09D82 CSS variables, >= 11px typography, < 28 text nodes per SVG, <= 310px mobile bounds,
  and >= 3 directional <line> and <polygon> connectors in both views
- Eight verified arXiv/EU primary sources and four timestamped YouTube podcast reflections
- Claim-first everyday prose invariants (<= 20-word median, <= 35-word max, zero em-dashes,
  zero leaked internal labels) and full 62-term + 9-citation + 8-URL Base Thesis researcher grounding.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_DIR / "content" / "blog" / "why-ai-safety-rules-do-not-need-a-private-cartel.html"
IMG_PATH = SITE_DIR / "assets" / "img" / "post-why-ai-safety-rules-do-not-need-a-private-cartel.jpg"

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "arXiv:2609.08789",
    "arXiv:2502.14143",
    "arXiv:2611.12604",
    "arXiv:2608.00801",
    "arXiv:2611.25599",
    "arXiv:2609.02690",
    "arXiv:2503.18813",
)

REQUIRED_PODCAST_VIDEOS: tuple[str, ...] = (
    "youtube.com/watch?v=5IbL-Dyb9og",
    "youtube.com/watch?v=NveZjKSquD8",
    "youtube.com/watch?v=sUk0W9vr7JY",
    "youtube.com/watch?v=OqrdJbbjxU4",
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


class PublisherPublicSafetyFloorEssaySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")

    def test_artwork_primary_sources_and_four_podcast_reflections(self) -> None:
        """Essay must ship with a < 300 KB Spec 05 watercolor vignette JPEG, 7 verified arXiv
        citations, exact empirical statistics, and 4 timestamped YouTube podcast reflections."""
        self.assertTrue(IMG_PATH.is_file(), "Missing Spec 05 watercolor vignette JPEG")
        size = IMG_PATH.stat().st_size
        self.assertGreater(size, 20_000, "Vignette JPEG unexpectedly tiny")
        self.assertLess(size, 300_000, f"Vignette JPEG exceeds 300 KB ({size} bytes)")

        for token in REQUIRED_ARXIV_IDS + REQUIRED_PODCAST_VIDEOS + (
            "710",
            "64 percent",
            "75 percent",
            "100 percent",
            "5 percent",
            "eur-lex.europa.eu/eli/reg/2024/1689/oj",
        ):
            self.assertIn(token, self.html, f"Missing expected empirical or source token: {token!r}")

    def test_dual_spec05_svg_explainer_dark_mode_and_mobile_bounds(self) -> None:
        """#ex-public-safety-floor-vs-private-pact must enforce dark-mode parity, >= 11px text,
        < 28 text nodes per SVG, <= 310px mobile bounds, and >= 3 connectors per view."""
        fig_m = re.search(
            r'<figure\b[^>]*\bid=["\']ex-public-safety-floor-vs-private-pact["\'][^>]*>(.*?)</figure>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-public-safety-floor-vs-private-pact figure")
        fig = fig_m.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig)
        self.assertIn(':root[data-theme="dark"] #ex-public-safety-floor-vs-private-pact', fig)
        self.assertIn("#8FD4B6", fig)
        self.assertIn("#F09D82", fig)
        self.assertIn("background: transparent", fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
        self.assertEqual(len(svgs), 2, "Expected desktop and mobile SVG pair")

        for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
            root = ET.fromstring(svg_str)
            lines = list(root.iter("line"))
            polys = list(root.iter("polygon"))
            texts = list(root.iter("text"))
            self.assertGreaterEqual(len(lines), 3, f"{view_name} SVG needs >= 3 <line> connectors")
            self.assertGreaterEqual(len(polys), 3, f"{view_name} SVG needs >= 3 <polygon> arrowheads")
            self.assertLess(len(texts), 28, f"{view_name} SVG exceeds 28-node text wall cap ({len(texts)})")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"{view_name} SVG font-size {fs} < 11px")

            if view_name == "mobile":
                for text_el in texts:
                    content = (text_el.text or "").strip()
                    if not content:
                        continue
                    x = float(text_el.attrib.get("x", "0"))
                    fs = float(text_el.attrib.get("font-size", "11"))
                    right_edge = x + len(content) * (fs * 0.58)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"Mobile SVG text {content!r} overflows 310px bound ({right_edge:.1f})",
                    )

    def test_deduplicated_researcher_aside_and_full_base_thesis_grounding(self) -> None:
        """Researcher disclosures must have zero duplicate paragraphs, zero 'Base Thesis' label leaks,
        all 62 five-primitive terms, 9 canonical citations, and 8 canonical source URLs."""
        self.assertNotIn("base thesis", self.html.lower(), "HTML leaked internal 'Base Thesis' label")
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
        for term in REQUIRED_BASE_THESIS_TERMS:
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
        self.assertNotIn("rather than", plain.lower(), "Public prose contains 'rather than'")
        self.assertNotIn("instead of", plain.lower(), "Public prose contains 'instead of'")
        for forbidden in (
            "Base Thesis",
            "Markov blanket",
            "Exocortex",
            "Private Autobiographical Ledger",
            "Public Attestation",
            "Wide Network Ledger",
            "SCITT",
            "IEC 61508",
        ):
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
