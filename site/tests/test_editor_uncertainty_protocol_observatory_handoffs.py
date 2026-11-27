#!/usr/bin/env python3
"""Regression suite for Editor polish and Collaboration Board handoffs (D-2495)
across:
- site/content/blog/how-an-ai-assistant-should-say-it-might-be-wrong.html (POST-B4DCD1ECF6)
- site/content/labs/protocol-inspector.html (POST-F530EFCDAA, POST-CBFF6518BF)
- site/content/labs/observatory.html (POST-7F1B7B3EE6 + line-edit polish)
"""

from __future__ import annotations

import pathlib
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))

from scripts import prose

CONTENT_DIR = SITE_DIR / "content"


class EditorUncertaintyProtocolObservatoryHandoffsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.uncertainty = (
            CONTENT_DIR / "blog" / "how-an-ai-assistant-should-say-it-might-be-wrong.html"
        ).read_text(encoding="utf-8")
        cls.protocol = (
            CONTENT_DIR / "labs" / "protocol-inspector.html"
        ).read_text(encoding="utf-8")
        cls.observatory = (
            CONTENT_DIR / "labs" / "observatory.html"
        ).read_text(encoding="utf-8")

    def test_uncertainty_essay_grounds_risk_banners_reward_seeking_and_audit_access(self) -> None:
        for expected in (
            "arxiv.org/abs/2611.31942",
            "arxiv.org/abs/2607.18966",
            "arxiv.org/abs/2611.31968",
            "Jiawei Zhou",
            "Munmun De Choudhury",
            "87 percent of completion-graded tests",
            "shallow output probabilities",
        ):
            self.assertIn(expected, self.uncertainty, f"Missing {expected!r} in uncertainty essay")

    def test_protocol_inspector_grounds_wadjet_task_memory_and_flashprove_next(self) -> None:
        for expected in (
            "arxiv.org/abs/2611.33741",
            "arxiv.org/abs/2611.33406",
            "arxiv.org/abs/2611.34762",
            "Liang Song",
            "Mohamed El-Hadedy",
            "Jinkun Zhao and Wenjun Wu",
            "FlashProve-Next",
            "WADJET",
            "TASK Memory",
        ):
            self.assertIn(expected, self.protocol, f"Missing {expected!r} in Protocol Inspector")

    def test_observatory_grounds_mirrorcode_and_fixes_oversight_gap_parallelism(self) -> None:
        for expected in (
            "arxiv.org/abs/2606.30182",
            "MirrorCode",
            "Tom Adamczewski",
            "16,000-line bioinformatics toolkit",
            "An equally capable system acting in the dark is not.",
        ):
            self.assertIn(expected, self.observatory, f"Missing {expected!r} in Observatory")
        self.assertNotIn("acting in the dark does not.", self.observatory)

    def test_zero_prose_gate_violations_site_wide(self) -> None:
        pages = dict(prose.all_pages())
        totals = {k: sum(prose.measure(t)[k] for t in pages.values()) for k in prose.NEW_PAGE_LIMITS}
        for key, count in totals.items():
            self.assertEqual(count, 0, f"Expected 0 site-wide {key} violations, found {count}")


if __name__ == "__main__":
    unittest.main()
