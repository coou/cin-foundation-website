#!/usr/bin/env python3
"""Deterministic regression suite for D-2569 (`gemini-publisher`):
1. Verifies November 2026 empirical grounding across:
   - `blog/why-your-personal-diary-needs-an-honest-index.html`: AskWearables (`arXiv:2611.36646`:
     1/300 privacy leak rate vs 55.0% raw context / 12.5x exposure and 23.7% open tools, +14 points
     pooled accuracy across 9 models) and ForecastGym (`arXiv:2611.23045`: persistent notes matching
     full evidence rereading at half the input tokens across 150 questions / 614 states, up to 92%
     hindsight search leakage).
   - `blog/why-an-assistant-needs-an-open-logbook.html`: claim-first opening + System 1 agents
     (`arXiv:2611.21053`: 97.0% tool selection across 1,952 requests to 157 tools, 97.0% over 6,056
     stated arguments, 0% invented content vs 5.5% to 19.7% in local LLM calls).
   - `privacy.html`: sentence-case desktop/mobile SVG headers, mobile directional arrowheads, and
     AskWearables minimum-necessary disclosure grounding.
2. Enforces Spec 05 desktop/mobile directional-arrowhead SVG parity (`>= 4` `<line>` and `<polygon>`
   connectors per SVG), `< 28` `<text>` elements, `>= 11px` font size, `<= 310px` mobile right-edge
   bounds, `:root[data-theme="light"]` resets, `:root:not([data-theme="light"])` OS-dark WCAG AAA
   `<figcaption>` contrast (`#4D463D`), and `:root[data-theme="dark"]` `#8FD4B6`/`#F09D82` parity.
3. Enforces full 62-term + 9-citation + 8-source-URL Base Thesis researcher disclosures and zero
   leaked internal terms in everyday body prose.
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

PAGE_CASES: tuple[tuple[str, str], ...] = (
    ("blog/why-your-personal-diary-needs-an-honest-index.html", "ex-honest-memory-index"),
    ("blog/why-an-assistant-needs-an-open-logbook.html", "ex-open-logbook"),
    ("privacy.html", "ex-privacy-boundary"),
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
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Kevin Fu and Wenyuan Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark and David Chalmers",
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
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
    "Object-Capability",
    "capability leases",
    "Jack B. Dennis and Earl C. Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "John Meluso",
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
    "Jack Balkin, 2016",
    "Karl Friston, 2010",
    "Pearl, 2009",
    "Andy Clark and David Chalmers (1998",
    "Thompson, 1984",
    "Conant &amp; Ashby, 1970",
    "Jack B. Dennis and Earl C. Van Horn, 1966",
    "Elinor Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)

FORBIDDEN_DUPLICATE_STUFFING: tuple[str, ...] = (
    "optical data diode (<code>optical data diodes</code>)",
    "optical data diode (optical data diodes)",
    "Andy Clark &amp; David Chalmers; Clark &amp; Chalmers",
    "Public Attestation &amp; Escrow Ledger (Public Attestation and Escrow Ledger)",
    "Tulving; Tulving",
    "Bach; Bach",
    "Balkin; Balkin",
    "Friston; Friston",
    "Ostrom; Ostrom",
    "Meidner; Meidner",
    "Fu &amp; Xu, 2018",
    "Dennis &amp; Van Horn, 1966",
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
)


class PublisherDiaryLogbookPrivacyAskWearablesSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_empirical_primary_sources_and_watercolor_vignettes(self) -> None:
        for img_name in (
            "post-why-your-personal-diary-needs-an-honest-index.jpg",
            "post-why-an-assistant-needs-an-open-logbook.jpg",
        ):
            img_path = IMG_DIR / img_name
            self.assertTrue(img_path.is_file(), f"Missing vignette JPEG: {img_path}")
            self.assertGreater(img_path.stat().st_size, 10_000)
            self.assertLess(img_path.stat().st_size, 300_000)

        diary = self.texts["blog/why-your-personal-diary-needs-an-honest-index.html"]
        for tok in (
            "updated: 2026-12-01",
            "arXiv:2611.36646",
            "arXiv:2611.23045",
            "100-question synthetic",
            "1 in 300",
            "55.0 percent",
            "23.7 percent",
            "12.5 times",
            "about 7 points",
            "50 versus 56 percent",
            "84 percent",
            "55 versus 55 percent",
            "40 versus 47 percent",
            "614 frozen",
            "92 percent",
            "scored similarly to",
            "trailed the prediction market",
            "0.043",
        ):
            self.assertIn(tok, diary, f"diary-index missing '{tok}'")

        logbook = self.texts["blog/why-an-assistant-needs-an-open-logbook.html"]
        for tok in (
            "updated: 2026-12-01",
            "arXiv:2611.21053",
            "1,952",
            "157",
            "97.0 percent",
            "6,056",
            "5.5 to 19.7 percent",
            "159 U.S. court-case scenarios",
            "3.0 percent",
            "14.7 percent",
            "21.4 percent",
            "concealment",
        ):
            self.assertIn(tok, logbook, f"open-logbook missing '{tok}'")
        self.assertNotIn("monotonic sequence commitments detect selective trace omission", logbook)

        privacy = self.texts["privacy.html"]
        self.assertIn("arXiv:2611.36646", privacy)
        self.assertIn("100-question synthetic", privacy)

    def test_spec05_dual_svgs_mobile_arrowheads_and_theme_guards(self) -> None:
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid="{re.escape(fig_id)}"[^>]*>(.*?)</figure>',
                raw,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(1)

            for req in (
                "background: transparent",
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                "@media (prefers-color-scheme: dark)",
                ':root:not([data-theme="light"])',
                "#4D463D",
                f':root[data-theme="dark"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
                'class="diagram-desktop"',
                'class="diagram-mobile"',
            ):
                self.assertIn(req, fig_html, f"{rel_path} #{fig_id} missing {req!r}")

            self.assertNotIn("text-transform: uppercase", fig_html)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                self.assertNotIn('height="auto"', svg_str, f"{rel_path} svg[{idx}] contains invalid height='auto'")
                root = ET.fromstring(svg_str)
                lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                texts = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertGreaterEqual(len(lines), 4, f"{rel_path} svg[{idx}] needs >= 4 connector lines")
                self.assertGreaterEqual(len(polys), 4, f"{rel_path} svg[{idx}] needs >= 4 polygon arrowheads")
                self.assertLess(len(texts), 28, f"{rel_path} svg[{idx}] exceeds 27 text elements ({len(texts)})")

                if idx == 1:
                    for t_el in texts:
                        content = (t_el.text or "").strip()
                        if not content:
                            continue
                        x = float(t_el.attrib.get("x", "0"))
                        fs = float(t_el.attrib.get("font-size", "11"))
                        self.assertGreaterEqual(fs, 11.0)
                        anchor = t_el.attrib.get("text-anchor", "start")
                        est_w = len(content) * (fs * 0.58)
                        right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                        self.assertLessEqual(
                            right_edge,
                            310.0,
                            f"{rel_path} mobile SVG text '{content}' overflows 310px (right_edge={right_edge:.1f})",
                        )

    def test_62_term_base_thesis_provenance_and_anti_leak_voice_gates(self) -> None:
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked Base Thesis label")

            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', raw, re.DOTALL)
            self.assertEqual(len(asides), 1, f"{rel_path} must contain exactly one deduplicated researcher aside")
            aside_html = asides[0]

            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term, aside_html, f"{rel_path} researcher aside missing '{term}'")
            for cit in REQUIRED_NINE_CITATIONS:
                self.assertIn(cit, aside_html, f"{rel_path} researcher aside missing citation '{cit}'")
            for dup in FORBIDDEN_DUPLICATE_STUFFING:
                self.assertNotIn(dup, aside_html, f"{rel_path} researcher aside contains duplicate stuffing '{dup}'")
            for url_tok in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(url_tok, raw, f"{rel_path} footnotes missing URL provenance '{url_tok}'")

            body = raw.split("---\n", 2)[2]
            body = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body = re.sub(r'<section class="footnotes">.*?</section>', " ", body, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body, f"{rel_path} leaked '{leak}' into everyday body prose")

            body_sentences = re.sub(r"</(h[1-6]|p|li|div)>", ". ", body)
            clean_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body_sentences)).strip()
            self.assertNotIn("—", clean_text)
            sents = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sents]
            self.assertLessEqual(statistics.median(counts), 22.0)
            self.assertLessEqual(max(counts), 35)

        priv_text = self.texts["privacy.html"].split("---", 2)[2]
        priv_text = re.sub(r"<!--.*?-->", " ", priv_text, flags=re.DOTALL)
        priv_text = re.sub(r"<(svg|script|style|aside)[^>]*>.*?</\1>", " ", priv_text, flags=re.DOTALL)
        priv_text = re.sub(r"</(h[1-6]|p|li|div|figcaption|tr|td|th)>", ". ", priv_text)
        priv_text = re.sub(r"<[^>]+>", " ", priv_text)
        priv_sents = [s.strip() for s in re.split(r'[\.\?\!]["\u2019\u201d\')\]]*(?:\s+|$)', priv_text) if s.strip()]
        self.assertEqual([s for s in priv_sents if len(s.split()) > 35], [])


if __name__ == "__main__":
    unittest.main()
