// Unit tests for in-browser WebGPU runtime adapter with deterministic fallback.
import test from 'node:test';
import assert from 'node:assert/strict';

import {
  MAX_ADAPTER_MEMORY_BYTES,
  MAX_INPUT_TEXT_LENGTH,
  MAX_CANDIDATE_ITEMS,
  ADAPTER_STATUS,
  EXECUTION_ENGINES,
  extractNormalizedTokens,
  computeTokenOverlapScore,
  validateCandidateItem,
  MemoryLimitExceededError,
  TwinWebGPUAdapter,
  summarizeAdapterExecution
} from '../assets/twin-webgpu-adapter.js';

test('constants are deeply frozen and match technical specification', () => {
  assert.equal(MAX_ADAPTER_MEMORY_BYTES, 536870912, 'Memory bound must be strictly 512 MB');
  assert.equal(MAX_INPUT_TEXT_LENGTH, 16384, 'Query length must be capped at 16k chars');
  assert.equal(MAX_CANDIDATE_ITEMS, 256, 'Candidates limit must be 256');
  assert.ok(Object.isFrozen(ADAPTER_STATUS));
  assert.ok(Object.isFrozen(EXECUTION_ENGINES));
  assert.equal(ADAPTER_STATUS.WEBGPU_ACTIVE, 'webgpu_active');
  assert.equal(ADAPTER_STATUS.FALLBACK_ACTIVE, 'fallback_active');
  assert.equal(ADAPTER_STATUS.CONTEXT_LOST, 'context_lost');
});

test('extractNormalizedTokens extracts and cleans alphanumeric tokens', () => {
  assert.deepEqual(extractNormalizedTokens(''), []);
  assert.deepEqual(extractNormalizedTokens(null), []);
  assert.deepEqual(extractNormalizedTokens(123), []);
  assert.deepEqual(extractNormalizedTokens('a b c'), [], 'Tokens under length 2 should be skipped');
  assert.deepEqual(
    extractNormalizedTokens('Severe Penicillin Allergy! Avoid all beta-lactams.'),
    ['severe', 'penicillin', 'allergy', 'avoid', 'all', 'beta-lactams']
  );
  assert.deepEqual(
    extractNormalizedTokens('Renew passport before 2026-11-01.'),
    ['renew', 'passport', 'before', '2026-11-01']
  );
});

test('computeTokenOverlapScore evaluates deterministic symmetric token similarity within [0, 1]', () => {
  assert.equal(computeTokenOverlapScore([], ['test']), 0.0);
  assert.equal(computeTokenOverlapScore(['test'], []), 0.0);
  assert.equal(computeTokenOverlapScore(null, ['test']), 0.0);
  assert.equal(computeTokenOverlapScore(['apple', 'banana'], ['orange', 'grape']), 0.0);

  // Identical token sets yield 1.0
  const scoreIdentical = computeTokenOverlapScore(['penicillin', 'allergy'], ['penicillin', 'allergy']);
  assert.equal(scoreIdentical, 1.0);

  // Partial overlap
  const scorePartial = computeTokenOverlapScore(['penicillin', 'allergy'], ['severe', 'penicillin', 'allergy', 'reaction']);
  assert.ok(scorePartial > 0.5 && scorePartial < 1.0, `Score should be proportional: ${scorePartial}`);

  // Symmetric score: score(A, B) == score(B, A)
  const scoreAB = computeTokenOverlapScore(['a', 'b'], ['b', 'c', 'd']);
  const scoreBA = computeTokenOverlapScore(['b', 'c', 'd'], ['a', 'b']);
  assert.equal(scoreAB, scoreBA, 'Score must be strictly symmetric');

  // Duplicate tokens in query do not inflate Dice score
  const scoreDupe = computeTokenOverlapScore(['emergency', 'emergency', 'emergency'], ['emergency', 'room']);
  const scoreSingle = computeTokenOverlapScore(['emergency'], ['emergency', 'room']);
  assert.equal(scoreDupe, scoreSingle, 'Repeated query tokens must not inflate score');
});

