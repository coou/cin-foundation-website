#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity, 16-term five-primitive Base Thesis grounding,
pure-DOM data-payload delivery, and zero-contrast everyday prose across the five Lab & Sovereign Paper Hubs,
Overlays Workbenches, and Institutional Atlas pages (D-2014)."""

import html
import json
from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parent.parent
LABS_DIR = SITE_ROOT / "content" / "labs"
JS_DIR = SITE_ROOT / "assets" / "js"

HUB_CASES = (
    ("lab-papers/index.html", "ex-lp-hub-blueprint", "lp-roster-table"),
    ("sovereign-papers/index.html", "ex-sp-hub-blueprint", "MUL-01"),
    ("lab-overlays.html", "ex-lab-overlays-topology", "lo-domain-rail"),
    ("sovereign-authorities.html", "ex-sovereign-authorities-topology", "sa-axis-bar"),
    ("institutions.html", "ex-institutions-overview", "ia-comparator"),
)


class PublisherLabSovereignHubsAndWorkbenchesSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for rel_path, _, _ in HUB_CASES:
            path = LABS_DIR / rel_path
            assert path.exists(), f"Missing hub or workbench page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All five hub and workbench figures must define both prefers-color-scheme: dark and [data-theme='dark']
        #8FD4B6/#F09D82 contrast tokens, unboxed transparent framing, left-aligned figcaption,
        dual .diagram-desktop + .diagram-mobile SVGs with role='img', <title>, <desc>,
        font-size >= 11px, < 28 text nodes per SVG, and mobile text right_edge <= 310px."""
        for rel_path, fig_id, marker in HUB_CASES:
            text = self.texts[rel_path]
            self.assertIn(marker, text, f"{rel_path} missing {marker}")
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn('[data-theme="dark"]', fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn("text-align: left", fig_content)
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img")
                self.assertIsNotNone(root.find("title"))
                self.assertIsNotNone(root.find("desc"))
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG exceeds 27 text nodes")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        """Each page's <aside class='for-researchers'> blocks must reference all canonical
        five-primitive Base Thesis terms while keeping everyday body prose free of leaked internal labels."""
        required_researcher_terms = (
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
        forbidden_body_leaks = (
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
        for rel_path, _, _ in HUB_CASES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must have at least 1 researcher aside")
            aside_combined = "\n".join(asides)
            for term in required_researcher_terms:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<div id="[a-z-]+-data" hidden data-payload="[^"]*"></div>', "", body_only)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_voice_humanizer_and_pure_dom_data_payloads(self):
        """All five pages must have zero negative contrasts ('instead of', 'rather than'),
        zero em-dashes, paragraph median <= 20 words, max <= 35 words, and valid static data-payload bundles."""
        for rel_path, _, _ in HUB_CASES:
            text = self.texts[rel_path]
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            body_no_aside = re.sub(r'<div id="[a-z-]+-data" hidden data-payload="[^"]*"></div>', " ", body_no_aside)
            self.assertNotIn("<script", body_no_aside.lower(), f"{rel_path} contains inline <script> tag")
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

        payload_expectations = (
            ("institutions.html", "institutions-atlas-data", "institutions-atlas.js", 348),
            ("lab-overlays.html", "lab-overlays-data", "lab-overlays.js", 93),
            ("sovereign-authorities.html", "sovereign-authorities-data", "sovereign-authorities.js", 30),
        )
        for rel_path, div_id, js_name, expected_count in payload_expectations:
            text = self.texts[rel_path]
            m = re.search(rf'<div id="{div_id}" hidden data-payload="([^"]+)"></div>', text)
            self.assertIsNotNone(m, f"{rel_path} missing #{div_id} data-payload div")
            parsed = json.loads(html.unescape(m.group(1)))
            items = parsed if isinstance(parsed, list) else parsed.get("entities", [])
            self.assertEqual(len(items), expected_count, f"{rel_path} expected {expected_count} entities")

            js_txt = (JS_DIR / js_name).read_text(encoding="utf-8")
            self.assertIn("data-payload", js_txt)
            self.assertNotIn("innerHTML", js_txt)
            self.assertNotIn("outerHTML", js_txt)
            self.assertNotIn("fetch(", js_txt)

    def test_hub_paper_links_resolve_to_live_routes_without_self_anchors(self):
        """All 12 flagship lab paper cards and all 8 flagship sovereign paper cards must link directly
        to their real paper routes (/labs/lab-papers/<slug>/ and /labs/sovereign-papers/<slug>/)
        and never use dead self-anchor href='.../#card-' links on .lp-paper-btn or headings."""
        expected_lab_slugs = (
            "openai",
            "anthropic",
            "google-deepmind",
            "safe-superintelligence",
            "meta-ai",
            "deepseek",
            "alibaba-qwen",
            "mistral-ai",
            "physical-intelligence",
            "world-labs",
            "ami-labs",
            "verses-ai",
        )
        lp_html = self.texts["lab-papers/index.html"]
        self.assertNotIn("/#card-", lp_html, "lab-papers/index.html contains dead /#card- self-anchor link")
        for btn_href in re.findall(r'<a\b[^>]*class=["\'][^"\']*lp-paper-btn[^"\']*["\'][^>]*href=["\']([^"\']+)["\']', lp_html):
            self.assertNotIn("/#card-", btn_href, f".lp-paper-btn points to self-anchor: {btn_href}")
        for slug in expected_lab_slugs:
            route = f"/labs/lab-papers/{slug}/"
            self.assertIn(f'href="{route}"', lp_html, f"lab-papers/index.html missing link to {route}")
            self.assertTrue((LABS_DIR / "lab-papers" / f"{slug}.html").exists(), f"Missing lab paper file for {slug}")

        expected_sovereign_slugs = (
            "united-states",
            "china",
            "european-union",
            "united-kingdom",
            "canada",
            "japan",
            "india",
            "un-multilateral",
        )
        sp_html = self.texts["sovereign-papers/index.html"]
        self.assertNotIn("/#card-", sp_html, "sovereign-papers/index.html contains dead /#card- self-anchor link")
        for btn_href in re.findall(r'<a\b[^>]*class=["\'][^"\']*lp-paper-btn[^"\']*["\'][^>]*href=["\']([^"\']+)["\']', sp_html):
            self.assertNotIn("/#card-", btn_href, f".lp-paper-btn points to self-anchor: {btn_href}")
        for slug in expected_sovereign_slugs:
            route = f"/labs/sovereign-papers/{slug}/"
            self.assertIn(f'href="{route}"', sp_html, f"sovereign-papers/index.html missing link to {route}")
            self.assertTrue((LABS_DIR / "sovereign-papers" / f"{slug}.html").exists(), f"Missing sovereign paper file for {slug}")


if __name__ == "__main__":
    unittest.main()
