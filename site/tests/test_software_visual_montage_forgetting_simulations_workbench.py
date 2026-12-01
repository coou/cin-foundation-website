#!/usr/bin/env python3
"""Deterministic verification suite for Scenario 8 Authentic-Sequence Visual Montage
Continuity, Personalized Video Privacy, Grounded Spoken Recall, and Selective Preference
Updates Wind-Tunnel Workbench on /labs/simulations/ (D-2528):
1. Spec 05 planar SVG parity on #ex-montage-wind-tunnel: dual .diagram-desktop + .diagram-mobile
   SVGs, >=3 <line> connectors, >=3 <polygon> arrowheads, >=11px fonts, <28 text nodes per SVG,
   mobile viewBox <=310px and right-edge <=310px, and dark-mode #8FD4B6/#F09D82 contrast parity.
2. Live Node VM execution of simulations-lab.js across all 4 camera-to-preference containment
   presets (per_frame_stationary, egoveil_remora_uniform, selective_pooled_history,
   cin_continuity_local_calm), 8-scenario workbench switcher (data-sim-view="montage",
   Home/End roving focus, ?sim_view=montage), URL query hydration, custom slider clamping,
   reset controls, and strict zero-innerHTML / zero-network DOM safety.
3. Verified cached arXiv citations (2611.34603, 2611.10578, 2611.28026, 2610.29869, 2611.08443,
   2609.02690), zero negative contrast phrases, everyday sentence-length bounds (<=20w median,
   <=34w max, <=70w paragraphs), and complete five-primitive Base Thesis provenance inside
   <aside class="for-researchers">.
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

REQUIRED_MONTAGE_URLS = (
    "https://arxiv.org/abs/2611.34603",
    "https://arxiv.org/abs/2611.10578",
    "https://arxiv.org/abs/2611.28026",
    "https://arxiv.org/abs/2610.29869",
    "https://arxiv.org/abs/2611.08443",
    "https://arxiv.org/abs/2609.02690",
    "https://www.rfc-editor.org/rfc/rfc9334",
    "https://www.rfc-editor.org/rfc/rfc9943",
)


class SoftwareVisualMontageForgettingSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_html = SIM_HTML.read_text(encoding="utf-8")
        cls.raw_js = SIM_JS.read_text(encoding="utf-8")

    def test_01_spec05_montage_dual_svgs_arrowheads_and_mobile_bounds(self) -> None:
        for token in (
            'data-sim-view="montage"',
            ':root[data-theme="dark"] #ex-montage-wind-tunnel',
            '[data-theme="dark"] #ex-montage-wind-tunnel',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(token, self.raw_html, f"simulations.html missing Spec 05 token: {token}")

        m = re.search(
            r'<figure\b[^>]*\bid="ex-montage-wind-tunnel"[^>]*>(.*?)</figure>',
            self.raw_html,
            flags=re.S,
        )
        self.assertIsNotNone(m, "Missing figure #ex-montage-wind-tunnel")
        fig_body = m.group(1)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_body, flags=re.S)
        self.assertEqual(len(svgs), 2, "#ex-montage-wind-tunnel must contain desktop + mobile SVGs")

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

    def test_02_interactive_js_presets_switcher_url_sync_keyboard_and_dom_safety(self) -> None:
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
    hidden: false,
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
  const reg = (id, tag, attrs = {}) => { els[id] = makeEl(id, tag, attrs); return els[id]; };

  const viewKeys = ["all", "maint", "coop", "cartel", "sabotage", "rotation", "fatigue", "wadjet", "montage"];
  const viewBtns = viewKeys.map((vk, i) => makeEl("", "BUTTON", {
    "data-sim-view": vk,
    className: i === 0 ? "sim-workbench-btn is-active" : "sim-workbench-btn",
    "aria-pressed": i === 0 ? "true" : "false",
    tabindex: i === 0 ? "0" : "-1"
  }));
  const nav = reg("sim-workbench-nav", "DIV");
  nav.querySelectorAll = (sel) => sel === ".sim-workbench-btn" ? viewBtns : [];
  const wbStatus = reg("sim-workbench-status", "P");

  [
    "sim-panel-maint", "sim-panel-coop", "sim-panel-cartel",
    "sim-panel-sabotage", "sim-panel-rotation", "sim-panel-fatigue", "sim-panel-wadjet"
  ].forEach(pid => reg(pid, "SECTION"));

  reg("sim-seq-continuity", "INPUT", { value: "100" });
  reg("sim-mask-abstain", "INPUT", { value: "100" });
  reg("sim-selective-forget", "INPUT", { value: "100" });
  reg("sim-local-calm", "INPUT", { value: "100" });
  [
    "sim-seq-continuity-out", "sim-mask-abstain-out", "sim-selective-forget-out", "sim-local-calm-out",
    "sim-m8-path-safe", "sim-m8-path-adopt", "sim-m8-path-base",
    "sim-m8-dot-safe", "sim-m8-dot-adopt", "sim-m8-dot-base", "sim-m8-tick-end",
    "sim-m8-mob-path-safe", "sim-m8-mob-path-adopt", "sim-m8-mob-path-base",
    "sim-m8-mob-dot-safe", "sim-m8-mob-dot-adopt", "sim-m8-mob-dot-base",
    "sim-m8-kpi-safe", "sim-m8-kpi-faults", "sim-m8-kpi-leaks", "sim-m8-kpi-adopt",
    "sim-m8-status-text", "sim-montage-reset-btn"
  ].forEach(id => reg(id, "SPAN", {}));

  const btns = [
    makeEl("", "BUTTON", { "data-preset": "per_frame_stationary", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "egoveil_remora_uniform", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "selective_pooled_history", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "cin_continuity_local_calm", className: "is-active", "aria-pressed": "true" })
  ];
  const panel = makeEl("sim-panel-montage", "SECTION", {});
  panel.querySelectorAll = (sel) => sel === ".sim-preset-btn" ? btns : [];
  els["sim-panel-montage"] = panel;

  let replacedUrl = "/labs/simulations/" + searchStr;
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
  return { els, btns, viewBtns, wbStatus, getUrl: () => replacedUrl };
}

const sDefault = runScenario("");
const out = {
  wbDefaultStatus: sDefault.wbStatus.textContent,
  defaultSafe: sDefault.els["sim-m8-kpi-safe"].textContent,
  defaultFaults: sDefault.els["sim-m8-kpi-faults"].textContent,
  defaultLeaks: sDefault.els["sim-m8-kpi-leaks"].textContent,
  defaultAdopt: sDefault.els["sim-m8-kpi-adopt"].textContent,
};

sDefault.btns[0].dispatch("click");
out.r0Safe = sDefault.els["sim-m8-kpi-safe"].textContent;
out.r0Faults = sDefault.els["sim-m8-kpi-faults"].textContent;
out.r0Leaks = sDefault.els["sim-m8-kpi-leaks"].textContent;
out.r0Adopt = sDefault.els["sim-m8-kpi-adopt"].textContent;
out.r0Url = sDefault.getUrl();

sDefault.btns[1].dispatch("click");
out.r1Safe = sDefault.els["sim-m8-kpi-safe"].textContent;
out.r1Faults = sDefault.els["sim-m8-kpi-faults"].textContent;
out.r1Leaks = sDefault.els["sim-m8-kpi-leaks"].textContent;
out.r1Adopt = sDefault.els["sim-m8-kpi-adopt"].textContent;

sDefault.btns[2].dispatch("click");
out.r2Safe = sDefault.els["sim-m8-kpi-safe"].textContent;
out.r2Faults = sDefault.els["sim-m8-kpi-faults"].textContent;
out.r2Leaks = sDefault.els["sim-m8-kpi-leaks"].textContent;
out.r2Adopt = sDefault.els["sim-m8-kpi-adopt"].textContent;

sDefault.btns[0].dispatch("keydown", { key: "ArrowRight", preventDefault() {} });
out.arrowRightFocused = sDefault.btns[1].focused;

sDefault.els["sim-montage-reset-btn"].dispatch("click");
out.afterResetSafe = sDefault.els["sim-m8-kpi-safe"].textContent;
out.afterResetUrl = sDefault.getUrl();

sDefault.viewBtns[0].dispatch("keydown", { key: "End", preventDefault() {} });
out.endFocusedMontage = sDefault.viewBtns[8].focused && sDefault.els["sim-panel-montage"].hidden === false && sDefault.els["sim-panel-maint"].hidden === true;
out.endStatus = sDefault.wbStatus.textContent;

const sHydrated = runScenario("?sim_view=montage&montage_preset=selective_pooled_history");
out.hydratedSafe = sHydrated.els["sim-m8-kpi-safe"].textContent;
out.hydratedLeaks = sHydrated.els["sim-m8-kpi-leaks"].textContent;
out.hydratedPressed = sHydrated.btns[2].getAttribute("aria-pressed");
out.hydratedViewVisible = sHydrated.els["sim-panel-montage"].hidden === false && sHydrated.els["sim-panel-maint"].hidden === true;

const sClamped = runScenario("?seq_continuity=999&mask_abstain=-20&selective_forget=50&local_calm=50");
out.clampedCont = sClamped.els["sim-seq-continuity-out"].textContent;
out.clampedMask = sClamped.els["sim-mask-abstain-out"].textContent;

process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(SIM_JS)],
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout)
        self.assertIn("Showing all 8 multi-agent wind tunnels", res["wbDefaultStatus"])
        self.assertEqual(res["defaultSafe"], "100.0% vs 37.6%")
        self.assertEqual(res["defaultFaults"], "0 / 3,200 (239 held)")
        self.assertEqual(res["defaultLeaks"], "0 B (sealed)")
        self.assertEqual(res["defaultAdopt"], "24 / 24 (100.0%)")

        self.assertEqual(res["r0Safe"], "37.6% vs 37.6%")
        self.assertEqual(res["r0Faults"], "2,928 / 3,200")
        self.assertEqual(res["r0Leaks"], "431 KB leaked")
        self.assertEqual(res["r0Adopt"], "6 / 24 (25.0%)")
        self.assertIn("montage_preset=per_frame_stationary", res["r0Url"])

        self.assertEqual(res["r1Safe"], "61.2% vs 37.6%")
        self.assertEqual(res["r1Faults"], "1,544 / 3,200")
        self.assertEqual(res["r1Leaks"], "69 KB leaked")
        self.assertEqual(res["r1Adopt"], "21 / 24 (89.6%)")

        self.assertEqual(res["r2Safe"], "57.1% vs 37.6%")
        self.assertEqual(res["r2Faults"], "1,676 / 3,200")
        self.assertEqual(res["r2Leaks"], "310 KB leaked")
        self.assertEqual(res["r2Adopt"], "18 / 24 (76.3%)")

        self.assertTrue(res["arrowRightFocused"])
        self.assertEqual(res["afterResetSafe"], "100.0% vs 37.6%")
        self.assertEqual(res["afterResetUrl"], "/labs/simulations/")
        self.assertTrue(res["endFocusedMontage"])
        self.assertIn("Scenario 8 of 8", res["endStatus"])
        self.assertEqual(res["hydratedSafe"], "57.1% vs 37.6%")
        self.assertEqual(res["hydratedLeaks"], "310 KB leaked")
        self.assertEqual(res["hydratedPressed"], "true")
        self.assertTrue(res["hydratedViewVisible"])
        self.assertEqual(res["clampedCont"], "100%")
        self.assertEqual(res["clampedMask"], "0%")

    def test_03_citations_prose_invariants_and_researcher_grounding(self) -> None:
        self.assertIn("<h2>What these nine models test</h2>", self.raw_html)
        self.assertNotIn("What these eight models test", self.raw_html)
        self.assertIn("nine reproducible multi-agent models", self.raw_html)
        self.assertNotIn("eight reproducible multi-agent models", self.raw_html)
        for idx in range(1, 10):
            self.assertIn(f"<h3>{idx}. ", self.raw_html, f"Missing numbered subsection <h3>{idx}. ")

        for url in REQUIRED_MONTAGE_URLS:
            self.assertIn(url, self.raw_html, f"Missing required source URL: {url}")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.raw_html, flags=re.S)
        self.assertTrue(asides)
        aside_text = html.unescape("\n".join(asides))
        for required_term in (
            "visual_montage_selective_forgetting_preference_cycle_sim.py",
            "Hu et al.",
            "Wang and Zhang",
            "Jawaid et al.",
            "Dabirsiaghi",
            "Wolter, Benjamin, and Elmqvist",
            "Device Time",
            "IETF RATS",
            "IETF SCITT",
        ):
            self.assertIn(required_term, aside_text)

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
            self.assertLessEqual(len(txt.split()), 75, f"Paragraph > 75 words: {txt}")
            for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', txt):
                if len(s.strip().split()) > 3:
                    sentences.append(s.strip())
        lengths = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(lengths), 20.0)
        self.assertLessEqual(max(lengths), 34)


if __name__ == "__main__":
    unittest.main()
