"""Spec 05, voice, and five-primitive provenance tests for the AI research-agent crowding essay."""
from __future__ import annotations

from pathlib import Path
import struct
import sys
import unittest

SITE_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SITE_DIR / "scripts"
if str(SITE_DIR) not in sys.path:
    sys.path.insert(0, str(SITE_DIR))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build  # noqa: E402
import prose  # noqa: E402


def _jpeg_dimensions(data: bytes) -> tuple[int, int]:
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < len(data) and data[i] == 0xFF:
            i += 1
        if i >= len(data):
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
            continue
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 3 : i + 7])
            return width, height
        i += seg_len
    raise AssertionError("Could not parse JPEG SOF dimensions")


class PublisherResearchCrowdingEssaySpec05Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.essay_path = SITE_DIR / "content" / "blog" / "why-ai-research-agents-crowd-onto-the-same-problems.html"
        self.img_path = SITE_DIR / "assets" / "img" / "post-why-ai-research-agents-crowd-onto-the-same-problems.jpg"
        self.inbound_path = SITE_DIR / "content" / "blog" / "testing-closed-ai-models-without-leaking-secrets.html"

    def test_vignette_jpeg_dimensions_and_size_budget(self) -> None:
        self.assertTrue(self.img_path.is_file(), "Missing Spec 05 vignette JPEG")
        raw = self.img_path.read_bytes()
        self.assertLess(len(raw), 300_000, "Blog vignette JPEG must stay under 300 KB")
        self.assertEqual(_jpeg_dimensions(raw), (1280, 720))

    def test_essay_structure_svg_parity_and_podcast_reflection(self) -> None:
        self.assertTrue(self.essay_path.is_file(), "Missing research-agent crowding essay")
        raw = self.essay_path.read_text(encoding="utf-8")
        meta = build.parse(self.essay_path)
        self.assertEqual(meta["template"], "article")
        self.assertEqual(meta["image"], "post-why-ai-research-agents-crowd-onto-the-same-problems.jpg")

        for needle in (
            'id="ex-research-crowding-registry"',
            'class="diagram-desktop"',
            'class="diagram-mobile"',
            '--ex-signal: #8FD4B6;',
            '--ex-warn: #F09D82;',
            'prefers-color-scheme: dark',
            "https://averroeslabs.org/blog/many-agents-few-projects/",
            "https://arxiv.org/abs/2611.03424",
            "https://arxiv.org/abs/2510.22954",
            "https://www.youtube.com/watch?v=pqD0K9bjhBs&amp;t=349s",
            "https://www.youtube.com/watch?v=pqD0K9bjhBs&amp;t=728s",
            "https://www.youtube.com/watch?v=pqD0K9bjhBs&amp;t=757s",
            "draft-thaha-scitt-agent-execution-evidence-02",
            "Device Time",
            "IETF RATS",
            "C2PA",
            "information fiduciary",
            "Markov blanket",
            "IETF SCITT",
            "Meidner",
        ):
            self.assertIn(needle, raw)

        errs = prose.check_text(
            "blog/why-ai-research-agents-crowd-onto-the-same-problems.html",
            raw,
            prose.load_baseline(),
        )
        self.assertEqual(errs, [])

    def test_inbound_forward_journey_link_present(self) -> None:
        inbound_raw = self.inbound_path.read_text(encoding="utf-8")
        self.assertIn("/blog/why-ai-research-agents-crowd-onto-the-same-problems/", inbound_raw)


if __name__ == "__main__":
    unittest.main()
