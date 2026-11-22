#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity, directional
mobile stage connectors, claim-first line editing, zero rather-than/instead-of contrasts,
and 38+14-term five-primitive Base Thesis grounding across eleven Value, cooperative-ownership,
public-compute, pricing-collusion, and Theme 5 contribution research pages (D-2172):
- site/content/blog/who-gets-credit-for-upkeep.html (#ex-maintenance-receipts)
- site/content/blog/giving-credit-when-many-hands-build.html (#ex-counterfactual-credit)
- site/content/blog/paying-for-words-instead-of-the-repair.html (#ex-verifiable-work)
- site/content/blog/when-the-middleman-pads-the-meter.html (#ex-middleman-relay-audit)
- site/content/blog/when-the-cider-press-runs-itself.html (#ex-coop-press-loop)
- site/content/blog/who-should-own-intelligence.html (#ex-public-compute)
- site/content/blog/public-computing-explained.html (#ex-public-computing-layers)
- site/content/blog/stopping-the-race-to-the-bottom.html (#ex-safety-floor)
- site/content/blog/why-pricing-bots-learn-not-to-compete.html (#ex-pricing-loop)
- site/content/blog/when-pricing-bots-bid-on-public-contracts.html (#ex-procurement-audit)
- site/content/research.html (#ex-research-status)
"""

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


CONTENT_DIR = pathlib.Path(__file__).resolve().parents[1] / "content"

DUAL_SVG_PAGE_CASES = (
    ("blog/who-gets-credit-for-upkeep.html", "ex-maintenance-receipts"),
    ("blog/giving-credit-when-many-hands-build.html", "ex-counterfactual-credit"),
    ("blog/paying-for-words-instead-of-the-repair.html", "ex-verifiable-work"),
    ("blog/when-the-middleman-pads-the-meter.html", "ex-middleman-relay-audit"),
    ("blog/when-the-cider-press-runs-itself.html", "ex-coop-press-loop"),
    ("blog/who-should-own-intelligence.html", "ex-public-compute"),
    ("blog/public-computing-explained.html", "ex-public-computing-layers"),
    ("blog/stopping-the-race-to-the-bottom.html", "ex-safety-floor"),
    ("blog/why-pricing-bots-learn-not-to-compete.html", "ex-pricing-loop"),
    ("blog/when-pricing-bots-bid-on-public-contracts.html", "ex-procurement-audit"),
    ("research.html", "ex-research-status"),
)

ALL_PAGES = tuple(rel for rel, _ in DUAL_SVG_PAGE_CASES)

REQUIRED_RESEARCHER_TERMS = (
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
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "Kevin Fu",
    "Wenyuan Xu",
    "1:1",
    "exocortex",
    "Bach",
    "Joscha Bach",
    "Clark &amp; Chalmers",
    "Andy Clark",
    "David Chalmers",
    "information fiduciary",
    "Balkin",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Friston",
    "Karl Friston",
    "Private Autobiographical Ledger",
    "Public Attestation and Escrow Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Dennis",
    "Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "Meluso",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "Stodder",
    "James Stodder",
    "Meidner",
    "Rudolf Meidner",
    "Ostrom",
    "Elinor Ostrom",
    "Levin",
    "Michael Levin",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

CANONICAL_SOURCES = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
    "CBO9780511807763",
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
    "MMCT",
)


class ValueTenEssaysAndResearchTheme5ClaimFirstSpec05Tests(unittest.TestCase):
    """Verify Spec 05 mobile/dark-mode SVG parity, directional mobile stage connectors,
    claim-first openings, zero negative contrasts, and 38+14-term five-primitive Base Thesis
    grounding across all eleven upgraded Value, cooperative-ownership, and Research pages."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path in ALL_PAGES
        }

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs_with_connectors(self) -> None:
        for rel_path, fig_id in DUAL_SVG_PAGE_CASES:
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
            self.assertIn(':root[data-theme="dark"]', fig_html)
            self.assertIn("#8FD4B6", fig_html)
            self.assertIn("#F09D82", fig_html)
            self.assertIn("diagram-desktop", fig_html)
            self.assertIn("diagram-mobile", fig_html)
            self.assertIn("@media (max-width: 640px)", fig_html)
            self.assertIn("@media (max-width: 600px)", fig_html)

            svg_blocks = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.DOTALL)
            self.assertEqual(len(svg_blocks), 2, f"{rel_path} must have desktop + mobile SVGs")

            for svg_raw in svg_blocks:
                root = ET.fromstring(svg_raw)
                self.assertEqual(root.attrib.get("role"), "img", f"{rel_path} SVG must have role='img'")
                self.assertNotIn("height", root.attrib, f"{rel_path} SVG must not carry height attribute")
                self.assertIsNotNone(root.find("title"))
                self.assertIsNotNone(root.find("desc"))
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG exceeds 27 text nodes ({len(text_nodes)})")
                for elem in text_nodes:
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
            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 3, f"{rel_path} .diagram-mobile missing connector <line>")
            self.assertGreaterEqual(len(mobile_polys), 3, f"{rel_path} .diagram-mobile missing arrowhead <polygon>")

            for elem in mobile_root.iter():
                tag = elem.tag.split("}")[-1]
                if tag == "rect":
                    w = float(elem.attrib.get("width", "0"))
                    self.assertLessEqual(w, 320.0, f"{rel_path} mobile SVG rect width {w} > 320px")
                elif tag == "text":
                    content = (elem.text or "").strip()
                    if not content:
                        continue
                    x = float(elem.attrib.get("x", "0"))
                    fs = float(elem.attrib.get("font-size", "11").replace("px", ""))
                    anchor = elem.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.58)
                    right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                    )

    def test_base_thesis_38_plus_14_term_grounding_and_canonical_sources(self) -> None:
        for rel_path in ALL_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")
            aside_text = "\n".join(asides)
            for term in REQUIRED_RESEARCHER_TERMS:
                self.assertIn(term, aside_text, f"{rel_path} researcher aside missing '{term}'")
            for src in CANONICAL_SOURCES:
                self.assertIn(src, text, f"{rel_path} footnotes missing canonical Base Thesis source '{src}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_claim_first_voice_and_humanizer_sentence_invariants(self) -> None:
        for rel_path in ALL_PAGES:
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
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            body_no_link_titles = re.sub(r'<a\b[^>]*>Paying for words instead of the repair</a>', "", body_no_aside)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")
            self.assertNotIn("rather than", body_no_aside.lower(), f"{rel_path} contains 'rather than'")
            self.assertNotIn("instead of", body_no_link_titles.lower(), f"{rel_path} contains 'instead of'")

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


if __name__ == "__main__":
    unittest.main()
