#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity, illustration assets,
and five-primitive Base Thesis grounding across capability-lease, invoice-boundary, out-of-band-approval,
and bargaining-shield essays (D-1979)."""

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
IMG_DIR = SITE_DIR / "assets" / "img"

PAGE_CASES = (
    ("blog/power-on-loan-not-owned.html", "ex-power-lease", "post-power-on-loan.jpg"),
    (
        "blog/when-an-invoice-gives-orders-to-your-assistant.html",
        "ex-invoice-boundary",
        "post-when-an-invoice-gives-orders-to-your-assistant.jpg",
    ),
    (
        "blog/why-your-inbox-is-not-a-security-guard.html",
        "ex-out-of-band-approval",
        "post-why-your-inbox-is-not-a-security-guard.jpg",
    ),
    (
        "blog/why-your-shopping-assistant-needs-a-bargaining-shield.html",
        "ex-bargaining-shield",
        "post-why-your-shopping-assistant-needs-a-bargaining-shield.jpg",
    ),
)


class MediaLeaseInvoiceInboxShieldSpec05Tests(unittest.TestCase):
    """Verify Spec 05 mobile/dark-mode SVG parity, illustration budgets, and five-primitive
    Base Thesis grounding across the four capability-lease, invoice, inbox, and bargaining-shield essays."""

    @classmethod
    def setUpClass(cls):
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _, _ in PAGE_CASES
        }

    def test_spec05_illustrations_exist_and_under_300kb(self):
        """All four essays must reference an unframed pastel watercolor vignette JPEG under 300 KB
        with descriptive image_alt >= 15 characters."""
        for rel_path, _, img_name in PAGE_CASES:
            text = self.texts[rel_path]
            self.assertIn(f"image: {img_name}", text)
            alt_match = re.search(r"^image_alt:\s*(.+)$", text, re.MULTILINE)
            self.assertIsNotNone(alt_match, f"{rel_path} missing image_alt")
            self.assertGreaterEqual(len(alt_match.group(1).strip()), 15)
            img_path = IMG_DIR / img_name
            self.assertTrue(img_path.is_file(), f"Missing image {img_path}")
            self.assertLess(img_path.stat().st_size, 300_000, f"{img_name} >= 300 KB")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82, unboxed transparent containers, dual desktop/mobile SVGs, role='img',
        >=11px text, and <=310px mobile text right-edge bounds."""
        for rel_path, fig_id, _ in PAGE_CASES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(1)

            self.assertIn("background: transparent;", fig_content, f"{rel_path} explainer must be unboxed")
            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertNotIn("text-transform: uppercase", fig_content, f"{rel_path} uses uppercase CSS transform")
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)
            self.assertIn("@media (max-width: 640px)", fig_content)
            self.assertIn("@media (max-width: 600px)", fig_content)

            svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svg_blocks), 2, f"{rel_path} must have desktop + mobile SVGs")

            for svg_raw in svg_blocks:
                root = ET.fromstring(svg_raw)
                self.assertIn(root.attrib.get("role"), ("img", "group"), f"{rel_path} SVG must have valid role")
                tags = {el.tag.split("}")[-1] for el in root.iter()}
                self.assertIn("title", tags, f"{rel_path} SVG missing <title>")
                self.assertIn("desc", tags, f"{rel_path} SVG missing <desc>")
                for elem in root.iter():
                    tag = elem.tag.split("}")[-1]
                    if tag == "text":
                        fs = elem.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} has SVG <text> below 11px: {fs}",
                            )

            mobile_root = ET.fromstring(svg_blocks[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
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
                right_edge = (
                    x + (est_w / 2)
                    if anchor == "middle"
                    else (x if anchor == "end" else x + est_w)
                )
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        """Each essay's <aside class='for-researchers'> must reference CIN's five-primitive Base Thesis
        foundations while keeping everyday body prose free of leaked internal architecture labels."""
        required_researcher_terms = (
            "Device Time",
            "TCG DICE",
            "DMTF SPDM",
            "IETF RATS",
            "IEC 61508",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "Private Autobiographical Ledger",
            "Public Attestation and Escrow Ledger",
            "IETF SCITT",
            "Wide Network Ledger",
            "Universal Basic Services",
            "Meidner",
            "Ostrom",
        )
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
            "MMCT",
        )
        for rel_path, _, _ in PAGE_CASES:
            text = self.texts[rel_path]
            aside_match = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertIsNotNone(aside_match, f"{rel_path} missing <aside class='for-researchers'>")
            aside_text = aside_match.group(1)
            for term in required_researcher_terms:
                self.assertIn(term, aside_text, f"{rel_path} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
        """All four essays must pass median <= 22 words, max <= 35 words, zero em-dashes, and zero callouts."""
        for rel_path, _, _ in PAGE_CASES:
            text = self.texts[rel_path]
            self.assertNotIn('<div class="callout">', text)
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
                " ",
                body,
                flags=re.DOTALL,
            )
            clean = re.sub(
                r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>",
                " ",
                clean,
                flags=re.DOTALL,
            )
            clean = re.sub(r"</(h\d|p|li)>", ". ", clean)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{rel_path} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
