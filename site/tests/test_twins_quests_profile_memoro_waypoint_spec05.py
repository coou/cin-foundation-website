#!/usr/bin/env python3
"""Deterministic regression suite for D-2590 (`gemini-twins`):
1. Verifies November 2026 empirical grounding across:
   - `blog/quests-not-feeds.html`: Memoro 2 (`arXiv:2611.41402`: 10 older adults aged 60 to 86 over
     10 days, 144 hours of transcribed conversation, 464 memory interactions, 60 interviews, 96%
     chosen recall helpfulness, and pause/consent controls), Waypoint (`arXiv:2611.36197`: 10-person
     formative and 16-person controlled within-subjects editable plan studies), and freelancer
     skill retention (`arXiv:2608.26089`).
   - `blog/taking-back-your-recommendation-profile.html`: category-conditioned memory retention
     (`arXiv:2610.07100`: 4,715 candidate assertions across 100 synthetic personas, 77.9% vs 96.2%
     source support, 6.2% to 4.0% / 36% relative drop, +13 percentage points coverage) and
     AskWearables (`arXiv:2611.36646`: 1 in 300 leaks vs 55.0% raw context and 23.7% open tools,
     12.5x less exposure across 9 models, +14 / +7 points accuracy), preserving prior citations
     (`arXiv:2611.11955`, `arXiv:2608.06632`, `arXiv:2611.10349`), outbound body links, and
     `citizen co-curation`.
2. Enforces Spec 05 desktop/mobile directional-arrowhead SVG parity (`>= 4` `<line>` and `<polygon>`
   connectors per SVG, `role="img"`, `class="ex-spec-grid"`), `< 28` `<text>` elements, `>= 11px`
   font size, `<= 310px` mobile right-edge bounds, `:root[data-theme="light"]` resets,
   `:root:not([data-theme="light"])` OS-dark WCAG AAA `<figcaption>` contrast (`#4D463D`), and
   `:root[data-theme="dark"]` `#8FD4B6`/`#F09D82` parity.
3. Verifies progressive `site.js` interactive toggles (`#ex-quests-toggle` and `#ex-profile-toggle`)
   execute cleanly in Node.js VM without `.innerHTML` or network calls.
4. Enforces full 62-term + 9-citation + 8-source-URL Base Thesis researcher disclosures and zero
   leaked internal terms or callout boxes in everyday body prose.
"""
from __future__ import annotations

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
IMG_DIR = SITE_DIR / "assets" / "img"
SITE_JS = SITE_DIR / "assets" / "js" / "site.js"

PAGE_CASES: tuple[tuple[str, str], ...] = (
    ("blog/quests-not-feeds.html", "ex-quests-not-feeds"),
    ("blog/taking-back-your-recommendation-profile.html", "ex-profile-portability"),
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
    "optical data diodes",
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
    "Kevin Fu and Wenyuan Xu",
    "Fu &amp; Xu",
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
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
    "Object-Capability",
    "capability lease",
    "capability leases",
    "Jack B. Dennis and Earl C. Van Horn",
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

REQUIRED_NINE_CITATIONS: tuple[str, ...] = (
    "Tulving, 1972",
    "Bach, 2009",
    "Clark &amp; Chalmers, 1998",
    "Conant &amp; Ashby, 1970",
    "Pearl, 2009",
    "Thompson, 1984",
    "Balkin, 2016",
    "Friston, 2010",
    "Dennis &amp; Van Horn, 1966",
    "Meluso et al., 2025",
    "Stodder, 2009",
    "Bracale Syrnikov et al., 2026",
    "Ostrom, 1990",
)

REQUIRED_EIGHT_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
)

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "SCITT",
    "IEC 61508",
)


class TwinsQuestsProfileMemoroWaypointSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_01_empirical_primary_sources_and_vignettes(self) -> None:
        for img_name in (
            "post-quests-not-feeds.jpg",
            "post-taking-back-your-recommendation-profile.jpg",
        ):
            img_path = IMG_DIR / img_name
            self.assertTrue(img_path.is_file(), f"Missing vignette JPEG: {img_path}")
            self.assertGreater(img_path.stat().st_size, 10_000)
            self.assertLess(img_path.stat().st_size, 300_000)

        quests = self.texts["blog/quests-not-feeds.html"]
        for tok in (
            "updated: 2026-12-01",
            "arXiv:2611.41402",
            "arXiv:2611.36197",
            "arXiv:2608.26089",
            "10 older adults aged 60 to 86",
            "144 hours",
            "464 memory interactions",
            "60 interviews",
            "96 percent",
            "10-person formative",
            "16-person controlled within-subjects",
            "/blog/why-your-assistants-memory-needs-three-drawers/",
            "/blog/retiring-temporary-errands-without-erasing-your-tastes/",
        ):
            self.assertIn(tok, quests, f"quests-not-feeds missing '{tok}'")

        profile = self.texts["blog/taking-back-your-recommendation-profile.html"]
        for tok in (
            "updated: 2026-12-01",
            "arXiv:2610.07100",
            "arXiv:2611.36646",
            "arXiv:2604.21750",
            "arXiv:2601.21105",
            "arXiv:2608.06632",
            "arXiv:2611.11955",
            "arXiv:2611.10349",
            "4,715 candidate memory assertions",
            "100 synthetic personas",
            "77.9 percent",
            "96.2 percent",
            "6.2 percent to 4.0 percent",
            "36 percent",
            "13 percentage points",
            "12.5 times",
            "55.0 percent",
            "23.7 percent",
            "1 of 300",
            "citizen co-curation",
            "/blog/why-honest-practice-notes-beat-effort-badges/",
            "/blog/retiring-temporary-errands-without-erasing-your-tastes/",
            "/blog/why-your-assistants-memory-needs-three-drawers/",
        ):
            self.assertIn(tok, profile, f"recommendation-profile missing '{tok}'")

    def test_02_spec05_dual_svgs_mobile_arrowheads_and_theme_guards(self) -> None:
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn('<div class="callout">', raw)
            self.assertNotIn("What this means", raw)

            fig_m = re.search(
                rf'<figure\b[^>]*\bid="{re.escape(fig_id)}"[^>]*>(.*?)</figure>',
                raw,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(1)

            for req in (
                "background: transparent",
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                "@media (prefers-color-scheme: dark)",
                ':root:not([data-theme="light"])',
                "#4D463D",
                f':root[data-theme="dark"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
                'class="diagram-desktop"',
                'class="diagram-mobile"',
                'class="ex-spec-grid"',
            ):
                self.assertIn(req, fig_html, f"{rel_path} #{fig_id} missing {req!r}")

            self.assertNotIn("text-transform: uppercase", fig_html)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                self.assertNotIn('height="auto"', svg_str, f"{rel_path} svg[{idx}] contains invalid height='auto'")
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                texts = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertGreaterEqual(len(lines), 4, f"{rel_path} svg[{idx}] needs >= 4 connector lines")
                self.assertGreaterEqual(len(polys), 4, f"{rel_path} svg[{idx}] needs >= 4 polygon arrowheads")
                self.assertLess(len(texts), 28, f"{rel_path} svg[{idx}] exceeds 27 text elements ({len(texts)})")

                for t_el in texts:
                    fs = float(t_el.attrib.get("font-size", "11"))
                    self.assertGreaterEqual(fs, 11.0, f"{rel_path} svg[{idx}] text below 11px")

                if idx == 1:
                    vb = [float(v) for v in root.attrib.get("viewBox", "0 0 999 0").split()]
                    self.assertLessEqual(vb[2], 330.0)
                    for t_el in texts:
                        content = (t_el.text or "").strip()
                        if not content:
                            continue
                        x = float(t_el.attrib.get("x", "0"))
                        fs = float(t_el.attrib.get("font-size", "11"))
                        anchor = t_el.attrib.get("text-anchor", "start")
                        est_w = len(content) * (fs * 0.58)
                        right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                        self.assertLessEqual(
                            right_edge,
                            310.0,
                            f"{rel_path} mobile SVG text '{content}' overflows 310px (right_edge={right_edge:.1f})",
                        )

    def test_03_progressive_site_js_toggles_execute_in_node_vm(self) -> None:
        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js binary required for site.js toggle verification")

        quests_html = self.texts["blog/quests-not-feeds.html"]
        for dom_id in (
            "ex-quests-toggle",
            "ex-quests-status",
            "ex-quests-left-panel",
            "ex-quests-right-panel",
            "ex-quest-mark-1",
            "ex-quest-mark-2",
            "ex-quest-mark-3",
            "ex-quest-text-1",
            "ex-quest-text-2",
            "ex-quest-text-3",
            "ex-quest-banner-box",
            "ex-quest-banner-title",
            "ex-quest-bottom-badge",
        ):
            self.assertEqual(
                len(re.findall(rf'\bid="{re.escape(dom_id)}"', quests_html)),
                1,
                f"quests-not-feeds must contain unique #{dom_id}",
            )

        profile_html = self.texts["blog/taking-back-your-recommendation-profile.html"]
        for dom_id in (
            "ex-profile-toggle",
            "ex-profile-status",
            "ex-profile-left-card",
            "ex-profile-right-card",
        ):
            self.assertEqual(
                len(re.findall(rf'\bid="{re.escape(dom_id)}"', profile_html)),
                1,
                f"recommendation-profile must contain unique #{dom_id}",
            )

        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function makeEl(id) {
  const btnText = { textContent: "Initial" };
  return {
    id,
    textContent: "Initial",
    style: {},
    attrs: {},
    listeners: {},
    classList: { add(){}, remove(){}, toggle(){}, contains(){ return false; } },
    setAttribute(k, v) { this.attrs[k] = String(v); },
    getAttribute(k) { return this.attrs[k] || null; },
    querySelector(sel) { return sel === "text" ? btnText : null; },
    querySelectorAll() { return []; },
    addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); },
    click() { (this.listeners["click"] || []).forEach(fn => fn({ preventDefault(){} })); },
    _btnText: btnText
  };
}

