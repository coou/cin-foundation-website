"""Tests for Spec 05 mobile/dark-mode SVG parity and five-primitive Base Thesis grounding
across seven Seeing, Governing, Protecting, and Inclusion essays on cintnet.org."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_ROOT / "content" / "blog"

ESSAY_CASES = (
    ("transparency-you-can-actually-use.html", "ex-pluralistic-transparency"),
    ("what-would-count-as-oversight.html", "ex-oversight-levels"),
    ("when-an-assistant-reads-the-rules.html", "ex-statutory-vs-probabilistic"),
    ("why-the-digital-sidewalk-needs-tactile-paving.html", "ex-tactile-paving"),
    ("who-is-really-there.html", "ex-multi-signal-detective"),
    ("when-an-invoice-gives-orders-to-your-assistant.html", "ex-invoice-boundary"),
    ("why-your-inbox-is-not-a-security-guard.html", "ex-out-of-band-approval"),
)


class PublisherSeeingGoverningInclusionSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {
            filename: (BLOG_DIR / filename).read_text(encoding="utf-8")
            for filename, _ in ESSAY_CASES
        }

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All seven explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6 and #F09D82 tokens, pair .diagram-desktop with .diagram-mobile SVGs, and keep
        all SVG text >= 11px and mobile text right-edge <= 310px."""
        for filename, fig_id in ESSAY_CASES:
            text = self.texts[filename]
            fig_match = re.search(
                rf'<figure class="explainer" id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"{filename} missing figure#{fig_id}")
            fig_html = fig_match.group(1)

            self.assertIn("prefers-color-scheme: dark", fig_html, f"{filename} missing prefers-color-scheme: dark")
            self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_html, f"{filename} missing [data-theme='dark']")
            self.assertIn("#8FD4B6", fig_html, f"{filename} missing dark signal token #8FD4B6")
            self.assertIn("#F09D82", fig_html, f"{filename} missing dark warn token #F09D82")
            self.assertIn('class="diagram-desktop"', fig_html, f"{filename} missing .diagram-desktop SVG")
            self.assertIn('class="diagram-mobile"', fig_html, f"{filename} missing .diagram-mobile SVG")

            svgs = re.findall(r"<svg\b.*?</svg>", fig_html, flags=re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{filename} #{fig_id} should have exactly 2 SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIsNotNone(root.find("title"), f"{filename} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{filename} #{fig_id} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(
                        float(fs), 11.0, f"{filename} #{fig_id} has SVG font-size={fs} < 11px"
                    )

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{filename} mobile viewBox width > 330")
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
                    f"{filename} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        """Each essay's <aside class='for-researchers'> must reference CIN's five-primitive Base Thesis
        foundations and link to /labs/protocol-inspector/ and /labs/sensor-boundary/, while keeping
        everyday body prose free of leaked internal architecture labels."""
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
            "analog hole",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "Private Autobiographical Ledger",
            "Public Attestation",
            "Escrow Ledger",
            "IETF SCITT",
            "Wide Network Ledger",
            "Universal Basic Services",
            "Meidner",
            "Ostrom",
            "/labs/protocol-inspector/",
            "/labs/sensor-boundary/",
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
        )
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            aside_match = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertIsNotNone(aside_match, f"{filename} missing <aside class='for-researchers'>")
            aside_text = aside_match.group(1)
            for term in required_researcher_terms:
                self.assertIn(term, aside_text, f"{filename} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
        """All seven essays must pass median <= 22 words, max <= 35 words, zero em-dashes, and zero callouts."""
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            self.assertNotIn('<div class="callout">', text)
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
            self.assertNotIn("rather than", clean_text.lower(), f"{filename} contains 'rather than' in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{filename} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{filename} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
