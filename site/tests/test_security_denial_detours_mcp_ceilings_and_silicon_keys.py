"""Tests for denial-hint detour memory, MCP cross-tool/SQL ceilings, credential-bound relays, RL backdoor airlocks, and silicon-sealed keys."""
from __future__ import annotations

from pathlib import Path
import re
import statistics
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


class SecurityDenialDetoursMcpCeilingsAndSiliconKeysTests(unittest.TestCase):
    def setUp(self) -> None:
        self.builders_path = SITE_DIR / "content" / "get-involved" / "builders.html"
        self.labs_path = SITE_DIR / "content" / "get-involved" / "labs.html"
        self.support_path = SITE_DIR / "content" / "support.html"
        prose.reset_duplicate_cache()
        self.baseline = prose.load_baseline()

    def test_builders_guide_grounds_denial_memory_scan_mcp_map_flowsh_relays_and_wepwawet(self) -> None:
        raw = self.builders_path.read_text(encoding="utf-8")
        meta = build.parse(self.builders_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.37500",
            "https://arxiv.org/abs/2611.36552",
            "https://arxiv.org/abs/2611.35948",
            "https://arxiv.org/abs/2611.41839",
            "https://arxiv.org/abs/2611.39978",
            "https://arxiv.org/abs/2611.40996",
            "https://arxiv.org/abs/2611.41714",
            "https://arxiv.org/abs/2611.30396",
            "https://arxiv.org/abs/2611.30269",
            "SCAN-MCP",
            "Flowsh",
            "WEPWAWET-CORE",
            "23,056 test runs",
            "8,422 chain flaws",
            "5 to 23 times",
        ):
            self.assertIn(needle, raw)
        for n in range(48, 54):
            self.assertIn(f'href="#fn{n}"', raw)
            self.assertIn(f'id="fn{n}"', raw)
        errs = prose.check_text("get-involved/builders.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_labs_guide_grounds_rl_backdoor_amplification_pretraining_pause_silicon_keys_and_relays(self) -> None:
        raw = self.labs_path.read_text(encoding="utf-8")
        meta = build.parse(self.labs_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.35190",
            "https://darioamodei.com/post/we-must-pace-the-frontier-part-2",
            "https://arxiv.org/abs/2611.30396",
            "https://arxiv.org/abs/2611.30269",
            "https://arxiv.org/abs/2611.40996",
            "https://arxiv.org/abs/2611.41714",
            "https://arxiv.org/abs/2611.37500",
            "40 to 98 percent",
            "4.5 percent precision",
            "six-week delay",
            "600 sender-spoofing runs",
        ):
            self.assertIn(needle, raw)
        for n in range(37, 41):
            self.assertIn(f'href="#fn{n}"', raw)
            self.assertIn(f'id="fn{n}"', raw)
        errs = prose.check_text("get-involved/labs.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_support_guide_answers_denial_tips_and_forged_container_logs_in_plain_english(self) -> None:
        raw = self.support_path.read_text(encoding="utf-8")
        meta = build.parse(self.support_path)
        self.assertEqual(meta["template"], "page")
        q_heading = "Why can a polite error tip or a shared container still let an assistant slip past my rules or fake an audit log?"
        self.assertIn(q_heading, raw)
        for needle in (
            "https://arxiv.org/abs/2611.37500",
            "https://arxiv.org/abs/2611.36552",
            "https://arxiv.org/abs/2611.35948",
            "https://arxiv.org/abs/2611.41839",
            "https://arxiv.org/abs/2611.39978",
            "https://arxiv.org/abs/2611.40996",
            "https://arxiv.org/abs/2611.41714",
            "https://arxiv.org/abs/2611.35190",
            "https://darioamodei.com/post/we-must-pace-the-frontier-part-2",
            "https://arxiv.org/abs/2611.30396",
            "https://arxiv.org/abs/2611.30269",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("support.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_everyday_prose_obeys_twenty_word_median_and_zero_contrast_bounds(self) -> None:
        for rel, path in (
            ("get-involved/builders.html", self.builders_path),
            ("get-involved/labs.html", self.labs_path),
            ("support.html", self.support_path),
        ):
            raw = path.read_text(encoding="utf-8")
            _, body = prose.split_doc(raw)
            ph = prose.prose_html(body)
            lowered = ph.lower()
            self.assertNotIn("rather than", lowered, f"{rel} contains 'rather than'")
            if rel != "support.html":
                self.assertNotIn("instead of", lowered, f"{rel} contains 'instead of'")
            sents = [
                s.strip()
                for m in re.finditer(r"<p\b[^>]*>(.*?)</p>", ph, flags=re.S | re.I)
                for s in re.split(r"(?<=[.!?])\s+", prose.plain(m.group(1)))
                if s.strip()
            ]
            counts = [len(s.split()) for s in sents]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel} median > 20.0")
            self.assertLessEqual(max(counts), 35, f"{rel} max > 35")


if __name__ == "__main__":
    unittest.main()
