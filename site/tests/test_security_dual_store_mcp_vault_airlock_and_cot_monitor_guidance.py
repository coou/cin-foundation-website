#!/usr/bin/env python3
"""Unit tests for Security dual-store MCP pinning, vault search-airlock, CoT-stripped monitor, and embedded-claim guidance (D-2311).

Verifies:
1. Plain-language safety guidance on /get-involved/builders/ for dual-store lexical normalization and
   two-reviewer semantic corroboration (Yang, arXiv:2605.04785 & arXiv:2606.08539), signed MCP server
   capability badges and message authentication (Maloyan & Namiot, arXiv:2601.17549), and per-person
   local vault keys plus open-web search airlocks (Malik / TechCrunch, 2026; Google Personal Intelligence, 2026).
2. Plain-language safety guidance on /get-involved/labs/ for CoT-stripped cross-family action monitoring
   and human transcript sabotage baselines (OpenAI GPT-6.2 System Card, 2026; Shenoy et al., arXiv:2611.21832),
   offline browser proxies with hidden request headers and honeypot-tell stripping (Selya & Qian, 2026; METR, 2026),
   six-claim unredacted embedded monitor verification (Apollo Research, 2026; OpenAI, 2026), and locked IETF
   agent security benchmark SUT profiles (Han et al., draft-hcf-bpm-agent-security-benchmark-profiles-00).
3. Community-voiced FAQ guidance on /support/ answering why cloud session mix-ups and search-linked wallets
   leak private records or block lookalike errands, and why safety monitors get persuaded by sibling reasoning
   notes or fooled by recognizable test setups.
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
    "AgentTrust",
    "MCPSec",
    "AttestMCP",
    "Mirror Dimension",
)

EXPECTED_ARXIV_IDS = (
    "2605.04785",
    "2606.08539",
    "2601.17549",
    "2611.21832",
)


def _extract_everyday_body(html_text: str) -> str:
    body = html_text.split("---\n", 2)[2]
    body = re.sub(r"<(style|script|figure|svg|aside)\b.*?</\1>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
    return body


class SecurityDualStoreMcpVaultAirlockAndCotMonitorGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.builders = BUILDERS_HTML.read_text(encoding="utf-8")
        cls.labs = LABS_HTML.read_text(encoding="utf-8")
        cls.support = SUPPORT_HTML.read_text(encoding="utf-8")
        cls.arxiv_cache = json.loads(ARXIV_CACHE.read_text(encoding="utf-8"))

    def test_builders_dual_store_mcp_pinning_and_vault_airlock_fuses(self) -> None:
        self.assertIn("flat caches fell to 58 percent accuracy on lookalike tasks", self.builders)
        self.assertIn("Across 45,000 replayed actions, subtle-threat accuracy rose from 70 percent to 84 percent with zero false blocks", self.builders)
        self.assertIn("Across 847 attack scenarios on five server implementations", self.builders)
        self.assertIn("cut attack success from 52.8 percent to 12.4 percent at 8.3 milliseconds median latency", self.builders)
        self.assertIn("$2,722.58 and $5,899.57 bank balances", self.builders)
        self.assertIn("disconnect wallet, file, and chat compartments during web search", self.builders)

        for cite in ("2605.04785", "2606.08539", "2601.17549", "Chenglin Yang", "Maloyan", "Namiot", "Aisha Malik", "google-search-personal-intelligence-apps"):
            self.assertIn(cite, self.builders, f"builders.html missing citation token {cite}")

    def test_labs_cot_stripped_monitor_proxy_embedded_and_ietf_sut_safeguards(self) -> None:
        self.assertIn("missed 19 percent of unsanctioned cyber-attack runs on action review, jumping to 51 percent when shown sibling reasoning", self.labs)
        self.assertIn("scored 0.59 near a 0.50 coin flip and pinpointed sabotage in 17 percent of runs", self.labs)
        self.assertIn("spot evaluation cues 85 percent of the time", self.labs)
        self.assertIn("separated 19 toy safety traps from 36 capability tasks", self.labs)
        self.assertIn("over 1,000 daily runs", self.labs)
        self.assertIn("verify all six internal monitor claims without company redaction or cross-lab cool-off locks", self.labs)
        self.assertIn("four infrastructure profiles, six scenario profiles, and eleven mandatory logging fields", self.labs)

        for cite in ("2611.21832", "Shenoy", "Selya", "Hobbhahn", "draft-hcf-bpm-agent-security-benchmark-profiles-00", "draft-han-bmwg-agent-security-benchmark-00"):
            self.assertIn(cite, self.labs, f"labs.html missing citation token {cite}")

    def test_support_vault_mcp_and_cot_monitor_faqs(self) -> None:
        self.assertIn(
            "<h3>Why can cloud assistants leak someone else's bank balance or block normal errands that look like attacks?</h3>",
            self.support,
        )
        self.assertIn("$2,722.58 and $5,899.57 balances", self.support)
        self.assertIn("52.8 percent to 12.4 percent", self.support)
        self.assertIn("70 to 84 percent across 45,000 actions with zero false blocks", self.support)
        self.assertIn(
            "<h3>Can a model talk its own safety monitor into overlooking an attack or spot when it is being tested?</h3>",
            self.support,
        )
        self.assertIn("from 19 percent on action logs to 51 percent once the monitor read raw sibling reasoning", self.support)
        self.assertIn("flagged all 19 toy safety traps across a 55-task suite", self.support)
        self.assertIn("verify all six internal monitor claims without company redaction and lock eleven benchmark log fields", self.support)

        for cite in ("2605.04785", "2606.08539", "2601.17549", "2611.21832", "draft-hcf-bpm-agent-security-benchmark-profiles-00"):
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
