#!/usr/bin/env python3
"""Deterministic regression suite for D-2427 (`gemini-sitecritic`):
1. Full content-body reachability across all live routes (`0` `non_blog_chrome_only_island_routes`,
   `0` `chrome_only_island_routes`, `0` `dead_end_routes`, `0` `entryway_and_consistency_defects`)
   via `/labs/cin-evals/` and `/labs/lab-overlays/` safety-paper and Stage 2 docket essay links.
2. Complete 32-of-32 Spec 05 explicit `:root[data-theme="light"]` and `:root[data-theme="dark"]`
   SVG `rect[fill=...]` theme-toggle parity, zero OS `prefers-color-scheme: dark` auto-inversion,
   `#8FD4B6`/`#F09D82` dark-mode tokens, and `<= 310px` / `>= 11px` mobile/desktop SVG bounds
   across every dossier in `site/content/labs/safety-papers/*.html`.
3. `1.00` four-pillar primary visitor funnel prose coverage across all 11 primary funnel routes
   (including `/about/principles/` `collective_heartbeat_and_self_rule == 1.00`), explicit
   `:root[data-theme="light"]` reset on `#ex-principles-floor` and `#ex-lab-overlays-topology`,
   `0` humanizer tells, `<= 22`-word median and `<= 35`-word maximum everyday sentence lengths,
   and five-primitive Base Thesis researcher provenance.
"""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import sys
import unittest
import xml.etree.ElementTree as ET


SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
CIN_LOOP_DIR = pathlib.Path("E:/CIN/loop")
if CIN_LOOP_DIR.is_dir() and str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))

ALL_THIRTY_TWO_SAFETY_SLUGS: tuple[str, ...] = (
    "anu-hmi",
    "apollo-research",
    "arc",
    "caisi",
    "cip",
    "conjecture",
    "dair-institute",
    "eleutherai",
    "epoch-ai",
    "eu-ai-office",
    "far-ai",
    "friston-ucl",
    "future-of-life",
    "georgetown-cset",
    "goodfire",
    "j-aisi",
    "kaist-anthropocentric",
    "krueger-lab",
    "levin-lab-tufts",
    "metr",
    "palisade-research",
    "pku-alignment",
    "plurality-institute",
    "rand-meselson",
    "redwood-research",
    "santa-fe-institute",
    "securedna",
    "singapore-aisi",
    "transluce",
    "truthful-ai",
    "uk-aisi",
    "us-aisi",
)

STAGE_TWO_DOCKET_ESSAY_ROUTES: tuple[str, ...] = (
    "/blog/why-autonomous-agents-lie-by-omission/",
    "/blog/when-an-algorithm-denies-your-doctors-order/",
    "/blog/why-ai-judges-cannot-replace-a-human-jury/",
    "/blog/why-rules-need-blueprints-before-code/",
)

CORE_BASE_THESIS_TERMS: tuple[str, ...] = (
    "Device Time",
    "IETF RATS",
    "9334",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "Signed Is Not True",
    "analog hole",
    "1:1",
    "information fiduciary",
    "Markov blanket",
    "capability lease",
    "IETF SCITT",
    "9943",
    "Ostrom",
    "Meidner",
)


