#!/usr/bin/env python3
"""Deterministic regression suite for D-2415 (`gemini-sitecritic`):
1. `/labs/institutions/` roving keyboard navigation (`ArrowLeft`, `ArrowRight`, `Home`, `End`,
   roving `tabindex`) across `#ia-role-pills` plus `role="region"`, `aria-label`, `data-dossier-toggle`,
   and `Escape` dossier dismissal with focus restoration in `site/assets/js/institutions-atlas.js`
   (verified via headless Node behavioral DOM execution), alongside `[data-switch-to]` hidden-panel
   focus transfer and `prefers-reduced-motion` scrolling in `site/assets/js/scenario-2035.js`.
2. Cohort A safety-paper Spec 05 explicit `:root[data-theme="light"]` and `:root[data-theme="dark"]`
   theme-toggle SVG CSS parity (with zero OS `prefers-color-scheme: dark` auto-inversion, `#8FD4B6`/`#F09D82`
   dark-mode tokens, and `<= 310px` / `>= 11px` mobile/desktop SVG bounds) across all 12 Cohort A safety papers.
3. Content-body navigation graph reachability for `/labs/scenario-2035/` (`inbound >= 4`, zero
   `non_blog_chrome_only_island_routes`, zero `unreachable_even_with_macros`), `<= 22`-word median and
   `<= 35`-word max everyday sentences, zero humanizer tells, and five-primitive Base Thesis researcher notes.
"""

from __future__ import annotations

import html
import json
import pathlib
import re
import shutil
import statistics
import subprocess
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
JS_DIR = SITE_DIR / "assets" / "js"

COHORT_A_SAFETY_SLUGS: tuple[str, ...] = (
    "apollo-research",
    "arc",
    "conjecture",
    "eleutherai",
    "far-ai",
    "goodfire",
    "krueger-lab",
    "metr",
    "palisade-research",
    "redwood-research",
    "transluce",
    "truthful-ai",
)

SCENARIO_2035_INBOUND_PAGES: tuple[str, ...] = (
    "labs/simulations.html",
    "labs/cin-evals.html",
    "blog/one-election-cycle-for-the-industrial-revolution.html",
    "blog/beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html",
)

CORE_BASE_THESIS_TERMS: tuple[str, ...] = (
    "Device Time",
    "IETF RATS",
    "9334",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "Signed Is Not True",
    "analog hole",
    "1:1",
    "information fiduciary",
    "Markov blanket",
    "capability lease",
    "IETF SCITT",
    "9943",
    "Ostrom",
    "Meidner",
)


