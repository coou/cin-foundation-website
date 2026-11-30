#!/usr/bin/env python3
"""Unit tests for the independent safety-inspection versus guided-tour essay, Spec 05 pastel
watercolor illustration and dual desktop/mobile SVG explainers with OS-dark WCAG AAA parity,
inbound body link topology, 38+14-term Base Thesis grounding, and fifteen timestamped podcast
concern reflections on cintnet.org/blog/ (D-2184)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

ESSAY_REL = "blog/why-a-guided-tour-is-not-a-safety-inspection.html"
INBOUND_REL = "blog/why-an-ai-agent-will-not-audit-itself.html"
FIG_ID = "ex-guided-tour-vs-independent-inspection"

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


class PublisherGuidedTourSafetyInspectionAndPodcastReflectionsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        essay_path = CONTENT_DIR / ESSAY_REL
        inbound_path = CONTENT_DIR / INBOUND_REL
        assert essay_path.is_file(), f"Missing target blog page: {essay_path}"
        assert inbound_path.is_file(), f"Missing inbound blog page: {inbound_path}"
        cls.essay_text = essay_path.read_text(encoding="utf-8")
        cls.inbound_text = inbound_path.read_text(encoding="utf-8")

    def test_new_essay_spec05_watercolor_asset_dual_svg_and_os_dark_wcag_parity(self) -> None:
        img_path = IMG_DIR / "post-why-a-guided-tour-is-not-a-safety-inspection.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(FIG_ID)}["\'][^>]*>(.*?)</figure>',
            self.essay_text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{FIG_ID}")
        fig_content = fig_match.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn(f':root:not([data-theme="light"]) #{FIG_ID}', fig_content)
        self.assertIn(f':root:not([data-theme="light"]):not([data-theme="dark"]) #{FIG_ID} figcaption', fig_content)
        self.assertIn("#4D463D", fig_content)
        self.assertIn(f':root[data-theme="light"] #{FIG_ID}', fig_content)
        self.assertIn(f':root[data-theme="dark"] #{FIG_ID}', fig_content)
        self.assertIn("#8FD4B6", fig_content)
        self.assertIn("#F09D82", fig_content)
        self.assertIn("background: transparent", fig_content)
        self.assertIn('class="diagram-desktop"', fig_content)
        self.assertIn('class="diagram-mobile"', fig_content)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2)
        for svg_raw in svgs:
            root = ET.fromstring(svg_raw)
            text_nodes = list(root.iter("{http://www.w3.org/2000/svg}text")) + list(root.iter("text"))
            self.assertLess(len(text_nodes), 28, "SVG text density must stay < 28 elements")
            for text_el in text_nodes:
                fs = float(text_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0)

        mobile_root = ET.fromstring(svgs[1])
        mobile_texts = list(mobile_root.iter("{http://www.w3.org/2000/svg}text")) + list(mobile_root.iter("text"))
        for text_el in mobile_texts:
            content = "".join(text_el.itertext()).strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_w = len(content) * (fs * 0.58)
            right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
            self.assertLessEqual(right_edge, 310.0)

    def test_base_thesis_38_plus_14_grounding_arxiv_citations_inbound_link_and_fifteen_podcast_reflections(self) -> None:
        self.assertIn(
            'href="/blog/why-a-guided-tour-is-not-a-safety-inspection/"',
            self.inbound_text,
            "Sibling essay must link to /blog/why-a-guided-tour-is-not-a-safety-inspection/ for zero-island topology",
        )

        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.essay_text, re.DOTALL)
        self.assertGreaterEqual(len(asides), 1)
        aside_combined = "\n".join(asides)
        for term in REQUIRED_38_BASE_THESIS_TERMS:
            self.assertIn(term, aside_combined, f"Researcher aside missing '{term}'")
        for extra in REQUIRED_14_FULL_NAME_TERMS:
            self.assertIn(extra, aside_combined, f"Researcher aside missing full-name term '{extra}'")

        body_only = self.essay_text.split("---\n", 2)[2]
        body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
        body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
        body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_only, f"Leaked '{leak}' into everyday body prose")

        for arxiv_id in (
            "arXiv:2609.18272",
            "arXiv:2610.28679",
            "arXiv:2611.21832",
            "arXiv:2610.00327",
            "arXiv:2610.20668",
            "arXiv:2608.17176",
        ):
            self.assertIn(arxiv_id, self.essay_text)

        for vid in (
            "Ahi52SdK588",
            "FiSr_OXXTTY",
            "NSlTW_-XLn8",
            "P6-_knLbuuk",
            "uZZEfe2OmAE",
            "SLD6HIdFhXw",
            "583ThJIqQ7k",
            "KGA7B_c_S4s",
            "ZSHa-EuNJao",
            "heiGKFgvJvk",
            "yYdwC786e1A",
            "F-mPAkW9QoE",
            "rbAuHPKZiuQ",
            "Bx2A68xF-FY",
            "3WLNCrLebcE",
        ):
            self.assertIn(f"https://www.youtube.com/watch?v={vid}", self.essay_text)

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        for rel_path, text in ((ESSAY_REL, self.essay_text), (INBOUND_REL, self.inbound_text)):
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")
            if rel_path == ESSAY_REL:
                self.assertNotIn("rather than", body_no_aside.lower())
                self.assertNotIn("instead of", body_no_aside.lower())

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
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20.0w")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35w")


if __name__ == "__main__":
    unittest.main()
