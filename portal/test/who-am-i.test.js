import test from "node:test";

import assert from "node:assert/strict";

import {

  IDENTITY_QUESTIONS,

  MINIMUM_BASELINE_QUESTIONS,

  WORLD_STANDING_LENSES,

  computeCinProfile,

  buildQuestsForProfile,

  verifyQuestProofOfWork,

  evaluateUnlockedFeatures,

  matchUtteranceToContinuum,

  describeScalePosition,

  selectNextSurveyQuestion,

  buildSurveyDependencyContext,

  computeSwarmLockParameters,

  synthesizeProceduralQuestionFallback,

  resolveTimezoneJurisdiction,

  verifyQuestProofOfWorkAsync,

  estimateFairMedicalPrice,

  IEEE_7012_AGREEMENT_TEMPLATES,

  generateIEEE7012TermsReceipt,

  verifyIEEE7012Receipt,

  COOPERATIVE_GPO_CATALOG,

  computeFuzzyPsiMatch,

  generateCooperativeGpoReceipt,

  verifyCooperativeGpoReceipt,

  AGENTIC_GRAPH_TOPOLOGIES,

  simulateAgenticGraphCoordination,
  COMPARATOR_PERSONAS,

  RESEARCH_AND_COOPERATIVE_PARTNERSHIPS,
  generatePartnerCollaborationSpec,
  verifyPartnerCollaborationSpec
} from "../assets/who-am-i-engine.js";



test("Who Am I: requires 5 baseline questions before unlocking sanctuary and awards", () => {

  assert.equal(MINIMUM_BASELINE_QUESTIONS, 5);

  assert.ok(IDENTITY_QUESTIONS.length >= 14, "Should have at least 14 adaptive dependency questions");

  assert.equal(WORLD_STANDING_LENSES.length, 7, "Should have 7 global comparison lenses");



  const stage0 = evaluateUnlockedFeatures(false, 0, false);

  assert.equal(stage0.isBlankSlateAwakening, true);

  assert.equal(stage0.canSeeActiveQuestionNode, false);

  assert.equal(stage0.canSeeGratitudeAndFirstQuest, false);



  const stage1Partial = evaluateUnlockedFeatures(true, 4, false);

  assert.equal(stage1Partial.isBlankSlateAwakening, false);

  assert.equal(stage1Partial.canSeeActiveQuestionNode, true);

  assert.equal(stage1Partial.canSeeGratitudeAndFirstQuest, false);

  assert.equal(stage1Partial.canSeeMicroAppsDock, false);



  const stage2Unlocked = evaluateUnlockedFeatures(true, 5, true);

  assert.equal(stage2Unlocked.canSeeGratitudeAndFirstQuest, true);

  assert.equal(stage2Unlocked.canSeeLivingProfileWidget, true);

  assert.equal(stage2Unlocked.canSeeQuestSystemWidget, true);

  assert.equal(stage2Unlocked.canSeeProtectionAdvisorWidget, true);

  assert.equal(stage2Unlocked.canSeeMicroAppsDock, true);

});



test("Who Am I: supports continuous [-1.5, +1.5] scale including in-between and outer boundaries", () => {

  const qGov = IDENTITY_QUESTIONS.find((q) => q.id === "q-governance");

  assert.ok(qGov);



  const extremeLeft = describeScalePosition(-1.35, {

    leftLabel: qGov.leftOption.label,

    rightLabel: qGov.rightOption.label,

    leftExtremeLabel: qGov.leftExtremeLabel,

    inBetweenLabel: qGov.inBetweenLabel,

    rightExtremeLabel: qGov.rightExtremeLabel

  });

  assert.equal(extremeLeft, "Very democratic");



  const inBetween = describeScalePosition(0.0, {

    leftLabel: qGov.leftOption.label,

    rightLabel: qGov.rightOption.label,

    leftExtremeLabel: qGov.leftExtremeLabel,

    inBetweenLabel: qGov.inBetweenLabel,

    rightExtremeLabel: qGov.rightExtremeLabel

  });

  assert.equal(inBetween, "Somewhere in between");



  const extremeRight = describeScalePosition(1.4, {

    leftLabel: qGov.leftOption.label,

    rightLabel: qGov.rightOption.label,

    leftExtremeLabel: qGov.leftExtremeLabel,

    inBetweenLabel: qGov.inBetweenLabel,

    rightExtremeLabel: qGov.rightExtremeLabel

  });

  assert.equal(extremeRight, "Strict autocracy");



  assert.equal(matchUtteranceToContinuum("very democratic", "democracy", "Democracy", "autocracy", "Autocracy"), -1.35);

  assert.equal(matchUtteranceToContinuum("somewhere in between", "democracy", "Democracy", "autocracy", "Autocracy"), 0.0);

  assert.equal(matchUtteranceToContinuum("slightly autocracy", "democracy", "Democracy", "autocracy", "Autocracy"), 0.5);

});



