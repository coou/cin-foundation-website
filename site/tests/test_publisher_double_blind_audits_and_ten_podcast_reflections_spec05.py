#!/usr/bin/env python3
"""Unit tests for the double-blind clean-room AI safety audits essay,
Spec 05 pastel watercolor illustration and dual desktop/mobile SVG explainer,
62-term five-primitive Base Thesis researcher provenance, and ten timestamped
podcast concern reflections across cintnet.org/blog/ (D-2343)."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

NEW_ESSAY = "blog/testing-closed-ai-models-without-leaking-secrets.html"
NEW_FIG_ID = "ex-double-blind-enclave"

PODCAST_MAP = {
    NEW_ESSAY: ("IO9ce7ubAJ8", "BtYmz__zpkA", "0NE89Nzfk20", "4Cjb7691GJ8", "SLD6HIdFhXw"),
    "blog/who-gets-credit-for-upkeep.html": ("0NE89Nzfk20", "4Cjb7691GJ8", "U2DDKdUvq6k"),
    "blog/why-your-shopping-assistant-needs-a-bargaining-shield.html": ("35ypZJ3Zc0Y", "_ftZJlpOsYY"),
    "blog/stopping-the-race-to-the-bottom.html": ("io7qhEjJoik", "m8Qr82cqI3A"),
}

REQUIRED_BASE_THESIS_TERMS = (
    "multimodal egocentric",
    "perceptual sensorium",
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
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Andy Clark &amp; David Chalmers",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Michael Levin",
    "cognitive light cone",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Dennis &amp; Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_NINE_CITATIONS = (
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark &amp; Chalmers, 1998",
    "Thompson, 1984",
    "Conant &amp; Ashby, 1970",
    "Dennis &amp; Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)

REQUIRED_EIGHT_SOURCE_URLS = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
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
    "SCITT",
    "IEC 61508",
    "IETF RATS",
)


class PublisherDoubleBlindAuditsAndTenPodcastReflectionsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path in PODCAST_MAP:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_new_essay_spec05_watercolor_asset_and_dual_svg_explainer(self) -> None:
        img_path = IMG_DIR / "post-testing-closed-ai-models-without-leaking-secrets.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        text = self.texts[NEW_ESSAY]
        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(NEW_FIG_ID)}["\'][^>]*>(.*?)</figure>',
            text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{NEW_FIG_ID} in {NEW_ESSAY}")
        fig_content = fig_match.group(1)

        for token in (
            "@media (prefers-color-scheme: dark)",
            f':root[data-theme="dark"] #{NEW_FIG_ID}',
            "#8FD4B6",
            "#F09D82",
            "background: transparent",
            'class="diagram-desktop"',
            'class="diagram-mobile"',
        ):
            self.assertIn(token, fig_content, f"{NEW_ESSAY} #{NEW_FIG_ID} missing {token}")

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
        self.assertEqual(len(svgs), 2, f"{NEW_ESSAY} #{NEW_FIG_ID} must contain desktop and mobile SVGs")

        for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
            root = ET.fromstring(svg_str)
            self.assertGreaterEqual(len(list(root.iter("line"))), 3, f"{view_name} SVG missing >= 3 lines")
            self.assertGreaterEqual(len(list(root.iter("polygon"))), 3, f"{view_name} SVG missing >= 3 arrowheads")
            texts = list(root.iter("text"))
            self.assertLess(len(texts), 28, f"{view_name} SVG exceeds 27 text nodes")
            for text_el in texts:
                content = (text_el.text or "").strip()
                if not content:
                    continue
                fs = float(text_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0, f"{view_name} SVG text below 11px")
                if view_name == "mobile":
                    x = float(text_el.attrib.get("x", "0"))
                    anchor = text_el.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.58)
                    right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"Mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                    )

    def test_base_thesis_grounding_arxiv_citations_and_ten_podcast_reflections(self) -> None:
        text = self.texts[NEW_ESSAY]
        self.assertNotIn("base thesis", text.lower())
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
        self.assertEqual(len(asides), 1)
        aside_text = asides[0]

        for term in REQUIRED_BASE_THESIS_TERMS:
            self.assertIn(term, aside_text, f"{NEW_ESSAY} researcher aside missing '{term}'")
        for cite in REQUIRED_NINE_CITATIONS:
            self.assertIn(cite, aside_text, f"{NEW_ESSAY} researcher aside missing '{cite}'")

        footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', text, re.DOTALL)
        self.assertIsNotNone(footnotes_m)
        footnotes_html = footnotes_m.group(1)
        for url_token in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_token, footnotes_html, f"{NEW_ESSAY} footnotes missing '{url_token}'")

        for arxiv_id in (
            "arXiv:2611.12604",
            "arXiv:2606.03305",
            "arXiv:2611.21832",
            "arXiv:2609.18272",
            "arXiv:2608.00801",
        ):
            self.assertIn(arxiv_id, text, f"{NEW_ESSAY} missing verified citation '{arxiv_id}'")

        for rel_path, vids in PODCAST_MAP.items():
            page_html = self.texts[rel_path]
            for vid in vids:
                self.assertIn(
                    f"https://www.youtube.com/watch?v={vid}",
                    page_html,
                    f"{rel_path} missing podcast reflection link for {vid}",
                )

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        text = self.texts[NEW_ESSAY]
        takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
        self.assertIsNotNone(takeaway_m)
        takeaway = takeaway_m.group(1).strip()

        body = text.split("---\n", 2)[2]
        body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
        body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
        body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)

        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_no_aside, f"{NEW_ESSAY} leaked '{leak}' into everyday body prose")
        self.assertNotIn("—", body_no_aside)
        self.assertNotIn("rather than", body_no_aside.lower())
        self.assertNotIn("instead of", body_no_aside.lower())

        first_p = re.search(r"<p>(.*?)</p>", body_no_aside, flags=re.S)
        self.assertIsNotNone(first_p)
        first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
        self.assertTrue(first_p_plain.startswith(takeaway[:45]))

        ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
        word_counts = []
        for p_html in ps:
            plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", p_html, flags=re.DOTALL)
            plain = re.sub(r"<[^>]+>", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            self.assertLessEqual(len(plain.split()), 70, f"{NEW_ESSAY} paragraph exceeds 70 words: {plain}")
            for sent in re.split(r"(?<=[.!?])\s+", plain):
                words = [w for w in sent.split() if w]
                if len(words) >= 3:
                    word_counts.append(len(words))
                    self.assertLessEqual(len(words), 35, f"{NEW_ESSAY} sentence exceeds 35 words: {sent}")
        self.assertLessEqual(statistics.median(word_counts), 20.0)


if __name__ == "__main__":
    unittest.main()
