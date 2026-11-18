#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity and five-primitive Base Thesis
grounding across the inbox-sentry, invoice-injection, open-logbook, and ask-first essays."""

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


BLOG_DIR = pathlib.Path(__file__).resolve().parents[1] / "content" / "blog"

ESSAY_CASES = (
    ("why-your-inbox-is-not-a-security-guard.html", "ex-out-of-band-approval"),
    ("when-an-invoice-gives-orders-to-your-assistant.html", "ex-invoice-boundary"),
    ("why-an-assistant-needs-an-open-logbook.html", "ex-open-logbook"),
    ("why-assistants-should-ask-first.html", "ex-ask-dont-equip"),
)


class SiteCriticInboxInvoiceLogbookAskSpec05Tests(unittest.TestCase):
    """Verify Spec 05 unboxed mobile/dark-mode SVG parity and five-primitive Base Thesis grounding
    across why-your-inbox-is-not-a-security-guard, when-an-invoice-gives-orders-to-your-assistant,
    why-an-assistant-needs-an-open-logbook, and why-assistants-should-ask-first."""

    @classmethod
    def setUpClass(cls):
        cls.texts = {
            filename: (BLOG_DIR / filename).read_text(encoding="utf-8")
            for filename, _ in ESSAY_CASES
        }

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82, unboxed transparent containers, dual desktop/mobile SVGs, and >=11px text."""
        for filename, fig_id in ESSAY_CASES:
            text = self.texts[filename]
            self.assertIn(f'id="{fig_id}"', text)
            self.assertIn("background: transparent;", text, f"{filename} explainer must be unboxed")
            self.assertIn("@media (prefers-color-scheme: dark)", text)
            self.assertIn(f'[data-theme="dark"] #{fig_id}', text)
            self.assertIn("#8FD4B6", text)
            self.assertIn("#F09D82", text)
            self.assertNotIn("text-transform: uppercase", text, f"{filename} uses uppercase CSS transform")
            self.assertIn('class="diagram-desktop"', text)
            self.assertIn('class="diagram-mobile"', text)
            self.assertIn("@media (max-width: 640px)", text)

            svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", text, re.DOTALL)
            self.assertEqual(len(svg_blocks), 2, f"{filename} must have desktop + mobile SVGs")

            for svg_raw in svg_blocks:
                root = ET.fromstring(svg_raw)
                for elem in root.iter():
                    tag = elem.tag.split("}")[-1]
                    if tag == "text":
                        fs = elem.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{filename} has SVG <text> below 11px: {fs}",
                            )

            mobile_root = ET.fromstring(svg_blocks[1])
            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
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

    def test_svg_accessibility_titles_descs_and_js_hooks_preserved(self):
        """All desktop and mobile SVG explainers must preserve accessible <title>/<desc> IDs and site.js hooks."""
        expected_ids = {
            "why-your-inbox-is-not-a-security-guard.html": (
                "ex-oob-title",
                "ex-oob-desc",
                "ex-oob-m-title",
                "ex-oob-m-desc",
                "ex-oob-toggle",
                "ex-oob-left-status",
                "ex-oob-right-status",
            ),
            "when-an-invoice-gives-orders-to-your-assistant.html": (
                "ex-invoice-title",
                "ex-invoice-desc",
                "ex-invoice-m-title",
                "ex-invoice-m-desc",
            ),
            "why-an-assistant-needs-an-open-logbook.html": (
                "ex-logbook-title",
                "ex-logbook-desc",
                "ex-logbook-m-title",
                "ex-logbook-m-desc",
            ),
            "why-assistants-should-ask-first.html": (
                "ex-ask-title",
                "ex-ask-desc",
                "ex-ask-mob-title",
                "ex-ask-mob-desc",
                "ex-waypoint-status",
                "ex-toggle-mode",
            ),
        }
        for filename, ids in expected_ids.items():
            text = self.texts[filename]
            for hook_id in ids:
                self.assertIn(f'id="{hook_id}"', text, f"{filename} missing SVG accessibility or JS hook ID #{hook_id}")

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
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            aside_match = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertIsNotNone(aside_match, f"{filename} missing <aside class='for-researchers'>")
            aside_text = aside_match.group(1)
            for term in required_researcher_terms:
                self.assertIn(term, aside_text, f"{filename} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
        """All four essays must pass median <= 22 words, max <= 35 words, zero em-dashes, and zero callouts."""
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            self.assertNotIn('<div class="callout">', text)
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{filename} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{filename} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{filename} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