test("Who Am I: adaptive dependency graph selects follow-up questions and detects tensions", () => {

  const answers = {

    "q-horizon": -1.0,

    "q-wealth": -0.8,

    "q-governance": -1.2,

    "q-fairness": -1.0,

    "q-work-energy": 0.9

  };



  const nextQ = selectNextSurveyQuestion(IDENTITY_QUESTIONS, answers);

  assert.ok(nextQ);

  assert.ok(["q-labor", "q-community", "q-care-load"].includes(nextQ.id));



  const ctx = buildSurveyDependencyContext(answers, IDENTITY_QUESTIONS);

  assert.equal(ctx.answeredSummary.length, 5);

  assert.ok(ctx.detectedTensions.length >= 2);



  const fallback = synthesizeProceduralQuestionFallback(ctx, 14);

  assert.ok(fallback.prompt.endsWith("?"));

});



test("Who Am I: computes profile, coupled businesses, Swarm Lock math, and 85/10/5 PoW conservation", () => {

  const answers = {

    "q-horizon": -1.0,

    "q-wealth": -1.0,

    "q-governance": -1.35,

    "q-fairness": -1.0,

    "q-work-energy": 0.8

  };

  const profile = computeCinProfile(answers, "raising two kids and watching grocery bills");

  assert.equal(profile.isCalibrated, true);

  assert.ok(profile.totalAnnualRecoveredUsd > 5000);

  assert.equal(profile.matchedBusinesses.length, 5);



  const quests = buildQuestsForProfile(profile, { city: "Toronto", country: "Canada" });

  assert.equal(quests.length, 4);

  assert.ok(quests[0].narrativePrompt.includes("Toronto"));

  assert.ok(quests[3].id.startsWith("quest-open-"));

  assert.equal(quests[3].isOpenQuest, true);



  const receipt = verifyQuestProofOfWork(

    quests[0],

    "Audited our family clinic bill and found $640 in duplicate charges."

  );

  assert.equal(receipt.envelopeType, "NECULA_PCC_RECEIPT_V4");

  assert.equal(

    receipt.shapleySplit.directSolverMmct +

      receipt.shapleySplit.upstreamLineageMmct +

      receipt.shapleySplit.commonsFloorMmct,

    receipt.totalRewardMmct

  );

  assert.equal(receipt.shapleySplit.conservationCheck, "PASS_ZERO_LEAK");



  const lockLow = computeSwarmLockParameters(0.2);

  assert.equal(lockLow.cooldownHours, 0);

  const lockHigh = computeSwarmLockParameters(0.5);

  assert.equal(lockHigh.requiredQuorumPct, 96.88);

  assert.equal(lockHigh.cooldownHours, 18);

});



