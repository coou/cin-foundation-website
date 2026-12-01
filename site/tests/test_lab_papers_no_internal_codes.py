#!/usr/bin/env python3
"""Regression guard for L-1467:
- None of the 44 files in site/content/labs/lab-papers/*.html may expose internal
  LAB-NN codes, 'ASI', or 'Base Thesis' outside <script> blocks.
- Every per-lab paper uses 'Alignment and Governance Paper' in title: and
  'Lab Technical Paper' in eyebrow:.
- site/content/labs/lab-overlays.html and site/assets/js/lab-overlays.js retain
  internal codes in hidden data-payload / route maps for lookup without rendering
  LAB-NN or SAF-NN as visible text.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

SITE_DIR = Path(__file__).resolve().parents[1]
LAB_PAPERS_DIR = SITE_DIR / "content" / "labs" / "lab-papers"
LO_HTML = SITE_DIR / "content" / "labs" / "lab-overlays.html"
LO_JS = SITE_DIR / "assets" / "js" / "lab-overlays.js"

FORBIDDEN_LAB_PAPER_RE = re.compile(r"\bLAB-\d{2}\b|\bASI\b|\bBase Thesis\b")
FORBIDDEN_VISIBLE_CODE_RE = re.compile(r"\b(?:LAB|SAF)-\d{2}\b")


class LabPapersNoInternalCodesTests(unittest.TestCase):
    def test_01_all_44_lab_papers_free_of_internal_codes_asi_and_base_thesis(self) -> None:
        files = sorted(LAB_PAPERS_DIR.glob("*.html"))
        self.assertEqual(len(files), 44, f"Expected 44 HTML files in lab-papers/, found {len(files)}")

        for path in files:
            raw = path.read_text(encoding="utf-8")
            stripped = re.sub(r"<script\b[^>]*>.*?</script>", "", raw, flags=re.S | re.I)
            matches = FORBIDDEN_LAB_PAPER_RE.findall(stripped)
            self.assertEqual(
                matches,
                [],
                f"{path.name} leaks internal code or forbidden label outside <script>: {matches}",
            )

            if path.name == "index.html":
                self.assertIn("title: Lab Technical Papers: Alignment and Governance", raw)
            else:
                self.assertRegex(
                    raw,
                    re.compile(r"^title:\s+.+:\s+Alignment and Governance Paper\s*$", re.M),
                    msg=f"{path.name} missing 'Alignment and Governance Paper' title",
                )
                self.assertRegex(
                    raw,
                    re.compile(r"^eyebrow:\s+Lab Technical Paper\s*$", re.M),
                    msg=f"{path.name} eyebrow must be 'Lab Technical Paper'",
                )

    def test_02_lab_overlays_keeps_lookup_codes_hidden_from_visible_dom(self) -> None:
        lo_raw = LO_HTML.read_text(encoding="utf-8")
        # Strip hidden data-payload JSON and any <script> blocks before checking visible HTML
        visible_html = re.sub(r'\bdata-payload="[^"]+"', "", lo_raw)
        visible_html = re.sub(r"<script\b[^>]*>.*?</script>", "", visible_html, flags=re.S | re.I)
        self.assertEqual(
            FORBIDDEN_VISIBLE_CODE_RE.findall(visible_html),
            [],
            f"lab-overlays.html exposes internal LAB/SAF codes in visible markup: {FORBIDDEN_VISIBLE_CODE_RE.findall(visible_html)}",
        )

        node_bin = shutil.which("node")
        if not node_bin:
            return

        harness = r"""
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
    removeChild(c) { const idx = this.children.indexOf(c); if (idx >= 0) this.children.splice(idx, 1); },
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

global.window = {
  location: { pathname: "/labs/lab-overlays/", search: "", hash: "", href: "https://cintnet.org/labs/lab-overlays/" },
  history: { replaceState() {} }
};
global.navigator = {};
global.document = {
  readyState: "complete",
  getElementById(id) { return nodesById[id] || null; },
  createElement(tag) { return makeNode(tag); },
  createTextNode(txt) { return { nodeType: 3, textContent: String(txt) }; }
};

eval(jsCode);

function collectVisibleText(node, out) {
  if (!node) return out;
  if (typeof node === "string") { out.push(node); return out; }
  if (node.nodeType === 3) { out.push(node.textContent || ""); return out; }
  if (node.textContent) out.push(node.textContent);
  if (node.attributes && node.attributes.label) out.push(node.attributes.label);
  if (Array.isArray(node.children)) {
    for (const ch of node.children) collectVisibleText(ch, out);
  }
  return out;
}

const chunks = [];
["lo-select-a", "lo-select-b", "lo-pair-stage", "lo-rows"].forEach((id) => collectVisibleText(nodesById[id], chunks));
console.log(JSON.stringify({ rendered: chunks.join(" | ") }));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(LO_HTML), str(LO_JS)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, f"Node DOM check failed: {proc.stderr}")
        rendered = json.loads(proc.stdout.strip())["rendered"]
        self.assertEqual(
            FORBIDDEN_VISIBLE_CODE_RE.findall(rendered),
            [],
            f"lab-overlays.js rendered internal LAB/SAF codes into visible DOM: {FORBIDDEN_VISIBLE_CODE_RE.findall(rendered)}",
        )


if __name__ == "__main__":
    unittest.main()
