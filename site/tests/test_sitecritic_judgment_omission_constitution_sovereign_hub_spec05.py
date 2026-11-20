#!/usr/bin/env python3
"""Unit tests for Spec 05 SVG height-auto removal, 32-term five-primitive Base Thesis grounding,
zero-contrast everyday prose, and 14-paper Sovereign Governance Hub card coverage across:
- site/content/blog/why-an-assistant-that-always-agrees-weakens-your-judgment.html
- site/content/blog/why-autonomous-agents-lie-by-omission.html
- site/content/blog/why-rules-need-blueprints-before-code.html
- site/content/about/constitution.html
- site/content/labs/sovereign-papers/index.html
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

PAGE_CASES = (
    ("blog/why-an-assistant-that-always-agrees-weakens-your-judgment.html", "ex-fiduciary-pushback-and-memory-gate"),
    ("blog/why-autonomous-agents-lie-by-omission.html", "ex-agent-fraud-omission"),
    ("blog/why-rules-need-blueprints-before-code.html", "ex-artifact-models"),
    ("about/constitution.html", "ex-constitutional-stack"),
    ("labs/sovereign-papers/index.html", "ex-sp-hub-blueprint"),
)

REQUIRED_RESEARCHER_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "C2PA",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "IETF SCITT",
    "RFC 9943",
    "3f + 1",
    "Wide Network Ledger",
    "Universal Basic Services",
    "Meidner",
    "Ostrom",
    "Stodder",
    "Meluso",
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
    "Primitive 5",
)


class SitecriticJudgmentOmissionConstitutionSovereignHubSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in PAGE_CASES:
            path = CONTENT_DIR / rel_path
            assert path.exists(), f"Missing content file: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_zero_svg_height_auto_and_spec05_responsive_dark_mode_parity(self) -> None:
        """All five pages must have zero <svg ... height='auto'> attributes (eliminating Chromium
        SVG length console errors), define prefers-color-scheme: dark and [data-theme='dark']
        #8FD4B6/#F09D82 contrast tokens, and provide desktop + mobile SVGs with >= 11px text
        and <= 310px mobile text bounds."""
        for rel_path, fig_id in PAGE_CASES:
            text = self.texts[rel_path]
            self.assertIsNone(
                re.search(r'<svg\b[^>]*\bheight=["\']auto["\']', text),
                f"{rel_path} still contains invalid <svg height='auto'> attribute",
            )
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(0)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn('[data-theme="dark"]', fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn("diagram-desktop", fig_content)
            self.assertIn("diagram-mobile", fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11").replace("px", ""))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound ({right_edge:.1f})",
                )

    def test_thirty_two_term_five_primitive_base_thesis_grounding_and_anti_leak_gate(self) -> None:
        """All five pages must disclose all 32 canonical five-primitive Base Thesis terms inside
        <aside class='for-researchers'> while keeping everyday body prose free of leaked internal terms."""
        for rel_path, _ in PAGE_CASES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} missing <aside class='for-researchers'>")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_RESEARCHER_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_zero_contrast_prose_and_sentence_length_invariants(self) -> None:
        """All five pages must contain zero 'rather than' or 'instead of' negative contrast constructions
        and zero em-dashes in everyday body prose, with median sentence length <= 20 words and max <= 35."""
        for rel_path, _ in PAGE_CASES:
            text = self.texts[rel_path]
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")
            self.assertNotIn("rather than", body_no_aside.lower(), f"{rel_path} contains 'rather than'")
            self.assertNotIn("instead of", body_no_aside.lower(), f"{rel_path} contains 'instead of'")

            ps = re.findall(r"<p\b[^>]*>(.*?)</p>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                if "lp-sec-kicker" in p:
                    continue
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")

    def test_sovereign_papers_hub_features_all_fourteen_live_dossier_cards(self) -> None:
        """labs/sovereign-papers/index.html must provide dedicated .lp-hub-card entries and
        .lp-paper-btn links for all 14 live sovereign and multilateral governance papers."""
        sp_html = self.texts["labs/sovereign-papers/index.html"]
        expected_fourteen_slugs = (
            "united-states",
            "china",
            "european-union",
            "united-kingdom",
            "canada",
            "japan",
            "india",
            "switzerland",
            "nordic-baltic",
            "un-multilateral",
            "in-aisi-network",
            "council-of-europe",
            "ilo-tripartite",
            "ietf-w3c-c2pa",
        )
        for slug in expected_fourteen_slugs:
            self.assertIn(
                f'id="card-{slug}"',
                sp_html,
                f"sovereign-papers/index.html missing hub card #card-{slug}",
            )
            route = f"/labs/sovereign-papers/{slug}/"
            self.assertIn(
                f'href="{route}"',
                sp_html,
                f"sovereign-papers/index.html missing link to {route}",
            )
            self.assertTrue(
                (CONTENT_DIR / "labs" / "sovereign-papers" / f"{slug}.html").exists(),
                f"Missing sovereign paper file for {slug}",
            )


if __name__ == "__main__":
    unittest.main()
