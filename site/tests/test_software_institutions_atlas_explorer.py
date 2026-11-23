#!/usr/bin/env python3
"""Unit tests for the Institutional Atlas interactive explorer upgrade (D-2222):
- Complete dark-mode parity across .ia-* interactive cards, comparator, controls, and pills
  for both @media (prefers-color-scheme: dark) and [data-theme="dark"].
- Direct mapping of 26 AI labs and 44 sovereign/standards/safety-institute organisations
  (70 total) to verified live /labs/lab-papers/<slug>/ and /labs/sovereign-papers/<slug>/ routes.
- Published CIN paper filter (#ia-paper-filter), copy-share-link control (#ia-copy-link), and
  URL query-parameter hydration/sync via URLSearchParams and history.replaceState.
- Deduplicated <aside class="for-researchers"> retaining 38+14-term five-primitive Base Thesis
  grounding, plus zero unsafe DOM/network patterns in site/assets/js/institutions-atlas.js.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
import re
import subprocess
import shutil
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_DIR = TESTS_DIR.parent
LABS_DIR = SITE_DIR / "content" / "labs"
INST_HTML = LABS_DIR / "institutions.html"
INST_JS = SITE_DIR / "assets" / "js" / "institutions-atlas.js"


class SoftwareInstitutionsAtlasExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html_text = INST_HTML.read_text(encoding="utf-8")
        cls.js_text = INST_JS.read_text(encoding="utf-8")
        m = re.search(
            r'<div id="institutions-atlas-data" hidden data-payload="([^"]+)"></div>',
            cls.html_text,
        )
        assert m is not None, "Missing #institutions-atlas-data payload"
        cls.atlas_records = json.loads(html.unescape(m.group(1)))
        cls.atlas_ids = {rec["id"] for rec in cls.atlas_records}

    @staticmethod
    def _extract_js_route_map(js_source: str, var_name: str) -> dict[str, str]:
        m = re.search(rf"var\s+{re.escape(var_name)}\s*=\s*\{{(.*?)\}};", js_source, re.DOTALL)
        if not m:
            raise AssertionError(f"Missing {var_name} in institutions-atlas.js")
        pairs = re.findall(r'"([^"]+)"\s*:\s*"([^"]+)"', m.group(1))
        return dict(pairs)

    def test_all_mapped_lab_and_sovereign_paper_routes_exist_and_match_atlas_ids(self) -> None:
        lab_map = self._extract_js_route_map(self.js_text, "LAB_PAPER_ROUTES")
        sov_map = self._extract_js_route_map(self.js_text, "SOVEREIGN_PAPER_ROUTES")

        self.assertEqual(len(lab_map), 26)
        self.assertEqual(len(sov_map), 44)
        self.assertEqual(set(lab_map) & set(sov_map), set(), "Lab and sovereign maps must be disjoint")

        for org_id, route in lab_map.items():
            self.assertIn(org_id, self.atlas_ids, f"Lab route key '{org_id}' missing from 348-org Atlas")
            self.assertTrue(route.startswith("/labs/lab-papers/") and route.endswith("/"))
            slug = route.strip("/").split("/")[-1]
            self.assertTrue(
                (LABS_DIR / "lab-papers" / f"{slug}.html").exists(),
                f"Mapped lab paper route {route} does not exist on disk",
            )

        for org_id, route in sov_map.items():
            self.assertIn(org_id, self.atlas_ids, f"Sovereign route key '{org_id}' missing from 348-org Atlas")
            self.assertTrue(route.startswith("/labs/sovereign-papers/") and route.endswith("/"))
            slug = route.strip("/").split("/")[-1]
            self.assertTrue(
                (LABS_DIR / "sovereign-papers" / f"{slug}.html").exists(),
                f"Mapped sovereign paper route {route} does not exist on disk",
            )

    def test_interactive_dark_mode_css_and_filter_controls_present(self) -> None:
        for required_id in ("ia-paper-filter", "ia-copy-link", "ia-copy-status"):
            self.assertIn(f'id="{required_id}"', self.html_text)

        self.assertIn('href="/labs/lab-papers/"', self.html_text)
        self.assertIn('href="/labs/sovereign-papers/"', self.html_text)
        self.assertIn('href="/labs/sovereign-authorities/"', self.html_text)
        self.assertNotIn("forty main AI labs", self.html_text)

        for token in (
            ':root:not([data-theme="light"]) .ia-card',
            ':root:not([data-theme="light"]) .ia-rubric-panel',
            '[data-theme="dark"] .ia-card',
            '[data-theme="dark"] .ia-rubric-panel',
            '[data-theme="dark"] .ia-paper-link',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(token, self.html_text, f"Missing dark-mode CSS token: {token}")

    def test_researcher_aside_is_deduplicated_without_duplicated_author_typos(self) -> None:
        aside_m = re.search(
            r'<aside class="for-researchers"><details><summary>.*?</summary><div>(.*?)</div></details></aside>',
            self.html_text,
            re.DOTALL,
        )
        self.assertIsNotNone(aside_m)
        aside_inner = aside_m.group(1)
        paragraphs = re.findall(r"<p>(.*?)</p>", aside_inner, re.DOTALL)
        self.assertEqual(len(paragraphs), 3, "Expected 3 concise, non-duplicated researcher paragraphs")
        self.assertEqual(aside_inner.count("wearable and ambient sensors synchronize in hardware"), 1)
        self.assertIn("Clark &amp; Chalmers", aside_inner)
        self.assertIn("Andy Clark &amp; David Chalmers", aside_inner)
        self.assertNotIn("Andy Clark &amp; David Chalmers, Andy Clark and David Chalmers", aside_inner)

    def test_js_safety_url_state_sync_and_node_syntax(self) -> None:
        for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "document.write(", "eval(", "fetch("):
            self.assertNotIn(forbidden, self.js_text)
        for expected in ("URLSearchParams", "history.replaceState", "paperFilter", "buildPaperActionLink"):
            self.assertIn(expected, self.js_text)

        node_bin = shutil.which("node")
        if node_bin:
            proc = subprocess.run(
                [node_bin, "--check", str(INST_JS)],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(proc.returncode, 0, f"node --check failed: {proc.stderr}")

            # Behavioral DOM harness check in Node: URL hydration (?org=intl-ilo-future-of-work&paper=sovereign)
            harness_js = r"""
