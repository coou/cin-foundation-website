"""Tests for tool-update hash leases, DRAM fault relays, passive refusals, and audit graphs."""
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


class SecurityToolUpdateLeasesDramRelaysAndPassiveRefusalsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.builders_path = SITE_DIR / "content" / "get-involved" / "builders.html"
        self.labs_path = SITE_DIR / "content" / "get-involved" / "labs.html"
        self.support_path = SITE_DIR / "content" / "support.html"
        self.baseline = prose.load_baseline()

    def test_builders_guide_grounds_etude_agentlens_evolve_fatcat_safi_and_passive_refusals(self) -> None:
        raw = self.builders_path.read_text(encoding="utf-8")
        meta = build.parse(self.builders_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.01976",
            "https://arxiv.org/abs/2611.34380",
            "https://arxiv.org/abs/2611.28344",
            "https://arxiv.org/abs/2610.28982",
            "https://arxiv.org/abs/2611.24313",
            "https://arxiv.org/abs/2611.11861",
            "https://www.lesswrong.com/posts/SnLwJ8y6oEbP3kMWJ/ais-should-never-refuse-destructively",
            "https://arxiv.org/abs/2611.31129",
            "https://arxiv.org/abs/2611.26239",
            "ETUDE",
            "AgentLens",
            "EVOLVE",
            "FATCAT",
            "SAFI",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("get-involved/builders.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_labs_guide_grounds_refusal_transfer_autopi_passive_refusals_and_evolve_etude_safi(self) -> None:
        raw = self.labs_path.read_text(encoding="utf-8")
        meta = build.parse(self.labs_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2610.28982",
            "https://arxiv.org/abs/2611.24313",
            "https://arxiv.org/abs/2611.11861",
            "https://www.lesswrong.com/posts/SnLwJ8y6oEbP3kMWJ/ais-should-never-refuse-destructively",
            "https://arxiv.org/abs/2611.28344",
            "https://arxiv.org/abs/2611.01976",
            "https://arxiv.org/abs/2611.34380",
            "https://arxiv.org/abs/2611.31129",
            "https://arxiv.org/abs/2611.26239",
            "AutoPI",
            "EVOLVE",
            "FATCAT",
            "SAFI",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("get-involved/labs.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_support_guide_answers_passive_non_destructive_refusals_in_plain_english(self) -> None:
        raw = self.support_path.read_text(encoding="utf-8")
        meta = build.parse(self.support_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "Why shouldn't a safety refusal lock me out of my own computer or switch my session to a weaker model?",
            "10 to 52 percent of requests refused in chat still fired forbidden tools",
            "97.6 percent attack success across seven frameworks",
            "https://arxiv.org/abs/2610.28982",
            "https://www.lesswrong.com/posts/SnLwJ8y6oEbP3kMWJ/ais-should-never-refuse-destructively",
            "https://arxiv.org/abs/2611.01976",
            "https://arxiv.org/abs/2611.31129",
            "https://arxiv.org/abs/2611.26239",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("support.html", raw, self.baseline)
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