test("Who Am I: dynamic topic & location synthesis, WebCrypto SHA-256 PoW, and CMS medical price audit", async () => {

  const loc = resolveTimezoneJurisdiction("America/Toronto", "en-CA");

  assert.equal(loc.city, "Toronto");

  assert.equal(loc.country, "Canada");



  const ctx = buildSurveyDependencyContext({ "q-horizon": -1.0, "q-wealth": -0.8 }, IDENTITY_QUESTIONS);

  const rentQuestion = synthesizeProceduralQuestionFallback(ctx, 14, "My rent and housing costs keep rising", loc);

  assert.ok(rentQuestion.prompt.includes("Toronto"), "Should weave detected city into synthesized question");

  assert.ok(rentQuestion.prompt.toLowerCase().includes("housing"), "Should synthesize question around user topic");



  const computeQuestion = synthesizeProceduralQuestionFallback(ctx, 15, "AI compute and GPU access is locked up", loc);

  assert.ok(computeQuestion.prompt.toLowerCase().includes("ai") || computeQuestion.prompt.toLowerCase().includes("compute"));



  const medAudit = estimateFairMedicalPrice("Comprehensive metabolic panel lab test", 420);

  assert.ok(medAudit.benchmarkSource.includes("CLFS"));

  assert.ok(medAudit.fair < 100);

  assert.ok(medAudit.savings > 300);



  const asyncReceipt = await verifyQuestProofOfWorkAsync(

    { id: "quest-open-user-defined", title: "Open Quest", rewardMmct: 60 },

    "Organized 14 neighbors in Toronto to compare hospital billing codes and share a local Ollama node."

  );

  assert.equal(asyncReceipt.proofSha256Hex.length, 64);

  assert.ok(asyncReceipt.totalRewardMmct >= 70);

  assert.equal(asyncReceipt.shapleySplit.conservationCheck, "PASS_ZERO_LEAK");

});



test("Who Am I: generates and verifies IEEE Std 7012-2025 personal privacy terms and WebCrypto receipts", async () => {

  // 1. Invariants of IEEE 7012 agreement templates

  assert.equal(IEEE_7012_AGREEMENT_TEMPLATES.length, 5, "Must support 5 canonical IEEE 7012 tiers");

  const tierIds = IEEE_7012_AGREEMENT_TEMPLATES.map((t) => t.tierId);

  assert.deepEqual(tierIds, [

    "LOCAL_ONLY_ZERO_EGRESS",

    "PSEUDONYMOUS_PAIRING",

    "PURPOSE_BOUND_CONSENT",

    "COOPERATIVE_DATA_UNION",

    "CONTROLLED_COMMERCIAL_ACCESS"

  ]);



  // 2. Reject invalid tier fail-closed

  await assert.rejects(

    async () => {

      await generateIEEE7012TermsReceipt({}, "UNRECOGNIZED_TIER_ID");

    },

    { message: /Invalid IEEE 7012 privacy tier/ }

  );



  // 3. Generate canonical Tier 0 (Local Only Zero Egress) receipt

  const mockProfile = {

    topBusiness: { name: "Personal Health & Billing Advocate" }

  };

  const receipt = await generateIEEE7012TermsReceipt(mockProfile, "LOCAL_ONLY_ZERO_EGRESS", {

    counterparty: "cintnet.org-sanctuary",

    jurisdiction: "IEEE-7012-UNIVERSAL",

    notes: "Strict zero-egress local audit test."

  });



  assert.ok(receipt.receipt_id.startsWith("IEEE7012-LOCAL_ONLY_ZERO_EGRESS-"));

  assert.equal(receipt.receipt_sha256.length, 64, "SHA-256 digest must be 64-hex string");

  assert.equal(receipt.payload.standard, "IEEE Std 7012-2025");

  assert.equal(receipt.payload.egress_allowed, false);

  assert.equal(receipt.payload.subject_archetype, "Personal Health & Billing Advocate");



  // 4. Verify valid receipt

  const check = await verifyIEEE7012Receipt(receipt);

  assert.equal(check.valid, true);

  assert.equal(check.tier_id, "LOCAL_ONLY_ZERO_EGRESS");

  assert.equal(check.digest, receipt.receipt_sha256);



  // 5. Tamper detection: modifying any payload field invalidates the cryptographic receipt

  const tampered = JSON.parse(JSON.stringify(receipt));

  tampered.payload.egress_allowed = true; // Adversarial mutation

  const tamperedCheck = await verifyIEEE7012Receipt(tampered);

  assert.equal(tamperedCheck.valid, false);

  assert.ok(tamperedCheck.reason.includes("mismatch"));



  // 6. Fail-closed on missing or malformed inputs

  assert.equal((await verifyIEEE7012Receipt(null)).valid, false);

  assert.equal((await verifyIEEE7012Receipt({})).valid, false);

  assert.equal((await verifyIEEE7012Receipt({ payload: {}, receipt_sha256: "123" })).valid, false);

});





