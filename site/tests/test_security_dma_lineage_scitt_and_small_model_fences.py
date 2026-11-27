"""Tests for DMA hardware latches, lineage-closed memory cleanup, SCITT continuity, and small-model fences."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

SITE_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SITE_DIR / "scripts"
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build  # noqa: E402
import prose  # noqa: E402


class SecurityDmaLineageScittAndSmallModelFencesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.builders_path = SITE_DIR / "content" / "get-involved" / "builders.html"
        self.labs_path = SITE_DIR / "content" / "get-involved" / "labs.html"
        self.support_path = SITE_DIR / "content" / "support.html"
        self.baseline = prose.load_baseline()

    def test_builders_guide_grounds_dma_lineage_quasi_and_scitt_profiles(self) -> None:
        raw = self.builders_path.read_text(encoding="utf-8")
        meta = build.parse(self.builders_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.17115",
            "https://arxiv.org/abs/2611.11506",
            "https://arxiv.org/abs/2611.19417",
            "https://arxiv.org/abs/2611.24135",
            "https://arxiv.org/abs/2611.26983",
            "https://arxiv.org/abs/2611.10403",
            "draft-raskar-scitt-agent-provenance-00",
            "draft-stafordtituss-agentic-mandate-evidence-02",
            "draft-thaha-scitt-agent-execution-evidence-02",
            "PULSAR-V",
            "AfterDeleteBench",
            "QUASI",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("get-involved/builders.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_labs_guide_grounds_caplite_planters_mistake_tradeoffs_and_lineage(self) -> None:
        raw = self.labs_path.read_text(encoding="utf-8")
        meta = build.parse(self.labs_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.17115",
            "https://arxiv.org/abs/2611.11506",
            "https://arxiv.org/abs/2611.19417",
            "https://arxiv.org/abs/2611.24135",
            "https://arxiv.org/abs/2611.26983",
            "https://arxiv.org/abs/2611.10403",
            "draft-raskar-scitt-agent-provenance-00",
            "draft-stafordtituss-agentic-mandate-evidence-02",
            "draft-thaha-scitt-agent-execution-evidence-02",
            "CapLite",
            "PlanTERS",
            "AfterDeleteBench",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("get-involved/labs.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_support_guide_answers_lineage_closed_memory_deletion_in_plain_english(self) -> None:
        raw = self.support_path.read_text(encoding="utf-8")
        meta = build.parse(self.support_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "When I delete a private note from my personal assistant, how do I make sure it disappears from learned habits too?",
            "73.5 percent of private facts recoverable",
            "https://arxiv.org/abs/2611.26983",
            "https://arxiv.org/abs/2611.24135",
            "https://arxiv.org/abs/2611.10403",
            "draft-stafordtituss-agentic-mandate-evidence-02",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("support.html", raw, self.baseline)
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