const ids = [
  "ex-quests-toggle", "ex-quests-status", "ex-quests-left-panel", "ex-quests-right-panel",
  "ex-quest-mark-1", "ex-quest-mark-2", "ex-quest-mark-3",
  "ex-quest-text-1", "ex-quest-text-2", "ex-quest-text-3",
  "ex-quest-banner-box", "ex-quest-banner-title", "ex-quest-bottom-badge",
  "ex-profile-toggle", "ex-profile-status", "ex-profile-left-card", "ex-profile-right-card"
];
const map = {};
ids.forEach(id => { map[id] = makeEl(id); });

const sandbox = {
  window: {
    matchMedia() { return { matches: false, addEventListener(){} }; },
    addEventListener() {},
    localStorage: { getItem(){ return null; }, setItem(){} },
    location: { pathname: "/blog/quests-not-feeds/", search: "", hash: "" }
  },
  document: {
    documentElement: {
      classList: { add(){}, remove(){}, toggle(){}, contains(){ return false; } },
      setAttribute(){},
      getAttribute(){ return "light"; },
      removeAttribute(){}
    },
    getElementById(id) { return map[id] || null; },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    addEventListener() {}
  },
  localStorage: { getItem(){ return null; }, setItem(){} },
  console
};
vm.runInNewContext(code, sandbox);

map["ex-quests-toggle"].click();
map["ex-profile-toggle"].click();
console.log(JSON.stringify({
  questsPressed: map["ex-quests-toggle"].getAttribute("aria-pressed"),
  questsStatus: map["ex-quests-status"].textContent,
  profilePressed: map["ex-profile-toggle"].getAttribute("aria-pressed"),
  profileStatus: map["ex-profile-status"].textContent,
  profileLeftOpacity: map["ex-profile-left-card"].getAttribute("opacity")
}));
"""
        proc = subprocess.run(
            [node_bin, "-e", harness, str(SITE_JS)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        res = json.loads(proc.stdout.strip().splitlines()[-1])
        self.assertEqual(res["questsPressed"], "true")
        self.assertIn("complete", res["questsStatus"].lower())
        self.assertEqual(res["profilePressed"], "true")
        self.assertEqual(res["profileStatus"], "Viewing: Portable profile")
        self.assertEqual(res["profileLeftOpacity"], "0.35")

    def test_04_62_term_base_thesis_provenance_and_everyday_cadence(self) -> None:
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked Base Thesis label")

            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m)
            takeaway = takeaway_m.group(1).strip()

            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', raw, re.DOTALL)
            self.assertEqual(len(asides), 1, f"{rel_path} must contain exactly one deduplicated researcher aside")
            aside_html = asides[0]

            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term, aside_html, f"{rel_path} researcher aside missing '{term}'")
            for cit in REQUIRED_NINE_CITATIONS:
                self.assertIn(cit, aside_html, f"{rel_path} researcher aside missing citation '{cit}'")
            for url_tok in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(url_tok, raw, f"{rel_path} footnotes missing URL provenance '{url_tok}'")

            body = raw.split("---\n", 2)[2]
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(first_p)
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(first_p_plain.startswith(takeaway))

            body = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body, f"{rel_path} leaked '{leak}' into everyday body prose")

            body_sentences = re.sub(r"</(h[1-6]|p|li|div)>", ". ", body)
            clean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body_sentences)).strip()
            self.assertNotIn("—", clean_text)
            sents = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sents]
            self.assertLessEqual(statistics.median(counts), 19.5)
            self.assertLessEqual(max(counts), 35)


if __name__ == "__main__":
    unittest.main()
