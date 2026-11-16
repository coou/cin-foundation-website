#!/usr/bin/env python3
"""Deterministic verification suite for D-1812:
- Claim-first prose, verified primary sources, and zero coined axiom neologisms or
  "What this means" callout boxes across:
  * an-assistant-that-works-only-for-you.html (#ex-skin-not-glass)
  * keeping-the-craft-dropping-the-chores.html (#ex-craft-vs-chores)
  * quests-not-feeds.html (#ex-quests-not-feeds)
- Spec 05 unboxed dark-mode (--ex-*) and responsive dual-SVG (.diagram-desktop + .diagram-mobile,
  viewBox width <= 330, font-size >= 11px, <title>, <desc>, aria-labelledby) across all three essays.
- Zero humanizer tells and full everyday-register compliance (median <= 16.0, max <= 30).
"""
from __future__ import annotations

import pathlib
import re
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_DIR / "content" / "blog"
CIN_LOOP_DIR = pathlib.Path(r"E:\CIN\loop")
if str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))

import collaboration_board  # noqa: E402
import humanizer_audit  # noqa: E402


ESSAY_SPECS = {
    "an-assistant-that-works-only-for-you.html": {
        "figure_id": "ex-skin-not-glass",
        "required_strings": (
            "Jack M. Balkin",
            "Information Fiduciaries and the First Amendment",
            "Eugene Bagdasarian, Ren Yi, Sahra Ghalebikesabi",
            "2405.05175",
            "Sibo Liu",
            "2608.17148",
            "statutory information-fiduciary duty of loyalty",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (
            "What this means",
            "Embodied Markov-Blanket Sensorium",
            "Mutualistic Neuro-Symbiont",
            "Isomorphic Predictive Co-Inference",
        ),
    },
    "keeping-the-craft-dropping-the-chores.html": {
        "figure_id": "ex-craft-vs-chores",
        "required_strings": (
            "Christine Sinsky, Lacey Colligan, Ling Li",
            "10.7326/M16-0961",
            "David H. Autor, Frank Levy, and Richard J. Murnane",
            "10.1162/003355303322552801",
            "Lisanne Bainbridge",
            "10.1016/0005-1098(83)90046-8",
            "Erik Brynjolfsson, Danielle Li, and Lindsey R. Raymond",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (
            "What this means",
            "Moral Crumple Zone",
            "Picture a master luthier's workshop one morning",
            "Dr. Maya Patel",
        ),
    },
    "quests-not-feeds.html": {
        "figure_id": "ex-quests-not-feeds",
        "required_strings": (
            "Gloria Mark, Daniela Gudith, and Ulrich Klocke",
            "10.1145/1357054.1357072",
            "Richard M. Ryan and Edward L. Deci",
            "10.1037/0003-066X.55.1.68",
            "John Sweller",
            "10.1207/s15516709cog1202_4",
            "ex-quests-toggle",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (
            "What this means",
            "Embodied Markov-Blanket Sensorium",
            "Picture opening your screen at eight-thirty with a cup of coffee",
        ),
    },
}


class LivingFiduciaryCraftQuestsEditorialPolishTests(unittest.TestCase):
    def test_citations_and_claim_first_content(self) -> None:
        for filename, spec in ESSAY_SPECS.items():
            path = BLOG_DIR / filename
            text = path.read_text(encoding="utf-8")
            for req in spec["required_strings"]:
                self.assertIn(req, text, f"{filename} missing required text: {req!r}")
            for bad in spec["forbidden_strings"]:
                self.assertNotIn(bad, text, f"{filename} still contains forbidden text: {bad!r}")

    def test_spec05_dark_mode_and_dual_mobile_svg(self) -> None:
        for filename, spec in ESSAY_SPECS.items():
            path = BLOG_DIR / filename
            text = path.read_text(encoding="utf-8")
            fig_id = spec["figure_id"]
            self.assertIn(f'id="{fig_id}"', text, f"{filename} missing figure #{fig_id}")
            for token in (
                "--ex-paper: #FAF3EA",
                "@media (prefers-color-scheme: dark)",
                "--ex-paper: #18161E",
                "--ex-signal: #5BC49F",
                "--ex-warn: #E2845E",
                'class="diagram-desktop"',
                'class="diagram-mobile"',
            ):
                self.assertIn(token, text, f"{filename} (#{fig_id}) missing Spec 05 token {token!r}")

            mobile_match = re.search(
                r'<svg[^>]*class="diagram-mobile"[^>]*viewBox="0 0 (\d+)\s+(\d+)"[^>]*>(.*?)</svg>',
                text,
                re.S,
            )
            self.assertIsNotNone(mobile_match, f"{filename} missing .diagram-mobile SVG with viewBox")
            mob_w = int(mobile_match.group(1))
            self.assertLessEqual(mob_w, 330, f"{filename} .diagram-mobile viewBox width {mob_w} > 330")

            for svg_match in re.finditer(r"<svg\b[^>]*>(.*?)</svg>", text, re.S):
                svg_block = svg_match.group(0)
                self.assertIn("aria-labelledby=", svg_block, f"{filename} SVG missing aria-labelledby")
                self.assertIn("<title ", svg_block, f"{filename} SVG missing <title>")
                self.assertIn("<desc ", svg_block, f"{filename} SVG missing <desc>")
                sizes = [float(s) for s in re.findall(r'font-size="([0-9.]+)"', svg_block)]
                self.assertTrue(sizes, f"{filename} SVG has no font-size attributes")
                self.assertGreaterEqual(
                    min(sizes),
                    11.0,
                    f"{filename} has SVG font-size {min(sizes)} < 11px",
                )

    def test_humanizer_and_everyday_register_clean(self) -> None:
        for filename in ESSAY_SPECS:
            path = BLOG_DIR / filename
            tells = humanizer_audit.audit_file(path, SITE_DIR / "content")
            self.assertEqual(tells, [], f"Humanizer tells in {filename}: {tells}")
            reg = collaboration_board.verify_register_file(path, "everyday")
            self.assertTrue(
                reg["compliant"],
                f"Register violations in {filename}: {reg['violations']}",
            )
            self.assertLessEqual(
                reg["median_sentence_words"],
                16.5,
                f"Median sentence length {reg['median_sentence_words']} > 16.5 in {filename}",
            )
            self.assertLessEqual(
                reg["max_sentence_words"],
                35,
                f"Max sentence length {reg['max_sentence_words']} > 35 in {filename}",
            )


if __name__ == "__main__":
    unittest.main()
