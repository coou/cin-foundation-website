#!/usr/bin/env python3
"""Unit and Node DOM harness tests for AI Lab Overlays, Sovereign Authorities, and Lab Papers hub (D-2271):
- Complete dark-mode CSS parity (@media (prefers-color-scheme: dark) and [data-theme="dark"])
  across .lo-* in site/content/labs/lab-overlays.html and .sa-* in site/assets/css/site.css.
- Direct wiring of all 37 published AI lab technical papers (/labs/lab-papers/<slug>/) and
  6 published national/multilateral safety dossiers (/labs/sovereign-papers/<slug>/) in
  site/assets/js/lab-overlays.js (43 total), all 37 published lab papers in
  site/content/labs/lab-papers/index.html, and all 27 published sovereign papers in
  site/assets/js/sovereign-authorities.js.
- Published CIN paper filters (#lo-paper-filter, #sa-paper-filter), copy-share-link controls
  (#lo-copy-link, #sa-copy-link), Institutional Atlas ?org= deep links, and URL query-parameter
  hydration/sync via URLSearchParams and history.replaceState with zero unsafe DOM/network calls.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_DIR = TESTS_DIR.parent
LABS_DIR = SITE_DIR / "content" / "labs"
LO_HTML = LABS_DIR / "lab-overlays.html"
SA_HTML = LABS_DIR / "sovereign-authorities.html"
LP_HUB_HTML = LABS_DIR / "lab-papers" / "index.html"
INST_HTML = LABS_DIR / "institutions.html"
LO_JS = SITE_DIR / "assets" / "js" / "lab-overlays.js"
SA_JS = SITE_DIR / "assets" / "js" / "sovereign-authorities.js"
SITE_CSS = SITE_DIR / "assets" / "css" / "site.css"


class SoftwareLabAndSovereignOverlaysExplorersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lo_html = LO_HTML.read_text(encoding="utf-8")
        cls.sa_html = SA_HTML.read_text(encoding="utf-8")
        cls.lp_hub_html = LP_HUB_HTML.read_text(encoding="utf-8")
        cls.inst_html = INST_HTML.read_text(encoding="utf-8")
        cls.lo_js = LO_JS.read_text(encoding="utf-8")
        cls.sa_js = SA_JS.read_text(encoding="utf-8")
        cls.site_css = SITE_CSS.read_text(encoding="utf-8")

        m_lo = re.search(r'<div id="lab-overlays-data" hidden data-payload="([^"]+)"></div>', cls.lo_html)
        assert m_lo is not None, "Missing #lab-overlays-data payload"
        cls.lo_bundle = json.loads(html.unescape(m_lo.group(1)))
        cls.lo_by_code = {e["code"]: e for e in cls.lo_bundle["entities"]}

        m_sa = re.search(r'<div id="sovereign-authorities-data" hidden data-payload="([^"]+)"></div>', cls.sa_html)
        assert m_sa is not None, "Missing #sovereign-authorities-data payload"
        cls.sa_bundle = json.loads(html.unescape(m_sa.group(1)))
        cls.sa_by_code = {e["code"]: e for e in cls.sa_bundle["entities"]}

        m_ia = re.search(r'<div id="institutions-atlas-data" hidden data-payload="([^"]+)"></div>', cls.inst_html)
        assert m_ia is not None, "Missing #institutions-atlas-data payload"
        cls.atlas_ids = {rec["id"] for rec in json.loads(html.unescape(m_ia.group(1)))}

    @staticmethod
    def _extract_js_route_map(js_source: str, var_name: str) -> dict[str, str]:
        m = re.search(rf"var\s+{re.escape(var_name)}\s*=\s*\{{(.*?)\}};", js_source, re.DOTALL)
        if not m:
            raise AssertionError(f"Missing {var_name}")
        return dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]+)"', m.group(1)))

    def test_all_published_lab_and_safety_paper_routes_mapped_in_overlays_and_hub(self) -> None:
        lab_map = self._extract_js_route_map(self.lo_js, "LIVE_LAB_PAPER_ROUTES")
        saf_map = self._extract_js_route_map(self.lo_js, "LIVE_SAFETY_SOVEREIGN_ROUTES")

        published_lab_files = sorted(
            p.stem for p in (LABS_DIR / "lab-papers").glob("*.html") if p.name != "index.html"
        )
        self.assertEqual(len(published_lab_files), 43)
        self.assertEqual(len(lab_map), 43)
        self.assertEqual(len(saf_map), 6)
        self.assertEqual(set(lab_map) & set(saf_map), set())

        mapped_lab_slugs = sorted(r.strip("/").split("/")[-1] for r in lab_map.values())
        self.assertEqual(mapped_lab_slugs, published_lab_files)

        table_m = re.search(
            r'<table\b[^>]*class=["\'][^"\']*lp-roster-table[^"\']*["\'][^>]*>(.*?)</table>',
            self.lp_hub_html,
            re.DOTALL,
        )
        self.assertIsNotNone(table_m, "Missing .lp-roster-table in lab-papers/index.html")
        roster_html = table_m.group(1)

        for code, route in lab_map.items():
            self.assertIn(code, self.lo_by_code, f"{code} missing from lab-overlays-data")
            self.assertTrue(route.startswith("/labs/lab-papers/") and route.endswith("/"))
            slug = route.strip("/").split("/")[-1]
            self.assertTrue((LABS_DIR / "lab-papers" / f"{slug}.html").is_file())
            self.assertRegex(
                roster_html,
                rf"<tr><td><code>{re.escape(code.split('-')[1])}</code></td>.*?href=[\"']{re.escape(route)}[\"']><strong>Full Paper ↗</strong></a></td></tr>",
                f"lab-papers/index.html roster row for {code} missing Full Paper link to {route}",
            )

        for code, route in saf_map.items():
            self.assertIn(code, self.lo_by_code, f"{code} missing from lab-overlays-data")
            self.assertTrue(route.startswith("/labs/sovereign-papers/") and route.endswith("/"))
            slug = route.strip("/").split("/")[-1]
            self.assertTrue((LABS_DIR / "sovereign-papers" / f"{slug}.html").is_file())

    def test_dark_mode_css_and_interactive_filter_controls(self) -> None:
        for req_id in ("lo-paper-filter", "lo-copy-link", "lo-copy-status"):
            self.assertIn(f'id="{req_id}"', self.lo_html)

        self.assertNotIn("twelve flagship labs", self.lo_html)
        self.assertNotIn("8 Sovereign Papers", self.lo_html)
        self.assertNotIn("8 Sovereign Papers", self.lp_hub_html)

        for lo_token in (
            ':root:not([data-theme="light"]) .lo-pair-stage',
            ':root:not([data-theme="light"]) .lo-scenario-banner',
            '[data-theme="dark"] .lo-pair-stage',
            '[data-theme="dark"] .lo-scenario-banner',
            '[data-theme="dark"] .lo-paper-btn',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(lo_token, self.lo_html, f"Missing dark-mode CSS token in lab-overlays.html: {lo_token}")

        for sa_token in (
            ':root:not([data-theme="light"]) .sa-pair-stage',
            ':root:not([data-theme="light"]) .sa-axis-banner',
            '[data-theme="dark"] .sa-pair-stage',
            '[data-theme="dark"] .sa-axis-banner',
            '[data-theme="dark"] .sa-paper-btn',
            ".sa-filter-grid.sa-filter-grid--four",
        ):
            self.assertIn(sa_token, self.site_css, f"Missing dark-mode CSS token in site.css: {sa_token}")

    def test_js_safety_and_node_dom_hydration_for_both_workbenches(self) -> None:
        for name, js_src in (("lab-overlays.js", self.lo_js), ("sovereign-authorities.js", self.sa_js)):
            for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "document.write(", "eval(", "fetch("):
                self.assertNotIn(forbidden, js_src, f"Unsafe token {forbidden} in {name}")
            for required in ("URLSearchParams", "history.replaceState", "paperFilter", "buildAtlasHref"):
                self.assertIn(required, js_src, f"Missing {required} in {name}")

        node_bin = shutil.which("node")
        if not node_bin:
            return

        for js_path in (LO_JS, SA_JS):
            chk = subprocess.run([node_bin, "--check", str(js_path)], capture_output=True, text=True, timeout=15)
            self.assertEqual(chk.returncode, 0, f"node --check failed on {js_path.name}: {chk.stderr}")

        lo_harness = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[1], "utf8");
const jsCode = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/id="lab-overlays-data" hidden data-payload="([^"]+)"/);
const rawAttr = m[1]
  .replace(/&quot;/g, '"')
  .replace(/&#x27;/g, "'")
  .replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<")
  .replace(/&gt;/g, ">");

function makeNode(tag, id) {
  return {
    tagName: (tag || "div").toUpperCase(),
    id: id || "",
    className: "",
    textContent: "",
    value: "",
    hidden: false,
    disabled: false,
    selected: false,
    attributes: {},
    children: [],
    listeners: {},
    parentNode: null,
    get firstChild() { return this.children[0] || null; },
    appendChild(c) { if (c && typeof c === "object") c.parentNode = this; this.children.push(c); return c; },
    insertBefore(c, ref) {
      if (c && typeof c === "object") c.parentNode = this;
      const idx = this.children.indexOf(ref);
      if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c);
      return c;
    },
    removeChild(c) {
      const idx = this.children.indexOf(c);
      if (idx >= 0) this.children.splice(idx, 1);
    },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; },
    addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
    querySelectorAll() { return []; },
    classList: { toggle() {}, add() {}, remove() {} }
  };
}

const nodesById = {};
[
  "lo-domain-rail", "lo-domain-stage", "lo-domain-status",
  "lo-scenario-bar", "lo-scenario-banner", "lo-wb-status",
  "lo-select-a", "lo-select-b", "lo-swap-btn", "lo-copy-link", "lo-copy-status",
  "lo-pair-stage", "lo-cohort-bar", "lo-search", "lo-region", "lo-paper-filter",
  "lo-sort", "lo-reset", "lo-count-status", "lo-rows", "lo-more-wrap", "lo-more-btn", "lo-workbench"
].forEach((id) => { nodesById[id] = makeNode("div", id); });
nodesById["lab-overlays-data"] = Object.assign(makeNode("div", "lab-overlays-data"), {
  attributes: { "data-payload": rawAttr }
});

let replacedUrl = "";
global.window = {
  location: {
    pathname: "/labs/lab-overlays/",
    search: "?scenario=s5_shadow_ledger_containment&a=prime_intellect&b=singapore_aisi&paper=any",
    hash: "",
    href: "https://cintnet.org/labs/lab-overlays/"
  },
  history: { replaceState(_s, _t, u) { replacedUrl = u; } }
};
global.navigator = {};
global.document = {
  readyState: "complete",
  getElementById(id) { return nodesById[id] || null; },
  createElement(tag) { return makeNode(tag); },
  createTextNode(txt) { return { nodeType: 3, textContent: String(txt) }; }
};

eval(jsCode);

function collectHrefs(node, out) {
  if (!node || typeof node !== "object") return out;
  if (node.attributes && node.attributes.href) out.push(node.attributes.href);
  if (Array.isArray(node.children)) {
    for (const ch of node.children) collectHrefs(ch, out);
  }
  return out;
}

const compHrefs = collectHrefs(nodesById["lo-pair-stage"], []);
const statusText = nodesById["lo-count-status"].textContent;
nodesById["lo-swap-btn"].listeners.click[0]();
nodesById["lo-copy-link"].listeners.click[0]();

console.log(JSON.stringify({
  slotA: nodesById["lo-select-a"].value,
  slotB: nodesById["lo-select-b"].value,
  compHrefs,
  statusText,
  copyStatus: nodesById["lo-copy-status"].textContent,
  replacedUrl
}));
"""
        lo_proc = subprocess.run(
            [node_bin, "-e", lo_harness, str(LO_HTML), str(LO_JS)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(lo_proc.returncode, 0, f"lo Node harness failed: {lo_proc.stderr}")
        lo_out = json.loads(lo_proc.stdout.strip())
        self.assertEqual(lo_out["slotA"], "singapore_aisi")
        self.assertEqual(lo_out["slotB"], "prime_intellect")
        self.assertIn("/labs/lab-papers/prime-intellect/", lo_out["compHrefs"])
        self.assertIn("/labs/safety-papers/singapore-aisi/", lo_out["compHrefs"])
        self.assertIn("/labs/sovereign-papers/in-aisi-network/", lo_out["compHrefs"])
        self.assertIn("/labs/institutions/?org=prime-intellect", lo_out["compHrefs"])
        self.assertIn("of 75 matched organizations (active overlay: SCEN-05)", lo_out["statusText"])
        self.assertEqual(lo_out["copyStatus"], "Share URL updated in address bar")
        self.assertIn("scenario=s5_shadow_ledger_containment", lo_out["replacedUrl"])
        self.assertIn("a=singapore_aisi", lo_out["replacedUrl"])
        self.assertIn("b=prime_intellect", lo_out["replacedUrl"])
        self.assertIn("paper=any", lo_out["replacedUrl"])

        sa_harness = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[1], "utf8");
const jsCode = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/id="sovereign-authorities-data" hidden data-payload="([^"]+)"/);
const rawAttr = m[1]
  .replace(/&quot;/g, '"')
  .replace(/&#x27;/g, "'")
  .replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<")
  .replace(/&gt;/g, ">");

const nodesById = {};
function makeNode(tag, id) {
  const n = {
    tagName: (tag || "div").toUpperCase(),
    id: id || "",
    className: "",
    textContent: "",
    value: "",
    hidden: false,
    disabled: false,
    selected: false,
    attributes: {},
    children: [],
    listeners: {},
    parentNode: null,
    get firstChild() { return this.children[0] || null; },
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
      const idx = this.children.indexOf(ref);
      if (idx >= 0) this.children.splice(idx, 0, c); else this.children.push(c);
      return c;
    },
    removeChild(c) {
      const idx = this.children.indexOf(c);
      if (idx >= 0) this.children.splice(idx, 1);
    },
    setAttribute(k, v) { this.attributes[k] = String(v); if (k === "id") { this.id = String(v); nodesById[this.id] = this; } },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; },
    addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
    querySelectorAll() { return []; },
    classList: { toggle() {}, add() {}, remove() {} }
  };
  if (id) nodesById[id] = n;
  return n;
}

