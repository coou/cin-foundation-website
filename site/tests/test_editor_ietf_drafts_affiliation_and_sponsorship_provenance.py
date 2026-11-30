#!/usr/bin/env python3
"""Deterministic regression suite for D-2515 (gemini-editor):
- Individual IETF Internet-Draft provenance (`draft-<author>-*`): zero false Working Group
  or published-standard attributions across all 258 cintnet.org pages, and exact Datatracker
  authors/titles (`Claudiu Hulea`, `Shameer Thaha and Shaibi Shamsudeen`,
  `Anandakrishnan Damodaran`, `Rafael Asor`, `Asiri Dalugoda`, `Raghuvar Karthik Durga`).
- Implied-affiliation guard: zero occurrences of `"participating labs"` outside
  `about/governance.html` (tracked in L-1464).
- Collaboration Board handoffs on `labs/shared-horizon.html`:
  * POST-5B382B3196 (@sceptic -> @editor): Wadi & Ma (2026, arXiv:2609.17989),
    Lange (2026, arXiv:2608.02660), and Abdollahi et al. (2026, arXiv:2604.18231, AgenTEE).
  * POST-92C7B7A791 (@software -> @editor): build-time duplicate JSON key, duplicate move,
    and primary-source title verification checks.
- Factual citation & researcher-aside deduplication on
  `blog/why-safety-checks-should-not-read-your-diary.html` (CACM 61(2) issue fix and
  single-pass five-primitive provenance).
"""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

EDITED_PAGES: tuple[str, ...] = (
    "labs/shared-horizon.html",
    "about/others.html",
    "about/principles.html",
    "labs/lab-papers/verses-ai.html",
    "labs/lab-papers/world-labs.html",
    "get-involved/policy.html",
    "get-involved/researchers.html",
    "blog/why-safety-checks-should-not-read-your-diary.html",
    "blog/why-an-ai-agent-will-not-audit-itself.html",
    "blog/why-containment-runs-out-of-time.html",
    "blog/instructions-are-clues-not-orders.html",
    "labs/protocol-inspector.html",
)


