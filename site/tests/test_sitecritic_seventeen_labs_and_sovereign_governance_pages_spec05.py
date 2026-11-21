#!/usr/bin/env python3
"""Unit tests for Spec 05 :root[data-theme='dark'] and mobile SVG parity, directional
mobile stage connectors, claim-first takeaway lede openings, zero-contrast prose and
interactive payloads, and 38+14-term five-primitive Base Thesis grounding across 17
Labs atlas, overlay, and Sovereign Governance pages (D-2154)."""

from pathlib import Path
import html
import json
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

TARGET_PAGES = (
    ("labs/institutions.html", "ex-institutions-overview"),
    ("labs/lab-overlays.html", "ex-lab-overlays-topology"),
    ("labs/sovereign-authorities.html", "ex-sovereign-authorities-topology"),
    ("labs/sovereign-papers/index.html", "ex-sp-hub-blueprint"),
    ("labs/sovereign-papers/united-states.html", "ex-sp-united-states"),
    ("labs/sovereign-papers/european-union.html", "ex-sp-european-union"),
    ("labs/sovereign-papers/united-kingdom.html", "ex-sp-united-kingdom"),
    ("labs/sovereign-papers/canada.html", "ex-sp-canada"),
    ("labs/sovereign-papers/china.html", "ex-sp-china"),
    ("labs/sovereign-papers/india.html", "ex-sp-india"),
    ("labs/sovereign-papers/japan.html", "ex-sp-japan"),
    ("labs/sovereign-papers/australia.html", "ex-sp-australia"),
    ("labs/sovereign-papers/brazil.html", "ex-sp-brazil"),
    ("labs/sovereign-papers/france.html", "ex-sp-france"),
    ("labs/sovereign-papers/israel.html", "ex-sp-israel"),
    ("labs/sovereign-papers/taiwan.html", "ex-sp-taiwan"),
    ("labs/sovereign-papers/united-arab-emirates.html", "ex-sp-united-arab-emirates"),
)

REQUIRED_38_BASE_THESIS_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Bach",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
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

FORBIDDEN_HUMANIZER_WORDS = (
    "delve",
    "tapestry",
    "testament",
    "underscore",
    "showcase",
    "foster",
    "pivotal",
    "intricate",
    "realm",
    "vibrant",
    "seamless",
    "crucial",
)


class SitecriticSeventeenLabsAndSovereignGovernancePagesSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_root_dark_mode_and_dual_responsive_svgs_with_mobile_connectors(self) -> None:
        """All 17 pages must pair :root[data-theme='dark'] with [data-theme='dark'] and
        @media (prefers-color-scheme: dark), override rect[fill='#FAF3EA'] to #221F2A,
        and provide dual desktop/mobile SVGs with directional mobile stage connectors."""
        for rel_path, fig_id in TARGET_PAGES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn(f':root[data-theme="dark"] #{fig_id}', fig_content)
            self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_content)
            self.assertIn('rect[fill="#FAF3EA"]', fig_content)
            self.assertIn("#221F2A", fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                self.assertNotIn("height", root.attrib, f"{rel_path} SVG must not carry height='auto' attribute")
                self.assertTrue([el for el in root.iter() if el.tag.split("}")[-1] == "title"])
                self.assertTrue([el for el in root.iter() if el.tag.split("}")[-1] == "desc"])
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG exceeds 27 text nodes ({len(text_nodes)})")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 3, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polys), 3, f"{rel_path} mobile SVG missing directional arrowheads")

            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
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

    def test_base_thesis_38_and_14_full_name_grounding_and_anti_leak_gate(self) -> None:
        """All 17 pages must reference all 38 canonical Base Thesis terms and all 14 full-name
        terms inside <aside class='for-researchers'> while keeping everyday body prose free of leaks."""
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must contain researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")
            for extra in REQUIRED_14_FULL_NAME_TERMS:
                self.assertIn(extra, aside_combined, f"{rel_path} researcher aside missing '{extra}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'data-payload="[^"]+"', "", body_only)
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r"<script\b.*?</script>", "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

    def test_claim_first_openings_zero_contrasts_and_sentence_length_invariants(self) -> None:
        """All 17 pages must open their lead body paragraph with the front-matter takeaway claim,
        contain zero negative contrast constructions ('instead of', 'rather than', 'not only', 'not merely'),
        preserve valid JSON data-payload attributes, and obey median <= 20w and max <= 35w."""
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.IGNORECASE)
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()

            body = re.split(r"---\r?\n", text, maxsplit=2)[2]
            if rel_path == "labs/institutions.html":
                lead_p = re.search(r'<div class="prose wrap-narrow ia-intro">\s*<p>(.*?)</p>', body, flags=re.DOTALL)
            else:
                lead_p = re.search(r'<p class="big">(.*?)</p>', body, flags=re.DOTALL)
            self.assertIsNotNone(lead_p, f"{rel_path} missing lead paragraph")
            lead_p_plain = re.sub(r"<[^>]+>", "", lead_p.group(1)).strip()
            self.assertTrue(
                lead_p_plain.startswith(takeaway[:45]),
                f"{rel_path} does not open lead paragraph with takeaway claim: {lead_p_plain[:80]}",
            )

            no_script = re.sub(r"<script\b[^>]*>.*?</script>", "", text, flags=re.DOTALL)
            self.assertIsNone(
                contrast_re.search(no_script),
                f"{rel_path} still contains negative contrast phrasing: {contrast_re.findall(no_script)}",
            )

            for payload_m in re.finditer(r'data-payload="([^"]+)"', text):
                parsed = json.loads(html.unescape(payload_m.group(1)))
                self.assertTrue(parsed, f"{rel_path} data-payload must decode to non-empty JSON")

            body_no_aside = re.sub(r"<(style|script|figure|svg|aside|table|nav|form)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                if "lp-sec-kicker" in p or "sp-sec-kicker" in p:
                    continue
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                lower = ct.lower()
                for word in FORBIDDEN_HUMANIZER_WORDS:
                    self.assertIsNone(
                        re.search(rf"\b{word}\b", lower),
                        f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                    )
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)

            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
