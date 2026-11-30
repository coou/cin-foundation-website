#!/usr/bin/env python3
"""Deterministic site-wide regression suite for D-2532 (`gemini-sitecritic`):
1. Enforces `0` wide desktop-only static schematic SVGs (`viewBox > 500`, non-`st-stage`,
   non-`data-rich-viz`) missing a `.diagram-mobile` SVG across ALL 262 `cintnet.org` pages
   (including all 43 AI lab technical papers, all 30 sovereign authority papers, and
   `support.html` `#ex-consultation-gates`).
2. Enforces `0` `.diagram-mobile` `<svg>` text right-edge overflows (`> 310px` estimated right
   edge) across ALL 262 `cintnet.org` pages after fixing the final 5 overflowing pages:
   `about/index.html`, `about/others.html`, `corrections.html`, `privacy.html`, and
   `blog/why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.html`.
3. Enforces unboxed Spec 05 hair-ruled styling (`background: transparent`), explicit
   `:root[data-theme="light"]` / `[data-theme="light"]` light-toggle resets,
   `:root:not([data-theme="light"])` scoping on every `@media (prefers-color-scheme: dark)`
   selector, `[data-theme="dark"]` `#8FD4B6` / `#F09D82` parity, and `>= 7.0:1` WCAG AAA
   OS-dark `<figcaption>` contrast across all 10 figures on the 8 upgraded trust, legal,
   support, and essay pages.
"""

from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

