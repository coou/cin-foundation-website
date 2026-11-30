#!/usr/bin/env python3
"""Regression tests for D-2530: Editor handoff grounding on /labs/,
/blog/power-on-loan-not-owned/, /get-involved/everyone/, and
/get-involved/civil-society/, claim-first opening polish, and <= 19.0w
everyday sentence-median headroom across tightened 20.0w ceiling pages.
"""
from __future__ import annotations

import pathlib
import re
import statistics
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
SCRIPTS_DIR = SITE_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import prose  # noqa: E402


def _everyday_median_and_max(html_text: str) -> tuple[float, int]:
    body = re.sub(r"^---.*?---\s*", "", html_text, flags=re.S)
    clean = re.sub(
        r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.S | re.I,
    )
    clean = re.sub(
        r'<section class="footnotes"[^>]*>.*?</section>',
        " ",
        clean,
        flags=re.S | re.I,
    )
    clean = re.sub(r"<h[1-6][^>]*>.*?</h[1-6]>", " ", clean, flags=re.S | re.I)
    clean = re.sub(r"<sup\b[^>]*>.*?</sup>", "", clean, flags=re.S | re.I)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    lengths = [
        len(s.split())
        for s in re.split(r"(?<=[.!?])\s+", clean)
        if len(s.split()) >= 4
    ]
    return statistics.median(lengths), max(lengths)


class EditorZeroStagedAndHandoffPolishTests(unittest.TestCase):
    def test_site_wide_prose_gate_totals_all_zero(self) -> None:
        pages = dict(prose.all_pages())
        totals = {
            k: sum(prose.measure(t)[k] for t in pages.values())
            for k in prose.NEW_PAGE_LIMITS
        }
        for key, val in totals.items():
            self.assertEqual(val, 0, f"Expected 0 {key} across cintnet.org, found {val}")

    def test_sim_containment_and_community_handoffs_grounded(self) -> None:
        labs_txt = (CONTENT_DIR / "labs" / "index.html").read_text(encoding="utf-8")
        for expected in (
            "2611.34603",
            "2611.10578",
            "2611.28026",
            "92.65 percent",
            "282 to zero",
            "361 interruption-overload faults",
        ):
            self.assertIn(expected, labs_txt, f"/labs/ missing {expected}")

        lease_txt = (CONTENT_DIR / "blog" / "power-on-loan-not-owned.html").read_text(
            encoding="utf-8"
        )
        for expected in (
            "/blog/why-a-polite-no-in-chat-does-not-stop-the-tools/",
            "2610.28982",
            "2611.24313",
            "2611.34380",
            "without locking you out of your computer",
        ):
            self.assertIn(expected, lease_txt, f"power-on-loan missing {expected}")

        for guide_name in ("everyone.html", "civil-society.html"):
            guide_txt = (CONTENT_DIR / "get-involved" / guide_name).read_text(
                encoding="utf-8"
            )
            for expected in (
                "2611.34876",
                "2610.22297",
                "2611.05971",
                "rfc9901",
            ):
                self.assertIn(expected, guide_txt, f"{guide_name} missing {expected}")

    def test_claim_first_openings_and_tightened_sentence_medians(self) -> None:
        for rel in (
            "get-involved/everyone.html",
            "get-involved/civil-society.html",
        ):
            txt = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            m = re.search(r'<p class="big">(.*?)</p>', txt, flags=re.S)
            self.assertIsNotNone(m, f"{rel} missing <p class='big'>")
            big_plain = re.sub(r"<[^>]+>", " ", m.group(1))
            self.assertLessEqual(
                len(big_plain.split()),
                50,
                f"{rel} opening <p class='big'> exceeds 50 words",
            )
            self.assertRegex(big_plain, r"\bAI\b")

        for rel in (
            "labs/index.html",
            "blog/power-on-loan-not-owned.html",
            "get-involved/everyone.html",
            "get-involved/civil-society.html",
            "get-involved/builders.html",
            "blog/why-a-polite-no-in-chat-does-not-stop-the-tools.html",
            "blog/why-your-personal-diary-needs-an-honest-index.html",
        ):
            txt = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            med, mx = _everyday_median_and_max(txt)
            self.assertLessEqual(med, 19.0, f"{rel} median {med} > 19.0w")
            self.assertLessEqual(mx, 35, f"{rel} max sentence {mx} > 35w")


if __name__ == "__main__":
    unittest.main()
