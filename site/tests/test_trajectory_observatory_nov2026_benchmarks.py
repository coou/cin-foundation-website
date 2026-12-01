import html
import json
import pathlib
import re
import statistics
import sys
import unittest

SITE_ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SITE_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prose  # noqa: E402

OBSERVATORY_PATH = SITE_ROOT / "content" / "labs" / "observatory.html"
ARXIV_CACHE_PATH = SCRIPTS_DIR / "arxiv_cache.json"

CITED_ARXIV_SPECS = {
    "2611.41440": ("Zhang", "SurvAIval"),
    "2611.16289": ("Wang", "Specification Satisficing"),
    "2611.32946": ("Koc", "ShellBench"),
    "2611.36646": ("Kodathala", "AskWearables"),
}

FORBIDDEN_EVERYDAY_LEAKS = (
    "Base " + "Thesis",
    "Markov " + "Blanket",
    "Exocortex",
    "Private Autobiographical Ledger",
    "Wide Network Ledger",
    "MMCT",
    "D-2580",
)


def extract_everyday_body(raw: str) -> str:
    body = raw.split("---", 2)[2] if raw.startswith("---") else raw
    clean = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    clean = re.sub(r'<section class="footnotes"[^>]*>.*?</section>', " ", clean, flags=re.S | re.I)
    return clean


def audit_everyday_problems(raw: str) -> list[str]:
    clean = extract_everyday_body(raw)
    problems: list[str] = []
    for leak in FORBIDDEN_EVERYDAY_LEAKS:
        if leak.lower() in clean.lower():
            problems.append(f"leaked internal label: {leak}")
    if "\u2014" in clean:
        problems.append("em-dash present in everyday prose")
    blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S)
    lengths: list[int] = []
    for blk in blocks:
        plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
        plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
        plain = re.sub(r"\s+", " ", plain).strip()
        for sent in re.split(r"(?<=[.!?])\s+", plain):
            words = sent.split()
            if len(words) > 2:
                lengths.append(len(words))
    if not lengths:
        problems.append("no body sentences extracted")
    else:
        med = statistics.median(lengths)
        mx = max(lengths)
        if med > 22.0:
            problems.append(f"median sentence length {med:.1f} > 22.0")
        if mx > 35:
            problems.append(f"max sentence length {mx} > 35")
    return problems


class TestTrajectoryObservatoryNov2026Benchmarks(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.content = OBSERVATORY_PATH.read_text(encoding="utf-8")
        cls.cache = json.loads(ARXIV_CACHE_PATH.read_text(encoding="utf-8"))

    def test_arxiv_provenance_and_cache_parity(self) -> None:
        for aid, (author_sub, title_sub) in CITED_ARXIV_SPECS.items():
            self.assertIn(f"arXiv:{aid}" if f"arXiv:{aid}" in self.content else f"arxiv.org/abs/{aid}", self.content)
            self.assertIn(author_sub, self.content, f"observatory.html missing author '{author_sub}'")
            self.assertIn(title_sub, self.content, f"observatory.html missing title '{title_sub}'")
            self.assertIn(aid, self.cache, f"arxiv_cache.json missing {aid}")
            self.assertIn(title_sub.lower(), self.cache[aid]["title"].lower())

    def test_exact_primary_metrics_and_footnotes(self) -> None:
        for expected in (
            "#fn63",
            "#fn64",
            "#fn65",
            "#fn66",
            "26.4 percent",
            "142",
            "5.09 percent",
            "7.06 percent",
            "53,100",
            "62.5 percent",
            "61.4 percent",
            "1 in 300",
        ):
            self.assertIn(expected, self.content, f"Missing expected metric or anchor: {expected}")

    def test_everyday_prose_cadence_and_zero_tells(self) -> None:
        self.assertEqual(audit_everyday_problems(self.content), [])
        metrics = prose.measure(self.content)
        for key in prose.NEW_PAGE_LIMITS:
            self.assertEqual(metrics[key], 0, f"observatory.html triggered prose metric {key}={metrics[key]}")

    def test_adversarial_leak_and_ceiling_detector(self) -> None:
        mutated = self.content.replace(
            '<div class="obs-calib-ledger"',
            "<p>This synthetic Base Thesis Markov Blanket sentence intentionally stretches far "
            "beyond the strict thirty-five word readability limit by piling extra clauses and "
            "redundant adjectives onto a single long paragraph so that our automated audit catches regressions before submit.</p>\n"
            '<div class="obs-calib-ledger"',
            1,
        )
        probs = audit_everyday_problems(mutated)
        self.assertTrue(any("Base Thesis" in p for p in probs), probs)
        self.assertTrue(any("Markov Blanket" in p for p in probs), probs)
        self.assertTrue(any("max sentence length" in p for p in probs), probs)


if __name__ == "__main__":
    unittest.main()
