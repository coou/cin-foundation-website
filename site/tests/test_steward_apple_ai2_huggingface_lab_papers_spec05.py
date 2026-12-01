#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity, 16-term five-primitive Base Thesis grounding,
zero-contrast everyday prose, and merged sovereign route wiring across Apple Machine Learning Research (LAB-12),
Allen Institute for AI (LAB-24), and Hugging Face (LAB-25) technical papers (D-2034)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
LAB_PAPERS_DIR = SITE_ROOT / "content" / "labs" / "lab-papers"
SOV_PAPERS_DIR = SITE_ROOT / "content" / "labs" / "sovereign-papers"
JS_DIR = SITE_ROOT / "assets" / "js"

PAPER_CASES = (
    ("apple-mlr.html", "ex-lp-apple-mlr", "LAB-12"),
    ("ai2.html", "ex-lp-ai2", "LAB-24"),
    ("hugging-face.html", "ex-lp-hugging-face", "LAB-25"),
)

MERGED_SOVEREIGN_ROUTES = (
    ("SOV-12", "/labs/sovereign-papers/switzerland/", "switzerland.html"),
    ("SOV-17", "/labs/sovereign-papers/nordic-baltic/", "nordic-baltic.html"),
    ("MUL-02", "/labs/sovereign-papers/in-aisi-network/", "in-aisi-network.html"),
    ("MUL-05", "/labs/sovereign-papers/council-of-europe/", "council-of-europe.html"),
    ("MUL-06", "/labs/sovereign-papers/ilo-tripartite/", "ilo-tripartite.html"),
    ("MUL-07", "/labs/sovereign-papers/ietf-w3c-c2pa/", "ietf-w3c-c2pa.html"),
)


class StewardAppleAi2HuggingFaceLabPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for filename, _, _ in PAPER_CASES:
            path = LAB_PAPERS_DIR / filename
            assert path.exists(), f"Missing lab technical paper: {path}"
            cls.texts[filename] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        for filename, fig_id, lab_code in PAPER_CASES:
            text = self.texts[filename]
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
        )
        for filename, _, _ in PAPER_CASES:
            text = self.texts[filename]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertEqual(len(asides), 5, f"{filename} must have 5 researcher asides")
            aside_combined = "\n".join(asides)
            for term in required_researcher_terms:
                self.assertIn(term, aside_combined, f"{filename} researcher asides missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_voice_humanizer_and_distinct_takeaways(self):
        takeaways = set()
        for filename, _, _ in PAPER_CASES:
            text = self.texts[filename]
            fm = text.split("---\n", 2)[1]
            m = re.search(r"^takeaway:\s*(.+)$", fm, re.M)
            self.assertIsNotNone(m, f"{filename} missing takeaway")
            takeaways.add(m.group(1).strip())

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
        self.assertEqual(len(takeaways), len(PAPER_CASES), "Lab paper takeaways must be unique")

    def test_merged_sovereign_governance_routes_wired_in_hub_and_workbench(self):
        hub_html = (SOV_PAPERS_DIR / "index.html").read_text(encoding="utf-8")
        sov_js = (JS_DIR / "sovereign-authorities.js").read_text(encoding="utf-8")
        self.assertNotIn("innerHTML", sov_js)
        self.assertNotIn("fetch(", sov_js)
        for code, route, html_file in MERGED_SOVEREIGN_ROUTES:
            self.assertTrue((SOV_PAPERS_DIR / html_file).exists(), f"Missing merged sovereign paper {html_file}")
            self.assertIn(f'href="{route}"', hub_html, f"sovereign-papers/index.html missing route {route}")
            self.assertIn(f'"{code}": "{route}"', sov_js, f"sovereign-authorities.js missing {code} -> {route}")


if __name__ == "__main__":
    unittest.main()
