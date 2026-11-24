#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity, claim-first
line editing, zero rather-than/instead-of contrasts, counter-sycophancy test-gated execution
integration on Shared Horizon, and 62-term five-primitive Base Thesis grounding across six
cintnet.org pages (D-2320):
- site/content/blog/how-an-ai-assistant-should-say-it-might-be-wrong.html (#ex-honest-uncertainty)
- site/content/blog/how-long-errands-stay-on-track.html (#ex-errand-checkpoints)
- site/content/blog/instructions-are-clues-not-orders.html (#ex-clues-vs-orders)
- site/content/blog/keeping-voice-assistants-from-stealing-your-eyes.html (#ex-glanceable-voice-displays)
- site/content/blog/locking-an-errand-to-your-touch.html (#ex-biometric-binding)
- site/content/labs/shared-horizon.html (#ex-horizon-hexagon)
"""

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


CONTENT_DIR = pathlib.Path(__file__).resolve().parents[1] / "content"

PAGE_CASES = (
    ("blog/how-an-ai-assistant-should-say-it-might-be-wrong.html", "ex-honest-uncertainty"),
    ("blog/how-long-errands-stay-on-track.html", "ex-errand-checkpoints"),
    ("blog/instructions-are-clues-not-orders.html", "ex-clues-vs-orders"),
    ("blog/keeping-voice-assistants-from-stealing-your-eyes.html", "ex-glanceable-voice-displays"),
    ("blog/locking-an-errand-to-your-touch.html", "ex-biometric-binding"),
    ("labs/shared-horizon.html", "ex-horizon-hexagon"),
)

REQUIRED_BASE_THESIS_TERMS = (
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diode",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "Kevin Fu",
    "Wenyuan Xu",
    "Endel Tulving",
    "Tulving, 1972",
    "1:1",
    "exocortex",
    "Joscha Bach",
    "Bach, 2009",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Clark &amp; Chalmers, 1998",
    "Good Regulator",
    "Conant &amp; Ashby, 1970",
    "do(x)",
    "Pearl, 2009",
    "Thompson, 1984",
    "information fiduciary",
    "Jack Balkin",
    "Balkin, 2016",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Friston, 2010",
    "Friston, 2013",
    "Michael Levin",
    "Levin, 2019",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Jack B. Dennis",
    "Earl C. Van Horn",
    "Dennis &amp; Van Horn, 1966",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "Jacob Meluso",
    "Meluso et al., 2025",
    "mutual credit",
    "James Stodder",
    "Stodder, 2009",
    "Meidner",
    "Rudolf Meidner",
    "Ostrom",
    "Elinor Ostrom",
    "Ostrom, 1990",
    "Bracale Syrnikov",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

CANONICAL_BASE_THESIS_SOURCES = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "10.1257/aer.100.3.641",
    "employeeinvestme0000meid",
)


class EditorFiveAssistantErrandsAndSharedHorizonSpec05Tests(unittest.TestCase):
    """Verify Spec 05 mobile/dark-mode SVG parity, claim-first openings, zero negative contrasts,
    counter-sycophancy test-gated execution provenance, and 62-term five-primitive Base Thesis
    grounding across all six pages."""

    @classmethod
    def setUpClass(cls):
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All six explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82, unboxed transparent containers, dual desktop/mobile SVGs with
        directional polygon arrowheads, >=11px text, and <=310px mobile rect/text right-edge bounds."""
        for rel_path, fig_id in PAGE_CASES:
            text = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>.*?</figure>',
                text,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"Missing #{fig_id} in {rel_path}")
            fig_html = fig_m.group(0)

            self.assertIn("background: transparent", fig_html, f"{rel_path} explainer must be unboxed")
            self.assertIn("@media (prefers-color-scheme: dark)", fig_html)
            self.assertIn('[data-theme="dark"]', fig_html)
            self.assertIn("#8FD4B6", fig_html)
            self.assertIn("#F09D82", fig_html)
            self.assertIn("diagram-desktop", fig_html)
            self.assertIn("diagram-mobile", fig_html)
            self.assertIn("@media (max-width: 640px)", fig_html)

            svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.DOTALL)
            self.assertEqual(len(svg_blocks), 2, f"{rel_path} must have desktop + mobile SVGs")

            for svg_raw in svg_blocks:
                root = ET.fromstring(svg_raw)
                self.assertIn(root.attrib.get("role"), ("img", "group"), f"{rel_path} SVG must have role='img' or 'group'")
                self.assertIn("<polygon", svg_raw, f"{rel_path} SVG missing directional <polygon> arrowheads")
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
            self.assertIn("<line", svg_blocks[1], f"{rel_path} .diagram-mobile missing connector <line>")
            self.assertIn("<polygon", svg_blocks[1], f"{rel_path} .diagram-mobile missing arrowhead <polygon>")
            for elem in mobile_root.iter():
                tag = elem.tag.split("}")[-1]
                if tag == "rect":
                    w = float(elem.attrib.get("width", "0"))
                    self.assertLessEqual(w, 310.0, f"{rel_path} mobile SVG rect width {w} > 310px")
                elif tag == "text":
                    content = (elem.text or "").strip()
                    if not content:
                        continue
                    x = float(elem.attrib.get("x", "0"))
                    fs = float(elem.attrib.get("font-size", "11").replace("px", ""))
                    anchor = elem.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.56)
                    right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                    )

    def test_base_thesis_62_term_grounding_and_canonical_sources(self):
        """Each page's <aside class='for-researchers'> must reference all 62 canonical five-primitive
        Base Thesis terms, link to all three interactive Labs, and cite the canonical primary sources
        while keeping everyday prose leak-free."""
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
            "MMCT",
        )
        for rel_path, _ in PAGE_CASES:
            text = self.texts[rel_path]
            aside_match = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertIsNotNone(aside_match, f"{rel_path} missing <aside class='for-researchers'>")
            aside_text = aside_match.group(1)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), aside_text.lower(), f"{rel_path} researcher aside missing '{term}'")
            for src in CANONICAL_BASE_THESIS_SOURCES:
                self.assertIn(src, text, f"{rel_path} footnotes missing canonical Base Thesis source '{src}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_shared_horizon_counter_sycophancy_and_claim_first_voice_invariants(self):
        """Shared Horizon must reflect counter-sycophancy test-gated execution provenance, and all six
        pages must open with their direct takeaway claim, pass median <= 20 words, max <= 35 words,
        zero em-dashes, and zero rather-than/instead-of contrasts."""
        sh_text = self.texts["labs/shared-horizon.html"]
        for token in (
            "separate conversational agreement from deterministic test gates and rollbacks",
            "https://arxiv.org/abs/2608.26511",
            "https://arxiv.org/abs/2611.16722",
            "https://arxiv.org/abs/2503.14499",
            "https://arxiv.org/abs/2609.17930",
        ):
            self.assertIn(token, sh_text, f"labs/shared-horizon.html missing counter-sycophancy token {token!r}")

        for rel_path, _ in PAGE_CASES:
            text = self.texts[rel_path]
            self.assertNotIn('<div class="callout">', text)
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()
            body = re.split(r"---\r?\n", text, maxsplit=2)[2]
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.DOTALL)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening <p>")
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} does not open sentence 1 with its direct takeaway claim: {first_p_plain[:80]}",
            )
            clean = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            clean = re.sub(r"</(h[1-6]|p|li|div|figcaption|blockquote)>", ". ", clean, flags=re.IGNORECASE)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{rel_path} contains em-dash in body prose")
            self.assertIsNone(
                re.search(r"\brather than\b", clean_text, re.I),
                f"{rel_path} still contains 'rather than' contrast in everyday prose",
            )
            self.assertIsNone(
                re.search(r"\binstead of\b", clean_text, re.I),
                f"{rel_path} still contains 'instead of' contrast in everyday prose",
            )
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
