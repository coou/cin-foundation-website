import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
OTHERS = SITE_ROOT / "content" / "about" / "others.html"
RESEARCHERS = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestPartnersStandardsAndWearableCredit(unittest.TestCase):
    def test_sources_and_authors_present_on_both_pages(self):
        expected_tokens = [
            "2604.24890",
            "Golaszewski",
            "draft-durga-agenttrust-trace-verification",
            "Durga",
            "2610.06061",
            "Sasaki",
            "2609.12322",
            "Mun",
            "2610.40370",
            "Moradi",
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

    def test_no_em_dash_in_new_footnotes(self):
        for path in (OTHERS, RESEARCHERS):
            text = path.read_text(encoding="utf-8")
            for marker in ("2604.24890", "draft-durga-agenttrust-trace-verification", "2610.06061", "2609.12322", "2610.40370"):
                idx = text.find(marker)
                self.assertNotEqual(idx, -1)
                snippet = text[max(0, idx - 200): idx + 300]
                self.assertNotIn("—", snippet, f"Em-dash found near {marker} in {path.name}")


if __name__ == "__main__":
    unittest.main()
