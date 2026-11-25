#!/usr/bin/env python3
"""Deterministic Spec 05 SVG, claim-first sub-70w prose, ShellBench & insider-honeypot
containment grounding, and 63-term Base Thesis provenance suite across our three
containment, capability-lease, and outer-boundary blog essays (D-2362):
- site/content/blog/why-containment-runs-out-of-time.html (#ex-containment-horizon)
- site/content/blog/power-on-loan-not-owned.html (#ex-power-lease)
- site/content/blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html (#ex-internal-probe-vs-boundary)
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

TARGET_ESSAYS = (
    ("blog/why-containment-runs-out-of-time.html", "ex-containment-horizon"),
    ("blog/power-on-loan-not-owned.html", "ex-power-lease"),
    (
        "blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html",
        "ex-internal-probe-vs-boundary",
    ),
)

REQUIRED_63_BASE_THESIS_TERMS = (
    "egocentric",
    "sensorium",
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
    "Endel Tulving",
    "Tulving, 1972",
    "transduction realism",
    "Signed Is Not True",
    "analog hole",
    "Kevin Fu and Wenyuan Xu",
    "Fu &amp; Xu, 2018",
    "biological person",
    "monogamous",
    "1:1",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Bach, 2009",
    "Extended Mind",
    "Andy Clark &amp; David Chalmers",
    "Andy Clark and David Chalmers",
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
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Jack B. Dennis and Earl C. Van Horn",
    "Dennis &amp; Van Horn, 1966",
    "Byzantine",
    "3f + 1",
    "polycentric",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Stodder, 2009",
    "frontier-lab overlays",
    "Bracale Syrnikov et al., 2026",
    "Rudolf Meidner",
    "Meidner, 1978",
    "Elinor Ostrom",
    "Ostrom, 1990",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

CANONICAL_FOOTNOTE_REFS = (
    "2611.32946",
    "2610.26664",
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
    "10.1017/cbo9780511807763",
)

FORBIDDEN_EVERYDAY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "SCITT",
    "RATS",
    "IEC 61508",
    "MMCT",
)


class ContainmentHorizonLeaseAndReceiptsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in TARGET_ESSAYS
        }

    def test_spec05_dark_mode_dual_svgs_mobile_arrowheads_and_310px_bounds(self) -> None:
        """All three explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82, valid dual XML SVGs without height='auto', directional mobile
        <polygon> arrowheads, #FAF3EA paper canvas, >=11px text, and <=310px mobile bounds."""
        for rel_path, fig_id in TARGET_ESSAYS:
            text = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid="{re.escape(fig_id)}"[^>]*>.*?</figure>',
                text,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"Missing #{fig_id} in {rel_path}")
            fig_html = fig_m.group(0)

            self.assertIn("background: transparent", fig_html)
            self.assertIn("@media (prefers-color-scheme: dark)", fig_html)
            self.assertIn(f':root[data-theme="dark"] #{fig_id}', fig_html)
            self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_html)
            self.assertIn("#8FD4B6", fig_html)
            self.assertIn("#F09D82", fig_html)
            self.assertIn("@media (max-width: 640px)", fig_html)
            self.assertIn("@media (max-width: 600px)", fig_html)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must have desktop + mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertNotIn("height", root.attrib, f"{rel_path} SVG carries invalid height attribute")
                self.assertIsNotNone(root.find("title"))
                self.assertIsNotNone(root.find("desc"))
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG has >= 28 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} SVG text < 11px")

            self.assertIn("#FAF3EA", svgs[1], f"{rel_path} mobile SVG missing #FAF3EA paper rect")
            mobile_root = ET.fromstring(svgs[1])
            vb = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb[2]), 330.0)
            mobile_polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_polys), 4, f"{rel_path} mobile SVG missing stage arrowheads")

            for elem in mobile_root.iter():
                tag = elem.tag.split("}")[-1]
                if tag == "rect":
                    self.assertLessEqual(float(elem.attrib.get("width", "0")), 310.0)
                elif tag == "line":
                    self.assertLessEqual(float(elem.attrib.get("x2", "0")), 310.0)
                elif tag == "text":
                    content = (elem.text or "").strip()
                    if not content:
                        continue
                    x = float(elem.attrib.get("x", "0"))
                    fs = float(elem.attrib.get("font-size", "11"))
                    anchor = elem.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.58)
                    right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"{rel_path} mobile SVG text '{content}' overflows 310px (right_edge={right_edge:.1f})",
                    )

    def test_63_term_base_thesis_provenance_shellbench_honeypots_and_zero_leaks(self) -> None:
        """All three essays must ground researcher disclosures in all 63+ canonical five-primitive
        Base Thesis terms plus ShellBench (arXiv:2611.32946) and insider honeypots (arXiv:2610.26664)
        while keeping everyday body prose 100% leak-free."""
        for rel_path, _ in TARGET_ESSAYS:
            text = self.texts[rel_path]
            aside_m = re.search(r'<aside class="for-researchers">(.*?)</aside>', text, flags=re.DOTALL)
            self.assertIsNotNone(aside_m, f"{rel_path} missing researcher aside")
            aside_text = aside_m.group(1)
            for term in REQUIRED_63_BASE_THESIS_TERMS:
                self.assertIn(term, aside_text, f"{rel_path} researcher aside missing '{term}'")
            for ref in CANONICAL_FOOTNOTE_REFS:
                self.assertIn(ref, text, f"{rel_path} missing canonical footnote reference '{ref}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", " ", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', " ", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_EVERYDAY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday prose")

    def test_claim_first_sub_70w_paragraphs_and_zero_contrasts(self) -> None:
        """All three essays must open sentence 1 with their takeaway claim, keep every everyday
        paragraph under 70 words, maintain median <= 20w and max <= 35w sentences, and avoid
        em-dashes, legacy callouts, and rather-than/instead-of contrasts."""
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.I)
        for rel_path, _ in TARGET_ESSAYS:
            text = self.texts[rel_path]
            self.assertNotIn('class="callout"', text, f"{rel_path} has legacy div.callout")
            self.assertIsNone(
                contrast_re.search(text),
                f"{rel_path} contains negative contrast phrasing: {contrast_re.findall(text)}",
            )

            takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(takeaway_m)
            takeaway = takeaway_m.group(1).strip()

            body = re.split(r"---\r?\n", text, maxsplit=2)[2]
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.DOTALL)
            self.assertIsNotNone(first_p)
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} does not open claim-first: {first_p_plain[:80]}",
            )

            everyday = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            self.assertNotIn("—", everyday, f"{rel_path} contains em-dash in everyday prose")

            for p_html in re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", everyday, flags=re.DOTALL):
                p_clean = re.sub(r"<sup>.*?</sup>", "", p_html, flags=re.DOTALL)
                p_clean = re.sub(r"<[^>]+>", " ", p_clean)
                p_words = p_clean.split()
                self.assertLess(
                    len(p_words),
                    70,
                    f"{rel_path} paragraph has {len(p_words)} >= 70 words: {' '.join(p_words[:14])}...",
                )

            sentences = []
            for blk in re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", everyday, flags=re.DOTALL):
                ct = re.sub(r"<sup>.*?</sup>", "", blk, flags=re.DOTALL)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(counts),
                20.0,
                f"{rel_path} median sentence {statistics.median(counts)} > 20w",
            )
            self.assertLessEqual(
                max(counts),
                35,
                f"{rel_path} max sentence {max(counts)} > 35w",
            )


if __name__ == "__main__":
    unittest.main()
