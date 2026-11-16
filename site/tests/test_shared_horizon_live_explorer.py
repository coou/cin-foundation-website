#!/usr/bin/env python3
"""Deterministic unit tests for the Shared Horizon Live Move & Encounter Explorer
and enriched collective-atlas.json compiler (D-1810)."""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))

import build  # noqa: E402

CIN_LOOP_DIR = pathlib.Path(r"E:\CIN\loop")
if CIN_LOOP_DIR.exists() and str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))


class SharedHorizonLiveExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rendered_atlas = build.sync_and_render_shared_horizon_atlas()
        cls.atlas_path = build.ASSETS / "data" / "collective-atlas.json"
        cls.atlas_data = json.loads(cls.atlas_path.read_text(encoding="utf-8"))

    def test_01_collective_atlas_compiles_cards_encounters_and_pillars(self) -> None:
        totals = self.atlas_data["totals"]
        self.assertGreaterEqual(totals["action_cards"], 450)
        self.assertGreaterEqual(totals["encounters"], 350)
        self.assertGreaterEqual(totals["institutions"], 340)

        self.assertEqual(len(self.atlas_data["cards"]), totals["action_cards"])
        self.assertEqual(len(self.atlas_data["encounters"]), totals["encounters"])

        expected_roles = {
            "general_public",
            "public_official",
            "alignment_safety",
            "frontier_lab",
            "builder",
            "civil_society",
        }
        self.assertEqual(set(self.atlas_data["by_role"].keys()), expected_roles)
        for rk, rmeta in self.atlas_data["by_role"].items():
            self.assertGreater(rmeta["action_cards"], 0, f"{rk} missing action_cards")
            self.assertGreater(rmeta["encounters"], 0, f"{rk} missing encounters")
            self.assertGreater(rmeta["institutions"], 0, f"{rk} missing institutions")

        expected_pillars = {
            "sensors-vault",
            "personal-assistant",
            "privacy-receipts",
            "collective-commons",
            "safety-oversight",
        }
        self.assertEqual(set(self.atlas_data["by_pillar"].keys()), expected_pillars)
        for pk, pmeta in self.atlas_data["by_pillar"].items():
            self.assertGreater(
                pmeta["action_cards"] + pmeta["encounters"],
                0,
                f"Safeguard pillar {pk} received zero compiled records",
            )

    def test_02_compiled_records_carry_steps_dates_and_zero_internal_leaks(self) -> None:
        cards_with_steps = [c for c in self.atlas_data["cards"] if c.get("steps")]
        self.assertGreaterEqual(len(cards_with_steps), 450)

        encs = self.atlas_data["encounters"]
        self.assertTrue(all("when" in e and e["when"] for e in encs))
        # Sorted newest first
        self.assertGreaterEqual(encs[0]["when"], encs[-1]["when"])

        leak_rx = re.compile(
            r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|Heartbeat\s+Stack|Somatic\s+Witness|Pre-ADC|MMCT)\b",
            re.I,
        )
        for rec in self.atlas_data["cards"] + self.atlas_data["encounters"]:
            blob = " ".join(
                [
                    rec.get("title", ""),
                    rec.get("description", ""),
                    rec.get("source_label", ""),
                    " ".join(rec.get("steps", [])),
                ]
            )
            self.assertNotIn("—", blob)
            self.assertIsNone(leak_rx.search(blob), f"Internal leak in compiled record: {blob[:140]}")

    def test_03_rendered_explorer_html_and_inline_catalog(self) -> None:
        self.assertIn('<th scope="col">Timeline encounters</th>', self.rendered_atlas)
        self.assertIn('id="sh-live-explorer"', self.rendered_atlas)
        self.assertIn('id="sh-explorer-controls"', self.rendered_atlas)
        self.assertIn('id="sh-explorer-status"', self.rendered_atlas)
        self.assertIn('id="sh-explorer-grid"', self.rendered_atlas)
        self.assertIn('data-kind="card"', self.rendered_atlas)
        self.assertIn('data-kind="encounter"', self.rendered_atlas)

        m = re.search(
            r'data-atlas-catalog="([^"]+)"',
            self.rendered_atlas,
        )
        self.assertIsNotNone(m, "data-atlas-catalog attribute missing from rendered explorer")
        import html as html_mod
        inline_data = json.loads(html_mod.unescape(m.group(1)))
        self.assertEqual(len(inline_data["roles"]), 6)
        self.assertEqual(len(inline_data["pillars"]), 5)
        self.assertGreaterEqual(len(inline_data["items"]), 800)
        kinds = {it["k"] for it in inline_data["items"]}
        self.assertEqual(kinds, {"card", "encounter"})

    def test_04_full_page_check_and_js_safety(self) -> None:
        self.assertEqual(build.check_js(), [])
        js_src = (SITE_DIR / "assets" / "js" / "site.js").read_text(encoding="utf-8")
        self.assertIn("sh-live-explorer", js_src)
        self.assertIn("data-atlas-catalog", js_src)
        self.assertIn("syncExplorerFromHexRole", js_src)
        self.assertIn("syncExplorerViewMode", js_src)

        sh_path = SITE_DIR / "content" / "labs" / "shared-horizon.html"
        meta = build.parse(sh_path)
        meta_expanded = dict(meta)
        meta_expanded["body"] = meta["body"].replace("{{shared_horizon_atlas}}", self.rendered_atlas)
        doc = build.page_shell(meta_expanded, build.render_page(meta_expanded))
        errs = build.check_page(meta_expanded, doc)
        self.assertEqual(errs, [], f"check_page errors on expanded shared-horizon.html: {errs}")

    def test_05_register_and_humanizer_compliance(self) -> None:
        sh_path = SITE_DIR / "content" / "labs" / "shared-horizon.html"
        if "collaboration_board" in sys.modules or CIN_LOOP_DIR.exists():
            import collaboration_board
            import humanizer_audit

            reg_res = collaboration_board.verify_register_file(sh_path, "everyday")
            self.assertTrue(reg_res.get("compliant", False), f"Register check failed: {reg_res}")
            hum_tells = humanizer_audit.audit_file(sh_path, base_dir=SITE_DIR / "content")
            self.assertEqual(hum_tells, [], f"Humanizer tells found: {hum_tells}")


if __name__ == "__main__":
    unittest.main()
