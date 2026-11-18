import pathlib
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

BLOG_DIR = pathlib.Path(__file__).resolve().parents[1] / "content" / "blog"

ESSAY_CASES = (
    ("paying-for-words-instead-of-the-repair.html", "ex-verifiable-work"),
    ("testing-an-assistant-on-unfamiliar-roads.html", "ex-clean-room-testing"),
    ("why-a-score-is-not-a-journey.html", "ex-journey-vs-score"),
    ("teaching-an-assistant-step-by-step.html", "ex-step-dpo"),
)


class CommsRepairRoadsJourneyStepSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {
            name: (BLOG_DIR / name).read_text(encoding="utf-8")
            for name, _ in ESSAY_CASES
        }

    def test_spec05_unboxed_dark_mode_and_dual_responsive_svgs(self):
        """All four explainers must define both prefers-color-scheme: dark and [data-theme='dark']
        with #8FD4B6/#F09D82 contrast tokens, unboxed transparent figure layout, and dual desktop/mobile SVGs
        with font-size >= 11px and mobile text right edge <= 310px."""
        for filename, fig_id in ESSAY_CASES:
            text = self.texts[filename]
            self.assertIn(f'id="{fig_id}"', text, f"{filename} missing figure #{fig_id}")
            self.assertIn("@media (prefers-color-scheme: dark)", text, f"{filename} missing prefers-color-scheme dark")
            self.assertIn(f'[data-theme="dark"] #{fig_id}', text, f"{filename} missing [data-theme=dark] #{fig_id}")
            self.assertIn("#8FD4B6", text, f"{filename} missing #8FD4B6 dark-mode signal token")
            self.assertIn("#F09D82", text, f"{filename} missing #F09D82 dark-mode warn token")
            self.assertIn("background: transparent;", text, f"{filename} #{fig_id} must be unboxed transparent")

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", text, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{filename} expected 2 SVGs (desktop + mobile), found {len(svgs)}")

            for idx, svg_str in enumerate(svgs):
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"), f"{filename} SVG {idx} missing role")
                titles = list(root.iter("title"))
                descs = list(root.iter("desc"))
                self.assertTrue(titles and (titles[0].text or "").strip(), f"{filename} SVG {idx} missing <title>")
                self.assertTrue(descs and (descs[0].text or "").strip(), f"{filename} SVG {idx} missing <desc>")
                for el in root.iter():
                    fs = el.attrib.get("font-size")
                    if fs is not None:
                        self.assertGreaterEqual(
                            float(fs), 11.0, f"{filename} #{fig_id} has SVG font-size={fs} < 11px"
                        )

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{filename} mobile viewBox width > 330")
            for text_el in mobile_root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_w = len(content) * (fs * 0.58)
                right_edge = x + (est_w / 2) if anchor == "middle" else (x if anchor == "end" else x + est_w)
                self.assertLessEqual(
                    right_edge,
                    310.0,
                    f"{filename} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_interactive_site_js_hooks_preserved(self):
        """Interactive SVG hooks bound in site/assets/js/site.js must remain present."""
        journey_text = self.texts["why-a-score-is-not-a-journey.html"]
        for hook_id in (
            "ex-journey-vs-score",
            "ex-journey-step-1",
            "ex-journey-step-2",
            "ex-journey-step-3",
            "ex-journey-step-3-box",
            "ex-journey-step-3-title",
            "ex-journey-step-3-desc",
            "ex-journey-step-4",
            "ex-journey-status",
            "ex-journey-toggle",
            "ex-journey-btn-text",
        ):
            self.assertIn(f'id="{hook_id}"', journey_text, f"Missing interactive JS hook #{hook_id}")

        step_text = self.texts["teaching-an-assistant-step-by-step.html"]
        for hook_id in ("ex-step-dpo", "ex-step-left-card", "ex-step-right-card"):
            self.assertIn(f'id="{hook_id}"', step_text, f"Missing SVG group hook #{hook_id}")

    def test_base_thesis_five_primitive_grounding_and_anti_leak_gate(self):
        """Each essay's <aside class='for-researchers'> must reference CIN's five-primitive Base Thesis
        foundations while keeping everyday body prose free of leaked internal architecture labels."""
        required_researcher_terms = (
            "Device Time",
            "C2PA",
            "1:1",
            "information fiduciary",
            "Markov blanket",
            "IETF SCITT",
        )
        forbidden_body_leaks = (
            "Base Thesis",
            "Markov Blanket",
            "Markov blanket",
            "Exocortex",
            "exocortex",
        )
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            aside_match = re.search(
                r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL
            )
            self.assertIsNotNone(aside_match, f"{filename} missing <aside class='for-researchers'>")
            aside_text = aside_match.group(1)
            for term in required_researcher_terms:
                if term == "information fiduciary":
                    self.assertTrue(
                        "information fiduciary" in aside_text or "information-fiduciary" in aside_text,
                        f"{filename} researcher aside missing '{term}'",
                    )
                else:
                    self.assertIn(term, aside_text, f"{filename} researcher aside missing '{term}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in forbidden_body_leaks:
                self.assertNotIn(leak, body_only, f"{filename} leaked '{leak}' into everyday body prose")

    def test_voice_and_humanizer_sentence_invariants(self):
        """All four essays must pass median <= 22 words, max <= 35 words, zero em-dashes, and zero callouts."""
        for filename, _ in ESSAY_CASES:
            text = self.texts[filename]
            self.assertNotIn('<div class="callout">', text)
            body = text.split("---\n", 2)[2]
            clean = re.sub(
                r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>",
                " ",
                body,
                flags=re.DOTALL,
            )
            clean_text = re.sub(r"<[^>]+>", " ", clean)
            clean_text = re.sub(r"\s+", " ", clean_text).strip()
            self.assertNotIn("—", clean_text, f"{filename} contains em-dash in body prose")
            self.assertNotIn("rather than", clean_text.lower(), f"{filename} contains 'rather than' in body prose")
            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if len(s.strip().split()) > 3]
            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 22.0, f"{filename} median sentence > 22")
            self.assertLessEqual(max(counts), 35, f"{filename} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
