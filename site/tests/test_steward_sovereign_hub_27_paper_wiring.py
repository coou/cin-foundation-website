#!/usr/bin/env python3
"""Regression tests for wiring all 27 live sovereign and multilateral governance papers
across site/content/labs/sovereign-papers/index.html and site/assets/js/sovereign-authorities.js (D-2060)."""

from pathlib import Path
import re
import statistics
import unittest

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
SP_DIR = SITE_ROOT / "content" / "labs" / "sovereign-papers"
HUB_PATH = SP_DIR / "index.html"
JS_PATH = SITE_ROOT / "assets" / "js" / "sovereign-authorities.js"

EXPECTED_27_SOVEREIGN_PAPERS = (
    ("SOV-01", "united-states"),
    ("SOV-02", "china"),
    ("SOV-03", "european-union"),
    ("SOV-04", "united-kingdom"),
    ("SOV-05", "canada"),
    ("SOV-06", "japan"),
    ("SOV-09", "india"),
    ("SOV-10", "france"),
    ("SOV-12", "switzerland"),
    ("SOV-13", "australia"),
    ("SOV-14", "brazil"),
    ("SOV-15", "united-arab-emirates"),
    ("SOV-16", "taiwan"),
    ("SOV-17", "nordic-baltic"),
    ("SOV-18", "kenya-african-union"),
    ("SOV-19", "mexico-latam"),
    ("SOV-20", "israel"),
    ("MUL-01", "un-multilateral"),
    ("MUL-02", "in-aisi-network"),
    ("MUL-03", "g7-hiroshima"),
    ("MUL-04", "oecd-aigo"),
    ("MUL-05", "council-of-europe"),
    ("MUL-06", "ilo-tripartite"),
    ("MUL-07", "ietf-w3c-c2pa"),
    ("MUL-08", "iso-iec-ieee"),
    ("MUL-09", "brics-south-coop"),
    ("MUL-10", "itu-telecom"),
)


class StewardSovereignHub27PaperWiringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.hub_html = HUB_PATH.read_text(encoding="utf-8")
        cls.js_text = JS_PATH.read_text(encoding="utf-8")

    def test_all_twenty_seven_live_papers_wired_in_hub_cards_and_roster_table(self) -> None:
        """Every one of the 27 published sovereign/multilateral papers must have a dedicated
        #card-<slug> hub card, a .lp-paper-btn link, and a Full Paper roster table row."""
        table_match = re.search(
            r'<table\b[^>]*class=["\'][^"\']*lp-roster-table[^"\']*["\'][^>]*>(.*?)</table>',
            self.hub_html,
            re.DOTALL,
        )
        self.assertIsNotNone(table_match, "Missing .lp-roster-table in sovereign-papers/index.html")
        table_html = table_match.group(1)

        for code, slug in EXPECTED_27_SOVEREIGN_PAPERS:
            paper_file = SP_DIR / f"{slug}.html"
            self.assertTrue(paper_file.exists(), f"Missing sovereign paper source file: {paper_file}")
            route = f"/labs/sovereign-papers/{slug}/"
            self.assertIn(
                f'id="card-{slug}"',
                self.hub_html,
                f"sovereign-papers/index.html missing card #card-{slug}",
            )
            self.assertRegex(
                self.hub_html,
                rf'<a\b[^>]*class=["\'][^"\']*lp-paper-btn[^"\']*["\'][^>]*href=["\']{re.escape(route)}["\']',
                f"sovereign-papers/index.html missing .lp-paper-btn for {route}",
            )
            self.assertRegex(
                table_html,
                rf"<tr><td><code>{re.escape(code)}</code></td>.*?href=[\"']{re.escape(route)}[\"']><strong>Full Paper ↗</strong></a></td></tr>",
                f"Roster table row for {code} does not link Full Paper to {route}",
            )

    def test_sovereign_authorities_js_maps_all_twenty_seven_live_routes_pure_dom(self) -> None:
        """sovereign-authorities.js must map all 27 live SOV-*/MUL-* codes to real paper files
        while keeping pure-DOM rendering free of innerHTML, outerHTML, and network fetch calls."""
        self.assertNotIn("innerHTML", self.js_text)
        self.assertNotIn("outerHTML", self.js_text)
        self.assertNotIn("fetch(", self.js_text)

        routes_match = re.search(
            r"var\s+LIVE_SOVEREIGN_PAPER_ROUTES\s*=\s*\{(.*?)\};",
            self.js_text,
            re.DOTALL,
        )
        self.assertIsNotNone(routes_match, "Missing LIVE_SOVEREIGN_PAPER_ROUTES in sovereign-authorities.js")
        block = routes_match.group(1)
        mapped = dict(re.findall(r'"((?:SOV|MUL)-\d{2})"\s*:\s*"(/labs/sovereign-papers/(?:[a-z0-9-]+)/)"', block))

        for code, slug in EXPECTED_27_SOVEREIGN_PAPERS:
            expected_route = f"/labs/sovereign-papers/{slug}/"
            self.assertEqual(
                mapped.get(code),
                expected_route,
                f"sovereign-authorities.js missing or mismatched route for {code}",
            )

        for code, route in mapped.items():
            slug = route.strip("/").split("/")[-1]
            self.assertTrue(
                (SP_DIR / f"{slug}.html").exists(),
                f"LIVE_SOVEREIGN_PAPER_ROUTES[{code}] points to missing file {slug}.html",
            )

    def test_hub_voice_anti_leak_and_sentence_bounds(self) -> None:
        """Updated hub prose must preserve <= 20-word median, <= 35-word max sentences,
        zero negative contrasts, zero em-dashes, and zero leaked internal architecture labels."""
        body = self.hub_html.split("---\n", 2)[2]
        body_no_aside = re.sub(r'<aside class="for-researchers">.*?</aside>', " ", body, flags=re.DOTALL)
        body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)

        for forbidden in (
            "—",
            "rather than",
            "instead of",
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
            "Private Autobiographical Ledger",
            "Public Attestation",
            "Wide Network Ledger",
        ):
            self.assertNotIn(forbidden, body_no_aside, f"Forbidden token '{forbidden}' in everyday hub body")

        sentences = []
        for p in re.findall(r"<p\b[^>]*>(.*?)</p>", body_no_aside, flags=re.DOTALL):
            if "lp-sec-kicker" in p:
                continue
            ct = re.sub(r"<sup>.*?</sup>", "", p)
            ct = re.sub(r"<[^>]+>", " ", ct)
            ct = re.sub(r"\s+", " ", ct).strip()
            for s in re.split(r"(?<=[.!?])\s+", ct):
                if len(s.split()) > 3:
                    sentences.append(s)
        counts = [len(s.split()) for s in sentences]
        self.assertLessEqual(statistics.median(counts), 20.0)
        self.assertLessEqual(max(counts), 35)


if __name__ == "__main__":
    unittest.main()
