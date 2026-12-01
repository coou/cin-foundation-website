#!/usr/bin/env python3
"""Unit tests for Spec 05 desktop/mobile directional SVG arrowhead parity, claim-first
opening paragraphs, deduplicated 62-term five-primitive Base Thesis researcher disclosures,
8 canonical primary source URLs in footnotes, and @steward Cohort B safety-institute
collaboration board handoffs (POST-8E782987FF, POST-E71A325001) across labs/lab-overlays.html,
why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html, four frontier lab papers, and six
multilateral sovereign governance papers (D-2314)."""

from __future__ import annotations

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"

PAGE_CASES = (
    ("labs/lab-overlays.html", "ex-lab-overlays-topology"),
    ("blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html", "ex-rehearsal-diff-airlock"),
    ("labs/lab-papers/ai21-labs.html", "ex-lp-ai21-labs"),
    ("labs/lab-papers/aleph-alpha.html", "ex-lp-aleph-alpha"),
    ("labs/lab-papers/amazon-agi.html", "ex-lp-amazon-agi"),
    ("labs/lab-papers/contextual-ai.html", "ex-lp-contextual-ai"),
    ("labs/sovereign-papers/council-of-europe.html", "ex-sp-coe-cets225"),
    ("labs/sovereign-papers/g7-hiroshima.html", "ex-sp-g7-hiroshima"),
    ("labs/sovereign-papers/ietf-w3c-c2pa.html", "ex-sp-ietf-w3c-c2pa"),
    ("labs/sovereign-papers/in-aisi-network.html", "ex-sp-in-aisi"),
    ("labs/sovereign-papers/iso-iec-ieee.html", "ex-sp-iso-iec-ieee"),
    ("labs/sovereign-papers/oecd-aigo.html", "ex-sp-oecd-aigo"),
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


class SitecriticRehearsalEssayFourLabSixMultilateralPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_claim_first_opening_and_spec05_dual_svg_arrowheads(self) -> None:
        """All 12 pages must open sentence 1 with their front-matter takeaway and
        include directional <polygon> arrowheads on both .diagram-desktop and .diagram-mobile SVGs."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()

            body = raw.split("---\n", 2)[2]
            first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(first_p, f"{rel_path} missing opening <p>")
            first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
            self.assertTrue(
                first_p_plain.startswith(takeaway.rstrip(".")[:45]),
                f"{rel_path} opening <p> does not start with takeaway claim: {first_p_plain[:90]!r}",
            )

            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(0)
            for token in (
                "background: transparent",
                "border-top: 1px solid",
                "border-bottom: 1px solid",
                ':root[data-theme="dark"]',
                '[data-theme="dark"]',
                "diagram-desktop",
                "diagram-mobile",
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(token, fig_html, f"{rel_path} (#{fig_id}) missing token {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} (#{fig_id}) must contain desktop + mobile SVGs")

            for idx, svg_str in enumerate(svgs):
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                self.assertGreaterEqual(
                    len(polys),
                    3,
                    f"{rel_path} SVG #{idx + 1} missing directional <polygon> arrowheads",
                )
                for el in root.iter():
                    if el.tag.split("}")[-1] == "text":
                        fs = el.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} SVG text below 11px: {fs}",
                            )
                        if idx == 1:
                            content = (el.text or "").strip()
                            if not content:
                                continue
                            x = float(el.attrib.get("x", "0"))
                            fval = float(el.attrib.get("font-size", "11").replace("px", ""))
                            anchor = el.attrib.get("text-anchor", "start")
                            est_w = len(content) * (fval * 0.56)
                            right_edge = (
                                x + (est_w / 2)
                                if anchor == "middle"
                                else (x if anchor == "end" else x + est_w)
                            )
                            self.assertLessEqual(
                                right_edge,
                                310.0,
                                f"{rel_path} mobile SVG text '{content}' overflows 310px ({right_edge:.1f})",
                            )

    def test_deduplicated_researcher_asides_and_full_62_term_base_thesis_grounding(self) -> None:
        """All 12 pages must have zero duplicate paragraphs inside <aside class='for-researchers'>,
        zero leaked 'Base Thesis' labels, all 62 Base Thesis terms and 9 canonical citations in
        researcher asides, and all 8 canonical primary source URLs in <section class='footnotes'>."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} contains internal 'Base Thesis' label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")
            for aside_idx, aside_block in enumerate(asides, 1):
                paras = [
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p)).strip()
                    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", aside_block, flags=re.S)
                ]
                self.assertEqual(
                    len(paras),
                    len(set(paras)),
                    f"{rel_path} aside #{aside_idx} contains duplicated paragraph text",
                )

            combined_asides = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(
                    term.lower(),
                    combined_asides.lower(),
                    f"{rel_path} researcher asides missing Base Thesis term {term!r}",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    combined_asides,
                    f"{rel_path} researcher asides missing canonical citation {cite!r}",
                )

            footnotes_m = re.search(
                r'<section class="footnotes">(.*?)</section>', raw, flags=re.S
            )
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing <section class='footnotes'>")
            footnotes_html = footnotes_m.group(1)
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(
                    url_token,
                    footnotes_html,
                    f"{rel_path} footnotes missing canonical Base Thesis source URL {url_token!r}",
                )

    def test_cohort_b_treaty_handoffs_and_zero_contrast_prose(self) -> None:
        """labs/lab-overlays.html must integrate @steward Cohort B safety-institute handoffs
        POST-8E782987FF and POST-E71A325001, and all 12 pages must have zero negative
        contrast phrases and obey sentence-length limits."""
        lo_raw = self.texts["labs/lab-overlays.html"]
        for token in (
            "EU AI Office",
            "CAISI",
            "UToronto SRI",
            "Amii",
            "Vector Institute",
            "Michael Levin Lab",
            "Tsinghua AIR",
            "PKU Alignment",
            "KAIST",
            "ANU HMI",
            "zero-knowledge Track-II treaty proofs",
            "skill-preserving 1:1 personal agent contracts",
        ):
            self.assertIn(token, lo_raw, f"labs/lab-overlays.html missing Cohort B handoff token {token!r}")

        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.I)
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            html_without_json = re.sub(r"<script\b[^>]*>.*?</script>", "", raw, flags=re.S)
            self.assertIsNone(
                contrast_re.search(html_without_json),
                f"{rel_path} contains contrast phrasing: {contrast_re.findall(html_without_json)}",
            )

            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = re.sub(r"<[^>]+>", " ", public_body)
            plain = re.sub(r"\s+", " ", plain).strip()
            self.assertNotIn("—", plain, f"{rel_path} contains em-dash in public prose")

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel_path} median sentence > 22 words")


if __name__ == "__main__":
    unittest.main()
