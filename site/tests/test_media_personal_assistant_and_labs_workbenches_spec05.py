#!/usr/bin/env python3
"""Deterministic verification suite for Spec 05 mobile/dark-mode SVG parity,
directional mobile stage connectors, claim-first openings, zero-contrast prose invariants,
and complete 38+8-term five-primitive Base Thesis researcher disclosures across
an-assistant-that-works-only-for-you.html, why-safety-checks-should-not-read-your-diary.html,
protocol-inspector.html, sensor-boundary.html, shared-horizon.html, and lab-papers/index.html (D-2152)."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"

TARGET_PAGES = (
    ("blog/an-assistant-that-works-only-for-you.html", "ex-skin-not-glass"),
    ("blog/why-safety-checks-should-not-read-your-diary.html", "ex-encrypted-safety-audit"),
    ("labs/protocol-inspector.html", "ex-protocol-stack"),
    ("labs/sensor-boundary.html", "ex-sensor-wind-tunnel"),
    ("labs/shared-horizon.html", "ex-horizon-hexagon"),
    ("labs/lab-papers/index.html", "ex-lp-hub-blueprint"),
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

EXTRA_SCHOLAR_AND_CONCEPT_TERMS = (
    "observation confidence",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Jack Balkin",
    "unassisted competence",
    "Object-Capability",
    "Public Attestation and Escrow Ledger",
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
    "MMCT",
)

FORBIDDEN_HUMANIZER_WORDS = (
    "delve",
    "tapestry",
    "testament",
    "underscore",
    "showcase",
    "foster",
    "pivotal",
    "intricate",
    "realm",
    "vibrant",
    "seamless",
    "crucial",
    "landscape",
)


class MediaPersonalAssistantAndLabsWorkbenchesSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs_with_mobile_connectors(self) -> None:
        """All six explainers must define prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82, dual desktop and mobile SVGs, >=11px typography, <=310px mobile
        right-edge bounds, and vertical stage connector lines and arrowheads in .diagram-mobile."""
        for rel_path, fig_id in TARGET_PAGES:
            text = self.texts[rel_path]
            self.assertIn("@media (prefers-color-scheme: dark)", text, f"{rel_path} missing prefers-color-scheme: dark")
            self.assertIn('[data-theme="dark"]', text, f"{rel_path} missing [data-theme='dark']")
            self.assertIn("#8FD4B6", text, f"{rel_path} missing #8FD4B6 dark token")
            self.assertIn("#F09D82", text, f"{rel_path} missing #F09D82 dark token")

            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(1)

            self.assertIn('class="diagram-desktop"', fig_content, f"{rel_path} missing .diagram-desktop")
            self.assertIn('class="diagram-mobile"', fig_content, f"{rel_path} missing .diagram-mobile")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                self.assertIsNotNone(root.find("title"), f"{rel_path} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{rel_path} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")

            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 2, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polys), 2, f"{rel_path} mobile SVG missing directional arrowheads")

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

    def test_base_thesis_38_term_grounding_and_anti_leak_gate(self) -> None:
        """All six pages must reference all 38+9 canonical five-primitive Base Thesis terms
        inside <aside class='for-researchers'> while keeping everyday body prose free of leaks."""
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must contain researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")
            for extra in EXTRA_SCHOLAR_AND_CONCEPT_TERMS:
                self.assertIn(extra, aside_combined, f"{rel_path} researcher aside missing '{extra}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r"<script\b.*?</script>", "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_claim_first_openings_zero_contrasts_and_sentence_length_invariants(self) -> None:
        """All six pages must open sentence 1 with their front-matter takeaway claim, eliminate
        negative contrast constructions ('instead of', 'rather than', 'not only', 'not merely'),
        contain zero em-dashes or stock AI words, and obey median <= 20w and max <= 35w."""
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.IGNORECASE)
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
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

            no_script = re.sub(r"<script\b[^>]*>.*?</script>", "", text, flags=re.DOTALL)
            self.assertIsNone(
                contrast_re.search(no_script),
                f"{rel_path} still contains negative contrast phrasing: {contrast_re.findall(no_script)}",
            )

            body_no_aside = re.sub(r"<(style|script|figure|svg|aside|table|nav|form)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                if "lp-sec-kicker" in p:
                    continue
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                lower = ct.lower()
                for word in FORBIDDEN_HUMANIZER_WORDS:
                    self.assertIsNone(
                        re.search(rf"\b{word}\b", lower),
                        f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                    )
                for s in re.split(r"(?<!\d)[.!?]+(?!\d)\s*", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)

            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
