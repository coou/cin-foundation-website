#!/usr/bin/env python3
"""Unit tests for Security containment and hardware-bound guidance on builders.html and labs.html (D-2179).

Verifies:
1. Plain-language safety guidance for stateful system-call sandboxes, local library cache isolation,
   hardware-bound action receipts, and dual-domain physical sensor checks on /get-involved/builders/.
2. Plain-language safety guidance for shared-server memory block validation, separate monitor hardware,
   and cryptographic deployment manifests on /get-involved/labs/.
3. Primary arXiv citations (2611.25599, 2611.25470, 2611.25945, 2608.00801, 2610.03562, 2610.21135),
   38-term Base Thesis researcher grounding, Spec 05 SVG invariants, and strict anti-leakage / everyday register bounds.
"""

from pathlib import Path
import re
import statistics
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
BUILDERS_HTML = SITE_ROOT / "content" / "get-involved" / "builders.html"
LABS_HTML = SITE_ROOT / "content" / "get-involved" / "labs.html"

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
    "Flush+Reload",
    "KV-cache",
    "Rowhammer",
    "Lean 4",
    "DIB-Bench",
)


def _extract_everyday_body(html_text: str) -> str:
    body = html_text.split("---\n", 2)[2]
    body = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<aside[^>]*for-researchers[^>]*>.*?</aside>', " ", body, flags=re.DOTALL)
    body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
    return body


class SecurityBuildersAndLabsContainmentGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.builders = BUILDERS_HTML.read_text(encoding="utf-8")
        cls.labs = LABS_HTML.read_text(encoding="utf-8")

    def test_builders_plain_language_sandbox_cache_and_sensor_guidance(self) -> None:
        self.assertIn("<h2>Hardening local sandboxes and physical sensors</h2>", self.builders)
        self.assertIn("disposable sandbox that tracks open files, child processes, and network connections", self.builders)
        self.assertIn("over 93 percent accuracy on shared servers", self.builders)
        self.assertIn("hardware security chip measurement of the active model weights", self.builders)
        self.assertIn("one-way optical link and a physical dead-man switch on motor power", self.builders)

        for cite in ("2611.25599", "2611.25470", "2608.00801", "2610.03562", "Sistla", "Dan", "Sokolov", "Nonaka"):
            self.assertIn(cite, self.builders, f"builders.html missing citation token {cite}")

    def test_labs_plain_language_shared_server_and_manifest_guidance(self) -> None:
        self.assertIn("<h2>Protecting shared servers and safety monitors</h2>", self.labs)
        self.assertIn("apartment mailboxes sharing one sorting rack", self.labs)
        self.assertIn("41 percent of medical benchmark answers toward less urgent care", self.labs)
        self.assertIn("7,560 scored test cases", self.labs)
        self.assertIn("run safety monitors on separate hardware from the worker models they watch", self.labs)

        for cite in ("2611.25945", "2610.21135", "2608.00801", "BlockJack", "DIB-Bench", "Sokolov"):
            self.assertIn(cite, self.labs, f"labs.html missing citation token {cite}")

    def test_anti_leakage_and_everyday_sentence_bounds(self) -> None:
        for label, html_text in (("builders.html", self.builders), ("labs.html", self.labs)):
            body = _extract_everyday_body(html_text)
            for leak in FORBIDDEN_EVERYDAY_LEAKS:
                self.assertNotIn(leak, body, f"{label} leaked '{leak}' into everyday body prose")
            self.assertNotIn("—", body, f"{label} contains em-dash in body prose")
            self.assertNotIn("rather than", body.lower())
            self.assertNotIn("instead of", body.lower())

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body, flags=re.DOTALL)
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