const fs = require("fs");
const html = fs.readFileSync(process.argv[1], "utf8");
const jsCode = fs.readFileSync(process.argv[2], "utf8");
const m = html.match(/id="institutions-atlas-data" hidden data-payload="([^"]+)"/);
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
    style: {},
    attributes: {},
    children: [],
    listeners: {},
    get firstChild() { return this.children[0] || null; },
    appendChild(c) { this.children.push(c); return c; },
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

const nodesById = {
  "institutions-atlas-data": Object.assign(makeNode("div", "institutions-atlas-data"), {
    attributes: { "data-payload": rawAttr }
  }),
  "ia-comp-a": makeNode("select", "ia-comp-a"),
  "ia-comp-b": makeNode("select", "ia-comp-b"),
  "ia-comp-swap": makeNode("button", "ia-comp-swap"),
  "ia-copy-link": makeNode("button", "ia-copy-link"),
  "ia-copy-status": makeNode("span", "ia-copy-status"),
  "ia-comp-stage": makeNode("div", "ia-comp-stage"),
  "ia-search": makeNode("input", "ia-search"),
  "ia-role-pills": makeNode("div", "ia-role-pills"),
  "ia-region": makeNode("select", "ia-region"),
  "ia-paper-filter": makeNode("select", "ia-paper-filter"),
  "ia-sort": makeNode("select", "ia-sort"),
  "ia-reset": makeNode("button", "ia-reset"),
  "ia-count-status": makeNode("p", "ia-count-status"),
  "ia-grid": makeNode("div", "ia-grid"),
  "ia-load-more": makeNode("button", "ia-load-more"),
  "ia-load-more-wrap": makeNode("div", "ia-load-more-wrap"),
  "ia-directory": makeNode("section", "ia-directory"),
  "ia-comparator": makeNode("section", "ia-comparator")
};

let replacedUrl = "";
global.window = {
  location: { pathname: "/labs/institutions/", search: "?org=intl-ilo-future-of-work&compare=prime-intellect&paper=any", hash: "" },
  history: { replaceState(_s, _t, u) { replacedUrl = u; } },
  matchMedia() { return { matches: true }; }
};
global.navigator = {};
global.document = {
  readyState: "complete",
  getElementById(id) { return nodesById[id] || null; },
  querySelectorAll() { return []; },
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

const compHrefs = collectHrefs(nodesById["ia-comp-stage"], []);
const statusText = nodesById["ia-count-status"].textContent;
nodesById["ia-comp-swap"].listeners.click[0]();

console.log(JSON.stringify({
  compA: nodesById["ia-comp-a"].value,
  compB: nodesById["ia-comp-b"].value,
  compHrefs,
  statusText,
  replacedUrl
}));
"""
            run_proc = subprocess.run(
                [node_bin, "-e", harness_js, str(INST_HTML), str(INST_JS)],
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(run_proc.returncode, 0, f"Node harness failed: {run_proc.stderr}")
            out = json.loads(run_proc.stdout.strip())
            # After swap, compA is prime-intellect and compB is intl-ilo-future-of-work
            self.assertEqual(out["compA"], "prime-intellect")
            self.assertEqual(out["compB"], "intl-ilo-future-of-work")
            self.assertIn("/labs/lab-papers/prime-intellect/", out["compHrefs"])
            self.assertIn("/labs/sovereign-papers/ilo-tripartite/", out["compHrefs"])
            self.assertIn("of 70 matching organisations (348 total)", out["statusText"])
            self.assertIn("org=prime-intellect", out["replacedUrl"])
            self.assertIn("compare=intl-ilo-future-of-work", out["replacedUrl"])
            self.assertIn("paper=any", out["replacedUrl"])


if __name__ == "__main__":
    unittest.main()
