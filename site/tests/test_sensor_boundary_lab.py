import json
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import unittest


SITE_ROOT = Path(__file__).resolve().parent.parent
SRC_HTML = SITE_ROOT / "content" / "labs" / "sensor-boundary.html"
LABS_INDEX_HTML = SITE_ROOT / "content" / "labs" / "index.html"
SITE_JS = SITE_ROOT / "assets" / "js" / "site.js"
DIST_HTML = SITE_ROOT / "dist" / "labs" / "sensor-boundary" / "index.html"


class TestSensorBoundaryLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = SRC_HTML.read_text(encoding="utf-8")
        cls.labs_index = LABS_INDEX_HTML.read_text(encoding="utf-8")
        cls.js = SITE_JS.read_text(encoding="utf-8")
        parts = cls.raw.split("---", 2)
        cls.front_matter = parts[1] if len(parts) >= 3 else ""
        cls.body = parts[2] if len(parts) >= 3 else cls.raw

    def test_files_and_cross_links_exist(self) -> None:
        self.assertTrue(SRC_HTML.exists(), "Missing site/content/labs/sensor-boundary.html")
        self.assertIn('href="/labs/sensor-boundary/"', self.labs_index)
        self.assertIn('href="/labs/protocol-inspector/"', self.body)
        self.assertIn('href="/labs/shared-horizon/"', self.body)
        self.assertIn('href="/research/"', self.body)
        if DIST_HTML.exists():
            dist_txt = DIST_HTML.read_text(encoding="utf-8")
            self.assertIn('id="sim-panel-sensor"', dist_txt)
            self.assertIn('id="ex-sensor-wind-tunnel"', dist_txt)

    def test_accessible_controls_and_presets(self) -> None:
        for preset in ("naive", "partial", "default"):
            self.assertRegex(
                self.body,
                rf'<button[^>]+type="button"[^>]+data-preset="{preset}"[^>]+aria-pressed="(?:true|false)"',
            )
        for ctrl_id in (
            "sim-sensor-channels",
            "sim-sensor-spot",
            "sim-sensor-lineages",
            "sim-sensor-window",
        ):
            self.assertIn(f'for="{ctrl_id}"', self.body)
            self.assertIn(f'id="{ctrl_id}"', self.body)
            self.assertIn(f'id="{ctrl_id}-out"', self.body)
            self.assertRegex(self.body, rf'id="{ctrl_id}"[^>]*aria-valuetext="[^"]+"')

    def test_svg_accessibility_and_legibility(self) -> None:
        svg_match = re.search(
            r'<figure class="explainer" id="ex-sensor-wind-tunnel">\s*<svg([^>]*)>(.*?)</svg>',
            self.body,
            re.S,
        )
        self.assertIsNotNone(svg_match, "Missing #ex-sensor-wind-tunnel explainer SVG")
        svg_attrs, svg_inner = svg_match.group(1), svg_match.group(2)
        self.assertIn('viewBox="0 0 680 296"', svg_attrs)
        self.assertIn('data-rich-viz="true"', svg_attrs)
        self.assertIn('role="group"', svg_attrs)
        self.assertIn('aria-labelledby="ex-sensor-wt-title ex-sensor-wt-desc"', svg_attrs)
        self.assertIn('id="ex-sensor-wt-title"', svg_inner)
        self.assertIn('id="ex-sensor-wt-desc"', svg_inner)

        font_sizes = [float(x) for x in re.findall(r'font-size="([0-9.]+)"', svg_inner)]
        self.assertGreaterEqual(len(font_sizes), 15)
        for fs in font_sizes:
            self.assertGreaterEqual(fs, 11.0, f"SVG font-size {fs}px below 10.5px legibility floor")

        x_coords = [float(x) for x in re.findall(r'\bx="([0-9.]+)"', svg_inner)]
        for x in x_coords:
            self.assertLessEqual(x, 672.0, f"SVG text/rect x={x} risks horizontal clipping in 680px viewBox")

    def test_static_baseline_matches_redteam_benchmark(self) -> None:
        self.assertIn("0.05% vs 81.9%", self.body)
        self.assertIn("0 B / 4.4 MB sealed", self.body)
        self.assertIn("0.0% (human review)", self.body)
        self.assertIn("0-cent drift (exact)", self.body)
        for idx in range(6):
            self.assertIn(f'id="sim-p3-bar-{idx}"', self.body)
            self.assertIn(f'id="sim-p3-val-{idx}"', self.body)

    def test_everyday_voice_humanizer_and_anti_leak_gates(self) -> None:
        exempt_re = re.compile(
            r'<aside\b[^>]*\bclass="for-researchers"[^>]*>.*?</aside>'
            r'|<section\b[^>]*\bclass="footnotes"[^>]*>.*?</section>'
            r'|<style\b[^>]*>.*?</style>'
            r'|<svg\b[^>]*>.*?</svg>',
            re.S | re.I,
        )
        everyday_html = exempt_re.sub(" ", self.body)
        everyday_html = re.sub(r"<sup\b[^>]*>.*?</sup>", "", everyday_html, flags=re.S | re.I)

        self.assertNotIn("—", everyday_html)
        self.assertNotIn("–", everyday_html)

        lower_text = re.sub(r"<[^>]+>", " ", self.front_matter + " " + everyday_html).lower()
        for leak in (
            "sensorium",
            "markov",
            "exocortex",
            "base thesis",
            "pre-adc",
            "somatic witness",
            "mmct",
            "object-capability",
            "demurrage",
        ):
            self.assertNotIn(leak, lower_text, f"Internal architecture term '{leak}' leaked into everyday prose")

        self.assertNotIn("pre-adc", self.raw.lower(), "Retired buzzword Pre-ADC must not appear anywhere")

        for ai_word in (
            "delve", "tapestry", "testament", "underscore", "showcase",
            "foster", "pivotal", "intricate", "realm", "vibrant",
            "seamless", "crucial", "landscape", "beacon", "harness",
        ):
            self.assertIsNone(
                re.search(rf"\b{ai_word}\b", lower_text),
                f"Stock AI word '{ai_word}' found in everyday prose",
            )

        self.assertIsNone(
            re.search(r"\bnot (?:just|only|merely)\b.*?\bbut\b", lower_text),
            "Negative parallelism found in everyday prose",
        )

        paragraphs = re.findall(r"<p\b[^>]*>(.*?)</p>", everyday_html, re.S | re.I)
        sentences = []
        for p in paragraphs:
            clean_p = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip()
            for s in re.split(r"[.!?]+(?:\s+|$)", clean_p):
                words = s.strip().split()
                if len(words) >= 3:
                    sentences.append(s.strip())
                    self.assertLessEqual(
                        len(words),
                        34,
                        f"Sentence exceeds 34-word limit ({len(words)} words): {s.strip()}",
                    )

        self.assertGreaterEqual(len(sentences), 12)
        med = statistics.median(len(s.split()) for s in sentences)
        self.assertLessEqual(med, 22.0, f"Median sentence length {med:.1f} exceeds 22 words")

    def test_primary_source_citations_present(self) -> None:
        for ref in (
            "https://doi.org/10.1145/3176402",
            "https://doi.org/10.1109/SP.2017.66",
            "https://doi.org/10.1109/TSE.1986.6312924",
            "https://doi.org/10.1056/NEJMc2029240",
            "https://www.rfc-editor.org/rfc/rfc9334",
            "https://doi.org/10.2307/3003562",
        ):
            self.assertIn(ref, self.body)

    def test_progressive_js_safety_and_interactive_behavior(self) -> None:
        self.assertIn('getElementById("sim-panel-sensor")', self.js)
        for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "eval(", "new Function(", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(forbidden, self.js)

        node_bin = shutil.which("node")
        if not node_bin:
            return

        harness_script = r"""
const fs = require("fs");
const jsCode = fs.readFileSync(process.env.SITE_JS_PATH, "utf8");

function makeEl(id, initialAttrs = {}, initialText = "") {
  const attrs = Object.assign({}, initialAttrs);
  const listeners = {};
  const classes = new Set((initialAttrs.class || "").split(/\s+/).filter(Boolean));
  return {
    id,
    value: initialAttrs.value || "",
    textContent: initialText,
    disabled: false,
    firstChild: null,
    style: {},
    classList: {
      add: (c) => classes.add(c),
      remove: (c) => classes.delete(c),
      toggle: (c, force) => {
        if (force === undefined) {
          if (classes.has(c)) { classes.delete(c); return false; }
          classes.add(c); return true;
        }
        if (force) classes.add(c); else classes.delete(c);
        return Boolean(force);
      },
      contains: (c) => classes.has(c)
    },
    getAttribute: (k) => (k in attrs ? attrs[k] : null),
    setAttribute: (k, v) => { attrs[k] = String(v); },
    addEventListener: (ev, fn) => { (listeners[ev] = listeners[ev] || []).push(fn); },
    trigger: (ev) => { (listeners[ev] || []).forEach((fn) => fn({ preventDefault: () => {} })); }
  };
}

const els = {
  "sim-sensor-channels": makeEl("sim-sensor-channels", { value: "3" }),
  "sim-sensor-spot": makeEl("sim-sensor-spot", { value: "80" }),
  "sim-sensor-lineages": makeEl("sim-sensor-lineages", { value: "4" }),
  "sim-sensor-window": makeEl("sim-sensor-window", { value: "100" }),
  "sim-sensor-channels-out": makeEl("sim-sensor-channels-out"),
  "sim-sensor-spot-out": makeEl("sim-sensor-spot-out"),
  "sim-sensor-lineages-out": makeEl("sim-sensor-lineages-out"),
  "sim-sensor-window-out": makeEl("sim-sensor-window-out"),
  "sim-p3-kpi-fail": makeEl("sim-p3-kpi-fail"),
  "sim-p3-kpi-diary": makeEl("sim-p3-kpi-diary"),
  "sim-p3-kpi-bias": makeEl("sim-p3-kpi-bias"),
  "sim-p3-kpi-escrow": makeEl("sim-p3-kpi-escrow"),
  "sim-p3-readout": makeEl("sim-p3-readout"),
  "sim-p3-status-text": makeEl("sim-p3-status-text")
};
for (let i = 0; i < 6; i++) {
  els["sim-p3-bar-" + i] = makeEl("sim-p3-bar-" + i);
  els["sim-p3-val-" + i] = makeEl("sim-p3-val-" + i);
}
const btnNaive = makeEl("btn-naive", { "data-preset": "naive" });
const btnPartial = makeEl("btn-partial", { "data-preset": "partial" });
const btnDefault = makeEl("btn-default", { "data-preset": "default", class: "is-active" });
const panel = makeEl("sim-panel-sensor");
panel.querySelectorAll = (sel) => sel === ".sim-preset-btn" ? [btnNaive, btnPartial, btnDefault] : [];
els["sim-panel-sensor"] = panel;

global.window = {
  matchMedia: () => ({ matches: false }),
  addEventListener: () => {},
  location: { hash: "", pathname: "/labs/sensor-boundary/", search: "" },
  history: { replaceState: () => {} }
};
global.document = {
  documentElement: { classList: { add: () => {} }, clientHeight: 800 },
  getElementById: (id) => els[id] || null,
  querySelector: () => null,
  querySelectorAll: () => [],
  addEventListener: () => {},
  createElement: (tag) => makeEl(tag)
};

const vm = require("vm");
vm.runInThisContext(jsCode);

const initial = {
  fail: els["sim-p3-kpi-fail"].textContent,
  diary: els["sim-p3-kpi-diary"].textContent,
  escrow: els["sim-p3-kpi-escrow"].textContent,
  defaultPressed: btnDefault.getAttribute("aria-pressed")
};

btnNaive.trigger("click");
const afterNaive = {
  fail: els["sim-p3-kpi-fail"].textContent,
  diary: els["sim-p3-kpi-diary"].textContent,
  escrow: els["sim-p3-kpi-escrow"].textContent,
  naivePressed: btnNaive.getAttribute("aria-pressed"),
  val0: els["sim-p3-val-0"].textContent
};

btnPartial.trigger("click");
const afterPartial = {
  fail: els["sim-p3-kpi-fail"].textContent,
  escrow: els["sim-p3-kpi-escrow"].textContent,
  partialPressed: btnPartial.getAttribute("aria-pressed")
};

console.log(JSON.stringify({ initial, afterNaive, afterPartial }));
"""
        import os
        env = dict(os.environ, SITE_JS_PATH=str(SITE_JS))
        proc = subprocess.run(
            [node_bin, "-e", harness_script],
            env=env,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        res = json.loads(proc.stdout.strip())
        self.assertEqual(res["initial"]["fail"], "0.05% vs 81.9%")
        self.assertEqual(res["initial"]["diary"], "0 B / 4.4 MB sealed")
        self.assertEqual(res["initial"]["escrow"], "0-cent drift (exact)")
        self.assertEqual(res["initial"]["defaultPressed"], "true")

        self.assertEqual(res["afterNaive"]["fail"], "81.9% vs 81.9%")
        self.assertEqual(res["afterNaive"]["diary"], "0 B / 4.4 MB sealed")
        self.assertEqual(res["afterNaive"]["escrow"], "0-cent drift (exact)")
        self.assertEqual(res["afterNaive"]["naivePressed"], "true")
        self.assertEqual(res["afterNaive"]["val0"], "81.6%")

        self.assertEqual(res["afterPartial"]["fail"], "29.2% vs 81.9%")
        self.assertEqual(res["afterPartial"]["escrow"], "0-cent drift (exact)")
        self.assertEqual(res["afterPartial"]["partialPressed"], "true")


if __name__ == "__main__":
    unittest.main()
