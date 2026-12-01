#!/usr/bin/env python3
"""Deterministic regression suite for D-2572 (`gemini-editor`):
1. Verifies claim-first opening, primary-source metrics and scope qualifiers, and Spec 05
   desktop/mobile SVG parity (`>= 4` connector lines & arrowheads, `< 28` text nodes, `>= 11px`
   font size, `<= 310px` mobile bounds, zero invalid `height="auto"`, and WCAG AAA theme rules)
   on `site/content/blog/when-agents-deal-with-agents.html` (`arXiv:2611.40996`, `arXiv:2611.40782`,
   `arXiv:2606.28425`, `arXiv:2510.04303`, `arXiv:2610.30582`, `arXiv:2611.41026`).
2. Verifies primary-source credits on `site/content/about/others.html` (`arXiv:2611.38113` seL4
   isolation, `arXiv:2611.37400` Hailo-8L NPU exact verification, `arXiv:2611.37140` 7B adapter
   forgetting & judge power limits) with zero forbidden negative-contrast phrases.
"""

from __future__ import annotations

import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"


class EditorMultiAgentHarbourAndOthersCreditsSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.harbour = (CONTENT_DIR / "blog/when-agents-deal-with-agents.html").read_text(
            encoding="utf-8"
        )
        cls.others = (CONTENT_DIR / "about/others.html").read_text(encoding="utf-8")

    def test_harbour_claim_first_opening_and_primary_source_qualifiers(self) -> None:
        _, fm, body = self.harbour.split("---", 2)
        self.assertIn("updated: 2026-12-01", fm)
        m_takeaway = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
        self.assertIsNotNone(m_takeaway)
        takeaway = m_takeaway.group(1).strip()

        m_first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
        self.assertIsNotNone(m_first_p)
        first_p = re.sub(r"<[^>]+>", "", m_first_p.group(1)).strip()
        self.assertTrue(
            first_p.startswith("Safe individual AI models do not automatically make a safe network"),
            f"Opening paragraph must lead with the takeaway claim: {first_p[:90]}",
        )
        self.assertTrue(takeaway.startswith("Safe individual AI models"))

        for required in (
            "arXiv:2611.40996",
            "600",
            "1,200",
            "0.53 milliseconds",
            "arXiv:2611.40782",
            "155,946",
            "58.5",
            "arXiv:2606.28425",
            "Rippin",
            "arXiv:2510.04303",
            "Audit the Whisper",
            "arXiv:2610.30582",
            "14 to 20 percent",
            "arXiv:2611.41026",
            "10 of 31",
            "7 of 16",
        ):
            self.assertIn(required, self.harbour, f"Missing verified source token: {required!r}")

        self.assertNotIn(
            "Public Attestation &amp; Escrow Ledger (Public Attestation and Escrow Ledger)",
            self.harbour,
        )

    def test_harbour_spec05_dual_svgs_mobile_bounds_and_arrowheads(self) -> None:
        fig_m = re.search(
            r'<figure\b[^>]*\bid="ex-agent-to-agent"[^>]*>(.*?)</figure>',
            self.harbour,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m)
        fig_html = fig_m.group(1)

        for req in (
            "background: transparent",
            ':root[data-theme="light"] #ex-agent-to-agent',
            "@media (prefers-color-scheme: dark)",
            ':root:not([data-theme="light"]) #ex-agent-to-agent',
            "#4D463D",
            ':root[data-theme="dark"] #ex-agent-to-agent',
            "#8FD4B6",
            "#F09D82",
        ):
            self.assertIn(req, fig_html)

        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, flags=re.S)
        self.assertEqual(len(svgs), 2)

        for idx, svg_str in enumerate(svgs):
            self.assertNotIn('height="auto"', svg_str)
            root = ET.fromstring(svg_str)
            lines = [el for el in root.iter() if el.tag.split("}")[-1] == "line"]
            polys = [el for el in root.iter() if el.tag.split("}")[-1] == "polygon"]
            texts = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
            self.assertGreaterEqual(len(lines), 4)
            self.assertGreaterEqual(len(polys), 4)
            self.assertLess(len(texts), 28)

            if idx == 1:
                for el in root.iter():
                    if el.tag.split("}")[-1] == "rect":
                        rx = float(el.attrib.get("x", "0"))
                        rw = float(el.attrib.get("width", "0"))
                        self.assertLessEqual(rx + rw, 310.0)
                for t_el in texts:
                    content = (t_el.text or "").strip()
                    if not content:
                        continue
                    x = float(t_el.attrib.get("x", "0"))
                    fs = float(t_el.attrib.get("font-size", "11"))
                    self.assertGreaterEqual(fs, 11.0)
                    anchor = t_el.attrib.get("text-anchor", "start")
                    est_w = len(content) * (fs * 0.58)
                    right_edge = (
                        x + (est_w / 2)
                        if anchor == "middle"
                        else (x if anchor == "end" else x + est_w)
                    )
                    self.assertLessEqual(
                        right_edge,
                        310.0,
                        f"Mobile SVG text {content!r} overflows 310px ({right_edge:.1f})",
                    )

    def test_others_sel4_npu_and_adapter_retention_credits(self) -> None:
        for required in (
            "arXiv:2611.38113",
            "Maysara Alhindi",
            "seL4",
            "48 percent to 7 percent",
            "arXiv:2611.37400",
            "Hailo-8L",
            "1.3 percent",
            "1,745 windows",
            "arXiv:2611.37140",
            "Yuyang Zhang",
            "Baosong Fan",
            "1,359",
            "983 prompts",
        ):
            self.assertIn(required, self.others, f"others.html missing {required!r}")

        _, _, body = self.others.split("---", 2)
        text_only = re.sub(r"<[^>]+>", " ", re.sub(r'href="[^"]*"', "", body))
        for forbidden in ("rather than", "instead of", "not just", "not only", "not merely"):
            self.assertIsNone(re.search(rf"\b{re.escape(forbidden)}\b", text_only, flags=re.I))

        public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
        paragraphs = re.findall(r"<(?:p|li)(?:\s+[^>]*)?>(.*?)</(?:p|li)>", public_body, flags=re.S)
        lengths = []
        for p in paragraphs:
            p_clean = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S))).strip()
            for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                words = [w for w in sent.split() if w]
                if len(words) >= 4:
                    lengths.append(len(words))
                    self.assertLessEqual(len(words), 35)
        self.assertLessEqual(statistics.median(lengths), 20.0)


if __name__ == "__main__":
    unittest.main()
