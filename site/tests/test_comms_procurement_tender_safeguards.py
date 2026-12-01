import pathlib
import re
import statistics
import unittest

SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
TENDER_POST = SITE_ROOT / "content" / "blog" / "five-questions-before-buying-an-ai-agent.html"
RESEARCH_PAGE = SITE_ROOT / "content" / "research.html"


class CommsProcurementTenderSafeguardsTests(unittest.TestCase):
    def test_tender_essay_cites_dossier_effect_time_auth_sd_jwt_and_public_sector_benchmarks(self) -> None:
        raw = TENDER_POST.read_text(encoding="utf-8")
        self.assertIn("https://arxiv.org/abs/2602.09678", raw)
        self.assertIn("Administrative Law's Fourth Settlement: AI and the Scrutable State", raw)
        self.assertIn("https://arxiv.org/abs/2611.05632", raw)
        self.assertIn("Assurance-Conditioned Continuous Authorization for Autonomous AI Agents", raw)
        self.assertIn("https://www.rfc-editor.org/rfc/rfc9901.html", raw)
        self.assertIn("<em>Selective Disclosure for JSON Web Tokens</em>", raw)
        self.assertNotIn("<em>Selective Disclosure for JSON Web Tokens (SD-JWT)</em>", raw)
        self.assertIn("SD-JWT", raw)
        self.assertNotIn("hits a tool error mid-task", raw)
        self.assertIn("simulated trading gateway", raw)
        self.assertIn("implementation-level evidence in one domain", raw)
        self.assertIn("https://arxiv.org/abs/2601.20617", raw)
        self.assertIn("Agent Benchmarks Fail Public Sector Requirements", raw)
        self.assertIn("1,300", raw)
        self.assertIn("/labs/sovereign-papers/", raw)

        refs = set(re.findall(r'href="#(fn\d+)"', raw))
        defs = set(re.findall(r'id="(fn\d+)"', raw))
        self.assertEqual(refs, defs, f"Footnote mismatch: refs={sorted(refs)} defs={sorted(defs)}")
        self.assertEqual(len(defs), 15)

    def test_tender_essay_everyday_prose_obeys_steward_and_humanizer_gates(self) -> None:
        raw = TENDER_POST.read_text(encoding="utf-8")
        clean = re.sub(r"^---.*?---", "", raw, flags=re.S)
        clean = re.sub(r"<aside.*?</aside>", "", clean, flags=re.S)
        clean = re.sub(r'<section class="footnotes">.*?</section>', "", clean, flags=re.S)
        clean = re.sub(r"<figure.*?</figure>", "", clean, flags=re.S)
        plain = re.sub(r"<[^>]+>", " ", clean)

        self.assertNotIn("—", plain)
        self.assertNotIn("–", plain)
        for internal_term in ("Base Thesis", "Markov blanket", "exocortex", "SD-JWT", "ACCA"):
            self.assertNotIn(internal_term, plain)

        sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[.?!]\s+", plain)
            if len(s.strip().split()) >= 2
        ]
        lengths = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(lengths), 20.0)
        self.assertLessEqual(max(lengths), 35)

        paragraphs = [
            re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip()
            for p in re.findall(r"<p>(.*?)</p>", clean, flags=re.S)
        ]
        self.assertTrue(paragraphs)
        self.assertLessEqual(max(len(p.split()) for p in paragraphs), 70)

    def test_research_page_crosslinks_tender_essay_and_public_sector_benchmark_audit(self) -> None:
        raw = RESEARCH_PAGE.read_text(encoding="utf-8")
        self.assertIn("/blog/five-questions-before-buying-an-ai-agent/", raw)
        self.assertIn("https://arxiv.org/abs/2601.20617", raw)
        self.assertIn("Agent Benchmarks Fail Public Sector Requirements", raw)
        self.assertIn("(Caputo, 2026)", raw)
        self.assertNotIn("Cuéllar", raw)


if __name__ == "__main__":
    unittest.main()
