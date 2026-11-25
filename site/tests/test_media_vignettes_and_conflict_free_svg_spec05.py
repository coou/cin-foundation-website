#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 #FAF3EA unframed watercolor vignette parity
(post-when-software-decides-about-you.jpg and post-many-minds-one-body.jpg) and strict
<= 310px mobile viewBox/card bounds, >= 3 desktop and mobile directional stage arrowheads,
light-toggle-safe dark-mode CSS parity (:root:not([data-theme='light'])), and five-primitive
Base Thesis provenance across seven conflict-free cintnet.org pages (D-2376)."""

from __future__ import annotations

from pathlib import Path
import re
import struct
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

UPGRADED_VIGNETTES: tuple[str, ...] = (
    "post-when-software-decides-about-you.jpg",
    "post-many-minds-one-body.jpg",
)

UPGRADED_SVG_PAGES: tuple[tuple[str, str], ...] = (
    ("labs/cin-evals.html", "ex-cin-evals-pipeline"),
    ("blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html", "ex-attachment-parity-scorecard-locks"),
    ("blog/beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html", "ex-dystopian-offramp"),
    ("blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html", "ex-open-ledger-transition"),
    ("blog/one-election-cycle-for-the-industrial-revolution.html", "ex-election-cycle-clock"),
    ("blog/the-king-lear-trap-why-flattery-is-not-loyalty.html", "ex-king-lear-leverage"),
    ("blog/when-the-person-building-the-safeguards-tells-you-to-be-angry.html", "ex-safeguards-town-dam"),
)

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diode",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "Signed Is Not True",
    "analog hole",
    "Tulving",
    "1:1",
    "exocortex",
    "Joscha Bach",
    "Extended Mind",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Levin",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
    "Ostrom",
)


def _jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width and height from a baseline/progressive JPEG SOF marker using stdlib struct."""
    assert data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9", "Invalid JPEG SOI/EOI markers"
    idx = 2
    n = len(data)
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
    raise AssertionError("No SOF0/SOF2 marker found in JPEG")


class MediaVignettesAndConflictFreeSvgSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pages = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel, _ in UPGRADED_SVG_PAGES
        }

    def test_upgraded_watercolor_vignettes_are_1280x720_under_300kb_jpegs(self) -> None:
        for img_name in UPGRADED_VIGNETTES:
            with self.subTest(img=img_name):
                path = IMG_DIR / img_name
                self.assertTrue(path.is_file(), f"Missing vignette {path}")
                raw = path.read_bytes()
                self.assertGreater(len(raw), 25_000, f"{img_name} unexpectedly small ({len(raw)} B)")
                self.assertLess(len(raw), 300_000, f"{img_name} exceeds 300 KB Spec 05 ceiling ({len(raw)} B)")
                w, h = _jpeg_dimensions(raw)
                self.assertEqual((w, h), (1280, 720), f"{img_name} expected 1280x720, got {w}x{h}")

    def test_all_100_blog_essays_have_inline_spec05_explainers(self) -> None:
        blog_files = sorted((CONTENT_DIR / "blog").glob("*.html"))
        essays = [f for f in blog_files if f.name != "index.html"]
        self.assertGreaterEqual(len(essays), 100)
        missing = [
            f.name
            for f in essays
            if not re.search(r'<figure\b[^>]*class=["\'][^"\']*\bexplainer\b', f.read_text(encoding="utf-8"))
        ]
        self.assertEqual(missing, [], f"Blog essays missing inline Spec 05 explainer: {missing}")

    def test_seven_explainers_enforce_light_toggle_dark_mode_and_310px_mobile_bounds(self) -> None:
        for rel, fig_id in UPGRADED_SVG_PAGES:
            with self.subTest(page=rel):
                raw = self.pages[rel]
                fig_m = re.search(
                    rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                    raw,
                    flags=re.S,
                )
                self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
                fig_html = fig_m.group(0)

                for required_css in (
                    "background: transparent",
                    "border-top: 1px solid",
                    "border-bottom: 1px solid",
                    "@media (prefers-color-scheme: dark)",
                    ':root:not([data-theme="light"])',
                    ':root[data-theme="dark"]',
                    '[data-theme="dark"]',
                    "#8FD4B6",
                    "#F09D82",
                    "text-align: left",
                    "@media (max-width: 640px)",
                    "@media (max-width: 600px)",
                ):
                    self.assertIn(required_css, fig_html, f"{rel} #{fig_id} missing {required_css!r}")

                svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
                self.assertEqual(len(svgs), 2, f"{rel} #{fig_id} must contain desktop and mobile SVGs")

                for idx, svg_str in enumerate(svgs):
                    xml_src = (
                        svg_str
                        if "xmlns=" in svg_str
                        else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                    )
                    root = ET.fromstring(xml_src)
                    self.assertEqual(root.attrib.get("role"), "img")
                    titles = [el for el in root.iter() if el.tag.endswith("title")]
                    descs = [el for el in root.iter() if el.tag.endswith("desc")]
                    self.assertTrue(titles and (titles[0].text or "").strip(), f"{rel} svg #{idx} missing <title>")
                    self.assertTrue(descs and (descs[0].text or "").strip(), f"{rel} svg #{idx} missing <desc>")

                    texts = [el for el in root.iter() if el.tag.endswith("text")]
                    lines = [el for el in root.iter() if el.tag.endswith("line")]
                    polys = [el for el in root.iter() if el.tag.endswith("polygon")]
                    self.assertLess(len(texts), 28, f"{rel} svg #{idx} exceeds 27 <text> nodes ({len(texts)})")
                    self.assertGreaterEqual(len(lines), 3, f"{rel} svg #{idx} needs >= 3 connector <line> elements")
                    self.assertGreaterEqual(len(polys), 3, f"{rel} svg #{idx} needs >= 3 arrowhead <polygon> elements")

                    for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                        self.assertGreaterEqual(float(fs), 11.0, f"{rel} svg #{idx} font-size {fs} < 11px")

                    if idx == 1:
                        vb = [float(x) for x in root.attrib["viewBox"].split()]
                        self.assertLessEqual(vb[2], 310.0, f"{rel} mobile viewBox width {vb[2]} > 310px")
                        for rect_el in (el for el in root.iter() if el.tag.endswith("rect")):
                            rx = float(rect_el.attrib.get("x", "0"))
                            rw = float(rect_el.attrib.get("width", "0"))
                            self.assertLessEqual(
                                rx + rw,
                                310.0,
                                f"{rel} mobile rect x={rx} width={rw} exceeds 310px",
                            )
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
                                f"{rel} mobile text {content!r} overflows 310px (right_edge={right_edge:.1f})",
                            )

    def test_five_primitive_provenance_and_anti_leak_gate(self) -> None:
        for rel, _ in UPGRADED_SVG_PAGES:
            with self.subTest(page=rel):
                raw = self.pages[rel]
                self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked 'Base Thesis'")
                asides = re.findall(
                    r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                    raw,
                    flags=re.S,
                )
                self.assertGreaterEqual(len(asides), 1, f"{rel} missing researcher aside")
                aside_joined = "\n".join(asides)
                for term in REQUIRED_BASE_THESIS_TERMS:
                    self.assertIn(term.lower(), aside_joined.lower(), f"{rel} researcher aside missing {term!r}")


if __name__ == "__main__":
    unittest.main()
