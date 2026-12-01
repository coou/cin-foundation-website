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


def _parse_translate(transform: str) -> tuple[float, float]:
    m = re.search(r"translate\(\s*([+-]?[0-9.]+)(?:[\s,]+([+-]?[0-9.]+))?\s*\)", transform or "")
    if not m:
        return 0.0, 0.0
    return float(m.group(1)), float(m.group(2) or "0")


def _extract_mode_css_rules(
    css: str, mode: str
) -> tuple[dict[str, str], list[tuple[str, dict[str, str]]]]:
    chunks: list[tuple[str | None, str]] = []
    i = 0
    while i < len(css):
        m = re.search(r"@media\s*\(([^)]+)\)\s*\{", css[i:])
        if not m:
            chunks.append((None, css[i:]))
            break
        if m.start() > 0:
            chunks.append((None, css[i : i + m.start()]))
        cond = m.group(1).strip()
        depth = 1
        j = i + m.end()
        while j < len(css) and depth > 0:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        chunks.append((cond, css[i + m.end() : j - 1]))
        i = j

    vars_map: dict[str, str] = {}
    elem_rules: list[tuple[str, dict[str, str]]] = []
    for cond, body in chunks:
        if cond is not None:
            if "prefers-color-scheme" in cond and "dark" in cond:
                if mode not in ("dark", "os_dark"):
                    continue
            else:
                continue
        for rm in re.finditer(r"([^{}]+)\{([^{}]*)\}", body):
            sels = [s.strip() for s in rm.group(1).split(",") if s.strip()]
            props: dict[str, str] = {}
            for pm in re.finditer(r"([-\w]+)\s*:\s*([^;]+)", rm.group(2)):
                props[pm.group(1).strip()] = pm.group(2).strip()
            for sel in sels:
                if '[data-theme="light"]' in sel and ':not([data-theme="light"])' not in sel:
                    if mode != "light":
                        continue
                if '[data-theme="dark"]' in sel and ':not([data-theme="dark"])' not in sel:
                    if mode != "dark":
                        continue
                if ':not([data-theme="light"]):not([data-theme="dark"])' in sel:
                    if mode != "os_dark":
                        continue
                elif ':not([data-theme="light"])' in sel:
                    if mode == "light":
                        continue
                for k, v in props.items():
                    if k.startswith("--"):
                        vars_map[k] = v
                elem_rules.append((sel, props))
    return vars_map, elem_rules


def _resolve_svg_color(val: str | None, vars_map: dict[str, str]) -> str | None:
    if not val:
        return None
    val = val.strip()
    m = re.match(r"var\(\s*(--[-\w]+)(?:\s*,\s*([^)]+))?\s*\)", val)
    if m:
        resolved = vars_map.get(m.group(1), m.group(2) or "")
        return _resolve_svg_color(resolved, vars_map) if resolved else None
    return val if val.startswith("#") else None


def _match_svg_selector(sel: str, tag: str, attrib: dict[str, str]) -> bool:
    last = sel.split()[-1]
    if last.startswith("#ex-"):
        return False
    if last.startswith("."):
        return last[1:] in attrib.get("class", "").split()
    m = re.match(r'^([a-zA-Z]+)(?:\[([a-zA-Z-]+)="([^"]+)"\])?$', last)
    if not m or m.group(1) != tag:
        return False
    if m.group(2) is not None:
        return attrib.get(m.group(2), "").lower() == m.group(3).lower()
    return True


def _effective_svg_fill(
    tag: str,
    attrib: dict[str, str],
    vars_map: dict[str, str],
    elem_rules: list[tuple[str, dict[str, str]]],
    default_fill: str,
) -> str | None:
    raw_fill = attrib.get("fill")
    if raw_fill == "none":
        return None
    fill_val = _resolve_svg_color(raw_fill, vars_map) if raw_fill else None
    for sel, props in elem_rules:
        if "fill" in props and _match_svg_selector(sel, tag, attrib):
            if props["fill"].strip() == "none":
                fill_val = None
            else:
                c = _resolve_svg_color(props["fill"], vars_map)
                if c:
                    fill_val = c
    return fill_val or default_fill


