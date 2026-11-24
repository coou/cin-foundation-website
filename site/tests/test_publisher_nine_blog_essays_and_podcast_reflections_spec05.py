#!/usr/bin/env python3
"""Regression suite for Spec 05 diagram geometry, dark-mode contrast, claim-first openings,
zero negative contrasts, five-primitive Base Thesis grounding (57 primitive terms, 14 full-name
terms, and 9 canonical citations), and four timestamped podcast concern reflections across nine
blog essays (D-2214)."""
from __future__ import annotations

import re
import statistics
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = SITE_DIR / "content"

ESSAY_PAGES = (
    ("blog/how-to-tell-if-an-ai-assistant-works-for-you.html", "ex-loyalty-test"),
    ("blog/why-many-small-assistants-beat-one-giant-mind.html", "ex-small-assistants"),
    ("blog/open-problems-we-would-love-help-with.html", "ex-open-problems-map"),
    ("blog/no-one-should-command-a-swarm.html", "ex-swarm-locks"),
    ("blog/when-every-assistant-agrees.html", "ex-deliberation-diversity"),
    ("blog/teaching-an-assistant-step-by-step.html", "ex-step-dpo"),
    ("blog/testing-an-assistant-on-unfamiliar-roads.html", "ex-clean-room-testing"),
    ("blog/why-civic-deliberation-needs-an-argument-map.html", "ex-argument-map"),
    ("blog/why-code-still-needs-a-mentor.html", "ex-mentorship-budget"),
)

