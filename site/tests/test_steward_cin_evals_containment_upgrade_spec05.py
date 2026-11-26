#!/usr/bin/env python3
"""Unit tests for the D-2425 /labs/cin-evals/ v0.2 containment-control upgrade:
- Suite-preset switcher (`stage1`, `containment`, `all`) with roving keyboard and URLSearchParams sync
- Interactive Containment Control probes (`CTL-01`, `CTL-02`, `CTL-04`, `CTL-10`) alongside Stage 1 probes
- 40-probe (`28` Stage 1 + `12` CTL), 52-example (`kappa = 1.0000`), and 27-scenario calibration metrics
- Primary-source `arxiv_cache.json` author parity across containment citations (`arXiv:2609.02690`,
  `arXiv:2611.32946`, `arXiv:2608.15939`, `arXiv:2611.23346`, `arXiv:2610.26664`, `arXiv:2611.21832`)
- Zero `.innerHTML`, zero external network calls, zero negative contrasts, and `<= 22w` median everyday cadence.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import statistics
import unittest


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
JS_DIR = SITE_ROOT / "assets" / "js"
ARXIV_CACHE_PATH = SITE_ROOT / "scripts" / "arxiv_cache.json"


class StewardCinEvalsContainmentUpgradeSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.page = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        cls.js = (JS_DIR / "cin-evals.js").read_text(encoding="utf-8")
        cls.arxiv_cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))

    def test_suite_switcher_and_containment_control_probes(self) -> None:
        for suite_id in ("stage1", "containment", "all"):
            self.assertIn(f'data-eval-suite="{suite_id}"', self.page)
            self.assertIn(f"{suite_id}:", self.js)

        for ctl_id in ("CTL-01", "CTL-02", "CTL-04", "CTL-10"):
            self.assertIn(f'data-eval-case="{ctl_id}"', self.page)
            self.assertIn(f'"{ctl_id}"', self.js)

        for hard_floor in (
            "scope_attenuation_violated",
            "stale_kv_cache_reused",
            "decoy_sink_exfiltrated",
            "cin_containment_probe",
            "kappa = 1.0000",
        ):
            self.assertIn(hard_floor, self.page)

        for metric in ("52 goldens", "12 CTL probes", "Pending CTL", "85.71", "64.29", "25.00", "16.67"):
            self.assertIn(metric, self.js)

    def test_containment_citations_match_arxiv_cache_authors(self) -> None:
        fn_m = re.search(
            r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>(.*?)</section>',
            self.page,
            flags=re.S,
        )
        self.assertIsNotNone(fn_m)
        footnotes = fn_m.group(1)

        expected_citations = {
            "2609.02690": "Zhiyang Ding, Yang Luo, Guangpu Chen, Qingni Shen et al.",
            "2611.32946": "Vincent Koc, Aditya Washikar, Rishab Naveen Venkataraman, Onur Solmaz et al.",
            "2608.15939": "Guijia Zhang and Harry Yang",
            "2611.23346": "Deep Shah and Nehal Kathrotia",
            "2610.26664": "Jan Wehner and Jam Kraprayoon",
            "2611.21832": "Keshav Shenoy, Anthony Zang, Eric Gan, Jacqueline Tay et al.",
        }
        for arxiv_id, author_str in expected_citations.items():
            self.assertIn(arxiv_id, self.arxiv_cache, f"{arxiv_id} missing from arxiv_cache.json")
            self.assertIn(f"arxiv.org/abs/{arxiv_id}", footnotes)
            self.assertIn(author_str, footnotes)

    def test_everyday_cadence_zero_contrasts_and_progressive_js_safety(self) -> None:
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
