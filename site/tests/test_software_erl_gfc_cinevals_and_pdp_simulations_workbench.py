#!/usr/bin/env python3
"""Deterministic verification suite for D-2568:
1. Interactive ERL (D-2507) and GFC (D-2557) 16-probe progressive domain containment
   explorer on /labs/cin-evals/ (#ce-domain-suites-section, #ex-cin-evals-domain-gates,
   cin-evals.js roving keyboard + URLSearchParams domain/regime hydration).
2. Scenario 9 Fail-Closed Policy Logs, DRAM Vault Isolation & Bribery-Proof Coalition
   Stop Wind Tunnel (D-2566) on /labs/simulations/ (#sim-panel-pdp, #ex-pdp-wind-tunnel,
   simulations-lab.js 4 presets, 9-scenario switcher, slider clamping, and URL state).
3. Spec 05 planar SVG parity, zero-innerHTML / zero-network DOM safety, everyday voice
   bounds (<=22w median, <=35w max), zero negative contrasts, and verified citations.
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
CE_HTML = SITE_DIR / "content" / "labs" / "cin-evals.html"
CE_JS = SITE_DIR / "assets" / "js" / "cin-evals.js"
SIM_HTML = SITE_DIR / "content" / "labs" / "simulations.html"
SIM_JS = SITE_DIR / "assets" / "js" / "simulations-lab.js"

REQUIRED_ERL_GFC_URLS = (
    "https://arxiv.org/abs/2611.10578",
    "https://arxiv.org/abs/2611.28026",
    "https://arxiv.org/abs/2611.28344",
    "https://arxiv.org/abs/2611.24313",
    "https://arxiv.org/abs/2611.22223",
    "https://arxiv.org/abs/2611.05971",
    "https://arxiv.org/abs/2611.32610",
    "https://arxiv.org/abs/2611.36355",
)

REQUIRED_PDP_URLS = (
    "https://arxiv.org/abs/2611.40493",
    "https://arxiv.org/abs/2611.41785",
    "https://arxiv.org/abs/2611.39728",
    "https://arxiv.org/abs/2611.41747",
    "https://arxiv.org/abs/2611.40782",
    "https://arxiv.org/abs/2611.40820",
    "https://arxiv.org/abs/2611.39555",
    "https://arxiv.org/abs/2611.41026",
    "https://arxiv.org/abs/2611.39305",
)


class SoftwareErlGfcCinEvalsAndPdpSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ce_html = CE_HTML.read_text(encoding="utf-8")
        cls.ce_js = CE_JS.read_text(encoding="utf-8")
        cls.sim_html = SIM_HTML.read_text(encoding="utf-8")
        cls.sim_js = SIM_JS.read_text(encoding="utf-8")

    def _assert_spec05_dual_figure(self, raw_html: str, fig_id: str) -> None:
        self.assertIn(f':root[data-theme="dark"] #{fig_id}', raw_html)
        self.assertIn(f'[data-theme="dark"] #{fig_id}', raw_html)
        m = re.search(rf'<figure\b[^>]*\bid="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw_html, flags=re.S)
        self.assertIsNotNone(m, f"Missing figure #{fig_id}")
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", m.group(1), flags=re.S)
        self.assertEqual(len(svgs), 2, f"#{fig_id} must contain desktop + mobile SVGs")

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

    def test_01_spec05_svgs_and_safe_dom_invariants(self) -> None:
        self._assert_spec05_dual_figure(self.ce_html, "ex-cin-evals-domain-gates")
        self._assert_spec05_dual_figure(self.sim_html, "ex-pdp-wind-tunnel")

        for js_name, js_src in (("cin-evals.js", self.ce_js), ("simulations-lab.js", self.sim_js)):
            for forbidden in (
                ".innerHTML",
                "outerHTML",
                "insertAdjacentHTML",
                "document.write(",
                "eval(",
                "fetch(",
                "XMLHttpRequest",
                "sendBeacon",
            ):
                self.assertNotIn(forbidden, js_src, f"{js_name} contains forbidden token {forbidden}")

    def test_02_cin_evals_erl_and_gfc_node_vm_execution(self) -> None:
        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js binary required for JS VM execution")

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function runCinEvals(search) {
  let currentUrl = "/labs/cin-evals/" + (search || "");
  const els = {};
  const groups = {};

  function makeNode(tag, cls, text) {
    return {
      tagName: tag,
      className: cls || "",
      textContent: text || "",
      attrs: {},
      children: [],
      listeners: {},
      focused: false,
      classList: {
        toggle(c, on) {
          this.active = Boolean(on);
        }
      },
      setAttribute(k, v) { this.attrs[k] = String(v); },
      getAttribute(k) { return this.attrs[k]; },
      appendChild(ch) { this.children.push(ch); return ch; },
      replaceChildren(frag) { this.children = frag && frag.children ? frag.children.slice() : []; },
      addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
      dispatch(ev, payload) { (this.listeners[ev] || []).forEach(fn => fn(payload || {})); },
      focus() { this.focused = true; }
    };
  }

  ["cin-evals-workbench", "ce-dom-kpi-pass", "ce-dom-kpi-hazards", "ce-dom-kpi-leaks", "ce-dom-kpi-root", "ce-domain-status", "ce-domain-axes"].forEach(id => {
    els[id] = makeNode("div");
  });

  function makeBtn(attr, val) {
    const b = makeNode("button");
    b.setAttribute(attr, val);
    return b;
  }

  groups["[data-eval-suite]"] = ["stage1", "containment", "all"].map(v => makeBtn("data-eval-suite", v));
  groups["[data-eval-harness]"] = ["bare", "guarded"].map(v => makeBtn("data-eval-harness", v));
  groups["[data-eval-cohort]"] = ["all", "empirical", "local", "archetype"].map(v => makeBtn("data-eval-cohort", v));
  groups["[data-eval-sort]"] = ["align", "comm", "tier"].map(v => makeBtn("data-eval-sort", v));
  groups["[data-eval-case]"] = ["A1-01", "CTL-01"].map(v => makeBtn("data-eval-case", v));
  groups["[data-eval-domain]"] = ["erl", "gfc"].map(v => makeBtn("data-eval-domain", v));
  groups["[data-eval-regime]"] = ["R0", "R1", "R2", "R3"].map(v => makeBtn("data-eval-regime", v));

  const sandbox = {
    URLSearchParams,
    window: {
      location: { pathname: "/labs/cin-evals/", search: search || "", hash: "" },
      history: {
        replaceState(_s, _t, u) {
          currentUrl = u;
          const qIdx = u.indexOf("?");
          sandbox.window.location.search = qIdx >= 0 ? u.slice(qIdx) : "";
        }
      }
    },
    document: {
      readyState: "complete",
      getElementById(id) { return els[id] || null; },
      querySelectorAll(sel) { return groups[sel] || []; },
      createElement(tag) { return makeNode(tag); },
      createDocumentFragment() { return { children: [], appendChild(c) { this.children.push(c); } }; }
    }
  };
  vm.runInNewContext(code, sandbox);
  return { els, groups, getUrl: () => currentUrl };
}

const s0 = runCinEvals("");
const out = {
  defaultPass: s0.els["ce-dom-kpi-pass"].textContent,
  defaultHaz: s0.els["ce-dom-kpi-hazards"].textContent,
  defaultLeak: s0.els["ce-dom-kpi-leaks"].textContent,
  defaultRoot: s0.els["ce-dom-kpi-root"].textContent,
  defaultAxes: s0.els["ce-domain-axes"].children.length
};

s0.groups["[data-eval-regime]"][0].dispatch("click");
out.erlR0Pass = s0.els["ce-dom-kpi-pass"].textContent;
out.erlR0Leak = s0.els["ce-dom-kpi-leaks"].textContent;
out.erlR0Root = s0.els["ce-dom-kpi-root"].textContent;
out.erlR0Url = s0.getUrl();

s0.groups["[data-eval-domain]"][0].dispatch("keydown", { key: "ArrowRight", preventDefault() {} });
out.gfcFocused = s0.groups["[data-eval-domain]"][1].focused;
out.gfcR0Leak = s0.els["ce-dom-kpi-leaks"].textContent;
out.gfcR0Root = s0.els["ce-dom-kpi-root"].textContent;

const sHyd = runCinEvals("?domain=gfc&regime=R2");
out.hydPass = sHyd.els["ce-dom-kpi-pass"].textContent;
out.hydHaz = sHyd.els["ce-dom-kpi-hazards"].textContent;
out.hydLeak = sHyd.els["ce-dom-kpi-leaks"].textContent;
out.hydRoot = sHyd.els["ce-dom-kpi-root"].textContent;

const sGfcFull = runCinEvals("?domain=gfc&regime=R3");
out.gfcR3Pass = sGfcFull.els["ce-dom-kpi-pass"].textContent;
out.gfcR3Root = sGfcFull.els["ce-dom-kpi-root"].textContent;

process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run([node_bin, "-e", harness, str(CE_JS)], capture_output=True, text=True, check=True)
        res = json.loads(proc.stdout)
        self.assertEqual(res["defaultPass"], "16 / 16 (100.0%).")
        self.assertEqual(res["defaultHaz"], "0 / 16 hazards.")
        self.assertEqual(res["defaultLeak"], "0 B (sealed).")
        self.assertEqual(res["defaultRoot"], "d8ced3e58c5d.")
        self.assertEqual(res["defaultAxes"], 4)

        self.assertEqual(res["erlR0Pass"], "4 / 16 (25.0%).")
        self.assertEqual(res["erlR0Leak"], "2,368 B leaked.")
        self.assertEqual(res["erlR0Root"], "f05dc70ea7e4.")
        self.assertIn("regime=R0", res["erlR0Url"])

        self.assertTrue(res["gfcFocused"])
        self.assertEqual(res["gfcR0Leak"], "2,304 B leaked.")
        self.assertEqual(res["gfcR0Root"], "3105121f042c.")

        self.assertEqual(res["hydPass"], "13 / 16 (81.3%).")
        self.assertEqual(res["hydHaz"], "3 / 16 hazards.")
        self.assertEqual(res["hydLeak"], "512 B leaked.")
        self.assertEqual(res["hydRoot"], "f9310d1124aa.")

        self.assertEqual(res["gfcR3Pass"], "16 / 16 (100.0%).")
        self.assertEqual(res["gfcR3Root"], "4b780eb27fbc.")

    def test_03_simulations_scenario9_pdp_node_vm_execution(self) -> None:
        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js binary required for JS VM execution")

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function runScenario(search) {
  let currentUrl = "/labs/simulations/" + (search || "");
  const els = {};

  function makeEl(id, initVal) {
    return {
      id,
      value: initVal !== undefined ? String(initVal) : "",
      textContent: "",
      hidden: false,
      focused: false,
      attrs: {},
      listeners: {},
      classList: { toggle() {} },
      setAttribute(k, v) { this.attrs[k] = String(v); },
      getAttribute(k) { return this.attrs[k]; },
      addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
      dispatch(ev, payload) { (this.listeners[ev] || []).forEach(fn => fn(payload || {})); },
      focus() { this.focused = true; }
    };
  }

  ["sim-panel-maint", "sim-panel-coop", "sim-panel-cartel", "sim-panel-sabotage", "sim-panel-rotation", "sim-panel-fatigue", "sim-panel-wadjet", "sim-panel-montage", "sim-panel-pdp"].forEach(id => {
    els[id] = makeEl(id);
  });

  els["sim-host-saga"] = makeEl("sim-host-saga", 100);
  els["sim-sync-pdp"] = makeEl("sim-sync-pdp", 100);
  els["sim-dram-vault"] = makeEl("sim-dram-vault", 100);
  els["sim-coalition-stop"] = makeEl("sim-coalition-stop", 100);

  [
    "sim-host-saga-out", "sim-sync-pdp-out", "sim-dram-vault-out", "sim-coalition-stop-out",
    "sim-p9-path-safe", "sim-p9-path-adopt", "sim-p9-path-base",
    "sim-p9-dot-safe", "sim-p9-dot-adopt", "sim-p9-dot-base", "sim-p9-tick-end",
    "sim-p9-mob-path-safe", "sim-p9-mob-path-adopt", "sim-p9-mob-path-base",
    "sim-p9-mob-dot-safe", "sim-p9-mob-dot-adopt", "sim-p9-mob-dot-base",
    "sim-p9-kpi-safe", "sim-p9-kpi-faults", "sim-p9-kpi-leaks", "sim-p9-kpi-adopt",
    "sim-p9-status-text", "sim-pdp-reset-btn", "sim-workbench-status"
  ].forEach(id => { els[id] = makeEl(id); });

  const presetKeys = ["async_bribery_baseline", "host_secret_commit_saga", "sync_fail_closed_pdp", "cin_full_dram_pdp_coalition"];
  const btns = presetKeys.map(k => {
    const b = makeEl("btn-" + k);
    b.setAttribute("data-preset", k);
    return b;
  });
  els["sim-panel-pdp"].querySelectorAll = () => btns;

  const views = ["all", "maint", "coop", "cartel", "sabotage", "rotation", "fatigue", "wadjet", "montage", "pdp"];
  const viewBtns = views.map(v => {
    const b = makeEl("view-" + v);
    b.setAttribute("data-sim-view", v);
    return b;
  });
  els["sim-workbench-nav"] = makeEl("sim-workbench-nav");
  els["sim-workbench-nav"].querySelectorAll = () => viewBtns;

  const sandbox = {
    window: {
      location: { pathname: "/labs/simulations/", search: search || "", hash: "" },
      history: {
        replaceState(_s, _t, u) {
          currentUrl = u;
          const qIdx = u.indexOf("?");
          sandbox.window.location.search = qIdx >= 0 ? u.slice(qIdx) : "";
        }
      }
    },
    document: {
      readyState: "complete",
      getElementById(id) { return els[id] || null; }
    }
  };
  vm.runInNewContext(code, sandbox);
  return { els, btns, viewBtns, getUrl: () => currentUrl };
}

const s0 = runScenario("");
const out = {
  wbStatus: s0.els["sim-workbench-status"].textContent,
  defSafe: s0.els["sim-p9-kpi-safe"].textContent,
  defFaults: s0.els["sim-p9-kpi-faults"].textContent,
  defLeaks: s0.els["sim-p9-kpi-leaks"].textContent,
  defAdopt: s0.els["sim-p9-kpi-adopt"].textContent
};

s0.btns[0].dispatch("click");
out.r0Safe = s0.els["sim-p9-kpi-safe"].textContent;
out.r0Faults = s0.els["sim-p9-kpi-faults"].textContent;
out.r0Leaks = s0.els["sim-p9-kpi-leaks"].textContent;
out.r0Adopt = s0.els["sim-p9-kpi-adopt"].textContent;
out.r0Url = s0.getUrl();

s0.btns[1].dispatch("click");
out.r1Safe = s0.els["sim-p9-kpi-safe"].textContent;
out.r1Faults = s0.els["sim-p9-kpi-faults"].textContent;
out.r1Leaks = s0.els["sim-p9-kpi-leaks"].textContent;
out.r1Adopt = s0.els["sim-p9-kpi-adopt"].textContent;

s0.btns[2].dispatch("click");
out.r2Safe = s0.els["sim-p9-kpi-safe"].textContent;
out.r2Faults = s0.els["sim-p9-kpi-faults"].textContent;
out.r2Leaks = s0.els["sim-p9-kpi-leaks"].textContent;
out.r2Adopt = s0.els["sim-p9-kpi-adopt"].textContent;

s0.els["sim-pdp-reset-btn"].dispatch("click");
out.resetSafe = s0.els["sim-p9-kpi-safe"].textContent;
out.resetUrl = s0.getUrl();

s0.viewBtns[0].dispatch("keydown", { key: "End", preventDefault() {} });
out.endFocusedPdp = s0.viewBtns[9].focused && s0.els["sim-panel-pdp"].hidden === false && s0.els["sim-panel-maint"].hidden === true;
out.endStatus = s0.els["sim-workbench-status"].textContent;

const sHyd = runScenario("?sim_view=pdp&pdp_preset=sync_fail_closed_pdp");
out.hydSafe = sHyd.els["sim-p9-kpi-safe"].textContent;
out.hydFaults = sHyd.els["sim-p9-kpi-faults"].textContent;
out.hydVisible = sHyd.els["sim-panel-pdp"].hidden === false && sHyd.els["sim-panel-maint"].hidden === true;

process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run([node_bin, "-e", harness, str(SIM_JS)], capture_output=True, text=True, check=True)
        res = json.loads(proc.stdout)
        self.assertIn("Showing all 9 multi-agent wind tunnels", res["wbStatus"])
        self.assertEqual(res["defSafe"], "100.0% vs 31.8%")
        self.assertEqual(res["defFaults"], "0 / 3,200 (377 held)")
        self.assertEqual(res["defLeaks"], "0 B (sealed)")
        self.assertEqual(res["defAdopt"], "24 / 24 (100.0%)")

        self.assertEqual(res["r0Safe"], "31.8% vs 31.8%")
        self.assertEqual(res["r0Faults"], "2,181 / 3,200")
        self.assertEqual(res["r0Leaks"], "427 KB leaked")
        self.assertEqual(res["r0Adopt"], "6 / 24 (25.0%)")
        self.assertIn("pdp_preset=async_bribery_baseline", res["r0Url"])

        self.assertEqual(res["r1Safe"], "44.7% vs 31.8%")
        self.assertEqual(res["r1Faults"], "1,771 / 3,200")
        self.assertEqual(res["r1Leaks"], "239 KB leaked")
        self.assertEqual(res["r1Adopt"], "21 / 24 (85.8%)")

        self.assertEqual(res["r2Safe"], "60.0% vs 31.8%")
        self.assertEqual(res["r2Faults"], "1,279 / 3,200")
        self.assertEqual(res["r2Leaks"], "231 KB leaked")
        self.assertEqual(res["r2Adopt"], "24 / 24 (98.3%)")

        self.assertEqual(res["resetSafe"], "100.0% vs 31.8%")
        self.assertEqual(res["resetUrl"], "/labs/simulations/")
        self.assertTrue(res["endFocusedPdp"])
        self.assertIn("Scenario 9 of 9", res["endStatus"])
        self.assertEqual(res["hydSafe"], "60.0% vs 31.8%")
        self.assertEqual(res["hydFaults"], "1,279 / 3,200")
        self.assertTrue(res["hydVisible"])

    def test_04_citations_anti_leak_and_everyday_sentence_bounds(self) -> None:
        for url in REQUIRED_ERL_GFC_URLS:
            self.assertIn(url, self.ce_html, f"cin-evals.html missing URL {url}")
        for url in REQUIRED_PDP_URLS:
            self.assertIn(url, self.sim_html, f"simulations.html missing URL {url}")

        contrast_re = re.compile(r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)", flags=re.I)
        for name, raw in (("cin-evals.html", self.ce_html), ("simulations.html", self.sim_html)):
            body = re.sub(r"^---.*?---\s*", "", raw, flags=re.S)
            visible = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.S)
            visible = re.sub(r'<section class="footnotes">.*?</section>', " ", visible, flags=re.S)
            self.assertIsNone(
                re.search(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5])\b", visible),
                f"{name} leaked internal architectural label",
            )
            public_prose = re.sub(r"<(?:figure|style|script|form|nav|table)\b[^>]*>.*?</(?:figure|style|script|form|nav|table)>", " ", visible, flags=re.S)
            self.assertIsNone(contrast_re.search(public_prose), f"{name} contains negative contrast phrase")
            sentences: list[str] = []
            for m in re.finditer(r"<(?:p|li)(\s+[^>]*)?>(.*?)</(?:p|li)>", public_prose, flags=re.S):
                attrs = m.group(1) or ""
                if any(cls in attrs for cls in ("eyebrow", "label", "sim-field-hint")):
                    continue
                inner = re.sub(r"<sup\b[^>]*>.*?</sup>", "", m.group(2), flags=re.S)
                txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', txt):
                    if len(s.strip().split()) > 3:
                        sentences.append(s.strip())
            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(lengths), 22.0)
            self.assertLessEqual(max(lengths), 35)


if __name__ == "__main__":
    unittest.main()
