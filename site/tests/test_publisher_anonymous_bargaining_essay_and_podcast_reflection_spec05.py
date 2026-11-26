#!/usr/bin/env python3
"""Deterministic regression suite for the claim-first anonymous bargaining essay
('Why your assistant should bargain without your name tag', D-2430):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-anonymous-bargaining-shield) with dark-mode
  #8FD4B6/#F09D82 CSS variables, >= 11px typography, < 28 text nodes per SVG, <= 310px mobile bounds,
  and >= 3 directional <line> and <polygon> connectors in both views
- Five verified arXiv primary sources (2509.21712, 2610.27548, 2610.39139, 2610.38292, 2602.01304)
  and Stanford CS312 Lecture 3 (wdjnAOrS7f8) podcast handoff reflection on cartel essay
- Claim-first everyday prose invariants (<= 20-word median, <= 35-word max, zero em-dashes,
  zero leaked internal labels) and full 62-term + 9-citation + 8-URL five-primitive researcher grounding.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
IMG_DIR = SITE_DIR / "assets" / "img"

TARGET_PAGES: tuple[tuple[str, str], ...] = (
    ("blog/why-your-assistant-should-bargain-without-your-name-tag.html", "ex-anonymous-bargaining-shield"),
    ("blog/why-ai-safety-rules-do-not-need-a-private-cartel.html", "ex-public-safety-floor-vs-private-pact"),
)

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
    "multimodal egocentric",
    "perceptual sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "9334",
    "optical data diode",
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
    "Fu",
    "Xu",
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
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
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
    "Clark &amp; Chalmers, 1998",
    "Thompson, 1984",
    "Conant &amp; Ashby, 1970",
    "Dennis &amp; Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)

REQUIRED_EIGHT_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
)


class PublisherAnonymousBargainingEssayAndPodcastReflectionSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in TARGET_PAGES
        }

    def test_artwork_primary_sources_and_podcast_reflection(self) -> None:
        img_path = IMG_DIR / "post-why-your-assistant-should-bargain-without-your-name-tag.jpg"
        self.assertTrue(img_path.is_file(), "Missing Spec 05 watercolor vignette JPEG")
        size = img_path.stat().st_size
        self.assertGreater(size, 15_000, "Vignette JPEG unexpectedly small")
        self.assertLess(size, 300_000, f"Vignette JPEG exceeds 300 KB ({size} bytes)")

        bargain_html = self.texts["blog/why-your-assistant-should-bargain-without-your-name-tag.html"]
        for expected in (
            "date: 2026-11-02",
            "arXiv:2509.21712",
            "arXiv:2610.27548",
            "arXiv:2610.39139",
            "arXiv:2610.38292",
            "arXiv:2602.01304",
            "1,650",
            "169",
            "286",
            "17 percentage points",
            "-0.387",
            "-0.416",
            "/labs/shared-horizon/",
        ):
            self.assertIn(expected, bargain_html, f"Bargaining essay missing {expected!r}")

        cartel_html = self.texts["blog/why-ai-safety-rules-do-not-need-a-private-cartel.html"]
        self.assertIn("https://www.youtube.com/watch?v=wdjnAOrS7f8", cartel_html)
        self.assertIn("/blog/why-your-assistant-should-bargain-without-your-name-tag/", cartel_html)

    def test_dual_spec05_svg_explainers_dark_mode_and_mobile_bounds(self) -> None:
        for rel_path, fig_id in TARGET_PAGES:
            html = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                html,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig = fig_m.group(1)

            for token in (
                "@media (prefers-color-scheme: dark)",
                f':root:not([data-theme="light"]) #{fig_id}',
                f':root[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
                "background: transparent",
                'class="diagram-desktop"',
                'class="diagram-mobile"',
            ):
                self.assertIn(token, fig, f"{rel_path} #{fig_id} missing {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} expected desktop and mobile SVG pair")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                root = ET.fromstring(svg_str)
                lines = list(root.iter("line"))
                polys = list(root.iter("polygon"))
                texts = list(root.iter("text"))
                self.assertGreaterEqual(len(lines), 3, f"{rel_path} {view_name} SVG needs >= 3 <line>")
                self.assertGreaterEqual(len(polys), 3, f"{rel_path} {view_name} SVG needs >= 3 <polygon>")
                self.assertLess(len(texts), 28, f"{rel_path} {view_name} SVG exceeds 28 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} {view_name} font-size {fs} < 11px")

                if view_name == "mobile":
                    for text_el in texts:
                        content = (text_el.text or "").strip()
                        if not content:
                            continue
                        x = float(text_el.attrib.get("x", "0"))
                        fs = float(text_el.attrib.get("font-size", "11"))
                        right_edge = x + len(content) * (fs * 0.58)
                        self.assertLessEqual(
                            right_edge,
                            310.0,
                            f"{rel_path} mobile text {content!r} overflows 310px ({right_edge:.1f})",
                        )

    def test_deduplicated_researcher_asides_and_base_thesis_grounding(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            html = self.texts[rel_path]
            self.assertNotIn("base thesis", html.lower(), f"{rel_path} leaked 'Base Thesis'")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                html,
                flags=re.S,
            )
            self.assertEqual(len(asides), 1, f"{rel_path} expected 1 researcher aside")
            paras = [
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                for p in re.findall(r"<p\b[^>]*>(.*?)</p>", asides[0], flags=re.S)
            ]
            self.assertEqual(len(paras), len(set(paras)), f"{rel_path} duplicate researcher paragraph")

            combined = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), combined.lower(), f"{rel_path} missing {term!r}")
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(cite, combined, f"{rel_path} missing {cite!r}")

            footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', html, flags=re.S)
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing footnotes")
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(url_token, footnotes_m.group(1), f"{rel_path} footnotes missing {url_token!r}")

    def test_claim_first_voice_and_sentence_invariants(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            html = self.texts[rel_path]
            _, fm, body = html.split("---", 2)
            tk_m = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(tk_m, f"{rel_path} missing takeaway")
            takeaway = tk_m.group(1).strip()

            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()

            self.assertIn(takeaway[:80], plain, f"{rel_path} must open with takeaway")
            self.assertNotIn("—", plain, f"{rel_path} contains em-dash")
            self.assertNotIn("rather than", plain.lower(), f"{rel_path} contains 'rather than'")
            self.assertNotIn("instead of", plain.lower(), f"{rel_path} contains 'instead of'")
            for forbidden in (
                "Base Thesis",
                "Markov blanket",
                "Exocortex",
                "Private Autobiographical Ledger",
                "Public Attestation",
                "Wide Network Ledger",
                "SCITT",
                "IEC 61508",
            ):
                self.assertIsNone(re.search(rf"\b{re.escape(forbidden)}\b", plain, flags=re.I))

            blocks = re.findall(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", public_body, flags=re.S)
            lengths = []
            for blk in blocks:
                blk_clean = re.sub(r"<sup>.*?</sup>", "", blk, flags=re.S)
                blk_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", blk_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", blk_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35w ({len(words)}): {sent}")
            self.assertLessEqual(statistics.median(lengths), 20.0, f"{rel_path} median > 20w")


if __name__ == "__main__":
    unittest.main()
