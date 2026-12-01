#!/usr/bin/env python3
"""Regression tests for D-2560: Community household and civil-society safeguards
grounding /get-involved/everyone/ and /get-involved/civil-society/ in verified
November 2026 primary sources with <= 19.0w sentence-median headroom and zero
prose, humanizer, or Base Thesis anti-leakage violations.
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
    "get-involved/everyone.html",
    "get-involved/civil-society.html",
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
    "D-2560",
)


def _extract_public_body(raw: str) -> str:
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
    return clean


def _body_median_and_max(raw: str) -> tuple[float, int]:
    clean = _extract_public_body(raw)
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


class CommunityCalmAttentionDenialAuditsAndCivicLookupsTests(unittest.TestCase):
    def test_everyone_guide_grounds_outer_harness_search_training_and_calm_attention(self) -> None:
        txt = (CONTENT_DIR / "get-involved" / "everyone.html").read_text(encoding="utf-8")
        for expected in (
            "2611.35886",
            "fca.org.uk/firms/innovation/ai-approach/agentic-ai",
            "search-services-history-controls",
            "2611.32009",
            "2611.31573",
            "2611.32169",
            "37 percent of approved requests",
            "Search Services History",
            "/blog/retiring-temporary-errands-without-erasing-your-tastes/",
            "affiliated with or has endorsed CIN",
        ):
            self.assertIn(expected, txt, f"everyone.html missing {expected!r}")

    def test_civil_society_guide_grounds_joint_caps_denial_reasons_and_user_led_ballots(self) -> None:
        txt = (CONTENT_DIR / "get-involved" / "civil-society.html").read_text(encoding="utf-8")
        for expected in (
            "2611.39149",
            "2611.35677",
            "2611.36355",
            "2611.37484",
            "digital-fairness-act_en",
            "nr-c_gpa_261119",
            "2,728 requests over 88 trips",
            "20.7 percent",
            "20.6 percentage points",
            "24.1 percentage points",
            "75-voter study",
            "affiliated with or has endorsed CIN",
        ):
            self.assertIn(expected, txt, f"civil-society.html missing {expected!r}")

    def test_sentence_cadence_and_anti_leakage_invariants(self) -> None:
        for rel in EDITED_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            med, mx = _body_median_and_max(raw)
            self.assertLessEqual(med, 19.0, f"{rel} sentence median {med} > 19.0w")
            self.assertLessEqual(mx, 35, f"{rel} max sentence {mx} > 35w")

            clean = _extract_public_body(raw)
            self.assertNotIn("—", clean, f"{rel} contains em-dash in public body")
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, clean, f"{rel} leaked {leak!r} into public body")

    def test_zero_prose_tells_across_edited_pages(self) -> None:
        for rel in EDITED_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            metrics = prose.measure(raw)
            for key in prose.NEW_PAGE_LIMITS:
                self.assertEqual(
                    metrics[key],
                    0,
                    f"{rel} triggered prose tell {key}={metrics[key]}",
                )


if __name__ == "__main__":
    unittest.main()
