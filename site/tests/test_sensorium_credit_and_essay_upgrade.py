import pathlib
import unittest


SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
OTHERS_HTML = SITE_ROOT / "content" / "about" / "others.html"
SENSOR_ESSAY_HTML = SITE_ROOT / "content" / "blog" / "why-a-signed-sensor-can-still-be-fooled.html"


class SensoriumCreditAndEssayUpgradeTests(unittest.TestCase):
    def test_others_page_credits_three_adopted_sensorium_methods(self):
        text = OTHERS_HTML.read_text(encoding="utf-8")
        # 1. Brown et al. 2026 Unbundling Multimodal Vision Encoding (arXiv:2611.17334, D-1801)
        self.assertIn("https://arxiv.org/abs/2611.17334", text)
        self.assertIn("Unbundling Multimodal Vision Encoding", text)
        self.assertIn("Ellis Brown", text)
        self.assertIn("#fn135", text)

        # 2. Noori and Shepherd 2026 SensorGuard-RV (arXiv:2611.08380, D-1823)
        self.assertIn("https://arxiv.org/abs/2611.08380", text)
        self.assertIn("SensorGuard-RV: Sensor-to-Register Data Protection for Resource-Constrained RISC-V Devices", text)
        self.assertIn("Hamid Noori and Carlton Shepherd", text)
        self.assertIn("#fn136", text)

        # 3. Solano Amadori 2026 Marimba (arXiv:2611.18330, D-1844)
        self.assertIn("https://arxiv.org/abs/2611.18330", text)
        self.assertIn("Marimba: A System One Model for Speech", text)
        self.assertIn("Solano Amadori", text)
        self.assertIn("#fn137", text)

    def test_sensor_essay_integrates_hardware_vision_and_speech_advances(self):
        text = SENSOR_ESSAY_HTML.read_text(encoding="utf-8")
        self.assertIn("https://arxiv.org/abs/2611.08380", text)
        self.assertIn("https://arxiv.org/abs/2611.17334", text)
        self.assertIn("https://arxiv.org/abs/2611.18330", text)
        self.assertIn("52 microseconds", text)
        self.assertIn("37 milliseconds", text)
        self.assertIn("13 to 16 milliseconds", text)
        self.assertIn("118 to 368 milliwatts", text)

        # Anti-leakage and Steward Gate checks
        for forbidden in ("Base Thesis", "Markov Blanket", "Exocortex", "MMCT", "D-1801", "D-1823", "D-1844"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
