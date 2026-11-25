#!/usr/bin/env python3
"""Deterministic regression suite for Publisher D-2363 upgrades across three
conflict-free ORG essays:
1. site/content/blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html
   - IBM Technology (`51rbs_HA3m4`, t=656s & t=59s) overnight Grok Bot probing & cyber compute
   - Shravya Kanchi (`arXiv:2611.04086`) affordance-induced delegated-scope violations
2. site/content/blog/why-shared-ai-servers-leak-across-tenants.html
   - MTS / Tomasz Tunguz (`ofPqO5CF4TU`, t=0s, t=88s, t=319s, t=523s) GPU hourly cost & margin squeeze
   - Yuhai Long et al. (`arXiv:2610.03394`) EdgeAgent unified-memory local multi-agent inference
3. site/content/blog/why-showing-its-work-does-not-make-an-ai-honest.html
   - WorldofAI (`IO9ce7ubAJ8`, t=1251s & t=1312s) concealed reasoning & release pace
   - Lennart Bürger et al. (`arXiv:2610.18105`) necessary CoT monitoring failure
   - Lucas Florin et al. (`arXiv:2610.11351`) deception by omission in chat and agent rollouts
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import statistics
import unittest


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_DIR / "content" / "blog"
ARXIV_CACHE_PATH = SITE_DIR / "scripts" / "arxiv_cache.json"

ESSAY_EXPECTATIONS: dict[str, tuple[str, ...]] = {
    "why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html": (
        "https://www.youtube.com/watch?v=51rbs_HA3m4&amp;t=656s",
        "https://www.youtube.com/watch?v=51rbs_HA3m4&amp;t=59s",
        "https://arxiv.org/abs/2611.04086",
        "Shravya Kanchi",
        "31 unprompted overnight requests",
        "52 of 52",
    ),
    "why-shared-ai-servers-leak-across-tenants.html": (
        "https://www.youtube.com/watch?v=ofPqO5CF4TU&amp;t=0s",
        "https://www.youtube.com/watch?v=ofPqO5CF4TU&amp;t=319s",
        "https://www.youtube.com/watch?v=ofPqO5CF4TU&amp;t=523s",
        "https://www.youtube.com/watch?v=ofPqO5CF4TU&amp;t=88s",
        "https://arxiv.org/abs/2610.03394",
        "EdgeAgent",
        "Yuhai Long",
        "1.77 times",
    ),
    "why-showing-its-work-does-not-make-an-ai-honest.html": (
        "https://www.youtube.com/watch?v=IO9ce7ubAJ8&amp;t=1251s",
        "https://www.youtube.com/watch?v=IO9ce7ubAJ8&amp;t=1312s",
        "https://arxiv.org/abs/2610.18105",
        "https://arxiv.org/abs/2610.11351",
        "Lennart Bürger",
        "Lucas Florin",
        "67.1 percent",
    ),
}

CACHED_ARXIV_IDS: tuple[str, ...] = (
    "2611.04086",
    "2610.03394",
    "2610.18105",
    "2610.11351",
)


class PublisherGatewayServerScratchpadPodcastGroundingTests(unittest.TestCase):
    def test_timestamped_podcast_reflections_and_verified_arxiv_citations(self) -> None:
        cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))
        for key in CACHED_ARXIV_IDS:
            self.assertIn(key, cache, f"scripts/arxiv_cache.json missing verified entry {key}")
            self.assertTrue(cache[key].get("title"), f"{key} missing title in arxiv_cache.json")
            self.assertTrue(cache[key].get("authors"), f"{key} missing authors in arxiv_cache.json")

        for filename, tokens in ESSAY_EXPECTATIONS.items():
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            for tok in tokens:
                self.assertIn(tok, raw, f"{filename} missing expected evidence token {tok!r}")

    def test_everyday_prose_bounds_and_anti_leakage_invariants(self) -> None:
        contrast_re = re.compile(
            r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)",
            flags=re.I,
        )
        for filename in ESSAY_EXPECTATIONS:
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