REQUIRED_PRIMITIVE_TERMS = (
    "egocentric",
    "sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "data diode",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "transduction realism",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "C2PA",
    "Merkle",
    "Tulving",
    "episodic memory vault",
    "Extended Mind",
    "monogamous",
    "1:1",
    "personal cognitive model",
    "exocortex",
    "Bach",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Good Regulator",
    "do(x)",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "3f + 1",
    "Byzantine",
    "polycentric",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "mutual credit",
    "Meidner",
    "frontier-lab overlays",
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

REQUIRED_CITATIONS = (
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


class PublisherNineBlogEssaysAndPodcastReflectionsSpec05Tests(unittest.TestCase):
    def test_nine_essays_claim_first_openings_and_zero_negative_contrasts(self) -> None:
        for rel_path, _ in ESSAY_PAGES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            _, fm, body = raw.split("---", 2)
            m_takeaway = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(m_takeaway, f"{rel_path} missing takeaway front-matter")
            takeaway = m_takeaway.group(1).strip()

            m_first_p = re.search(r"<p[^>]*>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(m_first_p, f"{rel_path} missing opening <p>")
            first_p = re.sub(r"<[^>]+>", "", m_first_p.group(1)).strip()
            self.assertTrue(
                first_p.startswith(takeaway),
                f"{rel_path} opening paragraph must begin with exact takeaway claim",
            )

            everyday = re.sub(
                r'<aside class="for-researchers">.*?</aside>', "", body, flags=re.S
            )
            everyday = re.sub(
                r'<section class="footnotes">.*?</section>', "", everyday, flags=re.S
            )
            everyday = re.sub(
                r'<figure class="explainer"[^>]*>.*?</figure>', "", everyday, flags=re.S
            )
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(
                    leak,
                    everyday,
                    f"{rel_path} leaks internal term {leak!r} into everyday prose",
                )
            self.assertNotIn(
                "rather than",
                everyday.lower(),
                f"{rel_path} everyday prose contains 'rather than'",
            )
            self.assertNotIn(
                "instead of",
                everyday.lower(),
                f"{rel_path} everyday prose contains 'instead of'",
            )
            self.assertIsNone(
                re.search(r"(?:^|[.!?]\s+)Instead,", everyday),
                f"{rel_path} everyday prose contains sentence-initial 'Instead,'",
            )

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", everyday, flags=re.S)
            sentences = []
            for p in ps:
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(counts),
                20.0,
                f"{rel_path} median sentence length > 20 words",
            )
            self.assertLessEqual(
                max(counts),
                35,
                f"{rel_path} max sentence length > 35 words",
            )

    def test_all_nine_explainers_satisfy_spec05_unboxed_dark_mode_and_mobile_bounds(self) -> None:
        for rel_path, fig_id in ESSAY_PAGES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            m_fig = re.search(
                rf'<figure class="explainer" id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(m_fig, f"{rel_path} missing figure#{fig_id}")
            fig = m_fig.group(1)

            self.assertIn("background: transparent", fig, rel_path)
            self.assertIn("prefers-color-scheme: dark", fig, rel_path)
            self.assertIn(f':root[data-theme="dark"] #{fig_id}', fig, rel_path)
            self.assertIn("#8FD4B6", fig, rel_path)
            self.assertIn("#F09D82", fig, rel_path)

            m_mobile = re.search(
                r'<svg class="diagram-mobile"[^>]*>(.*?)</svg>', fig, flags=re.S
            )
            self.assertIsNotNone(m_mobile, f"{rel_path} missing .diagram-mobile SVG")
            mobile_svg_full = m_mobile.group(0)
            mobile_svg = m_mobile.group(1)
            mobile_root = ET.fromstring(mobile_svg_full)
            self.assertEqual(mobile_root.attrib.get("role"), "img", rel_path)

            for m_rect in re.finditer(r"<rect\b([^>]*)/?>", mobile_svg):
                attrs = m_rect.group(1)
                mx = re.search(r'\bx="([0-9.]+)"', attrs)
                mw = re.search(r'\bwidth="([0-9.]+)"', attrs)
                if mx and mw:
                    right_edge = float(mx.group(1)) + float(mw.group(1))
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"{rel_path} mobile rect right edge {right_edge} > 310",
                    )

            for fs in re.findall(r'font-size="([0-9.]+)"', fig):
                self.assertGreaterEqual(
                    float(fs), 11.0, f"{rel_path} has SVG font-size {fs} < 11px"
                )

            self.assertGreaterEqual(
                len(re.findall(r"<line\b", mobile_svg)),
                3,
                f"{rel_path} mobile diagram needs >= 3 directional connector lines",
            )
            self.assertGreaterEqual(
                len(re.findall(r"<polygon\b", mobile_svg)),
                3,
                f"{rel_path} mobile diagram needs >= 3 directional arrowheads",
            )

    def test_all_nine_pages_anchor_five_primitives_canonical_sources_and_four_podcast_reflections(self) -> None:
        for rel_path, _ in ESSAY_PAGES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            asides = re.findall(
                r'<aside class="for-researchers">(.*?)</aside>', raw, flags=re.S
            )
            self.assertTrue(asides, f"{rel_path} missing researcher aside")
            aside = "\n".join(asides)
            for term in REQUIRED_PRIMITIVE_TERMS:
                self.assertIn(
                    term,
                    aside,
                    f"{rel_path} researcher aside missing primitive term {term!r}",
                )
            for full_name in REQUIRED_14_FULL_NAME_TERMS:
                self.assertIn(
                    full_name,
                    aside,
                    f"{rel_path} researcher aside missing full-name term {full_name!r}",
                )
            for cite in REQUIRED_CITATIONS:
                self.assertIn(
                    cite,
                    aside,
                    f"{rel_path} researcher aside missing citation {cite!r}",
                )

        loyalty_raw = (CONTENT_DIR / "blog/how-to-tell-if-an-ai-assistant-works-for-you.html").read_text(encoding="utf-8")
        self.assertIn("https://www.youtube.com/watch?v=AxQE_ash8b8&amp;t=86s", loyalty_raw)
        self.assertIn("https://www.youtube.com/watch?v=AxQE_ash8b8&amp;t=1083s", loyalty_raw)

        small_raw = (CONTENT_DIR / "blog/why-many-small-assistants-beat-one-giant-mind.html").read_text(encoding="utf-8")
        self.assertIn("https://www.youtube.com/watch?v=I0Fasi1-teQ&amp;t=316s", small_raw)
        self.assertIn("https://www.youtube.com/watch?v=6RYD6yZVcUY&amp;t=751s", small_raw)

        open_raw = (CONTENT_DIR / "blog/open-problems-we-would-love-help-with.html").read_text(encoding="utf-8")
        self.assertIn("https://www.youtube.com/watch?v=xjX3jESpZqs&amp;t=88s", open_raw)
        self.assertIn("https://www.youtube.com/watch?v=I0Fasi1-teQ&amp;t=375s", open_raw)


if __name__ == "__main__":
    unittest.main()