test("Who Am I: fuzzy private set intersection (PSI) matching and cooperative GPO receipt verification", async () => {

  // 1. Catalog invariants

  assert.ok(COOPERATIVE_GPO_CATALOG.length >= 7, "Must contain at least 7 canonical GPO items");

  for (const item of COOPERATIVE_GPO_CATALOG) {

    assert.ok(item.code.length >= 3);

    assert.ok(item.fairBenchmarkCash > 0);

    assert.ok(item.cooperativeDiscountPct >= 20 && item.cooperativeDiscountPct <= 50);

    assert.ok(item.participatingCohorts >= 10);

  }



  // 2. Exact CPT code matching via fuzzy PSI

  const exactMatch = computeFuzzyPsiMatch("Hospital emergency facility billed CPT 70551 for scan", 3200);

  assert.equal(exactMatch.isMatched, true);

  assert.equal(exactMatch.matchedItem.code, "CPT 70551");

  assert.equal(exactMatch.distance, 0.0);

  assert.equal(exactMatch.cooperativeDiscountPct, 42);

  assert.ok(exactMatch.cooperativeRate < 300);

  assert.ok(exactMatch.totalSavings > 2900);

  assert.equal(exactMatch.nonDisclosedCount, COOPERATIVE_GPO_CATALOG.length - 1);

  assert.equal(exactMatch.cohortSize, 84);

  assert.equal(exactMatch.provenancePaper, "arXiv:2608.17770");



  // 3. Fuzzy description matching without explicit CPT code

  const fuzzyMatch = computeFuzzyPsiMatch("Routine comprehensive metabolic blood panel", 380);

  assert.equal(fuzzyMatch.isMatched, true);

  assert.equal(fuzzyMatch.matchedItem.code, "CLFS 80053");

  assert.ok(fuzzyMatch.distance <= 0.45);

  assert.equal(fuzzyMatch.cooperativeDiscountPct, 45);

  assert.ok(fuzzyMatch.cooperativeRate < 20);

  assert.equal(fuzzyMatch.cohortSize, 210);



  // 4. Non-matching input fails closed with zero disclosure

  const noMatch = computeFuzzyPsiMatch("Antique grandfather clock mahogany restoration", 1200);

  assert.equal(noMatch.isMatched, false);

  assert.equal(noMatch.matchedItem, null);

  assert.equal(noMatch.totalSavings, 0);

  assert.equal(noMatch.nonDisclosedCount, COOPERATIVE_GPO_CATALOG.length);



  // 5. Generate cryptographic GPO receipt

  const receipt = await generateCooperativeGpoReceipt("Brain MRI scan CPT 70551", 3200, exactMatch, {

    counterparty: "cin-ontario-clinic-gpo",

    notes: "Fuzzy PSI group negotiation test"

  });

  assert.ok(receipt.receipt_id.startsWith("GPO-PSI-"));

  assert.equal(receipt.receipt_sha256.length, 64);

  assert.equal(receipt.payload.standard, "CIN-COOPERATIVE-GPO-PSI-V1");

  assert.equal(receipt.payload.provenance_paper, "arXiv:2608.17770");

  assert.equal(receipt.payload.matched_code, "CPT 70551");

  assert.equal(receipt.payload.non_disclosed_elements_count, COOPERATIVE_GPO_CATALOG.length - 1);



  // 6. Verify valid receipt

  const check = await verifyCooperativeGpoReceipt(receipt);

  assert.equal(check.valid, true);

  assert.equal(check.receipt_id, receipt.receipt_id);

  assert.equal(check.digest, receipt.receipt_sha256);

  assert.equal(check.matched_code, "CPT 70551");



  // 7. Tamper detection: modifying payload fails verification

  const tampered = JSON.parse(JSON.stringify(receipt));

  tampered.payload.cooperative_rate_usd = 1; // Fraudulent rate alteration

  const tamperedCheck = await verifyCooperativeGpoReceipt(tampered);

  assert.equal(tamperedCheck.valid, false);

  assert.ok(tamperedCheck.reason.includes("mismatch"));



  // 8. Fail-closed on missing or malformed receipt

  assert.equal((await verifyCooperativeGpoReceipt(null)).valid, false);

  assert.equal((await verifyCooperativeGpoReceipt({})).valid, false);

  assert.equal((await verifyCooperativeGpoReceipt({ payload: {}, receipt_sha256: "abc" })).valid, false);

});



