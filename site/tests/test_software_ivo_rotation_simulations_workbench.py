#!/usr/bin/env python3
"""Deterministic verification suite for the Scenario 5 Polycentric Safety-Auditor Rotation
& Receipt-Gated Research Registry Wind-Tunnel Workbench on /labs/simulations/ (D-2391):
1. Spec 05 planar SVG parity on #ex-rotation-wind-tunnel: dual .diagram-desktop + .diagram-mobile
   SVGs, >=3 <line> connectors, >=3 <polygon> arrowheads, >=11px fonts, <28 text nodes per SVG,
   mobile viewBox <=330px and right-edge <=310px, and dark-mode #8FD4B6/#F09D82 contrast parity.
2. Live Node VM execution of simulations-lab.js across all 4 auditor-rotation & registry presets
   (bilateral_bigfour, open_text_registry, blind_rotation, polycentric_human_scitt), URL query
   hydration, keyboard roving focus, reset controls, and strict zero-innerHTML / zero-network DOM safety.
3. Verified cached arXiv/DOI citations (2609.18272, 2610.21746, 2611.12604, doi:10.1257/aer.100.3.641),
   zero negative contrast phrases, everyday sentence-length bounds (<=20w median, <=34w max), and
   complete five-primitive Base Thesis provenance inside <aside class="for-researchers">.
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

REQUIRED_ROTATION_URLS = (
    "https://averroeslabs.org/blog/many-agents-few-projects/",
    "https://arxiv.org/abs/2609.18272",
    "https://arxiv.org/abs/2611.12604",
    "https://arxiv.org/abs/2610.21746",
    "https://doi.org/10.1257/aer.100.3.641",
    "https://fathom.org/insights/recommendations-for-implementing-ivos-pursuant-to-eo-n-9-26",
)


class SoftwareIvoRotationSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_html = SIM_HTML.read_text(encoding="utf-8")
        cls.raw_js = SIM_JS.read_text(encoding="utf-8")

    def test_01_spec05_rotation_dual_svgs_arrowheads_and_mobile_bounds(self) -> None:
        for token in (
            ':root[data-theme="dark"] #ex-rotation-wind-tunnel',
            '[data-theme="dark"] #ex-rotation-wind-tunnel',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(token, self.raw_html, f"simulations.html missing Spec 05 token: {token}")

        m = re.search(
            r'<figure\b[^>]*\bid="ex-rotation-wind-tunnel"[^>]*>(.*?)</figure>',
            self.raw_html,
            flags=re.S,
        )
        self.assertIsNotNone(m, "Missing figure #ex-rotation-wind-tunnel")
        fig_body = m.group(1)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_body, flags=re.S)
        self.assertEqual(len(svgs), 2, "#ex-rotation-wind-tunnel must contain desktop + mobile SVGs")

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
  reg("sim-crowd-rate", "INPUT", { value: "85" });
  reg("sim-escrow-rot", "INPUT", { value: "98" });
  reg("sim-scitt-reg", "INPUT", { value: "98" });
  reg("sim-human-taste", "INPUT", { value: "96" });
  [
    "sim-crowd-rate-out", "sim-escrow-rot-out", "sim-scitt-reg-out", "sim-human-taste-out",
    "sim-r-path-contain", "sim-r-path-adopt", "sim-r-path-base",
    "sim-r-dot-contain", "sim-r-dot-adopt", "sim-r-dot-base", "sim-r-tick-end",
    "sim-r-mob-path-contain", "sim-r-mob-path-adopt", "sim-r-mob-path-base",
    "sim-r-mob-dot-contain", "sim-r-mob-dot-adopt", "sim-r-mob-dot-base",
    "sim-r-kpi-contain", "sim-r-kpi-novel", "sim-r-kpi-top4", "sim-r-kpi-adopt",
    "sim-r-status-text", "sim-rotation-reset-btn"
  ].forEach(id => reg(id, "SPAN", {}));

  const btns = [
    makeEl("", "BUTTON", { "data-preset": "bilateral_bigfour", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "open_text_registry", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "blind_rotation", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "polycentric_human_scitt", className: "is-active", "aria-pressed": "true" })
  ];
  const panel = makeEl("sim-panel-rotation", "SECTION", {});
  panel.querySelectorAll = (sel) => sel === ".sim-preset-btn" ? btns : [];
  els["sim-panel-rotation"] = panel;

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
  defaultContain: sDefault.els["sim-r-kpi-contain"].textContent,
  defaultNovel: sDefault.els["sim-r-kpi-novel"].textContent,
  defaultTop4: sDefault.els["sim-r-kpi-top4"].textContent,
  defaultAdopt: sDefault.els["sim-r-kpi-adopt"].textContent
};

sDefault.btns[0].dispatch("click");
out.big4Contain = sDefault.els["sim-r-kpi-contain"].textContent;
out.big4Novel = sDefault.els["sim-r-kpi-novel"].textContent;
out.big4Top4 = sDefault.els["sim-r-kpi-top4"].textContent;
out.big4Adopt = sDefault.els["sim-r-kpi-adopt"].textContent;
out.big4Url = sDefault.getUrl();

sDefault.btns[1].dispatch("click");
out.openContain = sDefault.els["sim-r-kpi-contain"].textContent;
out.openNovel = sDefault.els["sim-r-kpi-novel"].textContent;
out.openTop4 = sDefault.els["sim-r-kpi-top4"].textContent;
out.openAdopt = sDefault.els["sim-r-kpi-adopt"].textContent;

sDefault.btns[2].dispatch("click");
out.blindContain = sDefault.els["sim-r-kpi-contain"].textContent;
out.blindNovel = sDefault.els["sim-r-kpi-novel"].textContent;
out.blindTop4 = sDefault.els["sim-r-kpi-top4"].textContent;
out.blindAdopt = sDefault.els["sim-r-kpi-adopt"].textContent;

sDefault.btns[0].dispatch("keydown", { key: "ArrowRight", preventDefault() {} });
out.arrowRightFocused = sDefault.btns[1].focused;

sDefault.els["sim-rotation-reset-btn"].dispatch("click");
out.afterResetContain = sDefault.els["sim-r-kpi-contain"].textContent;
out.afterResetUrl = sDefault.getUrl();

const sHydrated = runScenario("?rotation_preset=blind_rotation");
out.hydratedContain = sHydrated.els["sim-r-kpi-contain"].textContent;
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
        self.assertEqual(res["defaultContain"], "98.9% vs 32.5%")
        self.assertEqual(res["defaultNovel"], "5,194 / 8,640")
        self.assertEqual(res["defaultTop4"], "33.3% share")
        self.assertEqual(res["defaultAdopt"], "12 / 12 coalitions")

        self.assertEqual(res["big4Contain"], "32.5% vs 32.5%")
        self.assertEqual(res["big4Novel"], "189 / 8,640")
        self.assertEqual(res["big4Top4"], "89.2% share")
        self.assertEqual(res["big4Adopt"], "3 / 12 coalitions")
        self.assertIn("rotation_preset=bilateral_bigfour", res["big4Url"])

        self.assertEqual(res["openContain"], "40.7% vs 32.5%")
        self.assertEqual(res["openNovel"], "690 / 8,640")
        self.assertEqual(res["openTop4"], "89.4% share")
        self.assertEqual(res["openAdopt"], "5 / 12 coalitions")

        self.assertEqual(res["blindContain"], "74.8% vs 32.5%")
        self.assertEqual(res["blindNovel"], "1,218 / 8,640")
        self.assertEqual(res["blindTop4"], "33.4% share")
        self.assertEqual(res["blindAdopt"], "9 / 12 coalitions")

        self.assertTrue(res["arrowRightFocused"])
        self.assertEqual(res["afterResetContain"], "98.9% vs 32.5%")
        self.assertEqual(res["afterResetUrl"], "/labs/simulations/")
        self.assertEqual(res["hydratedContain"], "74.8% vs 32.5%")
        self.assertEqual(res["hydratedPressed"], "true")

    def test_03_citations_prose_invariants_and_researcher_grounding(self) -> None:
        for url in REQUIRED_ROTATION_URLS:
            self.assertIn(url, self.raw_html, f"Missing required source URL: {url}")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.raw_html, flags=re.S)
        self.assertTrue(asides)
        aside_text = html.unescape("\n".join(asides))
        self.assertIn("polycentric_ivo_rotation_and_agenda_registry_sim.py", aside_text)
        self.assertIn("Ghanem and Al-Bander", aside_text)
        self.assertIn("Trask et al.", aside_text)
        self.assertIn("Mukhopadhyay et al.", aside_text)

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
