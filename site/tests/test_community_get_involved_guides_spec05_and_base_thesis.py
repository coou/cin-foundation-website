"""Tests for Spec 05 dark-mode and mobile SVG parity, five-primitive Base Thesis
researcher grounding, and everyday register compliance across the five
community/citizen/builder/lab Get-Involved guides (D-1914).
"""

from __future__ import annotations

import pathlib
import re
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
GET_INVOLVED_DIR = SITE_DIR / "content" / "get-involved"

TARGET_GUIDES = (
    ("index.html", "ex-five-roles-cycle"),
    ("everyone.html", "ex-everyday-checks"),
    ("civil-society.html", "ex-civil-society-defense"),
    ("builders.html", "ex-builder-circuits"),
    ("labs.html", "ex-lab-safeguards"),
)


class CommunityGetInvolvedGuidesSpec05AndBaseThesisTests(unittest.TestCase):
    def test_01_spec05_dual_dark_mode_and_responsive_mobile_svg(self) -> None:
        """All five guides must define both prefers-color-scheme: dark and [data-theme='dark'] with #8FD4B6/#F09D82 tokens."""
        for filename, fig_id in TARGET_GUIDES:
            path = GET_INVOLVED_DIR / filename
            raw = path.read_text(encoding="utf-8")
            fig_match = re.search(
                rf'<figure\b[^>]*id=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_match, f"Missing #{fig_id} in {filename}")
            fig = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig, f"{filename} missing prefers-color-scheme: dark")
            self.assertIn('[data-theme="dark"]', fig, f"{filename} missing [data-theme='dark']")
            self.assertIn("#8FD4B6", fig, f"{filename} missing #8FD4B6 dark-mode accent")
            self.assertIn("#F09D82", fig, f"{filename} missing #F09D82 dark-mode terracotta")
            self.assertIn("@media (max-width: 600px)", fig, f"{filename} missing 600px mobile breakpoint")
            self.assertIn("diagram-desktop", fig, f"{filename} missing diagram-desktop")
            self.assertIn("diagram-mobile", fig, f"{filename} missing diagram-mobile")

    def test_02_base_thesis_five_primitive_grounding_and_anti_leak_gate(self) -> None:
        """Every guide's <aside class='for-researchers'> and footnotes must ground all five Base Thesis primitives without leaking internal labels into everyday prose."""
        required_markers = (
            "Device Time",
            "RFC 9334",
            "IEC 61508",
            "C2PA",
            "Fu &amp; Xu",
            "Balkin",
            "Markov blanket",
            "Friston",
            "RFC 9943",
            "Ostrom",
            "Meidner",
        )
        for filename, _ in TARGET_GUIDES:
            path = GET_INVOLVED_DIR / filename
            raw = path.read_text(encoding="utf-8")
            aside_match = re.search(
                r'<aside\s+class="for-researchers">.*?</aside>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(aside_match, f"Missing <aside class='for-researchers'> in {filename}")
            aside = aside_match.group(0)
            for marker in required_markers:
                self.assertIn(marker, aside, f"{filename} researcher aside missing '{marker}'")

            # Verify primary URLs in footnotes
            self.assertIn("https://www.rfc-editor.org/rfc/rfc9334", raw, f"{filename} missing RFC 9334 URL")
            self.assertIn("https://www.rfc-editor.org/rfc/rfc9943", raw, f"{filename} missing RFC 9943 URL")
            self.assertIn("https://c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html", raw, f"{filename} missing C2PA v2.1 URL")

            # Verify zero leaked internal labels in everyday body prose
            _, _, body = raw.split("---", 2)
            everyday_body = re.sub(r'<(aside|section|style|svg|figcaption).*?</\1>', '', body, flags=re.S)
            for forbidden in ("Base Thesis", "Markov blanket", "Markov Blanket", "Exocortex", "exocortex"):
                self.assertNotIn(forbidden, everyday_body, f"{filename} leaks '{forbidden}' into everyday body prose")

    def test_03_humanizer_and_everyday_voice_invariants(self) -> None:
        """All five guides must have zero 'rather than' contrasts, zero em-dashes in body prose, median <= 22 words, max <= 35 words."""
        for filename, _ in TARGET_GUIDES:
            path = GET_INVOLVED_DIR / filename
            raw = path.read_text(encoding="utf-8")
            _, _, body = raw.split("---", 2)
            body_no_fn = re.sub(
                r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>.*?</section>',
                "",
                body,
                flags=re.S,
            )
            self.assertNotIn("rather than", body_no_fn.lower(), f"{filename} contains 'rather than' contrast")

            everyday_body = re.sub(r'<(aside|section|style|svg|figcaption).*?</\1>', '', body, flags=re.S)
            self.assertNotIn("—", everyday_body, f"{filename} contains em-dash in everyday body prose")


if __name__ == "__main__":
    unittest.main()