test("Who Am I: enforces Steward Gate against premature token/money promises and emits Graph Coordination DAG traces", () => {

  const profile = computeCinProfile(

    {

      "q-horizon": -1.0,

      "q-wealth": -0.6,

      "q-governance": -1.2,

      "q-fairness": -1.0,

      "q-work-energy": 0.7

    },

    "organizing local peer tools"

  );



  const scenarios = buildQuestsForProfile(profile, { city: "Ottawa", country: "Canada" });

  for (const sc of scenarios) {

    assert.ok(sc.graphTopologyLabel && sc.graphTopologyLabel.includes("DAG"), "Every scenario must specify an agentic DAG topology");

    assert.equal(/\$\d/.test(sc.narrativePrompt), false, "Scenario prompts must not promise arbitrary dollar savings");

    assert.equal(/Contribution Token/i.test(sc.narrativePrompt), false, "Scenario prompts must not claim unapproved Contribution Tokens");

  }



  for (const lens of WORLD_STANDING_LENSES) {

    assert.equal(/\$\d/.test(lens.yourConnectedFuture), false, "Comparison lenses must not promise arbitrary dollar payouts");

    assert.equal(/85%/.test(lens.yourConnectedFuture), false, "Comparison lenses must not claim unapproved 85% royalty splits");

  }



  const simTrace = verifyQuestProofOfWork(

    scenarios[0],

    "Coordinating with local peers in Ottawa to organize shared tools and research."

  );

  assert.ok(simTrace.receiptId.startsWith("SIM-"));

  assert.ok(simTrace.graphCoordinationTrace);

  assert.ok(Array.isArray(simTrace.graphCoordinationTrace.activeNodes));

  assert.ok(simTrace.graphCoordinationTrace.activeNodes.length >= 3);

});





