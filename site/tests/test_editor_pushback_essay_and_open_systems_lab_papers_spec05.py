#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity (including mobile directional stage arrows),
38-term five-primitive Base Thesis grounding, and tightened everyday prose across:
- site/content/blog/why-an-assistant-that-always-agrees-weakens-your-judgment.html
- site/content/labs/lab-papers/apple-mlr.html
- site/content/labs/lab-papers/ai2.html
- site/content/labs/lab-papers/hugging-face.html
- site/content/labs/lab-papers/physical-intelligence.html
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

PAGE_CASES = (
    ("blog/why-an-assistant-that-always-agrees-weakens-your-judgment.html", "ex-fiduciary-pushback-and-memory-gate", False),
    ("labs/lab-papers/apple-mlr.html", "ex-lp-apple-mlr", True),
    ("labs/lab-papers/ai2.html", "ex-lp-ai2", True),
    ("labs/lab-papers/hugging-face.html", "ex-lp-hugging-face", True),
    ("labs/lab-papers/physical-intelligence.html", "ex-lp-physical-intelligence", True),
)

REQUIRED_RESEARCHER_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Bach",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "capability lease",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
    "Ostrom",
    "Stodder",
    "Meluso",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

FORBIDDEN_BODY_LEAKS = (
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
    "SCITT",
    "ACLE-MCP",
    "C2PA-signed",
    "C2PA vaults",
    "IEC 61508",
    "zkLLM",
)


class EditorPushbackEssayAndOpenSystemsLabPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _, _ in PAGE_CASES:
            path = CONTENT_DIR / rel_path
            assert path.exists(), f"Missing content file: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs_with_mobile_arrows(self) -> None:
        """All five figures must define prefers-color-scheme: dark and [data-theme='dark']
        #8FD4B6/#F09D82 contrast tokens, unboxed transparent framing, dual desktop + mobile SVGs
        with role='img', <title>, <desc>, >= 3 mobile directional stage connector lines and arrowheads,
        >= 11px text, < 28 text nodes per SVG, and <= 310px mobile text right-edge bounds."""
        for rel_path, fig_id, _ in PAGE_CASES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(0)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn('[data-theme="dark"]', fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn("diagram-desktop", fig_content)
            self.assertIn("diagram-mobile", fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                self.assertEqual(root.attrib.get("role"), "img")
                titles = [el for el in root.iter() if el.tag.split("}")[-1] == "title"]
                descs = [el for el in root.iter() if el.tag.split("}")[-1] == "desc"]
                self.assertGreaterEqual(len(titles), 1, f"{rel_path} SVG missing <title>")
                self.assertGreaterEqual(len(descs), 1, f"{rel_path} SVG missing <desc>")
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG exceeds 27 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_xml = (
                svgs[1]
                if "xmlns=" in svgs[1]
                else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            mobile_root = ET.fromstring(mobile_xml)
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polygons = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 3, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polygons), 3, f"{rel_path} mobile SVG missing stage arrowheads")

            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11").replace("px", ""))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound ({right_edge:.1f})",
                )

    def test_thirty_eight_term_five_primitive_base_thesis_grounding_and_anti_leak_gate(self) -> None:
        """All five pages must disclose all 38 canonical five-primitive Base Thesis terms inside
        <aside class='for-researchers'> while keeping everyday body prose free of leaked internal terms."""
        for rel_path, _, is_lab_paper in PAGE_CASES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            if is_lab_paper:
                self.assertEqual(len(asides), 5, f"{rel_path} must have 5 researcher asides")
            else:
                self.assertGreaterEqual(len(asides), 1, f"{rel_path} missing <aside class='for-researchers'>")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_RESEARCHER_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_voice_humanizer_and_tightened_sentence_bounds(self) -> None:
        """All five pages must have zero negative contrasts ('instead of', 'rather than'),
        zero em-dashes, single-sentence <p class='big'> analogy on lab papers, median <= 20 words, and max <= 31 words."""
        for rel_path, _, is_lab_paper in PAGE_CASES:
            text = self.texts[rel_path]
            body = text.split("---\n", 2)[2]
            if is_lab_paper:
                big_match = re.search(r'<p class="big">(.*?)</p>', body, re.DOTALL)
                self.assertIsNotNone(big_match, f"{rel_path} missing <p class='big'>")
                big_sentences = [s for s in re.split(r"(?<=[.!?])\s+", big_match.group(1).strip()) if s]
                self.assertEqual(len(big_sentences), 1, f"{rel_path} <p class='big'> must be a single crisp analogy sentence")

            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")
            self.assertNotIn("rather than", body_no_aside.lower(), f"{rel_path} contains 'rather than'")
            self.assertNotIn("instead of", body_no_aside.lower(), f"{rel_path} contains 'instead of'")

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
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 31, f"{rel_path} max sentence > 31")


if __name__ == "__main__":
    unittest.main()
