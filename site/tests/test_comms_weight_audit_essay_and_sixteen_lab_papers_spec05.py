#!/usr/bin/env python3
"""Unit tests for the specialist weight-space clinical audit, subspace model-merging,
and hard-guard blog essay, its Spec 05 < 300 KB pastel watercolor vignette, and the
upgrade of sixteen frontier lab briefing papers to Spec 05 :root[data-theme='dark']
SVG parity, claim-first takeaway lede openings, zero-contrast prose, and 38+14-term
five-primitive Base Thesis grounding (D-2168)."""

from pathlib import Path
import re
import statistics
import unittest
import xml.etree.ElementTree as ET

TESTS_DIR = Path(__file__).resolve().parent
SITE_ROOT = TESTS_DIR.parent
CONTENT_DIR = SITE_ROOT / "content"
IMG_DIR = SITE_ROOT / "assets" / "img"

TARGET_PAGES = (
    ("blog/why-specialist-models-need-a-blueprint-and-a-hard-guard.html", "ex-weight-audit-and-hard-guard"),
    ("labs/lab-papers/ai2.html", "ex-lp-ai2"),
    ("labs/lab-papers/apple-mlr.html", "ex-lp-apple-mlr"),
    ("labs/lab-papers/databricks-mosaic.html", "ex-lp-databricks-mosaic"),
    ("labs/lab-papers/hugging-face.html", "ex-lp-hugging-face"),
    ("labs/lab-papers/kyutai.html", "ex-lp-kyutai"),
    ("labs/lab-papers/liquid-ai.html", "ex-lp-liquid-ai"),
    ("labs/lab-papers/minimax.html", "ex-lp-minimax"),
    ("labs/lab-papers/moonshot-ai.html", "ex-lp-moonshot-ai"),
    ("labs/lab-papers/nous-research.html", "ex-lp-nous-research"),
    ("labs/lab-papers/prime-intellect.html", "ex-lp-prime-intellect"),
    ("labs/lab-papers/runway.html", "ex-lp-runway"),
    ("labs/lab-papers/sakana-ai.html", "ex-lp-sakana-ai"),
    ("labs/lab-papers/stepfun.html", "ex-lp-stepfun"),
    ("labs/lab-papers/thinking-machines.html", "ex-lp-thinking-machines"),
    ("labs/lab-papers/zero-one-ai.html", "ex-lp-zero-one-ai"),
    ("labs/lab-papers/zhipu-ai.html", "ex-lp-zhipu-ai"),
)

