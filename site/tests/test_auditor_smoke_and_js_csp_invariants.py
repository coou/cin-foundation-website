#!/usr/bin/env python3
"""Auditor regression tests for tools/smoke.py, site JS CSP/DOM safety, and SVG contrast."""
from __future__ import annotations

import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parents[2]
SITE_DIR = REPO_ROOT / "site"
TOOLS_SMOKE = REPO_ROOT / "tools" / "smoke.py"


class AuditorSmokeAndJsCspInvariantsTests(unittest.TestCase):
    def test_01_smoke_fails_when_any_script_tag_is_removed(self) -> None:
        """Removing any <script src=...> from src/index.html causes tools/smoke.py to fail closed."""
        src_dir = REPO_ROOT / "src"
        self.assertTrue(TOOLS_SMOKE.is_file(), "tools/smoke.py must exist")
        self.assertTrue((src_dir / "index.html").is_file(), "src/index.html must exist")

        prev_dont_write = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            sys.path.insert(0, str(REPO_ROOT / "tools"))
            import smoke
        finally:
            sys.dont_write_bytecode = prev_dont_write

        browser = smoke.find_browser()
        orig_html = (src_dir / "index.html").read_text(encoding="utf-8")
        script_tags = re.findall(r'<script\b[^>]+src=["\'][^"\']+["\'][^>]*></script>', orig_html)
        self.assertGreaterEqual(len(script_tags), 12)

        with tempfile.TemporaryDirectory(prefix="cin-smoke-neg-") as tmp:
            tmp_src = Path(tmp) / "src"
            shutil.copytree(src_dir, tmp_src)
            # Remove one required interactive script tag (e.g. risk-lab.js and principles.js)
            for marker in ("risk-lab.js", "all-principles-data.js"):
                mutated = orig_html
                target_tag = next(t for t in script_tags if marker in t)
                mutated = mutated.replace(target_tag, "", 1)
                (tmp_src / "index.html").write_text(mutated, encoding="utf-8")
                with self.assertRaises(RuntimeError, msg=f"Removing {marker} must fail smoke check"):
                    smoke.verify_src(tmp_src, browser)

    def test_02_all_site_js_bundles_syntax_csp_and_node_vm_smoke(self) -> None:
        """All production JS bundles pass node --check, forbid unsafe DOM/network APIs, and run in Node VM."""
        js_dir = SITE_DIR / "assets" / "js"
        js_files = sorted(js_dir.glob("*.js"))
        self.assertTrue(
            {"institutions-atlas.js", "lab-overlays.js", "site.js", "sovereign-authorities.js"}.issubset(
                {p.name for p in js_files}
            ),
        )
        forbidden_tokens = (
            ".innerHTML",
            ".outerHTML",
            "insertAdjacentHTML",
            "eval(",
            "new Function",
            "XMLHttpRequest",
            "fetch(",
        )
        node_bin = shutil.which("node")
        for js_path in js_files:
            code = js_path.read_text(encoding="utf-8")
            for tok in forbidden_tokens:
                self.assertNotIn(tok, code, f"{js_path.name} contains forbidden unsafe API {tok!r}")
            ext_urls = re.findall(r"https?://[^\s'\"`]+", code)
            self.assertEqual(ext_urls, [], f"{js_path.name} contains external URL(s): {ext_urls}")
            if node_bin:
                proc = subprocess.run(
                    [node_bin, "--check", str(js_path)],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                self.assertEqual(proc.returncode, 0, f"node --check failed on {js_path.name}: {proc.stderr}")

        if not node_bin:
            return

        # Execute institutions-atlas.js, lab-overlays.js, and sovereign-authorities.js in Node VM
        # against the actual embedded JSON payloads from site/content/labs/.
        cases = (
            ("institutions.html", "institutions-atlas.js", "institutions-atlas-data"),
            ("lab-overlays.html", "lab-overlays.js", "lab-overlays-data"),
            ("sovereign-authorities.html", "sovereign-authorities.js", "sovereign-authorities-data"),
        )
        vm_harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.env.JS_PATH, "utf8");
const payloadJson = fs.readFileSync(process.env.PAYLOAD_PATH, "utf8");
const payloadAttrId = process.env.PAYLOAD_ID;

