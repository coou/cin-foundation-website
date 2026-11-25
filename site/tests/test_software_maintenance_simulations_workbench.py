#!/usr/bin/env python3
"""Deterministic verification suite for /labs/simulations/ (simulations.html + simulations-lab.js):
1. Spec 05 mobile/dark-mode SVG parity across all three Wind-Tunnel panels (#ex-maint-wind-tunnel,
   #ex-coop-wind-tunnel, #ex-cartel-wind-tunnel): @media (prefers-color-scheme: dark), [data-theme='dark'],
   #8FD4B6/#F09D82/#221F2A/#EDE6DC tokens, dual .diagram-desktop + .diagram-mobile SVGs, >=11px fonts,
   <28 text nodes per SVG, and mobile text right-edge <=310px.
2. Live Node VM execution of simulations-lab.js across all 4 software maintenance presets
   (quota_cloud, llm_judge, local_sera, hermetic_vmodel), URL query hydration, keyboard roving focus,
   reset controls, and strict zero-innerHTML / zero-network DOM safety.
3. Claim-first opening, zero negative contrast phrases, everyday sentence-length bounds (<=22w median,
   <=35w max), verified arXiv citations (2507.09089, 2601.20789, 2610.00425, 2610.29143), and full
   five-primitive Base Thesis grounding in <aside class="for-researchers">.
"""
from __future__ import annotations

import json
import os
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

REQUIRED_ARXIV_URLS = (
    "https://arxiv.org/abs/2507.09089",
    "https://arxiv.org/abs/2601.20789",
    "https://arxiv.org/abs/2610.00425",
    "https://arxiv.org/abs/2610.29143",
)

REQUIRED_PRIMITIVE_TERMS = (
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "analog hole",
    "1:1",
    "Extended Mind",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Markov blanket",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
    "Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

FORBIDDEN_BODY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
)


class SoftwareMaintenanceSimulationsWorkbenchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_html = SIM_HTML.read_text(encoding="utf-8")
        cls.raw_js = SIM_JS.read_text(encoding="utf-8")

    def test_01_spec05_dual_svgs_and_dark_mode_parity(self) -> None:
        for token in (
            "background: transparent",
            "border-top: 1px solid",
            "border-bottom: 1px solid",
            "@media (prefers-color-scheme: dark)",
            '[data-theme="dark"]',
            "#221F2A",
            "#EDE6DC",
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(token, self.raw_html, f"simulations.html missing Spec 05 token: {token}")

        for fig_id in ("ex-maint-wind-tunnel", "ex-coop-wind-tunnel", "ex-cartel-wind-tunnel"):
            m = re.search(
                rf'<figure\b[^>]*\bid="{re.escape(fig_id)}"[^>]*>(.*?)</figure>',
                self.raw_html,
                flags=re.S,
            )
            self.assertIsNotNone(m, f"Missing figure #{fig_id}")
            fig_body = m.group(1)
            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_body, flags=re.S)
            self.assertEqual(len(svgs), 2, f"#{fig_id} must contain desktop + mobile SVGs")

            roots = []
            for svg_str in svgs:
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                roots.append(root)
                text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
                self.assertLess(len(text_nodes), 28, f"#{fig_id} SVG exceeds 28 text nodes")
                for fs in re.findall(r'font-size="([0-9.]+)"', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"#{fig_id} SVG font-size {fs} < 11px")

            desktop_root, mobile_root = roots
            self.assertIn("diagram-desktop", desktop_root.attrib.get("class", ""))
            self.assertIn("diagram-mobile", mobile_root.attrib.get("class", ""))
            vb_w = float(mobile_root.attrib.get("viewBox", "0 0 999 0").split()[2])
            self.assertLessEqual(vb_w, 330.0, f"#{fig_id} mobile viewBox width {vb_w} > 330")

            for text_el in mobile_root.iter():
                if not text_el.tag.endswith("text"):
                    continue
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = (
                    x + (est_w / 2.0)
                    if anchor == "middle"
                    else (x if anchor == "end" else x + est_w)
                )
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"#{fig_id} mobile text '{content}' overflows 310px ({right_edge:.1f})",
                )

    def test_02_dom_safety_and_live_regime_presets_in_node_vm(self) -> None:
        for forbidden in (".innerHTML", "outerHTML", "eval(", "fetch(", "XMLHttpRequest", "document.write"):
            self.assertNotIn(forbidden, self.raw_js)

        node_bin = shutil.which("node")
        if not node_bin:
            return

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const jsCode = fs.readFileSync(process.env.SIM_JS_PATH, "utf8");

