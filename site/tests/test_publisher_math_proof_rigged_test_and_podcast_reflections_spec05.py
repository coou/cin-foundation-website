#!/usr/bin/env python3
"""Unit tests for the formal-proof and read-only test-airlock essay, Spec 05 pastel
watercolor illustration and dual desktop/mobile SVG explainer, 38+14-term Base Thesis
grounding, inbound graph connectivity, and 20 timestamped podcast concern reflections
across cintnet.org/blog/ (D-2165)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
BLOG_DIR = CONTENT_DIR / "blog"
IMG_DIR = SITE_ROOT / "assets" / "img"

TARGET_PAGES = (
    ("blog/why-a-math-proof-cannot-fix-a-rigged-test.html", "ex-proof-and-test-airlock"),
    ("blog/who-gets-credit-for-upkeep.html", "ex-maintenance-receipts"),
)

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
    "SCITT",
    "IEC 61508",
)

NEW_PODCAST_REFLECTIONS = (
    "A4mVHSblhXM",
    "iR4Cy-RURbo",
    "RYn8d5hmKgw",
    "2WEqB2u9KHk",
    "hW-DwhEY8FA",
    "IEnJLQ6KbR8",
)

ALL_TWENTY_PODCAST_REFLECTIONS = NEW_PODCAST_REFLECTIONS + (
    "1NHPDzpfR6Y",
    "SyHM5hNPAEo",
    "IRJDwtAreB4",
    "rCZFomL5WBg",
    "VoAPg8Fj6-c",
    "BtYmz__zpkA",
    "V9Nb_VZsMkM",
    "OPZCQk8jF-I",
    "HNabUUctCCQ",
    "1NQwfImTseU",
    "Fa2HWrfesrM",
    "yW_ngvMFlYs",
    "io7qhEjJoik",
    "m8Qr82cqI3A",
)


class PublisherMathProofRiggedTestAndPodcastReflectionsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")
        cls.all_blog_corpus = "\n".join(
            p.read_text(encoding="utf-8") for p in sorted(BLOG_DIR.glob("*.html"))
        )

    def test_new_essay_spec05_watercolor_asset_and_dual_svg_explainer(self) -> None:
        img_path = IMG_DIR / "post-why-a-math-proof-cannot-fix-a-rigged-test.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        rel_path = "blog/why-a-math-proof-cannot-fix-a-rigged-test.html"
        fig_id = "ex-proof-and-test-airlock"
        text = self.texts[rel_path]
        fig_match = re.search(
            rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
            text,
            re.DOTALL,
        )
        self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
        fig_content = fig_match.group(1)

        self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
        self.assertIn(f':root[data-theme="light"] #{fig_id}', fig_content)
        self.assertIn(f':root[data-theme="dark"] #{fig_id}', fig_content)
        self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_content)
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
        self.assertGreaterEqual(len(mobile_lines), 2, "Mobile SVG missing stage connector lines")
        self.assertGreaterEqual(len(mobile_polys), 2, "Mobile SVG missing directional arrowheads")

        mobile_texts = list(mobile_root.iter("text"))
        self.assertLess(len(mobile_texts), 28, "Mobile SVG exceeds 27 text nodes")
        for text_el in mobile_texts:
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            self.assertGreaterEqual(fs, 11.0, "Mobile SVG text below 11px")
            anchor = text_el.attrib.get("text-anchor", "start")
            est_w = len(content) * (fs * 0.58)
            right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
            self.assertLessEqual(
                right_edge,
                310.0,
                f"Mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
            )

    def test_base_thesis_grounding_inbound_link_and_twenty_podcast_reflections(self) -> None:
        for rel_path, _ in TARGET_PAGES:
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

        self.assertIn(
            "/blog/why-a-math-proof-cannot-fix-a-rigged-test/",
            self.texts["blog/who-gets-credit-for-upkeep.html"],
            "New essay must have inbound content-body link so 0 island routes remain",
        )

        proof_text = self.texts["blog/why-a-math-proof-cannot-fix-a-rigged-test.html"]
        for ref in ("arXiv:2603.00520", "arXiv:2610.28679", "arXiv:2611.03575", "arXiv:2611.23346", "doi:10.1145/263699.263712"):
            self.assertIn(ref, proof_text)
        for vid in NEW_PODCAST_REFLECTIONS:
            self.assertIn(f"https://www.youtube.com/watch?v={vid}", proof_text)
        for vid in ALL_TWENTY_PODCAST_REFLECTIONS:
            self.assertIn(
                f"youtube.com/watch?v={vid}",
                self.all_blog_corpus,
                f"Podcast concern brief {vid} must be reflected across cintnet.org/blog/",
            )

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