function makeNode(tag, id) {
  const attrs = {};
  const children = [];
  return {
    tagName: tag.toUpperCase(),
    id: id || "",
    className: "",
    textContent: id === payloadAttrId ? payloadJson : "",
    value: "",
    hidden: false,
    disabled: false,
    style: {},
    children,
    get firstChild() { return children[0] || null; },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) {
      if (k === "data-payload" && id === payloadAttrId) return payloadJson;
      return k in attrs ? attrs[k] : null;
    },
    appendChild(c) { children.push(c); return c; },
    removeChild(c) { const i = children.indexOf(c); if (i >= 0) children.splice(i, 1); },
    addEventListener() {},
    querySelectorAll() { return []; },
    querySelector() { return null; },
    classList: { add() {}, remove() {}, toggle() {}, contains() { return false; } }
  };
}
const nodes = {};
nodes[payloadAttrId] = makeNode("script", payloadAttrId);
global.window = {
  matchMedia: () => ({ matches: false }),
  addEventListener: () => {},
  location: { hash: "", pathname: "/labs/", search: "" },
  history: { replaceState: () => {} }
};
global.document = {
  documentElement: { classList: { add: () => {} }, clientHeight: 800 },
  getElementById: (id) => nodes[id] || (nodes[id] = makeNode("div", id)),
  querySelector: () => null,
  querySelectorAll: () => [],
  addEventListener: () => {},
  createElement: (tag) => makeNode(tag, ""),
  createTextNode: (t) => ({ nodeType: 3, textContent: String(t) })
};
vm.runInThisContext(code);
console.log("OK");
"""
        for html_name, js_name, payload_id in cases:
            raw_html = (SITE_DIR / "content" / "labs" / html_name).read_text(encoding="utf-8")
            m_attr = re.search(
                rf'id=["\']{re.escape(payload_id)}["\'][^>]*\bdata-payload=(["\'])(.*?)\1',
                raw_html,
                re.S,
            )
            if m_attr:
                payload_raw = html.unescape(m_attr.group(2))
            else:
                m_script = re.search(
                    rf'<script[^>]*\bid=["\']{re.escape(payload_id)}["\'][^>]*>(.*?)</script>',
                    raw_html,
                    re.S,
                )
                self.assertIsNotNone(m_script, f"Missing #{payload_id} JSON payload in {html_name}")
                payload_raw = m_script.group(1)
            payload_data = json.loads(payload_raw)
            self.assertIsInstance(payload_data, (dict, list))
            with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tf:
                tf.write(payload_raw)
                tf_path = Path(tf.name)
            try:
                env = dict(
                    os.environ,
                    JS_PATH=str(js_dir / js_name),
                    PAYLOAD_PATH=str(tf_path),
                    PAYLOAD_ID=payload_id,
                )
                proc = subprocess.run(
                    [node_bin, "-e", vm_harness],
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    f"Node VM execution failed for {js_name}: {proc.stderr}",
                )
            finally:
                tf_path.unlink(missing_ok=True)

    def test_03_site_svgs_legible_and_dark_mode_contrast_guarded(self) -> None:
        """All content SVGs are well-formed XML, >= 11px font, and guard light rects when var(--ex-ink) is used."""
        for html_path in sorted((SITE_DIR / "content").rglob("*.html")):
            raw = html_path.read_text(encoding="utf-8")
            for fig in re.finditer(r'<figure\b[^>]*id=["\']([^"\']+)["\'][^>]*>(.*?)</figure>', raw, re.S):
                fid, body = fig.group(1), fig.group(2)
                for svg in re.findall(r"<svg\b[^>]*>.*?</svg>", body, re.S):
                    xml_src = (
                        svg
                        if "xmlns=" in svg
                        else svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                    )
                    ET.fromstring(xml_src)
                    for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg):
                        self.assertGreaterEqual(
                            float(fs),
                            11.0,
                            f"{html_path.relative_to(SITE_DIR)} #{fid} has SVG font-size {fs} < 11px",
                        )
                    has_light_rect = bool(
                        re.search(r'<rect\b[^>]*fill=["\']#(?:FAF3EA|FDFBF7|FFFDF9|FFFFFF|fff)["\']', svg, re.I)
                    )
                    has_var_ink = (
                        "var(--ex-ink)" in svg or "var(--ex-muted)" in svg or "var(--ex-body)" in svg
                    )
                    if has_light_rect and has_var_ink and 'opacity="0.01"' not in svg:
                        self.assertIn(
                            'rect[fill="#FAF3EA"]',
                            body,
                            f"{html_path.relative_to(SITE_DIR)} #{fid} has light rect + var(--ex-ink) without dark override",
                        )


if __name__ == "__main__":
    unittest.main()
