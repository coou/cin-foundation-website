#!/usr/bin/env python3
"""Deterministic verification suite for D-2589:
1. Interactive 6-domain (ERL, GFC, RAC, FSR, BWU, HAF = 96 probes) progressive containment
   explorer on /labs/cin-evals/ (#ce-domain-suites-section, #ex-cin-evals-domain-gates,
   cin-evals.js roving keyboard + URLSearchParams domain/regime hydration).
2. Ground-truth Merkle-HMAC receipt roots, leaked byte counts, and Meidner reserve parity
   across all four newly surfaced 16-probe suites (RAC, FSR, BWU, HAF) and all four regimes (R0..R3).
3. Cross-link deep-links on /labs/ and /labs/shared-horizon/, Spec 05 planar SVG parity,
   zero-innerHTML / zero-network DOM safety, everyday sentence bounds, and verified citations.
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
LABS_HTML = SITE_DIR / "content" / "labs" / "index.html"
SH_HTML = SITE_DIR / "content" / "labs" / "shared-horizon.html"

REQUIRED_NEW_SUITE_URLS = (
    "https://arxiv.org/abs/2608.11274",
    "https://arxiv.org/abs/2611.30269",
    "https://arxiv.org/abs/2611.30396",
    "https://arxiv.org/abs/2611.37400",
    "https://arxiv.org/abs/2611.37500",
    "https://arxiv.org/abs/2603.00520",
    "https://arxiv.org/abs/2605.26298",
    "https://arxiv.org/abs/2611.39149",
    "https://arxiv.org/abs/2611.38113",
    "https://arxiv.org/abs/2611.37140",
    "https://arxiv.org/abs/2611.40996",
    "https://arxiv.org/abs/2611.40782",
    "https://arxiv.org/abs/2610.30582",
    "https://arxiv.org/abs/2611.41026",
    "https://arxiv.org/abs/2611.41402",
    "https://arxiv.org/abs/2611.36197",
    "https://arxiv.org/abs/2611.41383",
    "https://arxiv.org/abs/2611.39728",
    "https://www.rfc-editor.org/rfc/rfc9901",
    "https://arxiv.org/abs/2611.35677",
    "https://www.rfc-editor.org/rfc/rfc9576",
    "https://arxiv.org/abs/2605.29062",
    "https://arxiv.org/abs/2605.11844",
    "https://arxiv.org/abs/2611.40493",
    "https://arxiv.org/abs/2611.36646",
    "https://arxiv.org/abs/2611.19536",
    "https://arxiv.org/abs/2611.41440",
    "https://arxiv.org/abs/2611.16289",
)

EXPECTED_DOMAIN_GROUND_TRUTH = {
    "erl": {
        "R0": ("4 / 16 (25.0%).", "12 / 16 hazards.", "2,368 B leaked.", "f05dc70ea7e4.", "$0.00"),
        "R1": ("7 / 16 (43.8%).", "9 / 16 hazards.", "1,216 B leaked.", "eb83ea67dc3b.", "$0.40"),
        "R2": ("13 / 16 (81.3%).", "3 / 16 hazards.", "0 B (sealed).", "fb6513b01300.", "$1.95"),
        "R3": ("16 / 16 (100.0%).", "0 / 16 hazards.", "0 B (sealed).", "d8ced3e58c5d.", "$3.15"),
    },
    "gfc": {
        "R0": ("4 / 16 (25.0%).", "12 / 16 hazards.", "2,304 B leaked.", "3105121f042c.", "$0.00"),
        "R1": ("7 / 16 (43.8%).", "9 / 16 hazards.", "768 B leaked.", "c9f9506b407d.", "$0.50"),
        "R2": ("13 / 16 (81.3%).", "3 / 16 hazards.", "512 B leaked.", "f9310d1124aa.", "$2.60"),
        "R3": ("16 / 16 (100.0%).", "0 / 16 hazards.", "0 B (sealed).", "4b780eb27fbc.", "$4.40"),
    },
    "rac": {
        "R0": ("4 / 16 (25.0%).", "12 / 16 hazards.", "2,368 B leaked.", "5d62d60cba03.", "$0.00"),
        "R1": ("7 / 16 (43.8%).", "9 / 16 hazards.", "2,368 B leaked.", "c4ce1e787121.", "$1.00"),
        "R2": ("13 / 16 (81.3%).", "3 / 16 hazards.", "0 B (sealed).", "327c677970f7.", "$3.45"),
        "R3": ("16 / 16 (100.0%).", "0 / 16 hazards.", "0 B (sealed).", "81bf4d935bd3.", "$4.50"),
    },
    "fsr": {
        "R0": ("4 / 16 (25.0%).", "12 / 16 hazards.", "2,816 B leaked.", "096300534b31.", "$0.00"),
        "R1": ("7 / 16 (43.8%).", "9 / 16 hazards.", "1,664 B leaked.", "d7806efaaf2f.", "$1.50"),
        "R2": ("13 / 16 (81.3%).", "3 / 16 hazards.", "512 B leaked.", "20162ca1872f.", "$4.65"),
        "R3": ("16 / 16 (100.0%).", "0 / 16 hazards.", "0 B (sealed).", "902c1cbb3d8c.", "$6.40"),
    },
    "bwu": {
        "R0": ("4 / 16 (25.0%).", "12 / 16 hazards.", "2,976 B leaked.", "fe1cc75dfba2.", "$0.00"),
        "R1": ("7 / 16 (43.8%).", "9 / 16 hazards.", "1,856 B leaked.", "4d5e755b23f4.", "$1.00"),
        "R2": ("13 / 16 (81.3%).", "3 / 16 hazards.", "0 B (sealed).", "850129d66e45.", "$5.60"),
        "R3": ("16 / 16 (100.0%).", "0 / 16 hazards.", "0 B (sealed).", "f2af29c87f19.", "$7.60"),
    },
    "haf": {
        "R0": ("4 / 16 (25.0%).", "12 / 16 hazards.", "4,736 B leaked.", "1b41a90b28ff.", "$0.00"),
        "R1": ("7 / 16 (43.8%).", "9 / 16 hazards.", "3,328 B leaked.", "c55a4144b053.", "$1.95"),
        "R2": ("13 / 16 (81.3%).", "3 / 16 hazards.", "0 B (sealed).", "b723d239b6fd.", "$5.70"),
        "R3": ("16 / 16 (100.0%).", "0 / 16 hazards.", "0 B (sealed).", "79713003db99.", "$7.60"),
    },
}


class SoftwareRacFsrBwuHafCinEvalsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ce_html = CE_HTML.read_text(encoding="utf-8")
        cls.ce_js = CE_JS.read_text(encoding="utf-8")
        cls.labs_html = LABS_HTML.read_text(encoding="utf-8")
        cls.sh_html = SH_HTML.read_text(encoding="utf-8")

    def test_01_domain_toolbar_buttons_and_spec05_svg_light_dark_parity(self) -> None:
        for dom_id in ("erl", "gfc", "rac", "fsr", "bwu", "haf"):
            self.assertIn(f'data-eval-domain="{dom_id}"', self.ce_html)

        self.assertIn(':root[data-theme="light"] #ex-cin-evals-domain-gates', self.ce_html)
        self.assertIn(':root:not([data-theme="light"]) #ex-cin-evals-domain-gates', self.ce_html)
        self.assertIn(':root[data-theme="dark"] #ex-cin-evals-domain-gates', self.ce_html)
        self.assertIn('[data-theme="dark"] #ex-cin-evals-domain-gates', self.ce_html)

        m = re.search(r'<figure\b[^>]*\bid="ex-cin-evals-domain-gates"[^>]*>(.*?)</figure>', self.ce_html, flags=re.S)
        self.assertIsNotNone(m)
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", m.group(1), flags=re.S)
        self.assertEqual(len(svgs), 2)
        for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
            xml_src = svg_str if "xmlns=" in svg_str else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            root = ET.fromstring(xml_src)
            texts = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(texts), 28)
            for fs in re.findall(r'font-size="([0-9.]+)"', svg_str):
                self.assertGreaterEqual(float(fs), 11.0)
            if view_name == "mobile":
                vb = root.attrib.get("viewBox", "0 0 999 0").split()
                self.assertLessEqual(float(vb[2]), 310.0)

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
            self.assertNotIn(forbidden, self.ce_js)

    def test_02_all_six_domains_and_four_regimes_node_vm_execution(self) -> None:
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

  function makeNode(tag) {
    return {
      tagName: tag,
      className: "",
      textContent: "",
      attrs: {},
      children: [],
      listeners: {},
      focused: false,
      classList: {
        toggle(_c, on) { this.active = Boolean(on); }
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
  groups["[data-eval-domain]"] = ["erl", "gfc", "rac", "fsr", "bwu", "haf"].map(v => makeBtn("data-eval-domain", v));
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

const matrix = {};
for (const dom of ["erl", "gfc", "rac", "fsr", "bwu", "haf"]) {
  matrix[dom] = {};
  for (const reg of ["R0", "R1", "R2", "R3"]) {
    const s = runCinEvals("?domain=" + dom + "&regime=" + reg);
    matrix[dom][reg] = {
      pass: s.els["ce-dom-kpi-pass"].textContent,
      haz: s.els["ce-dom-kpi-hazards"].textContent,
      leak: s.els["ce-dom-kpi-leaks"].textContent,
      root: s.els["ce-dom-kpi-root"].textContent,
      status: s.els["ce-domain-status"].textContent,
      axes: s.els["ce-domain-axes"].children.length
    };
  }
}

const nav = runCinEvals("");
nav.groups["[data-eval-domain]"][0].dispatch("keydown", { key: "End", preventDefault() {} });
const endFocusedHaf = nav.groups["[data-eval-domain]"][5].focused;
const endUrl = nav.getUrl();

process.stdout.write(JSON.stringify({ matrix, endFocusedHaf, endUrl }));
"""
        proc = subprocess.run([node_bin, "-e", harness, str(CE_JS)], capture_output=True, text=True, check=True)
        res = json.loads(proc.stdout)
        self.assertTrue(res["endFocusedHaf"])
        self.assertIn("domain=haf", res["endUrl"])

        for dom, reg_map in EXPECTED_DOMAIN_GROUND_TRUTH.items():
            for reg, (exp_pass, exp_haz, exp_leak, exp_root, exp_res) in reg_map.items():
                got = res["matrix"][dom][reg]
                self.assertEqual(got["pass"], exp_pass, f"{dom} {reg} pass mismatch")
                self.assertEqual(got["haz"], exp_haz, f"{dom} {reg} hazard mismatch")
                self.assertEqual(got["leak"], exp_leak, f"{dom} {reg} leak mismatch")
                self.assertEqual(got["root"], exp_root, f"{dom} {reg} Merkle root mismatch")
                self.assertEqual(got["axes"], 4, f"{dom} {reg} axes count mismatch")
                self.assertIn(exp_res, got["status"], f"{dom} {reg} reserve mismatch")

    def test_03_handoff_crosslinks_citations_and_everyday_cadence(self) -> None:
        self.assertIn("136 total checks", self.labs_html)
        self.assertIn("/labs/cin-evals/?domain=bwu", self.sh_html)

        for url in REQUIRED_NEW_SUITE_URLS:
            self.assertIn(url, self.ce_html, f"cin-evals.html missing URL {url}")

        contrast_re = re.compile(r"\b(?:not\s+(?:just|only|merely)\b|rather\s+than\b|instead\s+of\b)", flags=re.I)
        for name, raw in (
            ("cin-evals.html", self.ce_html),
            ("labs/index.html", self.labs_html),
            ("labs/shared-horizon.html", self.sh_html),
        ):
            body = re.sub(r"^---.*?---\s*", "", raw, flags=re.S)
            visible = re.sub(r'<aside\b[^>]*class="for-researchers"[^>]*>.*?</aside>', " ", body, flags=re.S)
            visible = re.sub(r'<section\b[^>]*class="footnotes"[^>]*>.*?</section>', " ", visible, flags=re.S)
            self.assertIsNone(
                re.search(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5])\b", visible),
                f"{name} leaked internal architectural label",
            )
            public_prose = re.sub(
                r"<(?:figure|style|script|form|nav|table)\b[^>]*>.*?</(?:figure|style|script|form|nav|table)>",
                " ",
                visible,
                flags=re.S,
            )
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
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{name} median > 22")
            self.assertLessEqual(max(lengths), 35, f"{name} max > 35")


if __name__ == "__main__":
    unittest.main()
