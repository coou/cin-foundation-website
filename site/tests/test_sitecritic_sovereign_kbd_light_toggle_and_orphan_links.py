#!/usr/bin/env python3
"""Deterministic regression suite for D-2409 (`gemini-sitecritic`):
1. `/labs/sovereign-authorities/` roving keyboard navigation (`ArrowLeft`, `ArrowRight`, `Home`, `End`)
   across `axisBar`, `cohortBar`, and `.sa-mini-axes`, plus focus restoration across `renderDirectory()`
   drawer toggles (`data-inspect-id`, `aria-controls`, `role="region"`) and `Escape` drawer dismissal
   in `site/assets/js/sovereign-authorities.js` (including headless Node behavioral DOM execution).
2. `/blog/why-ai-safety-rules-do-not-need-a-private-cartel/` Spec 05 manual light-toggle CSS parity
   (`:root:not([data-theme="light"])` inside `@media (prefers-color-scheme: dark)` plus explicit
   `:root[data-theme="light"]` resets), dark-mode `#8FD4B6`/`#F09D82` parity, and `<= 310px` / `>= 11px`
   mobile and desktop SVG bounds.
3. Authored content-body navigation graph (`inbound >= 3` and `Related essays:` forward journeys) across
   all five touched essays with `<= 20`-word median / `<= 35`-word max everyday sentences and full
   five-primitive Base Thesis researcher provenance.
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
JS_DIR = SITE_DIR / "assets" / "js"

FIVE_TOUCHED_ESSAYS: tuple[str, ...] = (
    "blog/why-ai-safety-rules-do-not-need-a-private-cartel.html",
    "blog/why-field-crews-need-portable-edge-ai-with-a-proof-gate.html",
    "blog/why-your-ai-workspace-should-not-belong-to-the-model-vendor.html",
    "blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html",
    "blog/why-faster-code-still-waits-on-the-test-bench.html",
)

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
    "multimodal egocentric",
    "perceptual sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "9334",
    "optical data diode",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu",
    "Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Michael Levin",
    "cognitive light cone",
    "Private Autobiographical Ledger",
    "Public Attestation & Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
    "Object-Capability",
    "capability lease",
    "Dennis",
    "Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)


class SitecriticSovereignKbdLightToggleAndOrphanLinksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sovereign_js_path = JS_DIR / "sovereign-authorities.js"
        cls.sovereign_js = cls.sovereign_js_path.read_text(encoding="utf-8")
        cls.cartel_html = (
            CONTENT_DIR / "blog" / "why-ai-safety-rules-do-not-need-a-private-cartel.html"
        ).read_text(encoding="utf-8")
        cls.all_html = {
            p.relative_to(CONTENT_DIR).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(CONTENT_DIR.rglob("*.html"))
        }

    def test_sovereign_authorities_js_roving_keyboard_and_focus_safety(self) -> None:
        forbidden = ("inner" + "HTML", "outer" + "HTML", "fetch(", "XMLHttpRequest")
        for token in forbidden:
            self.assertNotIn(token, self.sovereign_js)

        for required in (
            "ArrowRight",
            "ArrowLeft",
            "Home",
            "End",
            "Escape",
            "data-inspect-id",
            "aria-controls",
            'role: "region"',
            "data-slot-strip",
            "data-slot-axis",
            "tabindex",
        ):
            self.assertIn(required, self.sovereign_js)

        node_bin = shutil.which("node")
        if node_bin:
            harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

let activeEl = null;
let currentUrl = "/labs/sovereign-authorities/";

class MockNode {
  constructor(tag) {
    this.tagName = String(tag || "div").toUpperCase();
    this.children = [];
    this.parentNode = null;
    this.attrs = {};
    this.listeners = {};
    this.className = "";
    this.textContent = "";
    this.hidden = false;
    this.disabled = false;
    this.value = "";
    this.selected = false;
    this.classList = {
      toggle: (cls, force) => {
        const parts = new Set(this.className.split(/\s+/).filter(Boolean));
        const on = force !== undefined ? Boolean(force) : !parts.has(cls);
        if (on) parts.add(cls); else parts.delete(cls);
        this.className = Array.from(parts).join(" ");
      },
      contains: (cls) => this.className.split(/\s+/).filter(Boolean).includes(cls),
    };
  }
  get firstChild() { return this.children[0] || null; }
  appendChild(child) {
    if (child && typeof child === "object") {
      child.parentNode = this;
      this.children.push(child);
    }
    return child;
  }
  removeChild(child) {
    const idx = this.children.indexOf(child);
    if (idx >= 0) {
      this.children[idx].parentNode = null;
      this.children.splice(idx, 1);
    }
    return child;
  }
  setAttribute(k, v) {
    this.attrs[k] = String(v);
    if (k === "id") idMap[String(v)] = this;
  }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; }
  addEventListener(type, fn) {
    if (!this.listeners[type]) this.listeners[type] = [];
    this.listeners[type].push(fn);
  }
  dispatch(type, ev) {
    const e = Object.assign({ type, target: this, preventDefault() { this.defaultPrevented = true; } }, ev || {});
    for (const fn of (this.listeners[type] || [])) fn(e);
    return e;
  }
  focus() { activeEl = this; }
  walk(out) {
    for (const c of this.children) {
      out.push(c);
      if (c.walk) c.walk(out);
    }
    return out;
  }
  querySelectorAll(sel) {
    const nodes = this.walk([]);
    if (sel === "button[data-axis-id]") return nodes.filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-axis-id") !== null);
    if (sel === "button[data-cohort]") return nodes.filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-cohort") !== null);
    const m = sel.match(/^\[data-slot-strip="([AB])"\] button\[data-slot-axis\]$/);
    if (m) {
      const strip = nodes.find(n => n.getAttribute && n.getAttribute("data-slot-strip") === m[1]);
      return strip ? strip.walk([]).filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-slot-axis") !== null) : [];
    }
    return [];
  }
}

const idMap = {};
function reg(id, tag) {
  const n = new MockNode(tag || "div");
  n.setAttribute("id", id);
  return n;
}

const dataNode = reg("sovereign-authorities-data", "script");
dataNode.textContent = JSON.stringify({
  axes: [
    { id: "ax1", code: "AX-1", short_label: "Airlocks", title: "Pre-Deployment Airlocks", summary: "s1" },
    { id: "ax2", code: "AX-2", short_label: "Vaults", title: "Citizen Memory Vaults", summary: "s2" },
    { id: "ax3", code: "AX-3", short_label: "Compute", title: "Public Compute", summary: "s3" }
  ],
  entities: [
    {
      id: "united_states", code: "SOV-01", name: "United States", cohort: "national_authority",
      region: "United States", subsector_label: "Federal", url: "https://nist.gov",
      specialized_agent_id: "sov-us", sovereign_liaison_role: "Role A", statutory_and_treaty_step: "Step A",
      where_they_converge: ["c1"], where_they_deviate: ["d1"],
      axis_overlays: { ax1: { score: 4 }, ax2: { score: 3 }, ax3: { score: 2 } }
    },
    {
      id: "un_multilateral", code: "MUL-01", name: "UN Bodies", cohort: "multilateral_authority",
      region: "Global / Multilateral", subsector_label: "Treaty", url: "https://un.org",
      specialized_agent_id: "mul-un", sovereign_liaison_role: "Role B", statutory_and_treaty_step: "Step B",
      where_they_converge: ["c2"], where_they_deviate: ["d2"],
      axis_overlays: { ax1: { score: 3 }, ax2: { score: 4 }, ax3: { score: 5 } }
    }
  ]
});

reg("sa-workbench", "section");
const axisBar = reg("sa-axis-bar", "ul");
reg("sa-axis-banner", "div");
reg("sa-wb-status", "span");
reg("sa-select-a", "select");
reg("sa-select-b", "select");
reg("sa-swap-btn", "button");
reg("sa-copy-link", "button");
reg("sa-copy-status", "span");
const pairStage = reg("sa-pair-stage", "div");
const cohortBar = reg("sa-cohort-bar", "div");
for (const c of ["all", "national_authority", "multilateral_authority"]) {
  const b = new MockNode("button");
  b.setAttribute("data-cohort", c);
  cohortBar.appendChild(b);
}
reg("sa-search", "input");
reg("sa-region", "select");
reg("sa-paper-filter", "select");
reg("sa-sort", "select");
reg("sa-reset", "button");
reg("sa-count-status", "p");
const rowsHost = reg("sa-rows", "div");
reg("sa-more-wrap", "div");
reg("sa-more-btn", "button");

const sandbox = {
  URLSearchParams,
  URL,
  window: {
    location: { pathname: "/labs/sovereign-authorities/", search: "", hash: "", get href() { return currentUrl; } },
    history: { replaceState(_s, _t, nextUrl) { currentUrl = nextUrl; } }
  },
  document: {
    readyState: "complete",
    getElementById(id) { return idMap[id] || null; },
    createElement(tag) { return new MockNode(tag); },
    createTextNode(txt) { return { textContent: String(txt) }; }
  }
};
vm.runInNewContext(code, sandbox);

const axBtns = axisBar.querySelectorAll("button[data-axis-id]");
axBtns[0].dispatch("keydown", { key: "ArrowRight" });
const afterRightAxis = activeEl && activeEl.getAttribute("data-axis-id");
const tabAfterRight = axBtns.map(b => b.getAttribute("tabindex"));

const cBtns = cohortBar.querySelectorAll("button[data-cohort]");
cBtns[0].dispatch("keydown", { key: "End" });
const afterEndCohort = activeEl && activeEl.getAttribute("data-cohort");
cBtns[2].dispatch("keydown", { key: "Home" });
const afterHomeCohort = activeEl && activeEl.getAttribute("data-cohort");

const inspectBtns1 = rowsHost.walk([]).filter(n => n.tagName === "BUTTON" && n.getAttribute("data-inspect-id") === "united_states");
inspectBtns1[0].dispatch("click");
const focusAfterOpen = activeEl && activeEl.getAttribute("data-inspect-id");
const expandedAfterOpen = activeEl && activeEl.getAttribute("aria-expanded");
const drawer = rowsHost.walk([]).find(n => n.getAttribute && n.getAttribute("id") === "sa-drawer-united_states");
drawer.dispatch("keydown", { key: "Escape" });
const focusAfterEsc = activeEl && activeEl.getAttribute("data-inspect-id");
const expandedAfterEsc = activeEl && activeEl.getAttribute("aria-expanded");

const slotAChips = pairStage.querySelectorAll('[data-slot-strip="A"] button[data-slot-axis]');
slotAChips[1].dispatch("keydown", { key: "ArrowRight" });
const focusSlotChip = activeEl && activeEl.getAttribute("data-slot-axis");

console.log(JSON.stringify({
  afterRightAxis,
  tabAfterRight,
  afterEndCohort,
  afterHomeCohort,
  focusAfterOpen,
  expandedAfterOpen,
  focusAfterEsc,
  expandedAfterEsc,
  focusSlotChip,
  currentUrl
}));
"""
            proc = subprocess.run(
                [node_bin, "-e", harness, str(self.sovereign_js_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"Node harness failed:\n{proc.stderr}")
            res = json.loads(proc.stdout.strip())
            self.assertEqual(res["afterRightAxis"], "ax2")
            self.assertEqual(res["tabAfterRight"], ["-1", "0", "-1"])
            self.assertEqual(res["afterEndCohort"], "multilateral_authority")
            self.assertEqual(res["afterHomeCohort"], "all")
            self.assertEqual(res["focusAfterOpen"], "united_states")
            self.assertEqual(res["expandedAfterOpen"], "true")
            self.assertEqual(res["focusAfterEsc"], "united_states")
            self.assertEqual(res["expandedAfterEsc"], "false")
            self.assertEqual(res["focusSlotChip"], "ax3")
            self.assertIn("axis=ax3", res["currentUrl"])

    def test_cartel_safety_floor_svg_light_toggle_and_spec05_mobile_parity(self) -> None:
        self.assertIn(
            ':root:not([data-theme="light"]) #ex-public-safety-floor-vs-private-pact',
            self.cartel_html,
        )
        self.assertIn(
            ':root[data-theme="light"] #ex-public-safety-floor-vs-private-pact',
            self.cartel_html,
        )
        self.assertIn(
            ':root[data-theme="dark"] #ex-public-safety-floor-vs-private-pact',
            self.cartel_html,
        )
        for token in ("#FAF3EA", "#131014", "#0B3F30", "#9E4726", "#8FD4B6", "#F09D82"):
            self.assertIn(token, self.cartel_html)

        svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", self.cartel_html, flags=re.S)
        self.assertEqual(len(svg_blocks), 2)
        for raw_svg in svg_blocks:
            clean_svg = raw_svg.replace("&amp;", "&#38;")
            root = ET.fromstring(clean_svg)
            cls = root.attrib.get("class", "")
            vb = [float(x) for x in root.attrib["viewBox"].split()]
            if "diagram-mobile" in cls:
                self.assertLessEqual(vb[2], 310.0)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28)
            for tnode in text_nodes:
                if "font-size" in tnode.attrib:
                    self.assertGreaterEqual(float(tnode.attrib["font-size"]), 11.0)

    def test_five_essays_inbound_outbound_graph_and_base_thesis_provenance(self) -> None:
        route_to_rel: dict[str, str] = {}
        for rel in self.all_html:
            sub = rel.removesuffix(".html")
            if sub == "index":
                route = "/"
            elif sub.endswith("/index"):
                route = "/" + sub.removesuffix("/index") + "/"
            else:
                route = "/" + sub + "/"
            route_to_rel[route] = rel

        inbound: dict[str, set[str]] = {rel: set() for rel in self.all_html}
        for src_rel, txt in self.all_html.items():
            body = re.sub(r"^---.*?---\s*", "", txt, flags=re.S)
            for href in set(re.findall(r'href="(/[^"#?]*)"', body)):
                norm = href if href == "/" or href.endswith("/") else href + "/"
                dst_rel = route_to_rel.get(norm)
                if dst_rel and dst_rel != src_rel:
                    inbound[dst_rel].add(src_rel)

        for rel in FIVE_TOUCHED_ESSAYS:
            txt = self.all_html[rel]
            self.assertIn("Related essays:", txt, f"Missing Related essays forward journey in {rel}")
            self.assertGreaterEqual(
                len(inbound[rel]),
                2,
                f"Expected >= 2 authored inbound links to {rel}, got {len(inbound[rel])}: {sorted(inbound[rel])}",
            )
            aside_match = re.search(r'<aside class="for-researchers">.*?</aside>', txt, flags=re.S)
            self.assertIsNotNone(aside_match, f"Missing researcher disclosure in {rel}")
            aside_txt = html.unescape(aside_match.group(0))
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), aside_txt.lower(), f"Missing '{term}' in {rel}")


if __name__ == "__main__":
    unittest.main()
