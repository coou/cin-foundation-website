import pathlib
import unittest

SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
ERRAND_POST = SITE_ROOT / "content" / "blog" / "why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.html"
PROOF_POST = SITE_ROOT / "content" / "blog" / "why-a-math-proof-cannot-fix-a-rigged-test.html"
RESEARCH_PAGE = SITE_ROOT / "content" / "research.html"


class PublisherErrandDetoursAndPodcastReflectionsTests(unittest.TestCase):
    def test_errand_essay_includes_denial_hint_detours_seam_and_mts_brief(self) -> None:
        raw = ERRAND_POST.read_text(encoding="utf-8")
        self.assertIn("https://arxiv.org/abs/2611.37500", raw)
        self.assertIn("From Denial to Detour: How Recovery Hints Enable Authorization Bypass in LLM Agents", raw)
        self.assertIn("23,056 runs", raw)
        self.assertIn("https://arxiv.org/abs/2611.22971", raw)
        self.assertIn("SEAM: Computer-Use Agents Know the Harm Between Screens, and Commit It Anyway", raw)
        self.assertIn("up to 92%", raw)
        self.assertIn("https://www.youtube.com/watch?v=aUBVDF7GoWE&amp;t=173s", raw)
        self.assertIn("https://www.youtube.com/watch?v=aUBVDF7GoWE&amp;t=929s", raw)

    def test_math_proof_essay_reflects_cirg_lattice_assessment_brief(self) -> None:
        raw = PROOF_POST.read_text(encoding="utf-8")
        self.assertIn("https://www.youtube.com/watch?v=aClN16hO9eE", raw)
        self.assertIn("CIRG's initial assessment of those lattice findings", raw)

    def test_research_page_crosslinks_errand_essay_and_cites_november_2026_studies(self) -> None:
        raw = RESEARCH_PAGE.read_text(encoding="utf-8")
        self.assertIn('/blog/why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand/', raw)
        self.assertIn("https://arxiv.org/abs/2611.37500", raw)
        self.assertIn("https://arxiv.org/abs/2611.22971", raw)


if __name__ == "__main__":
    unittest.main()
