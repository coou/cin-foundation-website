#!/usr/bin/env python3
"""Deterministic regression suite for D-2559 (`gemini-publisher`):
- Grounds November 2026 statutory 60-to-90-day self-improvement waiting-period receipts
  (`darioamodei.com`, `openai.com`, `metr.org`, `IETF SCITT` `RFC 9943`) and `NEXCOL`
  15-minute `OCap` public-portal isolation (`canada.ca`, 30 November 2026) across
  `site/content/get-involved/policy.html` and
  `site/content/blog/why-a-guided-tour-is-not-a-safety-inspection.html`.
- Reflects pending November 30 `@publisher` podcast handoffs (`ZlJ_oq47eXg` at 00:00, 06:19
  and `aUBVDF7GoWE` at 02:54, 15:30) with bidirectional body links.
- Upgrades `#ex-policy-procurement-gates` to Spec 05 WCAG AAA OS-dark `<figcaption>` contrast
  (`#4D463D` on `#FAF3EA`, >= 7.0:1), `:root[data-theme="dark"]` parity, and guarded
  `:root:not([data-theme="light"])` dark-mode selectors.
- Enforces `< 20.0w` sentence median, `<= 35w` max sentence, zero em-dashes, and zero leaked
  internal labels in everyday body prose.
"""

from __future__ import annotations

import html
import pathlib
import re
import statistics
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
POLICY_REL = "get-involved/policy.html"
ESSAY_REL = "blog/why-a-guided-tour-is-not-a-safety-inspection.html"

FORBIDDEN_BODY_LEAKS: tuple[str, ...] = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 1",
    "Primitive 2",
    "Primitive 3",
    "Primitive 4",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
    "NEXCOL",
    "OCap",
)

SHARED_PRIMARY_URLS: tuple[str, ...] = (
    "https://darioamodei.com/post/we-must-pace-the-frontier-part-2",
    "https://openai.com/index/people-must-remain-in-control-of-the-future/",
    "https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/",
    "https://www.canada.ca/en/treasury-board-secretariat/news/2026/11/statement-from-the-office-of-the-chief-information-officer-of-the-government-of-canada-on-cyber-threat-activity.html",
    "https://www.canada.ca/en/global-affairs/news/2026/11/statement-by-minister-of-foreign-affairs-on-cyber-security-breach.html",
)


