import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
OTHERS = SITE_ROOT / "content" / "about" / "others.html"
RESEARCHERS = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestAdoptNovemberBaseThesisCredits(unittest.TestCase):
    def test_all_seven_primary_papers_credited_on_both_pages(self):
        expected_tokens = [
            "2611.25599",
            "Sistla",
            "2611.23346",
            "Shah",
            "2610.03562",
            "Nonaka",
            "2608.00801",
            "Sokolov",
            "2611.25821",
            "You",
            "2611.16492",
            "Cheng",
            "2611.15729",
            "Ahuja",
        ]
        for path in (OTHERS, RESEARCHERS):
            text = path.read_text(encoding="utf-8")
            for token in expected_tokens:
                self.assertIn(token, text, f"Missing {token} in {path.name}")

    def test_non_endorsement_guardrail_preserved(self):
        others_text = OTHERS.read_text(encoding="utf-8").lower()
        researchers_text = RESEARCHERS.read_text(encoding="utf-8").lower()
        self.assertIn("never imply", others_text)
        self.assertIn("never imply endorsement", researchers_text)

    def test_no_em_dash_or_internal_leaks_near_new_citations(self):
        import re
        for path in (OTHERS, RESEARCHERS):
            text = path.read_text(encoding="utf-8")
            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            self.assertNotIn("Base Thesis", body_only)
            for marker in (
                "2611.25599",
                "2611.23346",
                "2610.03562",
                "2608.00801",
                "2611.25821",
                "2611.16492",
                "2611.15729",
            ):
                idx = text.find(marker)
                self.assertNotEqual(idx, -1)
                snippet = text[max(0, idx - 250) : idx + 300]
                self.assertNotIn("\u2014", snippet, f"Em-dash found near {marker} in {path.name}")
                self.assertNotIn("Base Thesis", snippet, f"Base Thesis label found near {marker} in {path.name}")


if __name__ == "__main__":
    unittest.main()
