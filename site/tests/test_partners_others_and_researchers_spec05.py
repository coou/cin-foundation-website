"""Tests for Spec 05 mobile/dark-mode SVG parity, anti-leakage, and five-primitive
Base Thesis standards-body credits on /about/others/ and /get-involved/researchers/."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"

PAGE_CASES = (
    ("about/others.html", "ex-connected-rooms"),
    ("get-involved/researchers.html", "ex-research-agenda"),
)

REQUIRED_BASE_THESIS_TERMS = (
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
    "1:1",
    "information fiduciary",
    "Markov blanket",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "IETF SCITT",
    "3f + 1",
    "Wide Network Ledger",
    "Universal Basic Services",
    "Meidner",
    "Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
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
    "landscape",
)


def _extract_visible_prose(raw_html: str) -> str:
    body = raw_html.split("---\n", 2)[2]
    body = re.sub(
        r"<(style|script|figure|svg|aside|section|h[1-6])[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.DOTALL | re.IGNORECASE,
    )
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", body).strip()


class PartnersOthersAndResearchersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in PAGE_CASES
        }

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self) -> None:
        """Both pages must define prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6 and #F09D82 tokens, pair .diagram-desktop with .diagram-mobile SVGs,
        and keep all SVG text >= 11px."""
        for rel_path, fig_id in PAGE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(fig_m, f"Missing figure #{fig_id} in {rel_path}")
            fig_html = fig_m.group(0)

            for token in (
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
                self.assertIn(token, raw, f"{rel_path} missing Spec 05 token: {token}")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} (#{fig_id}) must contain desktop + mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                for elem in root.iter():
                    if elem.tag.split("}")[-1] == "text":
                        fs = elem.attrib.get("font-size")
                        if fs is not None:
                            self.assertGreaterEqual(
                                float(fs.replace("px", "")),
                                11.0,
                                f"{rel_path} has SVG <text> below 11px: {fs}",
                            )

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")

    def test_base_thesis_standards_credit_grounding_and_anti_leak_gate(self) -> None:
        """Both pages must credit all canonical five-primitive Base Thesis terms and
        standards bodies inside <aside class='for-researchers'> while keeping body prose clean."""
        for rel_path, _ in PAGE_CASES:
            raw = self.texts[rel_path]
            asides = re.findall(
                r'<aside class="for-researchers">(.*?)</aside>',
                raw,
                flags=re.DOTALL,
            )
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} missing <aside class='for-researchers'>")
            combined_asides = "\n".join(asides)
            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term, combined_asides, f"{rel_path} researcher aside missing '{term}'")

            body_only = _extract_visible_prose(raw)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into body prose")

    def test_zero_humanizer_tells_and_sentence_length_bounds(self) -> None:
        """Public body prose must have zero stock AI words and median sentence length <= 22 words."""
        for rel_path, _ in PAGE_CASES:
            prose = _extract_visible_prose(self.texts[rel_path])
            lower = prose.lower()
            for word in FORBIDDEN_HUMANIZER_WORDS:
                self.assertNotRegex(
                    lower,
                    rf"\b{re.escape(word)}\b",
                    f"{rel_path} contains stock AI word '{word}'",
                )
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", prose) if s.strip()]
            word_counts = [len(re.findall(r"\b\w+(?:['’-]\w+)*\b", s)) for s in sentences]
            self.assertLessEqual(
                statistics.median(word_counts),
                22.0,
                f"{rel_path} median sentence length > 22 words",
            )


if __name__ == "__main__":
    unittest.main()