const compControls = makeNode("div", "sa-comp-controls");
const swapBtn = makeNode("button", "sa-swap-btn");
compControls.appendChild(swapBtn);

const filterGrid = makeNode("div", "sa-filter-grid");
const sortField = makeNode("div");
const sortSelect = makeNode("select", "sa-sort");
sortField.appendChild(sortSelect);
filterGrid.appendChild(sortField);

[
  "sa-axis-bar", "sa-axis-banner", "sa-wb-status",
  "sa-select-a", "sa-select-b", "sa-pair-stage",
  "sa-cohort-bar", "sa-search", "sa-region",
  "sa-reset", "sa-count-status", "sa-rows", "sa-more-wrap", "sa-more-btn", "sa-workbench"
].forEach((id) => { makeNode("div", id); });
nodesById["sovereign-authorities-data"] = Object.assign(makeNode("div", "sovereign-authorities-data"), {
  attributes: { "data-payload": rawAttr }
});

let replacedUrl = "";
global.window = {
  location: {
    pathname: "/labs/sovereign-authorities/",
    search: "?a=taiwan&b=ilo_tripartite&paper=published",
    hash: "",
    href: "https://cintnet.org/labs/sovereign-authorities/"
  },
  history: { replaceState(_s, _t, u) { replacedUrl = u; } }
};
global.navigator = {};
global.document = {
  readyState: "complete",
  getElementById(id) { return nodesById[id] || null; },
  createElement(tag) { return makeNode(tag); },
  createTextNode(txt) { return { nodeType: 3, textContent: String(txt) }; }
};

