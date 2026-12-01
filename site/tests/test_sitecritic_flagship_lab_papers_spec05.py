#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity, full 16-term five-primitive Base Thesis grounding
(including Signed Is Not True, k >= 3f + 1, and Meluso et al. 2024 upkeep receipts), breadcrumb navigation parity,
and zero-contrast everyday prose across Anthropic (LAB-01), Google DeepMind (LAB-02), OpenAI (LAB-03),
and Meta AI (LAB-05) flagship lab technical papers (D-2051)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
LAB_PAPERS_DIR = SITE_ROOT / "content" / "labs" / "lab-papers"
JS_DIR = SITE_ROOT / "assets" / "js"

PAPER_CASES = (
    ("anthropic.html", "ex-lp-anthropic", "LAB-01", "/labs/lab-papers/anthropic/"),
    ("google-deepmind.html", "ex-lp-google-deepmind", "LAB-02", "/labs/lab-papers/google-deepmind/"),
    ("openai.html", "ex-lp-openai", "LAB-03", "/labs/lab-papers/openai/"),
    ("meta-ai.html", "ex-lp-meta-ai", "LAB-05", "/labs/lab-papers/meta-ai/"),
)


class SitecriticFlagshipLabPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for filename, _, _, _ in PAPER_CASES:
            path = LAB_PAPERS_DIR / filename
            assert path.exists(), f"Missing lab technical paper: {path}"
            cls.texts[filename] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        for filename, fig_id, lab_code, _ in PAPER_CASES:
            text = self.texts[filename]
            self.assertIn('href="/labs/lab-papers/"', text, f"{filename} breadcrumb missing /labs/lab-papers/ link")
            self.assertIn('href="/labs/lab-overlays/"', text, f"{filename} breadcrumb missing /labs/lab-overlays/ link")

            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {filename}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn('[data-theme="dark"]', fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn("text-align: left", fig_content)
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{filename} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertIsNotNone(root.find("title"))
                self.assertIsNotNone(root.find("desc"))
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{filename} SVG exceeds 27 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{filename} has SVG font-size={fs} < 11px")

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

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        required_researcher_terms = (
            "Device Time",
            "PUF",
            "TCG DICE",
            "DMTF SPDM",
            "IETF RATS",
            "RFC 9334",
            "optical data diodes",
            "IEC 61508",
            "C2PA",
            "Signed Is Not True",
            "analog hole",
            "Fu &amp; Xu",
            "1:1",
            "Clark &amp; Chalmers",
            "information fiduciary",
            "Balkin",
            "Markov blanket",
            "Friston",
            "Private Autobiographical Ledger",
            "Public Attestation &amp; Escrow Ledger",
            "IETF SCITT",
            "RFC 9943",
            "3f + 1",
            "Wide Network Ledger",
            "Universal Basic Services",
            "Meidner",
            "Ostrom",
            "Stodder",
            "Meluso",
            "/labs/protocol-inspector/",
            "/labs/sensor-boundary/",
            "/labs/shared-horizon/",
        )
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
            "Private Autobiographical Ledger",
            "Public Attestation",
            "Wide Network Ledger",
            "Primitive 5",
            "CaMeL",
            "ACLE-MCP",
            "IETF SCITT",
            "IEC 61508",
        )
        for filename, _, _, _ in PAPER_CASES:
            text = self.texts[filename]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertEqual(len(asides), 5, f"{filename} must have 5 researcher asides")
            aside_combined = "\n".join(asides)
            for term in required_researcher_terms:
                self.assertIn(term, aside_combined, f"{filename} researcher asides missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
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

    def test_hub_and_overlays_workbench_route_wiring(self):
        hub_html = (LAB_PAPERS_DIR / "index.html").read_text(encoding="utf-8")
        overlays_html = (SITE_ROOT / "content" / "labs" / "lab-overlays.html").read_text(encoding="utf-8")
        overlays_js = (JS_DIR / "lab-overlays.js").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", overlays_js)
        self.assertNotIn("fetch(", overlays_js)
        for _, _, lab_code, route in PAPER_CASES:
            self.assertIn(f'href="{route}"', hub_html, f"lab-papers/index.html missing route {route}")
            self.assertIn(route, overlays_html, f"lab-overlays.html missing route {route} for {lab_code}")


if __name__ == "__main__":
    unittest.main()