TEN_UPGRADED_FIGURES: tuple[tuple[str, str], ...] = (
    ("support.html", "ex-consultation-gates"),
    ("support.html", "ex-vault-duress-safety"),
    ("support.html", "ex-support-safeguards"),
    ("about/index.html", "ex-independent-workshop"),
    ("about/others.html", "ex-connected-rooms"),
    ("corrections.html", "ex-corrections-lifecycle"),
    ("privacy.html", "ex-privacy-boundary"),
    ("terms.html", "ex-open-terms-boundary"),
    ("cookies.html", "ex-zero-cookie-storage"),
    (
        "blog/why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.html",
        "ex-two-ledger-authority-sla",
    ),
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


class Sitecritic73PapersThesisAndZeroMobileOverflowTests(unittest.TestCase):
    def test_01_site_wide_zero_missing_mobile_svgs_including_all_73_lab_and_sovereign_papers(self) -> None:
        """Every wide static schematic figure (viewBox > 500, non-st-stage, non-data-rich-viz) across
        all 262 cintnet.org pages, including all 43 lab papers and 30 sovereign papers, must provide
        both .diagram-desktop and .diagram-mobile SVGs."""
        missing_mobile: list[str] = []
        lab_count = 0
        sov_count = 0

        for html_path in sorted(CONTENT_DIR.rglob("*.html")):
            rel = html_path.relative_to(CONTENT_DIR).as_posix()
            raw = html_path.read_text(encoding="utf-8")
            if rel.startswith("labs/lab-papers/") and html_path.name != "index.html":
                lab_count += 1
                self.assertIn("diagram-desktop", raw, f"{rel} missing .diagram-desktop")
                self.assertIn("diagram-mobile", raw, f"{rel} missing .diagram-mobile")
                self.assertIn('data-theme="dark"', raw, f"{rel} missing dark-mode parity")
            elif rel.startswith("labs/sovereign-papers/") and html_path.name != "index.html":
                sov_count += 1
                self.assertIn("diagram-desktop", raw, f"{rel} missing .diagram-desktop")
                self.assertIn("diagram-mobile", raw, f"{rel} missing .diagram-mobile")
                self.assertIn('data-theme="dark"', raw, f"{rel} missing dark-mode parity")

            for fig_m in re.finditer(r"<figure\b([^>]*)>(.*?)</figure>", raw, flags=re.S):
                fattrs, fbody = fig_m.group(1), fig_m.group(2)
                if "<svg" not in fbody or 'data-rich-viz="true"' in fbody or "st-stage" in fbody:
                    continue
                svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fbody, flags=re.S)
                if len(svgs) == 1:
                    vb_m = re.search(r'viewBox="0 0 ([0-9.]+)', svgs[0])
                    if vb_m and float(vb_m.group(1)) > 500.0:
                        fid_m = re.search(r'id="([^"]+)"', fattrs)
                        fid = fid_m.group(1) if fid_m else "no-id"
                        missing_mobile.append(f"{rel}#{fid}({vb_m.group(1)}px)")

        self.assertEqual(lab_count, 43, f"Expected 43 lab technical papers, found {lab_count}")
        self.assertEqual(sov_count, 30, f"Expected 30 sovereign authority papers, found {sov_count}")
        self.assertEqual(
            missing_mobile,
            [],
            f"Expected 0 wide static SVGs missing .diagram-mobile across cintnet.org, found: {missing_mobile}",
        )

    def test_02_site_wide_zero_mobile_svg_right_edge_text_overflows(self) -> None:
        """Every .diagram-mobile <svg> across all 262 cintnet.org pages must keep estimated text right-edge <= 310px."""
        overflows: list[str] = []
        checked_mobile_svgs = 0

        for html_path in sorted(CONTENT_DIR.rglob("*.html")):
            rel = html_path.relative_to(CONTENT_DIR).as_posix()
            raw = html_path.read_text(encoding="utf-8")
            for msvg_m in re.finditer(
                r'<svg\b[^>]*class=["\'][^"\']*\bdiagram-mobile\b[^"\']*["\'][^>]*>.*?</svg>',
                raw,
                flags=re.S,
            ):
                svg_str = msvg_m.group(0)
                if 'data-rich-viz="true"' in svg_str:
                    continue
                checked_mobile_svgs += 1
                xml_in = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_in)
                for el in root.iter():
                    if el.tag.split("}")[-1] != "text":
                        continue
                    t = (el.text or "").strip()
                    if not t:
                        continue
                    x = float(el.attrib.get("x", "0"))
                    fs = float(el.attrib.get("font-size", "11").replace("px", ""))
                    anc = el.attrib.get("text-anchor", "start")
                    est_w = len(t) * (fs * 0.58)
                    rx = x + (est_w / 2.0) if anc == "middle" else (x if anc == "end" else x + est_w)
                    if rx > 310.0:
                        overflows.append(f"{rel}: rx={rx:.1f} text={t!r}")

        self.assertGreater(checked_mobile_svgs, 220, "Expected to check > 220 .diagram-mobile SVGs")
        self.assertEqual(
            overflows,
            [],
            f"Expected 0 .diagram-mobile right-edge text overflows (>310px) site-wide, found: {overflows}",
        )

    def test_03_ten_upgraded_figures_wcag_aaa_os_dark_light_toggle_and_svg_bounds(self) -> None:
        """All 10 figures across the 8 upgraded pages must enforce unboxed Spec 05 styling,
        [data-theme='light'] resets, :root:not([data-theme='light']) dark scoping, >= 7.0:1 WCAG AAA
        OS-dark figcaption contrast, valid XML, < 28 text nodes, and >= 11px font sizes."""
        for rel_path, fig_id in TEN_UPGRADED_FIGURES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked Base Thesis label")

            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(1)
            style_m = re.search(r"<style>(.*?)</style>", fig_html, flags=re.S)
            self.assertIsNotNone(style_m, f"{rel_path} #{fig_id} missing <style>")
            css = style_m.group(1)

            for required in (
                "background: transparent;",
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id}',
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

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must provide desktop and mobile SVGs")
            for idx, svg_str in enumerate(svgs):
                xml_in = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_in)
                self.assertEqual(root.attrib.get("role"), "img", f"{rel_path} #{fig_id} svg[{idx}] role!='img'")
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(
                    len(text_nodes),
                    28,
                    f"{rel_path} #{fig_id} svg[{idx}] has {len(text_nodes)} <text> nodes (must be < 28)",
                )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} #{fig_id} sub-11px font-size {fs}")


if __name__ == "__main__":
    unittest.main()
