#!/usr/bin/env python3
"""Deterministic regression suite for the claim-first downloaded-skills sandbox essay
('Why downloaded assistant skills need a sandbox', D-2434):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG fading into #FAF3EA margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-skill-sandbox-gate) with dark-mode
  #8FD4B6/#F09D82 CSS variables, >= 11px typography, < 28 text nodes per SVG, <= 310px mobile bounds,
  and >= 3 directional <line> and <polygon> connectors in both views
- Five verified arXiv primary sources (2610.37738, 2609.14079, 2604.03081, 2603.22489, 2610.17727)
  and incoming cross-link from why-your-ai-workspace-should-not-belong-to-the-model-vendor.html
- Claim-first everyday prose invariants (<= 20-word median, <= 35-word max, zero em-dashes,
  zero leaked internal labels) and full 62-term + 9-citation + 8-URL five-primitive researcher grounding.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
IMG_DIR = SITE_DIR / "assets" / "img"

ESSAY_REL = "blog/why-downloaded-assistant-skills-need-a-sandbox.html"
WORKSPACE_REL = "blog/why-your-ai-workspace-should-not-belong-to-the-model-vendor.html"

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


class CommsDownloadedSkillsSandboxEssaySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.essay_html = (CONTENT_DIR / ESSAY_REL).read_text(encoding="utf-8")
        cls.workspace_html = (CONTENT_DIR / WORKSPACE_REL).read_text(encoding="utf-8")

    def test_artwork_primary_sources_and_incoming_crosslink(self) -> None:
        img_path = IMG_DIR / "post-why-downloaded-assistant-skills-need-a-sandbox.jpg"
        self.assertTrue(img_path.is_file(), "Missing Spec 05 watercolor vignette JPEG")
        size = img_path.stat().st_size
        self.assertGreater(size, 15_000, "Vignette JPEG unexpectedly small")
        self.assertLess(size, 300_000, f"Vignette JPEG exceeds 300 KB ({size} bytes)")

        for expected in (
            "date: 2026-11-01",
            "arXiv:2610.37738",
            "arXiv:2609.14079",
            "arXiv:2604.03081",
            "arXiv:2603.22489",
            "arXiv:2610.17727",
            "0.5 percent",
            "45 percent",
            "68.9 percent",
            "17 percent",
            "1,070",
            "99 percent",
            "2.5 percent",
            "/labs/protocol-inspector/",
            "/labs/shared-horizon/",
        ):
            self.assertIn(expected, self.essay_html, f"Downloaded-skills essay missing {expected!r}")

        self.assertIn(
            "/blog/why-downloaded-assistant-skills-need-a-sandbox/",
            self.workspace_html,
            "Workspace essay missing incoming body cross-link",
        )

    def test_dual_spec05_svg_explainer_dark_mode_and_mobile_bounds(self) -> None:
        html = self.essay_html
        self.assertIn('id="ex-skill-sandbox-gate"', html)
        self.assertIn("prefers-color-scheme: dark", html)
        self.assertIn("#8FD4B6", html)
        self.assertIn("#F09D82", html)

        desk_m = re.search(r'<svg class="diagram-desktop"[^>]*>.*?</svg>', html, flags=re.S)
        mob_m = re.search(r'<svg class="diagram-mobile"[^>]*>.*?</svg>', html, flags=re.S)
        self.assertIsNotNone(desk_m, "Missing desktop SVG")
        self.assertIsNotNone(mob_m, "Missing mobile SVG")

        for view_name, svg_str in (("desktop", desk_m.group(0)), ("mobile", mob_m.group(0))):
            root = ET.fromstring(svg_str)
            lines = [el for el in root.iter() if el.tag.endswith("line")]
            polys = [el for el in root.iter() if el.tag.endswith("polygon")]
            texts = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertGreaterEqual(len(lines), 3, f"{view_name} SVG needs >= 3 <line>")
            self.assertGreaterEqual(len(polys), 3, f"{view_name} SVG needs >= 3 <polygon>")
            self.assertLess(len(texts), 28, f"{view_name} SVG exceeds 28 text nodes")
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0, f"{view_name} font-size {fs} < 11px")

            if view_name == "mobile":
                for text_el in texts:
                    content = (text_el.text or "").strip()
                    if not content:
                        continue
                    x = float(text_el.attrib.get("x", "0"))
                    fs = float(text_el.attrib.get("font-size", "11"))
                    right_edge = x + len(content) * (fs * 0.58)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"mobile text {content!r} overflows 310px ({right_edge:.1f})",
                    )

    def test_deduplicated_researcher_aside_and_base_thesis_grounding(self) -> None:
        html = self.essay_html
        self.assertNotIn("base thesis", html.lower(), "Leaked 'Base Thesis'")
        asides = re.findall(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
            html,
            flags=re.S,
        )
        self.assertEqual(len(asides), 1, "Expected 1 researcher aside")
        paras = [
            re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
            for p in re.findall(r"<p\b[^>]*>(.*?)</p>", asides[0], flags=re.S)
        ]
        self.assertEqual(len(paras), len(set(paras)), "Duplicate researcher paragraph")

        combined = "\n".join(asides)
        for term in REQUIRED_BASE_THESIS_TERMS:
            self.assertIn(term.lower(), combined.lower(), f"Missing {term!r}")
        for cite in REQUIRED_NINE_CITATIONS:
            self.assertIn(cite, combined, f"Missing {cite!r}")

        footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', html, flags=re.S)
        self.assertIsNotNone(footnotes_m, "Missing footnotes")
        for url_token in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_token, footnotes_m.group(1), f"Footnotes missing {url_token!r}")

    def test_claim_first_voice_and_sentence_invariants(self) -> None:
        html = self.essay_html
        _, fm, body = html.split("---", 2)
        tk_m = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
        self.assertIsNotNone(tk_m, "Missing takeaway")
        takeaway = tk_m.group(1).strip()

        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()

        self.assertIn(takeaway[:80], plain, "Must open with takeaway")
        self.assertNotIn("—", plain, "Contains em-dash")
        self.assertNotIn("rather than", plain.lower(), "Contains 'rather than'")
        self.assertNotIn("instead of", plain.lower(), "Contains 'instead of'")
        for forbidden in (
            "Base Thesis",
            "Markov blanket",
            "Exocortex",
            "Private Autobiographical Ledger",
            "Public Attestation",
            "Wide Network Ledger",
            "SCITT",
            "IEC 61508",
        ):
            self.assertIsNone(re.search(rf"\b{re.escape(forbidden)}\b", plain, flags=re.I))

        blocks = re.findall(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", public_body, flags=re.S)
        lengths = []
        for blk in blocks:
            blk_clean = re.sub(r"<sup>.*?</sup>", "", blk, flags=re.S)
            blk_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", blk_clean)).strip()
            for sent in re.split(r"(?<=[.!?])\s+", blk_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence > 35w ({len(words)}): {sent}")
        self.assertLessEqual(statistics.median(lengths), 20.0, f"Median > 20w ({statistics.median(lengths)})")


if __name__ == "__main__":
    unittest.main()
