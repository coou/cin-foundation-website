import re
import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
OTHERS = SITE_ROOT / "content" / "about" / "others.html"
RESEARCHERS = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestAdoptLeashGaapZkpopHarnessnetWorfbenchAbaCredits(unittest.TestCase):
    def test_all_six_primary_papers_credited_on_both_pages(self):
        expected_tokens = [
            "2611.14115",
            "LEASH",
            "Zhu",
            "2604.19657",
            "GAAP",
            "Stanley",
            "2603.00179",
            "ZK-PoP",
            "Condrey",
            "2610.15221",
            "HarnessNet",
            "Qiu",
            "2410.07869",
            "WorFBench",
            "Qiao",
            "2605.26079",
            "Auto Benchmark Audit",
            "Wang",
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
        for path in (OTHERS, RESEARCHERS):
            text = path.read_text(encoding="utf-8")
            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            self.assertNotIn("Base Thesis", body_only)
            for marker in (
                "2611.14115",
                "2604.19657",
                "2603.00179",
                "2610.15221",
                "2410.07869",
                "2605.26079",
            ):
                idx = text.find(marker)
                self.assertNotEqual(idx, -1)
                snippet = text[max(0, idx - 250) : idx + 300]
                self.assertNotIn("\u2014", snippet, f"Em-dash found near {marker} in {path.name}")
                self.assertNotIn("Base Thesis", snippet, f"Base Thesis label found near {marker} in {path.name}")


if __name__ == "__main__":
    unittest.main()
