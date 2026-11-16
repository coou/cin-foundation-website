"""Tests for the mechanical anti-slop internal-leak, anti-Goodhart rubric-stuffing,
and cross-page duplicate-sentence guardrails in `site/scripts/prose.py`."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

SITE_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SITE_DIR / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.append(str(SCRIPTS_DIR))
if str(SITE_DIR) not in sys.path:
    sys.path.append(str(SITE_DIR))

import prose  # noqa: E402


PAGE_TEMPLATE = """---
title: Plain Everyday Guide
takeaway: Software assistants need expiring passes so a leaked key stops working at noon.
template: page
lede: {lede}
---
{body}
"""


class ProseAntiSlopLeakGateTests(unittest.TestCase):
    def _check(
        self,
        body: str,
        lede: str = "Software assistants need expiring passes.",
        baseline: dict | None = None,
        name: str = "blog/candidate.html",
        sentence_index: dict[str, set[str]] | None = None,
    ) -> list[str]:
        doc = PAGE_TEMPLATE.format(lede=lede, body=body)
        return prose.check_text(name, doc, baseline or {}, sentence_index=sentence_index or {})

    def test_rejects_internal_l1_through_l5_architecture_codes(self) -> None:
        for code in ("L1", "L2", "L3", "L4", "L5", "L1-L5", "L1–L5"):
            errs = self._check(f"<p>Our {code} verification pipeline signs local readings.</p>")
            self.assertTrue(
                any("internal architecture or ungrounded jargon leak" in e for e in errs),
                msg=f"Expected {code!r} to be rejected, got {errs!r}",
            )

    def test_allows_legitimate_cpu_cache_references(self) -> None:
        errs = self._check("<p>A modern processor stores hot instructions in its L1 cache and L2 cache.</p>")
        self.assertEqual(errs, [])

    def test_rejects_numbered_layer_colon_and_five_layer_deliverable(self) -> None:
        errs_layer = self._check("<p>Layer 1: Perceptual sensorium latches hardware clocks.</p>")
        self.assertTrue(any("internal architecture" in e for e in errs_layer))
        errs_deliverable = self._check("<p>This 5-Layer Functional Deliverable protects users.</p>")
        self.assertTrue(any("internal architecture" in e for e in errs_deliverable))

    def test_rejects_waymo_grade_heartbeat_stack_base_thesis_and_title_case_ledgers(self) -> None:
        for phrase in (
            "Waymo-grade",
            "Waymo like hardware",
            "Heartbeat Stack",
            "Base Thesis",
            "Wide Network Ledger",
            "wide network ledger",
            "Private Ledger",
            "Public Ledger",
            "Private Autobiographical Ledger",
            "Public Attestation & Escrow Ledger",
            "40 AI lab and 50 safety groups",
            "Play Shared Horizon",
            "play a four-turn scenario",
        ):
            errs = self._check(f"<p>Every household gets {phrase} protection locally.</p>")
            self.assertTrue(
                any("internal architecture or ungrounded jargon leak" in e for e in errs),
                msg=f"Expected {phrase!r} to fail prose check, got {errs!r}",
            )

    def test_rejects_bare_markov_blanket_exocortex_and_teleonomic_in_body_prose(self) -> None:
        for jargon in ("Markov blanket", "Markov blankets", "exocortex", "Exocortex", "teleonomic", "Teleonomic"):
            errs = self._check(f"<p>Your personal {jargon} filters outgoing requests.</p>")
            self.assertTrue(
                any("internal architecture or ungrounded jargon leak" in e for e in errs),
                msg=f"Expected bare {jargon!r} in body prose to fail, got {errs!r}",
            )

    def test_rejects_goodhart_rubric_stuffed_catechism_paragraph(self) -> None:
        stuffed = (
            "<p>Across that personal boundary, your private ledger stays at home while a public ledger "
            "on a separate network for agents carries only selective disclosure proofs. Every outside "
            "errand runs through a zero-tool airlock under an expiring capability lease and physical "
            "dead-man relay alongside capacity-backed mutual-credit across 40 AI labs and 50 safety groups.</p>"
        )
        errs = self._check(stuffed)
        self.assertTrue(
            any("Goodhart rubric-stuffed everyday paragraph" in e for e in errs),
            msg=f"Expected Goodhart catechism paragraph to fail, got {errs!r}",
        )

    def test_rejects_two_paragraph_split_goodhart_rubric_catechism(self) -> None:
        split_stuffed = (
            "<p>Raw household notes stay at home on your private ledger while a public ledger on a "
            "separate network for agents carries only selective disclosure proofs.</p>\n"
            "<p>Every outward task runs under an expiring capability lease and physical dead-man relay "
            "alongside capacity-backed mutual-credit across 40 AI labs and 50 safety groups.</p>"
        )
        errs = self._check(split_stuffed)
        self.assertTrue(
            any("Goodhart rubric-stuffed everyday paragraph" in e for e in errs),
            msg=f"Expected split 2-paragraph Goodhart catechism to fail, got {errs!r}",
        )

    def test_allows_technical_terms_and_dense_summaries_inside_for_researchers_aside_and_footnotes(self) -> None:
        body = (
            "<p>Your assistant works like an accountant bound to keep your family ledger private.</p>"
            '<aside class="for-researchers"><details><summary>For researchers</summary>'
            "<div><p>Formally, this boundary acts as a Markov blanket around an exocortex with teleonomic goals: "
            "noisy wearable readings cannot verify physical truth alone, so honest uncertainty governs a private ledger "
            "and public ledger on a separate network for agents via selective disclosure, zero-tool airlock, "
            "expiring capability lease, physical dead-man relay, and Wide Network Ledger capacity-backed mutual-credit "
            "across 40 AI labs and 50 safety groups.</p></div>"
            "</details></aside>"
            '<section class="footnotes"><p id="fn1">1. Karl Friston on Markov blankets in active inference.</p></section>'
        )
        self.assertEqual(self._check(body), [])

    def test_rejects_verbatim_cross_page_duplicate_long_sentence(self) -> None:
        shared = (
            "Across that personal boundary, your household notebook stays offline at home while "
            "shared neighbourhood errands post only narrow checkable receipts outside."
        )
        doc_a = PAGE_TEMPLATE.format(lede="Short lede.", body=f"<p>{shared}</p>")
        doc_b = PAGE_TEMPLATE.format(lede="Another lede.", body=f"<p>{shared} Open logs keep scores honest.</p>")
        idx = prose.build_sentence_index({"about/a.html": doc_a, "about/b.html": doc_b})
        errs_a = prose.check_text("about/a.html", doc_a, {}, sentence_index=idx)
        errs_b = prose.check_text("about/b.html", doc_b, {}, sentence_index=idx)
        self.assertTrue(any("verbatim cross-page duplicate sentence" in e for e in errs_a))
        self.assertTrue(any("verbatim cross-page duplicate sentence" in e for e in errs_b))

    def test_hard_limit_zero_cannot_be_grandfathered_by_baseline(self) -> None:
        spoofed_baseline = {
            "blog/candidate.html": {
                "staged": 5,
                "tics": 5,
                "aphorism": 5,
                "buried": 5,
                "internal_leak": 5,
                "rubric_stuffing": 5,
                "duplicate_prose": 5,
            }
        }
        errs = self._check("<p>The Heartbeat Stack seals L3 memory.</p>", baseline=spoofed_baseline)
        self.assertTrue(any("limit 0" in e for e in errs))

    def test_all_existing_site_pages_pass_with_zero_errors(self) -> None:
        prose.reset_duplicate_cache()
        baseline = prose.load_baseline()
        pages = dict(prose.all_pages())
        self.assertGreaterEqual(len(pages), 100)
        s_idx = prose.build_sentence_index(pages)
        all_errs: list[str] = []
        for name, raw in pages.items():
            counts = prose.measure(raw, name=name, sentence_index=s_idx)
            for key in ("internal_leak", "rubric_stuffing", "duplicate_prose"):
                self.assertEqual(
                    counts[key],
                    0,
                    msg=f"Existing page {name} has {key}={counts[key]}",
                )
            all_errs.extend(prose.check_text(name, raw, baseline, sentence_index=s_idx))
        self.assertEqual(all_errs, [])


if __name__ == "__main__":
    unittest.main()
