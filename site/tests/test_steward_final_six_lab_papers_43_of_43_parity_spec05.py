#!/usr/bin/env python3
"""Deterministic regression suite for 43/43 full /labs/lab-papers/ HTML parity,
Spec 05 desktop/mobile directional SVG arrowheads and light-paper dark-mode isolation,
63-term + 9-citation + 8-URL Base Thesis provenance, and everyday prose invariants across
xAI (LAB-07), Microsoft AI (LAB-10), NVIDIA Research (LAB-13), ByteDance Seed (LAB-18),
Tencent Hunyuan (LAB-19), and Baidu Research (LAB-20) (D-2357)."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
LAB_PAPERS_DIR = SITE_ROOT / "content" / "labs" / "lab-papers"
JS_DIR = SITE_ROOT / "assets" / "js"

PAPER_CASES: tuple[tuple[str, str, str, str], ...] = (
    ("xai.html", "ex-lp-xai", "LAB-07", "/labs/lab-papers/xai/"),
    ("microsoft-ai.html", "ex-lp-microsoft-ai", "LAB-10", "/labs/lab-papers/microsoft-ai/"),
    ("nvidia-research.html", "ex-lp-nvidia-research", "LAB-13", "/labs/lab-papers/nvidia-research/"),
    ("bytedance-seed.html", "ex-lp-bytedance-seed", "LAB-18", "/labs/lab-papers/bytedance-seed/"),
    ("tencent-hunyuan.html", "ex-lp-tencent-hunyuan", "LAB-19", "/labs/lab-papers/tencent-hunyuan/"),
    ("baidu-research.html", "ex-lp-baidu-research", "LAB-20", "/labs/lab-papers/baidu-research/"),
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
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "transduction realism",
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
    "Primitive 5",
)


class StewardFinalSixLabPapers43Of43ParitySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts: dict[str, str] = {}
        for filename, _, _, _ in PAPER_CASES:
            path = LAB_PAPERS_DIR / filename
            assert path.exists(), f"Missing lab technical paper: {path}"
            cls.texts[filename] = path.read_text(encoding="utf-8")

    def test_01_spec05_dual_svgs_directional_connectors_and_dark_isolation(self) -> None:
        for filename, fig_id, lab_code, _ in PAPER_CASES:
            text = self.texts[filename]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {filename}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn(':root:not([data-theme="light"])', fig_content)
            self.assertIn('[data-theme="dark"]', fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn("text-align: left", fig_content)
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{filename} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                self.assertNotIn('height="auto"', svg_str)
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertIsNotNone(root.find("title"))
                self.assertIsNotNone(root.find("desc"))
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{filename} SVG[{idx}] exceeds 27 text nodes")
                polygons = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                self.assertGreaterEqual(len(polygons), 3, f"{filename} SVG[{idx}] needs >= 3 directional arrowheads")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{filename} SVG[{idx}] font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{filename} mobile viewBox width > 330")
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{filename} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_02_base_thesis_63_term_provenance_and_anti_leak_gate(self) -> None:
        for filename, _, _, _ in PAPER_CASES:
            text = self.texts[filename]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertEqual(len(asides), 5, f"{filename} must have 5 researcher asides")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{filename} researcher asides missing '{term}'")
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(cite, aside_combined, f"{filename} researcher asides missing citation '{cite}'")

            fn_match = re.search(r'<section class="footnotes">(.*?)</section>', text, re.DOTALL)
            self.assertIsNotNone(fn_match, f"{filename} missing <section class='footnotes'>")
            fn_html = fn_match.group(1)
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(url_token, fn_html, f"{filename} footnotes missing '{url_token}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_03_voice_and_humanizer_sentence_invariants(self) -> None:
        for filename, _, _, _ in PAPER_CASES:
            text = self.texts[filename]
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{filename} contains em-dash in body prose")
            self.assertNotIn("rather than", body_no_aside.lower(), f"{filename} contains 'rather than'")
            self.assertNotIn("instead of", body_no_aside.lower(), f"{filename} contains 'instead of'")

            ps = re.findall(r"<p\b[^>]*>(.*?)</p>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                if "lp-sec-kicker" in p:
                    continue
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{filename} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{filename} max sentence > 35")

    def test_04_complete_43_of_43_hub_and_overlays_parity(self) -> None:
        published = sorted(p.stem for p in LAB_PAPERS_DIR.glob("*.html") if p.name != "index.html")
        self.assertEqual(len(published), 43, f"Expected 43 published lab HTML papers, found {len(published)}")

        hub_html = (LAB_PAPERS_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("43 PUBLISHED PAPERS · 43 LABS MAPPED", hub_html)
        self.assertNotIn("6-Scenario Overlay ↗", hub_html, "All 43 roster rows must now link to Full Paper")

        overlays_js = (JS_DIR / "lab-overlays.js").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", overlays_js)
        self.assertNotIn("fetch(", overlays_js)
        for i in range(1, 44):
            code = f"LAB-{i:02d}"
            self.assertIn(f'"{code}": "/labs/lab-papers/', overlays_js, f"Missing {code} in LIVE_LAB_PAPER_ROUTES")
            self.assertRegex(
                hub_html,
                rf'<tr><td><code>{i:02d}</code></td>.*?href="/labs/lab-papers/[^"]+"[^>]*><strong>Full Paper ↗</strong></a></td></tr>',
                f"index.html row for {code} missing Full Paper link",
            )


if __name__ == "__main__":
    unittest.main()
