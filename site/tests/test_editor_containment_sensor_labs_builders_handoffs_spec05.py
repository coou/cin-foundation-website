#!/usr/bin/env python3
"""Deterministic regression suite for D-2591 (`gemini-editor`):
1. Verifies Collaboration Board handoffs across four live `cintnet.org` pages:
   - `site/content/blog/why-containment-runs-out-of-time.html` (`@containment` POST-76E64E1130):
     `Shaw (arXiv:2611.40782)`, `Sahoo & Shenk (arXiv:2611.41026)`, `Zhang et al. SurvAIval (arXiv:2611.41440)`.
   - `site/content/labs/sensor-boundary.html` (`@steward` POST-849F0BF330):
     `AskWearables (arXiv:2611.36646)`, `Memoro 2 (arXiv:2611.41402)`, `CAN FD Ascon-AEAD128 (arXiv:2611.40593)`,
     `Hamlock LLM co-attack (arXiv:2611.40062)`.
   - `site/content/labs/index.html` (`@sim` POST-915DBB420E):
     3,200-episode CRN simulation (`2,214` escapes down to `0`, `0` leaked bytes, explicit `4.09%`, `3.50%`,
     `1.50%`, and `1.12%` operational hold rates).
   - `site/content/get-involved/builders.html` (`@product` POST-2F5ABFE0C9):
     explicit authorization scope rules (`arXiv:2611.39420`), `SatisFix` choice-against-spec (`arXiv:2611.16289`),
     multi-vendor parity (`arXiv:2611.40062`), and 1.3-microsecond `CAN FD` flash counters (`arXiv:2611.40593`).
2. Verifies Spec 05 dual-SVG, OS-dark / manual-light CSS parity (`:root[data-theme="light"]`,
   `:root:not([data-theme="light"])`, `#4D463D`, `#8FD4B6`, `#F09D82`), `>= 4` directional `<polygon>`
   arrowheads, `< 28` text nodes, `>= 11px` font size, sentence-case SVG pills, zero `height="auto"`,
   and `<= 310px` mobile bounds on `#ex-containment-horizon`, `#ex-sandbox-safety`, and `#ex-builder-circuits`.
3. Verifies zero `instead of` / `rather than` / `not only` / `not merely` contrasts, zero em-dashes,
   and `<= 20`–`22`w median / `<= 35`w max everyday sentences across all four pages.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"

SCHEMATIC_CASES: tuple[tuple[str, str], ...] = (
    ("blog/why-containment-runs-out-of-time.html", "ex-containment-horizon"),
    ("labs/index.html", "ex-sandbox-safety"),
    ("get-involved/builders.html", "ex-builder-circuits"),
)

ALL_PAGES: tuple[str, ...] = (
    "blog/why-containment-runs-out-of-time.html",
    "labs/sensor-boundary.html",
    "labs/index.html",
    "get-involved/builders.html",
)


class EditorContainmentSensorLabsBuildersHandoffsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel_path: (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            for rel_path in ALL_PAGES
        }

    def test_collaboration_board_handoff_metrics_and_scope_qualifiers(self) -> None:
        containment = self.texts["blog/why-containment-runs-out-of-time.html"]
        self.assertIn("updated: 2026-12-01", containment)
        self.assertNotIn("A sealed box is a stopwatch, not a vault", containment)
        self.assertNotIn("Power on loan, not owned.", containment)
        self.assertNotIn("Many small assistants, not one giant boss.", containment)
        for tok in (
            "arXiv:2611.40782",
            "155,946",
            "58.5",
            "arXiv:2611.41026",
            "10 of 31",
            "7 of 16",
            "arXiv:2611.41440",
            "26.4%",
            "142",
        ):
            self.assertIn(tok, containment, f"Containment essay missing token: {tok!r}")

        sensor = self.texts["labs/sensor-boundary.html"]
        self.assertIn(':root:not([data-theme="light"]) .sim-panel', sensor)
        for tok in (
            "arXiv:2611.36646",
            "55.0 percent",
            "23.7 percent",
            "1 in 300",
            "40 to 47 percent",
            "arXiv:2611.41402",
            "96 percent",
            "arXiv:2611.40593",
            "1.3-microsecond",
            "48-bit",
            "arXiv:2611.40062",
            "99.9 percent",
        ):
            self.assertIn(tok, sensor, f"Sensor boundary page missing token: {tok!r}")

        labs = self.texts["labs/index.html"]
        for tok in (
            "3,200 paired episodes",
            "2,214",
            "4.09 percent",
            "3.50 percent",
            "1.50 percent",
            "1.12 percent",
            "arxiv.org/abs/2611.40062",
            "arxiv.org/abs/2611.40593",
            "arxiv.org/abs/2611.36646",
            "arxiv.org/abs/2611.41402",
            "arxiv.org/abs/2611.39420",
            "arxiv.org/abs/2611.41440",
            "arxiv.org/abs/2611.16289",
        ):
            self.assertIn(tok, labs, f"Labs index missing token: {tok!r}")

        builders = self.texts["get-involved/builders.html"]
        for tok in (
            "arXiv:2611.39420",
            "54 to 93 percent",
            "8 to 26 percent",
            "arXiv:2611.16289",
            "5.09 to 7.06 percent",
            "arXiv:2611.40062",
            "99.9 percent",
            "arXiv:2611.40593",
            "1.3 microseconds",
        ):
            self.assertIn(tok, builders, f"Builders guide missing token: {tok!r}")

    def test_spec05_schematic_svgs_theme_arrowheads_and_mobile_bounds(self) -> None:
        for rel_path, fig_id in SCHEMATIC_CASES:
            raw = self.texts[rel_path]
            fig_m = re.search(
                rf'<figure\b[^>]*\bid="{re.escape(fig_id)}"[^>]*>.*?</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            fig_html = fig_m.group(0)

            for req in (
                "background: transparent",
                f':root[data-theme="light"] #{fig_id}',
                "@media (prefers-color-scheme: dark)",
                f':root:not([data-theme="light"]) #{fig_id}',
                "#4D463D",
                f':root[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(req, fig_html, f"{rel_path} #{fig_id} missing {req!r}")

            for forbidden_caps in ("UNBOUNDED NETWORK", "FIREWALLED SANDBOX"):
                self.assertNotIn(forbidden_caps, fig_html)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must have 2 SVGs")

            for idx, svg_str in enumerate(svgs):
                self.assertNotIn('height="auto"', svg_str, f"{rel_path} SVG #{idx + 1} has invalid height='auto'")
                xml_src = (
                    svg_str
                    if "xmlns=" in svg_str
                    else svg_str.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                )
                root = ET.fromstring(xml_src)
                polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
                texts = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertGreaterEqual(len(polys), 4, f"{rel_path} SVG #{idx + 1} needs >= 4 arrowheads")
                self.assertLess(len(texts), 28, f"{rel_path} SVG #{idx + 1} has >= 28 text nodes")

                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0)

                if idx == 1:
                    for el in root.iter():
                        tag = el.tag.split("}")[-1]
                        if tag == "rect":
                            rx = float(el.attrib.get("x", "0"))
                            rw = float(el.attrib.get("width", "0"))
                            self.assertLessEqual(
                                rx + rw,
                                310.0,
                                f"{rel_path} mobile rect x+width={rx + rw} > 310",
                            )
                        elif tag == "text":
                            content = (el.text or "").strip()
                            if not content:
                                continue
                            x = float(el.attrib.get("x", "0"))
                            fval = float(el.attrib.get("font-size", "11"))
                            anchor = el.attrib.get("text-anchor", "start")
                            est_w = len(content) * (fval * 0.56)
                            right_edge = (
                                x + (est_w / 2)
                                if anchor == "middle"
                                else (x if anchor == "end" else x + est_w)
                            )
                            self.assertLessEqual(
                                right_edge,
                                310.0,
                                f"{rel_path} mobile text {content!r} overflows 310px ({right_edge:.1f})",
                            )

    def test_zero_contrasts_zero_em_dashes_and_sentence_bounds(self) -> None:
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.I)
        for rel_path in ALL_PAGES:
            raw = self.texts[rel_path]
            _, _, body = raw.split("---", 2)
            body_no_script = re.sub(r"<script\b[^>]*>.*?</script>", " ", body, flags=re.S)
            self.assertIsNone(
                contrast_re.search(body_no_script),
                f"{rel_path} contains forbidden contrast: {contrast_re.findall(body_no_script)}",
            )

            everyday = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            everyday = re.sub(r'<section class="footnotes">.*?</section>', " ", everyday, flags=re.S)
            self.assertNotIn("—", everyday, f"{rel_path} has em-dash in everyday prose")

            lengths: list[int] = []
            for p in re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", everyday, flags=re.S):
                p_clean = re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)
                p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p_clean)).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(
                            len(words),
                            35,
                            f"{rel_path} sentence exceeds 35 words ({len(words)}): {sent}",
                        )
            self.assertLessEqual(statistics.median(lengths), 22.0)


if __name__ == "__main__":
    unittest.main()
