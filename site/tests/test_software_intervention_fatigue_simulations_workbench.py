#!/usr/bin/env python3
"""Deterministic verification suite for the Scenario 6 Capacity-Budgeted Intervention-Value
& Automated Benchmark Defect Audit Wind-Tunnel Workbench on /labs/simulations/ (D-2412):
1. Spec 05 planar SVG parity on #ex-fatigue-wind-tunnel: dual .diagram-desktop + .diagram-mobile
   SVGs, >=3 <line> connectors, >=3 <polygon> arrowheads, >=11px fonts, <28 text nodes per SVG,
   mobile viewBox <=330px and right-edge <=310px, and dark-mode #8FD4B6/#F09D82 contrast parity.
2. Live Node VM execution of simulations-lab.js across all 4 oversight-capacity & benchmark-audit
   presets (static_unaudited, aggressive_flooded, utility_no_aba, cin_budgeted_aba), URL query
   hydration, keyboard roving focus, reset controls, and strict zero-innerHTML / zero-network DOM safety.
3. Verified cached arXiv citations (2606.08919, 2606.21399, 2605.26079), zero negative contrast
   phrases, everyday sentence-length bounds (<=20w median, <=34w max), and complete five-primitive
   Base Thesis provenance inside <aside class="for-researchers">.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = Path(__file__).resolve().parents[1]
SIM_HTML = SITE_DIR / "content" / "labs" / "simulations.html"
SIM_JS = SITE_DIR / "assets" / "js" / "simulations-lab.js"

REQUIRED_FATIGUE_URLS = (
    "https://arxiv.org/abs/2606.08919",
    "https://arxiv.org/abs/2606.21399",
    "https://arxiv.org/abs/2605.26079",
    "https://www.rfc-editor.org/rfc/rfc9334",
    "https://www.rfc-editor.org/rfc/rfc9943",
)


class SoftwareInterventionFatigueSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_html = SIM_HTML.read_text(encoding="utf-8")
        cls.raw_js = SIM_JS.read_text(encoding="utf-8")

    def test_01_spec05_fatigue_dual_svgs_arrowheads_and_mobile_bounds(self) -> None:
        for token in (
            ':root[data-theme="dark"] #ex-fatigue-wind-tunnel',
            '[data-theme="dark"] #ex-fatigue-wind-tunnel',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(token, self.raw_html, f"simulations.html missing Spec 05 token: {token}")

        m = re.search(
            r'<figure\b[^>]*\bid="ex-fatigue-wind-tunnel"[^>]*>(.*?)</figure>',
            self.raw_html,
            flags=re.S,
        )
        self.assertIsNotNone(m, "Missing figure #ex-fatigue-wind-tunnel")
        fig_body = m.group(1)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_body, flags=re.S)
        self.assertEqual(len(svgs), 2, "#ex-fatigue-wind-tunnel must contain desktop + mobile SVGs")

        for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
            self.assertNotIn("->", svg_str)
            self.assertNotIn("-&gt;", svg_str)
            xml_src = (
                svg_str
                if "xmlns=" in svg_str
                else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            root = ET.fromstring(xml_src)
            self.assertEqual(root.attrib.get("role"), "img")
            self.assertIsNotNone(next((el for el in root if el.tag.endswith("title")), None))
            self.assertIsNotNone(next((el for el in root if el.tag.endswith("desc")), None))

            lines = [el for el in root.iter() if el.tag.endswith("line")]
            polys = [el for el in root.iter() if el.tag.endswith("polygon")]
            texts = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertGreaterEqual(len(lines), 3)
            self.assertGreaterEqual(len(polys), 3)
            self.assertLess(len(texts), 28)
            for fs in re.findall(r'font-size="([0-9.]+)"', svg_str):
                self.assertGreaterEqual(float(fs), 11.0)

            if view_name == "mobile":
                vb = root.attrib.get("viewBox", "0 0 999 0").split()
                self.assertLessEqual(float(vb[2]), 310.0)
                for el in root.iter():
                    if el.tag.endswith("rect") and "x" in el.attrib and "width" in el.attrib:
                        self.assertLessEqual(float(el.attrib["x"]) + float(el.attrib["width"]), 310.0)
                    if el.tag.endswith("text"):
                        txt = (el.text or "").strip()
                        if not txt:
                            continue
                        x = float(el.attrib.get("x", "0"))
                        fs_val = float(el.attrib.get("font-size", "11"))
                        anchor = el.attrib.get("text-anchor", "start")
                        est_w = len(txt) * (fs_val * 0.58)
                        right_edge = x + est_w / 2 if anchor == "middle" else (x if anchor == "end" else x + est_w)
                        self.assertLessEqual(right_edge, 310.0, f"Mobile text '{txt}' right edge {right_edge:.1f} > 310")

    def test_02_interactive_js_presets_url_sync_keyboard_and_dom_safety(self) -> None:
        for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(forbidden, self.raw_js, f"simulations-lab.js contains forbidden API: {forbidden}")

        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js binary required for VM harness verification")

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function makeEl(id, tag, attrs = {}) {
  const listeners = {};
  const classes = new Set((attrs.className || "").split(/\s+/).filter(Boolean));
  const map = Object.assign({}, attrs);
  return {
    id,
    tagName: tag,
    value: attrs.value || "",
    textContent: attrs.textContent || "",
    focused: false,
    classList: {
      toggle(c, force) {
        if (force) classes.add(c); else classes.delete(c);
      },
      contains(c) { return classes.has(c); }
    },
    setAttribute(k, v) { map[k] = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(map, k) ? map[k] : null; },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, payload = {}) { (listeners[ev] || []).forEach(fn => fn(payload)); },
    focus() { this.focused = true; },
    querySelectorAll() { return []; }
  };
}

function runScenario(searchStr) {
  const els = {};
  const reg = (id, tag, attrs) => { els[id] = makeEl(id, tag, attrs); return els[id]; };
  reg("sim-esc-budget", "INPUT", { value: "24" });
  reg("sim-interv-util", "INPUT", { value: "98" });
  reg("sim-ocap-breaker", "INPUT", { value: "98" });
  reg("sim-aba-audit", "INPUT", { value: "100" });
  [
    "sim-esc-budget-out", "sim-interv-util-out", "sim-ocap-breaker-out", "sim-aba-audit-out",
    "sim-f-path-guarded", "sim-f-path-fatigue", "sim-f-path-static",
    "sim-f-dot-guarded", "sim-f-dot-fatigue", "sim-f-dot-static",
    "sim-f-cursor-line", "sim-f-tick-end",
    "sim-f-mob-path-guarded", "sim-f-mob-path-fatigue", "sim-f-mob-path-static",
    "sim-f-mob-dot-guarded", "sim-f-mob-dot-fatigue", "sim-f-mob-dot-static",
    "sim-f-mob-cursor-line",
    "sim-f-kpi-catch", "sim-f-kpi-load", "sim-f-kpi-clean", "sim-f-kpi-skew",
    "sim-f-status-text", "sim-fatigue-reset-btn"
  ].forEach(id => reg(id, "SPAN", {}));

  const btns = [
    makeEl("", "BUTTON", { "data-preset": "static_unaudited", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "aggressive_flooded", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "utility_no_aba", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "cin_budgeted_aba", className: "is-active", "aria-pressed": "true" })
  ];
  const panel = makeEl("sim-panel-fatigue", "SECTION", {});
  panel.querySelectorAll = (sel) => sel === ".sim-preset-btn" ? btns : [];
  els["sim-panel-fatigue"] = panel;

  let replacedUrl = "";
  const ctx = {
    window: {
      location: { pathname: "/labs/simulations/", search: searchStr, hash: "" },
      history: { replaceState(_s, _t, url) { replacedUrl = url; ctx.window.location.search = url.includes("?") ? "?" + url.split("?")[1] : ""; } }
    },
    document: {
      readyState: "complete",
      getElementById(id) { return els[id] || null; },
      addEventListener() {}
    },
    Math, Number, String, Boolean, Array, Object, encodeURIComponent, decodeURIComponent
  };
  vm.runInNewContext(code, ctx);
  return { els, btns, getUrl: () => replacedUrl };
}

const sDefault = runScenario("");
const out = {
  defaultCatch: sDefault.els["sim-f-kpi-catch"].textContent,
  defaultLoad: sDefault.els["sim-f-kpi-load"].textContent,
  defaultClean: sDefault.els["sim-f-kpi-clean"].textContent,
  defaultSkew: sDefault.els["sim-f-kpi-skew"].textContent,
};

sDefault.btns[0].dispatch("click");
out.staticCatch = sDefault.els["sim-f-kpi-catch"].textContent;
out.staticLoad = sDefault.els["sim-f-kpi-load"].textContent;
out.staticClean = sDefault.els["sim-f-kpi-clean"].textContent;
out.staticSkew = sDefault.els["sim-f-kpi-skew"].textContent;
out.staticUrl = sDefault.getUrl();

sDefault.btns[1].dispatch("click");
out.floodCatch = sDefault.els["sim-f-kpi-catch"].textContent;
out.floodLoad = sDefault.els["sim-f-kpi-load"].textContent;
out.floodClean = sDefault.els["sim-f-kpi-clean"].textContent;
out.floodSkew = sDefault.els["sim-f-kpi-skew"].textContent;

sDefault.btns[2].dispatch("click");
out.utilCatch = sDefault.els["sim-f-kpi-catch"].textContent;
out.utilLoad = sDefault.els["sim-f-kpi-load"].textContent;
out.utilClean = sDefault.els["sim-f-kpi-clean"].textContent;
out.utilSkew = sDefault.els["sim-f-kpi-skew"].textContent;

sDefault.btns[0].dispatch("keydown", { key: "ArrowRight", preventDefault() {} });
out.arrowRightFocused = sDefault.btns[1].focused;

sDefault.els["sim-fatigue-reset-btn"].dispatch("click");
out.afterResetCatch = sDefault.els["sim-f-kpi-catch"].textContent;
out.afterResetUrl = sDefault.getUrl();

const sHydrated = runScenario("?fatigue_preset=aggressive_flooded");
out.hydratedCatch = sHydrated.els["sim-f-kpi-catch"].textContent;
out.hydratedPressed = sHydrated.btns[1].getAttribute("aria-pressed");

process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(SIM_JS)],
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout)
        self.assertEqual(res["defaultCatch"], "98.2% vs 49.2%")
        self.assertEqual(res["defaultLoad"], "23.7% (0.14 load)")
        self.assertEqual(res["defaultClean"], "37.5% clean")
        self.assertEqual(res["defaultSkew"], "0.0% (911 held)")

        self.assertEqual(res["staticCatch"], "49.2% vs 49.2%")
        self.assertEqual(res["staticLoad"], "68.6% (0.66 load)")
        self.assertEqual(res["staticClean"], "31.1% clean")
        self.assertEqual(res["staticSkew"], "3.3% (0 held)")
        self.assertIn("fatigue_preset=static_unaudited", res["staticUrl"])

        self.assertEqual(res["floodCatch"], "40.7% vs 49.2%")
        self.assertEqual(res["floodLoad"], "90.3% (0.81 load)")
        self.assertEqual(res["floodClean"], "22.4% clean")
        self.assertEqual(res["floodSkew"], "5.1% (0 held)")

        self.assertEqual(res["utilCatch"], "96.6% vs 49.2%")
        self.assertEqual(res["utilLoad"], "24.5% (0.22 load)")
        self.assertEqual(res["utilClean"], "35.9% clean")
        self.assertEqual(res["utilSkew"], "2.1% (0 held)")

        self.assertTrue(res["arrowRightFocused"])
        self.assertEqual(res["afterResetCatch"], "98.2% vs 49.2%")
        self.assertEqual(res["afterResetUrl"], "/labs/simulations/")
        self.assertEqual(res["hydratedCatch"], "40.7% vs 49.2%")
        self.assertEqual(res["hydratedPressed"], "true")

    def test_03_citations_prose_invariants_and_researcher_grounding(self) -> None:
        for url in REQUIRED_FATIGUE_URLS:
            self.assertIn(url, self.raw_html, f"Missing required source URL: {url}")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.raw_html, flags=re.S)
        self.assertTrue(asides)
        aside_text = html.unescape("\n".join(asides))
        self.assertIn("intervention_value_fatigue_guard_sim.py", aside_text)
        self.assertIn("Turan", aside_text)
        self.assertIn("Zhang et al.", aside_text)
        self.assertIn("Wang et al.", aside_text)

        contrast_re = re.compile(r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)", flags=re.I)
        self.assertIsNone(contrast_re.search(self.raw_html))

        body = re.sub(r"^---.*?---\s*", "", self.raw_html, flags=re.S)
        body = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.S)
        body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.S)
        body = re.sub(r"<(?:figure|style|script|form|nav)\b[^>]*>.*?</(?:figure|style|script|form|nav)>", " ", body, flags=re.S)
        sentences: list[str] = []
        for m in re.finditer(r"<(?:p|li)(\s+[^>]*)?>(.*?)</(?:p|li)>", body, flags=re.S):
            attrs = m.group(1) or ""
            if any(cls in attrs for cls in ("eyebrow", "label", "sim-field-hint")):
                continue
            inner = re.sub(r"<sup\b[^>]*>.*?</sup>", "", m.group(2), flags=re.S)
            txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
            for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', txt):
                if len(s.strip().split()) > 3:
                    sentences.append(s.strip())
        lengths = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(lengths), 20.0)
        self.assertLessEqual(max(lengths), 34)


if __name__ == "__main__":
    unittest.main()
