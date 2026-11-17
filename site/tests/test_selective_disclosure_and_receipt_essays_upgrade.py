#!/usr/bin/env python3
"""Deterministic verification suite for D-1809:
- Claim-first selective disclosure upgrade on proving-one-fact-without-handing-over-the-rest.html
  grounded in IETF RFC 9901 and Fujie & Suzuki (arXiv:2611.03493).
- Author attribution and empirical survey accuracy on transparency-you-can-actually-use.html
  (Genevieve Smith, Sahiba Chopra, Natalia Luka, and Min Kyung Lee, arXiv:2611.05549:
  28% end-users vs 53% builders and 49% policymakers).
- Spec 05 unboxed dark-mode (--ex-*) and responsive dual-SVG (.diagram-desktop + .diagram-mobile,
  viewBox width <= 330, font-size >= 11px) on:
  * #ex-selective-proof (proving-one-fact-without-handing-over-the-rest.html)
  * #ex-pluralistic-transparency (transparency-you-can-actually-use.html)
  * #ex-verifiable-work (paying-for-words-instead-of-the-repair.html)
  * #ex-statutory-vs-probabilistic (when-an-assistant-reads-the-rules.html)
- Zero humanizer tells and full everyday-register compliance across all four essays.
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
    "proving-one-fact-without-handing-over-the-rest.html": {
        "figure_id": "ex-selective-proof",
        "required_strings": (
            "One signed answer instead of the whole card",
            "rfc9901",
            "2611.03493",
            "Naohiro Fujie and Shigeya Suzuki",
            "Daniel Fett, Kristina Yasuda, and Brian Campbell",
            "0.265 ms",
            "0.298 ms",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (
            "Picture standing outside a concert hall",
            "The bouncer at the door",
        ),
    },
    "transparency-you-can-actually-use.html": {
        "figure_id": "ex-pluralistic-transparency",
        "required_strings": (
            "Genevieve Smith, Sahiba Chopra, Natalia Luka, and Min Kyung Lee",
            "2611.05549",
            "twenty-eight percent",
            "fifty-three percent",
            "forty-nine percent",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (
            "J. Smith et al.",
            "Figure 1:",
        ),
    },
    "paying-for-words-instead-of-the-repair.html": {
        "figure_id": "ex-verifiable-work",
        "required_strings": (
            "Jianing Yin, Ziyi Chen, Hao Wang, Yiyou Sun, Zijian Jin, Dawn Song, and Daoan Zhang",
            "2610.28679",
            "2610.14146",
            "0.221",
            "0.653",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (),
    },
    "when-an-assistant-reads-the-rules.html": {
        "figure_id": "ex-statutory-vs-probabilistic",
        "required_strings": (
            "Soukaina Alaoui Ismaili and Jean-Sebastien Dessureault",
            "2610.27347",
            "/labs/shared-horizon/",
        ),
        "forbidden_strings": (),
    },
}


class SelectiveDisclosureAndReceiptEssaysUpgradeTests(unittest.TestCase):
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
                'class="diagram-desktop"',
                'class="diagram-mobile"',
            ):
                self.assertIn(token, text, f"{filename} (#{fig_id}) missing Spec 05 token {token!r}")
            self.assertTrue(
                "--ex-signal: #8FD4B6" in text or "--ex-signal: #5BC49F" in text,
                f"{filename} (#{fig_id}) missing dark-mode --ex-signal token (#8FD4B6 or #5BC49F)",
            )
            self.assertTrue(
                "--ex-warn: #F09D82" in text or "--ex-warn: #E2845E" in text,
                f"{filename} (#{fig_id}) missing dark-mode --ex-warn token (#F09D82 or #E2845E)",
            )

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


if __name__ == "__main__":
    unittest.main()
