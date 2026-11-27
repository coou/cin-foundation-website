#!/usr/bin/env python3
"""Deterministic regression suite for the clicks-versus-wishes essay
('Why your clicks are not your wishes', D-2497):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-clicks-vs-deliberate-wishes) with symmetric
  light/dark [data-theme] resets, guarded prefers-color-scheme: dark fallback, #8FD4B6/#F09D82
  contrast tokens, >= 11px typography, < 28 text nodes per SVG, mobile right-edge <= 310px,
  and >= 4 directional <line> and >= 3 <polygon> arrowheads in both views
- Five verified primary arXiv sources (2611.19417, 2611.22033, 2611.08487, 2611.05135, 2610.41129)
  already verified in arxiv_cache.json plus reciprocal link from
  why-your-assistant-should-bargain-without-your-name-tag.html
- Claim-first everyday prose invariants (<= 20-word median, <= 34-word max, zero em-dashes,
  zero negative parallelisms, zero leaked internal architecture labels) and full 62-term +
  9-citation + 8-URL five-primitive researcher grounding.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import struct
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_DIR / "content" / "blog" / "why-your-clicks-are-not-your-wishes.html"
BARGAIN_PATH = SITE_DIR / "content" / "blog" / "why-your-assistant-should-bargain-without-your-name-tag.html"
IMG_PATH = SITE_DIR / "assets" / "img" / "post-why-your-clicks-are-not-your-wishes.jpg"

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "arXiv:2611.19417",
    "arXiv:2611.22033",
    "arXiv:2611.08487",
    "arXiv:2611.05135",
    "arXiv:2610.41129",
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
    "C2PA",
    "PUF",
)


def _jpeg_dimensions(data: bytes) -> tuple[int, int]:
    idx = 2
    while idx < len(data) - 9:
        if data[idx] != 0xFF:
            idx += 1
            continue
        marker = data[idx + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[idx + 5 : idx + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            idx += 2
            continue
        seg_len = struct.unpack(">H", data[idx + 2 : idx + 4])[0]
        idx += 2 + seg_len
    raise ValueError("No JPEG SOF marker found")


class MediaClicksVsWishesEssaySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")

    def test_artwork_dimensions_primary_sources_and_reciprocal_link(self) -> None:
        self.assertTrue(IMG_PATH.is_file(), f"Missing vignette JPEG: {IMG_PATH}")
        size_bytes = IMG_PATH.stat().st_size
        self.assertGreater(size_bytes, 15_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")
        raw = IMG_PATH.read_bytes()
        self.assertEqual(raw[:2], b"\xff\xd8", "Image must be valid JPEG SOI")
        self.assertEqual(raw[-2:], b"\xff\xd9", "Image must end with JPEG EOI")
        self.assertEqual(_jpeg_dimensions(raw), (1280, 720))

        for aid in REQUIRED_ARXIV_IDS:
            self.assertIn(aid, self.html, f"Missing primary arXiv source {aid}")

        slug_href = "/blog/why-your-clicks-are-not-your-wishes/"
        self.assertIn(slug_href, BARGAIN_PATH.read_text(encoding="utf-8"))

    def test_spec05_dual_svg_symmetric_theme_resets_and_mobile_bounds(self) -> None:
        fig_m = re.search(
            r'<figure\b[^>]*\bid="ex-clicks-vs-deliberate-wishes"[^>]*>(.*?)</figure>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-clicks-vs-deliberate-wishes figure")
        fig = fig_m.group(1)

        for sel in (
            ':root[data-theme="light"] #ex-clicks-vs-deliberate-wishes',
            '[data-theme="light"] #ex-clicks-vs-deliberate-wishes',
            ':root[data-theme="dark"] #ex-clicks-vs-deliberate-wishes',
            '[data-theme="dark"] #ex-clicks-vs-deliberate-wishes',
            "@media (prefers-color-scheme: dark)",
            ':root:not([data-theme="light"]) #ex-clicks-vs-deliberate-wishes',
            "#8FD4B6",
            "#F09D82",
            "background: transparent",
            "max-width: 640px",
            "max-width: 600px",
        ):
            self.assertIn(sel, fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
        self.assertEqual(len(svgs), 2, "Must provide desktop and mobile SVG diagrams")

        for idx, svg_raw in enumerate(svgs):
            self.assertNotIn("var(--ex-paper", svg_raw)
            root = ET.fromstring(svg_raw)
            lines = list(root.iter("line"))
            polys = list(root.iter("polygon"))
            self.assertGreaterEqual(len(lines), 4, f"SVG[{idx}] needs >= 4 connector lines")
            self.assertGreaterEqual(len(polys), 3, f"SVG[{idx}] needs >= 3 arrowheads")
            texts = list(root.iter("text"))
            self.assertLess(len(texts), 28, f"SVG[{idx}] exceeds 27 text elements")
            for t_el in texts:
                txt = (t_el.text or "").strip()
                if not txt:
                    continue
                fs = float(t_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0, f"SVG[{idx}] text '{txt}' below 11px")
                if idx == 1:
                    x = float(t_el.attrib.get("x", "0"))
                    anchor = t_el.attrib.get("text-anchor", "start")
                    est_w = len(txt) * (fs * 0.58)
                    right = x + (est_w / 2.0) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(right, 310.0, f"Mobile SVG text '{txt}' overflows 310px ({right:.1f})")

    def test_five_primitive_researcher_grounding_and_zero_body_leaks(self) -> None:
        self.assertNotIn("base thesis", self.html.lower(), "HTML leaked internal 'Base Thesis' label")
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.html, flags=re.S)
        self.assertEqual(len(asides), 1, "Must contain exactly one deduplicated researcher aside")
        aside = asides[0]
        for term in REQUIRED_FIVE_PRIMITIVE_TERMS:
            self.assertIn(term, aside, f"Researcher aside missing five-primitive term '{term}'")
        for cit in REQUIRED_NINE_CITATIONS:
            self.assertIn(cit, aside, f"Researcher aside missing classic citation '{cit}'")
        for url_sub in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_sub, self.html, f"Essay missing canonical source URL '{url_sub}'")

        body = self.html.split("---\n", 2)[2]
        body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
        body_clean = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_clean, flags=re.S)
        body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_clean, f"Everyday body leaked internal term '{leak}'")

    def test_claim_first_voice_and_humanizer_sentence_bounds(self) -> None:
        takeaway_m = re.search(r"^takeaway:\s*(.+)$", self.html, flags=re.M)
        self.assertIsNotNone(takeaway_m)
        takeaway = takeaway_m.group(1).strip()

        body = self.html.split("---\n", 2)[2]
        body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
        body_clean = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_clean, flags=re.S)
        body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S)

        self.assertNotIn("\u2014", body_clean)
        self.assertNotIn("rather than", body_clean.lower())
        self.assertNotIn("instead of", body_clean.lower())

        first_p = re.search(r"<p>(.*?)</p>", body_clean, flags=re.S)
        self.assertIsNotNone(first_p)
        first_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
        self.assertTrue(first_plain.startswith(takeaway[:45]))

        blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S)
        lengths: list[int] = []
        for blk in blocks:
            plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", blk, flags=re.S)
            plain = re.sub(r"<[^>]+>", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            for sent in re.split(r"(?<=[.!?])\s+", plain):
                words = [w for w in sent.split() if w]
                if len(words) >= 3:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 34, f"Sentence > 34 words ({len(words)}): {sent}")
        self.assertLessEqual(statistics.median(lengths), 20.0, f"Median > 20.0w: {statistics.median(lengths)}")


if __name__ == "__main__":
    unittest.main()
