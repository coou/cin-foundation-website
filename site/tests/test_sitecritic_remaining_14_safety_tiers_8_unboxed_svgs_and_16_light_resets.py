#!/usr/bin/env python3
"""Deterministic regression suite for D-2488 (`gemini-sitecritic`):
1. Complete 32/32 (100%) three-tier dark surface separation (`#FAF3EA -> #18161E` canvas,
   `#FFFDF9 -> #221F2A` primary card, `#F4EBDD -> #292534` accent/nested card), explicit
   `:root[data-theme="light"]` `rect[fill]` resets, clean breadcrumb links,
   and structured forward `.cta-row` journey links across the 14 remaining safety-institute
   technical papers (`site/content/labs/safety-papers/*.html`).
2. Unboxed Spec 05 SVG parity (`0` `rect[fill*="var(--ex-paper"]`), symmetric
   `:root[data-theme="light"]` / `[data-theme="light"]` and `:root[data-theme="dark"]` /
   `[data-theme="dark"]` resets, guarded `:root:not([data-theme="light"])` dark-OS scoping,
   dual desktop/mobile SVGs (`<= 310px` mobile bounds), and valid XML across 8 conflict-free blog essays.
3. Symmetric light-toggle and dark-toggle specificity parity across 16 conflict-free blog and lab
   pages (`15` blog essays + `labs/scenario-2035.html` three-tier hinge separation).
"""

from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

REMAINING_14_SAFETY_SLUGS: tuple[str, ...] = (
    "anu-hmi",
    "cip",
    "conjecture",
    "friston-ucl",
    "future-of-life",
    "georgetown-cset",
    "kaist-anthropocentric",
    "krueger-lab",
    "levin-lab-tufts",
    "pku-alignment",
    "plurality-institute",
    "rand-meselson",
    "santa-fe-institute",
    "securedna",
)

EIGHT_UNBOXED_BLOG_CASES: tuple[tuple[str, str], ...] = (
    ("blog/beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html", "ex-dystopian-offramp"),
    ("blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html", "ex-open-ledger-transition"),
    ("blog/one-election-cycle-for-the-industrial-revolution.html", "ex-election-cycle-clock"),
    ("blog/the-king-lear-trap-why-flattery-is-not-loyalty.html", "ex-king-lear-leverage"),
    ("blog/when-the-person-building-the-safeguards-tells-you-to-be-angry.html", "ex-safeguards-town-dam"),
    ("blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html", "ex-scoped-memory-resolution"),
    ("blog/why-downloaded-assistant-skills-need-a-sandbox.html", "ex-skill-sandbox-gate"),
    ("blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html", "ex-attachment-parity-scorecard-locks"),
)

