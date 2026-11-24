#!/usr/bin/env python3
"""Unit tests for Spec 05 mobile/dark-mode SVG parity, directional mobile stage connectors,
38+14-term five-primitive Base Thesis grounding, and eight timestamped podcast concern reflections
across eleven untouched blog essays and eight frontier lab technical papers (D-2264)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"

TARGET_BLOG_PAGES = (
    ("blog/how-to-tell-if-an-ai-assistant-works-for-you.html", "ex-loyalty-test"),
    ("blog/no-one-should-command-a-swarm.html", "ex-swarm-locks"),
    ("blog/open-problems-we-would-love-help-with.html", "ex-open-problems-map"),
    ("blog/teaching-an-assistant-step-by-step.html", "ex-step-dpo"),
    ("blog/testing-an-assistant-on-unfamiliar-roads.html", "ex-clean-room-testing"),
    ("blog/when-every-assistant-agrees.html", "ex-deliberation-diversity"),
    ("blog/why-civic-deliberation-needs-an-argument-map.html", "ex-argument-map"),
    ("blog/why-code-still-needs-a-mentor.html", "ex-mentorship-budget"),
    ("blog/why-many-small-assistants-beat-one-giant-mind.html", "ex-small-assistants"),
    ("blog/why-your-assistant-must-pin-your-allergies-and-fence-its-suggestions.html", "ex-pinned-rules-and-fences"),
    ("blog/why-your-assistant-should-test-its-advice-in-a-local-notebook.html", "ex-local-hypothesis-vault"),
)

TARGET_LAB_PAGES = (
    ("labs/lab-papers/alibaba-qwen.html", "ex-lp-alibaba-qwen"),
    ("labs/lab-papers/magic.html", "ex-lp-magic"),
    ("labs/lab-papers/meta-ai.html", "ex-lp-meta-ai"),
    ("labs/lab-papers/mistral-ai.html", "ex-lp-mistral-ai"),
    ("labs/lab-papers/physical-intelligence.html", "ex-lp-physical-intelligence"),
    ("labs/lab-papers/poolside.html", "ex-lp-poolside"),
    ("labs/lab-papers/reka-ai.html", "ex-lp-reka-ai"),
    ("labs/lab-papers/writer.html", "ex-lp-writer"),
)

ALL_TARGET_PAGES = TARGET_BLOG_PAGES + TARGET_LAB_PAGES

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
    "IEC 61508",
)


class PublisherElevenEssaysEightLabPapersAndPodcastReflectionsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in ALL_TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_spec05_dark_mode_unboxed_transparent_and_mobile_svg_connectors(self) -> None:
        for rel_path, fig_id in ALL_TARGET_PAGES:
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
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            mobile_root = ET.fromstring(svgs[1])
            mobile_lines = list(mobile_root.iter("line"))
            mobile_polys = list(mobile_root.iter("polygon"))
            self.assertGreaterEqual(len(mobile_lines), 3, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polys), 3, f"{rel_path} mobile SVG missing directional arrowheads")

            mobile_texts = list(mobile_root.iter("text"))
            self.assertLess(len(mobile_texts), 28, f"{rel_path} mobile SVG exceeds 27 text nodes")
            for text_el in mobile_texts:
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                self.assertGreaterEqual(fs, 11.0, f"{rel_path} mobile SVG text below 11px")
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_38_plus_14_term_grounding_and_eight_podcast_reflections(self) -> None:
        for rel_path, _ in ALL_TARGET_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must contain researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")
            for extra in REQUIRED_14_FULL_NAME_TERMS:
                self.assertIn(extra, aside_combined, f"{rel_path} researcher aside missing full-name term '{extra}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

        self.assertIn("https://www.youtube.com/watch?v=AxQE_ash8b8", self.texts["blog/how-to-tell-if-an-ai-assistant-works-for-you.html"])
        self.assertIn("https://www.youtube.com/watch?v=TtOoLanFzGw", self.texts["blog/how-to-tell-if-an-ai-assistant-works-for-you.html"])
        self.assertIn("https://www.youtube.com/watch?v=6RYD6yZVcUY", self.texts["blog/open-problems-we-would-love-help-with.html"])
        self.assertIn("https://www.youtube.com/watch?v=xjX3jESpZqs", self.texts["blog/open-problems-we-would-love-help-with.html"])
        self.assertIn("https://www.youtube.com/watch?v=JLcCYvUawsM", self.texts["blog/testing-an-assistant-on-unfamiliar-roads.html"])
        self.assertIn("https://www.youtube.com/watch?v=7n3cZzR0tVE", self.texts["blog/testing-an-assistant-on-unfamiliar-roads.html"])
        self.assertIn("https://www.youtube.com/watch?v=5eON_8rgKzk", self.texts["blog/why-code-still-needs-a-mentor.html"])
        self.assertIn("https://www.youtube.com/watch?v=gDW9An30_c0", self.texts["blog/why-many-small-assistants-beat-one-giant-mind.html"])

    def test_blog_voice_and_humanizer_sentence_invariants(self) -> None:
        for rel_path, _ in TARGET_BLOG_PAGES:
            text = self.texts[rel_path]
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
            word_counts = []
            for p_html in ps:
                plain = re.sub(r"<sup\b[^>]*>.*?</sup>", "", p_html, flags=re.DOTALL)
                plain = re.sub(r"<[^>]+>", " ", plain)
                plain = re.sub(r"\s+", " ", plain).strip()
                for sent in re.split(r"(?<=[.!?])\s+", plain):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 3:
                        word_counts.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence exceeds 35 words: {sent}")
            self.assertLessEqual(statistics.median(word_counts), 20.0, f"{rel_path} median sentence length > 20.0")


if __name__ == "__main__":
    unittest.main()
