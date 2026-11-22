"""Verify METR & Redwood Research Oct 2026 monitoring red-team integration on /labs/observatory/."""
from __future__ import annotations

import pathlib
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
OBS_HTML = SITE_DIR / "content" / "labs" / "observatory.html"


class TrajectoryObservatoryMonitoringRedteamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = OBS_HTML.read_text(encoding="utf-8")

    def test_metr_redwood_monitoring_redteam_citation_present(self) -> None:
        self.assertIn(
            "https://metr.org/blog/2026-10-22-red-teaming-openai-agent-monitoring/",
            self.html,
        )
        self.assertIn('<p id="fn45">', self.html)
        self.assertIn("Rein &amp; Kaufman, 2026", self.html)

    def test_sp_horizon_2_and_researchers_reference_fn45(self) -> None:
        self.assertIn('id="sp-horizon-2"', self.html)
        self.assertIn('href="#fn45"', self.html)


if __name__ == "__main__":
    unittest.main()
