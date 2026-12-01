#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity, 16-term five-primitive Base Thesis grounding,
and claim-first everyday prose across Meta AI, Mistral AI, Alibaba Cloud Qwen, and DeepSeek open-weight lab papers (D-2026)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parent.parent
LAB_PAPERS_DIR = SITE_ROOT / "content" / "labs" / "lab-papers"

PAPER_CASES = (
    ("meta-ai.html", "ex-lp-meta-ai", "LAB-05"),
    ("mistral-ai.html", "ex-lp-mistral-ai", "LAB-06"),
    ("alibaba-qwen.html", "ex-lp-alibaba-qwen", "LAB-15"),
    ("deepseek.html", "ex-lp-deepseek", "LAB-14"),
)


class CommsOpenWeightLabPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for filename, _, _ in PAPER_CASES:
            path = LAB_PAPERS_DIR / filename
            assert path.exists(), f"Missing lab technical paper: {path}"
            cls.texts[filename] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All four open-weight lab paper figures must define both prefers-color-scheme: dark and [data-theme='dark']
        #8FD4B6/#F09D82 contrast tokens, unboxed transparent framing, left-aligned figcaption,
        dual .diagram-desktop + .diagram-mobile SVGs with role='img', <title>, <desc>,
        mobile #FAF3EA surface backdrop + directional flow arrows, font-size >= 11px,
        < 28 text nodes per SVG, and mobile text right_edge <= 310px."""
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

            self.assertIn("#FAF3EA", svgs[1], f"{filename} mobile SVG missing #FAF3EA backdrop")
            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{filename} mobile viewBox width > 330")
            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polygons = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 3, f"{filename} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polygons), 3, f"{filename} mobile SVG missing stage arrowheads")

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
        """Each paper's <aside class='for-researchers'> blocks must collectively reference all canonical
        five-primitive Base Thesis terms while keeping everyday body prose and option headings free of leaked internal labels."""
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
            "Wide Network Ledger",
            "Universal Basic Services",
            "Meidner",
            "Ostrom",
            "Stodder",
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
            "IETF SCITT",
            "ACLE-MCP",
            "C2PA-signed",
            "C2PA vault",
            "C2PA",
            "IEC 61508",
            "zkLLM",
            "CaMeL",
            "SaaS",
            "QUIC",
        )
        for filename, _, _ in PAPER_CASES:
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
        """All four open-weight lab papers must have zero negative contrasts ('instead of', 'rather than'),
        zero em-dashes, single-sentence <p class='big'> analogy opening, paragraph median <= 20 words, and max <= 35 words."""
        for filename, _, _ in PAPER_CASES:
            text = self.texts[filename]
            body = text.split("---\n", 2)[2]
            big_match = re.search(r'<p class="big">(.*?)</p>', body, re.DOTALL)
            self.assertIsNotNone(big_match, f"{filename} missing <p class='big'>")
            big_sentences = [s for s in re.split(r"(?<=[.!?])\s+", big_match.group(1).strip()) if s]
            self.assertEqual(len(big_sentences), 1, f"{filename} <p class='big'> must be a single crisp analogy sentence")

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


if __name__ == "__main__":
    unittest.main()
