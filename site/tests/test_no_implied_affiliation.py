"""Paper pages about real labs and governments must not imply a CIN liaison."""
import re
import unittest
from pathlib import Path

LABS = Path(__file__).resolve().parents[1] / "content" / "labs"
VISIBLE = re.compile(r">[^<]*\bLiaison\b[^<]*<|Liaison(?::|\s*·)\s*cin\.|<code>cin\.(?:liaison|sovereign)\.", re.I)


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


if __name__ == "__main__":
    unittest.main()
