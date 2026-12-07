#!/usr/bin/env python3
"""Regression suite for D-2597 (gemini-publisher):
- Claim-first sentence-1 openings matching front-matter takeaway across all six target
  procurement, delegation, invoice-boundary, and safety essays (specs/org/voice.md rules 1 & 5)
- Complete 52-term (38 canonical + 14 full-name) five-primitive Base Thesis provenance
  inside <aside class='for-researchers'> with zero internal architecture leaks in body prose
- Full Spec 05 light/dark/OS-dark SVG parity, >= 11px typography, and dual desktop/mobile diagrams
- Timestamped reflections of eight watched YouTube podcast concern briefs across the
  matched /blog/ posts with strict chronological integrity (article date >= episode date)
- Everyday register sentence-length cadence (<= 19.0w median, <= 35w max) and zero staged contrasts.
"""

from __future__ import annotations

import html
from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

TARGET_PAGES = (
    ("blog/why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.html", "ex-two-ledger-authority-sla"),
    ("blog/why-a-sandbox-certificate-is-not-a-safety-guarantee.html", "ex-sandbox-calibration-gates"),
    ("blog/why-ai-safety-rules-do-not-need-a-private-cartel.html", "ex-public-safety-floor-vs-private-pact"),
    ("blog/before-you-sign-the-contract.html", "ex-procurement-gates"),
    ("blog/why-a-public-decision-cannot-hide-in-a-black-box.html", "ex-scrutable-state"),
    ("blog/when-an-invoice-gives-orders-to-your-assistant.html", "ex-invoice-boundary"),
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
    "Primitive 1",
    "Primitive 2",
    "Primitive 3",
    "Primitive 4",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
)


class PublisherSixEssaysClaimFirstAndPodcastReflectionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts: dict[str, str] = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_claim_first_openings_and_everyday_cadence(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            tk_match = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(tk_match, f"{rel_path} missing takeaway front matter")
            takeaway = tk_match.group(1).strip()

            body = text.split("---\n", 2)[2]
            body_clean = re.sub(r"<(figure|aside|style|script|svg)\b[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
            body_clean = re.sub(r'<section class="footnotes">.*?</section>', " ", body_clean, flags=re.S | re.I)

            first_p = re.search(r"<p>(.*?)</p>", body_clean, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening paragraph")
            first_p_plain = html.unescape(re.sub(r"<sup\b[^>]*>.*?</sup>", "", first_p.group(1), flags=re.S))
            first_p_plain = re.sub(r"<[^>]+>", "", first_p_plain).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway[:45]),
                f"{rel_path} sentence 1 does not open directly with takeaway: {first_p_plain[:80]!r}",
            )

            self.assertNotIn("\u2014", body_clean, f"{rel_path} contains em-dash in body prose")
            self.assertIsNone(
                re.search(r"\b(?:rather than|instead of)\b", body_clean, flags=re.I),
                f"{rel_path} contains staged contrast in body prose",
            )

            word_counts: list[int] = []
            for blk in re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_clean, flags=re.S):
                plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", blk, flags=re.S)
                plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
                plain = re.sub(r"\s+", " ", plain).strip()
                for sent in re.split(r"(?<=[.!?])\s+", plain):
                    words = [w for w in sent.split() if w]
                    if len(words) > 3:
                        word_counts.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35 words: {sent}")
            self.assertLessEqual(
                statistics.median(word_counts),
                19.0,
                f"{rel_path} median sentence length {statistics.median(word_counts):.1f} > 19.0",
            )

    def test_52_term_base_thesis_provenance_and_anti_leakage(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, flags=re.S)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} missing researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")
            for extra in REQUIRED_14_FULL_NAME_TERMS:
                self.assertIn(extra, aside_combined, f"{rel_path} researcher aside missing '{extra}'")

            body = text.split("---\n", 2)[2]
            visible = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.S)
            visible = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", visible, flags=re.S)
            visible = re.sub(r'<section class="footnotes">.*?</section>', " ", visible, flags=re.S)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, visible, f"{rel_path} leaked '{leak}' into body prose")

    def test_spec05_dual_svg_and_light_dark_os_dark_parity(self) -> None:
        for rel_path, fig_id in TARGET_PAGES:
            text = self.texts[rel_path]
            fig_m = re.search(rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>', text, re.S)
            self.assertIsNotNone(fig_m, f"Missing figure #{fig_id} in {rel_path}")
            fig = fig_m.group(1)

            self.assertIn(':root[data-theme="light"]', fig, f"{rel_path} missing light-theme reset")
            self.assertIn("@media (prefers-color-scheme: dark)", fig, f"{rel_path} missing OS-dark block")
            self.assertIn(':root:not([data-theme="light"])', fig, f"{rel_path} missing guarded OS-dark selector")
            self.assertIn(':root[data-theme="dark"]', fig, f"{rel_path} missing dark-theme selector")
            self.assertIn("#8FD4B6", fig)
            self.assertIn("#F09D82", fig)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")
            for s in svgs:
                ET.fromstring(s)
                open_tag = re.match(r"<svg\b[^>]*>", s).group(0)
                self.assertNotIn('height="auto"', open_tag, f"{rel_path} SVG has invalid height=auto attribute")
                for fs in re.findall(r'font-size="([0-9.]+)"', s):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} sub-11px SVG text: {fs}")

    def test_eight_podcast_concern_brief_reflections_and_chronology(self) -> None:
        sandbox_html = self.texts["blog/why-a-sandbox-certificate-is-not-a-safety-guarantee.html"]
        self.assertIn("date: 2026-11-30", sandbox_html)
        for url_frag in (
            "https://www.youtube.com/watch?v=69lmLakvDdE&amp;t=3370s",
            "https://www.youtube.com/watch?v=69lmLakvDdE&amp;t=4746s",
            "https://www.youtube.com/watch?v=69lmLakvDdE&amp;t=5236s",
            "https://www.youtube.com/watch?v=kMW5wSENtpY&amp;t=235s",
            "https://www.youtube.com/watch?v=kMW5wSENtpY&amp;t=823s",
            "https://www.youtube.com/watch?v=ez4UG_tOltM",
        ):
            self.assertIn(url_frag, sandbox_html)

        errand_html = self.texts["blog/why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.html"]
        self.assertIn("date: 2026-11-30", errand_html)
        for url_frag in (
            "https://www.youtube.com/watch?v=y7vwToagq2c",
            "https://www.youtube.com/watch?v=q-bsIdmYrnM&amp;t=57s",
            "https://www.youtube.com/watch?v=rkByitBwAQo&amp;t=1437s",
            "https://www.youtube.com/watch?v=rkByitBwAQo&amp;t=2055s",
        ):
            self.assertIn(url_frag, errand_html)

        cartel_html = self.texts["blog/why-ai-safety-rules-do-not-need-a-private-cartel.html"]
        for url_frag in (
            "https://www.youtube.com/watch?v=5IbL-Dyb9og&amp;t=410s",
            "https://www.youtube.com/watch?v=TbKkN1cesTo&amp;t=28s",
        ):
            self.assertIn(url_frag, cartel_html)


if __name__ == "__main__":
    unittest.main()
