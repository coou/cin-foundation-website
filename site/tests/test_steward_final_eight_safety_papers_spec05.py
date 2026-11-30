#!/usr/bin/env python3
"""Deterministic unit tests for the final eight standalone Cohort B safety-institute
technical papers (/labs/safety-papers/{pku-alignment,kaist-anthropocentric,anu-hmi,rand-meselson,georgetown-cset,future-of-life,securedna,dair-institute}/)."""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
import statistics
import sys
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
SAFETY_DIR = CONTENT_DIR / "labs" / "safety-papers"
SCRIPTS_DIR = SITE_ROOT / "scripts"
ARXIV_CACHE_PATH = SCRIPTS_DIR / "arxiv_cache.json"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prose  # type: ignore  # noqa: E402

SLUGS = (
    "pku-alignment",
    "kaist-anthropocentric",
    "anu-hmi",
    "rand-meselson",
    "georgetown-cset",
    "future-of-life",
    "securedna",
    "dair-institute",
)

EXPECTED_CODES_AND_LIAISONS = {
    "pku-alignment": ("SAF-37", "cin.liaison.pku_alignment"),
    "kaist-anthropocentric": ("SAF-38", "cin.liaison.kaist_anthropocentric"),
    "anu-hmi": ("SAF-39", "cin.liaison.anu_hmi"),
    "rand-meselson": ("SAF-46", "cin.liaison.rand_meselson"),
    "georgetown-cset": ("SAF-47", "cin.liaison.georgetown_cset"),
    "future-of-life": ("SAF-48", "cin.liaison.future_of_life"),
    "securedna": ("SAF-49", "cin.liaison.securedna"),
    "dair-institute": ("SAF-50", "cin.liaison.dair_institute"),
}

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
    "transduction realism",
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


class StewardFinalEightSafetyPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pages = {slug: (SAFETY_DIR / f"{slug}.html").read_text(encoding="utf-8") for slug in SLUGS}
        cls.arxiv_cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))

    def test_claim_first_openings_dossier_ids_five_sections_and_spec05_dual_svgs(self) -> None:
        for slug, raw in self.pages.items():
            with self.subTest(slug=slug):
                code, liaison = EXPECTED_CODES_AND_LIAISONS[slug]
                self.assertIn(code, raw)
                self.assertNotIn(liaison, raw)
                self.assertIn("Independent reading, no affiliation", raw)

                counts = prose.measure(raw)
                for k, v in counts.items():
                    self.assertEqual(v, 0, f"{slug}: nonzero prose.py {k}={v}")

                meta, body = prose.split_doc(raw)
                takeaway = meta.get("takeaway", "").strip()
                lede = meta.get("lede", "").strip()
                self.assertTrue(takeaway, f"{slug}: missing takeaway")
                self.assertTrue(lede, f"{slug}: missing lede")

                first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
                self.assertIsNotNone(first_p)
                first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
                self.assertTrue(
                    first_p_plain.startswith(takeaway),
                    f"{slug}: opening <p> must start verbatim with takeaway",
                )
                self.assertNotEqual(lede, first_p_plain, f"{slug}: lede must not duplicate opening <p>")

                for sec_idx in range(1, 6):
                    self.assertIn(f'id="sec-{sec_idx}"', raw, f"{slug}: missing #sec-{sec_idx}")

                fid = f"ex-saf-{slug}"
                fig_m = re.search(
                    rf'<figure\b[^>]*\bid=["\']{re.escape(fid)}["\'][^>]*>(.*?)</figure>',
                    raw,
                    flags=re.S,
                )
                self.assertIsNotNone(fig_m, f"{slug}: missing #{fid}")
                fig_html = fig_m.group(0)
                for token in (
                    "background: transparent",
                    "border-top: 1px solid",
                    "border-bottom: 1px solid",
                    ':root[data-theme="light"]',
                    ':root[data-theme="dark"]',
                    '[data-theme="dark"]',
                    'rect[stroke="#C8B59B"]',
                    'line[stroke="#DFD1BE"]',
                    "stroke: #322E3D",
                    "diagram-desktop",
                    "diagram-mobile",
                    "max-width: 640px",
                    "max-width: 600px",
                    "#8FD4B6",
                    "#F09D82",
                    "text-align: left",
                ):
                    self.assertIn(token, fig_html, f"{slug}: missing SVG token {token!r}")
                self.assertIsNone(
                    re.search(r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)", fig_html, re.I),
                    f"{slug}: must not include prefers-color-scheme: dark",
                )

                svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
                self.assertEqual(len(svgs), 2, f"{slug}: must include desktop and mobile SVGs")
                for idx, svg_str in enumerate(svgs):
                    xml_src = (
                        svg_str
                        if "xmlns=" in svg_str
                        else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                    )
                    root = ET.fromstring(xml_src)
                    self.assertEqual(root.attrib.get("role"), "img")
                    texts = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                    lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
                    polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                    self.assertLess(len(texts), 28, f"{slug} SVG #{idx + 1} exceeds 27 <text> nodes ({len(texts)})")
                    self.assertGreaterEqual(len(lines), 4, f"{slug} SVG #{idx + 1} needs >= 4 connector lines")
                    self.assertGreaterEqual(len(polys), 4, f"{slug} SVG #{idx + 1} needs >= 4 arrowheads")
                    if idx == 1:
                        vb = [float(x) for x in root.attrib["viewBox"].split()]
                        self.assertLessEqual(vb[2], 310.0, f"{slug} mobile viewBox width {vb[2]} > 310px")
                    for el in root.iter():
                        tag = el.tag.split("}")[-1]
                        if tag == "rect" and idx == 1:
                            rx = float(el.attrib.get("x", "0"))
                            rw = float(el.attrib.get("width", "0"))
                            self.assertLessEqual(rx + rw, 310.0, f"{slug} mobile rect exceeds 310px")
                        if tag == "text":
                            fs = el.attrib.get("font-size")
                            if fs is not None:
                                self.assertGreaterEqual(float(fs.replace("px", "")), 11.0)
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
                                    f"{slug} mobile SVG text {content!r} overflows 310px ({x + est_w:.1f})",
                                )

    def test_63_term_base_thesis_provenance_and_cached_citations(self) -> None:
        for slug, raw in self.pages.items():
            with self.subTest(slug=slug):
                self.assertNotIn("base thesis", raw.lower(), f"{slug}: leaked 'Base Thesis'")
                asides = re.findall(
                    r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                    raw,
                    flags=re.S,
                )
                self.assertEqual(len(asides), 1, f"{slug}: expected 1 researcher aside")
                for term in REQUIRED_BASE_THESIS_TERMS:
                    self.assertIn(term.lower(), asides[0].lower(), f"{slug}: missing Base Thesis term {term!r}")
                for cite in REQUIRED_NINE_CITATIONS:
                    self.assertIn(cite, asides[0], f"{slug}: missing citation {cite!r}")

                fn_m = re.search(r'<section class="footnotes">(.*?)</section>', raw, flags=re.S)
                self.assertIsNotNone(fn_m, f"{slug}: missing footnotes")
                fn_html = fn_m.group(1)
                for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                    self.assertIn(url_token, fn_html, f"{slug}: missing URL {url_token!r}")

                cited_ids = set(re.findall(r'href="#(fn\d+)"', raw))
                defined_ids = set(re.findall(r'id="(fn\d+)"', fn_html))
                self.assertTrue(cited_ids.issubset(defined_ids), f"{slug}: broken fn refs {cited_ids - defined_ids}")

                for li_html in re.findall(r"<li\b[^>]*>(.*?)</li>", fn_html, flags=re.S):
                    li_plain = html.unescape(re.sub(r"<[^>]+>", "", li_html))
                    for aid in re.findall(r"arxiv\.org/abs/(\d{4}\.\d{5})", li_html):
                        self.assertIn(aid, self.arxiv_cache, f"{slug}: uncached arXiv ID {aid}")
                        cached_authors = self.arxiv_cache[aid].get("authors", [])
                        self.assertIn(
                            cached_authors[0],
                            li_plain,
                            f"{slug} {aid}: first author {cached_authors[0]!r} missing from {li_plain!r}",
                        )
                        if len(cached_authors) >= 4 and cached_authors[-1] not in li_plain:
                            self.assertIn(
                                "et al.",
                                li_plain,
                                f"{slug} {aid}: partial author list missing 'et al.' in {li_plain!r}",
                            )
                for doi in re.findall(r'href="https://doi\.org/(10\.\d{4,9}/[^"]+)"', fn_html):
                    self.assertIn("doi:" + doi.lower(), self.arxiv_cache, f"{slug}: uncached DOI {doi}")

    def test_everyday_readability_paragraph_bounds_and_zero_duplicate_sentences(self) -> None:
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely|not just)\b", re.I)
        leak_re = re.compile(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|MMCT|Contribution\s+Tokens?)\b", re.I)
        seen_long_sentences: dict[str, str] = {}
        for slug, raw in self.pages.items():
            with self.subTest(slug=slug):
                self.assertIsNone(contrast_re.search(raw), f"{slug}: contains forbidden contrast phrasing")
                _, _, body = raw.split("---", 2)
                public_body = re.sub(r"<(style|script|figure|svg|aside|table)[^>]*>.*?</\1>", " ", body, flags=re.S)
                public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
                self.assertIsNone(leak_re.search(public_body), f"{slug}: internal architecture leak in public body")
                plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip()
                self.assertNotIn("—", plain, f"{slug}: contains em-dash")

                paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
                lengths = []
                for p in paragraphs:
                    p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                    p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                    p_words = [w for w in p_clean.split() if w]
                    self.assertLessEqual(len(p_words), 70, f"{slug}: paragraph > 70 words ({len(p_words)}w): {p_clean}")
                    for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                        words = [w for w in sent.split() if w]
                        if len(words) >= 4:
                            lengths.append(len(words))
                            self.assertLessEqual(len(words), 35, f"{slug}: sentence > 35w ({len(words)}w): {sent}")
                        if len(words) >= 18:
                            norm = sent.lower().strip()
                            self.assertNotIn(
                                norm,
                                seen_long_sentences,
                                f"Duplicate >=18w sentence across {slug} and {seen_long_sentences.get(norm)}",
                            )
                            seen_long_sentences[norm] = slug
                self.assertLessEqual(statistics.median(lengths), 22.0, f"{slug}: median > 22w")


if __name__ == "__main__":
    unittest.main()
