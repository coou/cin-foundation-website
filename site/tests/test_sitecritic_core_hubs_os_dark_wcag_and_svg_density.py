#!/usr/bin/env python3
"""Deterministic regression suite for D-2525 (`gemini-sitecritic`):
1. Enforces WCAG AAA `>= 7.0:1` OS-dark `<figcaption>` contrast (`#4D463D` / `#4A433A` on
   `--canvas: #FAF3EA`) and warm-paper outer figure divider preservation
   (`:root:not([data-theme="light"]):not([data-theme="dark"])`) across 8 top-level `cintnet.org`
   core entryways, trust pages, and technical paper hubs:
   - `vision.html` (`#ex-five-proposals`)
   - `research.html` (`#ex-research-status`)
   - `about/principles.html` (`#ex-principles-floor`)
   - `about/others.html` (`#ex-connected-rooms`)
   - `about/founder.html` (`#ex-cellular-coordination`)
   - `privacy.html` (`#ex-privacy-boundary`)
   - `labs/lab-papers/index.html` (`#ex-lp-hub-blueprint`)
   - `labs/sovereign-papers/index.html` (`#ex-sp-hub-blueprint`)
2. Verifies explicit `:root[data-theme="light"]` and `[data-theme="light"]` light-toggle resets,
   `:root:not([data-theme="light"])` scoping on every `@media (prefers-color-scheme: dark)` selector,
   and `#8FD4B6` / `#F09D82` `[data-theme="dark"]` parity across all 8 figures.
3. Enforces Site UX Rule 2 (`< 28` `<text>` elements per static schematic `<svg>`) across all 16
   desktop and mobile SVGs on the 8 pages (`vision.html` `26/26`, `about/principles.html` `24/24`,
   `about/others.html` `25/14`, `privacy.html` `22/14`, etc.), XML well-formedness, `>= 11px`
   font sizes, reconciled `30 Sovereign Papers` breadcrumb on `/labs/lab-papers/`, and zero
   verbatim duplicate takeaway repetition in `/labs/sovereign-papers/` body prose.
"""

from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

EIGHT_CORE_AND_HUB_CASES: tuple[tuple[str, str], ...] = (
    ("vision.html", "ex-five-proposals"),
    ("research.html", "ex-research-status"),
    ("about/principles.html", "ex-principles-floor"),
    ("about/others.html", "ex-connected-rooms"),
    ("about/founder.html", "ex-cellular-coordination"),
    ("privacy.html", "ex-privacy-boundary"),
    ("labs/lab-papers/index.html", "ex-lp-hub-blueprint"),
    ("labs/sovereign-papers/index.html", "ex-sp-hub-blueprint"),
)


def _srgb_channel_to_linear(c8: int) -> float:
    s = c8 / 255.0
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def _relative_luminance(hex_color: str) -> float:
    hx = hex_color.strip().lstrip("#")
    if len(hx) == 3:
        hx = "".join(ch * 2 for ch in hx)
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    return (
        0.2126 * _srgb_channel_to_linear(r)
        + 0.7152 * _srgb_channel_to_linear(g)
        + 0.0722 * _srgb_channel_to_linear(b)
    )


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return (hi + 0.05) / (lo + 0.05)


def _extract_prefers_dark_blocks(css: str) -> list[str]:
    blocks: list[str] = []
    for m in re.finditer(r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)\s*\{", css):
        depth = 1
        i = m.end()
        while i < len(css) and depth > 0:
            if css[i] == "{":
                depth += 1
            elif css[i] == "}":
                depth -= 1
            i += 1
        blocks.append(css[m.end() : i - 1])
    return blocks


class SitecriticCoreHubsOsDarkWcagAndSvgDensityTests(unittest.TestCase):
    def test_01_os_dark_figcaption_wcag_aaa_and_guarded_light_dark_theme_resets(self) -> None:
        for rel_path, fig_id in EIGHT_CORE_AND_HUB_CASES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked Base Thesis label")
            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(1)
            style_m = re.search(r"<style>(.*?)</style>", fig_html, flags=re.S)
            self.assertIsNotNone(style_m, f"{rel_path} #{fig_id} missing <style>")
            css = style_m.group(1)

            for required in (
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

    def test_02_all_16_static_svgs_strictly_below_28_text_nodes_and_valid_xml(self) -> None:
        for rel_path, fig_id in EIGHT_CORE_AND_HUB_CASES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m)
            fig_html = fig_m.group(1)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must provide desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                xml_in = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_in)
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(
                    len(text_nodes),
                    28,
                    f"{rel_path} #{fig_id} svg[{idx}] has {len(text_nodes)} <text> nodes (must be < 28)",
                )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} #{fig_id} sub-11px font-size {fs}")

    def test_03_research_upcoming_contrast_and_paper_hub_copy_consistency(self) -> None:
        research = (CONTENT_DIR / "research.html").read_text(encoding="utf-8")
        self.assertNotIn("#8E8474", research, "research.html retained low-contrast 4.12:1 #8E8474 .step-upcoming color")
        self.assertGreaterEqual(_contrast_ratio("#C7BBAE", "#1F1B24"), 7.0)

        lab_hub = (CONTENT_DIR / "labs" / "lab-papers" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("27 Sovereign Papers", lab_hub)
        self.assertIn("30 Sovereign Papers", lab_hub)

        sov_hub = (CONTENT_DIR / "labs" / "sovereign-papers" / "index.html").read_text(encoding="utf-8")
        _, _, sov_body = sov_hub.split("---", 2)
        takeaway_sentence = (
            "Five-section sovereign governance papers show how thirty authorities pair statutory airlocks, "
            "citizen vaults, signed agent roads, zero-knowledge treaties, and public compute to put citizens first."
        )
        self.assertEqual(
            sov_body.count(takeaway_sentence),
            1,
            "sovereign-papers/index.html body should state its takeaway once in the opening paragraph, not repeat it verbatim",
        )


if __name__ == "__main__":
    unittest.main()
