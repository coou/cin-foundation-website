"""Tests for standards-body credits, five-primitive grounding, and voice invariants on researchers.html."""

import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE.parent
RESEARCHERS_HTML = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class TestPartnersResearchersStandardsGrounding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = RESEARCHERS_HTML.read_text(encoding="utf-8")

    def test_standards_bodies_and_five_primitive_credits(self):
        for marker in (
            "IETF RATS RFC 9334",
            "IETF SCITT RFC 9943",
            "DMTF SPDM",
            "TCG DICE",
            "C2PA",
            "IEC 61508",
            "Balkin, 2016",
            "Friston, 2013",
            "Kevin Fu and Wenyuan Xu",
            "/labs/shared-horizon/",
        ):
            self.assertIn(marker, self.content, f"Missing expected marker: {marker}")

    def test_anti_leakage_in_public_body(self):
        body = self.content.split("---", 2)[2] if self.content.startswith("---") else self.content
        public = re.sub(r"<(aside|section|style|svg).*?</\1>", "", body, flags=re.DOTALL)
        for forbidden in ("Base Thesis", "Markov Blanket", "Exocortex"):
            self.assertNotIn(forbidden, public, f"Internal label leaked into public prose: {forbidden}")


if __name__ == "__main__":
    unittest.main()
