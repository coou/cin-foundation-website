#!/usr/bin/env python3
"""Unit and hermetic Node DOM harness tests for core Labs interactive upgrades (D-2318):
- Complete dark-mode CSS parity (@media (prefers-color-scheme: dark) and [data-theme="dark"])
  across Shared Horizon (.sh-*) and shared .lab-share-bar / .lab-copy-btn / .lab-reset-btn /
  .lab-copy-status controls in site/assets/css/site.css.
- Evidence-grade filtering, WAI-ARIA roving arrow-key toolbars, progressive copy-share-link
  controls (#sh-copy-link, #obs-copy-link, #pi-copy-link, #sim-copy-link), and URL
  query-parameter hydration/synchronization via URLSearchParams and history.replaceState
  across Shared Horizon, Observatory, Protocol Inspector, and Sensor & Diary Wind Tunnel
  in site/assets/js/site.js.
"""
from __future__ import annotations

from pathlib import Path
import json
import shutil
import subprocess
import sys
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_DIR = TESTS_DIR.parent
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))

import build  # noqa: E402

SITE_CSS = SITE_DIR / "assets" / "css" / "site.css"
SITE_JS = SITE_DIR / "assets" / "js" / "site.js"


class CoreLabsUrlStateAndDarkModeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site_css = SITE_CSS.read_text(encoding="utf-8")
        cls.site_js = SITE_JS.read_text(encoding="utf-8")

    def test_01_shared_horizon_and_lab_share_dark_mode_css_parity(self) -> None:
        for css_token in (
            ".lab-share-bar",
            ".lab-copy-btn",
            ".lab-reset-btn",
            ".lab-copy-status",
            ':root:not([data-theme="light"]) .sh-sample-card',
            ':root:not([data-theme="light"]) .sh-atlas-item',
            ':root:not([data-theme="light"]) .sh-live-explorer',
            ':root:not([data-theme="light"]) .sh-explorer-search-input',
            ':root:not([data-theme="light"]) .lab-copy-btn',
            '[data-theme="dark"] .sh-sample-card',
            '[data-theme="dark"] .sh-atlas-item',
            '[data-theme="dark"] .sh-live-explorer',
            '[data-theme="dark"] .sh-explorer-search-input',
            '[data-theme="dark"] .lab-copy-btn',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(css_token, self.site_css, f"Missing dark-mode CSS token in site.css: {css_token}")

    def test_02_js_safety_gates_and_syntax_check(self) -> None:
        self.assertEqual(build.check_js(), [])
        for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "document.write(", "eval(", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(forbidden, self.site_js, f"Forbidden JS pattern {forbidden} found in site.js")

        for required in (
            "readLabSearchParams",
            "replaceLabSearchParams",
            "copyLabShareLink",
            "bindLabRovingButtons",
            "data-grade-filter",
            "sh-copy-link",
            "obs-copy-link",
            "pi-copy-link",
            "sim-copy-link",
        ):
            self.assertIn(required, self.site_js, f"Missing {required} in site.js")

        node_bin = shutil.which("node")
        if node_bin:
            chk = subprocess.run([node_bin, "--check", str(SITE_JS)], capture_output=True, text=True, timeout=15)
            self.assertEqual(chk.returncode, 0, f"node --check failed on site.js: {chk.stderr}")

    def test_03_hermetic_node_dom_hydration_across_all_four_core_labs(self) -> None:
        node_bin = shutil.which("node")
        if not node_bin:
            return

        harness = r"""
const fs = require("fs");
const jsCode = fs.readFileSync(process.argv[1], "utf8");

function runScenario(pathname, initialSearch, setupFn, inspectFn) {
  const nodesById = {};
  let focusedNode = null;
  let currentSearch = initialSearch || "";
  let currentHref = "https://cintnet.org" + pathname + currentSearch;
  const historyCalls = [];

  function makeClassList(owner) {
    return {
      _set() {
        return new Set((owner.className || "").split(/\s+/).filter(Boolean));
      },
      _sync(s) {
        owner.className = Array.from(s).join(" ");
      },
      add(...cls) {
        const s = this._set();
        cls.forEach((c) => { if (c) s.add(c); });
        this._sync(s);
      },
      remove(...cls) {
        const s = this._set();
        cls.forEach((c) => s.delete(c));
        this._sync(s);
      },
      toggle(c, force) {
        const s = this._set();
        const shouldHave = force !== undefined ? Boolean(force) : !s.has(c);
        if (shouldHave) s.add(c); else s.delete(c);
        this._sync(s);
        return shouldHave;
      },
      contains(c) {
        return this._set().has(c);
      }
    };
  }

  function makeNode(tag, id, attrs) {
    const node = {
      tagName: String(tag || "div").toUpperCase(),
      id: id || "",
      className: "",
      textContent: "",
      value: "",
      type: "",
      hidden: false,
      disabled: false,
      style: {},
      attributes: {},
      children: [],
      listeners: {},
      parentNode: null,
      get firstChild() { return this.children[0] || null; },
      get nextSibling() {
        if (!this.parentNode) return null;
        const i = this.parentNode.children.indexOf(this);
        return i >= 0 && i + 1 < this.parentNode.children.length ? this.parentNode.children[i + 1] : null;
      },
      appendChild(c) {
        if (c && typeof c === "object") {
          c.parentNode = this;
          if (c.id) nodesById[c.id] = c;
        }
        this.children.push(c);
        return c;
      },
      insertBefore(c, ref) {
        if (c && typeof c === "object") {
          c.parentNode = this;
          if (c.id) nodesById[c.id] = c;
        }
        const idx = ref ? this.children.indexOf(ref) : -1;
        if (idx >= 0) this.children.splice(idx, 0, c);
        else this.children.push(c);
        return c;
      },
      removeChild(c) {
        const idx = this.children.indexOf(c);
        if (idx >= 0) this.children.splice(idx, 1);
      },
      setAttribute(k, v) {
        const sv = String(v);
        this.attributes[k] = sv;
        if (k === "id") {
          this.id = sv;
          nodesById[sv] = this;
        } else if (k === "class") {
          this.className = sv;
        }
      },
      getAttribute(k) {
        if (k === "id" && this.id) return this.id;
        if (k === "class" && this.className) return this.className;
        return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null;
      },
      removeAttribute(k) {
        delete this.attributes[k];
      },
      addEventListener(ev, fn) {
        (this.listeners[ev] = this.listeners[ev] || []).push(fn);
      },
      dispatch(ev, payload) {
        const fns = this.listeners[ev] || [];
        fns.forEach((fn) => fn(Object.assign({ key: "", preventDefault() {} }, payload || {})));
      },
      focus() {
        focusedNode = this;
      },
      getBoundingClientRect() {
        return { top: 0, bottom: 100 };
      },
      querySelector(sel) {
        const all = this.querySelectorAll(sel);
        return all[0] || null;
      },
      querySelectorAll(sel) {
        const out = [];
        const matchSimple = (el, s) => {
          if (!el || !el.tagName) return false;
          if (s === "figcaption" || s === "h3") return el.tagName === s.toUpperCase();
          const mClassAttr = s.match(/^\.([a-zA-Z0-9_-]+)\[([a-zA-Z0-9_-]+)\]$/);
          if (mClassAttr) {
            return el.classList.contains(mClassAttr[1]) && el.getAttribute(mClassAttr[2]) !== null;
          }
          if (s.startsWith(".")) return el.classList.contains(s.slice(1));
          return false;
        };
        const walk = (n) => {
          if (!n || !Array.isArray(n.children)) return;
          for (const ch of n.children) {
            if (matchSimple(ch, sel)) out.push(ch);
            walk(ch);
          }
        };
        walk(this);
        return out;
      }
    };
    node.classList = makeClassList(node);
    if (attrs) {
      Object.keys(attrs).forEach((k) => {
        if (k === "className") node.className = attrs[k];
        else if (k === "textContent") node.textContent = attrs[k];
        else if (k === "value") node.value = String(attrs[k]);
        else node.setAttribute(k, attrs[k]);
      });
    }
    if (id) {
      node.setAttribute("id", id);
      nodesById[id] = node;
    }
    return node;
  }

  const rootDocEl = makeNode("html");
  rootDocEl.clientHeight = 800;

  global.window = {
    scrollY: 0,
    innerHeight: 800,
    addEventListener() {},
    matchMedia() { return { matches: true }; },
    location: {
      pathname,
      get search() { return currentSearch; },
      hash: "",
      get href() { return currentHref; }
    },
    history: {
      replaceState(_state, _title, nextUrl) {
        historyCalls.push(nextUrl);
        const qIdx = nextUrl.indexOf("?");
        currentSearch = qIdx >= 0 ? nextUrl.slice(qIdx) : "";
        currentHref = "https://cintnet.org" + nextUrl;
      }
    }
  };
  global.URLSearchParams = URLSearchParams;
  global.navigator = {};
  global.document = {
    documentElement: rootDocEl,
    get activeElement() { return focusedNode; },
    getElementById(id) { return nodesById[id] || null; },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    createElement(tag) { return makeNode(tag); },
    createTextNode(txt) { return { nodeType: 3, textContent: String(txt), children: [] }; }
  };

  setupFn({ makeNode, nodesById, setFocus(n) { focusedNode = n; } });
  eval(jsCode);
  return inspectFn({ nodesById, historyCalls, getSearch: () => currentSearch, getFocused: () => focusedNode });
}

// 1. Shared Horizon scenario
const shResult = runScenario(
  "/labs/shared-horizon/",
  "?role=alignment_safety&pillar=privacy-receipts&kind=card&grade=B&view=brief&q=audit",
  ({ makeNode }) => {
    const wrap = makeNode("div", "sh-wrap");
    const hexFig = makeNode("figure", "ex-horizon-hexagon");
    const nResearch = makeNode("g", "", {
      className: "sh-node",
      "data-role": "researcher",
      "data-title": "Safety Researcher",
      "data-summary": "Audits models"
    });
    const cap = makeNode("figcaption", "", { textContent: "Default hex caption" });
    hexFig.appendChild(nResearch);
    hexFig.appendChild(cap);

    const deck = makeNode("div", "sh-deck-preview");
    const sample1 = makeNode("article", "", { className: "sh-sample-card", "data-role": "researcher", "data-role-label": "Safety Researcher" });
    const sample2 = makeNode("article", "", { className: "sh-sample-card", "data-role": "citizen", "data-role-label": "Citizen" });
    deck.appendChild(sample1);
    deck.appendChild(sample2);

    const catalog = {
      roles: [
        { key: "general_public", label: "01 · Citizen" },
        { key: "alignment_safety", label: "03 · Safety Researcher" }
      ],
      pillars: [
        { key: "privacy-receipts", label: "Privacy & signed receipts" },
        { key: "safety-oversight", label: "Safety & outside checks" }
      ],
      items: [
        { k: "card", r: "alignment_safety", c: ["alignment_safety"], p: "privacy-receipts", g: "A", t: "Hardware audit pass", d: "Check signed logs", s: "Verify receipt", e: { oversight: 2 }, src: "RFC 9334", u: "https://www.rfc-editor.org/rfc/rfc9334" },
        { k: "card", r: "alignment_safety", c: ["alignment_safety"], p: "privacy-receipts", g: "B", t: "Independent audit receipt", d: "Cross-check receipt trail", s: "Run spot audit", e: { trust: 2 }, src: "arXiv", u: "https://arxiv.org/abs/2503.18813" },
        { k: "encounter", r: "general_public", c: ["general_public"], p: "safety-oversight", g: "B", w: "2026-11", t: "Public audit hearing", d: "Town review", e: {}, src: "Note", u: "" }
      ]
    };
    const liveExp = makeNode("section", "sh-live-explorer", {
      "data-atlas-catalog": JSON.stringify(catalog)
    });
    liveExp.appendChild(makeNode("div", "sh-explorer-controls"));
    liveExp.appendChild(makeNode("p", "sh-explorer-status"));
    liveExp.appendChild(makeNode("div", "sh-explorer-grid"));
    liveExp.appendChild(makeNode("div", "sh-explorer-more"));

    wrap.appendChild(hexFig);
    wrap.appendChild(deck);
    wrap.appendChild(liveExp);
  },
  ({ nodesById, getSearch }) => {
    const hydratedStatus = nodesById["sh-explorer-status"].textContent;
    const hydratedMode = nodesById["sh-explorer-grid"].getAttribute("data-mode");
    const hydratedSearch = getSearch();
    nodesById["sh-copy-link"].dispatch("click");
    const copyMsg = nodesById["sh-copy-status"].textContent;
    nodesById["sh-reset-btn"].dispatch("click");
    return {
      hydratedStatus,
      hydratedMode,
      hydratedSearch,
      copyMsg,
      afterResetSearch: getSearch(),
      afterResetStatus: nodesById["sh-explorer-status"].textContent
    };
  }
);

// 2. Observatory scenario
const obsResult = runScenario(
  "/labs/observatory/",
  "?stage=3&domain=sensor&view=evidence&signpost=sp_sensor_vault&prob=80&outcome=0",
  ({ makeNode }) => {
    const gapFig = makeNode("figure", "ex-oversight-gap");
    for (let s = 1; s <= 4; s++) {
      gapFig.appendChild(makeNode("button", "", { className: "og-stage-card", "data-stage": String(s) }));
    }
    gapFig.appendChild(makeNode("strong", "", { className: "og-status-badge" }));
    gapFig.appendChild(makeNode("span", "", { className: "og-status-text" }));
    gapFig.appendChild(makeNode("button", "og-reset-btn"));

    const ledger = makeNode("section", "obs-ledger-panel");
    ["all", "sensor", "horizon"].forEach((d) => {
      const b = makeNode("button", "", { className: "obs-domain-btn", "data-domain": d });
      b.appendChild(makeNode("span", "", { className: "obs-pill-count" }));
      ledger.appendChild(b);
    });
    ["both", "evidence", "tripwire"].forEach((v) => {
      ledger.appendChild(makeNode("button", "", { className: "obs-view-btn", "data-view": v }));
    });
    ledger.appendChild(makeNode("p", "obs-ledger-status"));

    const c1 = makeNode("article", "", {
      className: "obs-signpost-card",
      "data-signpost": "sp_sensor_vault",
      "data-domain": "sensor",
      "data-prior": "0.60"
    });
    c1.appendChild(makeNode("span", "", { className: "obs-sp-domain", textContent: "Trusted sensors & local vaults" }));
    c1.appendChild(makeNode("h3", "", { textContent: "Multi-sensor vault milestone" }));
    c1.appendChild(makeNode("div", "", { className: "obs-evidence-block" }));
    c1.appendChild(makeNode("div", "", { className: "obs-tripwire-block" }));

    const c2 = makeNode("article", "", {
      className: "obs-signpost-card",
      "data-signpost": "sp_horizon_eval",
      "data-domain": "horizon",
      "data-prior": "0.50"
    });
    c2.appendChild(makeNode("h3", "", { textContent: "Long-horizon audit milestone" }));
    ledger.appendChild(c1);
    ledger.appendChild(c2);

    [0.25, 0.5, 0.8].forEach((p) => {
      ledger.appendChild(makeNode("button", "", { className: "obs-brier-prob-btn", "data-prob": String(p) }));
    });
    [1, 0].forEach((o) => {
      ledger.appendChild(makeNode("button", "", { className: "obs-brier-outcome-btn", "data-outcome": String(o) }));
    });
    ledger.appendChild(makeNode("div", "obs-brier-slider-slot"));
    ledger.appendChild(makeNode("div", "obs-brier-marker"));
    ledger.appendChild(makeNode("span", "obs-brier-score-val"));
    ledger.appendChild(makeNode("p", "obs-brier-readout"));
  },
  ({ nodesById, getSearch }) => {
    const score = nodesById["obs-brier-score-val"].textContent;
    const status = nodesById["obs-ledger-status"].textContent;
    const gapBadge = nodesById["ex-oversight-gap"].querySelector(".og-status-badge").textContent;
    const hydratedSearch = getSearch();
    nodesById["obs-reset-btn"].dispatch("click");
    return {
      score,
      status,
      gapBadge,
      hydratedSearch,
      afterResetSearch: getSearch(),
      afterResetScore: nodesById["obs-brier-score-val"].textContent,
      afterResetGapBadge: nodesById["ex-oversight-gap"].querySelector(".og-status-badge").textContent
    };
  }
);

// 3. Protocol Inspector scenario
const piResult = runScenario(
  "/labs/protocol-inspector/",
  "?layer=actuator_interlock&faults=capability_lease:use_expired_lease;actuator_interlock:drop_relay_heartbeat,unknown_injected_token",
  ({ makeNode }) => {
    const sb = makeNode("section", "pi-sandbox");
    const bar = makeNode("div", "pi-layer-bar");
    [
      "capability_lease",
      "provenance_receipt",
      "actuator_interlock",
      "cooperative_clearing",
      "sensor_vault_boundary",
      "checkout_mandate"
    ].forEach((lid) => {
      bar.appendChild(makeNode("button", "btn-" + lid, { className: "pi-layer-btn", "data-layer": lid }));
      makeNode("rect", "pi-svg-box-" + lid);
      makeNode("rect", "pi-svg-pill-" + lid);
      makeNode("text", "pi-svg-status-" + lid);
    });
    sb.appendChild(bar);
    sb.appendChild(makeNode("p", "pi-layer-eyebrow"));
    sb.appendChild(makeNode("h2", "pi-layer-title"));
    sb.appendChild(makeNode("p", "pi-layer-summary"));
    const ctrlBox = makeNode("div", "pi-controls-box");
    ctrlBox.appendChild(makeNode("div", "pi-fault-list"));
    const foot = makeNode("div", "pi-controls-foot");
    foot.appendChild(makeNode("span", "pi-fault-count"));
    foot.appendChild(makeNode("button", "pi-reset-btn"));
    ctrlBox.appendChild(foot);
    sb.appendChild(ctrlBox);
    sb.appendChild(makeNode("span", "pi-overall-badge"));
    sb.appendChild(makeNode("ul", "pi-scorecard-list"));
    sb.appendChild(makeNode("div", "pi-protection-readout"));
    sb.appendChild(makeNode("p", "pi-failed-id-line"));
    sb.appendChild(makeNode("p", "pi-protection-text"));
    sb.appendChild(makeNode("code", "pi-json-code"));
    sb.appendChild(makeNode("span", "pi-envelope-badge"));
  },
  ({ nodesById, getSearch, getFocused }) => {
    const title = nodesById["pi-layer-title"].textContent;
    const badge = nodesById["pi-overall-badge"].textContent;
    const leaseSvgStatus = nodesById["pi-svg-status-capability_lease"].textContent;
    const hydratedSearch = getSearch();
    nodesById["btn-actuator_interlock"].dispatch("keydown", { key: "ArrowRight" });
    const focusedAfterArrow = getFocused() ? getFocused().id : "";
    nodesById["pi-reset-all-btn"].dispatch("click");
    return {
      title,
      badge,
      leaseSvgStatus,
      hydratedSearch,
      focusedAfterArrow,
      afterResetSearch: getSearch(),
      afterResetTitle: nodesById["pi-layer-title"].textContent
    };
  }
);

// 4. Sensor & Diary Wind Tunnel scenario
const simResult = runScenario(
  "/labs/sensor-boundary/",
  "?preset=naive",
  ({ makeNode }) => {
    const panel = makeNode("section", "sim-panel-sensor");
    const presets = makeNode("div", "sim-presets");
    ["naive", "partial", "default"].forEach((pk) => {
      presets.appendChild(makeNode("button", "sim-btn-" + pk, { className: "sim-preset-btn", "data-preset": pk }));
    });
    panel.appendChild(presets);
    panel.appendChild(makeNode("input", "sim-sensor-channels", { value: "3" }));
    panel.appendChild(makeNode("input", "sim-sensor-spot", { value: "80" }));
    panel.appendChild(makeNode("input", "sim-sensor-lineages", { value: "4" }));
    panel.appendChild(makeNode("input", "sim-sensor-window", { value: "100" }));
    panel.appendChild(makeNode("output", "sim-sensor-channels-out"));
    panel.appendChild(makeNode("output", "sim-sensor-spot-out"));
    panel.appendChild(makeNode("output", "sim-sensor-lineages-out"));
    panel.appendChild(makeNode("output", "sim-sensor-window-out"));
    panel.appendChild(makeNode("strong", "sim-p3-kpi-fail"));
    panel.appendChild(makeNode("strong", "sim-p3-kpi-diary"));
    panel.appendChild(makeNode("strong", "sim-p3-kpi-bias"));
    panel.appendChild(makeNode("strong", "sim-p3-kpi-escrow"));
    panel.appendChild(makeNode("div", "sim-p3-readout"));
    panel.appendChild(makeNode("p", "sim-p3-status-text"));
    for (let i = 0; i < 6; i++) {
      makeNode("rect", "sim-p3-bar-" + i);
      makeNode("text", "sim-p3-val-" + i);
      makeNode("rect", "sim-p3-m-bar-" + i);
      makeNode("text", "sim-p3-m-val-" + i);
    }
  },
  ({ nodesById, getSearch, getFocused }) => {
    const naiveKpi = nodesById["sim-p3-kpi-fail"].textContent;
    const naiveSearch = getSearch();
    nodesById["sim-sensor-channels"].value = "2";
    nodesById["sim-sensor-spot"].value = "40";
    nodesById["sim-sensor-channels"].dispatch("input");
    const customSearch = getSearch();
    nodesById["sim-btn-naive"].dispatch("keydown", { key: "ArrowRight" });
    const focusedAfterArrow = getFocused() ? getFocused().id : "";
    nodesById["sim-reset-btn"].dispatch("click");
    return {
      naiveKpi,
      naiveSearch,
      customSearch,
      focusedAfterArrow,
      afterResetSearch: getSearch(),
      afterResetKpi: nodesById["sim-p3-kpi-fail"].textContent
    };
  }
);

console.log(JSON.stringify({ shResult, obsResult, piResult, simResult }));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(SITE_JS)],
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(proc.returncode, 0, f"Node DOM harness failed: {proc.stderr}")
        out = json.loads(proc.stdout.strip())

        # Verify Shared Horizon
        sh = out["shResult"]
        self.assertIn("Showing 1 of 1 matching records", sh["hydratedStatus"])
        self.assertEqual(sh["hydratedMode"], "brief")
        self.assertIn("grade=B", sh["hydratedSearch"])
        self.assertIn("role=alignment_safety", sh["hydratedSearch"])
        self.assertIn("view=brief", sh["hydratedSearch"])
        self.assertIn("Shareable link", sh["copyMsg"])
        self.assertEqual(sh["afterResetSearch"], "")
        self.assertIn("Showing 3 of 3 matching records", sh["afterResetStatus"])

        # Verify Observatory
        obs = out["obsResult"]
        self.assertEqual(obs["score"], "0.64")
        self.assertEqual(obs["gapBadge"], "Stage 3 (Days):")
        self.assertIn("1 candidate signpost", obs["status"])
        self.assertIn("Evidence today only", obs["status"])
        self.assertIn("domain=sensor", obs["hydratedSearch"])
        self.assertIn("signpost=sp_sensor_vault", obs["hydratedSearch"])
        self.assertIn("prob=80", obs["hydratedSearch"])
        self.assertIn("outcome=0", obs["hydratedSearch"])
        self.assertEqual(obs["afterResetSearch"], "")
        self.assertEqual(obs["afterResetScore"], "0.12")
        self.assertEqual(obs["afterResetGapBadge"], "Overview:")

        # Verify Protocol Inspector
        pi = out["piResult"]
        self.assertIn("interlock", pi["title"].lower())
        self.assertIn("BLOCKED", pi["badge"])
        self.assertIn("BLOCKED", pi["leaseSvgStatus"])
        self.assertIn("layer=actuator_interlock", pi["hydratedSearch"])
        self.assertIn("capability_lease%3Ause_expired_lease", pi["hydratedSearch"])
        self.assertIn("actuator_interlock%3Adrop_relay_heartbeat", pi["hydratedSearch"])
        self.assertNotIn("unknown_injected_token", pi["hydratedSearch"])
        self.assertEqual(pi["focusedAfterArrow"], "btn-cooperative_clearing")
        self.assertEqual(pi["afterResetSearch"], "")
        self.assertIn("lease", pi["afterResetTitle"].lower())

        # Verify Sensor & Diary Wind Tunnel
        sim = out["simResult"]
        self.assertIn("81.9% vs 81.9%", sim["naiveKpi"])
        self.assertEqual(sim["naiveSearch"], "?preset=naive")
        self.assertIn("channels=2", sim["customSearch"])
        self.assertIn("spot=40", sim["customSearch"])
        self.assertEqual(sim["focusedAfterArrow"], "sim-btn-partial")
        self.assertEqual(sim["afterResetSearch"], "")
        self.assertIn("0.05% vs 81.9%", sim["afterResetKpi"])


if __name__ == "__main__":
    unittest.main()
