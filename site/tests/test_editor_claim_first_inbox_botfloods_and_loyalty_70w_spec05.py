#!/usr/bin/env python3
"""Deterministic verification suite for D-2611:
- Claim-first openings across all cintnet.org blog essays (zero hypothetical scene openings).
- <= 70-word paragraph ceiling, <= 20-word median sentence length, and <= 34-word max sentence length
  across why-your-inbox-is-not-a-security-guard, stopping-bot-floods-without-spying-on-visitors,
  an-assistant-that-works-only-for-you, and how-to-tell-if-an-ai-assistant-works-for-you.
- Verified late-November/December 2026 primary citations (arXiv:2611.19536, arXiv:2611.41785,
  arXiv:2611.37500, arXiv:2611.40820, arXiv:2611.39295, arXiv:2611.37140, arXiv:2602.20214,
  arXiv:2611.38113, AT Protocol Spaces, and IETF RFC 9576).
- Full five-primitive Base Thesis provenance in researcher boxes and Spec 05 light/dark/OS-dark SVG parity.
"""

from __future__ import annotations

import html
from pathlib import Path
import re
import statistics
import unittest

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_ROOT / "content" / "blog"

TARGET_ESSAYS = (
    "why-your-inbox-is-not-a-security-guard.html",
    "stopping-bot-floods-without-spying-on-visitors.html",
    "an-assistant-that-works-only-for-you.html",
    "how-to-tell-if-an-ai-assistant-works-for-you.html",
)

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
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "1:1",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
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
    "MMCT",
)


class EditorClaimFirstInboxBotfloodsAndLoyaltySpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            name: (BLOG_DIR / name).read_text(encoding="utf-8")
            for name in TARGET_ESSAYS
        }

    def test_01_zero_hypothetical_scene_openings_across_blog(self) -> None:
        scene_re = re.compile(
            r"^(?:Imagine\s+walking|Picture\s+|Think\s+of\s+|When\s+a\s+public\s+library|Suppose\s+)"
        )
        offenders: list[str] = []
        for path in sorted(BLOG_DIR.glob("*.html")):
            raw = path.read_text(encoding="utf-8")
            body = re.sub(r"^---.*?---\s*", "", raw, flags=re.S)
            m_p1 = re.search(r"<p[^>]*>(.*?)</p>", body, flags=re.S)
            if m_p1:
                p1 = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m_p1.group(1)))).strip()
                if scene_re.match(p1):
                    offenders.append(f"{path.name}: {p1[:80]}")
        self.assertEqual(offenders, [], f"Found hypothetical scene openings: {offenders}")

        self.assertIn(
            "If an AI assistant can read the inbox where its confirmation code arrives, permission is an illusion.",
            self.texts["why-your-inbox-is-not-a-security-guard.html"],
        )
        self.assertNotIn("<h2>Where this leaves you</h2>", self.texts["why-your-inbox-is-not-a-security-guard.html"])
        self.assertIn(
            "Websites can stop automated bot floods by checking anonymous cryptographic tokens, with zero tracking of visitor identities or IP addresses.",
            self.texts["stopping-bot-floods-without-spying-on-visitors.html"],
        )

    def test_02_paragraph_70w_ceiling_sentence_bounds_and_anti_leak(self) -> None:
        for name, raw in self.texts.items():
            body = re.sub(r"^---.*?---\s*", "", raw, flags=re.S)
            everyday = re.sub(r'<aside\b[^>]*class="for-researchers"[^>]*>.*?</aside>', " ", body, flags=re.S)
            everyday = re.sub(r'<section\b[^>]*class="footnotes"[^>]*>.*?</section>', " ", everyday, flags=re.S)
            everyday = re.sub(r"<(?:style|script|svg|figure)\b[^>]*>.*?</(?:style|script|svg|figure)>", " ", everyday, flags=re.S | re.I)

            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, everyday, f"{name} leaked '{leak}' into everyday prose")
            self.assertNotIn("—", everyday, f"{name} contains em-dash in everyday prose")

            sentences: list[str] = []
            for m in re.finditer(r"<p(?:\s+[^>]*)?>(.*?)</p>", everyday, flags=re.S):
                inner = re.sub(r"<sup\b[^>]*>.*?</sup>", "", m.group(1), flags=re.S)
                para = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inner))).strip()
                if not para:
                    continue
                wc = len(para.split())
                self.assertLessEqual(wc, 70, f"{name} paragraph exceeds 70 words ({wc}w): {para[:90]!r}")
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', para):
                    if len(s.strip().split()) > 3:
                        sentences.append(s.strip())

            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(lengths), 20.0, f"{name} median sentence > 20 words")
            self.assertLessEqual(max(lengths), 34, f"{name} max sentence > 34 words")

    def test_03_verified_citations_base_thesis_and_spec05_selectors(self) -> None:
        expected_cites = {
            "why-your-inbox-is-not-a-security-guard.html": (
                "2611.19536",
                "2611.41785",
                "2611.37500",
                "2611.40820",
            ),
            "stopping-bot-floods-without-spying-on-visitors.html": (
                "rfc9576",
                "rfc9578",
                "2610.38602",
            ),
            "an-assistant-that-works-only-for-you.html": (
                "2611.39295",
                "2611.37140",
                "2611.38113",
                "2602.20214",
                "atproto.com/blog/the-spaces-public-beta-is-now-live",
            ),
            "how-to-tell-if-an-ai-assistant-works-for-you.html": (
                "2602.20214",
                "2611.37140",
            ),
        }
        for name, cites in expected_cites.items():
            raw = self.texts[name]
            for c in cites:
                self.assertIn(c, raw, f"{name} missing expected citation {c!r}")
            aside_m = re.search(r'<aside\b[^>]*class="for-researchers"[^>]*>(.*?)</aside>', raw, flags=re.S)
            self.assertIsNotNone(aside_m, f"{name} missing for-researchers aside")
            aside_html = aside_m.group(1)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term, aside_html, f"{name} researcher aside missing Base Thesis term {term!r}")

        skin_html = self.texts["an-assistant-that-works-only-for-you.html"]
        self.assertIn(':root[data-theme="light"] #ex-skin-not-glass', skin_html)
        self.assertIn(':root:not([data-theme="light"]) #ex-skin-not-glass', skin_html)


if __name__ == "__main__":
    unittest.main()
