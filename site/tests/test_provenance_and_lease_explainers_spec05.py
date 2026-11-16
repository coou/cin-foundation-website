"""Spec 05 verification suite for the provenance, sensor cross-check, selective proof,
multi-clue impersonation defense, and capability lease visual explainers (D-1832)."""

import os
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BLOG_DIR = os.path.join(SITE_DIR, "content", "blog")

ESSAY_CASES = (
    ("power-on-loan-not-owned.html", "ex-power-lease"),
    ("why-a-signed-sensor-can-still-be-fooled.html", "ex-sensor-cross-check"),
    ("proving-one-fact-without-handing-over-the-rest.html", "ex-selective-proof"),
    ("postmarks-for-the-real-world.html", "ex-postmark-chain"),
    ("who-is-really-there.html", "ex-multi-signal-detective"),
)


class ProvenanceAndLeaseExplainersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {}
        for filename, _ in ESSAY_CASES:
            path = os.path.join(BLOG_DIR, filename)
            assert os.path.exists(path), f"Missing blog essay: {path}"
            with open(path, "r", encoding="utf-8") as f:
                cls.texts[filename] = f.read()

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All five explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens,
        dual .diagram-desktop + .diagram-mobile SVGs with role='img', <title>, <desc>,
        and font-size >= 11px."""
        for filename, fig_id in ESSAY_CASES:
            text = self.texts[filename]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {filename}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{filename} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{filename} missing #8FD4B6 sage dark-mode contrast token")
            self.assertIn("#F09D82", fig_content, f"{filename} missing #F09D82 clay dark-mode contrast token")
            self.assertIn('class="diagram-desktop"', fig_content, f"{filename} missing .diagram-desktop SVG")
            self.assertIn('class="diagram-mobile"', fig_content, f"{filename} missing .diagram-mobile SVG")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{filename} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{filename} #{fig_id} SVG must have role='img'")
                self.assertIsNotNone(root.find("title"), f"{filename} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{filename} #{fig_id} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs), 11.0, f"{filename} #{fig_id} has SVG font-size={fs} < 11px"
                    )

            # Verify <=330px mobile viewBox text boundary containment
            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{filename} mobile viewBox width > 330")
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                est_right = x + len(content) * (fs * 0.58)
                self.assertLessEqual(
                    est_right,
                    315.0,
                    f"{filename} mobile SVG text '{content}' overflows card (est_right={est_right:.1f})",
                )

    def test_no_legacy_callout_boxes(self):
        """None of the five upgraded essays may contain legacy <div class='callout'> boxes."""
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            self.assertNotIn('<div class="callout">', text, f"{filename} still contains <div class='callout'>")

    def test_plain_language_and_humanizer_invariants(self):
        """All five essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            self.assertNotIn("—", clean_text, f"{filename} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(
                statistics.median(counts), 22.0, f"{filename} median sentence length > 22"
            )
            self.assertLessEqual(max(counts), 35, f"{filename} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
