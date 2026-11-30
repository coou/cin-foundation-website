#!/usr/bin/env python3
"""Deterministic regression suite for D-2510 (`gemini-sitecritic`):
1. Restores opaque dark-mode SVG surface backing (`background: var(--ex-paper); border-radius: 12px;`)
   across all 32 conflict-free blog essays (`site/content/blog/*.html`) in both OS dark mode
   (`@media (prefers-color-scheme: dark)` `:root:not([data-theme="light"]) #<fig_id> svg`) and
   explicit `[data-theme="dark"]`, eliminating `1.12:1` cream-on-cream (`#EDE6DC` on `#FAF3EA`)
   legibility failures on unboxed wireframe SVGs while keeping default light and explicit
   `[data-theme="light"]` SVGs 100% unboxed (`background: transparent`, `0` `--ex-paper` DOM rects).
2. Preserves WCAG AAA `7.05:1` `<figcaption>` contrast (`#4D463D` on `--canvas: #FAF3EA`) and
   `#D8C8B2` outer figure dividers in OS dark mode (`:root:not([data-theme="light"]):not([data-theme="dark"])`)
   across all 32 conflict-free blog essays instead of washing captions out to `#A8A095` (`2.36:1`)
   or `#C2B8AC` (`1.77:1`) on `#FAF3EA` warm cream paper.
3. Verifies WCAG 2.2 relative-luminance contrast thresholds (`>= 7.0:1` primary ink and OS-dark
   `<figcaption>`, `>= 4.5:1` muted/signal/warn accents), guarded `:root:not([data-theme="light"])`
   selector hygiene, XML validity, and `>= 32` safety-paper count flexibility for Cohort B merges.
"""

from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
BLOG_DIR = CONTENT_DIR / "blog"
SAFETY_DIR = CONTENT_DIR / "labs" / "safety-papers"

