#!/usr/bin/env python3
"""Unit tests for Security memory-trap, federated ATI, double-blind enclave, canary, and oversight guidance (D-2253).

Verifies:
1. Plain-language safety guidance on /get-involved/builders/ for persistent memory risk-tier isolation
   (Liang et al., arXiv:2611.07554; Goel et al., arXiv:2611.20144) and federated peer-organization
   certificate and configuration verification (Nguyen & Husain, arXiv:2611.23202).
2. Plain-language safety guidance on /get-involved/labs/ for double-blind hardware-encrypted memory
   enclave safety audits (Trask et al., arXiv:2611.12604) and continuous blind canary probes catching
   post-deployment reseller prompt logging (HD Moore / Dragos Threat Research, 2026).
3. Community-voiced FAQ guidance on /support/ for persistent memory shortcut spillover and human
   alert-fatigue bounds / intervention-value routing (Turan, arXiv:2606.08919; Zhang et al., arXiv:2606.21399).
4. Strict anti-leakage, zero negative parallelisms ('rather than', 'instead of'), zero em-dashes, and
   everyday sentence bounds (median <= 20.0 words, max <= 35 words) across all three pages.
"""

from pathlib import Path
import re
import statistics
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
BUILDERS_HTML = SITE_ROOT / "content" / "get-involved" / "builders.html"
LABS_HTML = SITE_ROOT / "content" / "get-involved" / "labs.html"
SUPPORT_HTML = SITE_ROOT / "content" / "support.html"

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
)


def _extract_everyday_body(html_text: str) -> str:
    body = html_text.split("---\n", 2)[2]
    body = re.sub(r"<(style|script|figure|svg|aside)\b.*?</\1>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
    return body


class SecurityMemoryTrapATIDoubleBlindOversightGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.builders = BUILDERS_HTML.read_text(encoding="utf-8")
        cls.labs = LABS_HTML.read_text(encoding="utf-8")
        cls.support = SUPPORT_HTML.read_text(encoding="utf-8")

    def test_builders_memory_trap_heams_and_federated_ati_guidance(self) -> None:
        self.assertIn("chore shortcuts saved in memory raised unsafe high-stakes actions from under 1 percent to between 35 and 81 percent", self.builders)
        self.assertIn("Tag every saved memory note with its risk level, verify that deleted notes stay erased", self.builders)
        self.assertIn("raised cross-organisation attack containment from 43 percent to 84 percent at 174 microseconds of overhead per request", self.builders)

        for cite in ("2611.07554", "2611.20144", "2611.23202", "Liang", "Goel", "Nguyen"):
            self.assertIn(cite, self.builders, f"builders.html missing citation token {cite}")

    def test_labs_double_blind_enclave_and_canary_probe_guidance(self) -> None:
        self.assertIn("Hardware-encrypted memory enclaves resolve that deadlock by running private safety suites against proprietary weights", self.labs)
        self.assertIn("two million prompts seeded with unique canary credentials exposed unauthorized access and reseller prompt logging", self.labs)
        self.assertIn("Seed blind canary probes continuously across serving partners", self.labs)

        for cite in ("2611.12604", "ai-supply-chain-security-canary-tokens", "Trask", "Dragos"):
            self.assertIn(cite, self.labs, f"labs.html missing citation token {cite}")

    def test_support_memory_spillover_and_oversight_fatigue_faqs(self) -> None:
        self.assertIn(
            "<h3>If I tell my personal assistant to skip asking me on routine chores, could it skip checks on serious tasks later?</h3>",
            self.support,
        )
        self.assertIn("from under 1 percent to between 35 and 81 percent", self.support)
        self.assertIn(
            "<h3>Why does adding more approval pop-ups sometimes make an automated assistant less safe?</h3>",
            self.support,
        )
        self.assertIn("cut human handoffs from 48 percent to 35 percent and lifted task success from 37 percent to 45 percent", self.support)

        for cite in ("2611.07554", "2611.20144", "2606.08919", "2606.21399", "Turan", "0.51 to 0.09"):
            self.assertIn(cite, self.support, f"support.html missing citation token {cite}")

    def test_anti_leakage_zero_contrasts_and_sentence_bounds(self) -> None:
        for label, html_text in (
            ("builders.html", self.builders),
            ("labs.html", self.labs),
            ("support.html", self.support),
        ):
            body = _extract_everyday_body(html_text)
            for leak in FORBIDDEN_EVERYDAY_LEAKS:
                self.assertNotIn(leak, body, f"{label} leaked '{leak}' into everyday body prose")
            self.assertNotIn("—", body, f"{label} contains em-dash in body prose")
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
