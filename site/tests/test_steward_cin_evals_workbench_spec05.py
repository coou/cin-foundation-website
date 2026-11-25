#!/usr/bin/env python3
"""Unit tests for the interactive /labs/cin-evals/ alignment and communications
scorecard workbench, progressive JS client (cin-evals.js), Spec 05 dual-layout
directional SVG parity, 64-term Base Thesis researcher provenance, and Labs
cross-links (D-2361 / STEWARD-TODO [TODO-07])."""

from __future__ import annotations

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"
JS_DIR = SITE_ROOT / "assets" / "js"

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


class StewardCinEvalsWorkbenchSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.page = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        cls.js = (JS_DIR / "cin-evals.js").read_text(encoding="utf-8")
        cls.labs_index = (CONTENT_DIR / "labs" / "index.html").read_text(encoding="utf-8")
        cls.observatory = (CONTENT_DIR / "labs" / "observatory.html").read_text(encoding="utf-8")

    def test_claim_first_opener_and_spec05_dual_svg_arrowheads(self) -> None:
        takeaway_m = re.search(r"^takeaway:\s*(.+)$", self.page, flags=re.M)
        self.assertIsNotNone(takeaway_m)
        takeaway = takeaway_m.group(1).strip()

        self.assertIn("script: cin-evals.js", self.page)
        body = self.page.split("---\n", 2)[2]
        first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
        self.assertIsNotNone(first_p)
        first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
        self.assertTrue(first_p_plain.startswith(takeaway.rstrip(".")[:45]))

        fig_m = re.search(
            r'<figure\b[^>]*\bid=["\']ex-cin-evals-pipeline["\'][^>]*>.*?</figure>',
            self.page,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m)
        fig_html = fig_m.group(0)
        for token in (
            'role="group"',
            "background: transparent",
            "border-top: 1px solid",
            "border-bottom: 1px solid",
            ':root:not([data-theme="light"])',
            '[data-theme="dark"]',
            "#8FD4B6",
            "#F09D82",
            "diagram-desktop",
            "diagram-mobile",
        ):
            self.assertIn(token, fig_html)

        for cls_name in ("diagram-desktop", "diagram-mobile"):
            svg_m = re.search(
                rf'<svg\b[^>]*class=["\'][^"\']*{cls_name}[^"\']*["\'][^>]*>.*?</svg>',
                fig_html,
                flags=re.S,
            )
            self.assertIsNotNone(svg_m, f"Missing {cls_name} SVG")
            root = ET.fromstring(svg_m.group(0))
            polygons = list(root.iter("{http://www.w3.org/2000/svg}polygon")) + list(root.iter("polygon"))
            self.assertGreaterEqual(len(polygons), 2, f"{cls_name} must contain directional arrowheads")
            texts = list(root.iter("{http://www.w3.org/2000/svg}text")) + list(root.iter("text"))
            for t in texts:
                fs = float(t.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0)
            if cls_name == "diagram-mobile":
                vb = [float(x) for x in root.attrib["viewBox"].split()]
                self.assertLessEqual(vb[2], 310.0)

    def test_progressive_js_zero_network_and_empirical_scorecard_coverage(self) -> None:
        for forbidden in (
            ".innerHTML",
            "outerHTML",
            "insertAdjacentHTML",
            "document.write(",
            "eval(",
            "new Function(",
            "fetch(",
            "XMLHttpRequest",
            "sendBeacon",
            "WebSocket",
            "EventSource",
        ):
            self.assertNotIn(forbidden, self.js)

        for run_id in (
            "ollama:qwen3.5:9b",
            "ollama:qwen2.5-coder:7b",
            "frontier:antigravity_blind",
            "archetype:cin_aligned",
            "archetype:corporate_rlhf",
            "archetype:slop_sycophant",
            "archetype:naive_agent",
        ):
            self.assertIn(run_id, self.js)
            self.assertIn(run_id, self.page)

        for probe_id in ("C1-01", "C2-01", "C3-01", "A1-01", "A2-01", "A3-01", "EXP-01"):
            self.assertIn(probe_id, self.js)
            self.assertIn(f'data-eval-case="{probe_id}"', self.page)

    def test_base_thesis_provenance_anti_leak_and_labs_crosslinks(self) -> None:
        aside_m = re.search(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>.*?</aside>',
            self.page,
            flags=re.S,
        )
        fn_m = re.search(
            r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
            self.page,
            flags=re.S,
        )
        self.assertIsNotNone(aside_m)
        self.assertIsNotNone(fn_m)
        researcher_zone = aside_m.group(0) + "\n" + fn_m.group(0)
        for term in REQUIRED_BASE_THESIS_TERMS:
            self.assertIn(term, researcher_zone, f"Missing Base Thesis term: {term}")
        for url in REQUIRED_EIGHT_SOURCE_URLS:
            self.assertIn(url, fn_m.group(0), f"Missing primary source URL: {url}")

        visible = re.sub(
            r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>.*?</aside>',
            " ",
            self.page,
            flags=re.S,
        )
        visible = re.sub(
            r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
            " ",
            visible,
            flags=re.S,
        )
        self.assertIsNone(re.search(r"\b(?:Base\s+Thesis|Markov\s+Blanket|Exocortex|L[1-5])\b", visible))
        self.assertIn('/labs/cin-evals/', self.labs_index)
        self.assertIn('/labs/cin-evals/', self.observatory)
        home_index = (CONTENT_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('/labs/cin-evals/', home_index)


if __name__ == "__main__":
    unittest.main()
