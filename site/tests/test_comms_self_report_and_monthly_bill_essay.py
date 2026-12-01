import re
import unittest
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
ESSAY_PATH = SITE_ROOT / "content" / "blog" / "why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.html"
IMAGE_PATH = SITE_ROOT / "assets" / "img" / "post-why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.jpg"

REQUIRED_32_TERMS = [
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "IETF RFC 9334",
    "RFC 9334",
    "optical data diode",
    "IEC 61508",
    "C2PA",
    "Merkle",
    "Signed Is Not True",
    "analog hole",
    "Fu",
    "1:1",
    "Clark",
    "Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "3f + 1",
    "Wide Network Ledger",
    "Universal Basic Services",
    "Ostrom",
    "Meidner",
    "Stodder",
    "Meluso",
]


class CommsSelfReportAndMonthlyBillEssayTests(unittest.TestCase):
    def setUp(self) -> None:
        self.raw = ESSAY_PATH.read_text(encoding="utf-8")
        parts = self.raw.split("---", 2)
        self.assertEqual(len(parts), 3, "Missing YAML front-matter fences")
        self.front = parts[1]
        self.body = parts[2]

    def test_essay_and_watercolor_vignette_within_budget(self) -> None:
        self.assertTrue(ESSAY_PATH.exists(), "Essay file must exist")
        self.assertTrue(IMAGE_PATH.exists(), "Vignette JPEG must exist")
        size = IMAGE_PATH.stat().st_size
        self.assertGreater(size, 20_000, "Vignette JPEG unexpectedly small")
        self.assertLess(size, 300_000, f"Vignette JPEG exceeds 300 KB budget: {size}")
        data = IMAGE_PATH.read_bytes()
        self.assertEqual(data[:2], b"\xff\xd8", "Vignette must be a valid JPEG")
        self.assertIn("title: Why an agent's self-report and monthly bill cannot close an errand", self.front)
        self.assertIn("image: post-why-an-agents-self-report-and-monthly-bill-cannot-close-an-errand.jpg", self.front)

    def test_spec05_svg_desktop_mobile_and_dark_mode_parity(self) -> None:
        self.assertIn('id="ex-two-ledger-authority-sla"', self.body)
        self.assertIn("@media (prefers-color-scheme: dark)", self.body)
        self.assertIn('[data-theme="dark"] #ex-two-ledger-authority-sla', self.body)
        self.assertIn("#8FD4B6", self.body)
        self.assertIn("#F09D82", self.body)
        self.assertIn('class="diagram-desktop"', self.body)
        self.assertIn('class="diagram-mobile"', self.body)

        for svg_open in re.findall(r"<svg\b[^>]*>", self.body):
            self.assertNotIn('height="auto"', svg_open, f"Invalid SVG height=auto attribute: {svg_open}")

        font_sizes = [float(x) for x in re.findall(r'font-size="([0-9.]+)"', self.body)]
        self.assertTrue(font_sizes, "Expected SVG font-size attributes")
        for fs in font_sizes:
            self.assertGreaterEqual(fs, 11.0, f"Sub-11px SVG text found: {fs}")

        mobile_match = re.search(r'<svg class="diagram-mobile"[^>]*viewBox="0 0 (\d+) (\d+)"[^>]*>(.*?)</svg>', self.body, re.S)
        self.assertIsNotNone(mobile_match, "Missing mobile SVG diagram")
        self.assertLessEqual(int(mobile_match.group(1)), 330)
        for m in re.finditer(r'<text\b([^>]*)>(.*?)</text>', mobile_match.group(3), re.S):
            attrs, label = m.group(1), re.sub(r"<[^>]+>", "", m.group(2)).strip()
            x_m = re.search(r'\bx="([0-9.]+)"', attrs)
            fs_m = re.search(r'font-size="([0-9.]+)"', attrs)
            if x_m and fs_m and 'text-anchor="middle"' not in attrs:
                est_right = float(x_m.group(1)) + len(label) * float(fs_m.group(1)) * 0.51
                self.assertLessEqual(est_right, 315.0, f"Mobile SVG text too wide: {label} ({est_right:.1f}px)")

    def test_primary_citations_and_32_term_base_thesis_grounding(self) -> None:
        for citation in (
            "arXiv:2611.06989",
            "arXiv:2611.05632",
            "arXiv:2611.04182",
            "arXiv:2611.07508",
            "doi:10.1145/3176402",
            "doi:10.1098/rsif.2013.0475",
            "doi:10.1017/cbo9780511807763",
        ):
            self.assertIn(citation, self.body)

        for metric in ("99%", "0.24 percentage points", "61%", "2% to 4%"):
            self.assertIn(metric, self.body)

        aside_match = re.search(r'<aside class="for-researchers">(.*?)</aside>', self.body, re.S)
        self.assertIsNotNone(aside_match)
        aside = aside_match.group(1)
        for term in REQUIRED_32_TERMS:
            self.assertIn(term, aside, f"Missing Base Thesis term in researcher notes: {term}")

        visible = re.sub(r'<aside class="for-researchers">.*?</aside>', "", self.body, flags=re.S)
        visible = re.sub(r'<section class="footnotes">.*?</section>', "", visible, flags=re.S)
        for forbidden in ("Base Thesis", "Markov Blanket", "Exocortex", "SCITT", "D-1987"):
            self.assertNotIn(forbidden, visible)

    def test_voice_and_humanizer_invariants(self) -> None:
        visible = re.sub(r"<figure\b.*?</figure>", "", self.body, flags=re.S)
        visible = re.sub(r'<aside class="for-researchers">.*?</aside>', "", visible, flags=re.S)
        visible = re.sub(r'<section class="footnotes">.*?</section>', "", visible, flags=re.S)
        plain = re.sub(r"<[^>]+>", " ", visible)
        self.assertNotIn("\u2014", plain)
        self.assertNotIn("\u2013", plain)
        self.assertIsNone(re.search(r"\b(?:rather than|instead of|not just|not only)\b", plain, re.I))


if __name__ == "__main__":
    unittest.main()