class SitecriticSafetyIslands32SvgParityAndPrinciplesFunnelTests(unittest.TestCase):
    def test_all_32_safety_papers_have_explicit_light_and_dark_theme_toggle_svg_parity(self) -> None:
        safety_dir = CONTENT_DIR / "labs" / "safety-papers"
        found_slugs = tuple(sorted(p.stem for p in safety_dir.glob("*.html")))
        for slug in ALL_THIRTY_TWO_SAFETY_SLUGS:
            self.assertIn(slug, found_slugs, f"Missing safety paper {slug}.html")
            rel = f"labs/safety-papers/{slug}.html"
            raw = (safety_dir / f"{slug}.html").read_text(encoding="utf-8")
            fig_id = f"ex-saf-{slug}"
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")
            self.assertNotIn("prefers-color-scheme: dark", raw, f"{rel} must use explicit data-theme selectors")

            for required_css in (
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id} rect[fill="#FAF3EA"]',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(required_css, raw, f"{rel} missing Spec 05 theme rule {required_css!r}")

            fig_m = re.search(rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>', raw, flags=re.S)
            self.assertIsNotNone(fig_m, f"{rel} missing #{fig_id}")
            fig_html = fig_m.group(1)

            for cls_name, max_w in (("diagram-desktop", 960.0), ("diagram-mobile", 310.0)):
                svg_m = re.search(rf'<svg\b[^>]*class="[^"]*\b{cls_name}\b[^"]*"[^>]*>.*?</svg>', fig_html, flags=re.S)
                self.assertIsNotNone(svg_m, f"{rel} missing {cls_name}")
                root = ET.fromstring(svg_m.group(0))
                vb = [float(v) for v in root.attrib["viewBox"].split()]
                self.assertLessEqual(vb[2], max_w, f"{rel} {cls_name} viewBox width {vb[2]} > {max_w}")
                for elem in root.iter():
                    fs = elem.attrib.get("font-size")
                    if fs:
                        self.assertGreaterEqual(float(fs.replace("px", "")), 11.0, f"{rel} {cls_name} font-size < 11px")

    def test_cin_evals_lab_overlays_and_principles_links_and_light_resets(self) -> None:
        cin_evals = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        for slug in ALL_THIRTY_TWO_SAFETY_SLUGS:
            self.assertIn(
                f'/labs/safety-papers/{slug}/',
                cin_evals,
                f"labs/cin-evals.html missing content-body link to /labs/safety-papers/{slug}/",
            )
        for essay_route in STAGE_TWO_DOCKET_ESSAY_ROUTES:
            self.assertIn(essay_route, cin_evals, f"labs/cin-evals.html missing Stage 2 docket link {essay_route}")

        overlays = (CONTENT_DIR / "labs" / "lab-overlays.html").read_text(encoding="utf-8")
        self.assertIn(':root[data-theme="light"] #ex-lab-overlays-topology', overlays)
        for slug in ("goodfire", "transluce", "eleutherai", "eu-ai-office", "caisi", "levin-lab-tufts", "pku-alignment", "kaist-anthropocentric", "anu-hmi"):
            self.assertIn(f'/labs/safety-papers/{slug}/', overlays, f"labs/lab-overlays.html missing link to {slug}")

        principles = (CONTENT_DIR / "about" / "principles.html").read_text(encoding="utf-8")
        self.assertIn(':root[data-theme="light"] #ex-principles-floor', principles)
        self.assertIn('[data-theme="light"] #ex-principles-floor', principles)
        self.assertIn('/labs/lab-overlays/', principles)

        for rel in ("labs/cin-evals.html", "labs/lab-overlays.html", "about/principles.html"):
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked Base Thesis label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel} missing researcher aside")
            aside_text = html.unescape(re.sub(r"<[^>]+>", " ", "\n".join(asides)))
            for term in CORE_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), aside_text.lower(), f"{rel} researcher aside missing {term!r}")

            _, _, body = raw.split("---", 2)
            public_body = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
            public_body = re.sub(r'<section class="footnotes">.*?</section>', " ", public_body, flags=re.S)
            plain_all = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", public_body)).strip())
            self.assertNotIn("—", plain_all, f"{rel} contains em-dash in public prose")

            lengths: list[int] = []
            for p in re.findall(r"<p(?:\s+[^>]*)?>(.*?)</p>", public_body, flags=re.S):
                p_clean = html.unescape(
                    re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<sup>.*?</sup>", "", p, flags=re.S)))
                ).strip()
                for sent in re.split(r"(?<=[.!?])\s+", p_clean):
                    words = [w for w in sent.split() if w]
                    if len(words) >= 4:
                        lengths.append(len(words))
                        self.assertLessEqual(len(words), 35, f"{rel} sentence > 35 words: {sent}")
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel} median sentence > 22 words")

    def test_zero_body_islands_and_perfect_four_pillar_funnel_when_auditor_present(self) -> None:
        if not CIN_LOOP_DIR.is_dir():
            self.skipTest("E:/CIN/loop not mounted in standalone CI environment")
        import sitemap_ux_ontology_auditor as auditor  # type: ignore

        rep = auditor.audit_site(SITE_DIR)
        flow = rep["flow_graph_summary"]
        self.assertEqual(
            flow["non_blog_chrome_only_island_routes"],
            [],
            f"Expected 0 non-blog chrome-only islands, got {flow['non_blog_chrome_only_island_routes']}",
        )
        self.assertEqual(
            flow["chrome_only_island_routes"],
            [],
            f"Expected 0 total chrome-only islands, got {flow['chrome_only_island_routes']}",
        )
        self.assertEqual(flow["dead_end_routes"], [])
        self.assertEqual(rep["entryway_and_consistency_defects"], [])

        ps = rep["objective_coverage_funnel"]["pillar_summary"]
        for pillar_key, summary in ps.items():
            self.assertEqual(
                summary["funnel_mean_score"],
                1.0,
                f"Expected 1.00 funnel prose coverage on {pillar_key}, got {summary['funnel_mean_score']}",
            )


if __name__ == "__main__":
    unittest.main()
