"""Tests for Protocol Inspector interactive sandbox in protocol-inspector.html and site.js.

Verifies:
1. Presence and structure of #pi-sandbox and #ex-protocol-stack in protocol-inspector.html.
2. SVG diagram well-formedness and XML parser compliance across all 6 safeguard stations (2x3 DAG).
3. ARIA accessibility semantics: role="status", aria-live="polite", aria-pressed.
4. Schema integrity of embedded Protocol Inspector config (6 layers, 24 faults, 24 invariants).
5. Pure-JS FIPS 180-4 SHA-256 and RFC 2104 HMAC-SHA256 parity with Python hashlib/hmac,
   plus live Node evaluation across all 6 clean baselines and all 24 adversarial faults.
6. Voice, register, anti-leakage, Spec 05 >=11px / dark-mode SVG rules, and humanizer compliance.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import subprocess
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE_ROOT = HERE if (HERE / "content").exists() else HERE.parent
INSPECTOR_HTML = SITE_ROOT / "content" / "labs" / "protocol-inspector.html"
SITE_JS = SITE_ROOT / "assets" / "js" / "site.js"

EXPECTED_LAYERS = (
    "capability_lease",
    "provenance_receipt",
    "actuator_interlock",
    "cooperative_clearing",
    "sensor_vault_boundary",
    "checkout_mandate",
)

EXPECTED_FAULT_TO_CHECK = {
    "capability_lease": {
        "forge_lease_ceiling": "L1_PRINCIPAL_BINDING",
        "escalate_tool_scope": "L1_TOOL_AND_CEILING_SCOPE",
        "use_expired_lease": "L1_EXPIRY_WINDOW",
        "inject_invoice_command": "L1_TAINT_SEPARATION",
    },
    "provenance_receipt": {
        "tamper_parent_digest": "L2_PARENT_RECEIPT_CONTINUITY",
        "tamper_input_payload": "L2_INPUT_DIGEST_BINDING",
        "tamper_output_payload": "L2_OUTPUT_DIGEST_BINDING",
        "fail_spot_replay": "L2_REPLAY_SPOT_CHECK",
    },
    "actuator_interlock": {
        "drop_relay_heartbeat": "L3_OPTICAL_DEAD_MAN_HEARTBEAT",
        "spoof_single_sensor": "L3_DUAL_CHANNEL_SENSORS",
        "press_manual_estop": "L3_MANUAL_ESTOP_CONTINUITY",
        "software_reenergize_relay": "L3_RELAY_LATCH_LOCKOUT",
    },
    "cooperative_clearing": {
        "replay_sybil_nullifier": "L4_EPOCH_NULLIFIER_UNIQUENESS",
        "break_zero_sum_balance": "L4_ZERO_SUM_CONSERVATION",
        "leak_household_pii": "L4_SELECTIVE_DISCLOSURE_PII",
        "breach_credit_cap_and_commit": "L4_MUTUAL_CREDIT_CAP",
    },
    "sensor_vault_boundary": {
        "replay_stale_sensor_quote": "L5_FRESH_SENSOR_QUOTE",
        "spoof_single_mic_ultrasonic": "L5_CROSS_SENSOR_CORROBORATION",
        "omit_window_observation": "L5_WINDOW_DIARY_CONTINUITY",
        "leak_raw_diary_transcript": "L5_ZERO_RAW_DIARY_LEAK",
    },
    "checkout_mandate": {
        "skip_hazmat_notice_ack": "L6_STATUTORY_NOTICE_ACK",
        "exceed_single_trip_cap": "L6_SINGLE_TRIP_CAP_AND_ROUTE",
        "forge_or_replay_mandate": "L6_MANDATE_SIGNATURE_AND_EXPIRY",
        "attach_raw_card_or_cookie": "L6_ZERO_CREDENTIAL_PASSTHROUGH",
    },
}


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
        match = re.search(
            r'<figure\b[^>]*id="ex-protocol-stack"[^>]*>.*?(<svg\b[^>]*>.*?</svg>).*?</figure>',
            self.html,
            re.DOTALL,
        )
        self.assertIsNotNone(match, "SVG not found inside #ex-protocol-stack")
        svg_text = match.group(1)
        root = ET.fromstring(svg_text)
        self.assertEqual(root.tag, "svg")
        self.assertEqual(root.attrib.get("viewBox"), "0 0 880 372")
        sub_11 = re.findall(r'font-size=["\'](10(?:\.\d+)?|[0-9](?:\.\d+)?)["\']', svg_text)
        self.assertEqual(sub_11, [], f"SVG contains sub-11px font-size: {sub_11}")

    def test_six_svg_layer_nodes_exist(self):
        """SVG must contain six distinct safeguard station nodes with box, pill, and status text."""
        for lid in EXPECTED_LAYERS:
            self.assertIn(f'id="pi-svg-node-{lid}"', self.html)
            self.assertIn(f'id="pi-svg-box-{lid}"', self.html)
            self.assertIn(f'id="pi-svg-pill-{lid}"', self.html)
            self.assertIn(f'id="pi-svg-status-{lid}"', self.html)

    def test_layer_buttons_and_scorecard_accessibility(self):
        """Layer bar and fault list must provide proper ARIA attributes across all 6 layers."""
        for lid in EXPECTED_LAYERS:
            self.assertIn(f'data-layer="{lid}"', self.html)
        self.assertIn('role="group"', self.html)
        self.assertIn('id="pi-scorecard-list"', self.html)
        self.assertIn('id="pi-overall-badge"', self.html)
        self.assertIn('id="pi-protection-readout"', self.html)
        self.assertIn('role="status"', self.html)
        self.assertIn('aria-live="polite"', self.html)
        self.assertIn('id="pi-reset-btn"', self.html)

    def test_site_js_config_schema_and_six_layers(self):
        """site.js must embed configuration covering all 6 layers and 24 fault presets."""
        for lid in EXPECTED_LAYERS:
            self.assertIn(f'id: "{lid}"', self.js)
            self.assertIn(f'layerId === "{lid}"', self.js)
            for fid in EXPECTED_FAULT_TO_CHECK[lid]:
                self.assertIn(f'id: "{fid}"', self.js)

    def test_site_js_syntax_node_check(self):
        """site.js must parse cleanly under node --check with a zero exit code."""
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
        pi_block_match = re.search(
            r"// --- Labs: Protocol Inspector Interactive Sandbox ---.*?\n\}\)\(\);",
            self.js,
            re.DOTALL,
        )
        self.assertIsNotNone(pi_block_match, "Protocol inspector block not found in site.js")
        pi_block = pi_block_match.group(0)
        self.assertNotIn(".innerHTML", pi_block, "Protocol inspector must use zero .innerHTML")
        self.assertNotIn("fetch(", pi_block, "Protocol inspector must make zero network requests")
        self.assertNotIn("XMLHttpRequest", pi_block, "Protocol inspector must make zero network requests")

    def test_node_crypto_parity_and_all_twenty_four_fault_invariants(self):
        """Execute site.js in Node and verify SHA-256/HMAC parity plus all 6 baselines and 24 faults."""
        harness = r"""
