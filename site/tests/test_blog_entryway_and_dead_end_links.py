from __future__ import annotations

import pathlib
import re
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parent.parent
CONTENT_DIR = SITE_DIR / "content"


class TestBlogEntrywayAndDeadEndLinks(unittest.TestCase):
    def test_blog_index_has_four_track_deliverable_orientation(self) -> None:
        raw = (CONTENT_DIR / "blog" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Where to start reading", raw)
        self.assertIn('class="st-hairline-index"', raw)
        for heading in (
            "Local memory vault and honest sensors.",
            "A 1:1 personal assistant on your side.",
            "Private and public signed ledgers.",
            "Collective clearing and lab overlays.",
        ):
            self.assertIn(heading, raw)
        for target in (
            "/blog/postmarks-for-the-real-world/",
            "/blog/why-a-signed-sensor-can-still-be-fooled/",
            "/blog/an-assistant-that-works-only-for-you/",
            "/blog/why-practicing-without-an-assistant-protects-your-judgment/",
            "/blog/power-on-loan-not-owned/",
            "/blog/proving-one-fact-without-handing-over-the-rest/",
            "/blog/why-trust-multiplies/",
            "/blog/pooling-orders-without-showing-your-books/",
            "/labs/protocol-inspector/",
            "/labs/shared-horizon/",
        ):
            self.assertIn(f'href="{target}"', raw)

    def test_healed_routes_have_outbound_internal_body_links(self) -> None:
        healed_files = [
            "blog/index.html",
            "blog/before-you-sign-the-contract.html",
            "blog/instructions-are-clues-not-orders.html",
            "blog/proving-one-fact-without-handing-over-the-rest.html",
            "blog/reading-the-fine-print-on-a-medical-bill.html",
            "blog/why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html",
            "blog/why-thinking-longer-does-not-make-an-assistant-more-honest.html",
            "blog/why-trust-multiplies.html",
            "get-involved/builders.html",
            "labs/protocol-inspector.html",
        ]
        for rel in healed_files:
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            body_no_fn = re.sub(
                r'<section\b[^>]*\bclass\s*=\s*["\'][^"\']*\bfootnotes\b[^"\']*["\'][^>]*>.*?</section>',
                " ",
                raw,
                flags=re.I | re.S,
            )
            internal_links = re.findall(r'href=["\'](/(?:blog|labs|vision|research|about|get-involved)/[^"\']*)["\']', body_no_fn)
            self.assertGreaterEqual(
                len(internal_links),
                2,
                f"Expected at least 2 outbound internal body links in {rel}, found {internal_links}",
            )

    def test_tightened_ledes_remain_within_35_word_bound(self) -> None:
        for rel in (
            "blog/an-assistant-that-works-only-for-you.html",
            "blog/when-an-assistant-reads-the-rules.html",
            "blog/who-is-really-there.html",
        ):
            raw = (CONTENT_DIR / rel).read_text(encoding="utf-8")
            m = re.search(r"^lede:\s*(.+)$", raw, flags=re.M)
            self.assertIsNotNone(m, f"Missing lede in {rel}")
            lede = m.group(1).strip()
            for sent in re.split(r"[.!?]+(?:\s+|$)", lede):
                words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'/-]*", sent)
                if words:
                    self.assertLessEqual(
                        len(words),
                        35,
                        f"Lede sentence in {rel} exceeds 35 words ({len(words)}): {sent}",
                    )

    def test_builders_explainer_uses_spec05_hairline_and_dark_mode(self) -> None:
        raw = (CONTENT_DIR / "get-involved" / "builders.html").read_text(encoding="utf-8")
        self.assertIn("--ex-paper: #FAF3EA;", raw)
        self.assertIn("@media (prefers-color-scheme: dark)", raw)
        self.assertIn("border-radius: 0;", raw)


if __name__ == "__main__":
    unittest.main()
