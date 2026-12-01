import pathlib
import re
import statistics
import unittest

SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
PROFILE_POST = SITE_ROOT / "content" / "blog" / "taking-back-your-recommendation-profile.html"
RESEARCH_PAGE = SITE_ROOT / "content" / "research.html"


class TwinsProfileTrainingControlsSituatedRecFcaTests(unittest.TestCase):
    def test_profile_essay_cites_situated_rec_google_training_toggle_and_fca_agentic_rules(self) -> None:
        raw = PROFILE_POST.read_text(encoding="utf-8")
        self.assertIn("https://arxiv.org/abs/2611.10349", raw)
        self.assertIn("SituRecBench: Evaluating Frontier Models as Situated Recommendation Assistants in 3D Environments", raw)
        self.assertIn("https://blog.google/products-and-platforms/products/search/search-services-history-controls/", raw)
        self.assertIn("Search Services History", raw)
        self.assertIn("https://www.fca.org.uk/firms/innovation/ai-approach/agentic-ai", raw)
        self.assertIn("Our approach to Agentic AI", raw)
        self.assertIn("UK Financial Conduct Authority", raw)

        refs = set(re.findall(r'href="#(fn\d+)"', raw))
        defs = set(re.findall(r'id="(fn\d+)"', raw))
        self.assertEqual(refs, defs, f"Footnote mismatch: refs={sorted(refs)} defs={sorted(defs)}")
        self.assertEqual(len(defs), 15)

    def test_profile_essay_everyday_prose_obeys_steward_and_humanizer_gates(self) -> None:
        raw = PROFILE_POST.read_text(encoding="utf-8")
        self.assertNotIn("—", raw)
        self.assertNotIn("–", raw)

        clean = re.sub(r"^---.*?---", "", raw, flags=re.S)
        clean = re.sub(r"<aside.*?</aside>", "", clean, flags=re.S)
        clean = re.sub(r'<section class="footnotes">.*?</section>', "", clean, flags=re.S)
        clean = re.sub(r"<figure.*?</figure>", "", clean, flags=re.S)
        plain = re.sub(r"<[^>]+>", " ", clean)
        self.assertNotIn("SituRecBench", plain)
        self.assertNotIn("SM&CR", plain)

        sentences = [
            re.sub(r"\s+", " ", s).strip()
            for s in re.split(r"[.?!]\s+", plain)
            if len(s.strip().split()) >= 2
        ]
        lengths = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(lengths), 22.0)
        self.assertLessEqual(max(lengths), 35)

    def test_research_page_crosslinks_profile_essay_and_cites_november_2026_sources(self) -> None:
        raw = RESEARCH_PAGE.read_text(encoding="utf-8")
        self.assertIn("/blog/taking-back-your-recommendation-profile/", raw)
        self.assertIn("https://arxiv.org/abs/2611.10349", raw)
        self.assertIn("https://blog.google/products-and-platforms/products/search/search-services-history-controls/", raw)
        self.assertIn("https://www.fca.org.uk/firms/innovation/ai-approach/agentic-ai", raw)


if __name__ == "__main__":
    unittest.main()
