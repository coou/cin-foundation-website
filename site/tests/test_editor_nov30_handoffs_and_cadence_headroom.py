#!/usr/bin/env python3
"""Regression tests for D-2548: Editor handoff grounding on /labs/,
/blog/power-on-loan-not-owned/, and /get-involved/everyone/, plus <= 19.0w
sentence-median headroom across all seven former 20.0w ceiling pages.
"""
from __future__ import annotations

import html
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

EDITED_PAGES: tuple[str, ...] = (
    "labs/index.html",
    "blog/power-on-loan-not-owned.html",
    "get-involved/everyone.html",
    "blog/public-computing-explained.html",
    "labs/cin-evals.html",
    "blog/why-a-sandbox-certificate-is-not-a-safety-guarantee.html",
    "blog/why-downloaded-assistant-skills-need-a-sandbox.html",
    "blog/why-connected-toys-need-safety-proof-before-the-shelf.html",
    "blog/when-an-ai-pretends-to-be-simpler-than-it-is.html",
    "labs/sovereign-papers/united-states.html",
)

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 1",
    "Primitive 2",
    "Primitive 3",
    "Primitive 4",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
)


def _body_median_and_max(raw: str) -> tuple[float, int]:
    parts = raw.split("---", 2)
    body = parts[2] if len(parts) == 3 else raw
    clean = re.sub(
        r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.S | re.I,
    )
    clean = re.sub(
        r'<section class="footnotes".*?</section>',
        " ",
        clean,
        flags=re.S | re.I,
    )
    blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S)
    lengths: list[int] = []
    for blk in blocks:
        plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
        plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
        plain = re.sub(r"\s+", " ", plain).strip()
        for sent in re.split(r"(?<=[.!?])\s+", plain):
            if len(sent.split()) > 3:
                lengths.append(len(sent.split()))
    return statistics.median(lengths), max(lengths)


class EditorNov30HandoffsAndCadenceHeadroomTests(unittest.TestCase):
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
            "2611.37500",
            "2611.38113",
            "2611.35948",
            "2611.39149",
            "2611.30269",
            "2611.30396",
            "2611.37400",
            "23,056 runs",
            "20.7 percent",
            "0.53 milliseconds",
            "1.3 percent",
        ):
            self.assertIn(expected, labs_txt, f"/labs/ missing {expected}")

        lease_txt = (CONTENT_DIR / "blog" / "power-on-loan-not-owned.html").read_text(
            encoding="utf-8"
        )
        for expected in (
            "2611.35886",
            "2611.35673",
            "2611.30583",
            "2611.31312",
            "37 percent of authorized requests",
            "229 times lower cost",
            "79.5 percent",
        ):
            self.assertIn(expected, lease_txt, f"power-on-loan missing {expected}")

        everyone_txt = (CONTENT_DIR / "get-involved" / "everyone.html").read_text(
            encoding="utf-8"
        )
        for expected in (
            "digital-fairness-act",
            "nr-c_gpa_261119",
            "2611.37484",
            "2611.35677",
            "2611.36355",
            "75-voter study",
            "20.6 percentage points",
            "24.1 percentage points",
        ):
            self.assertIn(expected, everyone_txt, f"everyone.html missing {expected}")

    def test_edited_pages_headroom_and_anti_leakage(self) -> None:
        for rel in EDITED_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            med, mx = _body_median_and_max(raw)
            self.assertLessEqual(med, 19.0, f"{rel} median {med} > 19.0w")
            self.assertLessEqual(mx, 35, f"{rel} max sentence {mx} > 35w")

            parts = raw.split("---", 2)
            body = parts[2] if len(parts) == 3 else raw
            clean = re.sub(
                r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.S | re.I,
            )
            clean = re.sub(
                r'<section class="footnotes".*?</section>',
                " ",
                clean,
                flags=re.S | re.I,
            )
            self.assertNotIn("—", clean, f"{rel} contains em-dash in body prose")
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, clean, f"{rel} leaked {leak!r} into body prose")

    def test_zero_pages_stuck_at_twenty_word_ceiling(self) -> None:
        at_or_above_twenty: list[str] = []
        for path in sorted(CONTENT_DIR.rglob("*.html")):
            rel = path.relative_to(CONTENT_DIR).as_posix()
            med, _ = _body_median_and_max(path.read_text(encoding="utf-8"))
            if med >= 20.0:
                at_or_above_twenty.append(f"{rel}={med:.1f}w")
        self.assertEqual(
            at_or_above_twenty,
            [],
            f"Expected zero pages at >= 20.0w median, found: {at_or_above_twenty}",
        )


if __name__ == "__main__":
    unittest.main()
