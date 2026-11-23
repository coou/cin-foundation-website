import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBSERVATORY = ROOT / "content" / "labs" / "observatory.html"


class TrajectoryObservatoryTeamworkAndMarketTests(unittest.TestCase):
    def test_collaborative_intelligence_and_marketbench_grounded(self):
        text = OBSERVATORY.read_text(encoding="utf-8")
        self.assertIn("https://arxiv.org/abs/2611.02633", text)
        self.assertIn("https://arxiv.org/abs/2604.23897", text)
        self.assertIn('id="fn46"', text)
        self.assertIn('id="fn47"', text)
        self.assertIn("Collaborative Intelligence Benchmark", text)
        self.assertIn("MarketBench", text)


if __name__ == "__main__":
    unittest.main()
