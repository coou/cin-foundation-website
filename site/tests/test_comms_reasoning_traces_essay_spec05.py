#!/usr/bin/env python3
"""Deterministic regression suite for the illustrated audience essay on
chain-of-thought faithfulness vs. counterfactual and boundary verification
(D-2356 / SC-20261105-0090):
- site/content/blog/why-showing-its-work-does-not-make-an-ai-honest.html
- site/assets/img/post-why-showing-its-work-does-not-make-an-ai-honest.jpg
"""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_DIR / "content" / "blog" / "why-showing-its-work-does-not-make-an-ai-honest.html"
ART_PATH = SITE_DIR / "assets" / "img" / "post-why-showing-its-work-does-not-make-an-ai-honest.jpg"
FIG_ID = "ex-scratchpad-vs-counterfactual"

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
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
    "transduction realism",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu & Xu",
    "Kevin Fu",
    "Wenyuan Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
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
    "Public Attestation & Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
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

REQUIRED_NINE_CITATIONS: tuple[str, ...] = (
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark & Chalmers, 1998",
    "Thompson, 1984",
    "Conant & Ashby, 1970",
    "Dennis & Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)

CANONICAL_NINE_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/c2pa_specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
    "10.1017/cbo9780511807763",
)


class CommsReasoningTracesEssaySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = ESSAY_PATH.read_text(encoding="utf-8")

    def test_primary_citations_cinevals_link_and_art_budget(self) -> None:
        for expected in (
            "https://arxiv.org/abs/2305.04388",
            "https://arxiv.org/abs/2505.05410",
            "https://arxiv.org/abs/2610.12361",
            "https://arxiv.org/abs/2610.00568",
            "https://arxiv.org/abs/2606.11998",
            "https://github.com/cintnet/cin-evals",
            'image: post-why-showing-its-work-does-not-make-an-ai-honest.jpg',
        ):
            self.assertIn(expected, self.raw, f"Essay missing {expected!r}")

        self.assertTrue(ART_PATH.is_file(), f"Missing vignette {ART_PATH}")
        size_bytes = ART_PATH.stat().st_size
        self.assertGreater(size_bytes, 10_000, "Vignette unexpectedly tiny")
        self.assertLess(size_bytes, 300_000, f"Vignette exceeds 300 KB budget: {size_bytes}")

    def test_spec05_dual_breakpoint_dark_mode_and_svg_bounds(self) -> None:
        fig_m = re.search(
            rf'<figure\b[^>]*id=["\']{re.escape(FIG_ID)}["\'][^>]*>(.*?)</figure>',
            self.raw,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, f"Missing figure #{FIG_ID}")
        fig_html = fig_m.group(1)

        for token in (
            "background: transparent",
            "#8FD4B6",
            "#F09D82",
            "@media (prefers-color-scheme: dark)",
            f':root[data-theme="dark"] #{FIG_ID}',
            "@media (max-width: 640px)",
            "@media (max-width: 600px)",
        ):
            self.assertIn(token, fig_html, f"Figure #{FIG_ID} missing {token!r}")

        for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
            svg_m = re.search(
                rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                fig_html,
                flags=re.S,
            )
            self.assertIsNotNone(svg_m, f"Figure #{FIG_ID} missing {view_cls}")
            svg_str = svg_m.group(0)
            root = ET.fromstring(svg_str)
            text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
            self.assertLess(len(text_nodes), 28, f"{view_name} SVG has >= 28 text nodes")
            self.assertGreaterEqual(len(re.findall(r"<line\b", svg_str)), 3)
            self.assertGreaterEqual(len(re.findall(r"<polygon\b", svg_str)), 3)
            for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                self.assertGreaterEqual(float(fs), 11.0)

    def test_63_term_base_thesis_and_everyday_voice_invariants(self) -> None:
        self.assertNotIn("base thesis", self.raw.lower(), "Leaked Base Thesis label")
        asides = re.findall(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
            self.raw,
            flags=re.S,
        )
        self.assertTrue(asides, "Missing researcher aside")
        aside_plain = html.unescape("\n".join(asides))

        for term in REQUIRED_BASE_THESIS_TERMS:
            self.assertIn(term.lower(), aside_plain.lower(), f"Aside missing {term!r}")
        for cite in REQUIRED_NINE_CITATIONS:
            self.assertIn(cite, aside_plain, f"Aside missing citation {cite!r}")

        footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', self.raw, flags=re.S)
        self.assertIsNotNone(footnotes_m, "Missing footnotes section")
        fn_lower = footnotes_m.group(1).lower()
        for url_token in CANONICAL_NINE_SOURCE_URLS:
            self.assertIn(url_token, fn_lower, f"Footnotes missing {url_token!r}")

        _, _, body = self.raw.split("---", 2)
        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
        self.assertNotIn("—", plain, "Em-dash found in public prose")

        paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
        lengths = []
        for p in paragraphs:
            p_clean = html.unescape(
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)))
            ).strip()
            p_words = [w for w in p_clean.split() if w]
            self.assertLessEqual(len(p_words), 70, f"Paragraph exceeds 70 words ({len(p_words)}): {p_clean}")
            for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence > 35 words ({len(words)}): {sent}")
        self.assertLessEqual(statistics.median(lengths), 20.0, f"Median > 20 words: {statistics.median(lengths)}")


if __name__ == "__main__":
    unittest.main()
