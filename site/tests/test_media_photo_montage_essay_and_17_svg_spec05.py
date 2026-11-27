#!/usr/bin/env python3
"""Deterministic regression suite for D-2457 (Media lane):
1. Claim-first cintnet.org essay ('Why real photos in the wrong order still fool an AI assistant')
   with a 1280x720 (< 300 KB) Spec 05 unframed pastel watercolor vignette JPEG fading into #FAF3EA
   cream margins, dual desktop/mobile #ex-montage-sequence-provenance SVG, six verified arXiv
   preprints (2611.34603, 2611.34920, 2611.24135, 2611.26983, 2611.31806, 2610.28244), inbound
   body links from conflict-free companion essays, and 62-term + 9-citation + 8-URL researcher notes.
2. Unboxed planar Spec 05 mobile framing and dual 640px/600px breakpoint + light-toggle dark-mode
   parity across all 17 upgraded conflict-free blog SVG explainers (18 essays total).
"""

from __future__ import annotations

import pathlib
import re
import statistics
import struct
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_DIR / "content" / "blog"
ESSAY_PATH = BLOG_DIR / "why-real-photos-in-the-wrong-order-still-fool-an-ai-assistant.html"
IMG_PATH = (
    SITE_DIR
    / "assets"
    / "img"
    / "post-why-real-photos-in-the-wrong-order-still-fool-an-ai-assistant.jpg"
)
FIELD_CREWS_PATH = BLOG_DIR / "why-field-crews-need-portable-edge-ai-with-a-proof-gate.html"
SLANT_PATH = BLOG_DIR / "when-saved-memories-slant-what-your-assistant-cites.html"

UPGRADED_BLOG_ESSAYS: tuple[str, ...] = (
    "why-real-photos-in-the-wrong-order-still-fool-an-ai-assistant.html",
    "beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html",
    "how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html",
    "one-election-cycle-for-the-industrial-revolution.html",
    "testing-closed-ai-models-without-leaking-secrets.html",
    "the-king-lear-trap-why-flattery-is-not-loyalty.html",
    "when-saved-memories-slant-what-your-assistant-cites.html",
    "when-the-person-building-the-safeguards-tells-you-to-be-angry.html",
    "why-a-checked-proof-can-still-solve-the-wrong-problem.html",
    "why-a-chore-shortcut-should-not-become-a-standing-habit.html",
    "why-ai-research-agents-crowd-onto-the-same-problems.html",
    "why-ai-safety-rules-do-not-need-a-private-cartel.html",
    "why-faster-code-still-waits-on-the-test-bench.html",
    "why-field-crews-need-portable-edge-ai-with-a-proof-gate.html",
    "why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html",
    "why-shared-ai-servers-leak-across-tenants.html",
    "why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html",
    "why-your-assistant-should-bargain-without-your-name-tag.html",
)

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "arXiv:2611.34603",
    "arXiv:2611.34920",
    "arXiv:2611.24135",
    "arXiv:2611.26983",
    "arXiv:2611.31806",
    "arXiv:2610.28244",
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


