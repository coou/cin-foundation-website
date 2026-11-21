#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity, directional mobile stage connectors,
38-term five-primitive Base Thesis grounding, and zero-contrast everyday prose across six
flagship Policy & Standards public-procurement and administrative due-process pages (D-2123):
- site/content/get-involved/policy.html (#ex-policy-procurement-gates)
- site/content/blog/governments-and-ai-agents.html (#ex-agent-gatekeeper)
- site/content/blog/five-questions-before-buying-an-ai-agent.html (#ex-procurement-rubric)
- site/content/blog/before-you-sign-the-contract.html (#ex-procurement-gates)
- site/content/blog/when-software-decides-about-you.html (#ex-contestable-decision)
- site/content/blog/why-a-public-decision-cannot-hide-in-a-black-box.html (#ex-scrutable-state)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

TARGET_PAGES = (
    ("get-involved/policy.html", "ex-policy-procurement-gates"),
    ("blog/governments-and-ai-agents.html", "ex-agent-gatekeeper"),
    ("blog/five-questions-before-buying-an-ai-agent.html", "ex-procurement-rubric"),
    ("blog/before-you-sign-the-contract.html", "ex-procurement-gates"),
    ("blog/when-software-decides-about-you.html", "ex-contestable-decision"),
    ("blog/why-a-public-decision-cannot-hide-in-a-black-box.html", "ex-scrutable-state"),
)

REQUIRED_38_BASE_THESIS_TERMS = (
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
    "SCITT",
    "IEC 61508",
)


class PolicySixProcurementGateAndAdministrativeRecourseSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs_with_mobile_connectors(self) -> None:
        for rel_path, fig_id in TARGET_PAGES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"{rel_path} missing #{fig_id}")
            fig_content = fig_match.group(1)

            self.assertIn("background: transparent", fig_content, f"{rel_path} #{fig_id} not unboxed")
            self.assertIn('data-theme="dark"', fig_content, f"{rel_path} #{fig_id} missing [data-theme=dark]")
            self.assertIn(
                "prefers-color-scheme: dark",
                fig_content,
                f"{rel_path} #{fig_id} missing prefers-color-scheme: dark",
            )
            self.assertIn("#8FD4B6", fig_content, f"{rel_path} #{fig_id} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{rel_path} #{fig_id} missing #F09D82 clay dark-mode token")
            self.assertIn(
                'rect[fill="#FAF3EA"]',
                fig_content,
                f"{rel_path} #{fig_id} missing dark-mode rect[fill='#FAF3EA'] mapping",
            )
            self.assertNotIn(
                "text-transform: uppercase",
                fig_content,
                f"{rel_path} #{fig_id} uses forbidden text-transform: uppercase",
            )

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                svg_open = svg_str.split(">", 1)[0]
                self.assertNotIn('height="auto"', svg_open, f"{rel_path} SVG tag has invalid height='auto'")
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{rel_path} #{fig_id} SVG must have role='img'")
                self.assertIsNotNone(root.find("title"), f"{rel_path} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{rel_path} #{fig_id} SVG missing <desc>")
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG exceeds 27 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 3, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polys), 3, f"{rel_path} mobile SVG missing directional arrowheads")
            self.assertIn('fill="#FAF3EA"', svgs[1], f"{rel_path} mobile SVG missing #FAF3EA canvas background")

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
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_38_term_grounding_and_anti_leak_gate(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must have at least 1 researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher asides missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        takeaways = set()
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            fm = text.split("---\n", 2)[1]
            m = re.search(r"^takeaway:\s*(.+)$", fm, re.M)
            self.assertIsNotNone(m, f"{rel_path} missing takeaway")
            takeaways.add(m.group(1).strip())

            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")
            self.assertNotIn("rather than", body_no_aside.lower(), f"{rel_path} contains 'rather than'")
            self.assertNotIn("instead of", body_no_aside.lower(), f"{rel_path} contains 'instead of'")

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")
        self.assertEqual(len(takeaways), len(TARGET_PAGES), "Page takeaways must be unique")


if __name__ == "__main__":
    unittest.main()
