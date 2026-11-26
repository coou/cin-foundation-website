#!/usr/bin/env python3
"""Deterministic regression suite for D-2397 (`gemini-sitecritic`):
1. `/labs/scenario-2035/` Spec 05 dark-mode hinge separation, `@media (prefers-color-scheme: dark)`
   parity, `.cta-row` forward journey, ARIA `role="tabpanel"` + roving keyboard navigation +
   `URLSearchParams` / `history.replaceState` deep linking in `scenario-2035.js`, and zero negative contrasts.
2. `/labs/cin-evals/` roving keyboard navigation + `URLSearchParams` / `history.replaceState`
   deep linking in `cin-evals.js`.
3. Complete 62-term, 9-citation, 8-URL five-primitive Base Thesis provenance across both
   `/labs/scenario-2035/` and `/labs/cin-evals/` with zero internal label leaks.
4. Full content-body cross-link connectivity (`inbound >= 2` and `Related essays:` / `Related reading:`
   outbound navigation) across 14 conflict-free blog essays, with `<= 22`-word median and `<= 35`-word
   maximum everyday sentence lengths.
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
JS_DIR = SITE_DIR / "assets" / "js"

LAB_PAGES: tuple[str, ...] = (
    "labs/scenario-2035.html",
    "labs/cin-evals.html",
)

FOURTEEN_BLOG_ESSAYS: tuple[str, ...] = (
    "blog/beyond-the-dystopian-script-why-ai-labs-need-a-better-story-of-society.html",
    "blog/how-people-labs-governments-and-industry-can-win-on-an-open-ledger.html",
    "blog/one-election-cycle-for-the-industrial-revolution.html",
    "blog/testing-closed-ai-models-without-leaking-secrets.html",
    "blog/the-king-lear-trap-why-flattery-is-not-loyalty.html",
    "blog/when-the-person-building-the-safeguards-tells-you-to-be-angry.html",
    "blog/why-a-checked-proof-can-still-solve-the-wrong-problem.html",
    "blog/why-a-chore-shortcut-should-not-become-a-standing-habit.html",
    "blog/why-a-rehearsal-copy-beats-a-hundred-pop-up-alerts.html",
    "blog/why-faster-code-still-waits-on-the-test-bench.html",
    "blog/why-safety-checks-must-open-the-attachments-and-lock-your-scorecard.html",
    "blog/why-shared-ai-servers-leak-across-tenants.html",
    "blog/why-showing-its-work-does-not-make-an-ai-honest.html",
    "blog/why-workplace-ai-gateways-need-capability-leases-and-canary-traps.html",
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
    "9334",
    "optical data diode",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu",
    "Xu",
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
    "9943",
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

REQUIRED_EIGHT_SOURCE_URLS: tuple[str, ...] = (
    "10.1145/3176402",
    "rfc9334",
    "c2pa.org/specifications/specifications/2.1/specs/c2pa_specification.html",
    "information-fiduciaries-and-first-amendment",
    "10.1098/rsif.2013.0475",
    "10.1145/365230.365252",
    "rfc9943",
    "employeeinvestme0000meid",
)


class SitecriticScenario2035CinevalsAndEssayGraphSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.scenario_html = (CONTENT_DIR / "labs" / "scenario-2035.html").read_text(encoding="utf-8")
        cls.cin_evals_html = (CONTENT_DIR / "labs" / "cin-evals.html").read_text(encoding="utf-8")
        cls.scenario_js = (JS_DIR / "scenario-2035.js").read_text(encoding="utf-8")
        cls.cin_evals_js = (JS_DIR / "cin-evals.js").read_text(encoding="utf-8")
        cls.all_html = {
            p.relative_to(CONTENT_DIR).as_posix(): p.read_text(encoding="utf-8")
            for p in sorted(CONTENT_DIR.rglob("*.html"))
        }

    def test_scenario_2035_dark_mode_hinge_separation_cta_and_zero_negative_contrasts(self) -> None:
        for token in (
            ':root:not([data-theme="light"]) .sc-cast',
            ':root:not([data-theme="light"]) .sc-obj-item',
            '[data-theme="dark"] #ex-scenario-2035-hinge rect[fill="#FAF3EA"]',
            "#18161E",
            "#221F2A",
            'role="tabpanel"',
            'aria-controls="timeline-cin"',
            'aria-controls="timeline-unfused"',
            'class="cta-row"',
            'href="/labs/cin-evals/"',
        ):
            self.assertIn(token, self.scenario_html, f"scenario-2035.html missing {token!r}")

        fig_m = re.search(
            r'<figure\b[^>]*id="ex-scenario-2035-hinge"[^>]*>.*?</figure>',
            self.scenario_html,
            flags=re.S,
        )
        self.assertIsNotNone(fig_m)
        for view_cls in ("diagram-desktop", "diagram-mobile"):
            svg_m = re.search(
                rf'<svg\b[^>]*class="[^"]*\b{view_cls}\b[^"]*"[^>]*>.*?</svg>',
                fig_m.group(0),
                flags=re.S,
            )
            self.assertIsNotNone(svg_m, f"scenario-2035 missing {view_cls}")
            svg_str = svg_m.group(0)
            ET.fromstring(svg_str)
            self.assertGreaterEqual(len(re.findall(r"<line\b", svg_str)), 3)
            self.assertGreaterEqual(len(re.findall(r"<polygon\b", svg_str)), 3)

        _, _, body = self.scenario_html.split("---", 2)
        everyday = re.sub(r"<(style|script|figure|svg|aside)[^>]*>.*?</\1>", " ", body, flags=re.S)
        everyday = re.sub(r'<section class="footnotes">.*?</section>', " ", everyday, flags=re.S)
        plain = re.sub(r"<[^>]+>", " ", everyday)
        self.assertIsNone(re.search(r"\brather than\b|\binstead of\b", plain, flags=re.I))

    def test_progressive_js_roving_keyboard_and_zero_tracking_url_state(self) -> None:
        for js_name, js_src in (("scenario-2035.js", self.scenario_js), ("cin-evals.js", self.cin_evals_js)):
            for required in ("URLSearchParams", "replaceState", "ArrowRight", "ArrowLeft", "Home", "End", "tabindex"):
                self.assertIn(required, js_src, f"{js_name} missing progressive UX hook {required!r}")
            for forbidden in (".innerHTML", "outerHTML", "insertAdjacentHTML", "fetch(", "XMLHttpRequest", "sendBeacon"):
                self.assertNotIn(forbidden, js_src, f"{js_name} contains forbidden call {forbidden!r}")

    def test_62_term_base_thesis_and_eight_source_urls_on_both_labs(self) -> None:
        for rel_path in LAB_PAGES:
            raw = self.all_html[rel_path]
            self.assertNotIn("base thesis", raw.lower(), f"{rel_path} leaked Base Thesis label")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel_path} missing researcher aside")
            aside_plain = html.unescape(re.sub(r"<[^>]+>", " ", "\n".join(asides)))
            aside_raw_unescaped = html.unescape("\n".join(asides))
            combined = aside_plain + "\n" + aside_raw_unescaped

            for term in REQUIRED_BASE_THESIS_TERMS:
                self.assertIn(term.lower(), combined.lower(), f"{rel_path} missing Base Thesis term {term!r}")
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(cite, combined, f"{rel_path} missing canonical citation {cite!r}")

            fn_m = re.search(r'<section\b[^>]*class=["\'][^"\']*footnotes[^"\']*["\'][^>]*>(.*?)</section>', raw, flags=re.S)
            self.assertIsNotNone(fn_m, f"{rel_path} missing footnotes")
            fn_lower = fn_m.group(1).lower()
            for url_token in REQUIRED_EIGHT_SOURCE_URLS:
                self.assertIn(url_token, fn_lower, f"{rel_path} missing primary URL {url_token!r}")

    def test_fourteen_essays_crosslinked_inbound_and_sentence_rhythm(self) -> None:
        for rel_path in FOURTEEN_BLOG_ESSAYS:
            raw = self.all_html[rel_path]
            self.assertTrue(
                ("Related essays:" in raw) or ("Related reading:" in raw),
                f"{rel_path} missing Related essays / Related reading cross-links",
            )
            route = "/" + rel_path.removesuffix(".html") + "/"
            inbound_sources = [
                src_rel for src_rel, src_raw in self.all_html.items()
                if src_rel != rel_path and route in src_raw
            ]
            self.assertGreaterEqual(
                len(inbound_sources),
                2,
                f"{rel_path} has fewer than 2 inbound body links ({inbound_sources})",
            )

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
            self.assertLessEqual(statistics.median(lengths), 22.0, f"{rel_path} median sentence > 22 words")


if __name__ == "__main__":
    unittest.main()