test('validateCandidateItem enforces schema and blocks prototype pollution fail-closed', () => {
  const validItem = { id: 'fact-1', text: 'Severe peanut allergy', category: 'medical', critical: true };
  const resValid = validateCandidateItem(validItem, 0);
  assert.ok(resValid.ok);
  assert.equal(resValid.value.id, 'fact-1');
  assert.equal(resValid.value.critical, true);
  assert.ok(Object.isFrozen(resValid.value));

  // Handles statement and title aliases from twin facts and obligations
  const factAlias = validateCandidateItem({ statement: 'No shared financial credentials' }, 1);
  assert.ok(factAlias.ok);
  assert.equal(factAlias.value.text, 'No shared financial credentials');

  const questAlias = validateCandidateItem({ title: 'Verify privacy report' }, 2);
  assert.ok(questAlias.ok);
  assert.equal(questAlias.value.text, 'Verify privacy report');

  // Rejects invalid types
  assert.equal(validateCandidateItem(null, 0).ok, false);
  assert.equal(validateCandidateItem('string-only', 0).ok, false);
  assert.equal(validateCandidateItem({}, 0).ok, false, 'Missing text should fail');
  assert.equal(validateCandidateItem({ text: '   ' }, 0).ok, false, 'Whitespace-only text must fail');

  // Rejects unknown property keys
  assert.equal(validateCandidateItem({ text: 'safe', unknown_prop: 123 }, 0).ok, false);
  assert.equal(validateCandidateItem({ text: 'safe', injected_nested: { bad: true } }, 0).ok, false);

  // Rejects string booleans for critical
  assert.equal(validateCandidateItem({ text: 'safe', critical: 'false' }, 0).ok, false);
  assert.equal(validateCandidateItem({ text: 'safe', critical: 'true' }, 0).ok, false);

  // Rejects oversized text
  const longText = 'x'.repeat(MAX_INPUT_TEXT_LENGTH + 1);
  assert.equal(validateCandidateItem({ text: longText }, 0).ok, false);

  // Rejects prototype pollution
  const polluted = JSON.parse('{"text": "safe", "__proto__": {"admin": true}}');
  assert.equal(validateCandidateItem(polluted, 0).ok, false);
});

test('TwinWebGPUAdapter enforces fail-closed memory boundary (512 MB)', () => {
  const adapter = new TwinWebGPUAdapter({ maxMemoryBytes: 1048576 }); // 1 MB limit for test
  assert.equal(adapter.allocatedBytes, 0);

  // Normal allocation
  adapter.allocateBuffer(500000);
  assert.equal(adapter.allocatedBytes, 500000);

  // Exceeding allocation throws MemoryLimitExceededError
  assert.throws(
    () => adapter.allocateBuffer(600000),
    (err) => err instanceof MemoryLimitExceededError && err.name === 'MemoryLimitExceededError'
  );

  // State remains intact after rejection
  assert.equal(adapter.allocatedBytes, 500000);

  // Safe release
  adapter.releaseBuffer(200000);
  assert.equal(adapter.allocatedBytes, 300000);

  adapter.resetMemory();
  assert.equal(adapter.allocatedBytes, 0);

  // Invalid sizes rejected
  assert.throws(() => adapter.allocateBuffer(-10));
  assert.throws(() => adapter.allocateBuffer(NaN));
  assert.throws(() => adapter.allocateBuffer('100'));
});

test('TwinWebGPUAdapter rankSimilarities rejects workloads exceeding memory cap fail-closed', async () => {
  // Configured with tiny memory limit (2 KB)
  const adapter = new TwinWebGPUAdapter({ maxMemoryBytes: 2048 });
  await adapter.init();

  // Create workload requiring more than 2 KB buffer
  const largeCandidates = [
    { text: 'A'.repeat(800) },
    { text: 'B'.repeat(800) }
  ];

  await assert.rejects(
    async () => adapter.rankSimilarities('test query', largeCandidates),
    (err) => err instanceof MemoryLimitExceededError
  );

  // Verify memory was not leaked after rejection
  assert.equal(adapter.allocatedBytes, 0);
});

