#!/usr/bin/env python3
"""Deterministic regression suite for Spec 05 mobile/dark-mode SVG parity,
directional mobile stage connectors, claim-first openings, zero negative contrasts,
and 38+14-term / 9-citation Base Thesis grounding across eleven cintnet.org pages (D-2290):
- site/content/index.html (#ex-three-questions)
- site/content/blog/index.html (#ex-blog-reading-map)
- site/content/vision.html (#ex-five-proposals)
- site/content/labs/index.html (#ex-sandbox-safety)
- site/content/support.html (#ex-support-safeguards)
- site/content/blog/who-is-actually-acting.html (#ex-action-receipt)
- site/content/blog/why-signing-an-agent-handoff-is-not-enough.html (#ex-handoff-extraction-airlock)
- site/content/blog/why-a-checked-proof-can-still-solve-the-wrong-problem.html (#ex-proof-specification-gap)
- site/content/blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html (#ex-scoped-memory-resolution)
- site/content/blog/why-your-assistant-must-pin-your-allergies-and-fence-its-suggestions.html (#ex-pinned-rules-and-fences)
- site/content/blog/why-your-assistant-should-test-its-advice-in-a-local-notebook.html (#ex-local-hypothesis-vault)
"""
from __future__ import annotations

import pathlib
import re
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parent.parent
CONTENT_DIR = SITE_DIR / "content"

DUAL_SVG_CASES: tuple[tuple[str, str], ...] = (
    ("index.html", "ex-three-questions"),
    ("blog/index.html", "ex-blog-reading-map"),
    ("vision.html", "ex-five-proposals"),
    ("labs/index.html", "ex-sandbox-safety"),
    ("support.html", "ex-support-safeguards"),
    ("blog/who-is-actually-acting.html", "ex-action-receipt"),
    ("blog/why-signing-an-agent-handoff-is-not-enough.html", "ex-handoff-extraction-airlock"),
    ("blog/why-a-checked-proof-can-still-solve-the-wrong-problem.html", "ex-proof-translation-gap"),
    ("blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html", "ex-scoped-memory-resolution"),
    ("blog/why-your-assistant-must-pin-your-allergies-and-fence-its-suggestions.html", "ex-pinned-rules-and-fences"),
    ("blog/why-your-assistant-should-test-its-advice-in-a-local-notebook.html", "ex-local-hypothesis-vault"),
)

ALL_ELEVEN_PAGES: tuple[str, ...] = tuple(rel for rel, _ in DUAL_SVG_CASES)

REQUIRED_PRIMITIVE_TERMS: tuple[str, ...] = (
    "egocentric",
    "sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "data diode",
    "IEC 61508",
    "dead-man",
    "transduction realism",
    "analog hole",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "Extended Mind",
    "monogamous",
    "personal cognitive model",
    "exocortex",
    "information fiduciary",
    "Good Regulator",
    "do(x)",
    "Markov blanket",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "zero-knowledge",
    "IETF SCITT",
    "Object-Capability",
    "Byzantine",
    "polycentric",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "mutual credit",
    "Meidner",
    "frontier-lab overlays",
    "Ostrom",
)

REQUIRED_CITATIONS: tuple[str, ...] = (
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

REQUIRED_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
)