def _evaluate_svg_text_contrasts(
    svg_str: str, css: str, mode: str, page_canvas: str
) -> list[tuple[float, str, str, str]]:
    vars_map, elem_rules = _extract_mode_css_rules(css, mode)
    default_text = _resolve_svg_color(vars_map.get("--ex-ink", "#131014"), vars_map) or "#131014"
    xml_in = (
        svg_str
        if "xmlns=" in svg_str
        else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    )
    root = ET.fromstring(xml_in)
    rects: list[tuple[float, float, float, float, str]] = []
    texts: list[tuple[float, float, str, str]] = []

    def walk(el: ET.Element, tx: float, ty: float, inherited_fill: str) -> None:
        tag = el.tag.split("}")[-1]
        dx, dy = _parse_translate(el.attrib.get("transform", ""))
        nx, ny = tx + dx, ty + dy
        cur_inh = inherited_fill
        if tag in ("g", "svg", "text"):
            ef = _effective_svg_fill(tag, el.attrib, vars_map, elem_rules, cur_inh)
            if ef:
                cur_inh = ef
        if tag == "rect":
            rf = _effective_svg_fill("rect", el.attrib, vars_map, elem_rules, "")
            if rf:
                rx = nx + float(el.attrib.get("x", "0"))
                ry = ny + float(el.attrib.get("y", "0"))
                rw = float(el.attrib.get("width", "0"))
                rh = float(el.attrib.get("height", "0"))
                rects.append((rx, ry, rx + rw, ry + rh, rf))
        elif tag == "text":
            px = nx + float(el.attrib.get("x", "0"))
            py = ny + float(el.attrib.get("y", "0"))
            tcontent = (el.text or "").strip()
            if tcontent:
                texts.append((px, py - 4.0, cur_inh, tcontent))
            for child in el:
                if child.tag.split("}")[-1] == "tspan":
                    cfill = (
                        _effective_svg_fill("tspan", child.attrib, vars_map, elem_rules, cur_inh)
                        or cur_inh
                    )
                    cx = nx + float(child.attrib.get("x", str(px - nx)))
                    cy = ny + float(child.attrib.get("y", str(py - ny)))
                    ctext = (child.text or "").strip()
                    if ctext:
                        texts.append((cx, cy - 4.0, cfill, ctext))
            return
        for child in el:
            walk(child, nx, ny, cur_inh)

    walk(root, 0.0, 0.0, default_text)
    results: list[tuple[float, str, str, str]] = []
    for px, py, fg, txt in texts:
        bg = page_canvas
        for x1, y1, x2, y2, rf in rects:
            if x1 - 4.0 <= px <= x2 + 4.0 and y1 - 6.0 <= py <= y2 + 4.0:
                bg = rf
        results.append((_contrast_ratio(fg, bg), fg, bg, txt))
    return results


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

    def test_04_svg_text_contrast_and_dark_mode_surface_parity(self) -> None:
        """Every SVG <text> and <tspan> across all 10 upgraded figures must maintain dark-mode
        contrast parity (no dark ink stranded over dark surfaces), and support.html
        #ex-support-safeguards must achieve >= 4.5:1 WCAG AA across all modes (>= 7.5:1 AAA on
        all dark cards, status pills, and bedrock bar) with zero hardcoded light divider/pill fills."""
        for rel_path, fig_id in TEN_UPGRADED_FIGURES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            fig_html = re.search(
                rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S
            ).group(1)
            css = re.search(r"<style>(.*?)</style>", fig_html, flags=re.S).group(1)
            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)

            for mode, canvas in (("light", "#FAF3EA"), ("dark", "#131014"), ("os_dark", "#FAF3EA")):
                for sidx, svg_str in enumerate(svgs):
                    for cr, fg, bg, txt in _evaluate_svg_text_contrasts(svg_str, css, mode, canvas):
                        if mode in ("dark", "os_dark") and _relative_luminance(bg) < 0.10:
                            min_dark = 7.5 if fig_id == "ex-support-safeguards" else 4.5
                            self.assertGreaterEqual(
                                cr,
                                min_dark,
                                f"{rel_path} #{fig_id} svg[{sidx}] [{mode}] dark-surface <text> contrast "
                                f"{cr:.2f}:1 < {min_dark:.1f}:1 (fg={fg} on bg={bg}, text={txt!r})",
                            )
                        if fig_id == "ex-support-safeguards":
                            self.assertGreaterEqual(
                                cr,
                                4.5,
                                f"support.html #ex-support-safeguards svg[{sidx}] [{mode}] <text> contrast "
                                f"{cr:.2f}:1 < 4.5:1 WCAG AA (fg={fg} on bg={bg}, text={txt!r})",
                            )

        support_raw = (CONTENT_DIR / "support.html").read_text(encoding="utf-8")
        sg_fig = re.search(
            r'<figure\b[^>]*id="ex-support-safeguards"[^>]*>(.*?)</figure>', support_raw, flags=re.S
        ).group(1)
        sg_svgs = "\n".join(re.findall(r"<svg\b[^>]*>.*?</svg>", sg_fig, flags=re.S))
        for hardcoded_light in (
            'stroke="#E1D3C0"',
            'fill="#EBF2EE"',
            'fill="#FDF3EE"',
            'fill="#5E564B"',
            'fill="#8A3B1C"',
        ):
            self.assertNotIn(
                hardcoded_light,
                sg_svgs,
                f"support.html #ex-support-safeguards SVG still contains hardcoded light {hardcoded_light}",
            )
        self.assertLess(
            _contrast_ratio("#5E564B", "#282432"),
            4.5,
            "Sanity check: #5E564B on #282432 must be caught as < 4.5:1 WCAG AA failure",
        )


if __name__ == "__main__":
    unittest.main()
