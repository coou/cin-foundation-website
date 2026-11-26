#!/usr/bin/env python3
"""Deterministic regression suite for Sitecritic UX, topology, and Spec 05 mobile/light-toggle
audit across ten 100%-conflict-free cintnet.org routes (D-2379):
1. Heals all seven non-blog chrome-only islands by wiring the six Cohort B independent
   red-team safety-institute dossiers (/labs/safety-papers/{metr,arc,redwood-research,
   apollo-research,far-ai,palisade-research}/) and /labs/simulations/ into /labs/cin-evals/
   content-body navigation.
2. Enforces <= 308px Spec 05 mobile SVG viewBox and card bounds plus distinct non-repeating
   front-matter ledes across all six safety-institute technical papers.
3. Fixes unguarded @media (prefers-color-scheme: dark) Light-Mode toggle overrides via
   :root:not([data-theme="light"]) and <= 310px mobile SVG viewBox bounds across
   blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html,
   blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html, and labs/simulations.html.
"""

from __future__ import annotations

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"

SAFETY_SLUGS: tuple[str, ...] = (
    "metr",
    "arc",
    "redwood-research",
    "apollo-research",
    "far-ai",
    "palisade-research",
)

LIGHT_TOGGLE_PAGES: tuple[str, ...] = (
    "labs/cin-evals.html",
    "labs/simulations.html",
    "blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html",
    "blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html",
)

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "analog hole",
    "Tulving",
    "1:1",
    "Extended Mind",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
    "Ostrom",
)


class SitecriticSafetyTopologyAndLightToggleSpec05Tests(unittest.TestCase):
    def test_cin_evals_bridges_all_six_safety_papers_and_simulations(self) -> None:
        cin_evals = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        self.assertIn('id="ce-safety-papers-heading"', cin_evals)
        for slug in SAFETY_SLUGS:
            self.assertIn(f'href="/labs/safety-papers/{slug}/"', cin_evals)
        self.assertIn('href="/labs/simulations/"', cin_evals)

        home_html = (CONTENT_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/labs/cin-evals/"', home_html)

    def test_six_safety_papers_enforce_308px_mobile_bounds_and_distinct_ledes(self) -> None:
        for slug in SAFETY_SLUGS:
            with self.subTest(slug=slug):
                raw = (CONTENT_DIR / "labs" / "safety-papers" / f"{slug}.html").read_text(encoding="utf-8")
                _, fm, body = raw.split("---", 2)
                lede_m = re.search(r"^lede:\s*(.+)$", fm, flags=re.M)
                takeaway_m = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
                self.assertIsNotNone(lede_m)
                self.assertIsNotNone(takeaway_m)
                lede = lede_m.group(1).strip().strip('"')
                takeaway = takeaway_m.group(1).strip().strip('"')
                self.assertNotEqual(lede, takeaway, f"{slug}: lede repeats takeaway verbatim")

                first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
                self.assertIsNotNone(first_p)
                first_p_plain = re.sub(r"<[^>]+>", "", first_p.group(1)).strip()
                self.assertTrue(first_p_plain.startswith(takeaway))
                self.assertFalse(first_p_plain.startswith(lede))

                mob_m = re.search(
                    r'<svg\b[^>]*class=["\'][^"\']*diagram-mobile[^"\']*["\'][^>]*>.*?</svg>',
                    raw,
                    flags=re.S,
                )
                self.assertIsNotNone(mob_m)
                svg_str = mob_m.group(0)
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                vb = [float(x) for x in root.attrib["viewBox"].split()]
                self.assertLessEqual(vb[2], 308.0, f"{slug} mobile viewBox width {vb[2]} > 308px")
                for rect_el in (el for el in root.iter() if el.tag.endswith("rect")):
                    rx = float(rect_el.attrib.get("x", "0"))
                    rw = float(rect_el.attrib.get("width", "0"))
                    self.assertLessEqual(rx + rw, 308.0, f"{slug} mobile rect overflows 308px")

    def test_light_toggle_safe_dark_mode_and_310px_mobile_bounds(self) -> None:
        for rel in LIGHT_TOGGLE_PAGES:
            with self.subTest(page=rel):
                raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
                self.assertIn(':root:not([data-theme="light"])', raw)
                for media_m in re.finditer(
                    r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)\s*\{(.*?)\n\s*\}",
                    raw,
                    flags=re.S,
                ):
                    block = media_m.group(1)
                    self.assertIn(':root:not([data-theme="light"])', block)

                for mob_m in re.finditer(
                    r'<svg\b[^>]*class=["\'][^"\']*diagram-mobile[^"\']*["\'][^>]*>.*?</svg>',
                    raw,
                    flags=re.S,
                ):
                    svg_str = mob_m.group(0)
                    xml_src = (
                        svg_str
                        if "xmlns=" in svg_str
                        else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                    )
                    root = ET.fromstring(xml_src)
                    vb = [float(x) for x in root.attrib["viewBox"].split()]
                    self.assertLessEqual(vb[2], 310.0, f"{rel} mobile viewBox width {vb[2]} > 310px")

                asides = re.findall(
                    r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                    raw,
                    flags=re.S,
                )
                self.assertTrue(asides, f"{rel} missing researcher aside")
                joined = "\n".join(asides)
                for term in REQUIRED_BASE_THESIS_TERMS:
                    self.assertIn(term.lower(), joined.lower(), f"{rel} missing Base Thesis term {term!r}")


if __name__ == "__main__":
    unittest.main()