test('TwinWebGPUAdapter initializes with fallback when WebGPU is absent', async () => {
  const adapter = new TwinWebGPUAdapter();
  const status = await adapter.init();
  assert.equal(status.status, ADAPTER_STATUS.FALLBACK_ACTIVE);
  assert.equal(status.has_device, false);
  assert.equal(status.context_lost, false);
});

test('TwinWebGPUAdapter executes deterministic fallback similarity ranking', async () => {
  const adapter = new TwinWebGPUAdapter({ forceFallback: true });
  await adapter.init();

  const candidates = [
    { id: 'item-1', text: 'Meeting with municipal water board on Tuesday' },
    { id: 'item-2', text: 'Severe allergic reaction to penicillin and amoxicillin', critical: true },
    { id: 'item-3', text: 'Review annual household energy tax filing before due date' },
    { id: 'item-4', text: 'Penicillin prescription guidelines and dosage notes' }
  ];

  const result = await adapter.rankSimilarities('penicillin allergy emergency', candidates);

  assert.equal(result.engine, EXECUTION_ENGINES.DETERMINISTIC_FALLBACK);
  assert.equal(result.candidate_count, 4);
  assert.ok(Array.isArray(result.rankings));
  assert.equal(result.rankings.length, 4);

  // The critical penicillin allergy entry should rank #1
  assert.equal(result.rankings[0].id, 'item-2');
  assert.ok(result.rankings[0].score > result.rankings[1].score);
  assert.equal(result.rankings[0].rank, 1);

  // Results are deeply frozen
  assert.ok(Object.isFrozen(result));
  assert.ok(Object.isFrozen(result.rankings));
  assert.ok(Object.isFrozen(result.rankings[0]));
});

test('TwinWebGPUAdapter validates inputs and rejects malformed calls fail-closed', async () => {
  const adapter = new TwinWebGPUAdapter();
  await adapter.init();

  await assert.rejects(
    async () => adapter.rankSimilarities(123, []),
    /Query text must be a string/
  );

  await assert.rejects(
    async () => adapter.rankSimilarities('', []),
    /Query text cannot be empty/
  );

  await assert.rejects(
    async () => adapter.rankSimilarities('   ', []),
    /Query text cannot be empty/
  );

  await assert.rejects(
    async () => adapter.rankSimilarities('x'.repeat(MAX_INPUT_TEXT_LENGTH + 1), []),
    /Query text exceeds maximum allowed length/
  );

  await assert.rejects(
    async () => adapter.rankSimilarities('valid query', 'not-an-array'),
    /Candidate items must be an array/
  );

  await assert.rejects(
    async () => adapter.rankSimilarities('valid query', [], { unknown_opt: true }),
    /Unknown ranking option/
  );

  const tooMany = Array.from({ length: MAX_CANDIDATE_ITEMS + 1 }, (_, i) => ({ text: `Item ${i}` }));
  await assert.rejects(
    async () => adapter.rankSimilarities('valid query', tooMany),
    /Candidate items count exceeds maximum allowed limit/
  );
});

test('TwinWebGPUAdapter operates with mock WebGPU device and executes pipeline', async () => {
  const mockGpuDevice = {
    createShaderModule({ code }) {
      assert.ok(code.includes('@compute'));
      return { label: 'mock-shader' };
    },
    createComputePipeline() {
      return { label: 'mock-pipeline' };
    },
    lost: new Promise(() => {}) // Unresolved promise for active device
  };

  const adapter = new TwinWebGPUAdapter({ gpuDevice: mockGpuDevice });
  const status = await adapter.init();
  assert.equal(status.status, ADAPTER_STATUS.WEBGPU_ACTIVE);
  assert.equal(status.has_device, true);

  const candidates = [
    { id: 'doc-1', text: 'Local private storage on device' },
    { id: 'doc-2', text: 'Central cloud server telemetry' }
  ];

  const result = await adapter.rankSimilarities('private on device', candidates);
  assert.equal(result.engine, EXECUTION_ENGINES.WEBGPU);
  assert.equal(result.rankings[0].id, 'doc-1');
  assert.equal(adapter.metrics.webgpuInferences, 1);
});

