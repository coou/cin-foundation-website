#!/usr/bin/env python3
"""Deterministic regression suite for D-2500 (`gemini-sitecritic`):
1. `/labs/simulations/` (`site/content/labs/simulations.html`) hoisted shared `#sim-dot-grid`
   pattern outside `#sim-panel-maint` and `.diagram-desktop` with opaque `.sim-grid-base`
   (`#FAF3EA` light / `#18161E` dark), `rect[stroke="#1F6B4E"] -> #8FD4B6` legend swatch border
   contrast, preserved `#5E564B` figcaption contrast on `--canvas: #FAF3EA` in OS dark mode,
   and explicit `:root[data-theme="light"]` SVG resets.
2. OS dark-mode `<figcaption>` contrast protection (`--ex-muted` never washed out to `#A8A095`
   on transparent `<figure>` over `--canvas: #FAF3EA`) across the 5 conflict-free Tier-1 flagship
   lab papers (`anthropic`, `deepseek`, `google-deepmind`, `openai`, `safe-superintelligence`)
   and `/labs/scenario-2035/` (`#ex-scenario-2035-hinge`), while preserving full explicit
   `[data-theme="dark"]` parity across all 32 safety-institute technical papers.
3. `#ex-rehearsal-diff-airlock` (`why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html`)
   symmetric light/dark SVG border stroke parity (`#D8C8B2 -> #322E3D`, `#1F6B4E -> #8FD4B6`)
   plus grammatical `Related essays:` sentences (zero period-separated lowercase fragments) and
   structured forward `.cta-row` journey buttons across all 30 conflict-free blog essays.
"""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
SAFETY_DIR = CONTENT_DIR / "labs" / "safety-papers"

FIVE_FLAGSHIP_LAB_SLUGS: tuple[str, ...] = (
    "anthropic",
    "deepseek",
    "google-deepmind",
    "openai",
    "safe-superintelligence",
)