REQUIRED_38_BASE_THESIS_TERMS = (
    "Device Time",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "RFC 9334",
    "optical data diodes",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu &amp; Xu",
    "1:1",
    "Bach",
    "Clark &amp; Chalmers",
    "information fiduciary",
    "Balkin",
    "Markov blanket",
    "Friston",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "ZK",
    "IETF SCITT",
    "RFC 9943",
    "Object-Capability",
    "capability lease",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "mutual credit",
    "Meidner",
    "Ostrom",
    "Stodder",
    "Meluso",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_14_FULL_NAME_TERMS = (
    "observation confidence",
    "biological person",
    "personal cognitive model",
    "cybernetic exocortex",
    "Joscha Bach",
    "Jack Balkin",
    "unassisted competence",
    "Karl Friston",
    "Endel Tulving",
    "Elinor Ostrom",
    "Rudolf Meidner",
    "James Stodder",
    "Jacob Meluso",
    "Andy Clark &amp; David Chalmers",
)

FORBIDDEN_BODY_LEAKS = (
    "Base Thesis",
    "Markov Blanket",
    "Markov blanket",
    "Exocortex",
    "exocortex",
    "Private Autobiographical Ledger",
    "Public Attestation",
    "Wide Network Ledger",
    "Primitive 5",
    "SCITT",
    "IEC 61508",
)

FORBIDDEN_HUMANIZER_WORDS = (
    "delve",
    "tapestry",
    "testament",
    "underscore",
    "showcase",
    "foster",
    "pivotal",
    "intricate",
    "realm",
    "vibrant",
    "seamless",
    "crucial",
)


class CommsWeightAuditEssayAndSixteenLabPapersSpec05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {}
        for rel_path, _ in TARGET_PAGES:
            path = CONTENT_DIR / rel_path
            assert path.is_file(), f"Missing target page: {path}"
            cls.texts[rel_path] = path.read_text(encoding="utf-8")

    def test_new_essay_spec05_watercolor_asset_and_seventeen_dual_svg_explainers(self) -> None:
        img_path = IMG_DIR / "post-why-specialist-models-need-a-blueprint-and-a-hard-guard.jpg"
        self.assertTrue(img_path.is_file(), f"Missing illustration asset: {img_path}")
        size_bytes = img_path.stat().st_size
        self.assertGreater(size_bytes, 10_000)
        self.assertLess(size_bytes, 300_000, f"Illustration exceeds 300 KB: {size_bytes}")

        for rel_path, fig_id in TARGET_PAGES:
            text = self.texts[rel_path]
            fig_match = re.search(
                rf'<figure\b[^>]*\bid=["\']{re.escape(fig_id)}["\'][^>]*>(.*?)</figure>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(fig_match, f"Missing figure #{fig_id} in {rel_path}")
            fig_content = fig_match.group(1)

            self.assertIn("@media (prefers-color-scheme: dark)", fig_content)
            self.assertIn(f':root[data-theme="dark"] #{fig_id}', fig_content)
            self.assertIn(f'[data-theme="dark"] #{fig_id}', fig_content)
            self.assertIn('rect[fill="#FAF3EA"]', fig_content)
            self.assertIn("#221F2A", fig_content)
            self.assertIn("#8FD4B6", fig_content)
            self.assertIn("#F09D82", fig_content)
            self.assertIn("background: transparent", fig_content)
            self.assertIn('class="diagram-desktop"', fig_content)
            self.assertIn('class="diagram-mobile"', fig_content)
            if rel_path.startswith("blog/"):
                self.assertIn(f':root:not([data-theme="light"]) #{fig_id} svg', fig_content)
                self.assertIn(
                    f':root:not([data-theme="light"]):not([data-theme="dark"]) #{fig_id} figcaption',
                    fig_content,
                )
                self.assertIn("color: #4D463D;", fig_content)

            svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_content, re.DOTALL)
            self.assertEqual(len(svgs), 2, f"{rel_path} #{fig_id} must contain desktop and mobile SVGs")

            for svg_str in svgs:
                root = ET.fromstring(svg_str)
                self.assertIn(root.attrib.get("role"), ("img", "group"))
                self.assertNotIn("height", root.attrib, f"{rel_path} SVG must not carry height='auto' attribute")
                self.assertTrue([el for el in root.iter() if el.tag.split("}")[-1] == "title"])
                self.assertTrue([el for el in root.iter() if el.tag.split("}")[-1] == "desc"])
                text_nodes = [el for el in root.iter() if el.tag.split("}")[-1] == "text"]
                self.assertLess(len(text_nodes), 28, f"{rel_path} SVG exceeds 27 text nodes ({len(text_nodes)})")
                for fs in re.findall(r'font-size=["\']([0-9.]+)["\']', svg_str):
                    self.assertGreaterEqual(float(fs), 11.0, f"{rel_path} has SVG font-size={fs} < 11px")

            mobile_root = ET.fromstring(svgs[1])
            vb_parts = mobile_root.attrib.get("viewBox", "0 0 999 0").split()
            self.assertLessEqual(float(vb_parts[2]), 330.0, f"{rel_path} mobile viewBox width > 330")
            mobile_lines = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "line"]
            mobile_polys = [el for el in mobile_root.iter() if el.tag.split("}")[-1] == "polygon"]
            self.assertGreaterEqual(len(mobile_lines), 3, f"{rel_path} mobile SVG missing stage connector lines")
            self.assertGreaterEqual(len(mobile_polys), 3, f"{rel_path} mobile SVG missing directional arrowheads")

            for text_el in mobile_root.iter():
                if text_el.tag.split("}")[-1] != "text":
                    continue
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
                    f"{rel_path} mobile SVG text '{content}' overflows 310px bound (right_edge={right_edge:.1f})",
                )

    def test_base_thesis_38_and_14_full_name_grounding_and_primary_arxiv_citations(self) -> None:
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            asides = re.findall(r'<aside class="for-researchers">(.*?)</aside>', text, re.DOTALL)
            self.assertGreaterEqual(len(asides), 1, f"{rel_path} must contain researcher aside")
            aside_combined = "\n".join(asides)
            for term in REQUIRED_38_BASE_THESIS_TERMS:
                self.assertIn(term, aside_combined, f"{rel_path} researcher aside missing '{term}'")
            for extra in REQUIRED_14_FULL_NAME_TERMS:
                self.assertIn(extra, aside_combined, f"{rel_path} researcher aside missing '{extra}'")

            body_only = text.split("---\n", 2)[2]
            body_only = re.sub(r"<figure\b.*?</figure>", "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<aside class="for-researchers">.*?</aside>', "", body_only, flags=re.DOTALL)
            body_only = re.sub(r'<section class="footnotes">.*?</section>', "", body_only, flags=re.DOTALL)
            for leak in FORBIDDEN_BODY_LEAKS:
                self.assertNotIn(leak, body_only, f"{rel_path} leaked '{leak}' into everyday body prose")

        essay_text = self.texts["blog/why-specialist-models-need-a-blueprint-and-a-hard-guard.html"]
        for ref in ("arXiv:2611.05341", "arXiv:2611.04108", "arXiv:2611.01043", "arXiv:2611.08284", "doi:10.1145/263699.263712"):
            self.assertIn(ref, essay_text)
        for inbound_page in (
            "blog/why-rules-need-blueprints-before-code.html",
            "blog/power-on-loan-not-owned.html",
        ):
            self.assertIn(
                "/blog/why-specialist-models-need-a-blueprint-and-a-hard-guard/",
                (CONTENT_DIR / inbound_page).read_text(encoding="utf-8"),
                f"{inbound_page} missing inbound body link to new essay",
            )

    def test_claim_first_openings_zero_contrasts_and_sentence_length_invariants(self) -> None:
        contrast_re = re.compile(r"\b(?:instead of|rather than|not only|not merely)\b", re.IGNORECASE)
        for rel_path, _ in TARGET_PAGES:
            text = self.texts[rel_path]
            takeaway_m = re.search(r"^takeaway:\s*(.+)$", text, flags=re.M)
            self.assertIsNotNone(takeaway_m, f"{rel_path} missing takeaway front matter")
            takeaway = takeaway_m.group(1).strip()

            body = re.split(r"---\r?\n", text, maxsplit=2)[2]
            if rel_path.startswith("blog/"):
                lead_p = re.search(r"<p>(.*?)</p>", body, flags=re.DOTALL)
            else:
                lead_p = re.search(r'<p class="big">(.*?)</p>', body, flags=re.DOTALL)
            self.assertIsNotNone(lead_p, f"{rel_path} missing lead paragraph")
            lead_p_plain = re.sub(r"<[^>]+>", "", lead_p.group(1)).strip()
            self.assertTrue(
                lead_p_plain.startswith(takeaway[:45]),
                f"{rel_path} does not open lead paragraph with takeaway claim: {lead_p_plain[:80]}",
            )

            self.assertIsNone(
                contrast_re.search(text),
                f"{rel_path} still contains negative contrast phrasing: {contrast_re.findall(text)}",
            )

            body_no_aside = re.sub(r"<(style|script|figure|svg|aside|table|nav|form)[^>]*>.*?</\1>", " ", body, flags=re.DOTALL)
            body_no_aside = re.sub(r'<section class="footnotes">.*?</section>', " ", body_no_aside, flags=re.DOTALL)
            self.assertNotIn("—", body_no_aside, f"{rel_path} contains em-dash in body prose")

            ps = re.findall(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", body_no_aside, flags=re.DOTALL)
            sentences = []
            for p in ps:
                if "lp-sec-kicker" in p:
                    continue
                ct = re.sub(r"<sup>.*?</sup>", "", p)
                ct = re.sub(r"<[^>]+>", " ", ct)
                ct = re.sub(r"\s+", " ", ct).strip()
                lower = ct.lower()
                for word in FORBIDDEN_HUMANIZER_WORDS:
                    self.assertIsNone(
                        re.search(rf"\b{word}\b", lower),
                        f"{rel_path} body prose contains forbidden humanizer word '{word}'",
                    )
                for s in re.split(r"(?<=[.!?])\s+", ct):
                    if len(s.split()) > 3:
                        sentences.append(s)

            counts = [len(s.split()) for s in sentences]
            self.assertLessEqual(statistics.median(counts), 20.0, f"{rel_path} median sentence > 20")
            self.assertLessEqual(max(counts), 35, f"{rel_path} max sentence > 35")


if __name__ == "__main__":
    unittest.main()
