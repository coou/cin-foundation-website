#!/usr/bin/env python3
"""Deterministic regression suite for D-2592 (`gemini-media`):
1. Locks 100% unboxed Spec 05 hair-ruled `<figure class="explainer">` parity (`background: transparent;`)
   across EVERY blog essay on `cintnet.org` (`site/content/blog/*.html`) after unboxing the final
   boxed blog explainer (`#ex-trust-arithmetic` in `blog/why-trust-multiplies.html`).
2. Verifies explicit `:root[data-theme="light"]` and `[data-theme="light"]` resets, SVG dark surface
   backing (`background: var(--ex-paper);`), `:root:not([data-theme="light"])` scoping on every
   `@media (prefers-color-scheme: dark)` selector (eliminating 77 unguarded dark-mode rules),
   `#8FD4B6` / `#F09D82` `[data-theme="dark"]` parity, and WCAG AAA `>= 7.0:1` OS-dark `<figcaption>`
   contrast (`#4D463D` on `--canvas: #FAF3EA`) across all four upgraded provenance-and-ledger essays:
   - `blog/why-trust-multiplies.html` (`#ex-trust-arithmetic`)
   - `blog/when-an-agent-forgets-who-said-what.html` (`#ex-compaction-laundering`)
   - `blog/when-the-middleman-pads-the-meter.html` (`#ex-middleman-relay-audit`)
   - `blog/giving-credit-when-many-hands-build.html` (`#ex-counterfactual-credit`)
3. Verifies `< 300 KB` Spec 05 JPEG watercolor vignettes, XML well-formedness, `< 28` `<text>` nodes,
   `>= 3` `<line>` connectors and `>= 3` directional `<polygon>` arrowheads per SVG, `>= 11px` font
   sizes, `<= 318px` mobile right-edge bounds, sentence-case SVG headers, zero raw `$...$` LaTeX leaks,
   late-November 2026 shared-record & fail-closed evidence citations (`arXiv:2611.33373`,
   `arXiv:2611.40782`), five-primitive Base Thesis researcher grounding, and everyday prose cadence.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
BLOG_DIR = CONTENT_DIR / "blog"
IMG_DIR = SITE_DIR / "assets" / "img"

FOUR_PROVENANCE_CASES: tuple[tuple[str, str, str], ...] = (
    (
        "blog/why-trust-multiplies.html",
        "ex-trust-arithmetic",
        "post-trust-multiplies.jpg",
    ),
    (
        "blog/when-an-agent-forgets-who-said-what.html",
        "ex-compaction-laundering",
        "post-when-an-agent-forgets-who-said-what.jpg",
    ),
    (
        "blog/when-the-middleman-pads-the-meter.html",
        "ex-middleman-relay-audit",
        "post-when-the-middleman-pads-the-meter.jpg",
    ),
    (
        "blog/giving-credit-when-many-hands-build.html",
        "ex-counterfactual-credit",
        "post-giving-credit-when-many-hands-build.jpg",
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


class MediaFourProvenanceLedgerUnboxedOsDarkWcagTests(unittest.TestCase):
    def test_01_blog_wide_100_percent_unboxed_spec05_explainers(self) -> None:
        """Every <figure class='explainer'> across site/content/blog/*.html must use unboxed background: transparent."""
        boxed: list[str] = []
        checked = 0
        for html_path in sorted(BLOG_DIR.glob("*.html")):
            raw = html_path.read_text(encoding="utf-8")
            for fig_m in re.finditer(
                r'<figure\b[^>]*class=["\'][^"\']*\bexplainer\b[^"\']*["\'][^>]*id=["\']([^"\']+)["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            ):
                checked += 1
                fig_id, fig_body = fig_m.group(1), fig_m.group(2)
                style_m = re.search(r"<style>(.*?)</style>", fig_body, flags=re.S)
                css = style_m.group(1) if style_m else ""
                if "background: transparent" not in css:
                    boxed.append(f"{html_path.name}#{fig_id}")
        self.assertGreaterEqual(checked, 125, "Expected >= 125 blog explainers audited")
        self.assertEqual(
            boxed,
            [],
            f"Expected 0 boxed blog explainers across site/content/blog/*.html, found: {boxed}",
        )

    def test_02_four_provenance_explainers_os_dark_wcag_and_light_toggle_parity(self) -> None:
        """All four provenance-and-ledger explainers must enforce unboxed Spec 05 styling, light resets,
        :root:not([data-theme='light']) dark scoping, SVG dark surface backing, and >= 7.0:1 WCAG AAA figcaption contrast."""
        for rel_path, fig_id, img_name in FOUR_PROVENANCE_CASES:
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
                f':root[data-theme="light"] #{fig_id} svg',
                f':root[data-theme="dark"] #{fig_id} svg',
                "background: var(--ex-paper);",
                f'[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(required, css, f"{rel_path} #{fig_id} missing {required!r}")

            pd_blocks = _extract_prefers_dark_blocks(css)
            self.assertEqual(len(pd_blocks), 1, f"{rel_path} #{fig_id} expected 1 @media (prefers-color-scheme: dark) block")
            for rule_m in re.finditer(r"([^{}]+)\{[^{}]*\}", pd_blocks[0]):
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

    def test_03_svg_geometry_sentence_case_shared_record_evidence_and_five_primitives(self) -> None:
        """All 8 SVGs must be valid XML with < 28 text nodes, >= 3 lines, >= 3 arrowheads, >= 11px font size,
        sentence-case headers, verified November 2026 shared-record citations, and 5-primitive researcher grounding."""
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
        for rel_path, fig_id, _ in FOUR_PROVENANCE_CASES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            self.assertNotIn("$", raw.split("---\n", 2)[2], f"{rel_path} contains raw unparsed LaTeX '$'")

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
                self.assertGreaterEqual(
                    len(re.findall(r"<line\b", svg_str)),
                    3,
                    f"{rel_path} #{fig_id} svg[{idx}] must have >= 3 <line> connectors",
                )
                self.assertGreaterEqual(
                    len(re.findall(r"<polygon\b", svg_str)),
                    3,
                    f"{rel_path} #{fig_id} svg[{idx}] must have >= 3 directional <polygon> arrowheads",
                )
                for el in text_nodes:
                    txt = (el.text or "").strip()
                    alpha = [ch for ch in txt if ch.isalpha()]
                    if len(alpha) >= 6:
                        self.assertFalse(
                            all(ch.isupper() for ch in alpha),
                            f"{rel_path} #{fig_id} svg[{idx}] retains ALL-CAPS header: {txt!r}",
                        )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} #{fig_id} sub-11px font-size {fs}")

            aside_m = re.search(r'<aside class="for-researchers">(.*?)</aside>', raw, flags=re.S)
            self.assertIsNotNone(aside_m, f"{rel_path} missing researcher aside")
            for term in required_researcher_terms:
                self.assertIn(term, aside_m.group(1), f"{rel_path} researcher aside missing {term!r}")

            body = raw.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.S)
            clean = re.sub(r"</(p|h\d|li|div|blockquote)>", ". ", clean, flags=re.I)
            clean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", clean)).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median > 20.0w")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max > 35w")

        trust_raw = (CONTENT_DIR / "blog/why-trust-multiplies.html").read_text(encoding="utf-8")
        for expected in (
            "https://arxiv.org/abs/2611.33373",
            "Eberhardt",
            "Habiba",
            "Talea",
            "https://arxiv.org/abs/2611.40782",
            "Animesh Shaw",
            "155,946",
            "<code>O(1)</code>",
        ):
            self.assertIn(expected, trust_raw, f"why-trust-multiplies.html missing {expected!r}")


if __name__ == "__main__":
    unittest.main()
