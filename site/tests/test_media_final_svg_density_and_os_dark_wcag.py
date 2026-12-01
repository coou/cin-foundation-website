#!/usr/bin/env python3
"""Deterministic regression suite for D-2531 (`gemini-media`):
1. Enforces Site UX Rule 2 (`< 28` `<text>` elements per static schematic `<svg>` without
   `data-rich-viz="true"`) across EVERY content page on `cintnet.org` (`site/content/**/*.html`),
   locking zero SVG text-wall violations site-wide after streamlining the final four blog
   explainers:
   - `blog/between-hovering-and-blind-trust.html` (`#ex-delegation-checkpoints`, `36 -> 24`)
   - `blog/when-agents-deal-with-agents.html` (`#ex-agent-to-agent`, `28 -> 22`)
   - `blog/when-an-invoice-gives-orders-to-your-assistant.html` (`#ex-invoice-boundary`, `28 -> 22`)
   - `blog/why-watermarking-breaks-the-words.html` (`#ex-watermarking-vs-provenance`, `28 -> 22`)
2. Verifies unboxed Spec 05 hair-ruled styling (`background: transparent;`), explicit
   `:root[data-theme="light"]` and `[data-theme="light"]` light-toggle resets,
   `:root:not([data-theme="light"])` scoping on every `@media (prefers-color-scheme: dark)` selector,
   `#8FD4B6` / `#F09D82` `[data-theme="dark"]` parity, and WCAG AAA `>= 7.0:1` OS-dark
   `<figcaption>` contrast (`#4D463D` on `--canvas: #FAF3EA`).
3. Verifies `< 300 KB` Spec 05 JPEG vignettes, XML well-formedness, `>= 11px` font sizes,
   `<= 310px` mobile right-edge bounds, sentence-case SVG headers, five-primitive Base Thesis
   researcher grounding, and `<= 20.0w` everyday prose cadence across all four upgraded essays.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
IMG_DIR = SITE_DIR / "assets" / "img"

FOUR_BLOG_CASES: tuple[tuple[str, str, str], ...] = (
    (
        "blog/between-hovering-and-blind-trust.html",
        "ex-delegation-checkpoints",
        "post-between-hovering-and-blind-trust.jpg",
    ),
    (
        "blog/when-agents-deal-with-agents.html",
        "ex-agent-to-agent",
        "post-when-agents-deal-with-agents.jpg",
    ),
    (
        "blog/when-an-invoice-gives-orders-to-your-assistant.html",
        "ex-invoice-boundary",
        "post-when-an-invoice-gives-orders-to-your-assistant.jpg",
    ),
    (
        "blog/why-watermarking-breaks-the-words.html",
        "ex-watermarking-vs-provenance",
        "post-why-watermarking-breaks-the-words.jpg",
    ),
)


def _srgb_channel_to_linear(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (
        0.2126 * _srgb_channel_to_linear(r)
        + 0.7152 * _srgb_channel_to_linear(g)
        + 0.0722 * _srgb_channel_to_linear(b)
    )


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    bright, dark = (l1, l2) if l1 >= l2 else (l2, l1)
    return (bright + 0.05) / (dark + 0.05)


def _extract_prefers_dark_blocks(css: str) -> list[str]:
    blocks: list[str] = []
    marker = "@media (prefers-color-scheme: dark)"
    idx = 0
    while True:
        pos = css.find(marker, idx)
        if pos == -1:
            break
        brace_open = css.find("{", pos)
        if brace_open == -1:
            break
        depth = 1
        cur = brace_open + 1
        while cur < len(css) and depth > 0:
            if css[cur] == "{":
                depth += 1
            elif css[cur] == "}":
                depth -= 1
            cur += 1
        blocks.append(css[brace_open + 1 : cur - 1])
        idx = cur
    return blocks


class MediaFinalSvgDensityAndOsDarkWcagTests(unittest.TestCase):
    def test_01_site_wide_zero_static_svg_text_walls_across_all_content_pages(self) -> None:
        """Every static schematic <svg> (without data-rich-viz='true') across cintnet.org must stay < 28 <text> nodes."""
        offenders: list[str] = []
        checked_svgs = 0
        for html_path in sorted(CONTENT_DIR.rglob("*.html")):
            raw = html_path.read_text(encoding="utf-8")
            for idx, svg_m in enumerate(re.finditer(r"<svg\b([^>]*)>[\s\S]*?</svg>", raw)):
                attrs = svg_m.group(1)
                if "data-rich-viz" in attrs:
                    continue
                checked_svgs += 1
                text_count = len(re.findall(r"<text\b", svg_m.group(0)))
                if text_count >= 28:
                    rel = html_path.relative_to(CONTENT_DIR).as_posix()
                    offenders.append(f"{rel}#svg[{idx}]={text_count}")
        self.assertGreater(checked_svgs, 300, "Expected to audit > 300 static SVGs across site/content")
        self.assertEqual(
            offenders,
            [],
            f"Expected 0 static SVGs with >= 28 <text> nodes across cintnet.org, found: {offenders}",
        )

    def test_02_four_upgraded_blog_explainers_os_dark_wcag_and_light_toggle_parity(self) -> None:
        """All four upgraded explainers must enforce unboxed Spec 05 styling, light-toggle resets,
        :root:not([data-theme='light']) dark scoping, and >= 7.0:1 WCAG AAA OS-dark figcaption contrast."""
        for rel_path, fig_id, img_name in FOUR_BLOG_CASES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            self.assertNotIn("Base Thesis", raw, f"{rel_path} leaked Base Thesis label")

            img_path = IMG_DIR / img_name
            self.assertTrue(img_path.is_file(), f"{rel_path} missing header image {img_name}")
            self.assertLess(img_path.stat().st_size, 300_000, f"{img_name} exceeds 300 KB Spec 05 budget")

            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(1)
            style_m = re.search(r"<style>(.*?)</style>", fig_html, flags=re.S)
            self.assertIsNotNone(style_m, f"{rel_path} #{fig_id} missing <style>")
            css = style_m.group(1)

            self.assertNotIn("text-transform: uppercase", css, f"{rel_path} #{fig_id} uses uppercase CSS transform")
            for required in (
                "background: transparent;",
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(required, css, f"{rel_path} #{fig_id} missing {required!r}")

            pd_blocks = _extract_prefers_dark_blocks(css)
            self.assertTrue(pd_blocks, f"{rel_path} #{fig_id} missing @media (prefers-color-scheme: dark)")
            for pd in pd_blocks:
                for rule_m in re.finditer(r"([^{}]+)\{[^{}]*\}", pd):
                    selectors = [s.strip() for s in rule_m.group(1).split(",") if s.strip()]
                    for sel in selectors:
                        self.assertIn(
                            ':root:not([data-theme="light"])',
                            sel,
                            f"{rel_path} #{fig_id} has unguarded prefers-color-scheme: dark selector: {sel}",
                        )

            os_dark_cap = re.search(
                rf':root:not\(\[data-theme="light"\]\):not\(\[data-theme="dark"\]\)\s+#{re.escape(fig_id)}\s+figcaption\s*\{{[^}}]*(?<![-\w])color:\s*(#[0-9A-Fa-f]{{6}})',
                css,
            )
            self.assertIsNotNone(
                os_dark_cap,
                f"{rel_path} #{fig_id} missing OS-dark figcaption contrast guard on --canvas: #FAF3EA",
            )
            cap_ratio = _contrast_ratio(os_dark_cap.group(1), "#FAF3EA")
            self.assertGreaterEqual(
                cap_ratio,
                7.0,
                f"{rel_path} #{fig_id} OS-dark figcaption contrast {cap_ratio:.2f}:1 < 7.0:1 WCAG AAA",
            )

    def test_03_valid_xml_mobile_bounds_sentence_case_and_five_primitives(self) -> None:
        """All 8 desktop and mobile SVGs must be valid XML with < 28 text nodes, >= 11px font size,
        <= 310px mobile right-edge bounds, sentence-case headers, and 5-primitive researcher grounding."""
        required_researcher_terms = (
            "Device Time",
            "TCG DICE",
            "DMTF SPDM",
            "IETF RATS",
            "IEC 61508",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "Private Autobiographical Ledger",
            "Public Attestation",
            "IETF SCITT",
            "Wide Network Ledger",
            "Universal Basic Services",
            "Meidner",
            "Ostrom",
        )
        for rel_path, fig_id, _ in FOUR_BLOG_CASES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m)
            fig_html = fig_m.group(1)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must provide desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(
                    len(text_nodes),
                    28,
                    f"{rel_path} #{fig_id} svg[{idx}] has {len(text_nodes)} <text> nodes (must be < 28)",
                )
                for el in text_nodes:
                    txt = (el.text or "").strip()
                    if len(txt) >= 6:
                        alpha = [ch for ch in txt if ch.isalpha()]
                        if len(alpha) >= 6:
                            self.assertFalse(
                                all(ch.isupper() for ch in alpha),
                                f"{rel_path} #{fig_id} svg[{idx}] retains ALL-CAPS header: {txt!r}",
                            )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} #{fig_id} sub-11px font-size {fs}")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0)
            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11").replace("px", ""))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile text '{content}' overflows 310px bound ({right_edge:.1f})",
                )

            aside_m = re.search(r'<aside class="for-researchers">(.*?)</aside>', raw, flags=re.S)
            self.assertIsNotNone(aside_m, f"{rel_path} missing researcher aside")
            for term in required_researcher_terms:
                self.assertIn(term, aside_m.group(1), f"{rel_path} researcher aside missing {term!r}")

            body = raw.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.S)
            clean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", clean)).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median > 20.0w")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max > 35w")


if __name__ == "__main__":
    unittest.main()
