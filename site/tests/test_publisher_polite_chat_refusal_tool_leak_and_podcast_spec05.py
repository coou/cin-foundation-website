#!/usr/bin/env python3
"""Deterministic regression suite for the polite chat-refusal tool-leak essay and Nov 27 podcast reflections
('Why a polite no in chat does not stop an AI assistant's tools', D-2492):
- Custom < 300 KB 1280x720 Spec 05 pastel watercolor vignette JPEG with #FAF3EA cream margins
- Dual desktop/mobile Spec 05 SVG explainer (#ex-chat-refusal-tool-airlock) with dark-mode
  #8FD4B6/#F09D82 CSS variables, >= 11px typography, < 28 text nodes per SVG, mobile right-edge
  <= 310px, and >= 4 directional <line> and >= 2 <polygon> connectors in both views
- Six verified <= 2026-10 arXiv primary sources + US NTIA open-weights report, reciprocal inbound links,
  and two timestamped Nov 27 podcast reflections (TbKkN1cesTo and aDHf1r6ZZRA) in the cartel essay
- Claim-first everyday prose invariants (<= 20-word median, <= 35-word max, zero em-dashes,
  zero negative parallelisms, zero leaked internal architecture labels) and full 62-term +
  9-citation + 8-URL five-primitive researcher grounding.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
ESSAY_PATH = SITE_DIR / "content" / "blog" / "why-a-polite-no-in-chat-does-not-stop-the-tools.html"
MELTDOWN_PATH = SITE_DIR / "content" / "blog" / "when-an-ordinary-glitch-triggers-an-ai-meltdown.html"
CARTEL_PATH = SITE_DIR / "content" / "blog" / "why-ai-safety-rules-do-not-need-a-private-cartel.html"
IMG_PATH = SITE_DIR / "assets" / "img" / "post-why-a-polite-no-in-chat-does-not-stop-the-tools.jpg"

REQUIRED_ARXIV_IDS: tuple[str, ...] = (
    "arXiv:2610.28982",
    "arXiv:2610.03938",
    "arXiv:2610.13651",
    "arXiv:2609.33658",
    "arXiv:2610.01349",
    "arXiv:2609.02690",
)

REQUIRED_FIVE_PRIMITIVE_TERMS: tuple[str, ...] = (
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

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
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
    "C2PA",
    "PUF",
)


class PublisherPoliteChatRefusalToolLeakSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = ESSAY_PATH.read_text(encoding="utf-8")
        cls.cartel_html = CARTEL_PATH.read_text(encoding="utf-8")

    def test_artwork_primary_sources_podcast_reflections_and_reciprocal_links(self) -> None:
        self.assertTrue(IMG_PATH.is_file(), f"Missing vignette JPEG: {IMG_PATH}")
        size_bytes = IMG_PATH.stat().st_size
        self.assertGreater(size_bytes, 15_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")
        raw = IMG_PATH.read_bytes()
        self.assertEqual(raw[:2], b"\xff\xd8", "Image must be valid JPEG SOI")
        self.assertEqual(raw[-2:], b"\xff\xd9", "Image must end with JPEG EOI")

        for aid in REQUIRED_ARXIV_IDS:
            self.assertIn(aid, self.html, f"Missing primary arXiv source {aid}")
        self.assertIn("ntia.gov/issues/artificial-intelligence/open-model-weights-report", self.html)

        slug_href = "/blog/why-a-polite-no-in-chat-does-not-stop-the-tools/"
        self.assertIn(slug_href, MELTDOWN_PATH.read_text(encoding="utf-8"))
        self.assertIn(slug_href, self.cartel_html)
        self.assertIn('<div class="cta-row">', self.html)
        self.assertNotIn("Moreover", self.html)

        for pod_token in (
            "youtube.com/watch?v=aDHf1r6ZZRA&amp;t=2889s",
            "youtube.com/watch?v=aDHf1r6ZZRA&amp;t=2859s",
            "youtube.com/watch?v=aDHf1r6ZZRA&amp;t=558s",
            "youtube.com/watch?v=TbKkN1cesTo&amp;t=28s",
            "youtube.com/watch?v=TbKkN1cesTo&amp;t=1874s",
            "youtube.com/watch?v=TbKkN1cesTo&amp;t=1964s",
            "youtube.com/watch?v=TbKkN1cesTo&amp;t=1066s",
            "youtube.com/watch?v=bZCbIoeY1fQ&amp;t=2438s",
            "youtube.com/watch?v=kJu2JpRW_7o&amp;t=29s",
            "youtube.com/watch?v=kJu2JpRW_7o&amp;t=292s",
            "youtube.com/watch?v=kJu2JpRW_7o&amp;t=350s",
        ):
            self.assertIn(pod_token, self.cartel_html, f"Missing podcast timestamp link {pod_token}")

    def test_spec05_dual_svg_dark_mode_and_mobile_bounds(self) -> None:
        fig_m = re.search(
            r'<figure\b[^>]*\bid="ex-chat-refusal-tool-airlock"[^>]*>(.*?)</figure>',
            self.html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m, "Missing #ex-chat-refusal-tool-airlock figure")
        fig = fig_m.group(1)

        self.assertIn(':root[data-theme="dark"] #ex-chat-refusal-tool-airlock', fig)
        self.assertIn("@media (prefers-color-scheme: dark)", fig)
        self.assertIn(':root:not([data-theme="light"]) #ex-chat-refusal-tool-airlock', fig)
        self.assertIn("#8FD4B6", fig)
        self.assertIn("#F09D82", fig)
        self.assertIn("background: transparent", fig)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
        self.assertEqual(len(svgs), 2, "Must provide desktop and mobile SVG diagrams")

        for idx, svg_raw in enumerate(svgs):
            root = ET.fromstring(svg_raw)
            lines = list(root.iter("line"))
            polys = list(root.iter("polygon"))
            self.assertGreaterEqual(len(lines), 4, f"SVG[{idx}] needs >= 4 connector lines")
            self.assertGreaterEqual(len(polys), 2, f"SVG[{idx}] needs >= 2 arrowheads")
            texts = list(root.iter("text"))
            self.assertLess(len(texts), 28, f"SVG[{idx}] exceeds 27 text elements")
            for t_el in texts:
                txt = (t_el.text or "").strip()
                if not txt:
                    continue
                fs = float(t_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0, f"SVG[{idx}] text '{txt}' below 11px")
                if idx == 1:
                    x = float(t_el.attrib.get("x", "0"))
                    anchor = t_el.attrib.get("text-anchor", "start")
                    est_w = len(txt) * (fs * 0.58)
                    right = x + (est_w / 2.0) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(right, 310.0, f"Mobile SVG text '{txt}' overflows 310px ({right:.1f})")

    def test_five_primitive_researcher_grounding_and_zero_body_leaks(self) -> None:
        self.assertNotIn("base thesis", self.html.lower(), "HTML leaked internal 'Base Thesis' label")
        asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', self.html, flags=re.S)
        self.assertEqual(len(asides), 1, "Must contain exactly one deduplicated researcher aside")
        aside = asides[0]
        for term in REQUIRED_FIVE_PRIMITIVE_TERMS:
            self.assertIn(term, aside, f"Researcher aside missing five-primitive term '{term}'")
        for cit in REQUIRED_NINE_CITATIONS:
            self.assertIn(cit, aside, f"Researcher aside missing classic citation '{cit}'")
        for url_sub in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url_sub, self.html, f"Essay missing canonical source URL '{url_sub}'")

        body = self.html.split("---\n", 2)[2]
        body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
        body_clean = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_clean, flags=re.S)
        body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S)
        for leak in FORBIDDEN_BODY_LEAKS:
            self.assertNotIn(leak, body_clean, f"Everyday body leaked internal term '{leak}'")

    def test_claim_first_voice_and_humanizer_sentence_bounds(self) -> None:
        takeaway_m = re.search(r"^takeaway:\s*(.+)$", self.html, flags=re.M)
        self.assertIsNotNone(takeaway_m)
        takeaway = takeaway_m.group(1).strip()

        body = self.html.split("---\n", 2)[2]
        body_clean = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
        body_clean = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_clean, flags=re.S)
        body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S)

        self.assertNotIn("\u2014", body_clean)
        self.assertNotIn("rather than", body_clean.lower())
        self.assertNotIn("instead of", body_clean.lower())

        first_p = re.search(r"<p>(.*?)</p>", body_clean, flags=re.S)
        self.assertIsNotNone(first_p)
        first_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
        self.assertTrue(first_plain.startswith(takeaway[:45]))

        blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S)
        lengths: list[int] = []
        for blk in blocks:
            plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", blk, flags=re.S)
            plain = re.sub(r"<[^>]+>", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            for sent in re.split(r"(?<=[.!?])\s+", plain):
                words = [w for w in sent.split() if w]
                if len(words) >= 3:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35, f"Sentence > 35 words ({len(words)}): {sent}")
        self.assertLessEqual(statistics.median(lengths), 20.0, f"Median > 20.0w: {statistics.median(lengths)}")


if __name__ == "__main__":
    unittest.main()
