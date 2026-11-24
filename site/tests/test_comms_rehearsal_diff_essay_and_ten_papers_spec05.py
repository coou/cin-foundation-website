#!/usr/bin/env python3
"""Unit tests for the rehearsal-copy versus pop-up fatigue essay, Spec 05 pastel
watercolor vignette and dual desktop/mobile SVG explainers, and 38+14-term Base Thesis
grounding across six multilateral sovereign papers and four frontier lab paper pages (D-2225)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

NEW_ESSAY_REL = "blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html"
NEW_ESSAY_FIG = "ex-rehearsal-diff-airlock"

TARGET_SOVEREIGN_PAGES = (
    "labs/sovereign-papers/council-of-europe.html",
    "labs/sovereign-papers/g7-hiroshima.html",
    "labs/sovereign-papers/ietf-w3c-c2pa.html",
    "labs/sovereign-papers/in-aisi-network.html",
    "labs/sovereign-papers/iso-iec-ieee.html",
    "labs/sovereign-papers/oecd-aigo.html",
)

TARGET_LAB_PAGES = (
    "labs/lab-papers/ai21-labs.html",
    "labs/lab-papers/aleph-alpha.html",
    "labs/lab-papers/amazon-agi.html",
    "labs/lab-papers/contextual-ai.html",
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
    "dead-man",
    "C2PA",
    "Merkle",
    "Tulving",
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
    "Object-Capability",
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

REQUIRED_14_FULL_NAME_TERMS = (
    "observation confidence",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Jack Balkin",
    "unassisted competence",
    "Karl Friston",
    "Endel Tulving",
    "Elinor Ostrom",
    "Rudolf Meidner",
    "James Stodder",
    "Jacob Meluso",
    "Andy Clark &amp; David Chalmers",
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


class CommsRehearsalDiffEssayAndTenPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        all_rels = (
            [NEW_ESSAY_REL]
            + list(TARGET_SOVEREIGN_PAGES)
            + list(TARGET_LAB_PAGES)
        )
        for rel_path in all_rels:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_new_essay_spec05_watercolor_asset_and_dual_svg_explainer(self) -> None:
        img_path = IMG_DIR / "post-why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        text = self.texts[NEW_ESSAY_REL]
        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(NEW_ESSAY_FIG)}["\'][^>]*>(.*?)</figure>',
            text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{NEW_ESSAY_FIG} in {NEW_ESSAY_REL}")
        fig_content = fig_match.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn(f':root[data-theme="dark"] #{NEW_ESSAY_FIG}', fig_content)
        self.assertIn("#8FD4B6", fig_content)
        self.assertIn("#F09D82", fig_content)
        self.assertIn("background: transparent", fig_content)
        self.assertIn('class="diagram-desktop"', fig_content)
        self.assertIn('class="diagram-mobile"', fig_content)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, f"{NEW_ESSAY_REL} #{NEW_ESSAY_FIG} must contain desktop and mobile SVGs")

        mobile_root = ET.fromstring(svgs[1])
        mobile_lines = list(mobile_root.iter("line"))
        mobile_polys = list(mobile_root.iter("polygon"))
        self.assertGreaterEqual(len(mobile_lines), 3, "Mobile SVG missing stage connector lines")
        self.assertGreaterEqual(len(mobile_polys), 3, "Mobile SVG missing directional arrowheads")

        mobile_texts = list(mobile_root.iter("text"))
        self.assertLess(len(mobile_texts), 28)
        for text_el in mobile_texts:
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            self.assertGreaterEqual(fs, 11.0)
            anchor = text_el.attrib.get("text-anchor", "start")
            est_w = len(content) * (fs * 0.58)
            right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
            self.assertLessEqual(right_edge, 310.0, f"Text '{content}' overflows 310px ({right_edge:.1f})")

    def test_base_thesis_38_plus_14_grounding_and_primary_citations(self) -> None:
        all_pages = (
            [NEW_ESSAY_REL]
            + list(TARGET_SOVEREIGN_PAGES)
            + list(TARGET_LAB_PAGES)
        )
        for rel_path in all_pages:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside[^>]*for-researchers[^>]*>(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must contain researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")
            for extra in REQUIRED_14_FULL_NAME_TERMS:
                self.assertIn(extra, aside_combined, f"{rel_path} researcher aside missing full-name term '{extra}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside[^>]*for-researchers[^>]*>.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

        essay_text = self.texts[NEW_ESSAY_REL]
        for citation_token in (
            "arXiv:2606.08919",
            "arXiv:2606.21399",
            "arXiv:2611.25599",
            "arXiv:2610.15221",
            "arXiv:2410.07869",
            "software-world-model",
            "0.52",
            "0.09",
            "69.72%",
        ):
            self.assertIn(citation_token, essay_text)

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        text = self.texts[NEW_ESSAY_REL]
        body = text.split("---\n", 2)[2]
        body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
        body_no_aside = re.sub(r'<aside[^>]*for-researchers[^>]*>.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
        body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
        self.assertNotIn("—", body_no_aside, f"{NEW_ESSAY_REL} contains em-dash in body prose")
        self.assertNotIn("rather than", body_no_aside.lower(), f"{NEW_ESSAY_REL} contains 'rather than'")
        self.assertNotIn("instead of", body_no_aside.lower(), f"{NEW_ESSAY_REL} contains 'instead of'")

        ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
        sentences = []
        for p in ps:
            ct = re.sub(r"<sup[^>]*>.*?</sup>", "", p)
            ct = re.sub(r"<[^>]+>", " ", ct)
            ct = re.sub(r"\s+", " ", ct).strip()
            for s in re.split(r"(?<=[.!?])\s+", ct):
                if len(s.split()) > 3:
                    sentences.append(s)
        counts = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(counts), 22.0, f"{NEW_ESSAY_REL} median sentence > 22")
        self.assertLessEqual(max(counts), 35, f"{NEW_ESSAY_REL} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
