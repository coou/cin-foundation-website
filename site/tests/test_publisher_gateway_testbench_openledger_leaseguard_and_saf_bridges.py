#!/usr/bin/env python3
"""Deterministic regression suite for Publisher D-2385 upgrades across three
conflict-free ORG essays on cintnet.org:
1. site/content/blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html
   - Junru Zhu, Yixin Yang, Xiaoqing Ding, and Ruoyu Qi (`arXiv:2609.24077`, LeaseGuard)
     incumbent-preserving admission control across 60 conflict trials (73.3% -> 0%)
   - Meghana Aparna Sistla et al. (`arXiv:2611.25599`, Tether) Lean 4 system-call sandboxes (<5% false alarms)
   - Cohort B safety-paper bridges: Redwood Research, Transluce, Goodfire, Palisade Research
2. site/content/blog/why-faster-code-still-waits-on-the-test-bench.html
   - bycloud (`Mcet7uKf_c0`, t=28s, t=345s, t=835s) 2.8T/80B sparse model, scaling fits, 21% MFU
   - Nur Ahmed & Muntasir Wahed (`arXiv:2010.15581`) compute divide across 171,394 papers
   - Cohort B safety-paper bridges: METR, EleutherAI, TruthfulAI, Conjecture
3. site/content/blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html
   - bycloud (`Mcet7uKf_c0`, t=778s) organic pre-training corpora with zero model distillation
   - Nur Ahmed & Muntasir Wahed (`arXiv:2010.15581`) compute divide locking out smaller universities
   - Cohort B safety-paper bridges: David Krueger AI Safety Lab, Apollo Research, Goodfire, EleutherAI
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import statistics
import unittest


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
BLOG_DIR = CONTENT_DIR / "blog"
SAFETY_PAPERS_DIR = CONTENT_DIR / "labs" / "safety-papers"
ARXIV_CACHE_PATH = SITE_DIR / "scripts" / "arxiv_cache.json"

ESSAY_CASES: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html",
        (
            "https://arxiv.org/abs/2609.24077",
            "LeaseGuard",
            "Junru Zhu",
            "Yixin Yang",
            "73.3 percent",
            "https://arxiv.org/abs/2611.25599",
            "Tether",
            "Meghana Aparna Sistla",
            "Lean 4",
        ),
        (
            "redwood-research",
            "transluce",
            "goodfire",
            "palisade-research",
        ),
    ),
    (
        "why-faster-code-still-waits-on-the-test-bench.html",
        (
            "https://www.youtube.com/watch?v=Mcet7uKf_c0&amp;t=28s",
            "https://www.youtube.com/watch?v=Mcet7uKf_c0&amp;t=345s",
            "https://www.youtube.com/watch?v=Mcet7uKf_c0&amp;t=835s",
            "https://arxiv.org/abs/2010.15581",
            "Nur Ahmed",
            "Muntasir Wahed",
            "171,394",
        ),
        (
            "metr",
            "eleutherai",
            "truthful-ai",
            "conjecture",
        ),
    ),
    (
        "how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html",
        (
            "https://www.youtube.com/watch?v=Mcet7uKf_c0&amp;t=778s",
            "https://arxiv.org/abs/2010.15581",
            "Nur Ahmed",
            "Muntasir Wahed",
            "171,394",
        ),
        (
            "krueger-lab",
            "apollo-research",
            "goodfire",
            "eleutherai",
        ),
    ),
)

CACHED_ARXIV_KEYS: tuple[str, ...] = (
    "2609.24077",
    "2611.25599",
    "2010.15581",
)


class PublisherGatewayTestbenchOpenledgerLeaseguardAndSafBridgesTests(unittest.TestCase):
    def test_cached_arxiv_records_and_timestamped_podcast_citations(self) -> None:
        cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))
        for key in CACHED_ARXIV_KEYS:
            self.assertIn(key, cache, f"scripts/arxiv_cache.json missing verified entry {key}")
            self.assertTrue(cache[key].get("title"), f"{key} missing title in arxiv_cache.json")
            self.assertTrue(cache[key].get("authors"), f"{key} missing authors in arxiv_cache.json")

        for filename, expected_tokens, saf_slugs in ESSAY_CASES:
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            for tok in expected_tokens:
                self.assertIn(tok, raw, f"{filename} missing expected evidence token {tok!r}")
            for slug in saf_slugs:
                route = f"/labs/safety-papers/{slug}/"
                self.assertIn(route, raw, f"{filename} missing Cohort B safety-paper bridge {route}")
                self.assertTrue(
                    (SAFETY_PAPERS_DIR / f"{slug}.html").is_file(),
                    f"Target safety paper {slug}.html does not exist on disk",
                )

    def test_footnote_anchors_and_researcher_disclosures_intact(self) -> None:
        for filename, _, _ in ESSAY_CASES:
            raw = (BLOG_DIR / filename).read_text(encoding="utf-8")
            fn_sec = re.search(r'<section class="footnotes">(.*?)</section>', raw, flags=re.S)
            self.assertIsNotNone(fn_sec, f"{filename} missing footnotes section")
            cited = set(re.findall(r'href="#(fn\d+)"', raw))
            defined = set(re.findall(r'id="(fn\d+)"', fn_sec.group(1)))
            self.assertTrue(cited.issubset(defined), f"{filename} broken footnote refs: {cited - defined}")

            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertEqual(len(asides), 1, f"{filename} expected exactly 1 researcher aside")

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