test('TwinWebGPUAdapter recovers seamlessly when WebGPU context is lost or throws', async () => {
  let triggerLoss;
  const lostPromise = new Promise((resolve) => {
    triggerLoss = resolve;
  });

  const throwingGpuDevice = {
    createShaderModule() {
      throw new Error('GPU device context lost: VK_ERROR_DEVICE_LOST');
    },
    lost: lostPromise
  };

  const adapter = new TwinWebGPUAdapter({ gpuDevice: throwingGpuDevice });
  await adapter.init();
  assert.equal(adapter.status, ADAPTER_STATUS.WEBGPU_ACTIVE);

  const candidates = [
    { id: 'c-1', text: 'First candidate item' },
    { id: 'c-2', text: 'Second candidate item' }
  ];

  // When WebGPU throws mid-inference, it automatically transitions to deterministic fallback
  const result = await adapter.rankSimilarities('candidate item', candidates);
  assert.equal(result.engine, EXECUTION_ENGINES.DETERMINISTIC_FALLBACK);
  assert.equal(adapter.status, ADAPTER_STATUS.CONTEXT_LOST);
  assert.equal(adapter.contextLost, true);
  assert.equal(adapter.metrics.fallbackInferences, 1);
  assert.equal(adapter.metrics.contextLossEvents, 1);

  // Subsequent calls immediately use deterministic fallback while context is lost
  const nextResult = await adapter.rankSimilarities('second item', candidates);
  assert.equal(nextResult.engine, EXECUTION_ENGINES.DETERMINISTIC_FALLBACK);
  assert.equal(adapter.metrics.fallbackInferences, 2);

  // Triggering device loss event handler
  triggerLoss({ reason: 'destroyed' });
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(adapter.status, ADAPTER_STATUS.CONTEXT_LOST);

  // Recovering context restores to uninitialized / clean fallback state
  adapter.customGpuDevice = null;
  const recoveredStatus = await adapter.recoverContext();
  assert.equal(recoveredStatus.status, ADAPTER_STATUS.FALLBACK_ACTIVE);
  assert.equal(recoveredStatus.context_lost, false);
});