test("Who Am I: canon agentic graph coordination topologies, W3C PROV-DM, and IEEE 7012 boundaries", () => {

  // 1. All 5 canonical topologies must be present and well-formed

  assert.equal(AGENTIC_GRAPH_TOPOLOGIES.length, 5);

  const ids = AGENTIC_GRAPH_TOPOLOGIES.map((t) => t.id);

  assert.deepEqual(ids.sort(), ["agentprune", "dylan", "g-designer", "gptswarm", "macnet"]);



  for (const top of AGENTIC_GRAPH_TOPOLOGIES) {

    assert.ok(top.id);

    assert.ok(top.name);

    assert.ok(top.paperCitation);

    assert.ok(top.formalConcept);

    assert.ok(top.typicalTokenSavingsPct >= 35 && top.typicalTokenSavingsPct <= 75);

    assert.ok(top.activeNodesDefault.length >= 3);

  }



  // Exact citation verification for peer-reviewed DAG coordination foundations

  const pruneTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === 'agentprune');

  assert.ok(pruneTop.paperCitation.includes('arXiv:2410.02506'));

  const gptSwarmTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === 'gptswarm');

  assert.ok(gptSwarmTop.paperCitation.includes('arXiv:2305.15334'));

  const gDesignerTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === 'g-designer');

  assert.ok(gDesignerTop.paperCitation.includes('arXiv:2410.11796'));

  const dylanTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === 'dylan');

  assert.ok(dylanTop.paperCitation.includes('arXiv:2310.02170'));

  const macNetTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === 'macnet');

  assert.ok(macNetTop.paperCitation.includes('arXiv:2406.07155'));



  // 2. Simulation computes valid DAG flows and PROV-DM entity records

  const sim = simulateAgenticGraphCoordination("Audited medical billing and shared findings locally", "g-designer");

  assert.equal(sim.topologyId, "g-designer");

  assert.ok(sim.activeGraphFlow.includes("→"));

  assert.ok(sim.tokenEfficiencySavingsPct >= 40);

  assert.equal(sim.w3cProvDm.standard, "W3C PROV-DM (Moreau & Missier, 2013)");

  assert.equal(sim.w3cProvDm.actedOnBehalfOf, "device-owner");

  assert.equal(sim.privacyBoundaryStandard, "IEEE Std 7012-2025 Tier 0 (Local Only Zero Egress)");



  // 3. Fallback on invalid topology fails safe to default

  const fallback = simulateAgenticGraphCoordination("test task", "UNKNOWN_TOPOLOGY");

  assert.equal(fallback.topologyId, "g-designer");



  // 4. Quests bind to canonical graph topologies

  const profile = computeCinProfile({ "q-horizon": -1.0, "q-wealth": -0.5 }, "local test");

  const quests = buildQuestsForProfile(profile, { city: "Montreal", country: "Canada" });

  assert.equal(quests[0].topologyId, "g-designer");

  assert.equal(quests[1].topologyId, "gptswarm");

  assert.equal(quests[2].topologyId, "dylan");

  assert.equal(quests[3].topologyId, "agentprune");



  // 5. Proof verification produces complete DAG trace with W3C PROV-DM and IEEE 7012

  const receipt = verifyQuestProofOfWork(quests[0], "Verified duplicate clinic codes in Montreal.");

  assert.ok(receipt.graphCoordinationTrace);

  assert.equal(receipt.graphCoordinationTrace.topologyId, "g-designer");

  assert.ok(receipt.graphCoordinationTrace.paperCitation.includes("Chen et al."));

  assert.equal(receipt.graphCoordinationTrace.w3cProvDm.standard, "W3C PROV-DM (Moreau & Missier, 2013)");

  assert.equal(receipt.graphCoordinationTrace.privacyBoundaryStandard, "IEEE Std 7012-2025 Tier 0 (Local Only Zero Egress)");

});



