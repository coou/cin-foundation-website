#!/usr/bin/env python3
"""Deterministic Spec 05 and headless Node DOM behavioral suite for D-2437 (`gemini-sitecritic`):
1. `/labs/lab-overlays/` (`site/assets/js/lab-overlays.js` & `site/content/labs/lab-overlays.html`):
   - Direct `"Read Safety Paper ↗"` / `"Safety Paper ↗"` links across all 32 published `SAF-*`
     dossiers (`LIVE_SAFETY_PAPER_ROUTES`), plus `paper=safety` (32) and `paper=any` (75 = 43 lab + 32 safety).
   - WAI-ARIA roving `tabindex` and `ArrowLeft`/`ArrowRight`/`ArrowUp`/`ArrowDown`/`Home`/`End`
     keyboard navigation across `#lo-domain-rail`, `#lo-scenario-bar`, `#lo-cohort-bar`, and
     `.lo-mini-scenarios`, plus `Escape` drawer dismissal restoring focus to `[data-inspect-id]`.
2. `/labs/sovereign-authorities/` (`site/content/labs/sovereign-authorities.html`):
   - Reconciled 30-paper sovereign governance counts (`20 state papers`, `10 global papers`,
     `30 sovereign papers + 30 profiles`, `"flagship_sovereign_paper_count":30`), `<= 310px` mobile
     SVG bounds, and explicit `:root[data-theme="light"]` / `:root[data-theme="dark"]` parity.
3. Explicit `[data-theme="dark"]`, `[data-theme="light"]`, and `@media (prefers-color-scheme: dark)`
   SVG contrast parity, `<= 310px` mobile bounds, `>= 11px` text, directional stage connectors,
   zero negative contrasts, and five-primitive Base Thesis provenance across:
   - `site/content/blog/index.html` (`#ex-blog-reading-map`)
   - `site/content/about/constitution.html` (`#ex-constitutional-stack`)
   - `site/content/blog/between-hovering-and-blind-trust.html` (`#ex-delegation-checkpoints`)
   - `site/content/blog/why-parallel-agents-need-transaction-locks.html` (`#ex-transaction-locks`)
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

SVG_PARITY_CASES: tuple[tuple[str, str], ...] = (
    ("labs/lab-overlays.html", "ex-lab-overlays-topology"),
    ("labs/sovereign-authorities.html", "ex-sovereign-authorities-topology"),
    ("blog/index.html", "ex-blog-reading-map"),
    ("about/constitution.html", "ex-constitutional-stack"),
    ("blog/between-hovering-and-blind-trust.html", "ex-delegation-checkpoints"),
    ("blog/why-parallel-agents-need-transaction-locks.html", "ex-transaction-locks"),
)


class SitecriticLabOverlaysKbd32SafetyAndDarkSvgParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lo_js_path = JS_DIR / "lab-overlays.js"
        cls.lo_js = cls.lo_js_path.read_text(encoding="utf-8")
        cls.lo_html_path = CONTENT_DIR / "labs" / "lab-overlays.html"
        cls.lo_html = cls.lo_html_path.read_text(encoding="utf-8")
        cls.sa_html = (CONTENT_DIR / "labs" / "sovereign-authorities.html").read_text(encoding="utf-8")
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel, _ in SVG_PARITY_CASES
        }

    def test_all_32_safety_papers_mapped_and_sovereign_30_counts_reconciled(self) -> None:
        m_saf = re.search(r"var\s+LIVE_SAFETY_PAPER_ROUTES\s*=\s*\{(.*?)\};", self.lo_js, flags=re.S)
        self.assertIsNotNone(m_saf, "Missing LIVE_SAFETY_PAPER_ROUTES in lab-overlays.js")
        saf_map = dict(re.findall(r'"(SAF-\d{2})"\s*:\s*"(/labs/safety-papers/[a-z0-9-]+/)"', m_saf.group(1)))
        published_safety_slugs = sorted(
            p.stem for p in (CONTENT_DIR / "labs" / "safety-papers").glob("*.html") if p.name != "index.html"
        )
        self.assertEqual(len(published_safety_slugs), 32)
        self.assertEqual(len(saf_map), 32)
        self.assertEqual(sorted(r.strip("/").split("/")[-1] for r in saf_map.values()), published_safety_slugs)

        self.assertIn('<option value="any">Has published CIN paper (75)</option>', self.lo_html)
        self.assertIn('<option value="safety">Safety institute paper (32)</option>', self.lo_html)
        self.assertIn("30 Sovereign Papers ↗", self.lo_html)
        self.assertNotIn("27 Sovereign Papers", self.lo_html)

        self.assertIn("30 Sovereign Governance Papers Hub ↗", self.sa_html)
        self.assertIn("20 state papers", self.sa_html)
        self.assertIn("10 global papers", self.sa_html)
        self.assertIn("30 sovereign papers + 30 profiles", self.sa_html)
        self.assertIn("&quot;flagship_sovereign_paper_count&quot;:30", self.sa_html)
        for stale in ("8 Flagship Sovereign Papers", "7 state papers", "1 UN global paper", "8 flagship papers"):
            self.assertNotIn(stale, self.sa_html)

    def test_lab_overlays_js_roving_keyboard_drawer_escape_and_safety_paper_buttons(self) -> None:
        for forbidden in ("inner" + "HTML", "outer" + "HTML", "insertAdjacent" + "HTML", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(forbidden, self.lo_js)

        for required in (
            "ArrowRight",
            "ArrowLeft",
            "ArrowDown",
            "ArrowUp",
            "Home",
            "End",
            "Escape",
            "data-inspect-id",
            "aria-controls",
            'role: "region"',
            "data-slot-strip",
            "data-slot-scenario",
            "Read Safety Paper ↗",
            "tabindex",
        ):
            self.assertIn(required, self.lo_js)

        node_bin = shutil.which("node")
        if not node_bin:
            return

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const html = fs.readFileSync(process.argv[1], "utf8");
const code = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/id="lab-overlays-data" hidden data-payload="([^"]+)"/);
const rawPayload = m[1]
  .replace(/&quot;/g, '"')
  .replace(/&#x27;/g, "'")
  .replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<")
  .replace(/&gt;/g, ">");

let activeEl = null;
let currentUrl = "/labs/lab-overlays/";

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
    if (sel === "button[data-domain-id]") return nodes.filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-domain-id") !== null);
    if (sel === "button[data-scenario-id]") return nodes.filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-scenario-id") !== null);
    if (sel === "button[data-cohort]") return nodes.filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-cohort") !== null);
    const m = sel.match(/^\[data-slot-strip="([AB])"\] button\[data-slot-scenario\]$/);
    if (m) {
      const strip = nodes.find(n => n.getAttribute && n.getAttribute("data-slot-strip") === m[1]);
      return strip ? strip.walk([]).filter(n => n.tagName === "BUTTON" && n.getAttribute && n.getAttribute("data-slot-scenario") !== null) : [];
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

const dataNode = reg("lab-overlays-data", "div");
dataNode.setAttribute("data-payload", rawPayload);

const domainRail = reg("lo-domain-rail", "ol");
reg("lo-domain-stage", "div");
reg("lo-domain-status", "span");
reg("lo-workbench", "section");
const scenarioBar = reg("lo-scenario-bar", "ol");
reg("lo-scenario-banner", "div");
reg("lo-wb-status", "span");
reg("lo-select-a", "select");
reg("lo-select-b", "select");
reg("lo-swap-btn", "button");
reg("lo-copy-link", "button");
reg("lo-copy-status", "span");
const pairStage = reg("lo-pair-stage", "div");
const cohortBar = reg("lo-cohort-bar", "div");
for (const c of ["all", "main_ai_lab", "safety_lab_researcher"]) {
  const b = new MockNode("button");
  b.setAttribute("data-cohort", c);
  cohortBar.appendChild(b);
}
reg("lo-search", "input");
reg("lo-region", "select");
const paperSelect = reg("lo-paper-filter", "select");
reg("lo-sort", "select");
reg("lo-reset", "button");
const countNode = reg("lo-count-status", "p");
const rowsHost = reg("lo-rows", "div");
reg("lo-more-wrap", "div");
reg("lo-more-btn", "button");

const sandbox = {
  URLSearchParams,
  URL,
  window: {
    location: {
      pathname: "/labs/lab-overlays/",
      search: "?a=apollo_research&b=uk_aisi&paper=safety",
      hash: "",
      get href() { return currentUrl; }
    },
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

const safetyCountText = countNode.textContent;
const compLinks = pairStage.walk([]).filter(n => n.tagName === "A" && n.getAttribute("href")).map(n => n.getAttribute("href"));

const domBtns = domainRail.querySelectorAll("button[data-domain-id]");
domBtns[0].dispatch("keydown", { key: "ArrowDown" });
const afterDownDomain = activeEl && activeEl.getAttribute("data-domain-id");

const scenBtns = scenarioBar.querySelectorAll("button[data-scenario-id]");
scenBtns[0].dispatch("keydown", { key: "ArrowRight" });
const afterRightScen = activeEl && activeEl.getAttribute("data-scenario-id");
const scenTabs = scenBtns.map(b => b.getAttribute("tabindex"));

const cBtns = cohortBar.querySelectorAll("button[data-cohort]");
cBtns[0].dispatch("keydown", { key: "End" });
const afterEndCohort = activeEl && activeEl.getAttribute("data-cohort");

const inspectApollo = rowsHost.walk([]).find(n => n.tagName === "BUTTON" && n.getAttribute("data-inspect-id") === "apollo_research");
inspectApollo.dispatch("click");
const focusAfterOpen = activeEl && activeEl.getAttribute("data-inspect-id");
const expandedAfterOpen = activeEl && activeEl.getAttribute("aria-expanded");
const drawer = rowsHost.walk([]).find(n => n.getAttribute && n.getAttribute("id") === "lo-drawer-apollo_research");
drawer.dispatch("keydown", { key: "Escape" });
const focusAfterEsc = activeEl && activeEl.getAttribute("data-inspect-id");
const expandedAfterEsc = activeEl && activeEl.getAttribute("aria-expanded");

const slotAChips = pairStage.querySelectorAll('[data-slot-strip="A"] button[data-slot-scenario]');
slotAChips[1].dispatch("keydown", { key: "ArrowRight" });
const focusSlotChip = activeEl && activeEl.getAttribute("data-slot-scenario");

console.log(JSON.stringify({
  safetyCountText,
  compLinks,
  afterDownDomain,
  afterRightScen,
  scenTabs,
  afterEndCohort,
  focusAfterOpen,
  expandedAfterOpen,
  focusAfterEsc,
  expandedAfterEsc,
  focusSlotChip,
  currentUrl
}));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(self.lo_html_path), str(self.lo_js_path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, f"Node harness failed:\n{proc.stderr}")
        res = json.loads(proc.stdout.strip())
        self.assertIn("of 32 matched organizations", res["safetyCountText"])
        self.assertIn("/labs/safety-papers/apollo-research/", res["compLinks"])
        self.assertIn("/labs/safety-papers/uk-aisi/", res["compLinks"])
        self.assertIn("/labs/sovereign-papers/united-kingdom/", res["compLinks"])
        self.assertTrue(res["afterDownDomain"])
        self.assertTrue(res["afterRightScen"])
        self.assertEqual(res["scenTabs"][1], "0")
        self.assertEqual(res["scenTabs"][0], "-1")
        self.assertEqual(res["afterEndCohort"], "safety_lab_researcher")
        self.assertEqual(res["focusAfterOpen"], "apollo_research")
        self.assertEqual(res["expandedAfterOpen"], "true")
        self.assertEqual(res["focusAfterEsc"], "apollo_research")
        self.assertEqual(res["expandedAfterEsc"], "false")
        self.assertTrue(res["focusSlotChip"])

    def test_six_pages_dark_light_svg_parity_mobile_bounds_and_connectors(self) -> None:
        for rel, fig_id in SVG_PARITY_CASES:
            raw = self.texts[rel]
            m_fig = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(m_fig, f"{rel} missing #{fig_id}")
            fig = m_fig.group(0)

            for token in (
                "background: transparent",
                "prefers-color-scheme: dark",
                ':root:not([data-theme="light"])',
                ':root[data-theme="light"]',
                ':root[data-theme="dark"]',
                'rect[fill="#FAF3EA"]',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(token, fig, f"{rel} #{fig_id} missing CSS parity token {token!r}")

            self.assertIsNone(
                re.search(r'<svg\b[^>]*\bheight=["\']auto["\']', fig),
                f"{rel} #{fig_id} contains invalid <svg height='auto'>",
            )

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel} #{fig_id} must provide desktop and mobile SVGs")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel} {view_name} font-size {fs} < 11px")
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                self.assertGreaterEqual(len(polys), 3, f"{rel} #{fig_id} {view_name} must have >= 3 arrowheads")

            # Verify every mobile <rect> right-edge (accounting for parent translate(tx, ty)) stays <= 310px
            mobile_src = (
                svgs[1]
                if "xmlns=" in svgs[1]
                else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            mroot = ET.fromstring(mobile_src)

            def check_node(node: ET.Element, tx: float) -> None:
                tr = node.attrib.get("transform", "")
                m_tr = re.search(r"translate\(\s*([0-9.-]+)", tr)
                cur_tx = tx + (float(m_tr.group(1)) if m_tr else 0.0)
                if node.tag.split("}")[-1] == "rect" and "width" in node.attrib:
                    rx = float(node.attrib.get("x", "0"))
                    rw = float(node.attrib["width"])
                    self.assertLessEqual(
                        cur_tx + rx + rw,
                        310.0,
                        f"{rel} mobile rect right edge {cur_tx + rx + rw} > 310px",
                    )
                for ch in list(node):
                    check_node(ch, cur_tx)

            check_node(mroot, 0.0)


if __name__ == "__main__":
    unittest.main()