def _jpeg_dimensions(data: bytes) -> tuple[int, int]:
    assert data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9", "Invalid JPEG SOI/EOI markers"
    idx, n = 2, len(data)
    while idx < n - 1:
        if data[idx] != 0xFF:
            idx += 1
            continue
        while idx < n and data[idx] == 0xFF:
            idx += 1
        if idx >= n:
            break
        marker = data[idx]
        idx += 1
        if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7) or marker == 0x01:
            continue
        seg_len = struct.unpack(">H", data[idx : idx + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[idx + 3 : idx + 7])
            return width, height
        idx += seg_len
    raise AssertionError("No SOF marker found in JPEG")


class MediaPhotoMontageEssayAnd17SvgSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")
        cls.all_pages = {
            name: (BLOG_DIR / name).read_text(encoding="utf-8")
            for name in UPGRADED_BLOG_ESSAYS
        }

    def test_watercolor_vignette_primary_sources_and_inbound_links(self) -> None:
        self.assertTrue(IMG_PATH.is_file(), "Missing Spec 05 watercolor vignette JPEG")
        raw = IMG_PATH.read_bytes()
        self.assertGreater(len(raw), 35_000, "Vignette JPEG unexpectedly small")
        self.assertLess(len(raw), 300_000, f"Vignette JPEG exceeds 300 KB ({len(raw)} B)")
        self.assertEqual(_jpeg_dimensions(raw), (1280, 720))

        for token in REQUIRED_ARXIV_IDS + (
            "61.93",
            "68.71",
            "92.65",
            "62.24",
            "65.44",
            "256-byte",
            "436",
            "8.65",
            "1,600",
        ):
            self.assertIn(token, self.html, f"Montage essay missing empirical token {token!r}")

        slug_href = "/blog/why-real-photos-in-the-wrong-order-still-fool-an-ai-assistant/"
        self.assertIn(slug_href, FIELD_CREWS_PATH.read_text(encoding="utf-8"))
        self.assertIn(slug_href, SLANT_PATH.read_text(encoding="utf-8"))

    def test_eighteen_blog_explainers_enforce_unboxed_mobile_dual_breakpoints_and_dark_mode(self) -> None:
        for name, html in self.all_pages.items():
            with self.subTest(essay=name):
                fig_m = re.search(r'<figure\b[^>]*\bexplainer\b[^>]*>(.*?)</figure>', html, flags=re.S)
                self.assertIsNotNone(fig_m, f"{name} missing <figure class='explainer'>")
                fig_html = fig_m.group(0)

                for required_token in (
                    "@media (max-width: 640px)",
                    "@media (max-width: 600px)",
                    "#8FD4B6",
                    "#F09D82",
                    'data-theme="dark"',
                    ':root:not([data-theme="light"])',
                ):
                    self.assertIn(required_token, fig_html, f"{name} missing {required_token!r}")

                for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
                    svg_m = re.search(
                        rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                        fig_html,
                        flags=re.S,
                    )
                    self.assertIsNotNone(svg_m, f"{name} missing {view_cls} SVG")
                    svg_str = svg_m.group(0)
                    xml_src = (
                        svg_str
                        if "xmlns=" in svg_str
                        else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                    )
                    root = ET.fromstring(xml_src)
                    texts = [el for el in root.iter() if el.tag.endswith("text")]
                    lines = [el for el in root.iter() if el.tag.endswith("line")]
                    polys = [el for el in root.iter() if el.tag.endswith("polygon")]
                    self.assertLess(len(texts), 28, f"{name} {view_name} exceeds 27 <text> nodes")
                    self.assertGreaterEqual(len(lines), 3, f"{name} {view_name} needs >= 3 <line>")
                    self.assertGreaterEqual(len(polys), 3, f"{name} {view_name} needs >= 3 <polygon>")
                    for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                        self.assertGreaterEqual(float(fs), 11.0, f"{name} {view_name} font-size {fs} < 11px")

                    if view_name == "mobile":
                        self.assertIsNone(
                            re.search(
                                r'<rect\b[^>]*width="29[0-9]"[^>]*height="[3456][0-9]{2}"[^>]*fill="var\(--ex-paper\)"',
                                svg_str,
                            ),
                            f"{name} mobile SVG still has full-bleed boxed fill=var(--ex-paper) rect",
                        )
                        vb = [float(x) for x in root.attrib["viewBox"].split()]
                        self.assertLessEqual(vb[2], 310.0)
                        for text_el in texts:
                            content = (text_el.text or "").strip()
                            if not content:
                                continue
                            tx = float(text_el.attrib.get("x", "0"))
                            tfs = float(text_el.attrib.get("font-size", "11"))
                            anchor = text_el.attrib.get("text-anchor", "start")
                            est_w = len(content) * (tfs * 0.56)
                            right_edge = (
                                tx + (est_w / 2.0)
                                if anchor == "middle"
                                else (tx if anchor == "end" else tx + est_w)
                            )
                            self.assertLessEqual(
                                right_edge,
                                310.0,
                                f"{name} mobile text {content!r} overflows 310px ({right_edge:.1f})",
                            )

    def test_five_primitive_researcher_grounding_and_everyday_prose_invariants(self) -> None:
        self.assertNotIn("base thesis", self.html.lower())
        asides = re.findall(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
            self.html,
            flags=re.S,
        )
        self.assertEqual(len(asides), 1)
        combined = asides[0]
        for term in REQUIRED_FIVE_PRIMITIVE_TERMS:
            self.assertIn(term.lower(), combined.lower(), f"Researcher aside missing {term!r}")
        for cite in REQUIRED_NINE_CITATIONS:
            self.assertIn(cite, combined, f"Researcher aside missing {cite!r}")

        footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', self.html, flags=re.S)
        self.assertIsNotNone(footnotes_m)
        for url_token in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_token, footnotes_m.group(1), f"Footnotes missing {url_token!r}")

        _, fm, body = self.html.split("---", 2)
        tk_m = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
        self.assertIsNotNone(tk_m)
        takeaway = tk_m.group(1).strip()

        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()
        self.assertIn(takeaway[:80], plain)
        self.assertNotIn("—", plain)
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
        self.assertLessEqual(statistics.median(lengths), 20.0)


if __name__ == "__main__":
    unittest.main()
