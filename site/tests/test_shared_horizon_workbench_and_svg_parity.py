#!/usr/bin/env python3
"""Deterministic regression suite for Spec 00 §6.4 Shared Horizon coalition workbench
framing, Spec 05 [data-theme="dark"] + mobile SVG parity, five-primitive Base Thesis
researcher notes, and synchronized 850+ move counts across /labs/shared-horizon/ and /labs/.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
SH_HTML = SITE_DIR / "content" / "labs" / "shared-horizon.html"
LABS_HTML = SITE_DIR / "content" / "labs" / "index.html"
SITE_JS = SITE_DIR / "assets" / "js" / "site.js"
ATLAS_JSON = SITE_DIR / "assets" / "data" / "collective-atlas.json"

CIN_LOOP_DIR = pathlib.Path(r"E:\CIN\loop")
if CIN_LOOP_DIR.exists() and str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))


class SharedHorizonWorkbenchAndSvgParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sh_raw = SH_HTML.read_text(encoding="utf-8")
        cls.labs_raw = LABS_HTML.read_text(encoding="utf-8")
        cls.js_raw = SITE_JS.read_text(encoding="utf-8")

    def test_01_spec00_section_6_4_coalition_workbench_framing_and_zero_callouts(self) -> None:
        """Retires toy solo-game framing on /labs/shared-horizon/ and /labs/ with zero .callout boxes."""
        self.assertIn("eyebrow: Labs · Coalition Workbench", self.sh_raw)
        self.assertIn("<h2>How shared stakes shift concentrated power</h2>", self.sh_raw)
        self.assertIn("<h2>Two ways to inspect the workbench</h2>", self.sh_raw)
        self.assertIn("<h2>Your data and where the library stands</h2>", self.sh_raw)
        self.assertIn("over 850 verified real-world moves and encounters", self.sh_raw)
        self.assertNotIn('<div class="callout">', self.sh_raw)

        for retired in (
            "A game about the AI transition",
            "pick a character in a game",
            "choose your character",
            "game card view",
            "Card view (Play)",
            "Table / memo view (Brief)",
            "standalone playable edition",
            "<h2>Winning</h2>",
            "<h2>Play or brief</h2>",
            "A scenario game and 348-organisation",
        ):
            self.assertNotIn(retired, self.sh_raw, f"Retired solo-game phrase still in shared-horizon.html: {retired}")
            self.assertNotIn(retired, self.labs_raw, f"Retired solo-game phrase still in labs/index.html: {retired}")
            self.assertNotIn(retired, self.js_raw, f"Retired solo-game phrase still in site.js: {retired}")

        self.assertIn("Interactive · Coalition Workbench", self.labs_raw)
        self.assertIn("over 850 verified moves and encounters", self.labs_raw)
        self.assertIn("Action card view", self.js_raw)
        self.assertIn("Coalition table view", self.js_raw)

    def test_02_spec05_explicit_data_theme_dark_parity(self) -> None:
        """Both #ex-horizon-hexagon and #ex-sandbox-safety provide explicit [data-theme='dark'] Spec 05 overrides."""
        self.assertIn('[data-theme="dark"] #ex-horizon-hexagon', self.sh_raw)
        self.assertIn('[data-theme="dark"] #ex-sandbox-safety', self.labs_raw)
        for token in ("#8FD4B6", "#F09D82", "#EDE6DC", "#221F2A"):
            self.assertIn(token, self.sh_raw)
            self.assertIn(token, self.labs_raw)

    def test_03_five_primitive_base_thesis_and_november_2026_citations(self) -> None:
        """Researcher notes and footnotes ground all five Base Thesis primitives and November 2026 primary sources."""
        for expected in (
            "Device Time",
            "IEC 61508",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://arxiv.org/abs/2611.06103",
            "C2PA",
            "Jack M. Balkin",
            "https://blog.primeradiant.com/external-sandboxes-for-coding-agents/",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://www.rfc-editor.org/rfc/rfc9943",
            "https://arxiv.org/abs/2611.03493",
            "https://arxiv.org/abs/2611.06727",
            "https://doi.org/10.1257/aer.100.3.641",
            "https://arxiv.org/abs/2610.21746",
        ):
            self.assertIn(expected, self.sh_raw, f"Missing Base Thesis / Nov 2026 anchor: {expected}")

    def test_04_privacy_invariants_and_synchronized_collective_atlas(self) -> None:
        """Preserves Spec 00 §6.4 privacy invariants and >= 850 compiled verified moves + encounters."""
        self.assertIn("country or region", self.sh_raw)
        self.assertIn("never verify it", self.sh_raw)
        self.assertIn("groups of at least 20 people", self.sh_raw)
        self.assertIn("Nothing personal leaves your device", self.sh_raw)

        if ATLAS_JSON.exists():
            atlas = json.loads(ATLAS_JSON.read_text(encoding="utf-8"))
            combined = atlas["totals"]["action_cards"] + atlas["totals"]["encounters"]
            self.assertGreaterEqual(combined, 850)
            self.assertEqual(atlas["totals"]["institutions"], 348)

    def test_05_everyday_register_and_humanizer_zero_violations(self) -> None:
        """Both /labs/shared-horizon/ and /labs/ pass everyday register and humanizer checks with 0 violations."""
        if CIN_LOOP_DIR.exists():
            import collaboration_board
            import humanizer_audit

            for page in (SH_HTML, LABS_HTML):
                reg = collaboration_board.verify_register_file(page, "everyday")
                self.assertTrue(reg.get("compliant", False), f"Register failure in {page.name}: {reg}")
                tells = humanizer_audit.audit_file(page, base_dir=SITE_DIR / "content")
                self.assertEqual(tells, [], f"Humanizer tells in {page.name}: {tells}")


if __name__ == "__main__":
    unittest.main()
