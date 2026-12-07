#!/usr/bin/env python3
"""Deterministic regression suite for the visual and 3D sensor privacy essay
('Why blurring a face no longer hides who was in the room', D-2612):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-visual-privacy-gate) with symmetric light/dark
  CSS variables (#8FD4B6/#F09D82), unboxed transparent canvas, >= 11px typography, < 28 text
  nodes per SVG, mobile right-edge <= 310px, >= 4 <line> and >= 2 <polygon> connectors, and
  progressive site.js toggle (#ex-veil-toggle) verified in Node VM
- Five verified November 2026 arXiv primary sources (2611.40506, 2611.41205, 2611.10578,
  2611.41402, 2611.36646) plus December 1, 2026 AT Protocol Spaces beta and reciprocal inbound
  links from two conflict-free Seeing essays
- Claim-first everyday prose invariants (<= 20-word median, <= 35-word max, < 70-word blocks,
  zero em-dashes, zero negative parallelisms, zero leaked internal architecture labels) and full
  five-primitive researcher grounding.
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
ESSAY_PATH = (
    SITE_DIR
    / "content"
    / "blog"
    / "why-blurring-a-face-no-longer-hides-who-was-in-the-room.html"
)
SENSOR_PATH = (
    SITE_DIR / "content" / "blog" / "why-a-signed-sensor-can-still-be-fooled.html"
)
POSTMARKS_PATH = (
    SITE_DIR / "content" / "blog" / "postmarks-for-the-real-world.html"
)
IMG_PATH = (
    SITE_DIR
    / "assets"
    / "img"
    / "post-why-blurring-a-face-no-longer-hides-who-was-in-the-room.jpg"
)
SITE_JS = SITE_DIR / "assets" / "js" / "site.js"

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "arXiv:2611.40506",
    "arXiv:2611.41205",
    "arXiv:2611.10578",
    "arXiv:2611.41402",
    "arXiv:2611.36646",
)

REQUIRED_FIVE_PRIMITIVE_TERMS: tuple[str, ...] = (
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
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu",
    "Xu",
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
    "Dennis",
    "Van Horn",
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
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark &amp; Chalmers, 1998",
    "Thompson, 1984",
    "Conant &amp; Ashby, 1970",
    "Dennis &amp; Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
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
    "C2PA",
    "PUF",
)


class CommsVisualPrivacyBeyondBlurSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")

    def test_artwork_primary_sources_and_reciprocal_links(self) -> None:
        self.assertTrue(IMG_PATH.is_file(), f"Missing vignette JPEG: {IMG_PATH}")
        size_bytes = IMG_PATH.stat().st_size
        self.assertGreater(size_bytes, 15_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")
        raw = IMG_PATH.read_bytes()
        self.assertEqual(raw[:2], b"\xff\xd8", "Image must be valid JPEG SOI")
        self.assertEqual(raw[-2:], b"\xff\xd9", "Image must end with JPEG EOI")

        for aid in REQUIRED_ARXIV_IDS:
            self.assertIn(aid, self.html, f"Missing primary arXiv source {aid}")
        self.assertIn("atproto.com/blog/the-spaces-public-beta-is-now-live", self.html)

        slug_href = "/blog/why-blurring-a-face-no-longer-hides-who-was-in-the-room/"
        self.assertIn(slug_href, SENSOR_PATH.read_text(encoding="utf-8"))
        self.assertIn(slug_href, POSTMARKS_PATH.read_text(encoding="utf-8"))

    def test_spec05_dual_svg_dark_mode_and_mobile_bounds(self) -> None:
        fig_m = re.search(
            r'<figure\b[^>]*\bid="ex-visual-privacy-gate"[^>]*>(.*?)</figure>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-visual-privacy-gate figure")
        fig = fig_m.group(1)

        self.assertIn(':root[data-theme="light"] #ex-visual-privacy-gate', fig)
        self.assertIn(':root[data-theme="dark"] #ex-visual-privacy-gate', fig)
        self.assertIn("@media (prefers-color-scheme: dark)", fig)
        self.assertIn(':root:not([data-theme="light"]) #ex-visual-privacy-gate', fig)
        self.assertIn("#8FD4B6", fig)
        self.assertIn("#F09D82", fig)
        self.assertIn("background: transparent", fig)
        self.assertNotIn('fill="var(--ex-paper', fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
        self.assertEqual(len(svgs), 2, "Must provide desktop and mobile SVG diagrams")

        for idx, svg_raw in enumerate(svgs):
            root = ET.fromstring(svg_raw)
            lines = list(root.iter("line"))
            polys = list(root.iter("polygon"))
            self.assertGreaterEqual(len(lines), 4, f"SVG[{idx}] needs >= 4 connector lines")
            self.assertGreaterEqual(len(polys), 2, f"SVG[{idx}] needs >= 2 arrowheads")
            texts = list(root.iter("text"))
            self.assertLess(len(texts), 28, f"SVG[{idx}] exceeds 27 text elements")
            for t_el in texts:
                txt = (t_el.text or "").strip()
                if not txt:
                    continue
                fs = float(t_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0, f"SVG[{idx}] text '{txt}' below 11px")
                if idx == 1:
                    x = float(t_el.attrib.get("x", "0"))
                    anchor = t_el.attrib.get("text-anchor", "start")
                    est_w = len(txt) * (fs * 0.58)
                    right = (
                        x + (est_w / 2.0)
                        if anchor == "middle"
                        else (x if anchor == "end" else x + est_w)
                    )
                    self.assertLessEqual(
                        right, 310.0, f"Mobile SVG text '{txt}' overflows 310px ({right:.1f})"
                    )

    def test_progressive_site_js_toggle_executes_in_node_vm(self) -> None:
        node_bin = shutil.which("node")
        self.assertIsNotNone(node_bin, "Node.js required to verify progressive site.js toggle")
        harness = r"""
