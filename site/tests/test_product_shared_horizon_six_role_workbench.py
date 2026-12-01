#!/usr/bin/env python3
"""Deterministic regression suite for D-2543:
1. Restores page_shell _parse_extra_scripts(meta) deferred <script> loading across all 7 interactive Labs.
2. Enriches sync_and_render_shared_horizon_atlas() inline catalog with card id and full multi-step st arrays.
3. Verifies #sh-workbench-section four-meter ARIA gauges, six-role coverage strip, dark-mode + mobile CSS parity,
   late-November 2026 primary sources (arXiv:2611.37500, 2611.35948, 2611.35190, 2611.25821), JS R10 safety,
   everyday register compliance, and zero humanizer or staged-contrast violations.
"""
from __future__ import annotations

import html as html_mod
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


class ProductSharedHorizonSixRoleWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sh_path = SITE_DIR / "content" / "labs" / "shared-horizon.html"
        cls.sh_raw = cls.sh_path.read_text(encoding="utf-8")
        cls.play_js_path = SITE_DIR / "assets" / "js" / "shared-horizon-play.js"
        cls.play_js_raw = cls.play_js_path.read_text(encoding="utf-8")
        cls.rendered_atlas = build.sync_and_render_shared_horizon_atlas()

    def test_01_page_shell_injects_declared_front_matter_scripts_across_labs(self) -> None:
        expected_lab_scripts = {
            "shared-horizon.html": "shared-horizon-play.js",
            "cin-evals.html": "cin-evals.js",
            "institutions.html": "institutions-atlas.js",
            "lab-overlays.html": "lab-overlays.js",
            "scenario-2035.html": "scenario-2035.js",
            "simulations.html": "simulations-lab.js",
            "sovereign-authorities.html": "sovereign-authorities.js",
        }
        for page_name, js_file in expected_lab_scripts.items():
            page_path = SITE_DIR / "content" / "labs" / page_name
            self.assertTrue(page_path.is_file(), f"Missing lab page {page_name}")
            self.assertTrue((SITE_DIR / "assets" / "js" / js_file).is_file(), f"Missing JS asset {js_file}")
            meta = build.parse(page_path)
            doc = build.page_shell(meta, "<p>Body</p>")
            self.assertIn(
                f'/assets/js/{js_file}?v=',
                doc,
                f"page_shell failed to inject deferred script {js_file} for {page_name}",
            )

        # Nonexistent script names must fail closed and never emit broken script tags
        bogus_meta = dict(build.parse(self.sh_path))
        bogus_meta["script"] = "does-not-exist-999.js"
        bogus_doc = build.page_shell(bogus_meta, "<p>Body</p>")
        self.assertNotIn("does-not-exist-999.js", bogus_doc)

    def test_02_atlas_catalog_exports_card_ids_and_full_step_arrays(self) -> None:
        m = re.search(r'data-atlas-catalog="([^"]+)"', self.rendered_atlas)
        self.assertIsNotNone(m, "Missing data-atlas-catalog on #sh-live-explorer")
        payload = json.loads(html_mod.unescape(m.group(1)))
        cards = [it for it in payload["items"] if it.get("k") == "card"]
        self.assertGreaterEqual(len(cards), 450)
        self.assertTrue(all(bool(c.get("kid")) for c in cards), "Every compiled card must carry non-empty kid")
        multi_step_cards = [c for c in cards if isinstance(c.get("st"), list) and len(c["st"]) >= 2]
        self.assertGreaterEqual(
            len(multi_step_cards),
            400,
            "Compiled inline catalog must preserve multi-step real_world_steps arrays",
        )
        self.assertNotIn("game cards and brief memos", self.rendered_atlas)
        self.assertIn("action cards and coalition tables", self.rendered_atlas)

    def test_03_workbench_html_meters_roles_dark_mode_and_nov2026_citations(self) -> None:
        for required_id in (
            'id="sh-workbench-section"',
            'id="sh-bench-copy"',
            'id="sh-bench-clear"',
            'id="sh-meter-bar-oversight"',
            'id="sh-meter-bar-trust"',
            'id="sh-meter-bar-concentration"',
            'id="sh-meter-bar-pace"',
            'id="sh-bench-count"',
            'id="sh-bench-verdict"',
            'id="sh-bench-plan-list"',
        ):
            self.assertIn(required_id, self.sh_raw, f"Missing workbench element {required_id}")

        for role_key in (
            "general_public",
            "public_official",
            "alignment_safety",
            "frontier_lab",
            "builder",
            "civil_society",
        ):
            self.assertIn(f'data-bench-role-chip="{role_key}"', self.sh_raw)

        for preset in ("full", "pair", "solo"):
            self.assertIn(f'data-bench-preset="{preset}"', self.sh_raw)

        for css_token in (
            "@media (prefers-color-scheme: dark)",
            '[data-theme="dark"] .sh-workbench',
            '[data-theme="light"] .sh-workbench',
            "@media (max-width: 640px)",
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(css_token, self.sh_raw, f"Missing CSS parity token {css_token}")

        for citation in (
            "https://arxiv.org/abs/2611.37500",
            "https://arxiv.org/abs/2611.35948",
            "https://arxiv.org/abs/2611.35190",
            "https://arxiv.org/abs/2611.25821",
        ):
            self.assertIn(citation, self.sh_raw, f"Missing late-Nov 2026 citation {citation}")

    def test_04_js_r10_safety_and_full_page_accessibility_gate(self) -> None:
        self.assertEqual(build.check_js(), [])
        for forbidden_js in ("innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(forbidden_js, self.play_js_raw)
        self.assertEqual(
            re.findall(r"https?://[^\s'\"`]+", self.play_js_raw),
            [],
            "shared-horizon-play.js must not hardcode external URLs; pass seed URLs via HTML data-* attributes",
        )
        self.assertIn("data-seed-urls=", self.sh_raw)
        for seed_url in (
            "https://c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
            "https://doi.org/10.6028/NIST.AI.100-1",
            "https://arxiv.org/abs/2312.06942",
            "https://www.gov.uk/government/publications/frontier-ai-safety-commitments-ai-seoul-summit-2024/frontier-ai-safety-commitments-ai-seoul-summit-2024",
            "https://arxiv.org/abs/2611.17115",
            "https://arxiv.org/abs/2611.25821",
        ):
            self.assertIn(f'data-source-url="{seed_url}"', self.sh_raw)
        for expected_js in ("MutationObserver", "aria-pressed", "aria-valuenow", "aria-valuetext", "sh-bench-toggle-btn"):
            self.assertIn(expected_js, self.play_js_raw)

        meta = build.parse(self.sh_path)
        meta_expanded = dict(meta)
        meta_expanded["body"] = meta["body"].replace("{{shared_horizon_atlas}}", self.rendered_atlas)
        doc = build.page_shell(meta_expanded, build.render_page(meta_expanded))
        self.assertEqual(build.check_page(meta_expanded, doc), [])

    def test_05_everyday_register_humanizer_and_zero_contrasts(self) -> None:
        contrast_rx = re.compile(r"\b(?:instead of|rather than|not only|not merely|not just)\b", re.I)
        self.assertIsNone(contrast_rx.search(self.sh_raw), "Staged contrast phrasing found in shared-horizon.html")
        if CIN_LOOP_DIR.exists():
            import collaboration_board
            import humanizer_audit

            reg = collaboration_board.verify_register_file(self.sh_path, "everyday")
            self.assertTrue(reg.get("compliant", False), f"Everyday register failure: {reg}")
            tells = humanizer_audit.audit_file(self.sh_path, base_dir=SITE_DIR / "content")
            self.assertEqual(tells, [], f"Humanizer tells found: {tells}")


if __name__ == "__main__":
    unittest.main()
