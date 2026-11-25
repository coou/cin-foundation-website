#!/usr/bin/env python3
"""Deterministic regression suite for Editor D-2374 prose polish and
authority-conservation grounding across four conflict-free cintnet.org pages:
1. site/content/blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html
   - Eliminates staged ', not ' heading contrast (`staged == 0` across all prose.py categories)
   - Replaces verbatim duplicate lede with distinct plain-English hook while keeping claim-first takeaway opening
   - Grounds Debenedetti et al. (`arXiv:2503.18813`), Kanchi (`arXiv:2611.04086`), Ding et al. (`arXiv:2609.02690`), and Sokolov (`arXiv:2608.00801`)
2. site/content/labs/simulations.html
   - Surfaces paired-seed 560-episode monotonic authority-conservation findings (`0.00%` vs `46.53%` and `21.18%`, `4.2%` benign holds, `25 percent` fee overhead)
   - Grounds `Tether` (`arXiv:2611.25599`), `MandateLock` (`arXiv:2611.25821`), `ShellBench` (`arXiv:2611.32946`), and unlisted peer schemas (`arXiv:2611.04086`)
3. site/content/blog/testing-closed-ai-models-without-leaking-secrets.html
   - De-duplicates front-matter lede vs opening takeaway paragraph
4. site/content/blog/why-shared-ai-servers-leak-across-tenants.html
   - De-duplicates front-matter lede vs opening takeaway paragraph and connects remote margin-pressure tier swaps to hardware attestation quotes
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import statistics
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
SCRIPTS_DIR = SITE_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prose  # type: ignore  # noqa: E402


EDITED_ARTICLES = (
    "blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html",
    "blog/testing-closed-ai-models-without-leaking-secrets.html",
    "blog/why-shared-ai-servers-leak-across-tenants.html",
)


class EditorMemoryAuthorityAndSimulationsPolishTests(unittest.TestCase):
    def test_zero_prose_gate_counts_and_distinct_ledes(self) -> None:
        for rel in (*EDITED_ARTICLES, "labs/simulations.html"):
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            counts = prose.measure(raw)
            for k, v in counts.items():
                self.assertEqual(v, 0, f"{rel} has nonzero prose.py {k}={v}")

        for rel in EDITED_ARTICLES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            meta, body = prose.split_doc(raw)
            lede = meta.get("lede", "").strip()
            takeaway = meta.get("takeaway", "").strip()
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel} missing first <p>")
            first_p_plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", first_p.group(1))).strip()
            self.assertNotEqual(lede, first_p_plain, f"{rel} still repeats lede verbatim in opening <p>")
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel} opening <p> must preserve claim-first takeaway lead",
            )

    def test_authority_conservation_and_cached_citations_grounded(self) -> None:
        cache = json.loads((SCRIPTS_DIR / "arxiv_cache.json").read_text(encoding="utf-8"))
        for key in (
            "2503.18813",
            "2608.00801",
            "2609.02690",
            "2611.04086",
            "2611.25599",
            "2611.25821",
            "2611.32946",
        ):
            self.assertIn(key, cache, f"arxiv_cache.json missing {key}")

        chore_html = (CONTENT_DIR / "blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("custodian, not a scratchpad", chore_html)
        self.assertIn("Treating a memory notebook as a user-owned custodian", chore_html)
        for tok in (
            "https://arxiv.org/abs/2503.18813",
            "https://arxiv.org/abs/2611.04086",
            "https://arxiv.org/abs/2609.02690",
            "https://arxiv.org/abs/2608.00801",
            "52 crossings in 52 runs",
        ):
            self.assertIn(tok, chore_html, f"chore-shortcut essay missing {tok!r}")

        sim_html = (CONTENT_DIR / "labs/simulations.html").read_text(encoding="utf-8")
        for tok in (
            "5. Holding permissions fixed when assistants learn from daily feedback",
            "https://arxiv.org/abs/2611.25599",
            "https://arxiv.org/abs/2611.25821",
            "https://arxiv.org/abs/2611.32946",
            "https://arxiv.org/abs/2611.04086",
            "46.53 percent",
            "21.18 percent",
            "0.00 percent",
            "4.2 percent",
            "26,653",
        ):
            self.assertIn(tok, sim_html, f"simulations.html missing {tok!r}")

    def test_everyday_sentence_and_paragraph_bounds(self) -> None:
        contrast_re = re.compile(
            r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)",
            flags=re.I,
        )
        for rel in (*EDITED_ARTICLES, "labs/simulations.html"):
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            _, body = prose.split_doc(raw)
            vis = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.S)
            vis = re.sub(r'<section class="footnotes">.*?</section>', " ", vis, flags=re.S)
            vis = re.sub(r"<(figure|style|script|form|nav)\b[^>]*>.*?</\1>", " ", vis, flags=re.S)

            sents: list[int] = []
            for m in re.finditer(r"<(?:p|li)(\s+[^>]*)?>(.*?)</(?:p|li)>", vis, flags=re.S):
                attrs = m.group(1) or ""
                if any(cls in attrs for cls in ("eyebrow", "label", "sim-field-hint")):
                    continue
                inner = re.sub(r"<sup\b[^>]*>.*?</sup>", "", m.group(2), flags=re.S)
                plain_blk = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
                if not plain_blk:
                    continue
                self.assertNotIn("—", plain_blk, f"{rel} contains em-dash in body prose")
                self.assertIsNone(contrast_re.search(plain_blk), f"{rel} contains negative contrast in {plain_blk!r}")
                if rel.startswith("blog/"):
                    self.assertLessEqual(len(plain_blk.split()), 70, f"{rel} paragraph > 70 words: {plain_blk}")
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', plain_blk):
                    words = s.strip().split()
                    if len(words) > 3:
                        max_cap = 34 if rel == "labs/simulations.html" else 35
                        self.assertLessEqual(len(words), max_cap, f"{rel} sentence > {max_cap}w ({len(words)}): {s}")
                        sents.append(len(words))
            self.assertLessEqual(statistics.median(sents), 20.0, f"{rel} median sentence > 20w")


if __name__ == "__main__":
    unittest.main()
