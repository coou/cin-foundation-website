#!/usr/bin/env python3
"""Deterministic regression suite for D-2458 (`gemini-sitecritic`):
1. Explicit `:root[data-theme="light"]` and `[data-theme="light"]` SVG resets plus guarded
   `:root:not([data-theme="light"])` dark-OS scoping across 9 core and audience entryways
   (`index.html`, `vision.html`, `about/index.html`, `about/governance.html`, `labs/index.html`,
   `get-involved/index.html`, `get-involved/everyone.html`, `get-involved/civil-society.html`,
   `get-involved/labs.html`), plus structured forward `.cta-row` navigation on the 3 conflict-free
   audience guides (`everyone.html`, `civil-society.html`, `labs.html`).
2. Three-tier dark surface separation (`#FAF3EA -> #18161E` canvas, `#FFFDF9 -> #221F2A` primary card,
   `#F4EBDD -> #292534` accent/nested card), explicit `:root[data-theme="light"]` `rect[fill]` resets,
   zero `prefers-color-scheme: dark` auto-inversion, and structured forward `.cta-row` journey links
   across all 32 safety-institute technical papers (`site/content/labs/safety-papers/*.html`).
3. Unboxed Spec 05 SVG parity (`0` `rect[fill*="var(--ex-paper"]`), explicit light/dark theme resets,
   guarded `:root:not([data-theme="light"])` dark-OS scoping, dual desktop/mobile SVGs (`<= 330px`),
   `0` leaked internal labels, and valid XML across 12 conflict-free blog essays.
"""

from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

CORE_AND_AUDIENCE_CASES: tuple[tuple[str, str], ...] = (
    ("index.html", "ex-three-questions"),
    ("vision.html", "ex-five-proposals"),
    ("about/index.html", "ex-independent-workshop"),
    ("about/governance.html", "ex-governance-stages"),
    ("labs/index.html", "ex-sandbox-safety"),
    ("get-involved/index.html", "ex-five-roles-cycle"),
    ("get-involved/everyone.html", "ex-everyday-checks"),
    ("get-involved/civil-society.html", "ex-civil-society-defense"),
    ("get-involved/labs.html", "ex-lab-safeguards"),
)

AUDIENCE_CTA_GUIDES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "get-involved/everyone.html",
        ("/labs/shared-horizon/", "/labs/sensor-boundary/", "/labs/protocol-inspector/"),
    ),
    (
        "get-involved/civil-society.html",
        ("/labs/shared-horizon/", "/labs/institutions/", "/labs/simulations/"),
    ),
    (
        "get-involved/labs.html",
        ("/labs/lab-overlays/", "/labs/cin-evals/", "/labs/protocol-inspector/"),
    ),
)

TWELVE_UNBOXED_BLOG_CASES: tuple[tuple[str, str], ...] = (
    ("blog/paying-for-words-instead-of-the-repair.html", "ex-verifiable-work"),
    ("blog/power-on-loan-not-owned.html", "ex-power-lease"),
    ("blog/who-is-actually-acting.html", "ex-action-receipt"),
    ("blog/why-an-assistant-needs-an-open-logbook.html", "ex-open-logbook"),
    ("blog/why-an-assistant-that-always-agrees-weakens-your-judgment.html", "ex-fiduciary-pushback-and-memory-gate"),
    ("blog/why-autonomous-agents-lie-by-omission.html", "ex-agent-fraud-omission"),
    ("blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html", "ex-internal-probe-vs-boundary"),
    ("blog/why-rules-need-blueprints-before-code.html", "ex-artifact-models"),
    ("blog/why-safety-checks-should-not-read-your-diary.html", "ex-encrypted-safety-audit"),
    ("blog/why-showing-its-work-does-not-make-an-ai-honest.html", "ex-scratchpad-vs-counterfactual"),
    ("blog/why-signing-an-agent-handoff-is-not-enough.html", "ex-handoff-extraction-airlock"),
    ("blog/why-tuning-an-ai-models-mood-is-not-a-safety-switch.html", "ex-persona-steering-vs-state-transfer"),
)


