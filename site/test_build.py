"""Tests for the ORG site build checks (specs/org/requirements-and-tasks.md R3-R5, R10)."""
import unittest

import build


def meta(body, **kw):
    m = {"title": "t", "description": "d", "reader": "r", "takeaway": "k", "template": "page",
         "body": body, "src": build.CONTENT / "x.html"}
    m.update(kw)
    return m


class CheckPageTests(unittest.TestCase):
    def test_clean_page_passes(self):
        self.assertEqual(build.check_page(meta("<p>A plain sentence about receipts.</p>"), ""), [])

    def test_missing_front_matter(self):
        errs = build.check_page(meta("<p>x</p>", reader=""), "")
        self.assertTrue(any("reader" in e for e in errs))

    def test_steward_gate_money_and_tokens(self):
        errs = build.check_page(meta("<p>Members save $500 per year with Contribution Tokens.</p>"), "")
        self.assertTrue(any("dollar" in e for e in errs))
        self.assertTrue(any("token" in e for e in errs))

    def test_internal_codes_blocked(self):
        errs = build.check_page(meta("<p>See D-0123 and F7.</p>"), "")
        self.assertEqual(sum("internal code" in e for e in errs), 2)

    def test_research_terms_only_in_researcher_aside(self):
        errs = build.check_page(meta("<p>Our Markov blanket.</p>"), "")
        self.assertTrue(any("research term" in e for e in errs))
        ok = build.check_page(meta('<p>Your boundary.</p><aside class="for-researchers"><p>Markov blanket.</p></aside>'), "")
        self.assertEqual(ok, [])

    def test_article_fields_required(self):
        errs = build.check_page(meta("<p>x</p>", template="article"), "")
        self.assertTrue(any("date" in e for e in errs))
        self.assertTrue(any("'image'" in e for e in errs))

    def test_article_image_must_exist(self):
        m = meta("<p>x</p>", template="article", date="2026-11-06", category="c", minutes="3", lede="l",
                 image="does-not-exist.jpg", image_alt="a")
        self.assertTrue(any("not found" in e for e in build.check_page(m, "")))


class SiteTests(unittest.TestCase):
    def test_full_build_has_no_errors(self):
        self.assertEqual(build.build(), 0)

    def test_js_is_safe(self):
        self.assertEqual(build.check_js(), [])


if __name__ == "__main__":
    unittest.main()
