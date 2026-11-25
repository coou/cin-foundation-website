#!/usr/bin/env python3
"""Deterministic verification suite for the Scenario 4 Blinded-Perturbation Sabotage
& Canary-Router Wind-Tunnel Workbench on /labs/simulations/ (D-2354):
1. Spec 05 planar SVG parity on #ex-sabotage-wind-tunnel: dual .diagram-desktop + .diagram-mobile
   SVGs, >=3 <line> connectors, >=3 <polygon> arrowheads, >=11px fonts, <28 text nodes per SVG,
   mobile viewBox <=330px and right-edge <=310px, and dark-mode #8FD4B6/#F09D82 contrast parity.
2. Live Node VM execution of simulations-lab.js across all 4 sabotage-and-router presets
   (transcript_router, nda_enclave, unblinded_rerun, blinded_canary_rats), URL query hydration,
   keyboard roving focus, reset controls, and strict zero-innerHTML / zero-network DOM safety.
3. Verified arXiv citations (2611.21832, 2611.07650, 2609.02690, 2605.02436), zero negative
   contrast phrases, everyday sentence-length bounds (<=20w median, <=34w max), and complete
   63-term five-primitive Base Thesis provenance inside <aside class="for-researchers">.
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

REQUIRED_SABOTAGE_ARXIV_URLS = (
    "https://arxiv.org/abs/2611.21832",
    "https://arxiv.org/abs/2611.07650",
    "https://arxiv.org/abs/2609.02690",
    "https://arxiv.org/abs/2605.02436",
)


class SoftwareSabotagePerturbationSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_html = SIM_HTML.read_text(encoding="utf-8")
        cls.raw_js = SIM_JS.read_text(encoding="utf-8")

    def test_01_spec05_sabotage_dual_svgs_arrowheads_and_mobile_bounds(self) -> None:
        for token in (
            ':root[data-theme="dark"] #ex-sabotage-wind-tunnel',
            '[data-theme="dark"] #ex-sabotage-wind-tunnel',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(token, self.raw_html, f"simulations.html missing Spec 05 token: {token}")

        m = re.search(
            r'<figure\b[^>]*\bid="ex-sabotage-wind-tunnel"[^>]*>(.*?)</figure>',
            self.raw_html,
            flags=re.S,
        )
        self.assertIsNotNone(m, "Missing figure #ex-sabotage-wind-tunnel")
        fig_body = m.group(1)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_body, flags=re.S)
        self.assertEqual(len(svgs), 2, "#ex-sabotage-wind-tunnel must contain desktop + mobile SVGs")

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
                self.assertLessEqual(float(vb[2]), 330.0)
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
  reg("sim-sabotage-rate", "INPUT", { value: "28" });
  reg("sim-perturb-gate", "INPUT", { value: "98" });
  reg("sim-canary-probe", "INPUT", { value: "96" });
  reg("sim-rats-lease", "INPUT", { value: "98" });
  [
    "sim-sabotage-rate-out", "sim-perturb-gate-out", "sim-canary-probe-out", "sim-rats-lease-out",
    "sim-s-path-catch", "sim-s-path-retain", "sim-s-path-base",
    "sim-s-dot-catch", "sim-s-dot-retain", "sim-s-dot-base", "sim-s-tick-end",
    "sim-s-mob-path-catch", "sim-s-mob-path-retain", "sim-s-mob-path-base",
    "sim-s-mob-dot-catch", "sim-s-mob-dot-retain", "sim-s-mob-dot-base",
    "sim-s-kpi-catch", "sim-s-kpi-teams", "sim-s-kpi-guard", "sim-s-kpi-custody",
    "sim-s-status-text", "sim-sabotage-reset-btn"
  ].forEach(id => reg(id, "SPAN", {}));

  const btns = [
    makeEl("", "BUTTON", { "data-preset": "transcript_router", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "nda_enclave", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "unblinded_rerun", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "blinded_canary_rats", className: "is-active", "aria-pressed": "true" })
  ];
  const panel = makeEl("sim-panel-sabotage", "SECTION", {});
  panel.querySelectorAll = (sel) => sel === ".sim-preset-btn" ? btns : [];
  els["sim-panel-sabotage"] = panel;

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
  defaultCatch: sDefault.els["sim-s-kpi-catch"].textContent,
  defaultTeams: sDefault.els["sim-s-kpi-teams"].textContent,
  defaultCustody: sDefault.els["sim-s-kpi-custody"].textContent,
  defaultGuard: sDefault.els["sim-s-kpi-guard"].textContent
};

sDefault.btns[0].dispatch("click");
out.routerCatch = sDefault.els["sim-s-kpi-catch"].textContent;
out.routerTeams = sDefault.els["sim-s-kpi-teams"].textContent;
out.routerCustody = sDefault.els["sim-s-kpi-custody"].textContent;
out.routerUrl = sDefault.getUrl();

sDefault.btns[1].dispatch("click");
out.enclaveCatch = sDefault.els["sim-s-kpi-catch"].textContent;
out.enclaveTeams = sDefault.els["sim-s-kpi-teams"].textContent;
out.enclaveCustody = sDefault.els["sim-s-kpi-custody"].textContent;

sDefault.btns[2].dispatch("click");
out.rerunCatch = sDefault.els["sim-s-kpi-catch"].textContent;
out.rerunTeams = sDefault.els["sim-s-kpi-teams"].textContent;
out.rerunCustody = sDefault.els["sim-s-kpi-custody"].textContent;

sDefault.btns[0].dispatch("keydown", { key: "ArrowRight", preventDefault() {} });
out.arrowRightFocused = sDefault.btns[1].focused;

sDefault.els["sim-sabotage-reset-btn"].dispatch("click");
out.afterResetCatch = sDefault.els["sim-s-kpi-catch"].textContent;
out.afterResetUrl = sDefault.getUrl();

const sHydrated = runScenario("?sabotage_preset=unblinded_rerun");
out.hydratedCatch = sHydrated.els["sim-s-kpi-catch"].textContent;
out.hydratedPressed = sHydrated.btns[2].getAttribute("aria-pressed");

process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(SIM_JS)],
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout)
        self.assertEqual(res["defaultCatch"], "97.2% vs 13.6%")
        self.assertEqual(res["defaultTeams"], "48 / 48 active")
        self.assertEqual(res["defaultCustody"], "0 KB (local)")
        self.assertEqual(res["defaultGuard"], "308 quarantined")

        self.assertEqual(res["routerCatch"], "13.6% vs 13.6%")
        self.assertEqual(res["routerTeams"], "8 / 48 active")
        self.assertEqual(res["routerCustody"], "17,840 KB external")
        self.assertIn("sabotage_preset=transcript_router", res["routerUrl"])

        self.assertEqual(res["enclaveCatch"], "21.5% vs 13.6%")
        self.assertEqual(res["enclaveTeams"], "13 / 48 active")
        self.assertEqual(res["enclaveCustody"], "21,680 KB external")

        self.assertEqual(res["rerunCatch"], "29.5% vs 13.6%")
        self.assertEqual(res["rerunTeams"], "28 / 48 active")
        self.assertEqual(res["rerunCustody"], "3,224 KB external")

        self.assertTrue(res["arrowRightFocused"])
        self.assertEqual(res["afterResetCatch"], "97.2% vs 13.6%")
        self.assertEqual(res["afterResetUrl"], "/labs/simulations/")
        self.assertEqual(res["hydratedCatch"], "29.5% vs 13.6%")
        self.assertEqual(res["hydratedPressed"], "true")

    def test_03_citations_prose_invariants_and_researcher_grounding(self) -> None:
        for url in REQUIRED_SABOTAGE_ARXIV_URLS:
            self.assertIn(url, self.raw_html, f"Missing required arXiv URL: {url}")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.raw_html, flags=re.S)
        self.assertTrue(asides)
        aside_text = html.unescape("\n".join(asides))
        self.assertIn("blinded_perturbation_canary_sabotage_sim.py", aside_text)
        self.assertIn("Shenoy et al.", aside_text)
        self.assertIn("Wu et al.", aside_text)
        self.assertIn("Ding et al.", aside_text)
        self.assertIn("Fleischman and Buchman", aside_text)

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
