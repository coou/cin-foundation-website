"""Deterministic Spec 05, dark-mode, register, and Base Thesis verification tests for /labs/scenario-2035/ (D-2380)."""
from __future__ import annotations

import pathlib
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCENARIO_PAGE = SITE_ROOT / "content" / "labs" / "scenario-2035.html"
SCENARIO_JS = SITE_ROOT / "assets" / "js" / "scenario-2035.js"

FORBIDDEN_LEAK_RE = re.compile(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5]|M31)\b")
FORBIDDEN_HUMANIZER_WORDS = (
    "delve", "tapestry", "testament", "underscore", "showcase",
    "foster", "pivotal", "intricate", "realm", "vibrant",
    "seamless", "crucial", "landscape",
)


def _strip_frontmatter_and_disclosures(raw: str) -> str:
    body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
    body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<section\b[^>]*class=["\']footnotes["\'].*?</section>', " ", body, flags=re.DOTALL)
    return body


class CanonScenario2035Spec05Tests(unittest.TestCase):
    def test_spec05_hinge_svg_mobile_bounds_and_text_budget(self) -> None:
        """#ex-scenario-2035-hinge must enforce Spec 05 unboxed borders, dark-mode tokens, <=310px mobile widths, >=11px fonts, and <28 text nodes."""
        raw = SCENARIO_PAGE.read_text(encoding="utf-8")
        fig_m = re.search(
            r'<figure\b[^>]*id="ex-scenario-2035-hinge"[^>]*>.*?</figure>',
            raw,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-scenario-2035-hinge figure")
        fig_html = fig_m.group(0)

        for req_token in (
            "background: transparent",
            "border-top: 1px solid",
            "border-bottom: 1px solid",
            "@media (prefers-color-scheme: dark)",
            '[data-theme="dark"]',
            "diagram-desktop",
            "diagram-mobile",
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(req_token, fig_html, f"#ex-scenario-2035-hinge missing Spec 05 token: {req_token}")

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
        self.assertEqual(len(svgs), 2, "#ex-scenario-2035-hinge must contain desktop + mobile SVGs")

        for svg_str in svgs:
            self.assertIn('role="img"', svg_str)
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag.split("}")[-1], "svg")
            text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
            self.assertLess(len(text_nodes), 28, f"SVG text node count {len(text_nodes)} exceeds 28-node budget")

        font_sizes = [
            float(m.group(1))
            for m in re.finditer(r"font-size\s*[:=]\s*[\"']?(\d+(?:\.\d+)?)(?:px)?", fig_html)
        ]
        sub_11 = [fs for fs in font_sizes if 5.0 < fs < 11.0]
        self.assertEqual(sub_11, [], f"#ex-scenario-2035-hinge has sub-11px font sizes: {sub_11}")

        mobile_root = ET.fromstring(svgs[1])
        for elem in mobile_root.iter():
            if elem.tag.split("}")[-1] == "rect":
                w = float(elem.attrib.get("width", "0"))
                self.assertLessEqual(w, 310.0, f"Mobile SVG rect width {w} > 310px")

    def test_workbench_dark_mode_css_and_progressive_js_hooks(self) -> None:
        """All scenario workbench containers and interactive branch hooks must stay wired across light and dark themes."""
        raw = SCENARIO_PAGE.read_text(encoding="utf-8")
        js = SCENARIO_JS.read_text(encoding="utf-8")

        for selector in (
            '[data-theme="dark"] .sc-cast',
            '[data-theme="dark"] .sc-actor',
            '[data-theme="dark"] .sc-hinge-bar',
            '[data-theme="dark"] .sc-branch-btn',
            '[data-theme="dark"] .sc-timeline-banner.is-cin',
            '[data-theme="dark"] .sc-timeline-banner.is-unfused',
            '[data-theme="dark"] .sc-knob',
            '[data-theme="dark"] .sc-switch-foot',
            '[data-theme="dark"] .sc-obj-item',
            '@media (prefers-color-scheme: dark)',
        ):
            self.assertIn(selector, raw, f"Missing dark-mode CSS selector: {selector}")

        for hook in (
            'id="sc-branch-root"',
            'data-branch-btn="cin"',
            'data-branch-btn="unfused"',
            'data-branch-btn="compare"',
            'data-branch-panel="cin"',
            'data-branch-panel="unfused"',
            'data-switch-to="unfused"',
            'data-switch-to="cin"',
        ):
            self.assertIn(hook, raw, f"Missing interactive scenario hook: {hook}")

        self.assertNotIn("innerHTML", js)
        self.assertNotIn("fetch(", js)

    def test_five_primitive_base_thesis_and_foresight_provenance_without_leaks(self) -> None:
        """Researcher disclosure and footnotes must cover all five Base Thesis primitives plus foresight calibration without leaking internal labels."""
        raw = SCENARIO_PAGE.read_text(encoding="utf-8")
        asides = re.findall(r'<aside class="for-researchers">.*?</aside>', raw, flags=re.DOTALL)
        self.assertEqual(len(asides), 1)
        aside = asides[0]

        for term in (
            "Device Time",
            "PUF",
            "TCG DICE",
            "DMTF SPDM",
            "IETF RATS",
            "optical data diodes",
            "IEC 61508",
            "Signed Is Not True",
            "analog hole",
            "C2PA",
            "Merkle",
            "1:1",
            "exocortex",
            "information fiduciary",
            "Markov blanket",
            "Private Autobiographical Ledger",
            "Public Attestation &amp; Escrow Ledger",
            "Object-Capability",
            "capability lease",
            "IETF SCITT",
            "Byzantine",
            "Wide Network Ledger",
            "Ostrom",
            "Universal Basic Services",
            "Meidner",
            "mutual credit",
            "Futures Cone",
            "backcasting",
            "Brier",
        ):
            self.assertIn(term, aside, f"Researcher disclosure missing canonical term: {term}")

        self.assertNotIn("M31", raw, "Internal paper code M31 must not appear on cintnet.org")

        for src in (
            "rfc9334",
            "10.1145/3176402",
            "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
            "information-fiduciaries-and-first-amendment",
            "10.1098/rsif.2013.0475",
            "rfc9943",
            "10.1093/analys/58.1.7",
            "10.1145/365230.365252",
            "10.1257/aer.100.3.641",
            "2409.19839",
        ):
            self.assertIn(src, raw, f"Footnotes missing primary source: {src}")

        visible_body = _strip_frontmatter_and_disclosures(raw)
        self.assertIsNone(
            FORBIDDEN_LEAK_RE.search(visible_body),
            "Everyday body prose leaked an internal architecture label",
        )

    def test_everyday_sentence_bounds_and_humanizer_cleanliness(self) -> None:
        """Everyday prose must keep median <= 20 words, max <= 35 words, zero em-dashes, and zero stock AI words."""
        raw = SCENARIO_PAGE.read_text(encoding="utf-8")
        body = _strip_frontmatter_and_disclosures(raw)
        body = re.sub(r"</(h[1-6]|p|li|div|figcaption|span|summary)>", ". ", body)
        text = re.sub(r"<[^>]+>", " ", body)
        text = re.sub(r"\s+", " ", text).strip()

        self.assertNotIn("—", text)
        lower = text.lower()
        for word in FORBIDDEN_HUMANIZER_WORDS:
            self.assertIsNone(
                re.search(rf"\b{word}\b", lower),
                f"Body prose contains forbidden humanizer word '{word}'",
            )

        sentences = [
            s.strip()
            for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', text)
            if len(s.strip().split()) > 2
        ]
        self.assertGreater(len(sentences), 40)
        lengths = [len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'-]*", s)) for s in sentences]
        self.assertLessEqual(statistics.median(lengths), 20.0, f"Median sentence length > 20: {statistics.median(lengths)}")
        self.assertLessEqual(max(lengths), 35, f"Max sentence length > 35: {max(lengths)}")


if __name__ == "__main__":
    unittest.main()
