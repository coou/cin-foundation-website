"""Deterministic Spec 05 and Base Thesis verification tests for /terms/, /cookies/, and /contact/ (D-1959)."""
from __future__ import annotations

import pathlib
import re
import statistics
import unittest
from xml.etree import ElementTree as ET

SITE_ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT_DIR = SITE_ROOT / "content"

PAGES = (
    ("terms.html", "ex-open-terms-boundary"),
    ("cookies.html", "ex-zero-cookie-storage"),
    ("contact.html", "ex-daylight-intake-and-errata"),
)

FORBIDDEN_LEAK_RE = re.compile(r"\b(?:Base\s+Thesis|Markov\s+[Bb]lanket|[Ee]xocortex|MMCT|L[1-5])\b")
FORBIDDEN_HUMANIZER_WORDS = (
    "delve", "tapestry", "testament", "underscore", "showcase",
    "foster", "pivotal", "intricate", "realm", "vibrant",
    "seamless", "crucial", "landscape",
)


def _strip_frontmatter_and_disclosures(raw: str) -> str:
    body = re.sub(r"^---.*?---\s*", "", raw, flags=re.DOTALL)
    body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
    body = re.sub(r'<section\b[^>]*class=["\']footnotes["\'].*?</section>', " ", body, flags=re.DOTALL)
    return body


class CanonTermsCookiesContactSpec05Tests(unittest.TestCase):
    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self) -> None:
        """All three explainers must enforce Spec 05 unboxed borders, dark-mode tokens, dual SVGs, and >= 11px text."""
        for rel_path, fig_id in PAGES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            fig_m = re.search(
                rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>.*?</figure>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"Missing figure #{fig_id} in {rel_path}")
            fig_html = fig_m.group(0)

            for req_token in (
                "background: transparent",
                "border-top: 1px solid",
                "border-bottom: 1px solid",
                "@media (prefers-color-scheme: dark)",
                '[data-theme="dark"]',
                "diagram-desktop",
                "diagram-mobile",
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(req_token, fig_html, f"{rel_path} (#{fig_id}) missing Spec 05 token: {req_token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} (#{fig_id}) must contain desktop + mobile SVGs")

            for svg_str in svgs:
                self.assertIn('role="img"', svg_str, f"{rel_path} SVG missing role='img'")
                root = ET.fromstring(svg_str)
                self.assertEqual(root.tag.split("}")[-1], "svg")

            font_sizes = [
                float(m.group(1))
                for m in re.finditer(r"font-size\s*[:=]\s*[\"']?(\d+(?:\.\d+)?)(?:px)?", fig_html)
            ]
            sub_11 = [fs for fs in font_sizes if 5.0 < fs < 11.0]
            self.assertEqual(sub_11, [], f"{rel_path} (#{fig_id}) has sub-11px font sizes: {sub_11}")

            mobile_svg = svgs[1]
            self.assertIn('class="diagram-mobile"', mobile_svg)
            mobile_root = ET.fromstring(mobile_svg)
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")

            for elem in mobile_root.iter():
                tag = elem.tag.split("}")[-1]
                if tag == "rect":
                    w = float(elem.attrib.get("width", "0"))
                    self.assertLessEqual(w, 310.0, f"{rel_path} mobile SVG rect width {w} > 310px")
                elif tag == "text":
                    content = (elem.text or "").strip()
                    if not content:
                        continue
                    x = float(elem.attrib.get("x", "0"))
                    fs = float(elem.attrib.get("font-size", "11"))
                    anchor = elem.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.58)
                    right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                    )

    def test_base_thesis_five_primitive_researcher_disclosures_and_anti_leak_gate(self) -> None:
        """All three pages must ground researcher disclosures and footnotes in CIN's five-primitive Base Thesis."""
        for rel_path, _ in PAGES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            asides = re.findall(r'<aside class="for-researchers">.*?</aside>', raw, flags=re.DOTALL)
            self.assertTrue(asides, f"{rel_path} missing <aside class='for-researchers'>")
            joined_asides = " ".join(asides)

            for term in (
                "Device Time",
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
                "Wide Network Ledger",
                "Universal Basic Services",
                "Meidner",
                "Ostrom",
            ):
                self.assertIn(term, joined_asides, f"{rel_path} researcher disclosures missing '{term}'")

            for src in (
                "10.1145/3176402",
                "rfc9334",
                "c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html",
                "information-fiduciaries-and-first-amendment",
                "10.1098/rsif.2013.0475",
                "10.1145/365230.365252",
                "rfc9943",
                "employeeinvestme0000meid",
                "10.1257/aer.100.3.641",
            ):
                self.assertIn(src, raw, f"{rel_path} footnotes missing canonical Base Thesis source '{src}'")

            visible_body = _strip_frontmatter_and_disclosures(raw)
            self.assertIsNone(
                FORBIDDEN_LEAK_RE.search(visible_body),
                f"{rel_path} leaked internal architecture label into everyday prose",
            )

    def test_plain_language_sentence_lengths_and_humanizer_invariants(self) -> None:
        """Everyday prose across all three pages must stay <= 22 words median, <= 35 words max, and zero em-dashes."""
        for rel_path, _ in PAGES:
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            body = _strip_frontmatter_and_disclosures(raw)
            body = re.sub(r"</(h[1-6]|p|li|div|figcaption)>", ". ", body)
            text = re.sub(r"<[^>]+>", " ", body)
            text = re.sub(r"\s+", " ", text).strip()

            self.assertNotIn("—", text, f"{rel_path} body prose contains em-dash")
            lower = text.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertIsNone(
                    re.search(rf"\b{word}\b", lower),
                    f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                )

            sentences = [
                s.strip()
                for s in re.split(r'[.?!]["\u2019\u201d\')\]]*(?:\s+|$)', text)
                if len(s.strip().split()) > 2
            ]
            self.assertGreater(len(sentences), 8, f"{rel_path} has too few sentences")
            lengths = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel_path} median > 22 words")
            self.assertLessEqual(max(lengths), 35, f"{rel_path} max sentence > 35 words")


if __name__ == "__main__":
    unittest.main()
