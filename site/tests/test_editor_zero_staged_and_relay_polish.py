#!/usr/bin/env python3
"""Deterministic regression suite for site-wide zero staged contrasts, claim-first
openings, and primary-source public-value handoffs across jury oversight, recommendation
profiles, AI labs, and builders guides (gemini-editor, D-2393)."""

from __future__ import annotations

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

import prose  # noqa: E402

EDITED_PAGES: tuple[str, ...] = (
    "blog/why-ai-judges-cannot-replace-a-human-jury.html",
    "blog/taking-back-your-recommendation-profile.html",
    "get-involved/labs.html",
    "get-involved/builders.html",
)

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
)


class EditorZeroStagedAndRelayPolishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel in EDITED_PAGES
        }

    def test_site_wide_zero_prose_problems_and_zero_staged_contrasts(self) -> None:
        pages = dict(prose.all_pages())
        baseline = prose.load_baseline()
        errs: list[str] = []
        totals = {k: 0 for k in prose.NEW_PAGE_LIMITS}
        for name, text in pages.items():
            errs.extend(prose.check_text(name, text, baseline))
            measured = prose.measure(text)
            for k, v in measured.items():
                totals[k] += v
        self.assertEqual(errs, [], f"Expected 0 prose gate errors, got: {errs}")
        self.assertEqual(
            totals,
            {k: 0 for k in prose.NEW_PAGE_LIMITS},
            f"Expected all site-wide prose totals at 0, got: {totals}",
        )

    def test_claim_first_lede_and_opening_paragraph_across_edited_pages(self) -> None:
        for rel, raw in self.texts.items():
            _, fm, body = raw.split("---", 2)
            m_takeaway = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            m_lede = re.search(r"^lede:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(m_takeaway, f"{rel} missing takeaway")
            self.assertIsNotNone(m_lede, f"{rel} missing lede")
            takeaway = m_takeaway.group(1).strip()

            m_first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(m_first_p, f"{rel} missing opening <p>")
            first_p = re.sub(r"<[^>]+>", "", m_first_p.group(1)).strip()
            self.assertTrue(
                first_p.startswith(takeaway[:45]),
                f"{rel} opening <p> must start with takeaway claim: {first_p[:80]!r}",
            )

    def test_everyday_cadence_zero_contrasts_and_anti_leak_invariants(self) -> None:
        for rel, raw in self.texts.items():
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked 'Base Thesis'")
            _, _, body = raw.split("---", 2)
            body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
            body_clean = re.sub(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>.*?</aside>',
                " ",
                body_clean,
                flags=re.S,
            )
            body_clean = re.sub(
                r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S
            )

            self.assertNotIn("—", body_clean, f"{rel} contains em-dash in body prose")
            self.assertNotIn("rather than", body_clean.lower(), f"{rel} contains 'rather than'")
            self.assertNotIn("instead of", body_clean.lower(), f"{rel} contains 'instead of'")
            self.assertIsNone(
                re.search(r"\bnot (?:just|only|merely)\b", body_clean, flags=re.I),
                f"{rel} contains 'not just/only/merely' in body prose",
            )
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_clean, f"{rel} leaked {leak!r} into body prose")

            blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S)
            sentences: list[str] = []
            for blk in blocks:
                plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
                plain = re.sub(r"<[^>]+>", " ", plain)
                plain = re.sub(r"\s+", " ", plain).strip()
                for s in re.split(r"(?<=[.!?])\s+", plain):
                    if len(s.split()) > 3:
                        sentences.append(s)
            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(lengths),
                22.0,
                f"{rel} median sentence length > 22w",
            )
            self.assertLessEqual(
                max(lengths),
                35,
                f"{rel} max sentence length > 35w: {max(lengths)}",
            )

    def test_verified_handoff_citations_and_author_provenance(self) -> None:
        rec = self.texts["blog/taking-back-your-recommendation-profile.html"]
        for token in (
            "arXiv:2611.11955",
            "Shiqi Zhang, Yang Fei, and Xiaokui Xiao",
            "arXiv:2610.14646",
            "Shiman Sheng and Mingyu Guo",
            "arXiv:2608.11794",
            "Adrian Rauchfleisch and Andreas Jungherr",
            "arXiv:2605.20706",
            "Reese Levine",
            "arXiv:2610.12878",
            "Avijit Ghosh",
        ):
            self.assertIn(token, rec)

        labs = self.texts["get-involved/labs.html"]
        for token in (
            "arXiv:2611.30848",
            "Frederic Lemieux and Shadi Abouzeid",
            "arXiv:2512.15688",
            "Adam Kaufman",
        ):
            self.assertIn(token, labs)

        builders = self.texts["get-involved/builders.html"]
        for token in (
            "arXiv:2608.15939",
            "Guijia Zhang and Harry Yang",
            "arXiv:2610.26664",
            "Jan Wehner and Jam Kraprayoon",
            "github.com/cintnet/cin-evals",
        ):
            self.assertIn(token, builders)


if __name__ == "__main__":
    unittest.main()
