import re
import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
OTHERS = SITE_ROOT / "content" / "about" / "others.html"
RESEARCHERS = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestAdoptEgoveilZoomtracePdcbenchCredits(unittest.TestCase):
    def test_all_eleven_primary_sources_credited_on_both_pages(self):
        expected_tokens = [
            "2611.10578",
            "EgoVeil",
            "Wang",
            "2611.28026",
            "REMORA",
            "Jawaid",
            "2611.28344",
            "EVOLVE",
            "Chantasantitam",
            "2611.29150",
            "ZoomTrace",
            "PyraFault",
            "2611.29829",
            "Chaughule",
            "draft-ietf-webbotauth-httpsig-protocol",
            "Meunier",
            "2611.32610",
            "PDC-Bench",
            "Fujita",
            "semantic leakage",
            "2611.34876",
            "Alkharsh",
            "2611.34859",
            "Br&auml;nnvall",
            "2611.05971",
            "CORDE",
            "Shiina",
            "2610.22297",
            "Yao",
        ]
        for path in (OTHERS, RESEARCHERS):
            text = path.read_text(encoding="utf-8")
            for token in expected_tokens:
                self.assertIn(token, text, f"Missing {token} in {path.name}")

    def test_bidirectional_footnote_anchors(self):
        others_text = OTHERS.read_text(encoding="utf-8")
        for n in range(186, 197):
            self.assertIn(f'href="#fn{n}"', others_text)
            self.assertIn(f'id="fn{n}"', others_text)

        researchers_text = RESEARCHERS.read_text(encoding="utf-8")
        for n in range(85, 96):
            self.assertIn(f'href="#fn{n}"', researchers_text)
            self.assertIn(f'id="fn{n}"', researchers_text)

    def test_non_endorsement_guardrail_preserved(self):
        others_text = OTHERS.read_text(encoding="utf-8").lower()
        researchers_text = RESEARCHERS.read_text(encoding="utf-8").lower()
        self.assertIn("never implies", others_text)
        self.assertIn("never imply endorsement", researchers_text)

    def test_no_em_dash_or_internal_leaks_near_new_citations(self):
        for path in (OTHERS, RESEARCHERS):
            text = path.read_text(encoding="utf-8")
            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            self.assertNotIn("Base Thesis", body_only)
            self.assertNotIn("Markov Blanket", body_only)
            self.assertNotIn("Exocortex", body_only)
            for marker in (
                "2611.10578",
                "2611.28026",
                "2611.28344",
                "2611.29150",
                "2611.29829",
                "draft-ietf-webbotauth-httpsig-protocol",
                "2611.32610",
                "2611.34876",
                "2611.34859",
                "2611.05971",
                "2610.22297",
            ):
                idx = text.find(marker)
                self.assertNotEqual(idx, -1)
                snippet = text[max(0, idx - 250) : idx + 300]
                self.assertNotIn("\u2014", snippet, f"Em-dash found near {marker} in {path.name}")
                self.assertNotIn("Base Thesis", snippet, f"Base Thesis label found near {marker} in {path.name}")
                for forbidden in ("instead of", "rather than", "not just", "not only", "not merely"):
                    self.assertNotIn(
                        forbidden,
                        snippet.lower(),
                        f"Negative contrast {forbidden!r} found near {marker} in {path.name}",
                    )


if __name__ == "__main__":
    unittest.main()
