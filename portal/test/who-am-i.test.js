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
  callLiveInferenceModel,
  generateExportableSanctuaryArchive,
  verifyExportableSanctuaryArchive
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


test("Who Am I: live multi-provider inference routing and WebGPU client-side execution", async () => {
  // 1. None provider returns null fail-closed
  assert.equal(await callLiveInferenceModel({ provider: "none" }, "voice-interpret", {}), null);
  assert.equal(await callLiveInferenceModel(null, "voice-interpret", {}), null);

  // 2. Ollama provider dispatch with mock fetch
  const mockOllamaFetch = async (url, opts) => {
    assert.ok(url.includes("11434"));
    const body = JSON.parse(opts.body);
    assert.equal(body.model, "llama3.2");
    assert.equal(body.format, "json");
    return {
      ok: true,
      json: async () => ({
        message: {
          content: JSON.stringify({
            scaleValue: -0.8,
            guidanceWhisper: "Listening to your rhythm.",
            nextQuestion: {
              prompt: "How does your local circle share tools?",
              domain: "material_work",
              leftLabel: "Shared",
              rightLabel: "Solo",
              leftExtremeLabel: "Full commons",
              inBetweenLabel: "Balanced",
              rightExtremeLabel: "Full private"
            }
          })
        }
      })
    };
  };

  const ollamaResult = await callLiveInferenceModel(
    { provider: "ollama", model: "llama3.2" },
    "voice-interpret",
    {
      questionPrompt: "Do you prefer community or solo?",
      leftLabel: "Community",
      rightLabel: "Solo",
      utterance: "We definitely share what we have with neighbors"
    },
    mockOllamaFetch
  );
  assert.ok(ollamaResult);
  assert.equal(ollamaResult.scaleValue, -0.8);
  assert.equal(ollamaResult.nextQuestion.domain, "material_work");

  // 3. WebGPU in-browser engine hook execution
  const webGpuMockEngine = async (sysPrompt, userPrompt, opts) => {
    assert.ok(sysPrompt.includes("Who Am I"));
    assert.ok(userPrompt.includes("Quest Proof"));
    assert.equal(opts.taskType, "verify-pow");
    return {
      auditorVerdict: "Real local clinic audit verified.",
      extractedHeuristic: "Duplicate CPT codes identified and disputed.",
      nextProtectiveStep: "Share anonymized rate with neighborhood circle."
    };
  };

  const webGpuResult = await callLiveInferenceModel(
    {
      provider: "webgpu",
      webGpuEngine: webGpuMockEngine
    },
    "verify-pow",
    {
      stereotypeLabel: "Caregiver Steward",
      questTitle: "Medical Bill Audit",
      questCategory: "Healthcare",
      proofText: "Disputed duplicate CPT 80053 charge with hospital billing."
    }
  );
  assert.ok(webGpuResult);
  assert.equal(webGpuResult.auditorVerdict, "Real local clinic audit verified.");
  assert.ok(webGpuResult.nextProtectiveStep.includes("neighborhood circle"));

  // 4. Missing API keys on commercial cloud providers fail closed to null
  assert.equal(
    await callLiveInferenceModel({ provider: "gemini", apiKey: "" }, "voice-interpret", {}, mockOllamaFetch),
    null
  );
  assert.equal(
    await callLiveInferenceModel({ provider: "openai", apiKey: "" }, "voice-interpret", {}, mockOllamaFetch),
    null
  );
  assert.equal(
    await callLiveInferenceModel({ provider: "openrouter", apiKey: "" }, "voice-interpret", {}, mockOllamaFetch),
    null
  );
});

test("Who Am I: exportable cryptographic sanctuary archive generation, tamper detection, and verification", async () => {
  const mockSanctuaryState = {
    userContext: {
      city: "Montreal",
      country: "Canada",
      timeZone: "America/Montreal",
      hasWebGpu: true,
      jurisdiction: "IEEE-7012-UNIVERSAL"
    },
    answers: {
      "q-horizon": -1.0,
      "q-wealth": -0.8,
      "q-governance": -1.2
    },
    calibratedProfile: {
      topBusiness: { name: "Personal Health & Billing Advocate" },
      scaleContinuum: { "q-horizon": -1.0, "q-wealth": -0.8 },
      matchedBusinesses: [{ name: "Personal Health & Billing Advocate" }, { name: "Community Tool Pool" }]
    },
    ieee7012Receipts: [{ id: "IEEE-01" }],
    cooperativeGpoReceipts: [{ id: "GPO-01" }],
    calendarEntries: [{ id: "c1", title: "Morning review" }],
    contactsEntries: [{ id: "p1", name: "Care Circle" }],
    messagesEntries: [{ id: "m1", text: "Coordination preview" }],
    tasksEntries: [{ id: "t1", title: "Audit bill" }]
  };

  // 1. Generate valid exportable sanctuary archive
  const archive = await generateExportableSanctuaryArchive(mockSanctuaryState, {
    jurisdiction: "IEEE-7012-UNIVERSAL",
    notes: "Production archive test"
  });

  assert.ok(archive.archive_id.startsWith("SANCTUARY-ARCHIVE-"));
  assert.equal(archive.standard, "CIN-SANCTUARY-ARCHIVE-V1");
  assert.equal(archive.archive_sha256.length, 64);
  assert.equal(archive.payload.user_context.location, "Montreal, Canada");
  assert.equal(archive.payload.user_context.hardware_has_webgpu, true);
  assert.equal(archive.payload.profile.archetype, "Personal Health & Billing Advocate");
  assert.equal(archive.payload.receipts.ieee_7012_count, 1);
  assert.equal(archive.payload.receipts.cooperative_gpo_count, 1);
  assert.equal(archive.payload.microapps_state.calendar_count, 1);

  // 2. Verify authentic archive
  const verification = await verifyExportableSanctuaryArchive(archive);
  assert.equal(verification.valid, true);
  assert.equal(verification.archive_id, archive.archive_id);
  assert.equal(verification.digest, archive.archive_sha256);
  assert.equal(verification.summary.archetype, "Personal Health & Billing Advocate");
  assert.equal(verification.summary.answeredQuestions, 3);
  assert.equal(verification.summary.totalReceipts, 2);

  // 3. Tamper detection: modifying answers payload invalidates archive
  const tamperedArchive = JSON.parse(JSON.stringify(archive));
  tamperedArchive.payload.answers["q-horizon"] = 1.5; // Malicious score manipulation
  const tamperedResult = await verifyExportableSanctuaryArchive(tamperedArchive);
  assert.equal(tamperedResult.valid, false);
  assert.ok(tamperedResult.reason.includes("mismatch"));

  // 4. Structural validation failures fail closed
  assert.equal((await verifyExportableSanctuaryArchive(null)).valid, false);
  assert.equal((await verifyExportableSanctuaryArchive({})).valid, false);
  assert.equal((await verifyExportableSanctuaryArchive({ archive_sha256: "short", payload: {} })).valid, false);
  assert.equal(
    (await verifyExportableSanctuaryArchive({
      archive_sha256: archive.archive_sha256,
      payload: { standard: "INVALID-STANDARD" }
    })).valid,
    false
  );
});
