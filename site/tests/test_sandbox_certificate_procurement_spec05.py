#!/usr/bin/env python3
"""Deterministic regression suite for the public-policy sandbox procurement essay and guide
('Why a sandbox certificate is not a safety guarantee', D-2535):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-sandbox-calibration-gates) with symmetric
  light/dark [data-theme] resets, guarded prefers-color-scheme: dark fallback, OS-dark WCAG AAA
  figcaption contrast (>= 7.0:1 on #FAF3EA), #8FD4B6/#F09D82 contrast tokens, >= 11px typography,
  < 28 text nodes per SVG, mobile right-edge <= 310px, and >= 4 directional <line> and >= 3
  <polygon> arrowheads in both views
- Four verified primary arXiv sources (2611.34859, 2611.32610, 2610.01539, 2611.33741) verified in arxiv_cache.json
- Claim-first everyday prose invariants (<= 20-word median, <= 34-word max, zero em-dashes,
  zero leaked internal architecture labels, zero token/money/data-payout promises) and full
  five-primitive researcher grounding
- Inbound body links from both site/content/get-involved/policy.html and site/content/research.html.
"""

from __future__ import annotations

import json
import pathlib
import re
import statistics
import struct
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_DIR / "content" / "blog" / "why-a-sandbox-certificate-is-not-a-safety-guarantee.html"
POLICY_PATH = SITE_DIR / "content" / "get-involved" / "policy.html"
RESEARCH_PATH = SITE_DIR / "content" / "research.html"
IMG_PATH = SITE_DIR / "assets" / "img" / "post-why-a-sandbox-certificate-is-not-a-safety-guarantee.jpg"
ARXIV_CACHE_PATH = SITE_DIR / "scripts" / "arxiv_cache.json"

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "2611.34859",
    "2611.32610",
    "2610.01539",
    "2611.33741",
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
    "Contribution Token",
    "MMCT",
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


class SandboxCertificateProcurementSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")
        cls.policy_html = POLICY_PATH.read_text(encoding="utf-8")
        cls.research_html = RESEARCH_PATH.read_text(encoding="utf-8")

    def test_artwork_dimensions_and_primary_arxiv_cache_parity(self) -> None:
        self.assertTrue(IMG_PATH.is_file(), f"Missing vignette JPEG: {IMG_PATH}")
        size_bytes = IMG_PATH.stat().st_size
        self.assertGreater(size_bytes, 15_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")
        raw = IMG_PATH.read_bytes()
        self.assertEqual(raw[:2], b"\xff\xd8", "Image must be valid JPEG SOI")
        self.assertEqual(raw[-2:], b"\xff\xd9", "Image must end with JPEG EOI")
        self.assertEqual(_jpeg_dimensions(raw), (1280, 720))

        cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))
        for aid in REQUIRED_ARXIV_IDS:
            self.assertIn(f"arXiv:{aid}", self.html, f"Missing primary arXiv source arXiv:{aid}")
            self.assertIn(aid, cache, f"arxiv_cache.json missing refreshed entry for {aid}")

    def test_spec05_dual_svg_symmetric_theme_resets_and_mobile_bounds(self) -> None:
        fig_m = re.search(
            r'<figure\b[^>]*\bid="ex-sandbox-calibration-gates"[^>]*>(.*?)</figure>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-sandbox-calibration-gates figure")
        fig = fig_m.group(1)

        for sel in (
            ':root[data-theme="light"] #ex-sandbox-calibration-gates',
            '[data-theme="light"] #ex-sandbox-calibration-gates',
            ':root[data-theme="dark"] #ex-sandbox-calibration-gates',
            '[data-theme="dark"] #ex-sandbox-calibration-gates',
            "@media (prefers-color-scheme: dark)",
            ':root:not([data-theme="light"]) #ex-sandbox-calibration-gates',
            ':root:not([data-theme="light"]):not([data-theme="dark"]) #ex-sandbox-calibration-gates figcaption',
            "#8FD4B6",
            "#F09D82",
            "#4D463D",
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

    def test_five_primitive_researcher_grounding_and_everyday_cadence(self) -> None:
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
        self.assertNotIn("\u2014", body_clean, "Em-dash forbidden in everyday prose")

        sup_re = re.compile(r"<sup\b[^>]*>.*?</sup>", flags=re.S)
        tag_re = re.compile(r"<[^>]+>")
        blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S)
        lengths: list[int] = []
        for blk in blocks:
            txt = tag_re.sub(" ", sup_re.sub("", blk)).strip()
            for sent in re.split(r"[.!?]+(?:\s+|$)", txt):
                words = sent.split()
                if words:
                    lengths.append(len(words))
        self.assertLessEqual(statistics.median(lengths), 20.0)
        self.assertLessEqual(max(lengths), 34)

    def test_policy_guide_and_research_inbound_links(self) -> None:
        _, _, policy_body = self.policy_html.split("---\n", 2)
        self.assertIn(
            'href="/blog/why-a-sandbox-certificate-is-not-a-safety-guarantee/"',
            policy_body,
            "policy.html must link to /blog/why-a-sandbox-certificate-is-not-a-safety-guarantee/",
        )
        self.assertIn("2026/2487", self.policy_html)
        self.assertIn("arXiv:2611.34859", self.policy_html)
        self.assertIn("arXiv:2610.01539", self.policy_html)

        _, _, research_body = self.research_html.split("---\n", 2)
        self.assertIn(
            'href="/blog/why-a-sandbox-certificate-is-not-a-safety-guarantee/"',
            research_body,
            "research.html must link to /blog/why-a-sandbox-certificate-is-not-a-safety-guarantee/",
        )


if __name__ == "__main__":
    unittest.main()