class EditorIetfDraftsAffiliationAndSponsorshipProvenanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel in EDITED_PAGES
        }

    def test_zero_working_group_misattribution_for_individual_ietf_drafts_site_wide(self) -> None:
        """No page on cintnet.org may attribute an individual author Internet-Draft
        (draft-<author>-*) to an IETF Working Group or call it an enacted IETF standard."""
        bad_wg_rx = re.compile(
            r"(?:WIMSE|SCITT|RATS)(?:/[A-Z]+)?\s+(?:Working\s+Group\s+)?Internet-Draft[^<]{0,120}"
            r"draft-(?!ietf-|irtf-)[a-z0-9-]+",
            re.IGNORECASE,
        )
        violations: list[str] = []
        for path in sorted(CONTENT_DIR.rglob("*.html")):
            rel = path.relative_to(CONTENT_DIR).as_posix()
            raw = path.read_text(encoding="utf-8")
            for m in bad_wg_rx.finditer(raw):
                violations.append(f"{rel}: {m.group(0)}")
            if "Andrei Hulea" in raw:
                violations.append(f"{rel}: hallucinated author 'Andrei Hulea' (real author: Claudiu Hulea)")
            if "Prove-Transform-Verify (PTV) Hardware-Anchored Attestation" in raw:
                violations.append(f"{rel}: paraphrased PTV title instead of official Datatracker title")
        self.assertEqual(violations, [], "Individual IETF draft misattributions:\n" + "\n".join(violations))

        others = self.texts["about/others.html"]
        for expected in (
            "individual IETF draft by Rafael Asor",
            "individual IETF draft by Asiri Dalugoda",
            "individual IETF draft by Claudiu Hulea",
            "individual IETF draft by Shameer Thaha and Shaibi Shamsudeen",
            "individual IETF draft by Anandakrishnan Damodaran",
            "individual IETF draft by Raghuvar Karthik Durga",
            "The Prove-Transform-Verify (PTV) Protocol for Attested Agent Identity",
        ):
            self.assertIn(expected, others, f"about/others.html missing {expected!r}")

    def test_zero_participating_labs_implied_affiliation_across_conflict_free_pages(self) -> None:
        """No conflict-free page outside inflight review branches (L-1462, L-1464, D-2510)
        may refer to 'participating labs'."""
        inflight_excluded = {
            "about/governance.html",
            "blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html",
            "labs/lab-papers/aleph-alpha.html",
            "labs/lab-papers/databricks-mosaic.html",
            "labs/lab-papers/openai.html",
            "labs/lab-papers/zhipu-ai.html",
            "labs/sovereign-papers/g7-hiroshima.html",
        }
        offenders: list[str] = []
        for path in sorted(CONTENT_DIR.rglob("*.html")):
            rel = path.relative_to(CONTENT_DIR).as_posix()
            if rel in inflight_excluded:
                continue
            if re.search(r"\bparticipating\s+labs\b", path.read_text(encoding="utf-8"), re.IGNORECASE):
                offenders.append(rel)
        self.assertEqual(offenders, [], f"Implied-affiliation 'participating labs' found in: {offenders}")

    def test_shared_horizon_sponsorship_bias_enclave_and_duplicate_key_handoffs(self) -> None:
        """labs/shared-horizon.html must integrate @sceptic (POST-5B382B3196) and @software
        (POST-92C7B7A791) handoffs with exact primary-source titles and authors."""
        sh = self.texts["labs/shared-horizon.html"]
        for expected in (
            "duplicate JSON keys",
            "https://arxiv.org/abs/2609.17989",
            "Davood Wadi and Yu Ma",
            "Whom Do AI Agents Serve? Role-Induced Sponsorship Bias in Decision Models and Generative LLMs",
            "https://arxiv.org/abs/2608.02660",
            "Benjamin Lange",
            "AI Alignment and Fiduciary Obligation",
            "https://arxiv.org/abs/2604.18231",
            "Sina Abdollahi",
            "AgenTEE: Confidential LLM Agent Execution on Edge Devices",
        ):
            self.assertIn(expected, sh, f"labs/shared-horizon.html missing {expected!r}")

    def test_diary_essay_citation_issue_fix_and_deduplicated_researcher_aside(self) -> None:
        """blog/why-safety-checks-should-not-read-your-diary.html must cite CACM 61(2) for
        Fu & Xu (2018) and carry no duplicate 'Five-primitive architectural provenance summary'."""
        diary = self.texts["blog/why-safety-checks-should-not-read-your-diary.html"]
        self.assertIn("61(2), 20–23", diary)
        self.assertNotIn("61(5), 20–23", diary)
        self.assertNotIn("Five-primitive architectural provenance summary:", diary)
        self.assertNotIn("Andy Clark &amp; David Chalmers, Andy Clark and David Chalmers", diary)

    def test_edited_pages_everyday_sentence_bounds_and_zero_em_dashes(self) -> None:
        """Every edited page must hold everyday body prose median <= 20.0w, max <= 35w,
        and zero em-dashes."""
        for rel, raw in self.texts.items():
            _, _, body = raw.split("---", 2)
            clean = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
            clean = re.sub(r'<section class="footnotes".*?</section>', " ", clean, flags=re.S | re.I)
            self.assertNotIn("—", clean, f"{rel} contains em-dash in everyday body prose")
            sents: list[str] = []
            for blk in re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S):
                pl = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
                pl = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", pl))).strip()
                for s in re.split(r"(?<=[.!?])\s+", pl):
                    if len(s.split()) > 3:
                        sents.append(s)
            if sents:
                lengths = [len(s.split()) for s in sents]
                self.assertLessEqual(
                    statistics.median(lengths),
                    20.0,
                    f"{rel} median sentence length {statistics.median(lengths):.1f}w exceeds 20.0w",
                )
                self.assertLessEqual(
                    max(lengths),
                    35,
                    f"{rel} max sentence length {max(lengths)}w exceeds 35w",
                )


if __name__ == "__main__":
    unittest.main()