SIXTEEN_LIGHT_TOGGLE_CASES: tuple[tuple[str, str], ...] = (
    ("blog/testing-closed-ai-models-without-leaking-secrets.html", "ex-double-blind-enclave"),
    ("blog/when-an-ordinary-glitch-triggers-an-ai-meltdown.html", "ex-glitch-circuit-breaker"),
    ("blog/why-a-checked-proof-can-still-solve-the-wrong-problem.html", "ex-proof-translation-gap"),
    ("blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html", "ex-rehearsal-diff-airlock"),
    ("blog/why-a-shared-room-speaker-cannot-keep-your-secrets.html", "ex-room-speaker-boundary"),
    ("blog/why-a-small-home-ai-needs-both-an-outer-lock-and-loyal-training.html", "ex-outer-lock-loyalty"),
    ("blog/why-ai-research-agents-crowd-onto-the-same-problems.html", "ex-research-crowding-registry"),
    ("blog/why-digital-locks-on-personal-ai-must-be-replaceable.html", "ex-replaceable-ai-locks"),
    ("blog/why-faster-code-still-waits-on-the-test-bench.html", "ex-test-bench-bottleneck"),
    ("blog/why-field-crews-need-portable-edge-ai-with-a-proof-gate.html", "ex-portable-edge-proof-gate"),
    ("blog/why-honest-practice-notes-beat-effort-badges.html", "ex-practice-notes-and-taste-logs"),
    ("blog/why-real-photos-in-the-wrong-order-still-fool-an-ai-assistant.html", "ex-montage-sequence-provenance"),
    ("blog/why-shared-ai-servers-leak-across-tenants.html", "ex-shared-server-isolation"),
    ("blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html", "ex-workplace-gateway-leases"),
    ("blog/why-your-ai-workspace-should-not-belong-to-the-model-vendor.html", "ex-portable-workspace-boundary"),
    ("labs/scenario-2035.html", "ex-scenario-2035-hinge"),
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


class SitecriticRemaining14SafetyTiers8UnboxedSvgsAnd16LightResetsTests(unittest.TestCase):
    def test_all_32_safety_papers_have_three_tier_dark_surfaces_light_resets_and_forward_ctas(self) -> None:
        safety_dir = CONTENT_DIR / "labs" / "safety-papers"
        all_safety_files = sorted(p for p in safety_dir.glob("*.html") if p.name != "index.html")
        self.assertGreaterEqual(len(all_safety_files), 32)
        for slug in REMAINING_14_SAFETY_SLUGS:
            self.assertTrue((safety_dir / f"{slug}.html").is_file(), f"Missing safety paper {slug}.html")

        for path in all_safety_files:
            slug = path.stem
            fig_id = f"ex-saf-{slug}"
            raw = path.read_text(encoding="utf-8")
            self.assertNotIn("prefers-color-scheme: dark", raw, f"{path.name} must use explicit data-theme selectors")
            self.assertNotIn("base thesis", raw.lower(), f"{path.name} leaked Base Thesis label")
            self.assertIn('href="/labs/"', raw, f"{path.name} missing /labs/ breadcrumb link")
            if slug in REMAINING_14_SAFETY_SLUGS:
                self.assertIn('<a href="/labs/">All Interactive Labs</a>', raw, f"{path.name} has untrimmed breadcrumb text")

            style_m = re.search(r"<style>(.*?)</style>", raw, flags=re.S)
            self.assertIsNotNone(style_m, f"{path.name} missing <style>")
            style_css = style_m.group(1)

            for snippet in (
                f':root[data-theme="light"] #{fig_id} rect[fill="#FAF3EA"]',
                f':root[data-theme="light"] #{fig_id} rect[fill="#FFFDF9"]',
                f':root[data-theme="light"] #{fig_id} rect[fill="#F4EBDD"]',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#FAF3EA"]',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#FFFDF9"]',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#F4EBDD"]',
                "fill: #18161E;",
                "fill: #221F2A;",
                "fill: #292534;",
            ):
                self.assertIn(snippet, style_css, f"{path.name} missing three-tier surface rule {snippet!r}")

            cta_m = re.search(r'<div class="cta-row">(.*?)</div>', raw, flags=re.S)
            self.assertIsNotNone(cta_m, f"{path.name} missing forward .cta-row")
            for href in ("/labs/lab-overlays/", "/labs/cin-evals/", "/labs/shared-horizon/"):
                self.assertIn(f'href="{href}"', cta_m.group(1), f"{path.name} .cta-row missing {href}")

    def test_eight_conflict_free_blog_essays_have_unboxed_svgs_and_guarded_theme_parity(self) -> None:
        for rel, fig_id in EIGHT_UNBOXED_BLOG_CASES:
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

            for required_sel in (
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "max-width: 640px",
                "max-width: 600px",
            ):
                self.assertIn(required_sel, style_css, f"{rel} missing {required_sel}")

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

            mobile_src = (
                svgs[1]
                if "xmlns=" in svgs[1]
                else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            mobile_root = ET.fromstring(mobile_src)
            for el in mobile_root.iter():
                if el.tag.endswith("rect") and "width" in el.attrib:
                    x = float(el.attrib.get("x", "0"))
                    w = float(el.attrib["width"])
                    self.assertLessEqual(x + w, 310.0, f"{rel} #{fig_id} mobile rect right edge {x + w} > 310px")

    def test_sixteen_conflict_free_pages_have_symmetric_light_and_dark_theme_resets(self) -> None:
        for rel, fig_id in SIXTEEN_LIGHT_TOGGLE_CASES:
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

            for required_sel in (
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "max-width: 640px",
                "max-width: 600px",
            ):
                self.assertIn(required_sel, style_css, f"{rel} missing {required_sel}")

            dark_blocks = _extract_prefers_dark_blocks(style_css)
            self.assertTrue(dark_blocks, f"{rel} #{fig_id} missing prefers-color-scheme: dark block")
            for blk in dark_blocks:
                bare_hits = re.findall(rf'(?<!\)\s)#{re.escape(fig_id)}\b', blk)
                self.assertEqual(bare_hits, [], f"{rel} #{fig_id} has unguarded prefers-dark selector: {bare_hits}")

            if rel == "labs/scenario-2035.html":
                for tier_rule in ("fill: #18161E;", "fill: #221F2A;", "fill: #292534;"):
                    self.assertIn(tier_rule, style_css, f"scenario-2035.html missing {tier_rule}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel} #{fig_id} must contain desktop + mobile SVGs")
            for svg_str in svgs:
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                ET.fromstring(xml_src)


if __name__ == "__main__":
    unittest.main()