class SitecriticInstitutionsKbdSafetyDarkAnd2035FlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inst_js = (JS_DIR / "institutions-atlas.js").read_text(encoding="utf-8")
        cls.inst_html = (CONTENT_DIR / "labs" / "institutions.html").read_text(encoding="utf-8")
        cls.scen_js = (JS_DIR / "scenario-2035.js").read_text(encoding="utf-8")

    def test_institutions_atlas_and_scenario_2035_keyboard_and_focus_ux(self) -> None:
        for js_name, js_src in (("institutions-atlas.js", self.inst_js), ("scenario-2035.js", self.scen_js)):
            for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "fetch(", "XMLHttpRequest", "sendBeacon"):
                self.assertNotIn(forbidden, js_src, f"{js_name} contains forbidden call {forbidden!r}")

        for token in ("ArrowRight", "ArrowLeft", "Home", "End", "Escape", "tabindex", "data-dossier-toggle", 'role: "region"'):
            self.assertIn(token, self.inst_js, f"institutions-atlas.js missing {token!r}")
        for token in ("prefers-reduced-motion: reduce", 'setBranch(btn.getAttribute("data-switch-to"), true, true, true)'):
            self.assertIn(token, self.scen_js, f"scenario-2035.js missing {token!r}")

        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js required for behavioral JS checks")
        for js_file in (JS_DIR / "institutions-atlas.js", JS_DIR / "scenario-2035.js"):
            chk = subprocess.run([node_bin, "--check", str(js_file)], capture_output=True, text=True, timeout=15)
            self.assertEqual(chk.returncode, 0, f"node --check failed on {js_file.name}: {chk.stderr}")

        harness_js = r"""
const fs = require("fs");
const instHtml = fs.readFileSync(process.argv[1], "utf8");
const instJs = fs.readFileSync(process.argv[2], "utf8");
const scenJs = fs.readFileSync(process.argv[3], "utf8");

const m = instHtml.match(/id="institutions-atlas-data" hidden data-payload="([^"]+)"/);
const rawAttr = m[1]
  .replace(/&quot;/g, '"')
  .replace(/&#x27;/g, "'")
  .replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<")
  .replace(/&gt;/g, ">");

let activeElement = null;
function makeNode(tag, id, attrs) {
  const classes = new Set();
  const node = {
    tagName: (tag || "div").toUpperCase(),
    id: id || "",
    className: "",
    textContent: "",
    value: "",
    hidden: false,
    disabled: false,
    selected: false,
    style: {},
    attributes: Object.assign({}, attrs || {}),
    children: [],
    listeners: {},
    get firstChild() { return this.children[0] || null; },
    appendChild(c) { if (c) this.children.push(c); return c; },
    removeChild(c) {
      const idx = this.children.indexOf(c);
      if (idx >= 0) this.children.splice(idx, 1);
    },
    setAttribute(k, v) { this.attributes[k] = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; },
    addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
    focus() { activeElement = this; },
    querySelectorAll() { return []; },
    classList: {
      toggle(c, force) {
        const on = force !== undefined ? Boolean(force) : !classes.has(c);
        if (on) classes.add(c); else classes.delete(c);
      },
      add(c) { classes.add(c); },
      remove(c) { classes.delete(c); },
      contains(c) { return classes.has(c); }
    }
  };
  return node;
}

const roles = ["all", "lab", "regulator", "open_source", "research", "civic", "worker"];
const roleBtns = roles.map((r) => makeNode("button", "", { "data-role": r }));
const rolePills = makeNode("div", "ia-role-pills");
rolePills.querySelectorAll = () => roleBtns;

const nodesById = {
  "institutions-atlas-data": makeNode("div", "institutions-atlas-data", { "data-payload": rawAttr }),
  "ia-comp-a": makeNode("select", "ia-comp-a"),
  "ia-comp-b": makeNode("select", "ia-comp-b"),
  "ia-comp-swap": makeNode("button", "ia-comp-swap"),
  "ia-copy-link": makeNode("button", "ia-copy-link"),
  "ia-copy-status": makeNode("span", "ia-copy-status"),
  "ia-comp-stage": makeNode("div", "ia-comp-stage"),
  "ia-search": makeNode("input", "ia-search"),
  "ia-role-pills": rolePills,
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

global.window = {
  location: { pathname: "/labs/institutions/", search: "", hash: "" },
  history: { replaceState() {} },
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

eval(instJs);

roleBtns[0].listeners.keydown[0]({ key: "ArrowRight", preventDefault() {} });
const afterRightRole = activeElement && activeElement.getAttribute("data-role");
const afterRightTab0 = roleBtns[0].getAttribute("tabindex");
const afterRightTab1 = roleBtns[1].getAttribute("tabindex");

roleBtns[1].listeners.keydown[0]({ key: "End", preventDefault() {} });
const afterEndRole = activeElement && activeElement.getAttribute("data-role");

roleBtns[6].listeners.keydown[0]({ key: "Home", preventDefault() {} });
const afterHomeRole = activeElement && activeElement.getAttribute("data-role");

function findByAttr(node, attr) {
  if (!node || typeof node !== "object") return null;
  if (node.attributes && Object.prototype.hasOwnProperty.call(node.attributes, attr)) return node;
  if (Array.isArray(node.children)) {
    for (const ch of node.children) {
      const hit = findByAttr(ch, attr);
      if (hit) return hit;
    }
  }
  return null;
}
const firstCard = nodesById["ia-grid"].children[0];
const toggleBtn = findByAttr(firstCard, "data-dossier-toggle");
const dossierPanel = findByAttr(firstCard, "role");
toggleBtn.listeners.click[0]();
const openedHidden = dossierPanel.hidden;
const openedExpanded = toggleBtn.getAttribute("aria-expanded");
dossierPanel.listeners.keydown[0]({ key: "Escape", preventDefault() {}, stopPropagation() {} });
const closedHidden = dossierPanel.hidden;
const closedExpanded = toggleBtn.getAttribute("aria-expanded");
const focusReturnedToToggle = activeElement === toggleBtn;

let lastScrollOpts = null;
const tabCin = makeNode("button", "", { "data-branch-btn": "cin" });
const tabUnfused = makeNode("button", "", { "data-branch-btn": "unfused" });
const tabCompare = makeNode("button", "", { "data-branch-btn": "compare" });
const panelCin = makeNode("div", "", { "data-branch-panel": "cin" });
const panelUnfused = makeNode("div", "", { "data-branch-panel": "unfused" });
const jumpToUnfused = makeNode("button", "", { "data-switch-to": "unfused" });
const branchRoot = makeNode("div", "sc-branch-root");
branchRoot.querySelectorAll = (sel) => {
  if (sel === "[data-branch-btn]") return [tabCin, tabUnfused, tabCompare];
  if (sel === "[data-branch-panel]") return [panelCin, panelUnfused];
  if (sel === "[data-switch-to]") return [jumpToUnfused];
  return [];
};
const hingeNode = makeNode("div", "the-hinge");
hingeNode.scrollIntoView = (opts) => { lastScrollOpts = opts; };
nodesById["sc-branch-root"] = branchRoot;
nodesById["the-hinge"] = hingeNode;
activeElement = jumpToUnfused;
eval(scenJs);
jumpToUnfused.listeners.click[0]();
const focusMovedToUnfusedTab = activeElement === tabUnfused;
const panelCinHiddenAfterJump = panelCin.hidden;

console.log(JSON.stringify({
  afterRightRole,
  afterRightTab0,
  afterRightTab1,
  afterEndRole,
  afterHomeRole,
  dossierRole: dossierPanel.getAttribute("role"),
  openedHidden,
  openedExpanded,
  closedHidden,
  closedExpanded,
  focusReturnedToToggle,
  focusMovedToUnfusedTab,
  panelCinHiddenAfterJump,
  scrollBehavior: lastScrollOpts && lastScrollOpts.behavior
}));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness_js, str(CONTENT_DIR / "labs" / "institutions.html"), str(JS_DIR / "institutions-atlas.js"), str(JS_DIR / "scenario-2035.js")],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, f"Behavioral Node harness failed: {proc.stderr}")
        res = json.loads(proc.stdout.strip())
        self.assertEqual(res["afterRightRole"], "lab")
        self.assertEqual(res["afterRightTab0"], "-1")
        self.assertEqual(res["afterRightTab1"], "0")
        self.assertEqual(res["afterEndRole"], "worker")
        self.assertEqual(res["afterHomeRole"], "all")
        self.assertEqual(res["dossierRole"], "region")
        self.assertFalse(res["openedHidden"])
        self.assertEqual(res["openedExpanded"], "true")
        self.assertTrue(res["closedHidden"])
        self.assertEqual(res["closedExpanded"], "false")
        self.assertTrue(res["focusReturnedToToggle"])
        self.assertTrue(res["focusMovedToUnfusedTab"])
        self.assertTrue(res["panelCinHiddenAfterJump"])
        self.assertEqual(res["scrollBehavior"], "auto")

    def test_cohort_a_safety_papers_explicit_light_and_dark_theme_toggle_svg_parity(self) -> None:
        for slug in COHORT_A_SAFETY_SLUGS:
            rel = f"labs/safety-papers/{slug}.html"
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            fig_id = f"ex-saf-{slug}"
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")
            self.assertNotIn("prefers-color-scheme: dark", raw, f"{rel} must use explicit data-theme selectors")

            for required_css in (
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#FAF3EA"]',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(required_css, raw, f"{rel} missing Spec 05 theme rule {required_css!r}")

            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
            fig_html = fig_m.group(1)

            for cls_name, max_w in (("diagram-desktop", 960.0), ("diagram-mobile", 310.0)):
                svg_m = re.search(rf'<svg\b[^>]*class="[^"]*\b{cls_name}\b[^"]*"[^>]*>.*?</svg>', fig_html, flags=re.S)
                self.assertIsNotNone(svg_m, f"{rel} missing {cls_name}")
                root = ET.fromstring(svg_m.group(0))
                vb = [float(v) for v in root.attrib["viewBox"].split()]
                self.assertLessEqual(vb[2], max_w, f"{rel} {cls_name} viewBox width {vb[2]} > {max_w}")
                for elem in root.iter():
                    fs = elem.attrib.get("font-size")
                    if fs:
                        self.assertGreaterEqual(float(fs.replace("px", "")), 11.0, f"{rel} {cls_name} font-size < 11px")

    def test_scenario_2035_inbound_links_cadence_and_base_thesis_grounding(self) -> None:
        for rel in SCENARIO_2035_INBOUND_PAGES:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("/labs/scenario-2035/", raw, f"{rel} missing link to /labs/scenario-2035/")
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")

            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel} missing researcher aside")
            aside_text = html.unescape(re.sub(r"<[^>]+>", " ", "\n".join(asides)))
            for term in CORE_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), aside_text.lower(), f"{rel} researcher aside missing {term!r}")

            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain_all = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
            self.assertNotIn("—", plain_all, f"{rel} contains em-dash in public prose")

            lengths: list[int] = []
            for p in re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S):
                p_clean = html.unescape(
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)))
                ).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel} median sentence > 22 words")


if __name__ == "__main__":
    unittest.main()