THIRTY_TWO_CONFLICT_FREE_BLOG_SLUGS: tuple[str, ...] = (
    "beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society",
    "how-people-labs-governments-and-industry-can-win-on-an-open-ledger",
    "one-election-cycle-for-the-industrial-revolution",
    "testing-closed-ai-models-without-leaking-secrets",
    "the-king-lear-trap-why-flattery-is-not-loyalty",
    "when-an-ordinary-glitch-triggers-an-ai-meltdown",
    "when-saved-memories-slant-what-your-assistant-cites",
    "when-the-person-building-the-safeguards-tells-you-to-be-angry",
    "why-a-checked-proof-can-still-solve-the-wrong-problem",
    "why-a-chore-shortcut-should-not-become-a-standing-habit",
    "why-a-low-attack-score-can-hide-an-assistant-that-missed-the-trap",
    "why-a-polite-no-in-chat-does-not-stop-the-tools",
    "why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts",
    "why-a-shared-room-speaker-cannot-keep-your-secrets",
    "why-a-small-home-ai-needs-both-an-outer-lock-and-loyal-training",
    "why-ai-research-agents-crowd-onto-the-same-problems",
    "why-ai-safety-rules-do-not-need-a-private-cartel",
    "why-connected-toys-need-safety-proof-before-the-shelf",
    "why-digital-locks-on-personal-ai-must-be-replaceable",
    "why-downloaded-assistant-skills-need-a-sandbox",
    "why-faster-code-still-waits-on-the-test-bench",
    "why-field-crews-need-portable-edge-ai-with-a-proof-gate",
    "why-honest-practice-notes-beat-effort-badges",
    "why-real-photos-in-the-wrong-order-still-fool-an-ai-assistant",
    "why-safety-checks-must-open-the-attachments-and-lock-your-scorecard",
    "why-shared-ai-servers-leak-across-tenants",
    "why-showing-its-work-does-not-make-an-ai-honest",
    "why-workplace-ai-gateways-need-capability-leases-and-canary-traps",
    "why-your-ai-workspace-should-not-belong-to-the-model-vendor",
    "why-your-assistant-should-bargain-without-your-name-tag",
    "why-your-assistants-memory-needs-three-drawers",
    "why-your-clicks-are-not-your-wishes",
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


def _parse_custom_props(rule_body: str) -> dict[str, str]:
    return {
        m.group(1): m.group(2)
        for m in re.finditer(r"(--ex-[a-z0-9-]+)\s*:\s*(#[0-9A-Fa-f]{6})", rule_body)
    }


class Sitecritic32BlogOsDarkSvgSurfaceAndFigcaptionWcagTests(unittest.TestCase):
    def test_01_all_32_blog_essays_have_svg_dark_surface_backing_and_light_transparent_resets(self) -> None:
        self.assertEqual(len(THIRTY_TWO_CONFLICT_FREE_BLOG_SLUGS), 32)
        for slug in THIRTY_TWO_CONFLICT_FREE_BLOG_SLUGS:
            path = BLOG_DIR / f"{slug}.html"
            self.assertTrue(path.is_file(), f"Missing blog essay {slug}.html")
            raw = path.read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{slug} leaked Base Thesis")

            fig_m = re.search(r'<figure\b[^>]*\bid=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</figure>', raw)
            self.assertIsNotNone(fig_m, f"{slug} missing <figure id=...>")
            fig_id, fig_html = fig_m.group(1), fig_m.group(2)

            style_m = re.search(r"<style>([\s\S]*?)</style>", fig_html)
            self.assertIsNotNone(style_m, f"{slug} #{fig_id} missing <style>")
            style_css = style_m.group(1)

            for required in (
                f':root[data-theme="light"] #{fig_id} svg',
                f'[data-theme="light"] #{fig_id} svg',
                "background: transparent;",
                f':root[data-theme="dark"] #{fig_id} svg',
                f'[data-theme="dark"] #{fig_id} svg',
                "background: var(--ex-paper);",
                f':root:not([data-theme="light"]) #{fig_id} svg',
                f':root:not([data-theme="light"]):not([data-theme="dark"]) #{fig_id} figcaption',
            ):
                self.assertIn(required, style_css, f"{slug} #{fig_id} missing {required!r}")

            dark_blocks = _extract_prefers_dark_blocks(style_css)
            self.assertEqual(len(dark_blocks), 1, f"{slug} #{fig_id} expected exactly 1 prefers-dark block")
            bare_hits = re.findall(rf'(?<!\)\s)#{re.escape(fig_id)}\b', dark_blocks[0])
            self.assertEqual(bare_hits, [], f"{slug} #{fig_id} has unguarded prefers-dark selector: {bare_hits}")

            svgs = re.findall(r"<svg\b[^>]*>[\s\S]*?</svg>", fig_html)
            self.assertEqual(len(svgs), 2, f"{slug} #{fig_id} expected desktop + mobile SVGs")
            for svg_str in svgs:
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                ET.fromstring(xml_src)

    def test_02_wcag_luminance_contrast_across_light_os_dark_and_explicit_dark_states(self) -> None:
        # In default light and OS prefers-color-scheme: dark (without data-theme="dark"),
        # site.css keeps body --canvas at #FAF3EA.
        canvas_cream = "#FAF3EA"
        self.assertGreaterEqual(
            _contrast_ratio("#4D463D", canvas_cream),
            7.0,
            "OS-dark figcaption #4D463D on #FAF3EA must meet WCAG AAA >= 7.0:1",
        )

        for slug in THIRTY_TWO_CONFLICT_FREE_BLOG_SLUGS:
            raw = (BLOG_DIR / f"{slug}.html").read_text(encoding="utf-8")
            fig_m = re.search(r'<figure\b[^>]*\bid=["\']([^"\']+)["\'][^>]*>([\s\S]*?)</figure>', raw)
            fig_id, fig_html = fig_m.group(1), fig_m.group(2)
            style_css = re.search(r"<style>([\s\S]*?)</style>", fig_html).group(1)

            base_m = re.search(rf"(?<!\])\s*#{re.escape(fig_id)}\s*\{{([^}}]*)\}}", style_css)
            self.assertIsNotNone(base_m, f"{slug} missing base #{fig_id} block")
            light_props = _parse_custom_props(base_m.group(1))

            dark_m = re.search(
                rf':root\[data-theme="dark"\]\s*#{re.escape(fig_id)}\s*,\s*\[data-theme="dark"\]\s*#{re.escape(fig_id)}\s*\{{([^}}]*)\}}',
                style_css,
            )
            self.assertIsNotNone(dark_m, f"{slug} missing dark #{fig_id} block")
            dark_props = _parse_custom_props(dark_m.group(1))

            # Light state SVG contrast against #FAF3EA page canvas
            self.assertGreaterEqual(_contrast_ratio(light_props["--ex-ink"], canvas_cream), 12.0, slug)
            self.assertGreaterEqual(_contrast_ratio(light_props["--ex-muted"], canvas_cream), 4.5, slug)
            self.assertGreaterEqual(_contrast_ratio(light_props["--ex-signal"], canvas_cream), 7.0, slug)
            self.assertGreaterEqual(_contrast_ratio(light_props["--ex-warn"], canvas_cream), 4.5, slug)

            # OS-dark & explicit-dark SVG contrast against opaque svg { background: var(--ex-paper) }
            dark_bg = dark_props["--ex-paper"]
            self.assertGreaterEqual(_contrast_ratio(dark_props["--ex-ink"], dark_bg), 12.0, slug)
            self.assertGreaterEqual(_contrast_ratio(dark_props["--ex-muted"], dark_bg), 4.5, slug)
            self.assertGreaterEqual(_contrast_ratio(dark_props["--ex-signal"], dark_bg), 7.0, slug)
            self.assertGreaterEqual(_contrast_ratio(dark_props["--ex-warn"], dark_bg), 4.5, slug)

            # Verify OS-dark figcaption override locks #4D463D (>= 7.0:1 on #FAF3EA)
            os_fig_m = re.search(
                rf':root:not\(\[data-theme="light"\]\):not\(\[data-theme="dark"\]\)\s*#{re.escape(fig_id)}\s+figcaption\s*\{{([^}}]*)\}}',
                style_css,
            )
            self.assertIsNotNone(os_fig_m, f"{slug} missing OS-dark figcaption contrast lock")
            self.assertIn("color: #4D463D;", os_fig_m.group(1))

    def test_03_safety_paper_count_assertion_unblocks_cohort_b_merges(self) -> None:
        t2500_src = (
            SITE_DIR / "tests" / "test_sitecritic_32_safety_os_dark_simulations_and_blog_ctas.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn("self.assertEqual(len(safety_files), 32)", t2500_src)
        self.assertIn("self.assertGreaterEqual(len(safety_files), 32)", t2500_src)
        safety_files = [p for p in SAFETY_DIR.glob("*.html") if p.name != "index.html"]
        self.assertGreaterEqual(len(safety_files), 32)


if __name__ == "__main__":
    unittest.main()