def _srgb_channel_to_linear(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (
        0.2126 * _srgb_channel_to_linear(r)
        + 0.7152 * _srgb_channel_to_linear(g)
        + 0.0722 * _srgb_channel_to_linear(b)
    )


def _contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1 = _relative_luminance(fg_hex)
    l2 = _relative_luminance(bg_hex)
    bright, dark = (l1, l2) if l1 >= l2 else (l2, l1)
    return (bright + 0.05) / (dark + 0.05)


def _extract_prefers_dark_blocks(css: str) -> list[str]:
    blocks: list[str] = []
    marker = "@media (prefers-color-scheme: dark)"
    idx = 0
    while True:
        pos = css.find(marker, idx)
        if pos == -1:
            break
        brace_open = css.find("{", pos)
        if brace_open == -1:
            break
        depth = 1
        cur = brace_open + 1
        while cur < len(css) and depth > 0:
            if css[cur] == "{":
                depth += 1
            elif css[cur] == "}":
                depth -= 1
            cur += 1
        blocks.append(css[brace_open + 1 : cur - 1])
        idx = cur
    return blocks


def _strip_to_everyday_body(raw: str) -> str:
    parts = raw.split("---", 2)
    body = parts[2] if len(parts) == 3 else raw
    clean = re.sub(
        r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>",
        " ",
        body,
        flags=re.S | re.I,
    )
    return re.sub(
        r'<section class="footnotes".*?</section>',
        " ",
        clean,
        flags=re.S | re.I,
    )


def _body_median_and_max(raw: str) -> tuple[float, int]:
    clean = _strip_to_everyday_body(raw)
    blocks = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", clean, flags=re.S)
    lengths: list[int] = []
    for blk in blocks:
        plain = re.sub(r"<sup[^>]*>.*?</sup>", "", blk)
        plain = html.unescape(re.sub(r"<[^>]+>", " ", plain))
        plain = re.sub(r"\s+", " ", plain).strip()
        for sent in re.split(r"(?<=[.!?])\s+", plain):
            if len(sent.split()) > 3:
                lengths.append(len(sent.split()))
    return statistics.median(lengths), max(lengths)


class PublisherWaitingPeriodReceiptsAndNexcolIsolationTests(unittest.TestCase):
    def test_01_primary_sources_and_podcast_handoffs_grounded(self) -> None:
        policy_txt = (CONTENT_DIR / POLICY_REL).read_text(encoding="utf-8")
        essay_txt = (CONTENT_DIR / ESSAY_REL).read_text(encoding="utf-8")

        for url in SHARED_PRIMARY_URLS:
            self.assertIn(url, policy_txt, f"policy.html missing {url}")
            self.assertIn(url, essay_txt, f"{ESSAY_REL} missing {url}")

        self.assertIn(
            'href="/blog/why-a-guided-tour-is-not-a-safety-inspection/"',
            policy_txt,
            "policy.html must cross-link to /blog/why-a-guided-tour-is-not-a-safety-inspection/",
        )
        self.assertIn(
            'href="/get-involved/policy/"',
            essay_txt,
            "Inspection essay must cross-link to /get-involved/policy/",
        )

        for expected_podcast_ref in (
            "https://www.youtube.com/watch?v=ZlJ_oq47eXg&amp;t=0s",
            "https://www.youtube.com/watch?v=ZlJ_oq47eXg&amp;t=379s",
            "https://www.youtube.com/watch?v=ZlJ_oq47eXg",
            "https://www.youtube.com/watch?v=aUBVDF7GoWE&amp;t=173s",
            "https://www.youtube.com/watch?v=aUBVDF7GoWE&amp;t=929s",
            "https://www.youtube.com/watch?v=aUBVDF7GoWE",
            "18,000",
            "sixty-to-ninety-day",
        ):
            self.assertIn(expected_podcast_ref, essay_txt)

        policy_aside = "\n".join(
            re.findall(r'<aside class="for-researchers">(.*?)</aside>', policy_txt, flags=re.S)
        )
        for technical_term in ("NEXCOL", "NIST IR 8547", "RFC 9943", "OCap", "RSI", "2x"):
            self.assertIn(technical_term, policy_aside)

    def test_02_spec05_os_dark_wcag_aaa_caption_and_theme_parity(self) -> None:
        for rel_path, fig_id in (
            (POLICY_REL, "ex-policy-procurement-gates"),
            (ESSAY_REL, "ex-guided-tour-vs-independent-inspection"),
        ):
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            fig_m = re.search(
                rf'<figure\b[^>]*id="{re.escape(fig_id)}"[^>]*>(.*?)</figure>',
                raw,
                flags=re.S,
            )
            self.assertIsNotNone(fig_m, f"{rel_path} missing #{fig_id}")
            style_m = re.search(r"<style>(.*?)</style>", fig_m.group(1), flags=re.S)
            self.assertIsNotNone(style_m, f"{rel_path} #{fig_id} missing <style>")
            css = style_m.group(1)

            for required in (
                "background: transparent;",
                "text-align: left;",
                f':root[data-theme="light"] #{fig_id}',
                f'[data-theme="light"] #{fig_id}',
                f':root[data-theme="dark"] #{fig_id}',
                f'[data-theme="dark"] #{fig_id}',
                "#8FD4B6",
                "#F09D82",
            ):
                self.assertIn(required, css, f"{rel_path} #{fig_id} missing {required!r}")

            pd_blocks = _extract_prefers_dark_blocks(css)
            self.assertTrue(pd_blocks, f"{rel_path} #{fig_id} missing prefers-color-scheme: dark")
            for pd in pd_blocks:
                for rule_m in re.finditer(r"([^{}]+)\{[^{}]*\}", pd):
                    for sel in (s.strip() for s in rule_m.group(1).split(",") if s.strip()):
                        self.assertIn(
                            ':root:not([data-theme="light"])',
                            sel,
                            f"{rel_path} #{fig_id} unguarded dark selector: {sel}",
                        )

            os_dark_cap = re.search(
                rf':root:not\(\[data-theme="light"\]\):not\(\[data-theme="dark"\]\)\s+#{re.escape(fig_id)}\s+figcaption\s*\{{[^}}]*(?<![-\w])color:\s*(#[0-9A-Fa-f]{{6}})',
                css,
            )
            self.assertIsNotNone(os_dark_cap, f"{rel_path} #{fig_id} missing OS-dark figcaption color")
            ratio = _contrast_ratio(os_dark_cap.group(1), "#FAF3EA")
            self.assertGreaterEqual(ratio, 7.0, f"{rel_path} #{fig_id} contrast {ratio:.2f} < 7.0")

    def test_03_everyday_register_cadence_and_anti_leakage(self) -> None:
        for rel_path in (POLICY_REL, ESSAY_REL):
            raw = (CONTENT_DIR / rel_path).read_text(encoding="utf-8")
            med, mx = _body_median_and_max(raw)
            self.assertLess(med, 20.0, f"{rel_path} sentence median {med:.1f}w >= 20.0w")
            self.assertLessEqual(mx, 35, f"{rel_path} max sentence {mx}w > 35w")

            clean = _strip_to_everyday_body(raw)
            self.assertNotIn("—", clean, f"{rel_path} contains em-dash in body prose")
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, clean, f"{rel_path} leaked {leak!r} into body prose")


if __name__ == "__main__":
    unittest.main()
