#!/usr/bin/env python3
"""Unit tests for Security attachment-parity, rubric-lock, payment-mandate, robotics, and benchmark-audit guidance (D-2266).

Verifies:
1. Plain-language safety guidance on /get-involved/builders/ for attachment inspection parity
   (Niu, Ren & Qu, arXiv:2610.34777), persistent private data-flow accounting (Stanley et al., arXiv:2604.19657),
   hash-chained harness state-transfer auditing (Shah & Kathrotia, arXiv:2611.23346), order-bound payment
   signatures (You et al., arXiv:2611.25821), and visual robotics commit gates (Zhu et al., arXiv:2611.14115).
2. Plain-language safety guidance on /get-involved/labs/ for automated benchmark task auditing across
   broken environments (Wang, Bianchi, Zou et al., arXiv:2605.26079) and pre-search rubric locks plus
   attachment channel parity against deep-research Agenda Seeding (Luo et al., arXiv:2611.20045; arXiv:2610.34777).
3. Community-voiced FAQ guidance on /support/ answering how attachments and instruction-free web yardsticks
   bypass safety filters or steer research reports, and what stops tampered payment orders or unsafe physical moves.
4. Bidirectional footnote integrity, verified arxiv_cache.json presence, strict anti-leakage, zero negative
   parallelisms ('rather than', 'instead of'), zero em-dashes, and everyday sentence bounds (median <= 20.0w, max <= 35w).
"""

import json
from pathlib import Path
import re
import statistics
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
BUILDERS_HTML = SITE_ROOT / "content" / "get-involved" / "builders.html"
LABS_HTML = SITE_ROOT / "content" / "get-involved" / "labs.html"
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"
ARXIV_CACHE = SITE_ROOT / "scripts" / "arxiv_cache.json"

FORBIDDEN_EVERYDAY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
    "AgentCA",
    "HEAMS",
    "PySyft",
    "ALFWorld",
    "MMCT",
    "Scope-Gap",
    "OpenClaw",
    "MandateLock",
    "LEASH",
    "RoboRisk",
    "GAAP",
    "SWE-bench",
    "Terminal-Bench",
)

EXPECTED_ARXIV_IDS = (
    "2610.34777",
    "2611.20045",
    "2611.25821",
    "2611.23346",
    "2604.19657",
    "2611.14115",
    "2605.26079",
)


def _extract_everyday_body(html_text: str) -> str:
    body = html_text.split("---\n", 2)[2]
    body = re.sub(r"<(style|script|figure|svg|aside)\b.*?</\1>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
    return body


class SecurityAttachmentRubricMandateAndRoboticsGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.builders = BUILDERS_HTML.read_text(encoding="utf-8")
        cls.labs = LABS_HTML.read_text(encoding="utf-8")
        cls.support = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.arxiv_cache = json.loads(ARXIV_CACHE.read_text(encoding="utf-8"))

    def test_builders_attachment_state_transfer_mandate_and_robotics_fuses(self) -> None:
        self.assertIn("raised stage-two judge approval from 23 percent to 78 percent", self.builders)
        self.assertIn("bypassed all three safety stages on 5 of 19 targets", self.builders)
        self.assertIn("across 240 fault-injection runs, those boundary records localized root causes", self.builders)
        self.assertIn("Across 26,653 sampled payment authorizations, 98.7 percent", self.builders)
        self.assertIn("rejected all 10,800 modified mandates", self.builders)
        self.assertIn("across 92 simulated and 13 physical-robot tasks, visual gates cut physical harm", self.builders)

        for cite in ("2610.34777", "2604.19657", "2611.23346", "2611.25821", "2611.14115", "Niu", "Stanley", "Shah", "Nabrzyski", "Zhu"):
            self.assertIn(cite, self.builders, f"builders.html missing citation token {cite}")

    def test_labs_benchmark_audit_and_agenda_seeding_safeguards(self) -> None:
        self.assertIn("An automated audit of 168 benchmarks across nine domains", self.labs)
        self.assertIn("over 25.7 percent of tasks", self.labs)
        self.assertIn("lifted average scores by 9.9 percent and 9.6 percent", self.labs)
        self.assertIn("only 26.5 percent of 34 reviewed deep-research studies test planning", self.labs)
        self.assertIn("Across 3,520 sandboxed research runs", self.labs)
        self.assertIn("16 to 28 percent of reports", self.labs)

        for cite in ("2605.26079", "2611.20045", "2610.34777", "Bianchi", "Luo", "Niu"):
            self.assertIn(cite, self.labs, f"labs.html missing citation token {cite}")

    def test_support_attachment_agenda_and_mandate_robotics_faqs(self) -> None:
        self.assertIn(
            "<h3>Can an attacker steer an automated research report or slip past safety checks using ordinary attachments and web pages?</h3>",
            self.support,
        )
        self.assertIn("from 23 percent to 78 percent and bypassed all three stages on 5 of 19 targets", self.support)
        self.assertIn("16 to 28 percent of reports", self.support)
        self.assertIn(
            "<h3>If I let an assistant pay a bill or steer a physical machine, what stops a tampered order or an unsafe move?</h3>",
            self.support,
        )
        self.assertIn("Across 26,653 sampled digital dollar payment authorizations, 98.7 percent", self.support)
        self.assertIn("rejected all 10,800 modified payment orders", self.support)
        self.assertIn("Across 92 simulated tasks and 13 physical-robot trials in five hazard categories", self.support)

        for cite in ("2610.34777", "2611.20045", "2604.19657", "2611.23346", "2611.25821", "2611.14115"):
            self.assertIn(cite, self.support, f"support.html missing citation token {cite}")

    def test_arxiv_cache_and_footnote_anchor_integrity(self) -> None:
        for arxiv_id in EXPECTED_ARXIV_IDS:
            self.assertIn(arxiv_id, self.arxiv_cache, f"arxiv_cache.json missing {arxiv_id}")
        for label, html_text in (("builders.html", self.builders), ("labs.html", self.labs), ("support.html", self.support)):
            refs = set(re.findall(r'href="#(fn\d+)"', html_text))
            defs = set(re.findall(r'id="(fn\d+)"', html_text))
            self.assertTrue(refs.issubset(defs), f"{label} has broken footnote refs: {sorted(refs - defs)}")

    def test_anti_leakage_zero_contrasts_and_sentence_bounds(self) -> None:
        for label, html_text in (
            ("builders.html", self.builders),
            ("labs.html", self.labs),
            ("support.html", self.support),
        ):
            body = _extract_everyday_body(html_text)
            for leak in FORBIDDEN_EVERYDAY_LEAKS:
                self.assertNotIn(leak, body, f"{label} leaked '{leak}' into everyday body prose")
            self.assertNotIn("\u2014", body, f"{label} contains em-dash in body prose")
            self.assertNotIn("rather than", body.lower(), f"{label} contains 'rather than' in body prose")
            self.assertNotIn("instead of", body.lower(), f"{label} contains 'instead of' in body prose")

            ps = re.findall(r"<(?:p|li|h3)\b[^>]*>(.*?)</(?:p|li|h3)>", body, flags=re.DOTALL)
            sentences = []
            for p in ps:
                ct = re.sub(r"<sup[^>]*>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{label} median sentence length > 20.0")
            self.assertLessEqual(max(counts), 35, f"{label} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
