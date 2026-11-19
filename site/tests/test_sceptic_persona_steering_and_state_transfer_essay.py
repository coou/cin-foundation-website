"""Verify Sceptic essay on persona-steering refusal side effects and state-transfer harness checks."""

from pathlib import Path
import re
import unittest


SITE_ROOT = Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_ROOT / "content" / "blog" / "why-tuning-an-ai-models-mood-is-not-a-safety-switch.html"
IMAGE_PATH = SITE_ROOT / "assets" / "img" / "post-why-tuning-an-ai-models-mood-is-not-a-safety-switch.jpg"


class ScepticPersonaSteeringAndStateTransferEssayTests(unittest.TestCase):
    """Checks primary citations, Spec 05 SVG/image rules, Base Thesis notes, and anti-leakage."""

    def test_essay_and_vignette_exist_within_budget(self):
        self.assertTrue(ESSAY_PATH.exists(), f"Missing essay: {ESSAY_PATH}")
        self.assertTrue(IMAGE_PATH.exists(), f"Missing vignette: {IMAGE_PATH}")
        size = IMAGE_PATH.stat().st_size
        self.assertGreater(size, 20_000)
        self.assertLess(size, 300_000, f"Vignette exceeds 300 KB budget: {size}")

    def test_primary_citations_and_epistemic_limits_present(self):
        text = ESSAY_PATH.read_text(encoding="utf-8")
        for expected in (
            "https://arxiv.org/abs/2611.17620",
            "https://arxiv.org/abs/2611.17515",
            "https://arxiv.org/abs/2611.23346",
            "https://doi.org/10.1145/3176402",
            "Sabrina Tang",
            "Harrison C. Margolin",
            "Deep Shah and Nehal Kathrotia",
            "8.2%",
            "11.9%",
            "37 of 40",
            "98.3%",
            "23.3%",
            "<h2>Where this is hard</h2>",
        ):
            self.assertIn(expected, text, f"Missing expected citation or limit marker: {expected}")

    def test_spec05_svg_desktop_mobile_and_dark_mode_parity(self):
        text = ESSAY_PATH.read_text(encoding="utf-8")
        self.assertIn('id="ex-persona-steering-vs-state-transfer"', text)
        self.assertIn('class="diagram-desktop"', text)
        self.assertIn('class="diagram-mobile"', text)
        self.assertIn("@media (prefers-color-scheme: dark)", text)
        self.assertIn("#8FD4B6", text)
        self.assertIn("#F09D82", text)
        font_sizes = [float(x) for x in re.findall(r'font-size="([0-9.]+)"', text)]
        self.assertTrue(font_sizes, "Expected SVG font-size attributes")
        self.assertGreaterEqual(min(font_sizes), 11.0)

    def test_sixteen_term_base_thesis_researcher_notes_and_zero_body_leaks(self):
        text = ESSAY_PATH.read_text(encoding="utf-8")
        aside_match = re.search(r'<aside class="for-researchers">(.*?)</aside>', text, flags=re.DOTALL)
        self.assertIsNotNone(aside_match)
        aside = aside_match.group(1)
        for term in (
            "Device Time",
            "PUF",
            "TCG DICE",
            "DMTF SPDM",
            "IEC 61508",
            "IETF RFC 9334",
            "Fu &amp; Xu, 2018",
            "C2PA v2.1",
            "Clark &amp; Chalmers, 1998",
            "Balkin, 2016",
            "Friston, 2013",
            "Dennis &amp; Van Horn, 1966",
            "IETF SCITT",
            "RFC 9943",
            "Ostrom, 2010",
            "Meidner, 1978",
            "Stodder, 2009",
        ):
            self.assertIn(term, aside, f"Missing Base Thesis term in researcher notes: {term}")

        body = re.sub(r'<aside class="for-researchers">.*?</aside>', "", text, flags=re.DOTALL)
        body = re.sub(r'<section class="footnotes">.*?</section>', "", body, flags=re.DOTALL)
        for forbidden in ("Base Thesis", "Markov blanket", "Exocortex", "MMLU", "OTel-GenAI", "PUF", "SCITT"):
            self.assertNotIn(forbidden, body, f"Forbidden jargon leaked into everyday body: {forbidden}")


if __name__ == "__main__":
    unittest.main()
