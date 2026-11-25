#!/usr/bin/env python3
"""Deterministic verification suite for SOV-07 South Korea, SOV-08 Singapore, and
SOV-11 Germany sovereign governance papers and complete 30-of-30 public sovereign hub
coverage on cintnet.org/labs/sovereign-papers/ (D-2324)."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
SP_DIR = CONTENT_DIR / "labs" / "sovereign-papers"
HUB_PATH = SP_DIR / "index.html"
JS_PATH = SITE_DIR / "assets" / "js" / "sovereign-authorities.js"

NEW_PAPER_CASES: tuple[tuple[str, str, str], ...] = (
    ("SOV-07", "south-korea", "ex-sp-south-korea"),
    ("SOV-08", "singapore", "ex-sp-singapore"),
    ("SOV-11", "germany", "ex-sp-germany"),
)

ALL_30_SOVEREIGN_PAPERS: tuple[tuple[str, str], ...] = (
    ("SOV-01", "united-states"),
    ("SOV-02", "china"),
    ("SOV-03", "european-union"),
    ("SOV-04", "united-kingdom"),
    ("SOV-05", "canada"),
    ("SOV-06", "japan"),
    ("SOV-07", "south-korea"),
    ("SOV-08", "singapore"),
    ("SOV-09", "india"),
    ("SOV-10", "france"),
    ("SOV-11", "germany"),
    ("SOV-12", "switzerland"),
    ("SOV-13", "australia"),
    ("SOV-14", "brazil"),
    ("SOV-15", "united-arab-emirates"),
    ("SOV-16", "taiwan"),
    ("SOV-17", "nordic-baltic"),
    ("SOV-18", "kenya-african-union"),
    ("SOV-19", "mexico-latam"),
    ("SOV-20", "israel"),
    ("MUL-01", "un-multilateral"),
    ("MUL-02", "in-aisi-network"),
    ("MUL-03", "g7-hiroshima"),
    ("MUL-04", "oecd-aigo"),
    ("MUL-05", "council-of-europe"),
    ("MUL-06", "ilo-tripartite"),
    ("MUL-07", "ietf-w3c-c2pa"),
    ("MUL-08", "iso-iec-ieee"),
    ("MUL-09", "brics-south-coop"),
    ("MUL-10", "itu-telecom"),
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


class PolicySouthKoreaSingaporeGermanySovereignPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            slug: (SP_DIR / f"{slug}.html").read_text(encoding="utf-8")
            for _, slug, _ in NEW_PAPER_CASES
        }
        cls.hub_html = HUB_PATH.read_text(encoding="utf-8")
        cls.js_text = JS_PATH.read_text(encoding="utf-8")

    def test_three_new_sovereign_papers_satisfy_spec05_dual_svg_and_five_sections(self) -> None:
        """south-korea.html, singapore.html, and germany.html must render 5 sections (#sec-1..#sec-5)
        and dual desktop/mobile Spec 05 SVGs with dark-mode CSS parity (#8FD4B6 / #F09D82),
        >= 11px text, >= 3 <line> connectors, and >= 3 directional <polygon> arrowheads."""
        for code, slug, fig_id in NEW_PAPER_CASES:
            raw = self.texts[slug]
            self.assertIn(code, raw, f"{slug}.html missing code {code}")
            for sec_num in range(1, 6):
                self.assertIn(f'id="sec-{sec_num}"', raw, f"{slug}.html missing section #sec-{sec_num}")

            fig_m = re.search(
                rf'<figure\b[^>]*id=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{slug}.html missing figure #{fig_id}")
            fig_html = fig_m.group(1)

            for dark_token in ("#8FD4B6", "#F09D82", "prefers-color-scheme: dark", 'data-theme="dark"'):
                self.assertIn(
                    dark_token,
                    raw,
                    f"{slug}.html #{fig_id} missing dark-mode CSS token {dark_token}",
                )

            for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
                svg_m = re.search(
                    rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                    fig_html,
                    flags=re.S,
                )
                self.assertIsNotNone(svg_m, f"{slug}.html #{fig_id} missing {view_cls} SVG")
                svg_str = svg_m.group(0)
                ET.fromstring(svg_str)

                lines = re.findall(r"<line\b", svg_str)
                polys = re.findall(r"<polygon\b", svg_str)
                self.assertGreaterEqual(
                    len(lines),
                    3,
                    f"{slug}.html #{fig_id} {view_name} SVG must have >= 3 <line> connectors",
                )
                self.assertGreaterEqual(
                    len(polys),
                    3,
                    f"{slug}.html #{fig_id} {view_name} SVG must have >= 3 <polygon> arrowheads",
                )
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs),
                        11.0,
                        f"{slug}.html #{fig_id} {view_name} SVG has font-size={fs} < 11px",
                    )

    def test_sixty_two_term_base_thesis_and_eight_source_urls(self) -> None:
        """All 3 new sovereign papers must include all 62 Base Thesis terms and 9 canonical
        citations inside deduplicated <aside class='for-researchers'> blocks and all 8
        canonical source URLs inside <section class='footnotes'>."""
        for _, slug, _ in NEW_PAPER_CASES:
            raw = self.texts[slug]
            self.assertNotIn("base thesis", raw.lower(), f"{slug}.html contains leaked 'Base Thesis' label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertEqual(len(asides), 5, f"{slug}.html expected 5 section researcher asides")

            for aside_idx, aside_block in enumerate(asides, 1):
                paras = [
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", aside_block, flags=re.S)
                ]
                self.assertEqual(
                    len(paras),
                    len(set(paras)),
                    f"{slug}.html aside #{aside_idx} contains duplicated paragraph text",
                )

            combined_asides = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(
                    term.lower(),
                    combined_asides.lower(),
                    f"{slug}.html researcher asides missing Base Thesis term {term!r}",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    combined_asides,
                    f"{slug}.html researcher asides missing canonical citation {cite!r}",
                )

            footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', raw, flags=re.S)
            self.assertIsNotNone(footnotes_m, f"{slug}.html missing <section class='footnotes'>")
            footnotes_html = footnotes_m.group(1)
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(
                    url_token,
                    footnotes_html,
                    f"{slug}.html footnotes missing canonical Base Thesis source URL {url_token!r}",
                )

    def test_everyday_prose_register_and_anti_leak_invariants(self) -> None:
        """All 3 new sovereign papers must keep everyday prose free of em-dashes, en-dashes,
        negative parallelisms, and internal labels, with <= 22-word median and <= 35-word max sentences."""
        for _, slug, _ in NEW_PAPER_CASES:
            raw = self.texts[slug]
            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()

            self.assertNotIn("—", plain, f"{slug}.html contains em-dash in public prose")
            self.assertNotIn("–", plain, f"{slug}.html contains en-dash in public prose")
            for forbidden in (
                "Base Thesis",
                "Markov blanket",
                "Exocortex",
                "Private Autobiographical Ledger",
                "Public Attestation",
                "Wide Network Ledger",
                "rather than",
                "instead of",
            ):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(forbidden)}\b", plain, flags=re.I),
                    f"{slug}.html public prose contains forbidden token {forbidden!r}",
                )

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                if "lp-sec-kicker" in p:
                    continue
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{slug}.html sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{slug}.html median sentence > 22 words")

    def test_complete_thirty_of_thirty_sovereign_hub_and_workbench_wiring(self) -> None:
        """All 30 sovereign and multilateral papers (SOV-01..20, MUL-01..10) must be wired
        across site/content/labs/sovereign-papers/index.html and site/assets/js/sovereign-authorities.js."""
        table_match = re.search(
            r'<table\b[^>]*class=["\'][^"\']*lp-roster-table[^"\']*["\'][^>]*>(.*?)</table>',
            self.hub_html,
            re.DOTALL,
        )
        self.assertIsNotNone(table_match, "Missing .lp-roster-table in sovereign-papers/index.html")
        table_html = table_match.group(1)

        routes_match = re.search(
            r"var\s+LIVE_SOVEREIGN_PAPER_ROUTES\s*=\s*\{(.*?)\};",
            self.js_text,
            re.DOTALL,
        )
        self.assertIsNotNone(routes_match, "Missing LIVE_SOVEREIGN_PAPER_ROUTES in sovereign-authorities.js")
        mapped = dict(
            re.findall(
                r'"((?:SOV|MUL)-\d{2})"\s*:\s*"(/labs/sovereign-papers/(?:[a-z0-9-]+)/)"',
                routes_match.group(1),
            )
        )
        self.assertEqual(len(mapped), 30, f"Expected all 30 authorities in LIVE_SOVEREIGN_PAPER_ROUTES, got {len(mapped)}")

        for code, slug in ALL_30_SOVEREIGN_PAPERS:
            paper_file = SP_DIR / f"{slug}.html"
            self.assertTrue(paper_file.exists(), f"Missing sovereign paper source file: {paper_file}")
            route = f"/labs/sovereign-papers/{slug}/"
            self.assertIn(
                f'id="card-{slug}"',
                self.hub_html,
                f"sovereign-papers/index.html missing card #card-{slug}",
            )
            self.assertRegex(
                self.hub_html,
                rf'<a\b[^>]*class=["\'][^"\']*lp-paper-btn[^"\']*["\'][^>]*href=["\']{re.escape(route)}["\']',
                f"sovereign-papers/index.html missing .lp-paper-btn for {route}",
            )
            self.assertRegex(
                table_html,
                rf"<tr><td><code>{re.escape(code)}</code></td>.*?href=[\"']{re.escape(route)}[\"']><strong>Full Paper ↗</strong></a></td></tr>",
                f"Roster table row for {code} does not link Full Paper to {route}",
            )
            self.assertEqual(
                mapped.get(code),
                route,
                f"sovereign-authorities.js missing or mismatched route for {code}",
            )


if __name__ == "__main__":
    unittest.main()
