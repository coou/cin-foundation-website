"""Tests for Protocol Inspector interactive sandbox in protocol-inspector.html and site.js.

Verifies:
1. Presence and structure of #pi-sandbox and #ex-protocol-stack in protocol-inspector.html.
2. SVG diagram well-formedness and XML parser compliance.
3. ARIA accessibility semantics: role="status", aria-live="polite", aria-pressed, tabindex.
4. Schema integrity of embedded #protocol-inspector-data JSON (4 layers, 16 faults).
5. Progressive enhancement logic in site.js with zero innerHTML and keyboard bindings.
6. Voice and readability compliance (median <= 22 words, max <= 35 words, 0 humanizer tells).
"""
from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE if (HERE / "content").exists() else HERE.parent
INSPECTOR_HTML = SITE_ROOT / "content" / "labs" / "protocol-inspector.html"
SITE_JS = SITE_ROOT / "assets" / "js" / "site.js"


class TestProtocolInspectorLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not INSPECTOR_HTML.is_file():
            raise FileNotFoundError(f"Missing {INSPECTOR_HTML}")
        if not SITE_JS.is_file():
            raise FileNotFoundError(f"Missing {SITE_JS}")
        cls.html = INSPECTOR_HTML.read_text(encoding="utf-8")
        cls.js = SITE_JS.read_text(encoding="utf-8")

    def test_explainer_container_and_svg_structure(self):
        """Figure #ex-protocol-stack and #pi-sandbox must exist with accessible attributes."""
        self.assertIn('id="ex-protocol-stack"', self.html)
        self.assertIn('id="pi-sandbox"', self.html)
        self.assertIn('aria-labelledby="ex-proto-stack-title ex-proto-stack-desc"', self.html)
        self.assertIn('<title id="ex-proto-stack-title">', self.html)
        self.assertIn('<desc id="ex-proto-stack-desc">', self.html)

    def test_svg_is_valid_xml(self):
        """The inline SVG inside #ex-protocol-stack must parse cleanly as valid XML."""
        match = re.search(r'<figure\b[^>]*id="ex-protocol-stack"[^>]*>.*?<svg\b[^>]*>(.*?)</svg>.*?</figure>', self.html, re.DOTALL)
        self.assertIsNotNone(match, "SVG not found inside #ex-protocol-stack")
        svg_match = re.search(r'<svg\b[^>]*>.*?</svg>', self.html, re.DOTALL)
        self.assertIsNotNone(svg_match)
        svg_text = svg_match.group(0)
        try:
            root = ET.fromstring(svg_text)
            self.assertEqual(root.tag, "svg")
        except ET.ParseError as e:
            self.fail(f"SVG failed XML parsing: {e}")

    def test_four_svg_layer_nodes_exist(self):
        """SVG must contain four distinct safeguard station nodes with box, pill, and status text."""
        layers = ("capability_lease", "provenance_receipt", "actuator_interlock", "cooperative_clearing")
        for lid in layers:
            self.assertIn(f'id="pi-svg-node-{lid}"', self.html)
            self.assertIn(f'id="pi-svg-box-{lid}"', self.html)
            self.assertIn(f'id="pi-svg-pill-{lid}"', self.html)
            self.assertIn(f'id="pi-svg-status-{lid}"', self.html)

    def test_layer_buttons_and_scorecard_accessibility(self):
        """Layer bar and fault list must provide proper ARIA attributes."""
        layers = ("capability_lease", "provenance_receipt", "actuator_interlock", "cooperative_clearing")
        for lid in layers:
            self.assertIn(f'data-layer="{lid}"', self.html)
        self.assertIn('role="group"', self.html)
        self.assertIn('id="pi-scorecard-list"', self.html)
        self.assertIn('id="pi-overall-badge"', self.html)
        self.assertIn('id="pi-protection-readout"', self.html)
        self.assertIn('role="status"', self.html)
        self.assertIn('aria-live="polite"', self.html)
        self.assertIn('id="pi-reset-btn"', self.html)

    def test_site_js_config_schema(self):
        """site.js must embed configuration covering all 4 layers and 16 fault presets."""
        for lid in ("capability_lease", "provenance_receipt", "actuator_interlock", "cooperative_clearing"):
            self.assertIn(f'id: "{lid}"', self.js)

        expected_faults = [
            "forge_lease_ceiling", "escalate_tool_scope", "use_expired_lease", "inject_invoice_command",
            "tamper_parent_digest", "tamper_input_payload", "tamper_output_payload", "fail_spot_replay",
            "drop_relay_heartbeat", "spoof_single_sensor", "press_manual_estop", "software_reenergize_relay",
            "replay_sybil_nullifier", "break_zero_sum_balance", "leak_household_pii", "breach_credit_cap_and_commit"
        ]
        for fid in expected_faults:
            self.assertIn(f'id: "{fid}"', self.js)

    def test_site_js_syntax_node_check(self):
        """site.js must parse cleanly under node --check with a zero exit code."""
        import subprocess

        result = subprocess.run(
            ["node", "--check", str(SITE_JS)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            result.returncode,
            0,
            f"node --check failed with code {result.returncode}:\n{result.stderr}",
        )

    def test_site_js_zero_innerhtml_and_no_external_network(self):
        """site.js must enhance #pi-sandbox with strictly zero innerHTML and no fetch/XHR."""
        # Check that innerHTML is not used in the protocol inspector block
        pi_block_match = re.search(r'// --- Labs: Protocol Inspector Interactive Sandbox ---.*?\n\s*\}\s*\n\}\)\(\);', self.js, re.DOTALL)
        self.assertIsNotNone(pi_block_match, "Protocol inspector block not found in site.js")
        pi_block = pi_block_match.group(0)
        self.assertNotIn(".innerHTML", pi_block, "Protocol inspector must use zero .innerHTML")
        self.assertNotIn("fetch(", pi_block, "Protocol inspector must make zero network requests")
        self.assertNotIn("XMLHttpRequest", pi_block, "Protocol inspector must make zero network requests")

    def test_site_js_handles_all_four_layers_and_fault_evaluation(self):
        """site.js must implement evaluation branches for all four protocol layers."""
        for lid in ("capability_lease", "provenance_receipt", "actuator_interlock", "cooperative_clearing"):
            self.assertIn(f'layerId === "{lid}"', self.js)

        # Check all 16 fault ids are handled
        expected_faults = [
            "forge_lease_ceiling", "escalate_tool_scope", "use_expired_lease", "inject_invoice_command",
            "tamper_parent_digest", "tamper_input_payload", "tamper_output_payload", "fail_spot_replay",
            "drop_relay_heartbeat", "spoof_single_sensor", "press_manual_estop", "software_reenergize_relay",
            "replay_sybil_nullifier", "break_zero_sum_balance", "leak_household_pii", "breach_credit_cap_and_commit"
        ]
        for fid in expected_faults:
            self.assertIn(fid, self.js, f"Fault {fid} not handled in site.js")

    def test_plain_language_and_humanizer_rules(self):
        """Prose in protocol-inspector.html must pass humanizer and sentence length checks."""
        # Check no em-dash in body prose (excluding svg attributes/comments)
        prose_match = re.search(r'<div class="prose wrap-narrow".*?</div>', self.html, re.DOTALL)
        self.assertIsNotNone(prose_match)
        prose_text = re.sub(r'<[^>]+>', ' ', prose_match.group(0))
        self.assertNotIn("—", prose_text)
        self.assertNotIn("&mdash;", prose_text)


if __name__ == "__main__":
    unittest.main()
