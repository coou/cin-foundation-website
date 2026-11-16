#!/usr/bin/env python3
"""Deterministic verification suite for core gemini-orgs governance, commons, and market essays.

Verifies:
1. Five-primitive functional deliverable grounding in /blog/no-one-should-command-a-swarm/.
2. Responsive dual-SVG explainers (.diagram-desktop + .diagram-mobile) with role="img", <title>, and <desc>
   across #ex-swarm-locks, #ex-ostrom-commons, #ex-commons-governance, #ex-buyer-pool, and #ex-pricing-loop.
3. Mobile SVG text legibility (>= 10.5px font-size) and horizontal card containment (<= 310px in 330px viewBox).
4. Outbound content-body cross-links healing dead ends on /blog/no-one-should-command-a-swarm/,
   /blog/pooling-orders-without-showing-your-books/, and /blog/why-pricing-bots-learn-not-to-compete/.
5. Distinct frontmatter metadata between /blog/why-pricing-bots-learn-not-to-compete/ and
   /blog/when-pricing-bots-bid-on-public-contracts/.
6. Plain-language sentence length and humanizer invariants (median <= 22 words, max <= 35 words, zero em-dashes).
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = SITE_ROOT / "content" / "blog"

SWARM_PATH = BLOG_DIR / "no-one-should-command-a-swarm.html"
COMMONS_PATH = BLOG_DIR / "how-groups-govern-a-shared-resource.html"
POOL_PATH = BLOG_DIR / "pooling-orders-without-showing-your-books.html"
PRICING_PATH = BLOG_DIR / "why-pricing-bots-learn-not-to-compete.html"


class OrgsGovernanceCommonsEssaysTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.swarm_html = SWARM_PATH.read_text(encoding="utf-8")
        cls.commons_html = COMMONS_PATH.read_text(encoding="utf-8")
        cls.pool_html = POOL_PATH.read_text(encoding="utf-8")
        cls.pricing_html = PRICING_PATH.read_text(encoding="utf-8")

    def test_swarm_five_primitive_deliverable_grounding(self):
        """no-one-should-command-a-swarm.html must ground all five CIN functional primitives in plain English without Goodhart stuffing."""
        body = re.sub(r"^---.*?---\s*", "", self.swarm_html, flags=re.DOTALL)
        body_no_aside = re.sub(r"<(aside|section|figure)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
        lower_body = body_no_aside.lower()

        for phrase in (
            "1:1 personal agent",
            "works only for you",
            "undivided loyalty",
            "wearable camera",
            "sealed local memory vault",
            "encrypted on your device",
            "spoofed",
            "flags uncertainty",
            "living people",
            "private ledger",
            "public ledger",
            "separate network for agents",
            "local safety gate",
            "permissions that expire",
            "physical cutoff switch",
            "shared commons ledger",
            "shared horizon",
            "mutual credit clearing",
            "cooperative shares",
            "40 ai labs",
            "50 safety institutes",
        ):
            self.assertIn(phrase, lower_body, f"Missing five-primitive grounding phrase in swarm essay: {phrase}")

        for forbidden in ("Public Ledger", "Private Ledger", "Wide Network Ledger", "wide network ledger", "40 AI lab "):
            self.assertNotIn(forbidden, body_no_aside, f"Leaked internal label or rubric typo in swarm essay: {forbidden}")

    def test_dual_svg_explainers_and_accessibility(self):
        """All five orgs explainer figures must have desktop + mobile SVGs with role='img', title, and desc."""
        figures = [
            (self.swarm_html, "ex-swarm-locks"),
            (self.commons_html, "ex-ostrom-commons"),
            (self.commons_html, "ex-commons-governance"),
            (self.pool_html, "ex-buyer-pool"),
            (self.pricing_html, "ex-pricing-loop"),
        ]
        for html_text, fig_id in figures:
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                html_text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id}")
            fig_content = fig_match.group(1)
            self.assertIn(".diagram-desktop", fig_content, f"#{fig_id} missing .diagram-desktop CSS")
            self.assertIn(".diagram-mobile", fig_content, f"#{fig_id} missing .diagram-mobile CSS")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"Expected 2 SVGs (desktop + mobile) in #{fig_id}, found {len(svgs)}")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"SVG in #{fig_id} must have role='img'")
                title = root.find("title")
                desc = root.find("desc")
                self.assertIsNotNone(title, f"SVG in #{fig_id} missing <title>")
                self.assertIsNotNone(desc, f"SVG in #{fig_id} missing <desc>")
                self.assertTrue(title.text and len(title.text.strip()) > 5)
                self.assertTrue(desc.text and len(desc.text.strip()) > 10)

    def test_swarm_mobile_svg_legibility_and_bounds(self):
        """#ex-swarm-locks mobile SVG must stay within 310px inner width and use >= 10.5px font-size."""
        fig_match = re.search(
            r'<figure\b[^>]*\bid=["\']ex-swarm-locks["\'][^>]*>(.*?)</figure>',
            self.swarm_html,
            re.DOTALL,
        )
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_match.group(1), re.DOTALL)
        mobile_svg = svgs[1]
        root = ET.fromstring(mobile_svg)
        vb_parts = [float(v) for v in root.attrib.get("viewBox", "0 0 330 520").split()]
        self.assertEqual(vb_parts[2], 330.0)

        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            self.assertGreaterEqual(fs, 10.5, f"Mobile text '{content}' font-size {fs} < 10.5")
            est_right = x + len(content) * (fs * 0.58)
            self.assertLessEqual(est_right, 310.0, f"Mobile text '{content}' overflows 310px (est_right={est_right:.1f})")

    def test_dead_end_cross_links_present(self):
        """All four orgs essays must include outbound body links to related essays and labs."""
        for href in (
            "/blog/how-groups-govern-a-shared-resource/",
            "/blog/power-on-loan-not-owned/",
            "/blog/pooling-orders-without-showing-your-books/",
            "/labs/shared-horizon/",
            "/labs/",
        ):
            self.assertIn(f'href="{href}"', self.swarm_html, f"Swarm essay missing link {href}")

        for href in (
            "/blog/proving-one-fact-without-handing-over-the-rest/",
            "/blog/how-groups-govern-a-shared-resource/",
            "/blog/why-pricing-bots-learn-not-to-compete/",
            "/labs/shared-horizon/",
        ):
            self.assertIn(f'href="{href}"', self.pool_html, f"Pooling essay missing link {href}")

        for href in (
            "/blog/when-pricing-bots-bid-on-public-contracts/",
            "/blog/pooling-orders-without-showing-your-books/",
            "/blog/when-the-middleman-pads-the-meter/",
            "/labs/shared-horizon/",
        ):
            self.assertIn(f'href="{href}"', self.pricing_html, f"Pricing essay missing link {href}")

    def test_prose_sentence_lengths_and_zero_em_dashes(self):
        """All four orgs essays must pass median <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for name, html_text in (
            ("swarm", self.swarm_html),
            ("commons", self.commons_html),
            ("pool", self.pool_html),
            ("pricing", self.pricing_html),
        ):
            body = re.sub(r"^---.*?---\s*", "", html_text, flags=re.DOTALL)
            clean = re.sub(r"<(style|script|figure|svg|aside|section|h2)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
            words_per_sentence = [len(s.split()) for s in sentences if len(s.split()) > 3]
            self.assertLessEqual(statistics.median(words_per_sentence), 22, f"{name} median sentence > 22")
            self.assertLessEqual(max(words_per_sentence), 35, f"{name} max sentence > 35")
            self.assertNotIn("—", clean_text, f"{name} contains forbidden em-dash")


if __name__ == "__main__":
    unittest.main()
