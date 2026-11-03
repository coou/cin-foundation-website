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
  synthesizeProceduralQuestionFallback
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

  const quests = buildQuestsForProfile(profile);
  assert.equal(quests.length, 3);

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