class SitecriticHomepageBlogVisionLabsSupportSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel in ALL_ELEVEN_PAGES
        }

    def test_claim_first_openings_and_zero_negative_contrasts(self) -> None:
        for rel in ALL_ELEVEN_PAGES:
            raw = self.texts[rel]
            _, fm, body = raw.split("---", 2)
            m_tk = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(m_tk, f"{rel} missing takeaway front matter")
            takeaway = m_tk.group(1).strip()

            m_fp = re.search(
                r'<p(?:\s+class="(?:lede[^"]*|big)")?>(.*?)</p>', body, flags=re.S
            )
            self.assertIsNotNone(m_fp, f"{rel} missing opening <p>")
            first_p = re.sub(r"<[^>]+>", "", m_fp.group(1)).strip()
            self.assertTrue(
                first_p.startswith(takeaway[:45]),
                f"{rel} opening paragraph must begin with takeaway claim: {first_p[:70]!r}",
            )

            no_script = re.sub(r"<script\b[^>]*>.*?</script>", " ", body, flags=re.S)
            self.assertIsNone(
                re.search(r"\b(?:instead of|rather than|not only|not merely)\b", no_script, flags=re.I),
                f"{rel} contains negative contrast construction",
            )

        self.assertIn("43 AI labs and 50 safety groups", self.texts["index.html"])
        self.assertNotIn("40 AI labs and 50 safety groups", self.texts["index.html"])

    def test_spec05_unboxed_dark_mode_and_dual_svgs_with_directional_connectors(self) -> None:
        for rel, fig_id in DUAL_SVG_CASES:
            raw = self.texts[rel]
            m_fig = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(m_fig, f"{rel} missing figure#{fig_id}")
            fig = m_fig.group(1)

            self.assertIn("background: transparent", fig, f"{rel} #{fig_id} must be unboxed")
            self.assertIn("prefers-color-scheme: dark", fig, f"{rel} #{fig_id} missing prefers-color-scheme: dark")
            self.assertIn(':root[data-theme="dark"]', fig, f"{rel} #{fig_id} missing :root[data-theme='dark']")
            self.assertIn("#8FD4B6", fig, f"{rel} #{fig_id} missing #8FD4B6 dark-mode signal token")
            self.assertIn("#F09D82", fig, f"{rel} #{fig_id} missing #F09D82 dark-mode warn token")
            self.assertIn("diagram-desktop", fig, f"{rel} #{fig_id} missing .diagram-desktop")
            self.assertIn("diagram-mobile", fig, f"{rel} #{fig_id} missing .diagram-mobile")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel} #{fig_id} must provide desktop and mobile SVGs")

            for view_name, svg_str in (("desktop", svgs[0]), ("mobile", svgs[1])):
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                self.assertIn(root.attrib.get("role"), ("img", "group"), f"{rel} #{fig_id} {view_name} missing role")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs),
                        11.0,
                        f"{rel} #{fig_id} {view_name} has font-size {fs} < 11px",
                    )

            mobile_xml = (
                svgs[1]
                if "xmlns=" in svgs[1]
                else svgs[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
            )
            mobile_root = ET.fromstring(mobile_xml)
            lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(
                len(lines), 3, f"{rel} #{fig_id} mobile diagram must have >= 3 <line> connectors"
            )
            self.assertGreaterEqual(
                len(polys), 3, f"{rel} #{fig_id} mobile diagram must have >= 3 <polygon> arrowheads"
            )

    def test_all_eleven_pages_anchor_38_terms_9_citations_and_8_canonical_urls(self) -> None:
        for rel in ALL_ELEVEN_PAGES:
            raw = self.texts[rel]
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked 'Base Thesis' label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel} missing <aside class='for-researchers'>")
            combined = "\n".join(asides)

            for term in REQUIRED_PRIMITIVE_TERMS:
                self.assertIn(
                    term.lower(),
                    combined.lower(),
                    f"{rel} researcher aside missing primitive term {term!r}",
                )
            for cite in REQUIRED_CITATIONS:
                self.assertIn(
                    cite,
                    combined,
                    f"{rel} researcher aside missing canonical citation {cite!r}",
                )

            m_fn = re.search(r'<section class="footnotes">(.*?)</section>', raw, flags=re.S)
            self.assertIsNotNone(m_fn, f"{rel} missing <section class='footnotes'>")
            fn_html = m_fn.group(1)
            for url_tok in REQUIRED_SOURCE_URLS:
                self.assertIn(
                    url_tok,
                    fn_html,
                    f"{rel} footnotes missing canonical Base Thesis URL {url_tok!r}",
                )


if __name__ == "__main__":
    unittest.main()
