"""Regression tests for November 2026 household and civil-society safeguards on
/get-involved/everyone/ and /get-involved/civil-society/ (D-2481).
"""

from __future__ import annotations

import pathlib
import re
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
EVERYONE_HTML = SITE_DIR / "content" / "get-involved" / "everyone.html"
CIVIL_SOCIETY_HTML = SITE_DIR / "content" / "get-involved" / "civil-society.html"


def _extract_everyday_body(raw_html: str) -> str:
    _, _, body = raw_html.split("---", 2)
    return re.sub(
        r"<(aside|section|style|svg|figcaption).*?</\1>",
        "",
        body,
        flags=re.S,
    )


class CommunityEveryoneAndCivilSocietyNov27SafeguardsTests(unittest.TestCase):
    def test_everyone_guide_completes_all_six_household_habits_and_citations(self) -> None:
        raw = EVERYONE_HTML.read_text(encoding="utf-8")
        self.assertIn("<h2>Six things one person or household can do this week</h2>", raw)
        for idx in range(1, 7):
            self.assertIn(
                f"<strong>{idx}. ",
                raw,
                f"everyone.html missing numbered household habit #{idx}",
            )

        expected_sources = (
            "retailers-ai-shopping-assistants-black-friday-brands-meta-muse",
            "ico-tech-futures-agentic-ai",
            "https://arxiv.org/abs/2611.17115",
            "https://arxiv.org/abs/2609.14697",
            "https://arxiv.org/abs/2611.28026",
            "https://arxiv.org/abs/2611.10578",
            "https://arxiv.org/abs/2611.34603",
            "https://arxiv.org/abs/2604.04721",
            "https://arxiv.org/abs/2609.20143",
            "https://arxiv.org/abs/2606.08919",
            "https://arxiv.org/abs/2606.21399",
        )
        for src in expected_sources:
            self.assertIn(src, raw, f"everyone.html missing verified source '{src}'")

    def test_civil_society_guide_grounds_zkarc_kernel_shields_flood_reviews_and_quota_trials(self) -> None:
        raw = CIVIL_SOCIETY_HTML.read_text(encoding="utf-8")
        expected_sources = (
            "https://laws-lois.justice.gc.ca/eng/acts/C-1.7/",
            "https://www.legisquebec.gouv.qc.ca/en/document/cs/CCQ-1991",
            "https://arxiv.org/abs/2611.10031",
            "chinese-nexus-actors-cairn-ai-agents-found-a-zero-day-on-their-own",
            "https://openai.com/index/introducing-shirudo/",
            "https://arxiv.org/abs/2610.26501",
            "draft-national-policy-statement-for-data-centres",
            "natural-england-objected-datacentre-ministers-abolish-bristol",
            "https://arxiv.org/abs/2507.09089",
            "https://arxiv.org/abs/2610.00425",
            "https://arxiv.org/abs/2610.29143",
            "https://arxiv.org/abs/2606.08919",
            "https://arxiv.org/abs/2606.21399",
        )
        for src in expected_sources:
            self.assertIn(src, raw, f"civil-society.html missing verified source '{src}'")

    def test_everyday_body_keeps_technical_labels_in_researcher_notes(self) -> None:
        forbidden_in_everyday = (
            "Base Thesis",
            "Markov blanket",
            "Markov Blanket",
            "Exocortex",
            "exocortex",
            "zkARc",
            "CapLite",
            "REMORA",
            "EgoVeil",
            "VisualMontage",
            "eBPF",
            "D-2481",
        )
        for path in (EVERYONE_HTML, CIVIL_SOCIETY_HTML):
            raw = path.read_text(encoding="utf-8")
            everyday = _extract_everyday_body(raw)
            for label in forbidden_in_everyday:
                self.assertNotIn(
                    label,
                    everyday,
                    f"{path.name} leaked technical/internal label '{label}' into everyday body",
                )
            _, _, body = raw.split("---", 2)
            body_no_fn = re.sub(
                r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
                "",
                body,
                flags=re.S,
            )
            self.assertNotIn("rather than", body_no_fn.lower(), f"{path.name} contains 'rather than'")
            self.assertNotIn("—", everyday, f"{path.name} contains em-dash in everyday prose")


if __name__ == "__main__":
    unittest.main()