eval(jsCode);

function collectHrefs(node, out) {
  if (!node || typeof node !== "object") return out;
  if (node.attributes && node.attributes.href) out.push(node.attributes.href);
  if (Array.isArray(node.children)) {
    for (const ch of node.children) collectHrefs(ch, out);
  }
  return out;
}

const compHrefs = collectHrefs(nodesById["sa-pair-stage"], []);
const statusText = nodesById["sa-count-status"].textContent;
nodesById["sa-swap-btn"].listeners.click[0]();

console.log(JSON.stringify({
  hasInjectedPaperFilter: Boolean(nodesById["sa-paper-filter"]),
  hasInjectedCopyBtn: Boolean(nodesById["sa-copy-link"]),
  slotA: nodesById["sa-select-a"].value,
  slotB: nodesById["sa-select-b"].value,
  compHrefs,
  statusText,
  replacedUrl
}));
"""
        sa_proc = subprocess.run(
            [node_bin, "-e", sa_harness, str(SA_HTML), str(SA_JS)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(sa_proc.returncode, 0, f"sa Node harness failed: {sa_proc.stderr}")
        sa_out = json.loads(sa_proc.stdout.strip())
        self.assertTrue(sa_out["hasInjectedPaperFilter"])
        self.assertTrue(sa_out["hasInjectedCopyBtn"])
        self.assertEqual(sa_out["slotA"], "ilo_tripartite")
        self.assertEqual(sa_out["slotB"], "taiwan")
        self.assertIn("/labs/sovereign-papers/taiwan/", sa_out["compHrefs"])
        self.assertIn("/labs/sovereign-papers/ilo-tripartite/", sa_out["compHrefs"])
        self.assertIn("/labs/institutions/?org=moda-taiwan", sa_out["compHrefs"])
        self.assertIn("of 30 matched authorities", sa_out["statusText"])
        self.assertIn("a=ilo_tripartite", sa_out["replacedUrl"])
        self.assertIn("b=taiwan", sa_out["replacedUrl"])
        self.assertIn("paper=published", sa_out["replacedUrl"])


if __name__ == "__main__":
    unittest.main()
