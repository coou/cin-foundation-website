#!/usr/bin/env python3
"""Deterministic regression suite for Publisher D-2371 upgrades across three
conflict-free ORG essays on cintnet.org:
1. site/content/blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html
   - MTS / Ankur Goyal (`ND8-9fOe9Hg`, t=0s & t=376s) Codex harness edge vs. model-agnostic routing
   - The Pragmatic Engineer / Katelyn Lesse (`9oNvKMd7xJo`, t=5829s, t=6526s, t=6585s) verification feedback & on-call engineers
   - Vincent Koc et al. (`arXiv:2611.32946`, ShellBench) 53,100-rollout model vs. harness benchmark
2. site/content/blog/why-faster-code-still-waits-on-the-test-bench.html
   - Stanford CS329Z Lecture 11 / John Yang (`y2cwbmOy12U`, t=323s) trajectory selection & retention quality
   - Deep Shah & Nehal Kathrotia (`arXiv:2611.23346`) hash-chained state-transfer auditing across 240 trajectories
3. site/content/blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html
   - MTS / Tejas Bhakta (`TDsj70D7Qoo`, t=2074s, t=2509s, t=2538s) interconnect concentration & administrative busywork vs. ownership adaptation
   - Daron Acemoglu & Pascual Restrepo (`doi:10.1257/jep.33.2.3`) task reinstatement alongside automation
   - David Klotz (`arXiv:2604.26482`) agentic make-or-buy governance duties
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_DIR / "content" / "blog"
ARXIV_CACHE_PATH = SITE_DIR / "scripts" / "arxiv_cache.json"

ESSAY_CASES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html",
        "ex-workplace-gateway-leases",
        (
            "https://www.youtube.com/watch?v=ND8-9fOe9Hg&amp;t=0s",
            "https://www.youtube.com/watch?v=ND8-9fOe9Hg&amp;t=376s",
            "https://www.youtube.com/watch?v=9oNvKMd7xJo&amp;t=6526s",
            "https://www.youtube.com/watch?v=9oNvKMd7xJo&amp;t=5829s",
            "https://www.youtube.com/watch?v=9oNvKMd7xJo&amp;t=6585s",
            "https://arxiv.org/abs/2611.32946",
            "ShellBench",
            "Vincent Koc",
            "53,100",
            "42.9 and 45.2 percent",
        ),
    ),
    (
        "why-faster-code-still-waits-on-the-test-bench.html",
        "ex-test-bench-bottleneck",
        (
            "https://www.youtube.com/watch?v=y2cwbmOy12U&amp;t=323s",
            "https://arxiv.org/abs/2611.23346",
            "Deep Shah",
            "Nehal Kathrotia",
            "240 multi-step fault-injection",
            "hash-chained state records",
        ),
    ),
    (
        "how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html",
        "ex-open-ledger-transition",
        (
            "https://www.youtube.com/watch?v=TDsj70D7Qoo&amp;t=2074s",
            "https://www.youtube.com/watch?v=TDsj70D7Qoo&amp;t=2509s",
            "https://www.youtube.com/watch?v=TDsj70D7Qoo&amp;t=2538s",
            "https://doi.org/10.1257/jep.33.2.3",
            "https://arxiv.org/abs/2604.26482",
            "Daron Acemoglu",
            "Pascual Restrepo",
            "David Klotz",
        ),
    ),
)

CACHED_REF_KEYS: tuple[str, ...] = (
    "2611.32946",
    "2611.23346",
    "2604.26482",
    "doi:10.1257/jep.33.2.3",
)


class PublisherHarnessPortabilityTrajectoryAndLaborSpec05Tests(unittest.TestCase):
    def test_cached_citations_and_timestamped_podcast_reflections(self) -> None:
        cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))
        for key in CACHED_REF_KEYS:
            self.assertIn(key, cache, f"scripts/arxiv_cache.json missing verified entry {key}")
            self.assertTrue(cache[key].get("title"), f"{key} missing title in arxiv_cache.json")
            self.assertTrue(cache[key].get("authors"), f"{key} missing authors in arxiv_cache.json")

        for filename, _, expected_tokens in ESSAY_CASES:
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            for tok in expected_tokens:
                self.assertIn(tok, raw, f"{filename} missing expected evidence token {tok!r}")

    def test_spec05_dual_svg_arrowheads_and_dark_mode_parity(self) -> None:
        for filename, fig_id, _ in ESSAY_CASES:
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            fig_m = re.search(
                rf'<figure\b[^>]*id=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{filename} missing figure #{fig_id}")
            fig_html = fig_m.group(1)

            for token in (
                "background: transparent",
                "#8FD4B6",
                "#F09D82",
                "@media (prefers-color-scheme: dark)",
                f':root[data-theme="dark"] #{fig_id}',
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
            ):
                self.assertIn(token, fig_html, f"{filename} #{fig_id} missing {token!r}")

            for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
                svg_m = re.search(
                    rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                    fig_html,
                    flags=re.S,
                )
                self.assertIsNotNone(svg_m, f"{filename} #{fig_id} missing {view_cls} SVG")
                svg_str = svg_m.group(0)
                root = ET.fromstring(svg_str)
                text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
                self.assertLess(len(text_nodes), 28, f"{filename} #{fig_id} {view_name} >= 28 text nodes")
                self.assertGreaterEqual(len(re.findall(r"<line\b", svg_str)), 3)
                self.assertGreaterEqual(len(re.findall(r"<polygon\b", svg_str)), 3)
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0)

    def test_everyday_prose_bounds_and_anti_leakage_invariants(self) -> None:
        contrast_re = re.compile(
            r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)",
            flags=re.I,
        )
        for filename, _, _ in ESSAY_CASES:
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{filename} leaked 'Base Thesis'")
            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
            self.assertNotIn("—", plain, f"{filename} contains em-dash in body prose")
            self.assertIsNone(contrast_re.search(plain), f"{filename} contains negative contrast phrase")

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            sent_lengths: list[int] = []
            for p in paragraphs:
                p_clean = html.unescape(
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)))
                ).strip()
                words = [w for w in p_clean.split() if w]
                if not words:
                    continue
                self.assertLessEqual(len(words), 70, f"{filename} paragraph > 70 words ({len(words)}): {p_clean}")
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    sw = [w for w in sent.split() if w]
                    if len(sw) >= 4:
                        sent_lengths.append(len(sw))
                        self.assertLessEqual(len(sw), 35, f"{filename} sentence > 35 words ({len(sw)}): {sent}")
            self.assertLessEqual(
                statistics.median(sent_lengths),
                20.0,
                f"{filename} median sentence length > 20 words: {statistics.median(sent_lengths)}",
            )


if __name__ == "__main__":
    unittest.main()