const fs = require("fs");
const vm = require("vm");
const code = fs.readFileSync(process.argv[1], "utf8");

function makeEl(id) {
  const btnText = { textContent: "Highlight local gate" };
  return {
    id,
    textContent: "",
    attrs: {},
    listeners: {},
    style: {},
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

const ids = ["ex-veil-toggle", "ex-veil-status", "ex-veil-left-panel", "ex-veil-right-panel"];
const map = {};
ids.forEach(id => { map[id] = makeEl(id); });

const sandbox = {
  window: {
    matchMedia() { return { matches: false, addEventListener(){} }; },
    addEventListener() {},
    localStorage: { getItem(){ return null; }, setItem(){} },
    location: { pathname: "/blog/why-blurring-a-face-no-longer-hides-who-was-in-the-room/", search: "", hash: "" }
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
map["ex-veil-toggle"].click();
console.log(JSON.stringify({
  pressed: map["ex-veil-toggle"].getAttribute("aria-pressed"),
  status: map["ex-veil-status"].textContent,
  leftOpacity: map["ex-veil-left-panel"].getAttribute("opacity"),
  btnLabel: map["ex-veil-toggle"]._btnText.textContent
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
        self.assertEqual(res["pressed"], "true")
        self.assertIn("Mutual net-zero transparency", res["status"])
        self.assertEqual(res["leftOpacity"], "0.35")
        self.assertEqual(res["btnLabel"], "Show both")
        self.assertIn("mutual net-zero transparency", self.html.lower())
        self.assertIn("community agent", self.html.lower())
        self.assertIn("never wires artificial blinding", self.html.lower())

    def test_five_primitive_researcher_grounding_and_zero_body_leaks(self) -> None:
        self.assertNotIn("base thesis", self.html.lower(), "HTML leaked internal 'Base Thesis' label")
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.html, flags=re.S)
        self.assertEqual(len(asides), 1, "Must contain exactly one deduplicated researcher aside")
        aside = asides[0]
        for term in REQUIRED_FIVE_PRIMITIVE_TERMS:
            self.assertIn(term, aside, f"Researcher aside missing five-primitive term '{term}'")
        for cit in REQUIRED_NINE_CITATIONS:
            self.assertIn(cit, aside, f"Researcher aside missing classic citation '{cit}'")
        for url_sub in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_sub, self.html, f"Essay missing canonical source URL '{url_sub}'")

        body = self.html.split("---\n", 2)[2]
        body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
        body_clean = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_clean, flags=re.S)
        body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_clean, f"Everyday body leaked internal term '{leak}'")

    def test_claim_first_voice_and_humanizer_sentence_bounds(self) -> None:
        takeaway_m = re.search(r"^takeaway:\s*(.+)$", self.html, flags=re.M)
        self.assertIsNotNone(takeaway_m)
        takeaway = takeaway_m.group(1).strip()

        body = self.html.split("---\n", 2)[2]
        body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
        body_clean = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_clean, flags=re.S)
        body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S)

        self.assertNotIn("\u2014", body_clean)
        self.assertNotIn("rather than", body_clean.lower())
        self.assertNotIn("instead of", body_clean.lower())

        first_p = re.search(r"<p>(.*?)</p>", body_clean, flags=re.S)
        self.assertIsNotNone(first_p)
        first_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
        self.assertTrue(first_plain.startswith(takeaway[:45]))

        blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S)
        lengths: list[int] = []
        for blk in blocks:
            plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", blk, flags=re.S)
            plain = re.sub(r"<[^>]+>", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            blk_words = [w for w in plain.split() if w]
            self.assertLess(
                len(blk_words), 70, f"Block >= 70 words ({len(blk_words)}): {plain[:80]}"
            )
            for sent in re.split(r"(?<=[.!?])\s+", plain):
                words = [w for w in sent.split() if w]
                if len(words) >= 3:
                    lengths.append(len(words))
                    self.assertLessEqual(
                        len(words), 35, f"Sentence > 35 words ({len(words)}): {sent}"
                    )
        self.assertLessEqual(
            statistics.median(lengths), 20.0, f"Median > 20.0w: {statistics.median(lengths)}"
        )


if __name__ == "__main__":
    unittest.main()
