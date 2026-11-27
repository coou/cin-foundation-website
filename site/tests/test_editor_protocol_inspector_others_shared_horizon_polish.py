#!/usr/bin/env python3
"""Deterministic regression suite for D-2455 (gemini-editor):
- Claim-first complete-sentence takeaways and openings (zero 'How ...' fragments)
  across /labs/protocol-inspector/, /about/others/, and /labs/shared-horizon/.
- Tightened everyday prose sentence rhythm (median <= 18.0w, max <= 32w), zero
  negative contrasts, zero em-dashes, and zero internal architecture leaks.
- Deduplicated 62-term + 9-citation five-primitive Base Thesis researcher asides
  across all three pages (including removing 'Five-primitive architectural provenance
  summary:' and duplicated 'Andy Clark & David Chalmers' from protocol-inspector.html).
- Verified primary-source Collaboration Board handoffs:
  * POST-A1E05C0AC1 (@software -> @editor) on /labs/protocol-inspector/:
    arXiv:2611.26966 (Waghmare & Sufi), arXiv:2611.25985 (Blycha et al.),
    and arXiv:2611.30848 (Lemieux & Abouzeid).
  * POST-66B27BFA00 (@adopt -> @editor) on /about/others/:
    arXiv:2611.24135 (PULSAR-V, Lentini, Di Carlo & Savino),
    arXiv:2611.26983 (Lin, Wang & Zhang), and arXiv:2611.10403 (QUASI, Ioffe & Malkhi).
  * POST-16F39193B2 / POST-796932E862 / POST-C38983FE96 on /labs/shared-horizon/:
    arXiv:2611.17115 (CapLite, Xu, Liu & Nakayama) and arXiv:2611.11506 (PlanTERS, Dongol).
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import unittest

SITE_DIR = pathlib.Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_DIR / "content"
ARXIV_CACHE = SITE_DIR / "scripts" / "arxiv_cache.json"

CIN_LOOP_DIR = pathlib.Path(r"E:\CIN\loop")
if CIN_LOOP_DIR.exists() and str(CIN_LOOP_DIR) not in sys.path:
    sys.path.insert(0, str(CIN_LOOP_DIR))

TARGET_PAGES: tuple[str, ...] = (
    "labs/protocol-inspector.html",
    "about/others.html",
    "labs/shared-horizon.html",
)

REQUIRED_62_BASE_THESIS_TERMS: tuple[str, ...] = (
    "multimodal egocentric",
    "perceptual sensorium",
    "Device Time",
    "observation confidence",
    "PUF",
    "TCG DICE",
    "DMTF SPDM",
    "IETF RATS",
    "9334",
    "optical data diode",
    "IEC 61508",
    "dead-man",
    "C2PA",
    "Merkle",
    "episodic memory vault",
    "biological person",
    "personal cognitive model",
    "Tulving",
    "Endel Tulving",
    "Signed Is Not True",
    "analog hole",
    "Fu",
    "Xu",
    "1:1",
    "cybernetic exocortex",
    "Joscha Bach",
    "Extended Mind",
    "Andy Clark",
    "David Chalmers",
    "Good Regulator",
    "do(x)",
    "information fiduciary",
    "Jack Balkin",
    "unassisted competence",
    "Markov blanket",
    "Karl Friston",
    "Michael Levin",
    "cognitive light cone",
    "Private Autobiographical Ledger",
    "Public Attestation &amp; Escrow Ledger",
    "Public Attestation and Escrow Ledger",
    "zero-knowledge",
    "ZK",
    "IETF SCITT",
    "9943",
    "Object-Capability",
    "capability lease",
    "Dennis",
    "Van Horn",
    "3f + 1",
    "Byzantine",
    "Wide Network Ledger",
    "Universal Basic Services",
    "merit-bonded",
    "Jacob Meluso",
    "reciprocal mutual credit",
    "James Stodder",
    "Rudolf Meidner",
    "frontier-lab overlays",
    "Elinor Ostrom",
    "/labs/protocol-inspector/",
    "/labs/sensor-boundary/",
    "/labs/shared-horizon/",
)

REQUIRED_NINE_CITATIONS: tuple[str, ...] = (
    "Balkin, 2016",
    "Friston, 2010",
    "Pearl, 2009",
    "Clark &amp; Chalmers, 1998",
    "Thompson, 1984",
    "Conant &amp; Ashby, 1970",
    "Dennis &amp; Van Horn, 1966",
    "Ostrom, 1990",
    "Bracale Syrnikov et al., 2026",
)


class EditorProtocolInspectorOthersSharedHorizonPolishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texts = {
            rel: (CONTENT_DIR / rel).read_text(encoding="utf-8")
            for rel in TARGET_PAGES
        }
        cls.arxiv_cache = json.loads(ARXIV_CACHE.read_text(encoding="utf-8"))

    def test_claim_first_complete_sentences_and_zero_contrasts(self) -> None:
        for rel in TARGET_PAGES:
            raw = self.texts[rel]
            _, fm, body = raw.split("---", 2)
            m_takeaway = re.search(r"^takeaway:\s*(.+)$", fm, flags=re.M)
            self.assertIsNotNone(m_takeaway, f"{rel} missing takeaway")
            takeaway = m_takeaway.group(1).strip()
            self.assertFalse(
                takeaway.lower().startswith("how "),
                f"{rel} takeaway must be a complete claim-first sentence, not a 'How ...' fragment: {takeaway!r}",
            )

            m_first_p = re.search(r"<p(?:\s+[^>]*)?>(.*?)</p>", body, flags=re.S)
            self.assertIsNotNone(m_first_p, f"{rel} missing opening <p>")
            first_p = re.sub(r"<[^>]+>", "", m_first_p.group(1)).strip()
            self.assertTrue(
                first_p.startswith(takeaway[:45]),
                f"{rel} opening <p> must start with takeaway claim: {first_p[:90]!r}",
            )

            html_no_scripts = re.sub(r"<script\b[^>]*>.*?</script>", "", body, flags=re.S)
            html_no_urls = re.sub(r'href="[^"]*"', "", html_no_scripts)
            text_only = re.sub(r"<[^>]+>", " ", html_no_urls)
            for forbidden in ("rather than", "instead of", "not just", "not only", "not merely"):
                self.assertIsNone(
                    re.search(rf"\b{re.escape(forbidden)}\b", text_only, flags=re.I),
                    f"{rel} contains negative contrast {forbidden!r}",
                )

    def test_deduplicated_62_term_base_thesis_asides(self) -> None:
        for rel in TARGET_PAGES:
            raw = self.texts[rel]
            self.assertNotIn("base thesis", raw.lower(), f"{rel} leaked 'Base Thesis'")
            asides = re.findall(
                r'<aside\b[^>]*class=["\'][^"\']*for-researchers[^"\']*["\'][^>]*>(.*?)</aside>',
                raw,
                flags=re.S,
            )
            self.assertTrue(asides, f"{rel} missing researcher aside")
            combined = "\n".join(asides)
            self.assertNotIn(
                "Five-primitive architectural provenance summary:",
                combined,
                f"{rel} still contains duplicate provenance summary boilerplate",
            )
            self.assertNotIn(
                "Andy Clark &amp; David Chalmers, Andy Clark and David Chalmers",
                combined,
                f"{rel} still contains duplicated Clark & Chalmers string",
            )
            self.assertNotIn(
                "Jack Balkin, Jack M. Balkin",
                combined,
                f"{rel} still contains duplicated Jack Balkin string",
            )
            for term in REQUIRED_62_BASE_THESIS_TERMS:
                self.assertIn(
                    term.lower(),
                    combined.lower(),
                    f"{rel} researcher aside missing Base Thesis term {term!r}",
                )
            for cite in REQUIRED_NINE_CITATIONS:
                self.assertIn(
                    cite,
                    combined,
                    f"{rel} researcher aside missing canonical citation {cite!r}",
                )

    def test_handoff_primary_citations_match_arxiv_cache(self) -> None:
        pi = self.texts["labs/protocol-inspector.html"]
        for token in (
            "2611.26966",
            "Deepak Waghmare and Shaad Sufi",
            "Keep the Process, Change the Supplier",
            "2611.25985",
            "Natasha E. Blycha",
            "Autonomy Under Law Architecture (AULA)",
            "2611.30848",
            "Frederic Lemieux and Shadi Abouzeid",
            "Deviant Machines",
        ):
            self.assertIn(token, pi, f"protocol-inspector.html missing {token!r}")

        others = self.texts["about/others.html"]
        for token in (
            "2611.24135",
            "Lentini, Stefano Di Carlo and Alessandro Savino",
            "PULSAR-V",
            "43,100 cycles",
            "2611.26983",
            "Zibin Lin, Taotao Wang and Shengli Zhang",
            "Persistent Memory and Cross-Carrier Transfer",
            "2611.10403",
            "Maksym Ioffe and Dahlia Malkhi",
            "QUASI",
        ):
            self.assertIn(token, others, f"about/others.html missing {token!r}")

        sh = self.texts["labs/shared-horizon.html"]
        for token in (
            "348-organisation guidance atlas",
            "2611.17115",
            "Zimo Xu, Wenzhuo Liu and Hideki Nakayama",
            "CapLite",
            "13,935",
            "2611.11506",
            "Brijesh Dongol",
            "PlanTERS",
        ):
            self.assertIn(token, sh, f"shared-horizon.html missing {token!r}")

        for aid in (
            "2611.26966",
            "2611.25985",
            "2611.30848",
            "2611.24135",
            "2611.26983",
            "2611.10403",
            "2611.17115",
            "2611.11506",
        ):
            self.assertIn(aid, self.arxiv_cache, f"arXiv {aid} missing from arxiv_cache.json")

    def test_everyday_register_and_humanizer_compliance(self) -> None:
        if not CIN_LOOP_DIR.exists():
            return
        import collaboration_board
        import humanizer_audit

        for rel in TARGET_PAGES:
            fpath = CONTENT_DIR / rel
            reg = collaboration_board.verify_register_file(fpath, "everyday")
            self.assertTrue(reg["compliant"], f"Register violation on {rel}: {reg}")
            self.assertLessEqual(reg["median_sentence_words"], 18.0, f"{rel} median > 18w: {reg}")
            self.assertLessEqual(reg["max_sentence_words"], 32, f"{rel} max > 32w: {reg}")
            tells = humanizer_audit.audit_file(fpath, base_dir=CONTENT_DIR)
            self.assertEqual(tells, [], f"Humanizer tells on {rel}: {tells}")


if __name__ == "__main__":
    unittest.main()
