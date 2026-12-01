"""Pages about real labs and governments must not imply a CIN liaison, engagement, or partnership."""
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest

SITE = Path(__file__).resolve().parents[1]
CONTENT = SITE / "content"
LABS = CONTENT / "labs"
DIST = SITE / "dist"
JS_DIR = SITE / "assets" / "js"

VISIBLE = re.compile(r">[^<]*\bLiaison\b[^<]*<|Liaison(?::|\s*·)\s*cin\.|<code>cin\.(?:liaison|sovereign)\.", re.I)
FORBIDDEN_ENGAGEMENT = re.compile(r"we engage (?:around )?4|\bparticipating labs\b|Integrated\s*·\s*SAF", re.I)


class NoImpliedAffiliation(unittest.TestCase):
    def test_no_liaison_claims_in_visible_text(self):
        bad = []
        for page in LABS.rglob("*.html"):
            text = page.read_text(encoding="utf8")
            # drop hidden JSON payloads; their ids are labelled as hypothetical agent templates by the scripts
            text = re.sub(r'data-payload="[^"]*"', "", text)
            if VISIBLE.search(text):
                bad.append(str(page.relative_to(LABS)))
        self.assertEqual(bad, [], "pages implying a liaison: %s" % bad)

    def test_no_implied_engagement_or_participation_in_built_pages(self):
        if not DIST.exists() or not any(DIST.rglob("*.html")):
            subprocess.run([sys.executable, str(SITE / "build.py")], check=True, capture_output=True)
        built_pages = sorted(DIST.rglob("*.html"))
        self.assertGreaterEqual(len(built_pages), 200, "expected built HTML pages under site/dist/")

        bad_dist = []
        for page in built_pages:
            text = page.read_text(encoding="utf8")
            m = FORBIDDEN_ENGAGEMENT.search(text)
            if m:
                bad_dist.append(f"{page.relative_to(DIST).as_posix()}: {m.group(0)!r}")
        self.assertEqual(bad_dist, [], "built pages implying lab engagement or participation: %s" % bad_dist)

        bad_content = []
        for page in sorted(CONTENT.rglob("*.html")):
            text = page.read_text(encoding="utf8")
            m = FORBIDDEN_ENGAGEMENT.search(text)
            if m:
                bad_content.append(f"{page.relative_to(CONTENT).as_posix()}: {m.group(0)!r}")
        self.assertEqual(bad_content, [], "source pages implying lab engagement or participation: %s" % bad_content)

        overlays_js = (JS_DIR / "lab-overlays.js").read_text(encoding="utf8")
        sovereign_js = (JS_DIR / "sovereign-authorities.js").read_text(encoding="utf8")
        self.assertIn("What we propose (no affiliation)", overlays_js)
        self.assertIn("What we propose (no affiliation)", sovereign_js)
        self.assertIn("UNREVIEWED BY ORG", overlays_js)
        self.assertNotIn("PROPOSED JOINT ENGAGEMENT BRIEF", overlays_js)

    def test_workbench_scripts_do_not_render_liaison_labels(self):
        bad = []
        for name in ("sovereign-authorities.js", "lab-overlays.js"):
            text = (JS_DIR / name).read_text(encoding="utf-8")
            if re.search(r"LIAISON|textContent:[^\n]*specialized_agent_id", text):
                bad.append(name)
        self.assertEqual(bad, [], "scripts rendering liaison labels or internal ids: %s" % bad)

    def test_workbench_runtime_dom_omits_liaison_and_internal_ids(self):
        node_bin = shutil.which("node")
        if not node_bin:
            self.skipTest("node binary required for runtime workbench DOM harness")

        harness = r"""
const fs = require("fs");
const vm = require("vm");

function runWorkbench(scriptPath, payloadFile, dataId, pairId, rowsId, pathname) {
  const idMap = {};
  class MockNode {
    constructor(tag) {
      this.tagName = String(tag || "DIV").toUpperCase();
      this.className = "";
      this._textContent = "";
      this.hidden = false;
      this.disabled = false;
      this.value = "";
      this.selected = false;
      this.attrs = {};
      this.children = [];
      this.parentNode = null;
      this.listeners = {};
    }
    get firstChild() { return this.children.length ? this.children[0] : null; }
    get textContent() {
      if (this.children.length === 0) return this._textContent;
      return this.children.map((c) => c.textContent).join(" ");
    }
    set textContent(v) {
      this.children = [];
      this._textContent = String(v == null ? "" : v);
    }
    setAttribute(k, v) {
      const sv = String(v);
      this.attrs[k] = sv;
      if (k === "id") idMap[sv] = this;
    }
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; }
    appendChild(child) {
      if (!child) return child;
      child.parentNode = this;
      this.children.push(child);
      if (child.attrs && child.attrs.id) idMap[child.attrs.id] = child;
      return child;
    }
    removeChild(child) {
      const i = this.children.indexOf(child);
      if (i >= 0) this.children.splice(i, 1);
      return child;
    }
    addEventListener(ev, fn) {
      if (!this.listeners[ev]) this.listeners[ev] = [];
      this.listeners[ev].push(fn);
    }
    trigger(ev) {
      for (const fn of (this.listeners[ev] || [])) fn({ key: "", preventDefault() {} });
    }
    findAll(pred, out = []) {
      if (pred(this)) out.push(this);
      for (const c of this.children) {
        if (c && c.findAll) c.findAll(pred, out);
      }
      return out;
    }
    querySelectorAll() { return []; }
  }

  const dataNode = new MockNode("script");
  dataNode.setAttribute("id", dataId);
  dataNode.setAttribute("data-payload", fs.readFileSync(payloadFile, "utf8"));
  const pairStage = new MockNode("div");
  pairStage.setAttribute("id", pairId);
  const rowsHost = new MockNode("div");
  rowsHost.setAttribute("id", rowsId);

  let currentUrl = "https://cintnet.org" + pathname;
  const sandbox = {
    URLSearchParams,
    URL,
    window: {
      location: { pathname, search: "", hash: "", get href() { return currentUrl; } },
      history: { replaceState(_s, _t, u) { currentUrl = u; } }
    },
    document: {
      readyState: "complete",
      getElementById(id) { return idMap[id] || null; },
      createElement(tag) { return new MockNode(tag); },
      createTextNode(txt) { const n = new MockNode("#text"); n._textContent = String(txt); return n; },
      addEventListener() {}
    }
  };
  vm.runInNewContext(fs.readFileSync(scriptPath, "utf8"), sandbox);
  const comparatorText = pairStage.textContent;
  const inspectBtns = rowsHost.findAll((n) => n.getAttribute && n.getAttribute("data-inspect-id"));
  if (!inspectBtns.length) throw new Error("Expected inspect brief button in " + pathname);
  inspectBtns[0].trigger("click");
  const firstId = inspectBtns[0].getAttribute("data-inspect-id");
  const drawerPrefix = pairId.startsWith("sa-") ? "sa-drawer-" : "lo-drawer-";
  const drawer = idMap[drawerPrefix + firstId];
  if (!drawer) throw new Error("Expected expanded drawer for " + firstId);
  console.log(JSON.stringify({ comparatorText, drawerText: drawer.textContent }));
}

const cfg = JSON.parse(process.argv[1]);
runWorkbench(cfg.scriptPath, cfg.payloadFile, cfg.dataId, cfg.pairId, cfg.rowsId, cfg.pathname);
"""
        import tempfile

        cases = (
            (
                LABS / "sovereign-authorities.html",
                JS_DIR / "sovereign-authorities.js",
                "sovereign-authorities-data",
                "sa-pair-stage",
                "sa-rows",
                "/labs/sovereign-authorities/",
            ),
            (
                LABS / "lab-overlays.html",
                JS_DIR / "lab-overlays.js",
                "lab-overlays-data",
                "lo-pair-stage",
                "lo-rows",
                "/labs/lab-overlays/",
            ),
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            for html_path, js_path, data_id, pair_id, rows_id, route in cases:
                raw_html = html_path.read_text(encoding="utf-8")
                m = re.search(rf'id="{re.escape(data_id)}"[^>]*data-payload="([^"]+)"', raw_html)
                self.assertIsNotNone(m, f"missing data-payload in {html_path.name}")
                payload_file = Path(tmpdir) / f"{data_id}.json"
                payload_file.write_text(html.unescape(m.group(1)), encoding="utf-8")
                proc = subprocess.run(
                    [
                        node_bin,
                        "-e",
                        harness,
                        json.dumps(
                            {
                                "scriptPath": str(js_path),
                                "payloadFile": str(payload_file),
                                "dataId": data_id,
                                "pairId": pair_id,
                                "rowsId": rows_id,
                                "pathname": route,
                            }
                        ),
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=True,
                )
                out = json.loads(proc.stdout.strip())
                for view_name, view_text in (("comparator", out["comparatorText"]), ("drawer", out["drawerText"])):
                    self.assertIn("What we propose (no affiliation)", view_text, f"{route} {view_name}")
                    self.assertIsNone(
                        re.search(r"\bLIAISON\b|cin\.(?:sovereign|liaison)\.|PROPOSED CIN AGENT ROLE", view_text, re.I),
                        f"unexpected liaison/internal label in {route} {view_name}: {view_text[:300]}",
                    )


if __name__ == "__main__":
    unittest.main()
