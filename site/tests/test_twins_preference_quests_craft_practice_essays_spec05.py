#!/usr/bin/env python3
"""Deterministic unit tests for the four canonical gemini-twins blog essays upgraded to
Spec 05 desktop/mobile/dark-mode SVG parity, claim-first everyday openings, zero negative
contrasts, interactive JS hook preservation, and 62-term / 9-citation / 8-URL five-primitive
Base Thesis researcher provenance (D-2319)."""

from __future__ import annotations

import json
from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
ARXIV_CACHE_PATH = SITE_ROOT / "scripts" / "arxiv_cache.json"

TWINS_ESSAYS = (
    ("blog/taking-back-your-recommendation-profile.html", "ex-profile-portability"),
    ("blog/quests-not-feeds.html", "ex-quests-not-feeds"),
    ("blog/keeping-the-craft-dropping-the-chores.html", "ex-craft-vs-chores"),
    (
        "blog/why-practicing-without-an-assistant-protects-your-judgment.html",
        "ex-cognitive-autonomy",
    ),
)

REQUIRED_BASE_THESIS_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diode",
    "optical data diodes",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "Kevin Fu",
    "Wenyuan Xu",
    "Endel Tulving",
    "Tulving, 1972",
    "1:1",
    "exocortex",
    "Joscha Bach",
    "Bach, 2009",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Clark &amp; Chalmers, 1998",
    "Good Regulator",
    "Conant &amp; Ashby, 1970",
    "do(x)",
    "Pearl, 2009",
    "Thompson, 1984",
    "information fiduciary",
    "Jack Balkin",
    "Balkin, 2016",
    "Markov blanket",
    "Karl Friston",
    "Friston, 2010",
    "Friston, 2013",
    "Michael Levin",
    "Levin, 2019",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Jack B. Dennis",
    "Earl C. Van Horn",
    "Dennis &amp; Van Horn, 1966",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "Jacob Meluso",
    "Meluso et al., 2025",
    "mutual credit",
    "James Stodder",
    "Stodder, 2009",
    "Meidner",
    "Rudolf Meidner",
    "Ostrom",
    "Elinor Ostrom",
    "Ostrom, 1990",
    "Bracale Syrnikov",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_NINE_CITATIONS = (
    "Tulving, 1972",
    "Bach, 2009",
    "Clark &amp; Chalmers, 1998",
    "Balkin, 2016",
    "Friston, 2013",
    "Dennis &amp; Van Horn, 1966",
    "Meluso et al., 2025",
    "Stodder, 2009",
    "Ostrom, 1990",
)

REQUIRED_EIGHT_SOURCE_URLS = (
    "doi.org/10.1145/3176402",
    "rfc-editor.org/rfc/rfc9334",
    "c2pa.org/specifications",
    "lawreview.law.ucdavis.edu/archives/49/4/information-fiduciaries-and-first-amendment",
    "doi.org/10.1098/rsif.2013.0475",
    "rfc-editor.org/rfc/rfc9943",
    "doi.org/10.1145/365230.365252",
    "doi.org/10.1257/aer.100.3.641",
)