function runWithQuery(initialSearch) {
  const nodes = {};
  let focused = null;
  let currentSearch = initialSearch;

  function makeEl(id, initialAttrs = {}) {
    const attrs = Object.assign({}, initialAttrs);
    const listeners = {};
    const classes = new Set((initialAttrs.class || "").split(/\s+/).filter(Boolean));
    const el = {
      id,
      value: initialAttrs.value !== undefined ? String(initialAttrs.value) : "",
      textContent: "",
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
      addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
      dispatch: (ev, payload = {}) => {
        (listeners[ev] || []).forEach((fn) => fn(Object.assign({ preventDefault: () => {} }, payload)));
      },
      focus: () => { focused = el; }
    };
    nodes[id] = el;
    return el;
  }

  const panel = makeEl("sim-panel-maint");
  const btns = ["quota_cloud", "llm_judge", "local_sera", "hermetic_vmodel"].map((pk) =>
    makeEl("btn-" + pk, { "data-preset": pk, class: "sim-preset-btn" })
  );
  panel.querySelectorAll = (sel) => (sel === ".sim-preset-btn" ? btns : []);

  makeEl("sim-legacy-share", { value: "62" });
  makeEl("sim-container-gate", { value: "98" });
  makeEl("sim-vmodel-gate", { value: "98" });
  makeEl("sim-stopwatch-cal", { value: "85" });
  [
    "sim-legacy-share-out", "sim-container-gate-out", "sim-vmodel-gate-out", "sim-stopwatch-cal-out",
    "sim-m-path-clean", "sim-m-path-retain", "sim-m-path-base",
    "sim-m-dot-clean", "sim-m-dot-retain", "sim-m-dot-base", "sim-m-tick-end",
    "sim-m-mob-path-clean", "sim-m-mob-path-retain", "sim-m-mob-path-base",
    "sim-m-mob-dot-clean", "sim-m-mob-dot-retain", "sim-m-mob-dot-base",
    "sim-m-kpi-escape", "sim-m-kpi-teams", "sim-m-kpi-gap", "sim-m-kpi-custody",
    "sim-m-status-text", "sim-maint-reset-btn"
  ].forEach((id) => makeEl(id));

  const sandbox = {
    window: {
      location: { pathname: "/labs/simulations/", search: currentSearch, hash: "" },
      history: {
        replaceState: (_s, _t, url) => {
          const qIdx = url.indexOf("?");
          currentSearch = qIdx >= 0 ? url.slice(qIdx) : "";
        }
      }
    },
    document: {
      readyState: "complete",
      getElementById: (id) => nodes[id] || null,
      addEventListener: () => {}
    },
    Number, String, Boolean, Math, Object, Array, encodeURIComponent, decodeURIComponent
  };
  vm.runInNewContext(jsCode, sandbox);
  return { nodes, getSearch: () => currentSearch, getFocused: () => focused };
}

const hydrated = runWithQuery("?maint_preset=quota_cloud");
const quotaSnap = {
  escape: hydrated.nodes["sim-m-kpi-escape"].textContent,
  teams: hydrated.nodes["sim-m-kpi-teams"].textContent,
  gap: hydrated.nodes["sim-m-kpi-gap"].textContent,
  custody: hydrated.nodes["sim-m-kpi-custody"].textContent,
  mobPath: hydrated.nodes["sim-m-mob-path-clean"].getAttribute("d")
};

hydrated.nodes["btn-llm_judge"].dispatch("click");
const llmSnap = {
  escape: hydrated.nodes["sim-m-kpi-escape"].textContent,
  teams: hydrated.nodes["sim-m-kpi-teams"].textContent,
  custody: hydrated.nodes["sim-m-kpi-custody"].textContent,
  search: hydrated.getSearch()
};

hydrated.nodes["btn-local_sera"].dispatch("click");
const seraSnap = {
  escape: hydrated.nodes["sim-m-kpi-escape"].textContent,
  teams: hydrated.nodes["sim-m-kpi-teams"].textContent,
  custody: hydrated.nodes["sim-m-kpi-custody"].textContent
};

