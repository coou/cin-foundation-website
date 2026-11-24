"""Unit tests verifying the structural integrity, accessibility, and voice invariants

of the Canon triad pages: principles.html, governance.html, and corrections.html.
"""

import os
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = SITE_ROOT / "content"

FORBIDDEN_HUMANIZER_WORDS = [
    "delve", "tapestry", "testament", "underscore", "showcase",
    "foster", "pivotal", "intricate", "realm", "vibrant",
    "seamless", "crucial", "landscape"
]


def extract_clean_prose(html_content: str) -> str:
    """Strip frontmatter, SVG diagrams, styles, scripts, researcher asides, and footnotes."""
    body = re.sub(r"^---.*?---\s*", "", html_content, flags=re.DOTALL)
    clean = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
    clean = re.sub(r'<section\b[^>]*class=["\']footnotes["\'].*?</section>', "", clean, flags=re.DOTALL)
    clean_text = re.sub(r"<[^>]+>", " ", clean)
    clean_text = re.sub(r"\s+", " ", clean_text)
    return clean_text.strip()


def check_voice_invariants(test_case: unittest.TestCase, clean_text: str, page_name: str):
    """Enforce sentence length limits, zero em-dashes, and zero forbidden vocabulary."""
    raw_sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
    meaningful_sentences = [s for s in raw_sentences if len(s.split()) > 3]
    test_case.assertGreater(len(meaningful_sentences), 10, f"{page_name} must have substantial prose")

    lengths = [len(s.split()) for s in meaningful_sentences]
    median_len = sorted(lengths)[len(lengths) // 2]
    max_len = max(lengths)

    test_case.assertLessEqual(median_len, 22, f"{page_name} median sentence length {median_len} > 22")
    test_case.assertLessEqual(max_len, 35, f"{page_name} max sentence length {max_len} > 35")
    test_case.assertNotIn("—", clean_text, f"{page_name} body prose contains em-dash")

    lower = clean_text.lower()
    for word in FORBIDDEN_HUMANIZER_WORDS:
        test_case.assertFalse(
            re.search(rf"\b{word}\b", lower),
            f"{page_name} contains forbidden humanizer tell: '{word}'"
        )


class TestCanonPagesIntegrity(unittest.TestCase):
    def setUp(self):
        self.principles_path = CONTENT_DIR / "about" / "principles.html"
        self.governance_path = CONTENT_DIR / "about" / "governance.html"
        self.corrections_path = CONTENT_DIR / "corrections.html"
        self.founder_path = CONTENT_DIR / "about" / "founder.html"

        self.assertTrue(self.principles_path.exists(), "principles.html missing")
        self.assertTrue(self.governance_path.exists(), "governance.html missing")
        self.assertTrue(self.corrections_path.exists(), "corrections.html missing")
        self.assertTrue(self.founder_path.exists(), "founder.html missing")

        self.principles_content = self.principles_path.read_text(encoding="utf-8")
        self.governance_content = self.governance_path.read_text(encoding="utf-8")
        self.corrections_content = self.corrections_path.read_text(encoding="utf-8")
        self.founder_content = self.founder_path.read_text(encoding="utf-8")

    def test_principles_nineteen_floor_commitments(self):
        """Ensure all 19 floor commitments are sequentially numbered and present."""
        expected_commitments = [
            "Your data is yours.",
            "Answers, not data.",
            "Sharing is never bought or punished.",
            "Fair process.",
            "Doubt falls on the system.",
            "No ranking of people.",
            "One person, one voice on values.",
            "Simulated people don't vote.",
            "People grant standing.",
            "You can always leave.",
            "Communities decide locally.",
            "No strings attached.",
            "No engagement tricks.",
            "Diversity is protected.",
            "A right to rest.",
            "Play is not waste.",
            "Your mind is your own.",
            "You don't have to be useful.",
            "No force."
        ]
        list_items = re.findall(r"<li><strong>(.*?)</strong>", self.principles_content)
        self.assertEqual(len(list_items), 19, "Must contain exactly nineteen numbered floor commitments")
        for i, expected in enumerate(expected_commitments):
            self.assertEqual(list_items[i], expected, f"Floor commitment {i+1} mismatch")

    def test_principles_architectural_svg_diagram(self):
        """Verify the #ex-principles-floor contains responsive desktop and mobile SVGs with role='img', valid XML, and five pillars."""
        match = re.search(r'<figure class="explainer" id="ex-principles-floor"[^>]*>.*?</figure>', self.principles_content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-principles-floor figure")
        fig = match.group(0)

        self.assertIn(".diagram-desktop {", fig)
        self.assertIn(".diagram-mobile {", fig)
        self.assertIn("@media (max-width: 640px)", fig)

        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig, re.DOTALL)
        self.assertEqual(len(svgs), 2, "Expected desktop and mobile SVGs in #ex-principles-floor")

        desktop_svg, mobile_svg = svgs[0], svgs[1]

        self.assertIn('viewBox="0 0 720 380"', desktop_svg)
        self.assertIn('class="diagram-desktop"', desktop_svg)
        self.assertEqual(ET.fromstring(desktop_svg).attrib.get("role"), "img")

        self.assertIn('viewBox="0 0 330 670"', mobile_svg)
        self.assertIn('class="diagram-mobile"', mobile_svg)
        self.assertEqual(ET.fromstring(mobile_svg).attrib.get("role"), "img")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIsNotNone(root.find("title"))
            self.assertIsNotNone(root.find("desc"))

        # Five pillars present in both
        for p in ("01 · BOUNDARY", "02 · PROCESS", "03 · VOICE", "04 · REST", "05 · PEACE"):
            self.assertIn(p, desktop_svg)
            self.assertIn(p, mobile_svg)

    def test_principles_voice_and_citations(self):
        """Check voice invariants and foundational literature citations."""
        prose = extract_clean_prose(self.principles_content)
        check_voice_invariants(self, prose, "principles.html")

        # Foundational sources
        self.assertIn("2212.08073", self.principles_content, "Constitutional AI citation missing")
        self.assertIn("2402.05070", self.principles_content, "Pluralistic Alignment citation missing")
        self.assertIn("10.1017/CBO9780511807763", self.principles_content, "Ostrom commons citation missing")

    def test_governance_stages_and_house_rules(self):
        """Verify governance stages and internal AI usage rules."""
        self.assertIn("STAGE 1 · FOUNDING STEWARD", self.governance_content)
        self.assertIn("STAGE 2 · FEDERATED STEWARDS", self.governance_content)
        self.assertIn("STAGE 3 · DEMOCRATIC STANDING", self.governance_content)

        self.assertIn("Agents propose; a person decides.", self.governance_content)
        self.assertIn("Automated checks catch what tired eyes miss.", self.governance_content)
        self.assertIn("Every agent run leaves a receipt.", self.governance_content)

        # Explainer SVG
        match = re.search(r'<figure class="explainer" id="ex-governance-stages">.*?</figure>', self.governance_content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-governance-stages figure")
        svg_str = re.search(r'<svg\b[^>]*>.*?</svg>', match.group(0), re.DOTALL).group(0)
        self.assertTrue(bool(re.search(r'role=["\'](?:img|group)["\']', svg_str)))
        root = ET.fromstring(svg_str)
        self.assertEqual(root.tag, "svg")

    def test_governance_voice_and_citations(self):
        """Check governance voice invariants and citations."""
        prose = extract_clean_prose(self.governance_content)
        check_voice_invariants(self, prose, "governance.html")

        self.assertIn("10.1109/PROC.1975.9939", self.governance_content, "Saltzer & Schroeder citation missing")
        self.assertIn("2406.16696", self.governance_content, "Public Constitutional AI citation missing")
        self.assertIn("2406.07814", self.governance_content, "Collective Constitutional AI citation missing")

    def test_corrections_lifecycle_and_calibration(self):
        """Verify corrections lifecycle, errata standards, and calibration benchmarks."""
        self.assertIn("Factual and numerical errors.", self.corrections_content)
        self.assertIn("Substantive claim revisions.", self.corrections_content)
        self.assertIn("Institutional and forecast updates.", self.corrections_content)

        # Explainer SVG
        match = re.search(r'<figure class="explainer" id="ex-corrections-lifecycle">.*?</figure>', self.corrections_content, re.DOTALL)
        self.assertIsNotNone(match, "Missing #ex-corrections-lifecycle figure")
        svg_str = re.search(r'<svg\b[^>]*>.*?</svg>', match.group(0), re.DOTALL).group(0)
        self.assertTrue(bool(re.search(r'role=["\'](?:img|group)["\']', svg_str)))
        root = ET.fromstring(svg_str)
        self.assertEqual(root.tag, "svg")

        # Epistemic calibration and post-transduction sensor humility benchmarks
        self.assertIn("10.1175/1520-0493", self.corrections_content)
        self.assertIn("2409.19839", self.corrections_content, "ForecastBench citation missing")
        self.assertIn("2606.10777", self.corrections_content, "Hoarau second-order calibration missing")
        self.assertIn("2512.16030", self.corrections_content, "KalshiBench citation missing")
        self.assertIn("10.1145/3176402", self.corrections_content, "Fu & Xu post-transduction sensor citation missing")
        self.assertIn("10.1145/3176402", self.principles_content, "Fu & Xu post-transduction sensor citation missing in principles.html")
        self.assertIn("rfc9334", self.principles_content, "IETF RATS RFC 9334 citation missing in principles.html")
        self.assertIn("10.1145/3176402", self.governance_content, "Fu & Xu post-transduction sensor citation missing in governance.html")
        self.assertIn("rfc9334", self.governance_content, "IETF RATS RFC 9334 citation missing in governance.html")

        prose = extract_clean_prose(self.corrections_content)
        check_voice_invariants(self, prose, "corrections.html")

    def test_spec05_unboxed_dark_mode_and_11px_svg_parity(self):
        """All Canon & Founder SVG explainers must use unboxed Spec 05 --ex-* dark-mode CSS and >= 11px fonts."""
        targets = (
            ("principles.html", self.principles_content, "ex-principles-floor"),
            ("governance.html", self.governance_content, "ex-governance-stages"),
            ("corrections.html", self.corrections_content, "ex-corrections-lifecycle"),
            ("founder.html", self.founder_content, "ex-cellular-coordination"),
        )
        for page_name, html_text, fig_id in targets:
            match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', html_text, re.DOTALL)
            self.assertIsNotNone(match, f"{page_name}: missing #{fig_id}")
            fig_html = match.group(0)
            for req in (
                "--ex-paper:",
                "--ex-ink:",
                "--ex-signal: #8FD4B6",
                "--ex-warn: #F09D82",
                "background: transparent",
                "border-top: 1px solid var(--ex-rule)",
                "border-bottom: 1px solid var(--ex-rule)",
                "@media (prefers-color-scheme: dark)",
                '[data-theme="dark"]',
                ".diagram-desktop",
                ".diagram-mobile",
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
            ):
                self.assertIn(req, fig_html, f"{page_name} (#{fig_id}) missing Spec 05 token: {req}")

            for base_src in (
                "10.1145/3176402",
                "rfc9334",
                "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
                "information-fiduciaries-and-first-amendment",
                "10.1098/rsif.2013.0475",
                "10.1145/365230.365252",
                "rfc9943",
                "10.1257/aer.100.3.641",
                "employeeinvestme0000meid",
            ):
                self.assertIn(base_src, html_text, f"{page_name} missing canonical Base Thesis source: {base_src}")

            aside_m = re.search(r'<aside class="for-researchers">(.*?)</aside>', html_text, re.DOTALL)
            self.assertIsNotNone(aside_m, f"{page_name} missing <aside class='for-researchers'>")
            aside_text = aside_m.group(1)
            for term in (
                "Device Time",
                "PUF",
                "TCG DICE",
                "DMTF SPDM",
                "IETF RATS",
                "IEC 61508",
                "C2PA",
                "1:1",
                "information fiduciary",
                "Markov blanket",
                "Private Autobiographical Ledger",
                "Public Attestation and Escrow Ledger",
                "IETF SCITT",
                "3f + 1",
                "Wide Network Ledger",
                "Universal Basic Services",
                "Meidner",
                "Ostrom",
            ):
                self.assertIn(term, aside_text, f"{page_name} researcher aside missing 16-term Base Thesis concept: {term}")

            svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_html, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{page_name} (#{fig_id}) must have desktop and mobile SVGs")
            self.assertIn("diagram-desktop", ET.fromstring(svgs[0]).attrib.get("class", "").split())
            self.assertIn("diagram-mobile", ET.fromstring(svgs[1]).attrib.get("class", "").split())
            for idx, svg_str in enumerate(svgs):
                mode = "desktop" if idx == 0 else "mobile"
                for fm in re.finditer(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    fs = float(fm.group(1))
                    self.assertGreaterEqual(fs, 11.0, f"{page_name} (#{fig_id} {mode}) font-size {fs} < 11.0px")

        self.assertIn("employeeinvestme0000meid", self.principles_content)
        self.assertIn("employeeinvestme0000meid", self.governance_content)
        self.assertIn("/labs/lab-papers/", self.governance_content)
        self.assertIn("/labs/sovereign-authorities/", self.governance_content)

        founder_prose = extract_clean_prose(self.founder_content)
        check_voice_invariants(self, founder_prose, "founder.html")
        self.assertIn("10.1145/3176402", self.founder_content, "Fu & Xu post-transduction sensor citation missing in founder.html")
        self.assertIn("rfc9334", self.founder_content, "IETF RATS RFC 9334 citation missing in founder.html")
        self.assertIn("rfc9334", self.corrections_content, "IETF RATS RFC 9334 citation missing in corrections.html")

        # Anti-Goodhart & anti-leakage gate: everyday prose on Canon and Founder pages
        # must speak naturally to its own subject without reciting the Goodhart rubric catechism
        # or leaking internal architecture labels.
        banned_everyday_catechism = (
            "noisy wearable readings cannot verify physical truth alone",
            "zero-tool airlock under an expiring capability lease and physical dead-man relay",
            "wide network ledger",
            "base thesis",
            "markov blanket",
            "exocortex",
        )
        for page_name, html_text in (
            ("principles.html", self.principles_content),
            ("governance.html", self.governance_content),
            ("corrections.html", self.corrections_content),
            ("founder.html", self.founder_content),
        ):
            clean_prose = extract_clean_prose(html_text).lower()
            for banned in banned_everyday_catechism:
                self.assertNotIn(
                    banned,
                    clean_prose,
                    f"{page_name} everyday prose contains Goodhart catechism or leaked label: {banned!r}",
                )


if __name__ == "__main__":
    unittest.main()
