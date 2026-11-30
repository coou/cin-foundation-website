"""Pages about real labs and governments must not imply a CIN liaison, engagement, or partnership."""
from pathlib import Path
import re
import subprocess
import sys
import unittest

SITE = Path(__file__).resolve().parents[1]
CONTENT = SITE / "content"
LABS = CONTENT / "labs"
DIST = SITE / "dist"
JS_DIR = SITE / "assets" / "js"

VISIBLE = re.compile(r">[^<]*\bLiaison\b[^<]*<|Liaison(?::|\s*·)\s*cin\.|<code>cin\.(?:liaison|sovereign)\.", re.I)
FORBIDDEN_ENGAGEMENT = re.compile(r"we engage (?:around )?4|\bparticipating labs\b|Integrated\s*·\s*SAF", re.I)


class NoImpliedAffiliation(unittest.TestCase):
    def test_no_liaison_claims_in_visible_text(self):
        bad = []
        for page in LABS.rglob("*.html"):
            text = page.read_text(encoding="utf8")
            # drop hidden JSON payloads; their ids are labelled as hypothetical agent templates by the scripts
            text = re.sub(r'data-payload="[^"]*"', "", text)
            if VISIBLE.search(text):
                bad.append(str(page.relative_to(LABS)))
        self.assertEqual(bad, [], "pages implying a liaison: %s" % bad)

    def test_no_implied_engagement_or_participation_in_built_pages(self):
        if not DIST.exists() or not any(DIST.rglob("*.html")):
            subprocess.run([sys.executable, str(SITE / "build.py")], check=True, capture_output=True)
        built_pages = sorted(DIST.rglob("*.html"))
        self.assertGreaterEqual(len(built_pages), 200, "expected built HTML pages under site/dist/")

        bad_dist = []
        for page in built_pages:
            text = page.read_text(encoding="utf8")
            m = FORBIDDEN_ENGAGEMENT.search(text)
            if m:
                bad_dist.append(f"{page.relative_to(DIST).as_posix()}: {m.group(0)!r}")
        self.assertEqual(bad_dist, [], "built pages implying lab engagement or participation: %s" % bad_dist)

        bad_content = []
        for page in sorted(CONTENT.rglob("*.html")):
            text = page.read_text(encoding="utf8")
            m = FORBIDDEN_ENGAGEMENT.search(text)
            if m:
                bad_content.append(f"{page.relative_to(CONTENT).as_posix()}: {m.group(0)!r}")
        self.assertEqual(bad_content, [], "source pages implying lab engagement or participation: %s" % bad_content)

        overlays_js = (JS_DIR / "lab-overlays.js").read_text(encoding="utf8")
        self.assertIn("PROPOSED CIN AGENT ROLE (NO AFFILIATION)", overlays_js)
        self.assertIn("UNREVIEWED BY ORG", overlays_js)
        self.assertNotIn("PROPOSED JOINT ENGAGEMENT BRIEF", overlays_js)


if __name__ == "__main__":
    unittest.main()
