#!/usr/bin/env python3
"""Deterministic verification suite for orgs flagship governance and commons essays and inline SVG explainers:
- site/content/blog/no-one-should-command-a-swarm.html (#ex-swarm-locks)
- site/content/blog/how-groups-govern-a-shared-resource.html (#ex-ostrom-commons, #ex-commons-governance)
- site/content/blog/why-many-small-assistants-beat-one-giant-mind.html (#ex-small-assistants)
- site/content/blog/governments-and-ai-agents.html (#ex-agent-gatekeeper)
"""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content" / "blog"


class OrgsFlagshipEssaysAndExplainersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.swarm_path = CONTENT_DIR / "no-one-should-command-a-swarm.html"
        cls.commons_path = CONTENT_DIR / "how-groups-govern-a-shared-resource.html"
        cls.assistants_path = CONTENT_DIR / "why-many-small-assistants-beat-one-giant-mind.html"
        cls.gov_path = CONTENT_DIR / "governments-and-ai-agents.html"

        cls.swarm_text = cls.swarm_path.read_text(encoding="utf-8")
        cls.commons_text = cls.commons_path.read_text(encoding="utf-8")
        cls.assistants_text = cls.assistants_path.read_text(encoding="utf-8")
        cls.gov_text = cls.gov_path.read_text(encoding="utf-8")

    def test_no_callout_boxes_or_leaked_internal_labels(self):
        """None of the four orgs flagship essays may use <div class='callout'> or leak internal labels."""
        for name, text in (
            ("no-one-should-command-a-swarm", self.swarm_text),
            ("how-groups-govern-a-shared-resource", self.commons_text),
            ("why-many-small-assistants-beat-one-giant-mind", self.assistants_text),
            ("governments-and-ai-agents", self.gov_text),
        ):
            self.assertNotIn('<div class="callout">', text, f"{name} contains forbidden <div class='callout'>")
            for forbidden in ("Embodied Markov-Blanket Sensorium", "Mutualistic Neuro-Symbiont", "Base Thesis"):
                self.assertNotIn(forbidden, text, f"{name} contains leaked internal label {forbidden}")

    def test_base_thesis_foundations_in_researcher_disclosures(self):
        """All four essays must ground their researcher disclosures and footnotes in canonical Base Thesis sources."""
        for c in (
            "https://doi.org/10.3389/fpsyg.2019.02688",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://doi.org/10.1257/aer.100.3.641",
            "https://doi.org/10.1145/359168.359176",
        ):
            self.assertIn(c, self.swarm_text, f"no-one-should-command-a-swarm missing {c}")

        for c in (
            "https://doi.org/10.1017/CBO9780511807763",
            "https://doi.org/10.1257/aer.100.3.641",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://doi.org/10.3389/fpsyg.2019.02688",
            "employeeinvestme0000meid",
        ):
            self.assertIn(c, self.commons_text, f"how-groups-govern-a-shared-resource missing {c}")

        for c in (
            "https://doi.org/10.1109/TSE.1986.6312924",
            "https://doi.org/10.1007/978-3-642-35506-6_2",
            "https://doi.org/10.1098/rsif.2013.0475",
            "https://doi.org/10.3389/fpsyg.2019.02688",
        ):
            self.assertIn(c, self.assistants_text, f"why-many-small-assistants-beat-one-giant-mind missing {c}")

        for c in (
            "https://doi.org/10.6028/NIST.AI.100-1",
            "https://doi.org/10.1145/365230.365252",
            "https://doi.org/10.1098/rsif.2013.0475",
            "Information Fiduciaries and the First Amendment",
        ):
            self.assertIn(c, self.gov_text, f"governments-and-ai-agents missing {c}")

    def test_spec05_dark_mode_and_dual_responsive_svgs(self):
        """All five explainers must define dark-mode #8FD4B6/#F09D82 contrast tokens, dual desktop/mobile SVGs with role='img', and font-size >= 11px."""
        cases = (
            ("no-one-should-command-a-swarm", self.swarm_text, "ex-swarm-locks"),
            ("how-groups-govern-a-shared-resource", self.commons_text, "ex-ostrom-commons"),
            ("how-groups-govern-a-shared-resource", self.commons_text, "ex-commons-governance"),
            ("why-many-small-assistants-beat-one-giant-mind", self.assistants_text, "ex-small-assistants"),
            ("governments-and-ai-agents", self.gov_text, "ex-agent-gatekeeper"),
        )
        for name, text, fig_id in cases:
            fig_match = re.search(rf'<figure\b[^>]*\bid=["\']{fig_id}["\'][^>]*>(.*?)</figure>', text, re.DOTALL)
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {name}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content, f"{name} #{fig_id} missing dark-mode media query")
            self.assertIn("#8FD4B6", fig_content, f"{name} #{fig_id} missing #8FD4B6 sage dark-mode token")
            self.assertIn("#F09D82", fig_content, f"{name} #{fig_id} missing #F09D82 clay dark-mode token")

            svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{name} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertEqual(root.attrib.get("role"), "img", f"{name} #{fig_id} SVG must have role='img'")
                self.assertIsNotNone(root.find("title"), f"{name} #{fig_id} SVG missing <title>")
                self.assertIsNotNone(root.find("desc"), f"{name} #{fig_id} SVG missing <desc>")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{name} #{fig_id} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            self.assertIn("330", mobile_root.attrib.get("viewBox", ""))
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_width = len(content) * (fs * 0.58)
                right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{name} #{fig_id} mobile SVG text '{content}' overflows card (right_edge={right_edge:.1f})",
                )

    def test_plain_language_and_humanizer_invariants(self):
        """All four essays must maintain median sentence <= 22 words, max <= 35 words, and zero em-dashes in body prose."""
        for name, text in (
            ("no-one-should-command-a-swarm", self.swarm_text),
            ("how-groups-govern-a-shared-resource", self.commons_text),
            ("why-many-small-assistants-beat-one-giant-mind", self.assistants_text),
            ("governments-and-ai-agents", self.gov_text),
        ):
            body = text.split("---\n", 2)[2]
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()

            self.assertNotIn("—", clean_text, f"{name} contains em-dash in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{name} median sentence length > 22")
            self.assertLessEqual(max(counts), 35, f"{name} max sentence length > 35")


if __name__ == "__main__":
    unittest.main()
