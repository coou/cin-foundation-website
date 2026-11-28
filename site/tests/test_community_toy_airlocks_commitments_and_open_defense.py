"""Regression tests for connected-toy airlocks, action-paired health receipts,
shielded cooperative commitments, honesty-graded quotas, and open-weight defense
on /get-involved/everyone/ and /get-involved/civil-society/ (D-2505).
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


class CommunityToyAirlocksCommitmentsAndOpenDefenseTests(unittest.TestCase):
    def test_everyone_guide_grounds_toy_airlocks_tool_refusals_local_keys_and_health_handoffs(
        self,
    ) -> None:
        raw = EVERYONE_HTML.read_text(encoding="utf-8")
        expected_sources = (
            "https://arxiv.org/abs/2610.28982",
            "ais-should-never-refuse-destructively",
            "https://arxiv.org/abs/2611.33741",
            "child-safety-groups-urge-amazon-ebay-stop-selling-ai-toys-until-proved-safe",
            "toys-safety-regulations-call-for-evidence",
            "https://eur-lex.europa.eu/eli/reg/2025/2509/oj",
            "https://arxiv.org/abs/2611.34762",
            "https://arxiv.org/abs/2611.33406",
            "https://arxiv.org/abs/2611.31942",
        )
        for src in expected_sources:
            self.assertIn(src, raw, f"everyone.html missing verified source '{src}'")

        everyday = _extract_everyday_body(raw)
        self.assertIn("150 child-safety groups", everyday)
        self.assertIn("2,304 tasks", everyday)
        self.assertIn("ten milliseconds", everyday)
        self.assertIn("14,700 altered or repeated", everyday)
        self.assertIn("500 people seeking health advice", everyday)

    def test_civil_society_guide_grounds_commitments_scoped_audits_open_defense_and_honesty_quotas(
        self,
    ) -> None:
        raw = CIVIL_SOCIETY_HTML.read_text(encoding="utf-8")
        expected_sources = (
            "https://arxiv.org/abs/2611.33373",
            "https://arxiv.org/abs/2611.31968",
            "https://arxiv.org/abs/2611.28704",
            "https://www.youtube.com/watch?v=kJu2JpRW_7o",
            "https://www.youtube.com/watch?v=aDHf1r6ZZRA",
            "https://www.youtube.com/watch?v=bZCbIoeY1fQ",
            "https://arxiv.org/abs/2607.18966",
        )
        for src in expected_sources:
            self.assertIn(src, raw, f"civil-society.html missing verified source '{src}'")

        everyday = _extract_everyday_body(raw)
        self.assertIn("walk-away price stays private", everyday)
        self.assertIn("small frozen verifiers", everyday)
        self.assertIn("bug-bounty competition", everyday)
        self.assertIn("87 percent", everyday)

    def test_everyday_register_hides_technical_acronyms_and_passes_anti_leak_rules(
        self,
    ) -> None:
        forbidden_in_everyday = (
            "Base Thesis",
            "Markov blanket",
            "Markov Blanket",
            "Exocortex",
            "exocortex",
            "FlashProve-Next",
            "TASK Memory",
            "WADJET",
            "Ascon-AEAD128",
            "AT Protocol",
            "Isabelle",
            "Verus",
            "GLM",
            "D-2505",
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
            self.assertIn("Five-primitive architectural provenance summary:", raw)


if __name__ == "__main__":
    unittest.main()
