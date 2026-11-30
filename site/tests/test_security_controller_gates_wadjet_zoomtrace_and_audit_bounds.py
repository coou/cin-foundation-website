"""Tests for controller target binding, WADJET whole-job chip gates, ZoomTrace crop proofs, and audit bounds."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

SITE_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SITE_DIR / "scripts"
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build  # noqa: E402
import prose  # noqa: E402


class SecurityControllerGatesWadjetZoomtraceAndAuditBoundsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.builders_path = SITE_DIR / "content" / "get-involved" / "builders.html"
        self.labs_path = SITE_DIR / "content" / "get-involved" / "labs.html"
        self.support_path = SITE_DIR / "content" / "support.html"
        self.baseline = prose.load_baseline()

    def test_builders_guide_grounds_proteus_ot_wadjet_zoomtrace_flashprove_and_verified_checkers(self) -> None:
        raw = self.builders_path.read_text(encoding="utf-8")
        meta = build.parse(self.builders_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.33227",
            "https://arxiv.org/abs/2611.28704",
            "https://arxiv.org/abs/2611.33406",
            "https://arxiv.org/abs/2611.29150",
            "https://arxiv.org/abs/2611.29829",
            "https://arxiv.org/abs/2611.33741",
            "Proteus-OT",
            "WADJET",
            "ZoomTrace",
            "FlashProve-Next",
            "20.4 percent",
            "21,000 approved runs",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("get-involved/builders.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_labs_guide_grounds_auditor_access_lie_probe_limits_airlock_bounds_and_controller_checks(self) -> None:
        raw = self.labs_path.read_text(encoding="utf-8")
        meta = build.parse(self.labs_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "https://arxiv.org/abs/2611.31968",
            "https://arxiv.org/abs/2611.34859",
            "https://arxiv.org/abs/2611.33741",
            "https://arxiv.org/abs/2611.33227",
            "https://arxiv.org/abs/2611.28704",
            "EDPB",
            "FlashProve-Next",
            "Proteus-OT",
            "detection limits, bias bounds, and uncertainty intervals",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("get-involved/labs.html", raw, self.baseline)
        self.assertEqual(errs, [])

    def test_support_guide_answers_controller_mismatch_and_decision_attribution_in_plain_english(self) -> None:
        raw = self.support_path.read_text(encoding="utf-8")
        meta = build.parse(self.support_path)
        self.assertEqual(meta["template"], "page")
        for needle in (
            "Why isn't checking real software package names or reading an assistant's polite explanation enough before trusting a script or alert?",
            "20.4 percent mismatched target device protocols while 96.6 percent called real packages",
            "fixed numerical scores drove 94 percent of account flags",
            "https://arxiv.org/abs/2611.33227",
            "https://arxiv.org/abs/2611.33406",
            "https://arxiv.org/abs/2611.29150",
            "https://arxiv.org/abs/2611.29829",
            "https://arxiv.org/abs/2611.31968",
            "https://arxiv.org/abs/2611.34859",
        ):
            self.assertIn(needle, raw)
        errs = prose.check_text("support.html", raw, self.baseline)
        self.assertEqual(errs, [])


if __name__ == "__main__":
    unittest.main()