class TwinsPreferenceQuestsCraftPracticeEssaysSpec05Tests(unittest.TestCase):
    def test_claim_first_openings_and_spec05_dual_svgs(self) -> None:
        for rel_path, fig_id in TWINS_ESSAYS:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()

            body = raw.split("---\n", 2)[2]
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening <p>")
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway),
                f"{rel_path} opening <p> does not start verbatim with takeaway: {first_p_plain[:100]!r}",
            )

            self.assertNotIn('<div class="callout">', raw, f"{rel_path} should not use callout boxes")

            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id} figure")
            fig_html = fig_m.group(0)
            for token in (
                "background: transparent",
                "border-top: 1px solid",
                "border-bottom: 1px solid",
                "prefers-color-scheme: dark",
                ':root[data-theme="dark"]',
                '[data-theme="dark"]',
                "diagram-desktop",
                "diagram-mobile",
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(token, fig_html, f"{rel_path} missing SVG styling token {token!r}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} must include desktop and mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                self.assertGreaterEqual(
                    len(polys), 4, f"{rel_path} SVG #{idx + 1} must have >= 4 arrowheads"
                )
                for el in root.iter():
                    if el.tag.split("}")[-1] == "text":
                        fs = el.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} has SVG font-size < 11px",
                            )
                        if idx == 1:
                            content = (el.text or "").strip()
                            if not content:
                                continue
                            x = float(el.attrib.get("x", "0"))
                            fval = float(el.attrib.get("font-size", "11").replace("px", ""))
                            est_w = len(content) * (fval * 0.56)
                            self.assertLessEqual(
                                x + est_w,
                                310.0,
                                f"{rel_path} mobile SVG text '{content}' overflows 310px",
                            )

    def test_interactive_progressive_enhancement_hooks_preserved(self) -> None:
        profile_raw = (
            CONTENT_DIR / "blog/taking-back-your-recommendation-profile.html"
        ).read_text(encoding="utf-8")
        for hook_id in (
            "ex-profile-portability",
            "ex-profile-toggle",
            "ex-profile-status",
            "ex-profile-left-card",
            "ex-profile-right-card",
        ):
            self.assertIn(f'id="{hook_id}"', profile_raw, f"Missing JS hook {hook_id}")

        quests_raw = (CONTENT_DIR / "blog/quests-not-feeds.html").read_text(encoding="utf-8")
        for hook_id in (
            "ex-quests-not-feeds",
            "ex-quests-toggle",
            "ex-quests-status",
            "ex-quests-left-panel",
            "ex-quests-right-panel",
            "ex-quest-mark-1",
            "ex-quest-mark-2",
            "ex-quest-mark-3",
            "ex-quest-text-1",
            "ex-quest-text-2",
            "ex-quest-text-3",
            "ex-quest-banner-box",
            "ex-quest-banner-title",
            "ex-quest-bottom-badge",
        ):
            self.assertIn(f'id="{hook_id}"', quests_raw, f"Missing JS hook {hook_id}")

    def test_62_term_base_thesis_and_cached_footnote_anchors(self) -> None:
        arxiv_cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))
        for rel_path, _ in TWINS_ESSAYS:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            self.assertNotIn(
                "base thesis", raw.lower(), f"{rel_path} must never leak internal 'Base Thesis' label"
            )
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertEqual(len(asides), 1, f"{rel_path} must have exactly 1 researcher aside")
            paras = [
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                for p in re.findall(r"<p\b[^>]*>(.*?)</p>", asides[0], flags=re.S)
            ]
            self.assertEqual(
                len(paras), len(set(paras)), f"{rel_path} has duplicate paragraphs in researcher aside"
            )

            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(
                    term.lower(),
                    asides[0].lower(),
                    f"{rel_path} missing Base Thesis term {term!r}",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(cite, asides[0], f"{rel_path} missing canonical citation {cite!r}")

            footnotes_m = re.search(
                r'<section class="footnotes">(.*?)</section>', raw, flags=re.S
            )
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing footnotes section")
            fn_html = footnotes_m.group(1)
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(
                    url_token, fn_html, f"{rel_path} missing canonical URL {url_token!r}"
                )

            cited_ids = set(re.findall(r'href="#(fn-?\d+)"', raw))
            defined_ids = set(re.findall(r'id="(fn-?\d+)"', fn_html))
            self.assertTrue(
                cited_ids.issubset(defined_ids),
                f"{rel_path} broken footnote refs: {cited_ids - defined_ids}",
            )

            for aid in re.findall(r"arxiv\.org/abs/(\d{4}\.\d{5})", fn_html):
                self.assertIn(aid, arxiv_cache, f"{rel_path} uncached arXiv ID {aid} in footnotes")

    def test_everyday_prose_sentence_bounds_and_zero_negative_contrasts(self) -> None:
        contrast_re = re.compile(
            r"\b(?:instead of|rather than|not only|not merely|not just)\b", re.I
        )
        for rel_path, _ in TWINS_ESSAYS:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            self.assertIsNone(
                contrast_re.search(raw),
                f"{rel_path} contains forbidden contrast phrasing: {contrast_re.search(raw)}",
            )

            _, _, body = raw.split("---", 2)
            public_body = re.sub(
                r"<(style|script|figure|svg|aside|table)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.S,
            )
            public_body = re.sub(
                r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S
            )
            plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()
            self.assertNotIn("—", plain, f"{rel_path} public prose contains em-dash")

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(
                            len(words),
                            35,
                            f"{rel_path} sentence > 35 words ({len(words)}w): {sent}",
                        )
            self.assertLessEqual(
                statistics.median(lengths),
                22.0,
                f"{rel_path} median sentence length > 22 words",
            )


if __name__ == "__main__":
    unittest.main()