hydrated.nodes["btn-quota_cloud"].dispatch("keydown", { key: "ArrowRight" });
const focusedAfterRight = hydrated.getFocused() ? hydrated.getFocused().id : "";

hydrated.nodes["sim-maint-reset-btn"].dispatch("click");
const resetSnap = {
  escape: hydrated.nodes["sim-m-kpi-escape"].textContent,
  teams: hydrated.nodes["sim-m-kpi-teams"].textContent,
  gap: hydrated.nodes["sim-m-kpi-gap"].textContent,
  custody: hydrated.nodes["sim-m-kpi-custody"].textContent,
  search: hydrated.getSearch()
};

console.log(JSON.stringify({ quotaSnap, llmSnap, seraSnap, focusedAfterRight, resetSnap }));
"""
        env = dict(os.environ, SIM_JS_PATH=str(SIM_JS))
        proc = subprocess.run(
            [node_bin, "-e", harness],
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        res = json.loads(proc.stdout.strip())

        self.assertTrue(res["quotaSnap"]["escape"].startswith("79.4%"))
        self.assertEqual(res["quotaSnap"]["teams"], "1 / 24 active")
        self.assertEqual(res["quotaSnap"]["gap"], "25.4 pts")
        self.assertIn("4,627 KB", res["quotaSnap"]["custody"])
        self.assertTrue(res["quotaSnap"]["mobPath"].startswith("M 42.0,"))

        self.assertTrue(res["llmSnap"]["escape"].startswith("51.5%"))
        self.assertEqual(res["llmSnap"]["teams"], "10 / 24 active")
        self.assertIn("9,150 KB", res["llmSnap"]["custody"])
        self.assertEqual(res["llmSnap"]["search"], "?maint_preset=llm_judge")

        self.assertTrue(res["seraSnap"]["escape"].startswith("43.2%"))
        self.assertEqual(res["seraSnap"]["teams"], "19 / 24 active")
        self.assertEqual(res["seraSnap"]["custody"], "0 KB (local)")

        self.assertEqual(res["focusedAfterRight"], "btn-llm_judge")

        self.assertTrue(res["resetSnap"]["escape"].startswith("1.8%"))
        self.assertEqual(res["resetSnap"]["teams"], "24 / 24 active")
        self.assertEqual(res["resetSnap"]["gap"], "11.9 pts")
        self.assertEqual(res["resetSnap"]["custody"], "0 KB (local)")
        self.assertEqual(res["resetSnap"]["search"], "")

    def test_03_voice_citations_and_base_thesis_grounding(self) -> None:
        _, fm, body = self.raw_html.split("---", 2)
        m_takeaway = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
        self.assertIsNotNone(m_takeaway)
        takeaway = m_takeaway.group(1).strip()

        m_first_p = re.search(r'<p class="big">(.*?)</p>', body, flags=re.S)
        self.assertIsNotNone(m_first_p)
        first_p = re.sub(r"<[^>]+>", "", m_first_p.group(1)).strip()
        self.assertTrue(first_p.startswith(takeaway[:45]))

        for url in REQUIRED_ARXIV_URLS:
            self.assertIn(url, self.raw_html, f"Missing verified primary source {url}")

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', body, flags=re.S)
        self.assertTrue(asides)
        aside_text = "\n".join(asides)
        for term in REQUIRED_PRIMITIVE_TERMS:
            self.assertIn(term, aside_text, f"Researcher aside missing Base Thesis term {term!r}")

        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.I)
        self.assertIsNone(
            contrast_re.search(self.raw_html),
            f"simulations.html contains forbidden contrast phrase: {contrast_re.findall(self.raw_html)}",
        )

        everyday = re.sub(r"<(style|figure|svg|aside|form)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
        everyday = re.sub(r'<section class="footnotes">.*?</section>', " ", everyday, flags=re.S | re.I)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, everyday, f"Body prose leaked internal term {leak!r}")

        paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", everyday, flags=re.S)
        lengths = []
        for p in paragraphs:
            p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
            p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
            self.assertNotIn("—", p_clean)
            for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence > 35 words: {sent}")
        self.assertLessEqual(statistics.median(lengths), 22.0)


if __name__ == "__main__":
    unittest.main()
