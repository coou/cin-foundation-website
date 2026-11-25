#!/usr/bin/env python3
"""Deterministic regression suite for Observatory open alignment & loyalty
benchmark integration (cintnet/cin-evals + tracking-free reader discussions +
#ex-loyalty-eval-loop Spec 05 dual-breakpoint SVG), four newly reflected YouTube
podcast concern briefs (Ooa81dvNAf4, VoAPg8Fj6-c, D-rd3kW7Bc8, 785oFIVCZL8),
and 63-term / 9-citation / 9-URL five-primitive Base Thesis provenance across
four pages on cintnet.org (D-2353):
- site/content/labs/observatory.html (#ex-loyalty-eval-loop)
- site/content/blog/the-king-lear-trap-why-flattery-is-not-loyalty.html (#ex-king-lear-leverage)
- site/content/blog/why-faster-code-still-waits-on-the-test-bench.html (#ex-test-bench-bottleneck)
- site/content/blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html (#ex-open-ledger-transition)
"""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

FIGURE_CASES: tuple[tuple[str, str], ...] = (
    ("labs/observatory.html", "ex-loyalty-eval-loop"),
    ("blog/the-king-lear-trap-why-flattery-is-not-loyalty.html", "ex-king-lear-leverage"),
    ("blog/why-faster-code-still-waits-on-the-test-bench.html", "ex-test-bench-bottleneck"),
    ("blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html", "ex-open-ledger-transition"),
)

REQUIRED_BASE_THESIS_TERMS: tuple[str, ...] = (
    "multimodal egocentric",
    "perceptual sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diode",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "transduction realism",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu & Xu",
    "Kevin Fu",
    "Wenyuan Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Michael Levin",
    "cognitive light cone",
    "Private Autobiographical Ledger",
    "Public Attestation & Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "Dennis",
    "Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_NINE_CITATIONS: tuple[str, ...] = (
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark & Chalmers, 1998",
    "Thompson, 1984",
    "Conant & Ashby, 1970",
    "Dennis & Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)

CANONICAL_NINE_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/c2pa_specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
    "10.1017/cbo9780511807763",
)


class PublisherObservatoryCinevalsAndPodcastReflectionsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path, _ in FIGURE_CASES
        }

    def test_observatory_cinevals_scorecard_and_discussion_loop_integration(self) -> None:
        obs_html = self.texts["labs/observatory.html"]
        for expected in (
            "https://github.com/cintnet/cin-evals",
            "https://github.com/cintnet/cin-site/discussions",
            "28 diagnostic probes",
            "24 grounded scenarios",
            "18-perspective public-value review",
            'id="ex-loyalty-eval-loop"',
            "arXiv:2412.14093",
            "arXiv:2503.18813",
        ):
            self.assertIn(expected, obs_html, f"Observatory missing {expected!r}")

    def test_four_podcast_concern_briefs_reflected_with_timestamps(self) -> None:
        lear_html = self.texts["blog/the-king-lear-trap-why-flattery-is-not-loyalty.html"]
        for expected in (
            "youtube.com/watch?v=Ooa81dvNAf4&amp;t=2459s",
            "youtube.com/watch?v=Ooa81dvNAf4&amp;t=5309s",
            "youtube.com/watch?v=Ooa81dvNAf4&amp;t=2605s",
            "github.com/cintnet/cin-evals",
        ):
            self.assertIn(expected, lear_html, f"King Lear essay missing {expected!r}")

        bench_html = self.texts["blog/why-faster-code-still-waits-on-the-test-bench.html"]
        for expected in (
            "youtube.com/watch?v=VoAPg8Fj6-c&amp;t=2705s",
            "youtube.com/watch?v=VoAPg8Fj6-c&amp;t=3096s",
        ):
            self.assertIn(expected, bench_html, f"Test-bench essay missing {expected!r}")

        ledger_html = self.texts["blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html"]
        for expected in (
            "youtube.com/watch?v=D-rd3kW7Bc8&amp;t=433s",
            "youtube.com/watch?v=D-rd3kW7Bc8&amp;t=1010s",
            "youtube.com/watch?v=785oFIVCZL8&amp;t=464s",
            "youtube.com/watch?v=785oFIVCZL8&amp;t=666s",
        ):
            self.assertIn(expected, ledger_html, f"Open-ledger essay missing {expected!r}")

    def test_spec05_dual_breakpoint_dark_mode_and_svg_bounds(self) -> None:
        for rel_path, fig_id in FIGURE_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*id=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing figure #{fig_id}")
            fig_html = fig_m.group(1)

            for token in (
                "background: transparent",
                "#8FD4B6",
                "#F09D82",
                "@media (prefers-color-scheme: dark)",
                f':root[data-theme="dark"] #{fig_id}',
                "@media (max-width: 640px)",
                "@media (max-width: 600px)",
            ):
                self.assertIn(token, fig_html, f"{rel_path} #{fig_id} missing {token!r}")

            for view_name, view_cls in (("desktop", "diagram-desktop"), ("mobile", "diagram-mobile")):
                svg_m = re.search(
                    rf'<svg\b[^>]*class=["\'][^"\']*\b{view_cls}\b[^"\']*["\'][^>]*>.*?</svg>',
                    fig_html,
                    flags=re.S,
                )
                self.assertIsNotNone(svg_m, f"{rel_path} #{fig_id} missing {view_cls} SVG")
                svg_str = svg_m.group(0)
                root = ET.fromstring(svg_str)
                text_nodes = [el for el in root.iter() if el.tag.endswith("text")]
                self.assertLess(len(text_nodes), 28, f"{rel_path} #{fig_id} {view_name} >= 28 text nodes")

                self.assertGreaterEqual(len(re.findall(r"<line\b", svg_str)), 3)
                self.assertGreaterEqual(len(re.findall(r"<polygon\b", svg_str)), 3)
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0)

    def test_63_term_base_thesis_and_everyday_prose_invariants(self) -> None:
        for rel_path, _ in FIGURE_CASES:
            raw = self.texts[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked Base Thesis label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel_path} missing researcher aside")
            aside_plain = html.unescape("\n".join(asides))

            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), aside_plain.lower(), f"{rel_path} missing term {term!r}")
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(cite, aside_plain, f"{rel_path} missing citation {cite!r}")

            footnotes_m = re.search(r'<section class="footnotes">(.*?)</section>', raw, flags=re.S)
            self.assertIsNotNone(footnotes_m, f"{rel_path} missing footnotes")
            fn_lower = footnotes_m.group(1).lower()
            for url_token in CANONICAL_NINE_SOURCE_URLS:
                self.assertIn(url_token, fn_lower, f"{rel_path} missing source URL {url_token!r}")

            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
            self.assertNotIn("—", plain, f"{rel_path} contains em-dash in public prose")

            paragraphs = re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S)
            lengths = []
            for p in paragraphs:
                p_clean = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)))).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel_path} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel_path} median > 22 words")


if __name__ == "__main__":
    unittest.main()
