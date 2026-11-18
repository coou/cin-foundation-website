#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity,
live mobile JS telemetry updates, and five-primitive Base Thesis researcher
grounding across /labs/sensor-boundary/, /labs/protocol-inspector/, and
/labs/observatory/ (completing 5/5 /labs/ workbench Spec 05 parity).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = Path(__file__).resolve().parents[1]
LABS_DIR = SITE_DIR / "content" / "labs"
SITE_JS = SITE_DIR / "assets" / "js" / "site.js"

CIN_LOOP_DIR = Path(r"E:\CIN\loop")
if CIN_LOOP_DIR.exists() and str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))


class LabsWorkbenchesSpec05ParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sensor_html = (LABS_DIR / "sensor-boundary.html").read_text(encoding="utf-8")
        cls.proto_html = (LABS_DIR / "protocol-inspector.html").read_text(encoding="utf-8")
        cls.obs_html = (LABS_DIR / "observatory.html").read_text(encoding="utf-8")
        cls.sh_html = (LABS_DIR / "shared-horizon.html").read_text(encoding="utf-8")
        cls.idx_html = (LABS_DIR / "index.html").read_text(encoding="utf-8")
        cls.site_js = SITE_JS.read_text(encoding="utf-8")

    @staticmethod
    def _extract_figure(html: str, fig_id: str) -> str:
        m = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
            html,
            re.DOTALL,
        )
        if not m:
            raise AssertionError(f"Missing figure #{fig_id}")
        return m.group(1)

    def _assert_dual_svgs(self, fig_body: str, expected_mobile_vb: str) -> tuple[ET.Element, ET.Element]:
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_body, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Must provide paired .diagram-desktop and .diagram-mobile SVGs")

        roots: list[ET.Element] = []
        for svg_str in svgs:
            xml_src = (
                svg_str
                if "xmlns=" in svg_str
                else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            root = ET.fromstring(xml_src)
            roots.append(root)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28, f"SVG exceeds 28 text nodes ({len(text_nodes)})")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"SVG font-size {fs} < 11px")

        desktop_root, mobile_root = roots
        self.assertIn("diagram-desktop", desktop_root.attrib.get("class", ""))
        self.assertIn("diagram-mobile", mobile_root.attrib.get("class", ""))
        self.assertEqual(mobile_root.attrib.get("viewBox"), expected_mobile_vb)

        for text_el in mobile_root.iter():
            if not text_el.tag.endswith("text"):
                continue
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = (
                x + (est_width / 2.0)
                if anchor == "middle"
                else (x if anchor == "end" else x + est_width)
            )
            self.assertLessEqual(
                right_edge,
                310.0,
                f"Mobile SVG text '{content}' overflows card (right_edge={right_edge:.1f})",
            )
        return desktop_root, mobile_root

    def test_01_all_five_labs_workbenches_have_explicit_dark_theme_and_mobile_parity(self) -> None:
        """All five /labs/ HTML pages define @media (prefers-color-scheme: dark), [data-theme='dark'], and .diagram-mobile."""
        pages = {
            "index.html": self.idx_html,
            "shared-horizon.html": self.sh_html,
            "sensor-boundary.html": self.sensor_html,
            "protocol-inspector.html": self.proto_html,
            "observatory.html": self.obs_html,
        }
        for name, raw in pages.items():
            self.assertIn("@media (prefers-color-scheme: dark)", raw, name)
            self.assertIn('[data-theme="dark"]', raw, name)
            self.assertIn("diagram-mobile", raw, name)
            for token in ("#221F2A", "#EDE6DC", "#8FD4B6", "#F09D82"):
                self.assertIn(token, raw, f"{name} missing Spec 05 dark token {token}")

    def test_02_sensor_and_protocol_dual_svgs_and_mobile_ids(self) -> None:
        """#ex-sensor-wind-tunnel and #ex-protocol-stack provide dual Spec 05 SVGs with mobile telemetry IDs."""
        sensor_fig = self._extract_figure(self.sensor_html, "ex-sensor-wind-tunnel")
        self._assert_dual_svgs(sensor_fig, "0 0 330 436")
        for idx in range(6):
            self.assertIn(f'id="sim-p3-m-bar-{idx}"', sensor_fig)
            self.assertIn(f'id="sim-p3-m-val-{idx}"', sensor_fig)

        proto_fig = self._extract_figure(self.proto_html, "ex-protocol-stack")
        self._assert_dual_svgs(proto_fig, "0 0 330 572")
        self.assertNotIn("min-width: 660px", self.proto_html)
        for lid in (
            "capability_lease",
            "provenance_receipt",
            "actuator_interlock",
            "cooperative_clearing",
            "sensor_vault_boundary",
            "checkout_mandate",
        ):
            self.assertIn(f'id="pi-svg-m-node-{lid}"', proto_fig)
            self.assertIn(f'id="pi-svg-m-box-{lid}"', proto_fig)
            self.assertIn(f'id="pi-svg-m-pill-{lid}"', proto_fig)
            self.assertIn(f'id="pi-svg-m-status-{lid}"', proto_fig)

    def test_03_site_js_updates_mobile_svg_telemetry_live(self) -> None:
        """site.js updates both sim-p3-m-* and pi-svg-m-* elements cleanly without unsafe DOM APIs."""
        self.assertIn("sim-p3-m-bar-", self.site_js)
        self.assertIn("pi-svg-m-box-", self.site_js)
        for forbidden in (".innerHTML", "outerHTML", "eval(", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(forbidden, self.site_js)

        node_bin = shutil.which("node")
        if not node_bin:
            return

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const jsCode = fs.readFileSync(process.env.SITE_JS_PATH, "utf8");

function makeEl(id, initialAttrs = {}, initialText = "") {
  const attrs = Object.assign({}, initialAttrs);
  const listeners = {};
  const classes = new Set((initialAttrs.class || "").split(/\s+/).filter(Boolean));
  return {
    id,
    value: initialAttrs.value || "",
    textContent: initialText,
    disabled: false,
    firstChild: null,
    style: {},
    classList: {
      add: (c) => classes.add(c),
      remove: (c) => classes.delete(c),
      toggle: (c, force) => {
        const next = force === undefined ? !classes.has(c) : Boolean(force);
        if (next) classes.add(c); else classes.delete(c);
        return next;
      },
      contains: (c) => classes.has(c)
    },
    getAttribute: (k) => (k in attrs ? attrs[k] : null),
    setAttribute: (k, v) => { attrs[k] = String(v); },
    appendChild: () => {},
    removeChild: () => {},
    addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
    trigger: (ev) => { (listeners[ev] || []).forEach((fn) => fn({ preventDefault: () => {} })); }
  };
}

const els = {
  "sim-sensor-channels": makeEl("sim-sensor-channels", { value: "3" }),
  "sim-sensor-spot": makeEl("sim-sensor-spot", { value: "80" }),
  "sim-sensor-lineages": makeEl("sim-sensor-lineages", { value: "4" }),
  "sim-sensor-window": makeEl("sim-sensor-window", { value: "100" }),
  "sim-sensor-channels-out": makeEl("sim-sensor-channels-out"),
  "sim-sensor-spot-out": makeEl("sim-sensor-spot-out"),
  "sim-sensor-lineages-out": makeEl("sim-sensor-lineages-out"),
  "sim-sensor-window-out": makeEl("sim-sensor-window-out"),
  "sim-p3-kpi-fail": makeEl("sim-p3-kpi-fail"),
  "sim-p3-kpi-diary": makeEl("sim-p3-kpi-diary"),
  "sim-p3-kpi-bias": makeEl("sim-p3-kpi-bias"),
  "sim-p3-kpi-escrow": makeEl("sim-p3-kpi-escrow"),
  "sim-p3-readout": makeEl("sim-p3-readout"),
  "sim-p3-status-text": makeEl("sim-p3-status-text")
};
for (let i = 0; i < 6; i++) {
  els["sim-p3-bar-" + i] = makeEl("sim-p3-bar-" + i);
  els["sim-p3-val-" + i] = makeEl("sim-p3-val-" + i);
  els["sim-p3-m-bar-" + i] = makeEl("sim-p3-m-bar-" + i);
  els["sim-p3-m-val-" + i] = makeEl("sim-p3-m-val-" + i);
}
const btnNaive = makeEl("btn-naive", { "data-preset": "naive" });
const sensorPanel = makeEl("sim-panel-sensor");
sensorPanel.querySelectorAll = (sel) => sel === ".sim-preset-btn" ? [btnNaive] : [];
els["sim-panel-sensor"] = sensorPanel;

global.window = {
  matchMedia: () => ({ matches: false }),
  addEventListener: () => {},
  location: { hash: "", pathname: "/labs/sensor-boundary/", search: "" },
  history: { replaceState: () => {} }
};
global.document = {
  documentElement: { classList: { add: () => {} }, clientHeight: 800 },
  getElementById: (id) => els[id] || null,
  querySelector: () => null,
  querySelectorAll: () => [],
  addEventListener: () => {},
  createElement: (tag) => makeEl(tag)
};

vm.runInThisContext(jsCode);
btnNaive.trigger("click");
console.log(JSON.stringify({
  mVal0: els["sim-p3-m-val-0"].textContent,
  mBar0Width: els["sim-p3-m-bar-0"].getAttribute("width"),
  dBar0Width: els["sim-p3-bar-0"].getAttribute("width")
}));
"""
        env = dict(os.environ, SITE_JS_PATH=str(SITE_JS))
        proc = subprocess.run(
            [node_bin, "-e", harness],
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        res = json.loads(proc.stdout.strip())
        self.assertEqual(res["mVal0"], "81.6%")
        self.assertEqual(res["mBar0Width"], "195.8")
        self.assertEqual(res["dBar0Width"], "346.0")

    def test_04_five_primitive_base_thesis_and_everyday_register(self) -> None:
        """All three upgraded /labs/ workbenches disclose all five Base Thesis primitives in researcher notes and pass everyday register."""
        required_anchors = (
            "Device Time",
            "DMTF SPDM",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "IEC 61508",
            "C2PA",
            "Balkin",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://www.rfc-editor.org/rfc/rfc9943",
            "https://doi.org/10.1145/365230.365252",
            "https://doi.org/10.1257/aer.100.3.641",
        )
        for name, raw in (
            ("sensor-boundary.html", self.sensor_html),
            ("protocol-inspector.html", self.proto_html),
            ("observatory.html", self.obs_html),
        ):
            for anchor in required_anchors:
                self.assertIn(anchor, raw, f"{name} missing Base Thesis anchor {anchor}")

        if CIN_LOOP_DIR.exists():
            import collaboration_board
            import humanizer_audit

            for fname in ("sensor-boundary.html", "protocol-inspector.html", "observatory.html"):
                fpath = LABS_DIR / fname
                reg = collaboration_board.verify_register_file(fpath, "everyday")
                self.assertTrue(reg.get("compliant", False), f"Register violation in {fname}: {reg}")
                tells = humanizer_audit.audit_file(fpath, base_dir=SITE_DIR / "content")
                self.assertEqual(tells, [], f"Humanizer tells in {fname}: {tells}")


if __name__ == "__main__":
    unittest.main()
