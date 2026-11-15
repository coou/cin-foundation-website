#!/usr/bin/env python3
"""Deterministic verification suite for Site Critic craft, practice, and personal-agency UX upgrades (D-1764).

Verifies:
- Dual responsive desktop/mobile SVGs (.diagram-desktop + .diagram-mobile) across all 6 essays
- Strict >= 11px SVG font-size floor across desktop and mobile diagrams
- Dark-mode CSS custom properties (@media (prefers-color-scheme: dark)) and .ex-spec-grid
- Preservation of interactive progressive-enhancement DOM IDs in site.js
- Differentiation of keeping-the-craft-dropping-the-chores and why-practicing-without-an-assistant-protects-your-judgment (< 0.20 Jaccard overlap)
- Inbound/outbound body cross-links (zero dead ends) and five-primitive grounding with zero internal label leaks
"""

from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_ROOT / "content" / "blog"

TARGET_ESSAYS = {
    "keeping-the-craft-dropping-the-chores.html": "ex-craft-vs-chores",
    "why-practicing-without-an-assistant-protects-your-judgment.html": "ex-cognitive-autonomy",
    "teaching-an-assistant-step-by-step.html": "ex-step-dpo",
    "taking-back-your-recommendation-profile.html": "ex-profile-portability",
    "quests-not-feeds.html": "ex-quests-not-feeds",
    "keeping-the-story-behind-what-we-build.html": "ex-cognitive-tours",
}

SVG_RE = re.compile(r"(<svg\b[^>]*>.*?</svg>)", re.S)
FONT_SIZE_RE = re.compile(r'\bfont-size=["\']([0-9]+(?:\.[0-9]+)?)["\']')


class SiteCriticCraftAgencyMobileUxTests(unittest.TestCase):
    def test_all_six_essays_have_dual_responsive_svgs_and_dark_mode(self):
        for filename, fig_id in TARGET_ESSAYS.items():
            path = BLOG_DIR / filename
            self.assertTrue(path.exists(), f"Missing essay: {path}")
            content = path.read_text(encoding="utf-8")

            self.assertIn(f'id="{fig_id}"', content, f"{filename} missing figure #{fig_id}")
            self.assertIn("prefers-color-scheme: dark", content, f"{filename} missing dark-mode CSS")
            self.assertIn("--ex-paper:", content, f"{filename} missing --ex-paper custom property")
            self.assertIn("--ex-signal:", content, f"{filename} missing --ex-signal custom property")
            self.assertIn('class="diagram-desktop"', content, f"{filename} missing .diagram-desktop SVG")
            self.assertIn('class="diagram-mobile"', content, f"{filename} missing .diagram-mobile SVG")
            self.assertIn('class="ex-spec-grid"', content, f"{filename} missing .ex-spec-grid summary")

            svgs = SVG_RE.findall(content)
            self.assertEqual(len(svgs), 2, f"Expected 2 SVGs (desktop + mobile) in {filename}, got {len(svgs)}")
            for svg in svgs:
                root = ET.fromstring(svg)
                self.assertEqual(root.tag.split("}")[-1], "svg")

    def test_svg_font_size_floor_at_least_11px(self):
        for filename in TARGET_ESSAYS:
            path = BLOG_DIR / filename
            content = path.read_text(encoding="utf-8")
            for svg in SVG_RE.findall(content):
                sizes = [float(val) for val in FONT_SIZE_RE.findall(svg)]
                self.assertTrue(sizes, f"No font-size attributes found in SVG of {filename}")
                for sz in sizes:
                    self.assertGreaterEqual(
                        sz,
                        11.0,
                        f"Font size {sz}px in {filename} violates >= 11px readability floor",
                    )

    def test_interactive_dom_ids_preserved_and_unique(self):
        expected_ids = {
            "taking-back-your-recommendation-profile.html": [
                "ex-profile-toggle",
                "ex-profile-status",
                "ex-profile-left-card",
                "ex-profile-right-card",
            ],
            "quests-not-feeds.html": [
                "ex-quests-toggle",
                "ex-quests-status",
                "ex-quests-left-panel",
                "ex-quests-right-panel",
                "ex-quest-mark-1",
                "ex-quest-mark-2",
                "ex-quest-mark-3",
                "ex-quest-text-1",
                "ex-quest-text-2",
                "ex-quest-text-3",
                "ex-quest-banner-title",
                "ex-quest-bottom-badge",
            ],
            "keeping-the-story-behind-what-we-build.html": [
                "ex-tour-inspect-btn",
                "ex-tour-status",
                "ex-tour-btn-text",
                "ex-tour-row-1",
                "ex-tour-row-2",
                "ex-tour-row-3",
                "ex-tour-row-4",
            ],
        }
        for filename, ids in expected_ids.items():
            content = (BLOG_DIR / filename).read_text(encoding="utf-8")
            for dom_id in ids:
                count = len(re.findall(rf'\bid=["\']{re.escape(dom_id)}["\']', content))
                self.assertEqual(
                    count,
                    1,
                    f"Expected exactly 1 occurrence of id='{dom_id}' in {filename}, found {count}",
                )

    def test_craft_and_practice_frontmatter_differentiation(self):
        craft = (BLOG_DIR / "keeping-the-craft-dropping-the-chores.html").read_text(encoding="utf-8")
        practice = (BLOG_DIR / "why-practicing-without-an-assistant-protects-your-judgment.html").read_text(
            encoding="utf-8"
        )

        def extract_field(raw: str, key: str) -> set[str]:
            m = re.search(rf"^{key}:\s*(.+)$", raw, re.M)
            self.assertIsNotNone(m, f"Missing {key} frontmatter")
            words = set(re.findall(r"[a-z]{4,}", m.group(1).lower()))
            stop = {"that", "this", "with", "from", "while", "where", "when", "your", "their", "into", "keep", "keeps"}
            return words - stop

        for field in ("takeaway", "lede", "description"):
            w_a = extract_field(craft, field)
            w_b = extract_field(practice, field)
            inter = len(w_a & w_b)
            union = len(w_a | w_b) or 1
            jaccard = inter / union
            self.assertLess(
                jaccard,
                0.20,
                f"Frontmatter field '{field}' overlap {jaccard:.3f} >= 0.20 (shared: {sorted(w_a & w_b)})",
            )

    def test_cross_links_and_five_primitive_anti_leak_compliance(self):
        for filename in TARGET_ESSAYS:
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            body = raw.split("---\n", 2)[2]
            visible_body = re.sub(r"<aside\b[^>]*>.*?</aside>", "", body, flags=re.S)
            visible_body = re.sub(
                r'<section\b[^>]*\bclass=["\']footnotes["\'][^>]*>.*?</section>',
                "",
                visible_body,
                flags=re.S,
            )

            internal_links = re.findall(r'href=["\'](/[^"\'#]+)["\']', visible_body)
            self.assertGreaterEqual(
                len(internal_links),
                3,
                f"Expected at least 3 visible outbound internal links in {filename}, got {internal_links}",
            )
            self.assertIn(
                "/labs/shared-horizon/",
                internal_links,
                f"{filename} must link to /labs/shared-horizon/ in visible body",
            )

            self.assertNotIn("Base Thesis", visible_body)
            self.assertNotIn("Exocortex", visible_body)
            self.assertNotIn("Markov Blanket", visible_body)
            self.assertNotIn("MMCT", visible_body)
            self.assertIn("local memory vault", visible_body)
            self.assertIn("private ledger", visible_body)
            self.assertIn("public ledger", visible_body)


if __name__ == "__main__":
    unittest.main()