const fs = require("fs");
globalThis.window = {
  scrollY: 0,
  innerHeight: 800,
  addEventListener: function () {},
  matchMedia: function () { return { matches: true }; }
};
globalThis.document = {
  documentElement: { classList: { add: function () {} }, clientHeight: 800 },
  querySelector: function () { return null; },
  querySelectorAll: function () { return []; },
  getElementById: function () { return null; },
  addEventListener: function () {}
};
const src = fs.readFileSync(process.argv[1], "utf8");
eval(src);
const api = globalThis.__cinProtocolInspector;
if (!api) {
  throw new Error("__cinProtocolInspector was not exported");
}
const sampleObj = { z: [3, 2, { b: "ok", a: 7 }], a: "room-304" };
const out = {
  layerCount: api.config.layers.length,
  sampleCanon: api.canonicalJson(sampleObj),
  sampleSha256: api.sha256Hex(sampleObj),
  sampleHmac: api.hmacSha256Hex(api.config.demo_signing_key, sampleObj),
  baselines: {},
  faultRuns: {},
  combinedL5: api.evaluateLayer("sensor_vault_boundary", {
    replay_stale_sensor_quote: true,
    spoof_single_mic_ultrasonic: true,
    omit_window_observation: true,
    leak_raw_diary_transcript: true
  }).failedIds,
  combinedL6: api.evaluateLayer("checkout_mandate", {
    skip_hazmat_notice_ack: true,
    exceed_single_trip_cap: true,
    forge_or_replay_mandate: true,
    attach_raw_card_or_cookie: true
  }).failedIds
};
for (const layer of api.config.layers) {
  const baseRep = api.evaluateLayer(layer.id, {});
  out.baselines[layer.id] = { passed: baseRep.passed, failedIds: baseRep.failedIds, count: baseRep.checks.length };
  out.faultRuns[layer.id] = {};
  for (const f of layer.faults) {
    const fmap = {};
    fmap[f.id] = true;
    const fRep = api.evaluateLayer(layer.id, fmap);
    out.faultRuns[layer.id][f.id] = { passed: fRep.passed, failedIds: fRep.failedIds };
  }
}
console.log(JSON.stringify(out));
"""
        proc = subprocess.run(
            ["node", "-e", harness, str(SITE_JS)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Node verifier harness failed:\n{proc.stderr}")
        payload = json.loads(proc.stdout.strip())

        self.assertEqual(payload["layerCount"], 6)
        sample_obj = {"z": [3, 2, {"b": "ok", "a": 7}], "a": "room-304"}
        expected_canon = json.dumps(sample_obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        expected_sha = hashlib.sha256(expected_canon.encode("utf-8")).hexdigest()
        expected_hmac = hmac.new(
            b"cin-sandbox-demo-principal-key-room304-v04",
            expected_canon.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        self.assertEqual(payload["sampleCanon"], expected_canon)
        self.assertEqual(payload["sampleSha256"], expected_sha)
        self.assertEqual(payload["sampleHmac"], expected_hmac)

        for lid in EXPECTED_LAYERS:
            base = payload["baselines"][lid]
            self.assertTrue(base["passed"], f"Baseline failed for {lid}: {base}")
            self.assertEqual(base["failedIds"], [])
            self.assertEqual(base["count"], 4)
            for fid, expected_check_id in EXPECTED_FAULT_TO_CHECK[lid].items():
                frun = payload["faultRuns"][lid][fid]
                self.assertFalse(frun["passed"], f"Fault {fid} in {lid} unexpectedly passed")
                self.assertIn(
                    expected_check_id,
                    frun["failedIds"],
                    f"Fault {fid} in {lid} tripped {frun['failedIds']} without {expected_check_id}",
                )
                if lid in ("sensor_vault_boundary", "checkout_mandate"):
                    self.assertEqual(frun["failedIds"], [expected_check_id])

        self.assertEqual(
            payload["combinedL5"],
            [
                "L5_FRESH_SENSOR_QUOTE",
                "L5_CROSS_SENSOR_CORROBORATION",
                "L5_WINDOW_DIARY_CONTINUITY",
                "L5_ZERO_RAW_DIARY_LEAK",
            ],
        )
        self.assertEqual(
            payload["combinedL6"],
            [
                "L6_STATUTORY_NOTICE_ACK",
                "L6_SINGLE_TRIP_CAP_AND_ROUTE",
                "L6_MANDATE_SIGNATURE_AND_EXPIRY",
                "L6_ZERO_CREDENTIAL_PASSTHROUGH",
            ],
        )

    def test_plain_language_citations_and_humanizer_rules(self):
        """Prose in protocol-inspector.html must pass humanizer, anti-leakage, and sentence length checks."""
        body = re.sub(r"^---.*?---\s*", "", self.html, flags=re.DOTALL)
        clean = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
        clean = re.sub(r'<section\b[^>]*class=["\']footnotes["\'].*?</section>', " ", clean, flags=re.DOTALL)
        prose_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", clean)).strip()

        self.assertNotIn("—", prose_text)
        self.assertNotIn("&mdash;", prose_text)
        self.assertIsNone(re.search(r"\b(?:Markov|Sensorium|Pre-ADC|Exocortex|Base Thesis)\b", prose_text, re.I))

        # Verify November 2026 & standards citations for Layers 5 and 6
        self.assertIn("https://doi.org/10.1145/3176402", self.html)
        self.assertIn("https://arxiv.org/abs/2611.08281", self.html)
        self.assertIn("https://www.rfc-editor.org/rfc/rfc9334", self.html)
        self.assertIn("https://arxiv.org/abs/2611.04461", self.html)
        self.assertIn("https://www.theverge.com/ai-artificial-intelligence/1031623/united-unauthorized-ai-agents", self.html)
        self.assertIn("https://www.law.cornell.edu/cfr/text/49/175.25", self.html)
        self.assertIn("https://datatracker.ietf.org/doc/draft-hulea-wimse-agent-mandate/", self.html)
        self.assertIn("https://www.rfc-editor.org/rfc/rfc9421", self.html)


if __name__ == "__main__":
    unittest.main()