test("Who Am I: generates and verifies cryptographic research and cooperative partner collaboration specifications", async () => {
  // 1. Invariants of RESEARCH_AND_COOPERATIVE_PARTNERSHIPS
  assert.equal(RESEARCH_AND_COOPERATIVE_PARTNERSHIPS.length, 5, "Must define exactly 5 canonical partner tracks");
  const trackIds = RESEARCH_AND_COOPERATIVE_PARTNERSHIPS.map((t) => t.id);
  assert.deepEqual(trackIds, [
    "multi-agent-dag-research",
    "independent-clinic-cooperative",
    "community-credit-union",
    "data-cooperative-union",
    "limited-equity-housing-trust"
  ]);

  for (const track of RESEARCH_AND_COOPERATIVE_PARTNERSHIPS) {
    assert.ok(track.id);
    assert.ok(track.name);
    assert.ok(track.targetAudience);
    assert.ok(track.focus);
    assert.ok(track.causalDerivation);
    assert.ok(track.causalDerivation.includes("->"));
    assert.ok(track.primaryStandards.length >= 2);
    assert.ok(track.primaryCitations.length >= 2);
    assert.ok(track.supportedTopologies.length >= 3);
    for (const topId of track.supportedTopologies) {
      assert.ok(
        AGENTIC_GRAPH_TOPOLOGIES.some((top) => top.id === topId),
        `Supported topology ${topId} must exist in AGENTIC_GRAPH_TOPOLOGIES`
      );
    }
  }

  // 2. Generate valid collaboration spec for Multi-Agent DAG Research track
  const dagSpec = await generatePartnerCollaborationSpec({
    partnerTypeId: "multi-agent-dag-research",
    organizationName: "Open Multi-Agent Systems Laboratory",
    contactRole: "Principal Investigator",
    preferredTopologyId: "agentprune",
    privacyTierId: "LOCAL_ONLY_ZERO_EGRESS",
    jurisdiction: "W3C / IEEE P2P",
    notes: "Evaluating dynamic edge sparsification against chat swarm baseline."
  });

  assert.ok(dagSpec.spec_id.startsWith("CIN-PARTNER-MULTI_AGENT_DAG_RESEARCH-"));
  assert.equal(dagSpec.spec_sha256.length, 64, "SHA-256 digest must be 64-hex string");
  assert.equal(dagSpec.payload.standard, "CIN-PARTNER-FEDERATION-SPEC-V1");
  assert.equal(dagSpec.payload.organization_name, "Open Multi-Agent Systems Laboratory");
  assert.equal(dagSpec.payload.coordination_topology.id, "agentprune");
  assert.ok(dagSpec.payload.coordination_topology.typical_token_savings_pct >= 40);
  assert.equal(dagSpec.payload.privacy_boundary.tier_id, "LOCAL_ONLY_ZERO_EGRESS");
  assert.equal(dagSpec.payload.w3c_prov_dm.standard, "W3C PROV-DM (Moreau & Missier, 2013)");
  assert.equal(dagSpec.payload.w3c_prov_dm.actedOnBehalfOf, "collective-intelligence-network");

  // 3. Verify valid specification
  const checkDag = await verifyPartnerCollaborationSpec(dagSpec);
  assert.equal(checkDag.valid, true);
  assert.equal(checkDag.spec_id, dagSpec.spec_id);
  assert.equal(checkDag.partner_track_id, "multi-agent-dag-research");
  assert.equal(checkDag.topology_id, "agentprune");
  assert.equal(checkDag.digest, dagSpec.spec_sha256);

  // 4. Generate specification for Independent Clinic Cooperative track
  const clinicSpec = await generatePartnerCollaborationSpec({
    partnerTypeId: "independent-clinic-cooperative",
    organizationName: "Great Lakes Regional Health Alliance",
    contactRole: "Clinical Operations Director",
    preferredTopologyId: "g-designer",
    privacyTierId: "PURPOSE_BOUND_CONSENT",
    jurisdiction: "Ontario / Medicare Reference",
    notes: "Private set intersection group purchasing and billing audits."
  });

  assert.ok(clinicSpec.spec_id.startsWith("CIN-PARTNER-INDEPENDENT_CLINIC_COOPERATIVE-"));
  assert.equal(clinicSpec.payload.coordination_topology.id, "g-designer");
  assert.equal(clinicSpec.payload.privacy_boundary.tier_id, "PURPOSE_BOUND_CONSENT");
  const checkClinic = await verifyPartnerCollaborationSpec(clinicSpec);
  assert.equal(checkClinic.valid, true);
  assert.equal(checkClinic.partner_track_id, "independent-clinic-cooperative");

  // 5. Fail-closed on invalid parameters
  await assert.rejects(
    async () => {
      await generatePartnerCollaborationSpec({ partnerTypeId: "NON_EXISTENT_TRACK", organizationName: "Test Org" });
    },
    { message: /Invalid partner track id/ }
  );

  await assert.rejects(
    async () => {
      await generatePartnerCollaborationSpec({ partnerTypeId: "community-credit-union", organizationName: "X" });
    },
    { message: /organizationName must be at least 2 characters long/ }
  );

  await assert.rejects(
    async () => {
      await generatePartnerCollaborationSpec({
        partnerTypeId: "data-cooperative-union",
        organizationName: "Creator Union",
        preferredTopologyId: "INVALID_TOPOLOGY"
      });
    },
    { message: /Invalid topology id/ }
  );

  await assert.rejects(
    async () => {
      await generatePartnerCollaborationSpec({
        partnerTypeId: "limited-equity-housing-trust",
        organizationName: "Community Land Trust",
        privacyTierId: "UNKNOWN_TIER"
      });
    },
    { message: /Invalid privacy tier id/ }
  );

  // 6. Tamper detection: modifying any payload field invalidates the cryptographic verification
  const tamperedSpec = JSON.parse(JSON.stringify(dagSpec));
  tamperedSpec.payload.organization_name = "Adversarial Mutated Lab";
  const tamperedCheck = await verifyPartnerCollaborationSpec(tamperedSpec);
  assert.equal(tamperedCheck.valid, false);
  assert.ok(tamperedCheck.reason.includes("mismatch"));

  // 7. Malformed objects fail closed
  assert.equal((await verifyPartnerCollaborationSpec(null)).valid, false);
  assert.equal((await verifyPartnerCollaborationSpec({})).valid, false);
  assert.equal((await verifyPartnerCollaborationSpec({ payload: {}, spec_sha256: "abc" })).valid, false);

  // 8. Steward Gate compliance: zero tokens, MMCT, or speculative dollar promises
  const specJsonStr = JSON.stringify(dagSpec);
  assert.equal(/Contribution Token/i.test(specJsonStr), false);
  assert.equal(/MMCT/i.test(specJsonStr), false);
  assert.equal(/\+\$\d/.test(specJsonStr), false);
});

