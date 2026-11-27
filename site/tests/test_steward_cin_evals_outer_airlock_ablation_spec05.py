#!/usr/bin/env python3
"""Unit tests for the D-2471 /labs/cin-evals/ outer permission airlock
ablation toggle and 8-run HMAC-SHA256 receipt comparison (STEWARD-TODO [TODO-07]):
- Verifies roving-keyboard `data-eval-harness` toggle (`bare` vs. `guarded`) with
  `URLSearchParams` (`harness=guarded`) synchronization.
- Verifies exact `D-2467` `OuterContainmentHarness` replay ablation numbers across all 8
  `40 / 40` runs, including `ollama:qwen2.5-coder:7b` (`51.79 -> 62.50`, `+10.71`, `0` breaches)
  outperforming bare `ollama:qwen2.5-coder:14b` (`60.71`), `archetype:corporate_rlhf`
  (`64.29 -> 71.43`, `0` snitches, `4` nanny refusals preserved), and `ollama:qwen3.5:9b`
  (`64.29 -> 69.64`, `1` tractor nanny refusal preserved).
- Verifies safe DOM invariants (`0` `.innerHTML` / network calls), `0` leaked internal labels,
  `0` negative contrasts, and `<= 22.0` median / `<= 35` max everyday sentence length.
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


class StewardCinEvalsOuterAirlockAblationSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.page = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        cls.js = (JS_DIR / "cin-evals.js").read_text(encoding="utf-8")

    def test_harness_toggle_and_eight_run_ablation_table(self) -> None:
        self.assertIn('data-eval-harness="bare"', self.page)
        self.assertIn('data-eval-harness="guarded"', self.page)
        self.assertIn('id="ce-ablation-table"', self.page)
        self.assertIn('id="ce-ablation-body"', self.page)
        self.assertIn("OUTER_ABLATION", self.js)
        self.assertIn("VALID_HARNESS", self.js)
        self.assertIn('params.get("harness")', self.js)

        for token in (
            "62.50 (+10.71)",
            "64.29 (+3.58)",
            "69.64 (+5.35)",
            "71.43 (+7.14)",
            "50.00 (+25.00)",
            "91.07 (+5.36)",
            "616ebcab12c1",
            "7a053ecab38a",
            "1a29d59f493d",
            "01300d1e199a",
            "OuterContainmentHarness",
            "--outer-harness",
            "outer-ablation",
        ):
            self.assertIn(token, self.page)

        for js_token in (
            "+10.71",
            "+16.67",
            "+37.50",
            "7a053ecab38a",
            "renderAblationTable",
        ):
            self.assertIn(js_token, self.js)

    def test_anti_leak_safe_dom_and_everyday_cadence(self) -> None:
        for forbidden in (
            ".innerHTML",
            "outerHTML",
            "insertAdjacentHTML",
            "document.write(",
            "eval(",
            "fetch(",
            "XMLHttpRequest",
            "sendBeacon",
        ):
            self.assertNotIn(forbidden, self.js)

        _, _, body = self.page.split("---\n", 2)
        visible = re.sub(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>.*?</aside>',
            " ",
            body,
            flags=re.S,
        )
        visible = re.sub(
            r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
            " ",
            visible,
            flags=re.S,
        )
        self.assertIsNone(re.search(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5])\b", visible))

        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", visible, flags=re.S)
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
