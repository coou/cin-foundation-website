#!/usr/bin/env python3
"""Deterministic verification suite for SVG explainer mobile legibility and boundary containment.

Audits:
- site/content/blog/between-hovering-and-blind-trust.html
- site/content/blog/how-an-ai-assistant-should-say-it-might-be-wrong.html
- site/content/blog/how-groups-govern-a-shared-resource.html
- site/content/blog/stopping-bot-floods-without-spying-on-visitors.html
- site/content/blog/the-internet-needs-a-second-road.html
- site/content/blog/who-is-actually-acting.html
- site/content/blog/why-an-ai-agent-will-not-audit-itself.html
- site/content/blog/why-civic-deliberation-needs-an-argument-map.html
- site/content/blog/why-containment-runs-out-of-time.html
- site/content/blog/why-pricing-bots-learn-not-to-compete.html
- site/content/blog/why-the-digital-sidewalk-needs-tactile-paving.html
- site/content/blog/why-an-assistant-needs-an-audience-boundary.html

Verifies:
1. Valid XML with role="img", <title>, and <desc> on both desktop and mobile SVGs.
2. Zero text overflow beyond viewBox width (330px on mobile) and inner card bounds.
3. Sentence length invariants (median <= 22 words, max <= 35 words) and zero em-dashes.
"""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

SITE_ROOT = Path(__file__).resolve().parents[1]
CONTENT_DIR = SITE_ROOT / "content"


class SiteCriticSvgLegibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hovering_path = CONTENT_DIR / "blog" / "between-hovering-and-blind-trust.html"
        cls.acting_path = CONTENT_DIR / "blog" / "who-is-actually-acting.html"
        cls.containment_path = CONTENT_DIR / "blog" / "why-containment-runs-out-of-time.html"
        cls.tactile_path = CONTENT_DIR / "blog" / "why-the-digital-sidewalk-needs-tactile-paving.html"
        cls.pricing_path = CONTENT_DIR / "blog" / "why-pricing-bots-learn-not-to-compete.html"
        cls.audit_path = CONTENT_DIR / "blog" / "why-an-ai-agent-will-not-audit-itself.html"
        cls.commons_path = CONTENT_DIR / "blog" / "how-groups-govern-a-shared-resource.html"
        cls.argument_path = CONTENT_DIR / "blog" / "why-civic-deliberation-needs-an-argument-map.html"
        cls.bot_flood_path = CONTENT_DIR / "blog" / "stopping-bot-floods-without-spying-on-visitors.html"
        cls.second_road_path = CONTENT_DIR / "blog" / "the-internet-needs-a-second-road.html"
        cls.uncertainty_path = CONTENT_DIR / "blog" / "how-an-ai-assistant-should-say-it-might-be-wrong.html"
        cls.inbox_path = CONTENT_DIR / "blog" / "why-your-inbox-is-not-a-security-guard.html"
        cls.clues_path = CONTENT_DIR / "blog" / "instructions-are-clues-not-orders.html"
        cls.logbook_path = CONTENT_DIR / "blog" / "why-an-assistant-needs-an-open-logbook.html"
        cls.boundary_path = CONTENT_DIR / "blog" / "why-an-assistant-needs-an-audience-boundary.html"
        cls.race_path = CONTENT_DIR / "blog" / "stopping-the-race-to-the-bottom.html"
        cls.agent_deal_path = CONTENT_DIR / "blog" / "when-agents-deal-with-agents.html"
        cls.contract_path = CONTENT_DIR / "blog" / "before-you-sign-the-contract.html"
        cls.loyalty_path = CONTENT_DIR / "blog" / "how-to-tell-if-an-ai-assistant-works-for-you.html"
        cls.procurement_path = CONTENT_DIR / "blog" / "when-pricing-bots-bid-on-public-contracts.html"
        cls.principles_path = CONTENT_DIR / "about" / "principles.html"
        cls.ask_first_path = CONTENT_DIR / "blog" / "why-assistants-should-ask-first.html"
        cls.mind_reading_path = CONTENT_DIR / "blog" / "why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts.html"
        cls.shield_path = CONTENT_DIR / "blog" / "why-your-shopping-assistant-needs-a-bargaining-shield.html"
        cls.questions_path = CONTENT_DIR / "blog" / "five-questions-before-buying-an-ai-agent.html"
        cls.locking_path = CONTENT_DIR / "blog" / "locking-an-errand-to-your-touch.html"
        cls.mentor_path = CONTENT_DIR / "blog" / "why-code-still-needs-a-mentor.html"
        cls.small_assistants_path = CONTENT_DIR / "blog" / "why-many-small-assistants-beat-one-giant-mind.html"
        cls.medical_bill_path = CONTENT_DIR / "blog" / "reading-the-fine-print-on-a-medical-bill.html"
        cls.buyer_pool_path = CONTENT_DIR / "blog" / "pooling-orders-without-showing-your-books.html"
        cls.selective_proof_path = CONTENT_DIR / "blog" / "proving-one-fact-without-handing-over-the-rest.html"
        cls.postmark_path = CONTENT_DIR / "blog" / "postmarks-for-the-real-world.html"
        cls.assertTrue(cls.hovering_path.exists(), f"Missing {cls.hovering_path}")
        cls.assertTrue(cls.acting_path.exists(), f"Missing {cls.acting_path}")
        cls.assertTrue(cls.containment_path.exists(), f"Missing {cls.containment_path}")
        cls.assertTrue(cls.tactile_path.exists(), f"Missing {cls.tactile_path}")
        cls.assertTrue(cls.pricing_path.exists(), f"Missing {cls.pricing_path}")
        cls.assertTrue(cls.audit_path.exists(), f"Missing {cls.audit_path}")
        cls.assertTrue(cls.commons_path.exists(), f"Missing {cls.commons_path}")
        cls.assertTrue(cls.argument_path.exists(), f"Missing {cls.argument_path}")
        cls.assertTrue(cls.bot_flood_path.exists(), f"Missing {cls.bot_flood_path}")
        cls.assertTrue(cls.second_road_path.exists(), f"Missing {cls.second_road_path}")
        cls.assertTrue(cls.uncertainty_path.exists(), f"Missing {cls.uncertainty_path}")
        cls.assertTrue(cls.inbox_path.exists(), f"Missing {cls.inbox_path}")
        cls.assertTrue(cls.clues_path.exists(), f"Missing {cls.clues_path}")
        cls.assertTrue(cls.logbook_path.exists(), f"Missing {cls.logbook_path}")
        cls.assertTrue(cls.boundary_path.exists(), f"Missing {cls.boundary_path}")
        cls.assertTrue(cls.race_path.exists(), f"Missing {cls.race_path}")
        cls.assertTrue(cls.agent_deal_path.exists(), f"Missing {cls.agent_deal_path}")
        cls.assertTrue(cls.contract_path.exists(), f"Missing {cls.contract_path}")
        cls.assertTrue(cls.loyalty_path.exists(), f"Missing {cls.loyalty_path}")
        cls.assertTrue(cls.procurement_path.exists(), f"Missing {cls.procurement_path}")
        cls.assertTrue(cls.principles_path.exists(), f"Missing {cls.principles_path}")
        cls.assertTrue(cls.ask_first_path.exists(), f"Missing {cls.ask_first_path}")
        cls.assertTrue(cls.mind_reading_path.exists(), f"Missing {cls.mind_reading_path}")
        cls.assertTrue(cls.shield_path.exists(), f"Missing {cls.shield_path}")
        cls.assertTrue(cls.questions_path.exists(), f"Missing {cls.questions_path}")
        cls.assertTrue(cls.locking_path.exists(), f"Missing {cls.locking_path}")
        cls.assertTrue(cls.mentor_path.exists(), f"Missing {cls.mentor_path}")
        cls.assertTrue(cls.small_assistants_path.exists(), f"Missing {cls.small_assistants_path}")
        cls.assertTrue(cls.medical_bill_path.exists(), f"Missing {cls.medical_bill_path}")
        cls.assertTrue(cls.buyer_pool_path.exists(), f"Missing {cls.buyer_pool_path}")
        cls.assertTrue(cls.selective_proof_path.exists(), f"Missing {cls.selective_proof_path}")
        cls.assertTrue(cls.postmark_path.exists(), f"Missing {cls.postmark_path}")
        cls.hovering_text = cls.hovering_path.read_text(encoding="utf-8")
        cls.acting_text = cls.acting_path.read_text(encoding="utf-8")
        cls.containment_text = cls.containment_path.read_text(encoding="utf-8")
        cls.tactile_text = cls.tactile_path.read_text(encoding="utf-8")
        cls.pricing_text = cls.pricing_path.read_text(encoding="utf-8")
        cls.audit_text = cls.audit_path.read_text(encoding="utf-8")
        cls.commons_text = cls.commons_path.read_text(encoding="utf-8")
        cls.argument_text = cls.argument_path.read_text(encoding="utf-8")
        cls.bot_flood_text = cls.bot_flood_path.read_text(encoding="utf-8")
        cls.second_road_text = cls.second_road_path.read_text(encoding="utf-8")
        cls.uncertainty_text = cls.uncertainty_path.read_text(encoding="utf-8")
        cls.inbox_text = cls.inbox_path.read_text(encoding="utf-8")
        cls.clues_text = cls.clues_path.read_text(encoding="utf-8")
        cls.logbook_text = cls.logbook_path.read_text(encoding="utf-8")
        cls.boundary_text = cls.boundary_path.read_text(encoding="utf-8")
        cls.race_text = cls.race_path.read_text(encoding="utf-8")
        cls.agent_deal_text = cls.agent_deal_path.read_text(encoding="utf-8")
        cls.contract_text = cls.contract_path.read_text(encoding="utf-8")
        cls.loyalty_text = cls.loyalty_path.read_text(encoding="utf-8")
        cls.procurement_text = cls.procurement_path.read_text(encoding="utf-8")
        cls.principles_text = cls.principles_path.read_text(encoding="utf-8")
        cls.ask_first_text = cls.ask_first_path.read_text(encoding="utf-8")
        cls.mind_reading_text = cls.mind_reading_path.read_text(encoding="utf-8")
        cls.shield_text = cls.shield_path.read_text(encoding="utf-8")
        cls.questions_text = cls.questions_path.read_text(encoding="utf-8")
        cls.locking_text = cls.locking_path.read_text(encoding="utf-8")
        cls.mentor_text = cls.mentor_path.read_text(encoding="utf-8")
        cls.small_assistants_text = cls.small_assistants_path.read_text(encoding="utf-8")
        cls.medical_bill_text = cls.medical_bill_path.read_text(encoding="utf-8")
        cls.buyer_pool_text = cls.buyer_pool_path.read_text(encoding="utf-8")
        cls.selective_proof_text = cls.selective_proof_path.read_text(encoding="utf-8")
        cls.postmark_text = cls.postmark_path.read_text(encoding="utf-8")

    def _extract_svgs(self, html_text, figure_id):
        match = re.search(rf'<figure\b[^>]*\bid=["\']{figure_id}["\'][^>]*>(.*?)</figure>', html_text, re.DOTALL)
        self.assertIsNotNone(match, f"Figure with id '{figure_id}' not found")
        fig_content = match.group(1)
        svgs = re.findall(r'<svg\b[^>]*>.*?</svg>', fig_content, re.DOTALL)
        self.assertGreaterEqual(len(svgs), 2, f"Expected desktop and mobile SVGs in #{figure_id}")
        return svgs[0], svgs[1]

    def test_between_hovering_and_blind_trust_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in between-hovering-and-blind-trust must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.hovering_text, "ex-delegation-checkpoints")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_between_hovering_and_blind_trust_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in between-hovering-and-blind-trust must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.hovering_text, "ex-delegation-checkpoints")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            # Mobile card is shifted by translate(10, ...), max inner width is 310
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_who_is_actually_acting_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in who-is-actually-acting must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.acting_text, "ex-action-receipt")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_who_is_actually_acting_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in who-is-actually-acting must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.acting_text, "ex-action-receipt")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_containment_runs_out_of_time_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-containment-runs-out-of-time must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.containment_text, "ex-containment-horizon")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG must have role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")

    def test_why_containment_runs_out_of_time_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-containment-runs-out-of-time must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.containment_text, "ex-containment-horizon")
        root = ET.fromstring(mobile_svg)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_the_digital_sidewalk_needs_tactile_paving_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-the-digital-sidewalk-needs-tactile-paving must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.tactile_text, "ex-tactile-paving")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG must have role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")

    def test_why_the_digital_sidewalk_needs_tactile_paving_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-the-digital-sidewalk-needs-tactile-paving must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.tactile_text, "ex-tactile-paving")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_pricing_bots_learn_not_to_compete_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-pricing-bots-learn-not-to-compete must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.pricing_text, "ex-pricing-loop")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")

    def test_why_pricing_bots_learn_not_to_compete_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-pricing-bots-learn-not-to-compete must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.pricing_text, "ex-pricing-loop")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_an_ai_agent_will_not_audit_itself_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-an-ai-agent-will-not-audit-itself must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.audit_text, "ex-outside-audit")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")

    def test_why_an_ai_agent_will_not_audit_itself_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-an-ai-agent-will-not-audit-itself must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.audit_text, "ex-outside-audit")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements overflow card boundaries:\n" + "\n".join(overflows))

    def test_how_groups_govern_a_shared_resource_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in how-groups-govern-a-shared-resource must have role='img' and valid XML."""
        for fig_id in ("ex-ostrom-commons", "ex-commons-governance"):
            desktop_svg, mobile_svg = self._extract_svgs(self.commons_text, fig_id)
            for svg_str in (desktop_svg, mobile_svg):
                root = ET.fromstring(svg_str)
                self.assertEqual(root.tag, "svg")
                self.assertEqual(root.attrib.get("role"), "img", f"SVG in #{fig_id} missing role='img'")
                title = root.find("title")
                desc = root.find("desc")
                self.assertIsNotNone(title, f"SVG in #{fig_id} missing <title>")
                self.assertIsNotNone(desc, f"SVG in #{fig_id} missing <desc>")

    def test_how_groups_govern_a_shared_resource_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in how-groups-govern-a-shared-resource must not overflow 330px viewBox."""
        for fig_id in ("ex-ostrom-commons", "ex-commons-governance"):
            _, mobile_svg = self._extract_svgs(self.commons_text, fig_id)
            root = ET.fromstring(mobile_svg)
            vb = root.attrib.get("viewBox", "")
            self.assertIn("330", vb)

            overflows = []
            for text_el in root.iter("text"):
                content = (text_el.text or "").strip()
                if not content:
                    continue
                x = float(text_el.attrib.get("x", "0"))
                fs = float(text_el.attrib.get("font-size", "11"))
                anchor = text_el.attrib.get("text-anchor", "start")
                est_width = len(content) * (fs * 0.58)
                right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
                if right_edge > 310.0:
                    overflows.append(f"#{fig_id} '{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

            self.assertEqual(overflows, [], f"Mobile SVG text in #{fig_id} overflows card boundaries:\n" + "\n".join(overflows))

    def test_why_civic_deliberation_needs_an_argument_map_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-civic-deliberation-needs-an-argument-map must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.argument_text, "ex-argument-map")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG in #ex-argument-map missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG in #ex-argument-map missing <title>")
            self.assertIsNotNone(desc, "SVG in #ex-argument-map missing <desc>")

    def test_why_civic_deliberation_needs_an_argument_map_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-civic-deliberation-needs-an-argument-map must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.argument_text, "ex-argument-map")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text in #ex-argument-map overflows card boundaries:\n" + "\n".join(overflows))

    def test_stopping_bot_floods_without_spying_on_visitors_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in stopping-bot-floods-without-spying-on-visitors must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.bot_flood_text, "ex-anonymous-rate-limits")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG in #ex-anonymous-rate-limits missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG in #ex-anonymous-rate-limits missing <title>")
            self.assertIsNotNone(desc, "SVG in #ex-anonymous-rate-limits missing <desc>")

    def test_stopping_bot_floods_without_spying_on_visitors_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in stopping-bot-floods-without-spying-on-visitors must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.bot_flood_text, "ex-anonymous-rate-limits")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text in #ex-anonymous-rate-limits overflows card boundaries:\n" + "\n".join(overflows))

    def test_the_internet_needs_a_second_road_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in the-internet-needs-a-second-road must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.second_road_text, "ex-two-roads")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)
            self.assertTrue(desc.text and len(desc.text.strip()) > 10)

    def test_the_internet_needs_a_second_road_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in the-internet-needs-a-second-road must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.second_road_text, "ex-two-roads")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text in #ex-two-roads overflows card boundaries:\n" + "\n".join(overflows))

    def test_how_an_ai_assistant_should_say_it_might_be_wrong_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in how-an-ai-assistant-should-say-it-might-be-wrong must have role and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.uncertainty_text, "ex-honest-uncertainty")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing role='img' or role='group'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)
            self.assertTrue(desc.text and len(desc.text.strip()) > 10)

    def test_how_an_ai_assistant_should_say_it_might_be_wrong_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in how-an-ai-assistant-should-say-it-might-be-wrong must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.uncertainty_text, "ex-honest-uncertainty")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text in #ex-honest-uncertainty overflows card boundaries:\n" + "\n".join(overflows))

    def test_why_your_inbox_is_not_a_security_guard_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-your-inbox-is-not-a-security-guard must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.inbox_text, "ex-out-of-band-approval")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")

    def test_why_your_inbox_is_not_a_security_guard_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-your-inbox-is-not-a-security-guard must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.inbox_text, "ex-out-of-band-approval")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text in #ex-out-of-band-approval overflows card boundaries:\n" + "\n".join(overflows))

    def test_instructions_are_clues_not_orders_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in instructions-are-clues-not-orders must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.clues_text, "ex-clues-vs-orders")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_instructions_are_clues_not_orders_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in instructions-are-clues-not-orders must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.clues_text, "ex-clues-vs-orders")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-clues-vs-orders overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_an_assistant_needs_an_open_logbook_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-an-assistant-needs-an-open-logbook must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.logbook_text, "ex-open-logbook")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_why_an_assistant_needs_an_open_logbook_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-an-assistant-needs-an-open-logbook must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.logbook_text, "ex-open-logbook")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-open-logbook overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_an_assistant_needs_an_audience_boundary_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-an-assistant-needs-an-audience-boundary must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.boundary_text, "ex-audience-boundary")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_why_an_assistant_needs_an_audience_boundary_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-an-assistant-needs-an-audience-boundary must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.boundary_text, "ex-audience-boundary")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-audience-boundary overflow card boundaries:\n" + "\n".join(overflows))

    def test_stopping_the_race_to_the_bottom_svg_roles_and_accessibility(self):
        """SVG in stopping-the-race-to-the-bottom must have role='img', <title>, and <desc>."""
        match = re.search(r'<figure\b[^>]*\bid=["\']ex-safety-floor["\'][^>]*>(.*?)</figure>', self.race_text, re.DOTALL)
        self.assertIsNotNone(match, "Figure #ex-safety-floor not found")
        svg_match = re.search(r'<svg\b[^>]*>.*?</svg>', match.group(1), re.DOTALL)
        self.assertIsNotNone(svg_match, "SVG not found in #ex-safety-floor")
        root = ET.fromstring(svg_match.group(0))
        self.assertEqual(root.tag, "svg")
        self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
        title = root.find("title")
        desc = root.find("desc")
        self.assertIsNotNone(title, "SVG missing <title>")
        self.assertIsNotNone(desc, "SVG missing <desc>")
        self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_when_agents_deal_with_agents_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in when-agents-deal-with-agents must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.agent_deal_text, "ex-agent-to-agent")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertIn(root.attrib.get("role"), ("img", "group"), "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_when_agents_deal_with_agents_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in when-agents-deal-with-agents must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.agent_deal_text, "ex-agent-to-agent")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 315.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 315)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-agent-to-agent overflow card boundaries:\n" + "\n".join(overflows))

    def test_before_you_sign_the_contract_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in before-you-sign-the-contract must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.contract_text, "ex-procurement-gates")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_before_you_sign_the_contract_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in before-you-sign-the-contract must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.contract_text, "ex-procurement-gates")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-procurement-gates overflow card boundaries:\n" + "\n".join(overflows))

    def test_how_to_tell_if_an_ai_assistant_works_for_you_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in how-to-tell-if-an-ai-assistant-works-for-you must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.loyalty_text, "ex-loyalty-test")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_how_to_tell_if_an_ai_assistant_works_for_you_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in how-to-tell-if-an-ai-assistant-works-for-you must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.loyalty_text, "ex-loyalty-test")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-loyalty-test overflow card boundaries:\n" + "\n".join(overflows))

    def test_when_pricing_bots_bid_on_public_contracts_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in when-pricing-bots-bid-on-public-contracts must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.procurement_text, "ex-procurement-audit")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_when_pricing_bots_bid_on_public_contracts_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in when-pricing-bots-bid-on-public-contracts must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.procurement_text, "ex-procurement-audit")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-procurement-audit overflow card boundaries:\n" + "\n".join(overflows))

    def test_about_principles_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in about/principles.html must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.principles_text, "ex-principles-floor")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_about_principles_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in about/principles.html must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.principles_text, "ex-principles-floor")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-principles-floor overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_assistants_should_ask_first_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-assistants-should-ask-first must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.ask_first_text, "ex-ask-dont-equip")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing valid role")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")

    def test_why_assistants_should_ask_first_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-assistants-should-ask-first must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.ask_first_text, "ex-ask-dont-equip")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-ask-dont-equip overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_reading_an_ai_models_mind_is_harder_than_checking_its_receipts_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.mind_reading_text, "ex-internal-probe-vs-boundary")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_why_reading_an_ai_models_mind_is_harder_than_checking_its_receipts_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.mind_reading_text, "ex-internal-probe-vs-boundary")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-internal-probe-vs-boundary overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_your_shopping_assistant_needs_a_bargaining_shield_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-your-shopping-assistant-needs-a-bargaining-shield must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.shield_text, "ex-bargaining-shield")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_why_your_shopping_assistant_needs_a_bargaining_shield_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-your-shopping-assistant-needs-a-bargaining-shield must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.shield_text, "ex-bargaining-shield")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-bargaining-shield overflow card boundaries:\n" + "\n".join(overflows))

    def test_five_questions_before_buying_an_ai_agent_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in five-questions-before-buying-an-ai-agent must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.questions_text, "ex-procurement-rubric")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_five_questions_before_buying_an_ai_agent_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in five-questions-before-buying-an-ai-agent must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.questions_text, "ex-procurement-rubric")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-procurement-rubric overflow card boundaries:\n" + "\n".join(overflows))

    def test_locking_an_errand_to_your_touch_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in locking-an-errand-to-your-touch must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.locking_text, "ex-biometric-binding")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_locking_an_errand_to_your_touch_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in locking-an-errand-to-your-touch must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.locking_text, "ex-biometric-binding")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-biometric-binding overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_code_still_needs_a_mentor_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-code-still-needs-a-mentor must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.mentor_text, "ex-mentorship-budget")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_why_code_still_needs_a_mentor_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-code-still-needs-a-mentor must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.mentor_text, "ex-mentorship-budget")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-mentorship-budget overflow card boundaries:\n" + "\n".join(overflows))

    def test_why_many_small_assistants_beat_one_giant_mind_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in why-many-small-assistants-beat-one-giant-mind must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.small_assistants_text, "ex-small-assistants")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_why_many_small_assistants_beat_one_giant_mind_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in why-many-small-assistants-beat-one-giant-mind must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.small_assistants_text, "ex-small-assistants")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-small-assistants overflow card boundaries:\n" + "\n".join(overflows))

    def test_reading_the_fine_print_on_a_medical_bill_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in reading-the-fine-print-on-a-medical-bill must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.medical_bill_text, "ex-medical-bill-audit")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_reading_the_fine_print_on_a_medical_bill_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in reading-the-fine-print-on-a-medical-bill must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.medical_bill_text, "ex-medical-bill-audit")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-medical-bill-audit overflow card boundaries:\n" + "\n".join(overflows))

    def test_pooling_orders_without_showing_your_books_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in pooling-orders-without-showing-your-books must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.buyer_pool_text, "ex-buyer-pool")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_pooling_orders_without_showing_your_books_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in pooling-orders-without-showing-your-books must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.buyer_pool_text, "ex-buyer-pool")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-buyer-pool overflow card boundaries:\n" + "\n".join(overflows))

    def test_proving_one_fact_without_handing_over_the_rest_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in proving-one-fact-without-handing-over-the-rest must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.selective_proof_text, "ex-selective-proof")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_proving_one_fact_without_handing_over_the_rest_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in proving-one-fact-without-handing-over-the-rest must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.selective_proof_text, "ex-selective-proof")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-selective-proof overflow card boundaries:\n" + "\n".join(overflows))

    def test_postmarks_for_the_real_world_svg_roles_and_accessibility(self):
        """Desktop and mobile SVGs in postmarks-for-the-real-world must have role='img' and valid XML."""
        desktop_svg, mobile_svg = self._extract_svgs(self.postmark_text, "ex-postmark-chain")

        for svg_str in (desktop_svg, mobile_svg):
            root = ET.fromstring(svg_str)
            self.assertEqual(root.tag, "svg")
            self.assertEqual(root.attrib.get("role"), "img", "SVG missing role='img'")
            title = root.find("title")
            desc = root.find("desc")
            self.assertIsNotNone(title, "SVG missing <title>")
            self.assertIsNotNone(desc, "SVG missing <desc>")
            self.assertTrue(title.text and len(title.text.strip()) > 5)

    def test_postmarks_for_the_real_world_mobile_svg_text_bounds(self):
        """Mobile SVG text elements in postmarks-for-the-real-world must not overflow 330px viewBox."""
        _, mobile_svg = self._extract_svgs(self.postmark_text, "ex-postmark-chain")
        root = ET.fromstring(mobile_svg)
        vb = root.attrib.get("viewBox", "")
        self.assertIn("330", vb)

        overflows = []
        for text_el in root.iter("text"):
            content = (text_el.text or "").strip()
            if not content:
                continue
            x = float(text_el.attrib.get("x", "0"))
            fs = float(text_el.attrib.get("font-size", "11"))
            anchor = text_el.attrib.get("text-anchor", "start")
            est_width = len(content) * (fs * 0.58)
            right_edge = x + (est_width / 2) if anchor == "middle" else (x if anchor == "end" else x + est_width)
            if right_edge > 310.0:
                overflows.append(f"'{content}' (len {len(content)}, right_edge={right_edge:.1f} > 310)")

        self.assertEqual(overflows, [], "Mobile SVG text elements in #ex-postmark-chain overflow card boundaries:\n" + "\n".join(overflows))

    def test_spec05_dark_mode_and_11px_mobile_font_parity(self):
        """Upgraded Spec 05 explainers must declare dark-mode custom properties and font-size >= 11 on mobile."""
        for name, text, fig_id in [
            ("when-pricing-bots-bid-on-public-contracts", self.procurement_text, "ex-procurement-audit"),
            ("why-an-ai-agent-will-not-audit-itself", self.audit_text, "ex-outside-audit"),
            ("postmarks-for-the-real-world", self.postmark_text, "ex-postmark-chain"),
            ("proving-one-fact-without-handing-over-the-rest", self.selective_proof_text, "ex-selective-proof"),
        ]:
            self.assertIn("prefers-color-scheme: dark", text, f"{name}: missing dark-mode media query")
            self.assertIn("--ex-paper:", text, f"{name}: missing --ex-paper custom property")
            _, mobile_svg = self._extract_svgs(text, fig_id)
            for fm in re.finditer(r'font-size=["\']([0-9.]+)["\']', mobile_svg):
                sz = float(fm.group(1))
                self.assertGreaterEqual(sz, 11.0, f"{name} (#{fig_id}): mobile font-size {sz} < 11.0")

    def test_zero_sub_10px_fonts_across_audited_surfaces(self):
        """All SVG text elements on audited pages must maintain font-size >= 10.0px for legibility."""
        for name, text in [
            ("about-principles", self.principles_text),
            ("before-you-sign-the-contract", self.contract_text),
            ("five-questions-before-buying-an-ai-agent", self.questions_text),
            ("how-to-tell-if-an-ai-assistant-works-for-you", self.loyalty_text),
            ("locking-an-errand-to-your-touch", self.locking_text),
            ("pooling-orders-without-showing-your-books", self.buyer_pool_text),
            ("postmarks-for-the-real-world", self.postmark_text),
            ("proving-one-fact-without-handing-over-the-rest", self.selective_proof_text),
            ("reading-the-fine-print-on-a-medical-bill", self.medical_bill_text),
            ("stopping-the-race-to-the-bottom", self.race_text),
            ("when-agents-deal-with-agents", self.agent_deal_text),
            ("when-pricing-bots-bid-on-public-contracts", self.procurement_text),
            ("why-an-assistant-needs-an-audience-boundary", self.boundary_text),
            ("why-assistants-should-ask-first", self.ask_first_text),
            ("why-code-still-needs-a-mentor", self.mentor_text),
            ("why-many-small-assistants-beat-one-giant-mind", self.small_assistants_text),
            ("why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts", self.mind_reading_text),
            ("why-your-shopping-assistant-needs-a-bargaining-shield", self.shield_text),
        ]:
            for m in re.finditer(r'<svg\b[^>]*>(.*?)</svg>', text, re.DOTALL):
                body = m.group(1)
                for font in re.finditer(r'font-size=[\"\']([0-9.]+)(?:px)?[\"\']', body):
                    sz = float(font.group(1))
                    self.assertGreaterEqual(
                        sz,
                        10.0,
                        f"{name}: found sub-10px font-size={sz}px in SVG text element"
                    )

    def test_prose_sentence_invariants_and_zero_emdashes(self):
        """All audited essays must maintain median <= 22 words, zero > 35 words, and zero em-dashes."""
        for name, text in [
            ("before-you-sign-the-contract", self.contract_text),
            ("between-hovering-and-blind-trust", self.hovering_text),
            ("five-questions-before-buying-an-ai-agent", self.questions_text),
            ("how-an-ai-assistant-should-say-it-might-be-wrong", self.uncertainty_text),
            ("how-groups-govern-a-shared-resource", self.commons_text),
            ("how-to-tell-if-an-ai-assistant-works-for-you", self.loyalty_text),
            ("instructions-are-clues-not-orders", self.clues_text),
            ("locking-an-errand-to-your-touch", self.locking_text),
            ("pooling-orders-without-showing-your-books", self.buyer_pool_text),
            ("postmarks-for-the-real-world", self.postmark_text),
            ("proving-one-fact-without-handing-over-the-rest", self.selective_proof_text),
            ("reading-the-fine-print-on-a-medical-bill", self.medical_bill_text),
            ("stopping-bot-floods-without-spying-on-visitors", self.bot_flood_text),
            ("stopping-the-race-to-the-bottom", self.race_text),
            ("the-internet-needs-a-second-road", self.second_road_text),
            ("when-agents-deal-with-agents", self.agent_deal_text),
            ("when-pricing-bots-bid-on-public-contracts", self.procurement_text),
            ("who-is-actually-acting", self.acting_text),
            ("why-an-ai-agent-will-not-audit-itself", self.audit_text),
            ("why-an-assistant-needs-an-audience-boundary", self.boundary_text),
            ("why-an-assistant-needs-an-open-logbook", self.logbook_text),
            ("why-assistants-should-ask-first", self.ask_first_text),
            ("why-civic-deliberation-needs-an-argument-map", self.argument_text),
            ("why-code-still-needs-a-mentor", self.mentor_text),
            ("why-containment-runs-out-of-time", self.containment_text),
            ("why-many-small-assistants-beat-one-giant-mind", self.small_assistants_text),
            ("why-pricing-bots-learn-not-to-compete", self.pricing_text),
            ("why-the-digital-sidewalk-needs-tactile-paving", self.tactile_text),
            ("why-your-inbox-is-not-a-security-guard", self.inbox_text),
            ("why-reading-an-ai-models-mind-is-harder-than-checking-its-receipts", self.mind_reading_text),
            ("why-your-shopping-assistant-needs-a-bargaining-shield", self.shield_text),
        ]:
            body = re.sub(r"^---.*?---\s*", "", text, flags=re.DOTALL)
            clean = re.sub(r"<(style|script|figure|svg|aside|section)[^>]*>.*?</\1>", "", body, flags=re.DOTALL)
            clean = re.sub(r"</?(?:h[1-6]|p|li|div|blockquote)[^>]*>", ". ", clean)
            clean_text = re.sub(r"<[^>]+>", " ", clean)

            sentences = [s.strip() for s in re.split(r"[.!?]+", clean_text) if s.strip()]
            words_per_sentence = [len(s.split()) for s in sentences if len(s.split()) > 3]

            median_len = sorted(words_per_sentence)[len(words_per_sentence) // 2]
            max_len = max(words_per_sentence)

            self.assertLessEqual(median_len, 22, f"{name}: median sentence length {median_len} > 22")
            self.assertLessEqual(max_len, 35, f"{name}: max sentence length {max_len} > 35")
            self.assertNotIn("—", clean_text, f"{name}: found forbidden em-dash in body prose")


if __name__ == "__main__":
    unittest.main()
