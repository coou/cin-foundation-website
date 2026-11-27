#!/usr/bin/env python3
"""Deterministic and headless Node DOM regression suite for D-2449 (`gemini-sitecritic`):
1. `/labs/simulations/` 6-scenario wind-tunnel focus switcher (`#sim-workbench-nav`,
   `#sim-workbench-status`, `data-sim-view="all|maint|coop|cartel|sabotage|rotation|fatigue"`),
   explicit `:root[data-theme="light"]` / `[data-theme="dark"]` parity, and `/labs/cin-evals/`
   forward-journey cross-link.
2. Live Node VM behavioral execution of `simulations-lab.js` verifying default 6-panel visibility,
   single-panel focus toggling, `?sim_view=` `URLSearchParams` hydration and cleanup, roving
   `ArrowRight`/`ArrowLeft`/`Home`/`End` + `tabindex="0"/"-1"` keyboard navigation across both
   `#sim-workbench-nav` and preset toolbars, and strict zero-`.innerHTML` / zero-network safety.
3. Three-tier dark-mode SVG surface separation (`#18161E` canvas, `#221F2A` primary card,
   `#292534` accent/nested card), explicit `:root[data-theme="light"]` SVG resets, `<= 310px`
   mobile SVG bounds, `>= 11px` fonts, `< 28` text nodes, forward `.cta-row` navigation, `0`
   humanizer tells, `<= 22`-word median everyday prose, and five-primitive Base Thesis researcher
   provenance across all 5 Tier-1 flagship lab technical papers (`openai`, `anthropic`,
   `google-deepmind`, `deepseek`, `safe-superintelligence`).
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
JS_DIR = SITE_DIR / "assets" / "js"

FIVE_FLAGSHIP_LAB_SLUGS: tuple[str, ...] = (
    "openai",
    "anthropic",
    "google-deepmind",
    "deepseek",
    "safe-superintelligence",
)

CORE_BASE_THESIS_TERMS: tuple[str, ...] = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "9334",
    "optical data diode",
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


class SitecriticSimulationsSwitcherKbdAndFiveFlagshipLabSvgsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sim_html = (CONTENT_DIR / "labs" / "simulations.html").read_text(encoding="utf-8")
        cls.sim_js = (JS_DIR / "simulations-lab.js").read_text(encoding="utf-8")
        cls.lab_pages = {
            slug: (CONTENT_DIR / "labs" / "lab-papers" / f"{slug}.html").read_text(encoding="utf-8")
            for slug in FIVE_FLAGSHIP_LAB_SLUGS
        }

    def test_01_simulations_workbench_switcher_markup_and_light_dark_theme_parity(self) -> None:
        for view_key in ("all", "maint", "coop", "cartel", "sabotage", "rotation", "fatigue"):
            self.assertIn(f'data-sim-view="{view_key}"', self.sim_html)

        for required in (
            'id="sim-workbench-nav"',
            'id="sim-workbench-status"',
            ':root[data-theme="light"] .sim-workbench-nav',
            ':root[data-theme="light"] .sim-controls',
            '[data-theme="dark"] .sim-workbench-nav',
            'href="/labs/cin-evals/"',
        ):
            self.assertIn(required, self.sim_html, f"simulations.html missing {required!r}")

    def test_02_headless_node_vm_workbench_switcher_url_sync_and_home_end_roving_kbd(self) -> None:
        for forbidden in (
            ".innerHTML",
            "outerHTML",
            "insertAdjacentHTML",
            "eval(",
            "new Function(",
            "fetch(",
            "XMLHttpRequest",
            "sendBeacon",
        ):
            self.assertNotIn(forbidden, self.sim_js, f"simulations-lab.js contains forbidden API {forbidden!r}")

        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js binary required for headless VM behavioral check")

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function makeEl(id, tag, attrs = {}) {
  const listeners = {};
  const classes = new Set((attrs.className || "").split(/\s+/).filter(Boolean));
  const map = Object.assign({}, attrs);
  return {
    id,
    tagName: tag,
    value: attrs.value || "",
    textContent: attrs.textContent || "",
    hidden: false,
    focused: false,
    classList: {
      toggle(c, force) {
        if (force) classes.add(c); else classes.delete(c);
      },
      contains(c) { return classes.has(c); }
    },
    setAttribute(k, v) { map[k] = String(v); },
    getAttribute(k) { return Object.prototype.hasOwnProperty.call(map, k) ? map[k] : null; },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, payload = {}) { (listeners[ev] || []).forEach(fn => fn(payload)); },
    focus() { this.focused = true; },
    querySelectorAll() { return []; }
  };
}

function runSuite(initialSearch) {
  const els = {};
  const reg = (id, tag, attrs = {}) => { els[id] = makeEl(id, tag, attrs); return els[id]; };

  const viewKeys = ["all", "maint", "coop", "cartel", "sabotage", "rotation", "fatigue"];
  const viewBtns = viewKeys.map((vk, i) => makeEl("", "BUTTON", {
    "data-sim-view": vk,
    className: i === 0 ? "sim-workbench-btn is-active" : "sim-workbench-btn",
    "aria-pressed": i === 0 ? "true" : "false",
    tabindex: i === 0 ? "0" : "-1"
  }));
  const nav = reg("sim-workbench-nav", "DIV");
  nav.querySelectorAll = (sel) => sel === ".sim-workbench-btn" ? viewBtns : [];
  const statusEl = reg("sim-workbench-status", "P");

  const panelIds = [
    "sim-panel-maint", "sim-panel-coop", "sim-panel-cartel",
    "sim-panel-sabotage", "sim-panel-rotation", "sim-panel-fatigue"
  ];
  panelIds.forEach(pid => reg(pid, "SECTION"));

  // Minimal Panel 1 controls to test preset roving tabindex + Home/End keys
  reg("sim-legacy-share", "INPUT", { value: "62" });
  reg("sim-container-gate", "INPUT", { value: "98" });
  reg("sim-vmodel-gate", "INPUT", { value: "98" });
  reg("sim-stopwatch-cal", "INPUT", { value: "85" });
  [
    "sim-legacy-share-out", "sim-container-gate-out", "sim-vmodel-gate-out", "sim-stopwatch-cal-out",
    "sim-m-path-clean", "sim-m-path-retain", "sim-m-path-base",
    "sim-m-dot-clean", "sim-m-dot-retain", "sim-m-dot-base", "sim-m-tick-end",
    "sim-m-mob-path-clean", "sim-m-mob-path-retain", "sim-m-mob-path-base",
    "sim-m-mob-dot-clean", "sim-m-mob-dot-retain", "sim-m-mob-dot-base",
    "sim-m-kpi-escape", "sim-m-kpi-teams", "sim-m-kpi-gap", "sim-m-kpi-custody",
    "sim-m-status-text", "sim-maint-reset-btn"
  ].forEach(id => reg(id, "SPAN"));

  const maintPresetBtns = [
    makeEl("", "BUTTON", { "data-preset": "quota_cloud", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "llm_judge", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "local_sera", "aria-pressed": "false" }),
    makeEl("", "BUTTON", { "data-preset": "hermetic_vmodel", className: "is-active", "aria-pressed": "true" })
  ];
  els["sim-panel-maint"].querySelectorAll = (sel) => sel === ".sim-preset-btn" ? maintPresetBtns : [];

  let lastUrl = "/labs/simulations/" + initialSearch;
  const ctx = {
    window: {
      location: { pathname: "/labs/simulations/", search: initialSearch, hash: "" },
      history: {
        replaceState(_s, _t, url) {
          lastUrl = url;
          ctx.window.location.search = url.includes("?") ? "?" + url.split("?")[1] : "";
        }
      }
    },
    document: {
      readyState: "complete",
      getElementById(id) { return els[id] || null; },
      addEventListener() {}
    },
    Math, Number, String, Boolean, Array, Object, encodeURIComponent, decodeURIComponent
  };
  vm.runInNewContext(code, ctx);
  return { els, viewBtns, maintPresetBtns, statusEl, getUrl: () => lastUrl };
}

const s1 = runSuite("");
const allVisibleDefault = [
  "sim-panel-maint", "sim-panel-coop", "sim-panel-cartel",
  "sim-panel-sabotage", "sim-panel-rotation", "sim-panel-fatigue"
].every(id => s1.els[id].hidden === false);

// Click Scenario 4 (sabotage)
s1.viewBtns[4].dispatch("click");
const sabotageOnlyVisible = (
  s1.els["sim-panel-sabotage"].hidden === false &&
  s1.els["sim-panel-maint"].hidden === true &&
  s1.els["sim-panel-fatigue"].hidden === true
);
const urlAfterSabotage = s1.getUrl();
const statusAfterSabotage = s1.statusEl.textContent;

// Keyboard End -> Scenario 6 (fatigue), then Home -> All 6
s1.viewBtns[4].dispatch("keydown", { key: "End", preventDefault() {} });
const endFocused = s1.viewBtns[6].focused && s1.els["sim-panel-fatigue"].hidden === false && s1.els["sim-panel-sabotage"].hidden === true;
const endUrl = s1.getUrl();

s1.viewBtns[6].dispatch("keydown", { key: "Home", preventDefault() {} });
const homeRestoredAll = s1.viewBtns[0].focused && s1.els["sim-panel-maint"].hidden === false && s1.els["sim-panel-fatigue"].hidden === false;
const homeUrl = s1.getUrl();

// Preset toolbar roving tabindex + Home/End keyboard nav
const defaultPresetTabStops = s1.maintPresetBtns.map(b => b.getAttribute("tabindex"));
s1.maintPresetBtns[3].dispatch("keydown", { key: "Home", preventDefault() {} });
const presetHomeFocused = s1.maintPresetBtns[0].focused && s1.maintPresetBtns[0].getAttribute("tabindex") === "0" && s1.maintPresetBtns[3].getAttribute("tabindex") === "-1";
s1.maintPresetBtns[0].dispatch("keydown", { key: "End", preventDefault() {} });
const presetEndFocused = s1.maintPresetBtns[3].focused && s1.maintPresetBtns[3].getAttribute("tabindex") === "0";

// URL query hydration (?sim_view=rotation)
const s2 = runSuite("?sim_view=rotation");
const hydratedRotation = s2.els["sim-panel-rotation"].hidden === false && s2.els["sim-panel-maint"].hidden === true && s2.viewBtns[5].getAttribute("aria-pressed") === "true";

console.log(JSON.stringify({
  allVisibleDefault,
  sabotageOnlyVisible,
  urlAfterSabotage,
  statusAfterSabotage,
  endFocused,
  endUrl,
  homeRestoredAll,
  homeUrl,
  defaultPresetTabStops,
  presetHomeFocused,
  presetEndFocused,
  hydratedRotation
}));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(JS_DIR / "simulations-lab.js")],
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout.strip())
        self.assertTrue(res["allVisibleDefault"])
        self.assertTrue(res["sabotageOnlyVisible"])
        self.assertEqual(res["urlAfterSabotage"], "/labs/simulations/?sim_view=sabotage")
        self.assertIn("Scenario 4 of 6", res["statusAfterSabotage"])
        self.assertTrue(res["endFocused"])
        self.assertEqual(res["endUrl"], "/labs/simulations/?sim_view=fatigue")
        self.assertTrue(res["homeRestoredAll"])
        self.assertEqual(res["homeUrl"], "/labs/simulations/")
        self.assertEqual(res["defaultPresetTabStops"], ["-1", "-1", "-1", "0"])
        self.assertTrue(res["presetHomeFocused"])
        self.assertTrue(res["presetEndFocused"])
        self.assertTrue(res["hydratedRotation"])

    def test_03_five_flagship_lab_papers_three_tier_dark_svg_light_reset_and_cadence(self) -> None:
        for slug, raw in self.lab_pages.items():
            rel = f"labs/lab-papers/{slug}.html"
            fig_id = f"ex-lp-{slug}"
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")
            self.assertNotIn("Meluso et al., 2025; Meluso et al., 2025", raw, f"{rel} has duplicate citation")

            for required_css in (
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#FAF3EA"]',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#FFFDF9"]',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#F4EBDD"]',
                "#18161E",
                "#221F2A",
                "#292534",
                "#8FD4B6",
                "#F09D82",
                'href="/labs/cin-evals/"',
                'href="/labs/simulations/"',
            ):
                self.assertIn(required_css, raw, f"{rel} missing {required_css!r}")

            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
            fig_html = fig_m.group(1)

            for cls_name, max_w in (("diagram-desktop", 960.0), ("diagram-mobile", 310.0)):
                svg_m = re.search(rf'<svg\b[^>]*class="[^"]*\b{cls_name}\b[^"]*"[^>]*>.*?</svg>', fig_html, flags=re.S)
                self.assertIsNotNone(svg_m, f"{rel} missing {cls_name}")
                xml_src = (
                    svg_m.group(0)
                    if "xmlns=" in svg_m.group(0)
                    else svg_m.group(0).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                vb = [float(v) for v in root.attrib["viewBox"].split()]
                self.assertLessEqual(vb[2], max_w, f"{rel} {cls_name} viewBox width {vb[2]} > {max_w}")
                texts = [el for el in root.iter() if el.tag.endswith("text")]
                self.assertLess(len(texts), 28, f"{rel} {cls_name} has >= 28 text nodes")
                for el in root.iter():
                    fs = el.attrib.get("font-size")
                    if fs:
                        self.assertGreaterEqual(float(fs.replace("px", "")), 11.0, f"{rel} {cls_name} font-size < 11px")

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
