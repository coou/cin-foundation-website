#!/usr/bin/env python3
"""Unit tests for the human-jury versus AI-judge oversight essay, Spec 05 pastel watercolor
illustration and dual desktop/mobile SVG explainers, 38+14-term Base Thesis grounding,
and fifteen timestamped podcast concern reflections across cintnet.org/blog/ (D-2177)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

TARGET_PAGES = (
    ("blog/why-ai-judges-cannot-replace-a-human-jury.html", "ex-ai-judges-vs-human-jury"),
    ("blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html", "ex-internal-probe-vs-boundary"),
    ("blog/why-practicing-without-an-assistant-protects-your-judgment.html", "ex-cognitive-autonomy"),
    ("blog/public-computing-explained.html", "ex-public-computing-layers"),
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


class PublisherAiJudgesHumanJuryAndPodcastReflectionsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_new_essay_spec05_watercolor_asset_and_dual_svg_explainer(self) -> None:
        img_path = IMG_DIR / "post-why-ai-judges-cannot-replace-a-human-jury.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        for rel_path, fig_id in TARGET_PAGES:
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
            self.assertGreaterEqual(len(mobile_lines), 2, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polys), 2, f"{rel_path} mobile SVG missing directional arrowheads")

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

    def test_base_thesis_grounding_arxiv_citations_and_fifteen_podcast_reflections(self) -> None:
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

        jury_text = self.texts["blog/why-ai-judges-cannot-replace-a-human-jury.html"]
        for arxiv_id in (
            "arXiv:2610.28539",
            "arXiv:2611.04289",
            "arXiv:2606.03032",
            "arXiv:2611.10620",
            "arXiv:2511.02997",
            "arXiv:2611.05391",
        ):
            self.assertIn(arxiv_id, jury_text)
        for vid in ("vUfUzCJDmow", "m8Qr82cqI3A", "io7qhEjJoik"):
            self.assertIn(f"https://www.youtube.com/watch?v={vid}", jury_text)

        mind_text = self.texts["blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html"]
        for vid in ("ZlFensAftdk", "1NQwfImTseU", "1NHPDzpfR6Y"):
            self.assertIn(f"https://www.youtube.com/watch?v={vid}", mind_text)

        practice_text = self.texts["blog/why-practicing-without-an-assistant-protects-your-judgment.html"]
        for vid in ("U2DDKdUvq6k", "rCZFomL5WBg", "IRJDwtAreB4"):
            self.assertIn(f"https://www.youtube.com/watch?v={vid}", practice_text)

        compute_text = self.texts["blog/public-computing-explained.html"]
        for vid in ("HNabUUctCCQ", "kziBrxxE0U0", "V9Nb_VZsMkM", "SyHM5hNPAEo", "OPZCQk8jF-I", "yW_ngvMFlYs"):
            self.assertIn(f"https://www.youtube.com/watch?v={vid}", compute_text)

    def test_voice_and_humanizer_sentence_invariants(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            body = text.split("---\n", 2)[2]
            body_no_aside = re.sub(r"<figure\b.*?</figure>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body_no_aside, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")
            self.assertNotIn("rather than", body_no_aside.lower(), f"{rel_path} contains 'rather than'")
            self.assertNotIn("instead of", body_no_aside.lower(), f"{rel_path} contains 'instead of'")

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