THIRTY_CONFLICT_FREE_BLOG_SLUGS: tuple[str, ...] = (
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
    "why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts",
    "why-a-shared-room-speaker-cannot-keep-your-secrets",
    "why-a-small-home-ai-needs-both-an-outer-lock-and-loyal-training",
    "why-ai-research-agents-crowd-onto-the-same-problems",
    "why-ai-safety-rules-do-not-need-a-private-cartel",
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


class SitecriticSimulationsFigcaptionAndThirtyBlogCtasTests(unittest.TestCase):
    def test_01_simulations_hoisted_dot_grid_dark_base_and_swatch_stroke_parity(self) -> None:
        sim_path = CONTENT_DIR / "labs" / "simulations.html"
        raw = sim_path.read_text(encoding="utf-8")
        style_m = re.search(r"<style>(.*?)</style>", raw, flags=re.S)
        self.assertIsNotNone(style_m, "simulations.html missing <style>")
        style_css = style_m.group(1)

        for required in (
            ".sim-viz-col figure.explainer .sim-grid-base",
            ':root[data-theme="light"] .sim-viz-col figure.explainer .sim-grid-base',
            ':root[data-theme="light"] .sim-viz-col figure.explainer rect[stroke="#1F6B4E"]',
            ':root:not([data-theme="light"]) .sim-viz-col figure.explainer .sim-grid-base { fill: #18161E; }',
            ':root:not([data-theme="light"]) .sim-viz-col figure.explainer rect[stroke="#1F6B4E"] { stroke: #8FD4B6; }',
            '[data-theme="dark"] .sim-viz-col figure.explainer .sim-grid-base { fill: #18161E; }',
            '[data-theme="dark"] .sim-viz-col figure.explainer rect[stroke="#1F6B4E"] { stroke: #8FD4B6; }',
        ):
            self.assertIn(required, style_css, f"simulations.html missing {required!r}")

        dark_blocks = _extract_prefers_dark_blocks(style_css)
        self.assertEqual(len(dark_blocks), 1)
        self.assertNotIn("figcaption", dark_blocks[0], "simulations.html prefers-dark must keep #5E564B figcaption on #FAF3EA")

        patterns = re.findall(r'<pattern\b[^>]*id="sim-dot-grid[^"]*"[^>]*>(.*?)</pattern>', raw, flags=re.S)
        self.assertEqual(len(patterns), 1, "Expected shared top-level sim-dot-grid pattern")
        self.assertIn('class="sim-grid-base"', patterns[0], "sim-dot-grid pattern must include opaque .sim-grid-base rect")

        maint_idx = raw.index('id="sim-panel-maint"')
        pat_idx = raw.index('id="sim-dot-grid"')
        self.assertLess(pat_idx, maint_idx, "#sim-dot-grid must be defined above #sim-panel-maint so hidden panels and mobile SVGs render it")

        for svg_str in re.findall(r"<svg\b[^>]*>.*?</svg>", raw, flags=re.S):
            xml_src = (
                svg_str
                if "xmlns=" in svg_str
                else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            ET.fromstring(xml_src)

    def test_02_flagship_lab_papers_scenario2035_and_32_safety_figcaption_contrast_parity(self) -> None:
        cases = [(f"labs/lab-papers/{s}.html", f"ex-lp-{s}") for s in FIVE_FLAGSHIP_LAB_SLUGS] + [
            ("labs/scenario-2035.html", "ex-scenario-2035-hinge")
        ]
        for rel, fig_id in cases:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis")
            fig_m = re.search(rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
            style_css = re.search(r"<style>(.*?)</style>", fig_m.group(1), flags=re.S).group(1)
            dark_blocks = _extract_prefers_dark_blocks(style_css)
            self.assertEqual(len(dark_blocks), 1, f"{rel} missing prefers-dark block")
            self.assertNotIn(
                "--ex-muted: #A8A095",
                dark_blocks[0],
                f"{rel} prefers-dark must not wash out transparent figcaption to #A8A095 on #FAF3EA cream",
            )
            self.assertIn(f':root[data-theme="dark"] #{fig_id}', style_css)
            self.assertIn("--ex-muted: #A8A095", style_css)

        safety_files = sorted(p for p in SAFETY_DIR.glob("*.html") if p.name != "index.html")
        self.assertGreaterEqual(len(safety_files), 32)
        for sp in safety_files:
            sraw = sp.read_text(encoding="utf-8")
            self.assertNotIn("prefers-color-scheme: dark", sraw)
            self.assertIn(f':root[data-theme="dark"] #ex-saf-{sp.stem}', sraw)
            self.assertIn(f':root[data-theme="light"] #ex-saf-{sp.stem}', sraw)

    def test_03_rehearsal_svg_strokes_and_thirty_blog_forward_ctas_and_grammar(self) -> None:
        reh = (CONTENT_DIR / "blog" / "why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html").read_text(encoding="utf-8")
        for token in (
            ':root[data-theme="light"] #ex-rehearsal-diff-airlock rect[fill="#F3E8D8"]',
            "stroke: #1F6B4E;",
            ':root:not([data-theme="light"]) #ex-rehearsal-diff-airlock line[stroke="#D8C8B2"]',
            ':root[data-theme="dark"] #ex-rehearsal-diff-airlock line[stroke="#D8C8B2"]',
        ):
            self.assertIn(token, reh, f"why-a-rehearsal-copy missing {token!r}")

        for slug in THIRTY_CONFLICT_FREE_BLOG_SLUGS:
            path = CONTENT_DIR / "blog" / f"{slug}.html"
            raw = path.read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{slug} leaked Base Thesis")
            self.assertIn('<div class="cta-row">', raw, f"{slug} missing forward .cta-row")
            cta_m = re.search(r'<div class="cta-row">(.*?)</div>', raw, flags=re.S)
            self.assertIsNotNone(cta_m, f"{slug} malformed .cta-row")
            cta_hrefs = re.findall(r'href=["\']([^"\']+)["\']', cta_m.group(1))
            self.assertGreaterEqual(len(cta_hrefs), 2, f"{slug} .cta-row must provide >= 2 forward links")
            self.assertTrue(
                any(h.startswith("/labs/") for h in cta_hrefs),
                f"{slug} .cta-row must link into an interactive /labs/ workbench: {cta_hrefs}",
            )

            muted_m = re.search(r'<p class="muted">(.*?)</p>', raw, flags=re.S)
            if muted_m:
                self.assertNotIn("</a>. <a", muted_m.group(1), f"{slug} muted related-essays still has period-chopped link fragments")
                muted_plain = html.unescape(re.sub(r"<[^>]+>", "", muted_m.group(1))).strip()
                bad_frag = re.findall(r"\.\s+[a-z]", muted_plain)
                self.assertEqual(bad_frag, [], f"{slug} muted related-essays has lowercase sentence fragment: {muted_plain!r}")

            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain_all = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
            self.assertNotIn("—", plain_all, f"{slug} contains em-dash")

            lengths: list[int] = []
            for p_html in re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S):
                p_clean = html.unescape(
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p_html, flags=re.S)))
                ).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{slug} sentence > 35 words ({len(words)}): {sent}")
            self.assertLessEqual(statistics.median(lengths), 20.0, f"{slug} median sentence > 20 words")


if __name__ == "__main__":
    unittest.main()
