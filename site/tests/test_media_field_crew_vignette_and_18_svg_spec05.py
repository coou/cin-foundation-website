#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 #FAF3EA unframed watercolor vignette replacement
(post-why-field-crews-need-portable-edge-ai-with-a-proof-gate.jpg) and strict <= 310px mobile
bounds, dual 640px/600px breakpoints, >= 3 desktop and mobile directional arrowheads, and
light-toggle-safe dark-mode CSS parity across 18 conflict-free cintnet.org pages
(1 blog explainer, 5 frontier-lab papers, and 12 safety-institute papers)."""

from __future__ import annotations

from pathlib import Path
import re
import struct
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

FIELD_CREW_VIGNETTE = "post-why-field-crews-need-portable-edge-ai-with-a-proof-gate.jpg"
FIELD_CREW_ESSAY = "blog/why-field-crews-need-portable-edge-ai-with-a-proof-gate.html"

SCOPED_MEDIA_DARK_PAGES: tuple[tuple[str, str], ...] = (
    ("blog/why-your-ai-workspace-should-not-belong-to-the-model-vendor.html", "ex-portable-workspace-boundary"),
    ("labs/lab-papers/anthropic.html", "ex-lp-anthropic"),
    ("labs/lab-papers/deepseek.html", "ex-lp-deepseek"),
    ("labs/lab-papers/google-deepmind.html", "ex-lp-google-deepmind"),
    ("labs/lab-papers/openai.html", "ex-lp-openai"),
    ("labs/lab-papers/safe-superintelligence.html", "ex-lp-safe-superintelligence"),
)

EXPLICIT_DARK_SAFETY_PAGES: tuple[tuple[str, str], ...] = (
    ("labs/safety-papers/apollo-research.html", "ex-saf-apollo-research"),
    ("labs/safety-papers/arc.html", "ex-saf-arc"),
    ("labs/safety-papers/conjecture.html", "ex-saf-conjecture"),
    ("labs/safety-papers/eleutherai.html", "ex-saf-eleutherai"),
    ("labs/safety-papers/far-ai.html", "ex-saf-far-ai"),
    ("labs/safety-papers/goodfire.html", "ex-saf-goodfire"),
    ("labs/safety-papers/krueger-lab.html", "ex-saf-krueger-lab"),
    ("labs/safety-papers/metr.html", "ex-saf-metr"),
    ("labs/safety-papers/palisade-research.html", "ex-saf-palisade-research"),
    ("labs/safety-papers/redwood-research.html", "ex-saf-redwood-research"),
    ("labs/safety-papers/transluce.html", "ex-saf-transluce"),
    ("labs/safety-papers/truthful-ai.html", "ex-saf-truthful-ai"),
)

UPGRADED_SVG_PAGES: tuple[tuple[str, str], ...] = SCOPED_MEDIA_DARK_PAGES + EXPLICIT_DARK_SAFETY_PAGES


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


class MediaFieldCrewVignetteAnd18SvgSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pages = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel, _ in UPGRADED_SVG_PAGES
        }
        cls.field_crew_html = (CONTENT_DIR / FIELD_CREW_ESSAY).read_text(encoding="utf-8")

    def test_field_crew_watercolor_vignette_is_1280x720_under_300kb_jpeg(self) -> None:
        path = IMG_DIR / FIELD_CREW_VIGNETTE
        self.assertTrue(path.is_file(), f"Missing vignette {path}")
        raw = path.read_bytes()
        self.assertGreater(len(raw), 50_000, f"{FIELD_CREW_VIGNETTE} still synthetic placeholder ({len(raw)} B)")
        self.assertLess(len(raw), 300_000, f"{FIELD_CREW_VIGNETTE} exceeds 300 KB Spec 05 ceiling ({len(raw)} B)")
        w, h = _jpeg_dimensions(raw)
        self.assertEqual((w, h), (1280, 720), f"{FIELD_CREW_VIGNETTE} expected 1280x720, got {w}x{h}")

        m_alt = re.search(r"^image_alt:\s*(.+)$", self.field_crew_html, flags=re.M)
        self.assertIsNotNone(m_alt, "Missing image_alt in field-crews essay")
        self.assertGreaterEqual(len(m_alt.group(1).strip()), 80)
        self.assertNotIn("base thesis", self.field_crew_html.lower())

    def test_eighteen_explainers_enforce_light_toggle_dark_mode_and_310px_mobile_bounds(self) -> None:
        scoped_set = {rel for rel, _ in SCOPED_MEDIA_DARK_PAGES}
        for rel, fig_id in UPGRADED_SVG_PAGES:
            with self.subTest(page=rel):
                raw = self.pages[rel]
                self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked 'Base Thesis'")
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
                    ':root[data-theme="dark"]',
                    "#8FD4B6",
                    "#F09D82",
                    "text-align: left",
                    "@media (max-width: 640px)",
                    "@media (max-width: 600px)",
                ):
                    self.assertIn(required_css, fig_html, f"{rel} #{fig_id} missing {required_css!r}")

                if rel in scoped_set:
                    self.assertIn("@media (prefers-color-scheme: dark)", fig_html)
                    self.assertIn(':root:not([data-theme="light"])', fig_html)
                    media_m = re.search(
                        r"@media\s*\(\s*prefers-color-scheme:\s*dark\s*\)\s*\{(.*?)\n\s{4,6}\}",
                        fig_html,
                        flags=re.S,
                    )
                    self.assertIsNotNone(media_m, f"{rel} #{fig_id} malformed prefers-color-scheme block")
                    unscoped = re.findall(rf'(?<!\[data-theme="light"\]\)\s)#{re.escape(fig_id)}\b', media_m.group(1))
                    self.assertEqual(unscoped, [], f"{rel} #{fig_id} has unscoped dark-mode selectors: {unscoped}")
                else:
                    self.assertIsNone(
                        re.search(r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)", fig_html, re.I),
                        f"{rel} #{fig_id} must rely on explicit [data-theme='dark'] without prefers-color-scheme",
                    )
                    self.assertIn('rect[stroke="#C8B59B"]', fig_html)
                    self.assertIn('line[stroke="#DFD1BE"]', fig_html)
                    self.assertIn("stroke: #322E3D", fig_html)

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


if __name__ == "__main__":
    unittest.main()
