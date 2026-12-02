"""Tests for differential hook-precision checks, synchronous decision logs, remote MCP eras, seL4 domains, DRAM isolation, and sensor-privacy filters."""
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


class SecurityHookPrecisionSynchronousLogsSel4DramAndSensorPrivacyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.builders_path = SITE_DIR / "content" / "get-involved" / "builders.html"
        self.labs_path = SITE_DIR / "content" / "get-involved" / "labs.html"
        self.support_path = SITE_DIR / "content" / "support.html"
        prose.reset_duplicate_cache()
        self.baseline = prose.load_baseline()

    def test_builders_guide_grounds_oathpost_synchronous_logs_mcp_eras_sel4_npu_and_dram(self) -> None:
        raw = self.builders_path.read_text(encoding="utf-8")
        meta = build.parse(self.builders_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.40820",
            "https://arxiv.org/abs/2611.40782",
            "https://arxiv.org/abs/2611.41880",
            "https://arxiv.org/abs/2611.38113",
            "https://arxiv.org/abs/2611.37400",
            "https://arxiv.org/abs/2611.41785",
            "https://arxiv.org/abs/2611.40493",
            "https://cirg.org/statements/1/",
            "Oathpost",
            "seL4",
            "Hailo-8L",
            "ABLE",
            "1,360 test cases",
            "72.9 percent",
            "48 to 7 percent",
            "1.3 percent speed cost",
        ):
            self.assertIn(needle, raw)
        for n in range(56, 60):
            self.assertIn(f'href="#fn{n}"', raw)
            self.assertIn(f'id="fn{n}"', raw)
        errs = prose.check_text("get-involved/builders.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_labs_guide_grounds_co_attacks_dram_actuator_freshness_jailfloweval_and_cyber_parity(self) -> None:
        raw = self.labs_path.read_text(encoding="utf-8")
        meta = build.parse(self.labs_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.40062",
            "https://arxiv.org/abs/2611.40493",
            "https://arxiv.org/abs/2611.40593",
            "https://arxiv.org/abs/2611.41281",
            "https://arxiv.org/abs/2611.40063",
            "https://arxiv.org/abs/2611.40820",
            "https://arxiv.org/abs/2611.40782",
            "https://cirg.org/statements/1/",
            "JailFlowEval",
            "CVE-Bench",
            "CyberGym",
            "99.5 to 99.9 percent",
            "2,827 tested harmful intents",
            "198 paired tasks",
        ):
            self.assertIn(needle, raw)
        for n in range(41, 45):
            self.assertIn(f'href="#fn{n}"', raw)
            self.assertIn(f'id="fn{n}"', raw)
        errs = prose.check_text("get-involved/labs.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_support_guide_answers_sensor_location_lidar_and_prompt_secret_leaks(self) -> None:
        raw = self.support_path.read_text(encoding="utf-8")
        meta = build.parse(self.support_path)
        self.assertEqual(meta["template"], "page")
        q_heading = "Why isn't blurring faces, skipping color cameras, or checking the first step enough to keep private details safe?"
        self.assertIn(q_heading, raw)
        for needle in (
            "https://arxiv.org/abs/2611.40506",
            "https://arxiv.org/abs/2611.41205",
            "https://arxiv.org/abs/2611.41785",
            "https://arxiv.org/abs/2611.41281",
            "https://arxiv.org/abs/2611.40063",
            "https://arxiv.org/abs/2611.40820",
            "https://arxiv.org/abs/2611.40782",
            "https://arxiv.org/abs/2611.41880",
            "https://arxiv.org/abs/2611.38113",
            "https://arxiv.org/abs/2611.37400",
            "https://arxiv.org/abs/2611.40493",
            "https://arxiv.org/abs/2611.40062",
            "https://arxiv.org/abs/2611.40593",
            "https://cirg.org/statements/1/",
            "40.2 percent",
            "30.5 percent",
            "14.6 percent",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("support.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_everyday_prose_obeys_twenty_word_median_zero_leaks_and_adversarial_guard(self) -> None:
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

        adversarial = self.builders_path.read_text(encoding="utf-8").replace(
            "<h2>How to stress-test and build with us</h2>",
            "<p>This Base Thesis Markov Blanket sentence leaks internal labels.</p>\n<h2>How to stress-test and build with us</h2>",
            1,
        )
        adv_errs = prose.check_text("get-involved/builders.html", adversarial, self.baseline)
        self.assertTrue(adv_errs, "Expected prose.check_text to catch leaked internal labels")


if __name__ == "__main__":
    unittest.main()
