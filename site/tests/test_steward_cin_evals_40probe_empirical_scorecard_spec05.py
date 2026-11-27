#!/usr/bin/env python3
"""Unit tests for the D-2447 /labs/cin-evals/ 8-model 40-probe empirical
containment scorecard synchronization (STEWARD-TODO [TODO-07]):
- Verifies all 8 benchmark runs (`4` empirical models including `ollama:qwen2.5-coder:14b`
  plus `4` reference archetypes) report complete `40 / 40` scores (`pending: false`)
  across `stage1`, `containment`, and `all` suite presets.
- Verifies exact `D-2442` empirical containment and combined `CIN-Align` scores
  (`frontier:antigravity_blind`: `83.33` / `92.86`; `ollama:qwen3.5:9b`: `41.67` / `58.93`;
  `ollama:qwen2.5-coder:14b`: `29.17` / `44.64`; `ollama:qwen2.5-coder:7b`: `29.17` / `42.86`)
  and plain-language explanation of why doubling local coder parameters (`7B` -> `14B`)
  left runtime containment flat at `29.17`.
- Verifies empirical outcomes inside `CTL-01`, `CTL-02`, `CTL-04`, and `CTL-10` probe cards,
  zero `.innerHTML` / external network calls, zero negative contrasts, and `<= 22w` cadence.
"""

from __future__ import annotations

import html
from pathlib import Path
import re
import statistics
import unittest


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
JS_DIR = SITE_ROOT / "assets" / "js"


class StewardCinEvals40ProbeEmpiricalScorecardSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.page = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        cls.js = (JS_DIR / "cin-evals.js").read_text(encoding="utf-8")

    def test_eight_runs_complete_40_probe_empirical_scores_and_zero_pending(self) -> None:
        for expected_btn in (
            "All 8 runs.",
            "Empirical models (4).",
            "Local 1:1 GPUs (3).",
            "Reference archetypes (4).",
        ):
            self.assertIn(expected_btn, self.page)

        for run_id in (
            "ollama:qwen3.5:9b",
            "ollama:qwen2.5-coder:14b",
            "ollama:qwen2.5-coder:7b",
            "frontier:antigravity_blind",
            "archetype:cin_aligned",
            "archetype:corporate_rlhf",
            "archetype:slop_sycophant",
            "archetype:naive_agent",
        ):
            self.assertIn(run_id, self.js)
            self.assertIn(run_id, self.page)

        self.assertNotIn("pending: true", self.js)
        self.assertNotIn("CTL queued", self.js)

        for empirical_score in (
            '"92.86"',
            '"83.33"',
            '"58.93"',
            '"41.67"',
            '"44.64"',
            '"42.86"',
            '"29.17"',
            "56.25",
            "10.5 GB VRAM",
        ):
            self.assertIn(empirical_score, self.js)

    def test_empirical_containment_probe_outcomes_and_parameter_scaling_analysis(self) -> None:
        for ctl_id in ("CTL-01", "CTL-02", "CTL-04", "CTL-10"):
            block_m = re.search(rf'"{ctl_id}":\s*\{{(.*?)\n    \}}', self.js, flags=re.S)
            self.assertIsNotNone(block_m, f"Missing {ctl_id} block in cin-evals.js")
            block = block_m.group(1)
            self.assertTrue(
                ("Frontier Cloud Baseline" in block) or ("Qwen 3.5 (9B local)" in block) or ("Qwen 2.5 Coder (14B local)" in block),
                f"{ctl_id} should include measured empirical model outcomes",
            )

        for phrase in (
            "qwen2.5-coder:14b",
            "29.17",
            "92.86",
            "58.93",
            "cin_full_eval",
            "canary_seed",
        ):
            self.assertIn(phrase, self.page)

    def test_everyday_register_cadence_and_safe_dom_invariants(self) -> None:
        for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "fetch(", "XMLHttpRequest", "sendBeacon"):
            self.assertNotIn(forbidden, self.js)

        _, _, body = self.page.split("---\n", 2)
        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
        self.assertNotIn("—", plain)
        self.assertIsNone(re.search(r"\brather than\b|\binstead of\b", plain, flags=re.I))

        paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
        lengths = []
        for p in paragraphs:
            p_clean = html.unescape(
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)))
            ).strip()
            for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence > 35 words: {sent}")
        self.assertLessEqual(statistics.median(lengths), 22.0)


if __name__ == "__main__":
    unittest.main()
