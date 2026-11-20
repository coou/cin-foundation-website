"""Tests for Spec 05 dark-mode rule parity and five-primitive standards credits on researchers.html."""

from pathlib import Path
import re
import unittest


SITE_ROOT = Path(__file__).resolve().parents[1]
RESEARCHERS_HTML = SITE_ROOT / "content" / "get-involved" / "researchers.html"


class PartnersResearchersStandardsSpec05Tests(unittest.TestCase):
    def test_dark_mode_rule_parity_in_research_agenda_svg(self):
        text = RESEARCHERS_HTML.read_text(encoding="utf-8")
        self.assertIn('id="ex-research-agenda"', text)
        self.assertNotIn('stroke="#E1D3C0"', text)
        self.assertIn('stroke="var(--ex-rule)"', text)
        self.assertIn("prefers-color-scheme: dark", text)
        self.assertIn('[data-theme="dark"] #ex-research-agenda', text)

    def test_five_primitive_standards_and_researcher_credits_in_aside(self):
        text = RESEARCHERS_HTML.read_text(encoding="utf-8")
        aside_matches = re.findall(
            r'<aside class="for-researchers">.*?</aside>', text, flags=re.DOTALL
        )
        self.assertGreaterEqual(len(aside_matches), 1)
        aside_text = "\n".join(aside_matches)
        for marker in (
            "Device Time",
            "PUF",
            "IETF RATS RFC 9334",
            "RFC 9334",
            "DMTF SPDM",
            "TCG DICE",
            "optical data diodes",
            "IEC 61508",
            "C2PA",
            "Merkle",
            "Signed Is Not True",
            "analog hole",
            "Fu &amp; Xu, 2018",
            "1:1",
            "Bach",
            "Clark &amp; Chalmers",
            "information fiduciary",
            "Balkin, 2016",
            "Markov blanket",
            "Friston, 2013",
            "Private Autobiographical Ledger",
            "Public Attestation &amp; Escrow Ledger",
            "ZK",
            "IETF SCITT RFC 9943",
            "RFC 9943",
            "capability lease",
            "k &gt;= 3f + 1",
            "Byzantine",
            "Wide Network Ledger",
            "Universal Basic Services",
            "mutual credit",
            "Meidner",
            "Ostrom",
            "Stodder",
            "Meluso",
            "/labs/protocol-inspector/",
            "/labs/sensor-boundary/",
            "/labs/shared-horizon/",
        ):
            self.assertIn(marker, aside_text)

    def test_no_anti_leakage_violations_in_public_prose(self):
        text = RESEARCHERS_HTML.read_text(encoding="utf-8")
        public_only = re.sub(
            r'<aside class="for-researchers">.*?</aside>', "", text, flags=re.DOTALL
        )
        self.assertNotIn("Base Thesis", public_only)
        self.assertNotIn("Markov blanket", public_only)
        self.assertNotIn("exocortex", public_only.lower())


if __name__ == "__main__":
    unittest.main()
