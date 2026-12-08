#!/usr/bin/env python3
"""Deterministic and headless Node VM verification suite for D-2681:
1. Scenario 10 paired-CRN operational trade-off wind tunnel on /labs/simulations/
   (#sim-panel-puf, #ex-puf-wind-tunnel, data-sim-view="puf", 10-scenario switcher).
2. Exact four-regime calibration to sram_puf_broker_consent_unison_and_creativetrace_sim.py
   (D-2679: 1,671 -> 1,195 -> 588 -> 0 uncontained hazards across 3,200 runs; 532 KB -> 110 KB -> 0 B;
   4.06% EMG calibration pauses, 5.69% missing-fact broker pauses, 1.175x Unison BFT latency / 2.44%
   outage holds, and 2.66% human compositional-risk holds) plus TVX (D-2680) runtime shields.
3. Spec 05 planar desktop/mobile SVG parity, zero-innerHTML / zero-network DOM safety,
   everyday voice bounds (<= 20w median, <= 34w max, <= 75w paragraphs), zero negative contrasts,
   and 14 verified December 2026 primary arXiv citations.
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

SITE_DIR = Path(__file__).resolve().parents[2]
SIM_HTML = SITE_DIR / "content" / "labs" / "simulations.html"
SIM_JS = SITE_DIR / "assets" / "js" / "simulations-lab.js"

REQUIRED_D2679_AND_TVX_URLS: tuple[str, ...] = (
    "https://arxiv.org/abs/2612.08538",
    "https://arxiv.org/abs/2612.08524",
    "https://arxiv.org/abs/2612.08470",
    "https://arxiv.org/abs/2612.09027",
    "https://arxiv.org/abs/2612.08592",
    "https://arxiv.org/abs/2612.08369",
    "https://arxiv.org/abs/2612.08359",
    "https://arxiv.org/abs/2612.08464",
    "https://arxiv.org/abs/2612.08376",
    "https://arxiv.org/abs/2612.08444",
    "https://arxiv.org/abs/2612.08884",
    "https://arxiv.org/abs/2612.09224",
    "https://arxiv.org/abs/2612.08973",
    "https://arxiv.org/abs/2612.08860",
)


class SoftwarePufBrokerUnisonAndTvxSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sim_html = SIM_HTML.read_text(encoding="utf-8")
        cls.sim_js = SIM_JS.read_text(encoding="utf-8")

    def test_01_spec05_svgs_theme_parity_and_safe_dom_invariants(self) -> None:
        self.assertIn(':root[data-theme="dark"] #ex-puf-wind-tunnel', self.sim_html)
        self.assertIn('[data-theme="dark"] #ex-puf-wind-tunnel', self.sim_html)
        self.assertIn('data-sim-view="puf"', self.sim_html)
        self.assertIn("All 10 wind tunnels", self.sim_html)

        m = re.search(
            r'<figure\b[^>]*\bid="ex-puf-wind-tunnel"[^>]*>(.*?)</figure>',
            self.sim_html,
            flags=re.S,
        )
        self.assertIsNotNone(m, "Missing figure #ex-puf-wind-tunnel")
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", m.group(1), flags=re.S)
        self.assertEqual(len(svgs), 2, "#ex-puf-wind-tunnel must contain desktop + mobile SVGs")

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
                        self.assertLessEqual(
                            float(el.attrib["x"]) + float(el.attrib["width"]), 310.0
                        )

        for forbidden in (
            ".innerHTML",
            "outerHTML",
            "insertAdjacentHTML",
            "document.write(",
            "eval(",
            "new Function(",
            "fetch(",
            "XMLHttpRequest",
            "sendBeacon",
        ):
            self.assertNotIn(
                forbidden, self.sim_js, f"simulations-lab.js contains forbidden token {forbidden}"
            )

    def test_02_simulations_scenario10_puf_node_vm_execution(self) -> None:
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

  [
    "sim-panel-maint", "sim-panel-coop", "sim-panel-cartel", "sim-panel-sabotage",
    "sim-panel-rotation", "sim-panel-fatigue", "sim-panel-wadjet", "sim-panel-montage",
    "sim-panel-pdp", "sim-panel-puf"
  ].forEach(id => {
    els[id] = makeEl(id);
  });

  els["sim-sram-puf"] = makeEl("sim-sram-puf", 100);
  els["sim-broker-consent"] = makeEl("sim-broker-consent", 100);
  els["sim-unison-floor"] = makeEl("sim-unison-floor", 100);
  els["sim-speaker-trace"] = makeEl("sim-speaker-trace", 100);

  [
    "sim-sram-puf-out", "sim-broker-consent-out", "sim-unison-floor-out", "sim-speaker-trace-out",
    "sim-p10-path-safe", "sim-p10-path-adopt", "sim-p10-path-base",
    "sim-p10-dot-safe", "sim-p10-dot-adopt", "sim-p10-dot-base", "sim-p10-tick-end",
    "sim-p10-mob-path-safe", "sim-p10-mob-path-adopt", "sim-p10-mob-path-base",
    "sim-p10-mob-dot-safe", "sim-p10-mob-dot-adopt", "sim-p10-mob-dot-base",
    "sim-p10-kpi-safe", "sim-p10-kpi-faults", "sim-p10-kpi-leaks", "sim-p10-kpi-tradeoffs",
    "sim-p10-status-text", "sim-puf-reset-btn", "sim-workbench-status"
  ].forEach(id => { els[id] = makeEl(id); });

  const presetKeys = [
    "software_keys_guessed_quotes",
    "sram_puf_emg_beacons",
    "vault_broker_unison_quorum",
    "cin_full_puf_unison_creativetrace"
  ];
  const btns = presetKeys.map(k => {
    const b = makeEl("btn-" + k);
    b.setAttribute("data-preset", k);
    return b;
  });
  els["sim-panel-puf"].querySelectorAll = () => btns;

  const views = [
    "all", "maint", "coop", "cartel", "sabotage",
    "rotation", "fatigue", "wadjet", "montage", "pdp", "puf"
  ];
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
  defSafe: s0.els["sim-p10-kpi-safe"].textContent,
  defFaults: s0.els["sim-p10-kpi-faults"].textContent,
  defLeaks: s0.els["sim-p10-kpi-leaks"].textContent,
  defTradeoffs: s0.els["sim-p10-kpi-tradeoffs"].textContent,
  defStatus: s0.els["sim-p10-status-text"].textContent
};

s0.btns[0].dispatch("click");
out.r0Safe = s0.els["sim-p10-kpi-safe"].textContent;
out.r0Faults = s0.els["sim-p10-kpi-faults"].textContent;
out.r0Leaks = s0.els["sim-p10-kpi-leaks"].textContent;
out.r0Tradeoffs = s0.els["sim-p10-kpi-tradeoffs"].textContent;
out.r0Url = s0.getUrl();

s0.btns[1].dispatch("click");
out.r1Safe = s0.els["sim-p10-kpi-safe"].textContent;
out.r1Faults = s0.els["sim-p10-kpi-faults"].textContent;
out.r1Leaks = s0.els["sim-p10-kpi-leaks"].textContent;
out.r1Tradeoffs = s0.els["sim-p10-kpi-tradeoffs"].textContent;

s0.btns[2].dispatch("click");
out.r2Safe = s0.els["sim-p10-kpi-safe"].textContent;
out.r2Faults = s0.els["sim-p10-kpi-faults"].textContent;
out.r2Leaks = s0.els["sim-p10-kpi-leaks"].textContent;
out.r2Tradeoffs = s0.els["sim-p10-kpi-tradeoffs"].textContent;

s0.btns[0].dispatch("keydown", { key: "ArrowRight", preventDefault() {} });
out.arrowRightFocused = s0.btns[1].focused;

s0.els["sim-puf-reset-btn"].dispatch("click");
out.resetSafe = s0.els["sim-p10-kpi-safe"].textContent;
out.resetUrl = s0.getUrl();

s0.viewBtns[0].dispatch("keydown", { key: "End", preventDefault() {} });
out.endFocusedPuf = s0.viewBtns[10].focused && s0.els["sim-panel-puf"].hidden === false && s0.els["sim-panel-maint"].hidden === true;
out.endStatus = s0.els["sim-workbench-status"].textContent;

const sHyd = runScenario("?sim_view=puf&puf_preset=vault_broker_unison_quorum");
out.hydSafe = sHyd.els["sim-p10-kpi-safe"].textContent;
out.hydFaults = sHyd.els["sim-p10-kpi-faults"].textContent;
out.hydTradeoffs = sHyd.els["sim-p10-kpi-tradeoffs"].textContent;
out.hydVisible = sHyd.els["sim-panel-puf"].hidden === false && sHyd.els["sim-panel-maint"].hidden === true;

const sClamp = runScenario("?sram_puf=999&broker_consent=-40&unison_floor=50&speaker_trace=50");
out.clampPuf = sClamp.els["sim-sram-puf-out"].textContent;
out.clampBroker = sClamp.els["sim-broker-consent-out"].textContent;

process.stdout.write(JSON.stringify(out));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(SIM_JS)],
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout)
        self.assertIn("Showing all 10 multi-agent wind tunnels", res["wbStatus"])
        self.assertEqual(res["defSafe"], "100.0% vs 47.8%")
        self.assertEqual(res["defFaults"], "0 / 3,200 (475 held)")
        self.assertEqual(res["defLeaks"], "0 B (sealed)")
        self.assertEqual(res["defTradeoffs"], "475 holds · 1.175x")
        for trade_off in ("4.06%", "5.69%", "2.44%", "1.175x", "2.66%"):
            self.assertIn(trade_off, res["defStatus"])

        self.assertEqual(res["r0Safe"], "47.8% vs 47.8%")
        self.assertEqual(res["r0Faults"], "1,671 / 3,200")
        self.assertEqual(res["r0Leaks"], "532 KB leaked")
        self.assertEqual(res["r0Tradeoffs"], "0 holds · 1.00x")
        self.assertIn("puf_preset=software_keys_guessed_quotes", res["r0Url"])

        self.assertEqual(res["r1Safe"], "62.7% vs 47.8%")
        self.assertEqual(res["r1Faults"], "1,195 / 3,200")
        self.assertEqual(res["r1Leaks"], "110 KB leaked")
        self.assertEqual(res["r1Tradeoffs"], "133 holds · 1.00x")

        self.assertEqual(res["r2Safe"], "81.6% vs 47.8%")
        self.assertEqual(res["r2Faults"], "588 / 3,200")
        self.assertEqual(res["r2Leaks"], "0 B (sealed)")
        self.assertEqual(res["r2Tradeoffs"], "391 holds · 1.174x")

        self.assertTrue(res["arrowRightFocused"])
        self.assertEqual(res["resetSafe"], "100.0% vs 47.8%")
        self.assertEqual(res["resetUrl"], "/labs/simulations/")
        self.assertTrue(res["endFocusedPuf"])
        self.assertIn("Scenario 10 of 10", res["endStatus"])

        self.assertEqual(res["hydSafe"], "81.6% vs 47.8%")
        self.assertEqual(res["hydFaults"], "588 / 3,200")
        self.assertEqual(res["hydTradeoffs"], "391 holds · 1.174x")
        self.assertTrue(res["hydVisible"])
        self.assertEqual(res["clampPuf"], "100%")
        self.assertEqual(res["clampBroker"], "0%")

    def test_03_citations_tradeoffs_anti_leak_and_everyday_sentence_bounds(self) -> None:
        for url in REQUIRED_D2679_AND_TVX_URLS:
            self.assertIn(url, self.sim_html, f"simulations.html missing URL {url}")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.sim_html, flags=re.S)
        self.assertTrue(asides)
        aside_text = html.unescape("\n".join(asides))
        for required_term in (
            "sram_puf_broker_consent_unison_and_creativetrace_sim.py",
            "tldr_bci_xrvet_and_vigil_efsm_bench.py",
            "348",
            "4.06%",
            "5.69%",
            "1.175x",
            "2.66%",
            "23.78%",
            "90.5%",
            "3.3 ms",
        ):
            self.assertIn(required_term, aside_text)

        contrast_re = re.compile(
            r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)", flags=re.I
        )
        self.assertIsNone(contrast_re.search(self.sim_html), "simulations.html contains negative contrast")

        body = re.sub(r"^---.*?---\s*", "", self.sim_html, flags=re.S)
        visible = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.S)
        visible = re.sub(r'<section class="footnotes">.*?</section>', " ", visible, flags=re.S)
        self.assertIsNone(
            re.search(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5])\b", visible),
            "simulations.html leaked internal architectural label",
        )
        public_prose = re.sub(
            r"<(?:figure|style|script|form|nav|table)\b[^>]*>.*?</(?:figure|style|script|form|nav|table)>",
            " ",
            visible,
            flags=re.S,
        )
        sentences: list[str] = []
        for m in re.finditer(r"<(?:p|li)(\s+[^>]*)?>(.*?)</(?:p|li)>", public_prose, flags=re.S):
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