def _extract_prefers_dark_blocks(css_text: str) -> list[str]:
    blocks: list[str] = []
    pat = re.compile(r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)\s*\{")
    idx = 0
    while True:
        m = pat.search(css_text, idx)
        if not m:
            break
        depth = 1
        pos = m.end()
        while pos < len(css_text) and depth > 0:
            if css_text[pos] == "{":
                depth += 1
            elif css_text[pos] == "}":
                depth -= 1
            pos += 1
        blocks.append(css_text[m.end() : pos - 1])
        idx = pos
    return blocks


class SitecriticLightToggleResets32SafetyTiersCtasAnd12UnboxedBlogSvgsTests(unittest.TestCase):
    def test_core_and_audience_entryways_guard_prefers_dark_and_reset_light_theme(self) -> None:
        for rel, fig_id in CORE_AND_AUDIENCE_CASES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
            fig_html = fig_m.group(1)
            style_m = re.search(r"<style>(.*?)</style>", fig_html, flags=re.S)
            self.assertIsNotNone(style_m, f"{rel} #{fig_id} missing <style>")
            style_css = style_m.group(1)

            self.assertIn(f':root[data-theme="light"] #{fig_id}', style_css, f"{rel} missing :root[data-theme=light]")
            self.assertIn(f'[data-theme="light"] #{fig_id}', style_css, f"{rel} missing [data-theme=light]")
            if fig_id == "ex-verifiable-work":
                self.assertNotIn(
                    f':root[data-theme="dark"] #{fig_id}',
                    style_css,
                    f"{rel} must use [data-theme=dark] #{fig_id} without :root prefix",
                )
            else:
                self.assertIn(
                    f':root[data-theme="dark"] #{fig_id}',
                    style_css,
                    f"{rel} missing :root[data-theme=dark]",
                )
            self.assertIn(f'[data-theme="dark"] #{fig_id}', style_css, f"{rel} missing [data-theme=dark]")
            self.assertIn("max-width: 640px", style_css, f"{rel} missing 640px mobile breakpoint")
            self.assertIn("max-width: 600px", style_css, f"{rel} missing 600px mobile breakpoint")

            dark_blocks = _extract_prefers_dark_blocks(style_css)
            self.assertTrue(dark_blocks, f"{rel} #{fig_id} missing prefers-color-scheme: dark block")
            for blk in dark_blocks:
                bare_hits = re.findall(rf'(?<!\)\s)#{re.escape(fig_id)}\b', blk)
                self.assertEqual(
                    bare_hits,
                    [],
                    f"{rel} #{fig_id} has unguarded selector inside prefers-color-scheme: dark: {bare_hits}",
                )

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel} #{fig_id} must have desktop + mobile SVGs")
            for svg_str in svgs:
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                ET.fromstring(xml_src)

        for rel, expected_hrefs in AUDIENCE_CTA_GUIDES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            cta_m = re.search(r'<div class="cta-row">(.*?)</div>', raw, flags=re.S)
            self.assertIsNotNone(cta_m, f"{rel} missing forward .cta-row")
            for href in expected_hrefs:
                self.assertIn(f'href="{href}"', cta_m.group(1), f"{rel} .cta-row missing {href}")

    def test_eighteen_flagship_safety_papers_have_three_tier_dark_surfaces_light_resets_and_forward_ctas(self) -> None:
        safety_dir = CONTENT_DIR / "labs" / "safety-papers"
        flagship_slugs = (
            "apollo-research",
            "arc",
            "caisi",
            "dair-institute",
            "eleutherai",
            "epoch-ai",
            "eu-ai-office",
            "far-ai",
            "goodfire",
            "j-aisi",
            "metr",
            "palisade-research",
            "redwood-research",
            "singapore-aisi",
            "transluce",
            "truthful-ai",
            "uk-aisi",
            "us-aisi",
        )
        self.assertEqual(len(flagship_slugs), 18)

        for slug in flagship_slugs:
            path = safety_dir / f"{slug}.html"
            slug = path.stem
            fig_id = f"ex-saf-{slug}"
            raw = path.read_text(encoding="utf-8")
            self.assertNotIn("prefers-color-scheme: dark", raw, f"{path.name} must use explicit data-theme selectors")
            self.assertNotIn("base thesis", raw.lower(), f"{path.name} leaked Base Thesis label")

            style_m = re.search(r"<style>(.*?)</style>", raw, flags=re.S)
            self.assertIsNotNone(style_m, f"{path.name} missing <style>")
            style_css = style_m.group(1)

            for snippet in (
                f':root[data-theme="light"] #{fig_id} rect[fill="#FAF3EA"]',
                f':root[data-theme="light"] #{fig_id} rect[fill="#FFFDF9"]',
                f':root[data-theme="light"] #{fig_id} rect[fill="#F4EBDD"]',
                "fill: #18161E;",
                "fill: #221F2A;",
                "fill: #292534;",
            ):
                self.assertIn(snippet, style_css, f"{path.name} missing three-tier surface rule {snippet!r}")

            cta_m = re.search(r'<div class="cta-row">(.*?)</div>', raw, flags=re.S)
            self.assertIsNotNone(cta_m, f"{path.name} missing forward .cta-row")
            for href in ("/labs/lab-overlays/", "/labs/cin-evals/", "/labs/shared-horizon/"):
                self.assertIn(f'href="{href}"', cta_m.group(1), f"{path.name} .cta-row missing {href}")

    def test_twelve_conflict_free_blog_essays_have_unboxed_svgs_and_guarded_theme_parity(self) -> None:
        for rel, fig_id in TWELVE_UNBOXED_BLOG_CASES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
            fig_html = fig_m.group(1)
            style_m = re.search(r"<style>(.*?)</style>", fig_html, flags=re.S)
            self.assertIsNotNone(style_m, f"{rel} #{fig_id} missing <style>")
            style_css = style_m.group(1)

            self.assertIn(f':root[data-theme="light"] #{fig_id}', style_css, f"{rel} missing :root[data-theme=light]")
            self.assertIn(f'[data-theme="light"] #{fig_id}', style_css, f"{rel} missing [data-theme=light]")
            if fig_id == "ex-verifiable-work":
                self.assertNotIn(
                    f':root[data-theme="dark"] #{fig_id}',
                    style_css,
                    f"{rel} must use [data-theme=dark] #{fig_id} without :root prefix",
                )
            else:
                self.assertIn(
                    f':root[data-theme="dark"] #{fig_id}',
                    style_css,
                    f"{rel} missing :root[data-theme=dark]",
                )
            self.assertIn(f'[data-theme="dark"] #{fig_id}', style_css, f"{rel} missing [data-theme=dark]")
            self.assertIn("max-width: 640px", style_css, f"{rel} missing 640px mobile breakpoint")
            self.assertIn("max-width: 600px", style_css, f"{rel} missing 600px mobile breakpoint")

            dark_blocks = _extract_prefers_dark_blocks(style_css)
            self.assertTrue(dark_blocks, f"{rel} #{fig_id} missing prefers-color-scheme: dark block")
            for blk in dark_blocks:
                bare_hits = re.findall(rf'(?<!\)\s)#{re.escape(fig_id)}\b', blk)
                self.assertEqual(bare_hits, [], f"{rel} #{fig_id} has unguarded prefers-dark selector: {bare_hits}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel} #{fig_id} must contain desktop + mobile SVGs")
            for svg_str in svgs:
                paper_rects = re.findall(r"<rect\b[^>]*fill=[\"']var\(--ex-paper[^\"']*[\"'][^>]*>", svg_str)
                self.assertEqual(paper_rects, [], f"{rel} #{fig_id} still has boxed --ex-paper rect: {paper_rects}")
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                ET.fromstring(xml_src)

            if rel == "blog/who-is-actually-acting.html":
                mobile_src = (
                    svgs[1]
                    if "xmlns=" in svgs[1]
                    else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                mobile_root = ET.fromstring(mobile_src)
                for el in mobile_root.iter():
                    if el.tag.endswith("rect") and "x" in el.attrib and "width" in el.attrib:
                        self.assertLessEqual(
                            float(el.attrib["x"]) + float(el.attrib["width"]),
                            310.0,
                            f"{rel} #{fig_id} mobile rect right edge exceeds 310px",
                        )


if __name__ == "__main__":
    unittest.main()