test("Who Am I: comparative trajectory personas, visual SVG diagram structure, and Steward Gate invariants", async () => {

  // 1. Invariants: must define household, clinic, and coop personas

  assert.ok(Array.isArray(COMPARATOR_PERSONAS), "COMPARATOR_PERSONAS must be an array");

  assert.equal(COMPARATOR_PERSONAS.length, 3, "Must have exactly 3 canonical comparator personas");



  const expectedIds = ["household", "clinic", "coop"];

  for (const p of COMPARATOR_PERSONAS) {

    assert.ok(expectedIds.includes(p.id), `Unexpected persona id: ${p.id}`);

    assert.ok(p.label.length > 0);

    assert.ok(p.subtitle.length > 0);



    // Centralized Platform attributes

    assert.ok(p.centralized.title.includes("Today"));

    assert.equal(p.centralized.nodes.length, 3, "Centralized must have 3 stages");

    assert.equal(p.centralized.metrics.length, 3, "Centralized must have 3 metrics");

    assert.ok(p.centralized.verdict.length > 0);



    // Decentralized Agent Graph attributes

    assert.ok(p.decentralized.title.includes("Decentralized"));

    assert.equal(p.decentralized.nodes.length, 4, "Decentralized must have 4 stages (OCap, QUIC, DAG, PROV)");

    assert.equal(p.decentralized.metrics.length, 3, "Decentralized must have 3 metrics");

    assert.ok(p.decentralized.verdict.length > 0);



    // Strict Steward Gate Check on content: zero unapproved tokens, zero speculative dollar numbers

    const serialized = JSON.stringify(p);

    assert.equal(/\$[0-9]+,[0-9]+|\+[0-9]+%\s*royalt/i.test(serialized), false, "Must not contain speculative dollar promises");

    assert.equal(/\bMMCT\b|\bContribution Tokens?\b/i.test(serialized), false, "Must not contain MMCT tokens");

    assert.equal(/\bSomatic Witness\b|\bPre-ADC\b/i.test(serialized), false, "Must not contain ungrounded sci-fi lore");

  }



  // 2. Verified scientific foundations in node specifications

  const household = COMPARATOR_PERSONAS.find((p) => p.id === "household");

  assert.ok(household.decentralized.nodes[0].detail.includes("Dennis & Van Horn (1966)"));

  assert.ok(household.decentralized.nodes[1].detail.includes("RFC 9000"));

  assert.ok(household.decentralized.nodes[2].detail.includes("DyLAN"));



  const clinic = COMPARATOR_PERSONAS.find((p) => p.id === "clinic");

  assert.ok(clinic.decentralized.nodes[0].detail.includes("CMS NCCI"));

  assert.ok(clinic.decentralized.nodes[1].detail.includes("Freedman et al. (2004)"));



  const coop = COMPARATOR_PERSONAS.find((p) => p.id === "coop");

  assert.ok(coop.decentralized.nodes[2].detail.includes("Necula (1997)"));

});