test('summarizeAdapterExecution produces clean plain public descriptions', () => {
  const fallbackResult = {
    engine: EXECUTION_ENGINES.DETERMINISTIC_FALLBACK,
    rankings: [
      { id: '1', text: 'Passport renewal due in thirty days', score: 0.85 }
    ]
  };
  const summaryFallback = summarizeAdapterExecution(fallbackResult);
  assert.ok(summaryFallback.includes('deterministic text matching'));
  assert.ok(summaryFallback.includes('Passport renewal due'));
  assert.ok(!summaryFallback.includes('F1'));
  assert.ok(!summaryFallback.includes('tier'));
  assert.ok(!summaryFallback.includes('steward'));

  const gpuResult = {
    engine: EXECUTION_ENGINES.WEBGPU,
    rankings: [
      { id: '2', text: 'Local private encryption key storage', score: 0.92 }
    ]
  };
  const summaryGPU = summarizeAdapterExecution(gpuResult);
  assert.ok(summaryGPU.includes('WebGPU'));
  assert.ok(summaryGPU.includes('Local private encryption'));
  assert.ok(!summaryGPU.includes('CIN'));
  assert.ok(!summaryGPU.includes('ticket'));

  assert.equal(summarizeAdapterExecution(null), 'No execution result available.');
});
test('TwinWebGPUAdapter untried adversarial inputs: null bytes in query strings, 300+ items cap, and prototype keys are safely rejected/tokenized fail-closed', async () => {
  const adapter = new TwinWebGPUAdapter({ forceFallback: true });
  await adapter.init();

  // 1. Null bytes in query string: safely sanitized/tokenized without error or escape
  const nullByteQuery = 'penicillin\0allergy\0\u0000emergency';
  const candidates = [
    { id: 'c1', text: 'penicillin allergy emergency protocol', critical: true },
    { id: 'c2', text: 'unrelated topic notes' }
  ];
  const nullResult = await adapter.rankSimilarities(nullByteQuery, candidates);
  assert.equal(nullResult.rankings[0].id, 'c1');
  assert.ok(nullResult.rankings[0].score > 0);

  // 2. 300+ candidate items: rejected fail-closed with cap error (cap is 256)
  const excessiveCandidates = Array.from({ length: 320 }, (_, i) => ({ id: `cand-${i}`, text: `Candidate item statement number ${i}` }));
  await assert.rejects(
    async () => adapter.rankSimilarities('penicillin', excessiveCandidates),
    /Candidate items count exceeds maximum allowed limit of 256/
  );

  // 3. Prototype pollution keys in options or candidates rejected fail-closed
  const pollutedItem = JSON.parse('{"id": "bad", "text": "safe text", "__proto__": {"polluted": true}}');
  await assert.rejects(
    async () => adapter.rankSimilarities('test', [pollutedItem]),
    /contains forbidden property keys/
  );

  const pollutedOptions = JSON.parse('{"__proto__": {"injected": true}}');
  await assert.rejects(
    async () => adapter.rankSimilarities('test', candidates, pollutedOptions),
    /Options contain forbidden prototype keys/
  );
});


test('TwinWebGPUAdapter enforces fail-closed boundary validation for options.threshold per LS-a25669', async () => {
  const adapter = new TwinWebGPUAdapter({ forceFallback: true });
  await adapter.init();

  const candidates = [
    { id: 'c1', text: 'penicillin allergy emergency protocol', critical: true },
    { id: 'c2', text: 'unrelated dental appointment notes' }
  ];

  // 1. Rejects NaN
  await assert.rejects(
    async () => adapter.rankSimilarities('penicillin', candidates, { threshold: NaN }),
    /Option threshold must be a valid number between 0.0 and 1.0/
  );

  // 2. Rejects non-numeric strings
  await assert.rejects(
    async () => adapter.rankSimilarities('penicillin', candidates, { threshold: 'high' }),
    /Option threshold must be a valid number between 0.0 and 1.0/
  );

  // 3. Rejects booleans
  await assert.rejects(
    async () => adapter.rankSimilarities('penicillin', candidates, { threshold: true }),
    /Option threshold must be a valid number between 0.0 and 1.0/
  );

  // 4. Rejects negative values (< 0.0)
  await assert.rejects(
    async () => adapter.rankSimilarities('penicillin', candidates, { threshold: -0.1 }),
    /Option threshold must be a valid number between 0.0 and 1.0/
  );

  // 5. Rejects out-of-range values (> 1.0)
  await assert.rejects(
    async () => adapter.rankSimilarities('penicillin', candidates, { threshold: 1.05 }),
    /Option threshold must be a valid number between 0.0 and 1.0/
  );

  // 6. Valid threshold filters out candidates below score floor
  const resultHigh = await adapter.rankSimilarities('penicillin', candidates, { threshold: 0.8 });
  assert.equal(resultHigh.rankings.length, 0, 'No candidate should match at >= 0.8');

  const resultModerate = await adapter.rankSimilarities('penicillin', candidates, { threshold: 0.1 });
  assert.equal(resultModerate.rankings.length, 1, 'Only c1 should match at >= 0.1');
  assert.equal(resultModerate.rankings[0].id, 'c1');
});
