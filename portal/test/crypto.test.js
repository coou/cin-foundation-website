import test from "node:test";
import assert from "node:assert/strict";

import {
  computeWebCryptoSha256,
  generateIEEE7012TermsReceipt,
  verifyIEEE7012Receipt,
  generateCooperativeGpoReceipt,
  verifyCooperativeGpoReceipt,
  generateExportableSanctuaryArchive,
  verifyExportableSanctuaryArchive,
  isAllowedInferenceEndpoint,
  maskApiKey,
  validateInferenceConfig,
  saveInferenceConfig,
  loadInferenceConfig,
  DEFAULT_INFERENCE_CONFIG,
  verifyQuestProofOfWorkAsync,
  verifySkillBehavioralIntegrity,
  generateSkillIntegrityReceiptAsync,
  verifySkillIntegrityReceiptAsync
} from "../assets/who-am-i-engine.js";

test("WebCrypto: computeWebCryptoSha256 generates deterministic 64-character hex digests", async () => {
  const hash1 = await computeWebCryptoSha256("hello sanctuary");
  const hash2 = await computeWebCryptoSha256("hello sanctuary");
  const hash3 = await computeWebCryptoSha256("hello sanctuary 2");

  assert.equal(typeof hash1, "string");
  assert.equal(hash1.length, 64);
  assert.match(hash1, /^[0-9a-f]{64}$/);
  assert.equal(hash1, hash2, "Identical input must produce identical digest");
  assert.notEqual(hash1, hash3, "Different input must produce different digest");

  // Empty string handling
  const emptyHash = await computeWebCryptoSha256("");
  assert.equal(emptyHash.length, 64);

  // Unicode character handling
  const unicodeHash = await computeWebCryptoSha256("Collective Intelligence Network · 2026 · 人工智能");
  assert.equal(unicodeHash.length, 64);
});

test("WebCrypto: IEEE 7012 privacy terms receipts authenticate and detect tampering fail-closed", async () => {
  const mockProfile = {
    topBusiness: { name: "Personal Health & Billing Advocate" },
    archetypeWeights: { "smb-clinic-owner": 40, "caregiver-steward": 30 },
    scaleContinuum: { "q-horizon": -1.2, "q-wealth": -0.8 }
  };

  const receipt = await generateIEEE7012TermsReceipt(mockProfile, "LOCAL_ONLY_ZERO_EGRESS", {
    jurisdiction: "IEEE-7012-UNIVERSAL"
  });

  assert.ok(receipt.receipt_id.startsWith("IEEE7012-"));
  assert.equal(receipt.receipt_sha256.length, 64);
  assert.equal(receipt.payload.standard, "IEEE Std 7012-2025");

  // Authentic receipt verification
  const checkPass = await verifyIEEE7012Receipt(receipt);
  assert.equal(checkPass.valid, true);
  assert.equal(checkPass.standard, "IEEE Std 7012-2025");

  // Tamper detection: modifying terms must fail closed
  const tampered = JSON.parse(JSON.stringify(receipt));
  tampered.payload.egress_allowed = true; // Malicious privacy escalation
  const checkFail = await verifyIEEE7012Receipt(tampered);
  assert.equal(checkFail.valid, false);
  assert.ok(checkFail.reason.includes("mismatch"));

  // Malformed input fails closed
  assert.equal((await verifyIEEE7012Receipt(null)).valid, false);
  assert.equal((await verifyIEEE7012Receipt({})).valid, false);
});

test("WebCrypto: Cooperative GPO receipts authenticate and detect price or quantity tampering", async () => {
  const sampleMatch = {
    category: "Prescription Medications & Chronic Care",
    nationalMedianPriceUsd: 140,
    cooperativeBulkPriceUsd: 22,
    sourceStandard: "CMS NADAC Benchmark",
    cooperativeEntity: "Independent Pharmacy Purchasing Cooperative"
  };

  const receipt = await generateCooperativeGpoReceipt(
    "Asthma Inhaler Albuterol 90mcg",
    165,
    sampleMatch
  );

  assert.ok(receipt.receipt_id.startsWith("GPO-PSI-"));
  assert.equal(receipt.receipt_sha256.length, 64);

  // Authentic verification
  const validResult = await verifyCooperativeGpoReceipt(receipt);
  assert.equal(validResult.valid, true);

  // Price tampering detected
  const tampered = JSON.parse(JSON.stringify(receipt));
  tampered.payload.cooperative_rate_usd = 5;
  const tamperedResult = await verifyCooperativeGpoReceipt(tampered);
  assert.equal(tamperedResult.valid, false);
  assert.ok(tamperedResult.reason.includes("mismatch"));
});

test("WebCrypto: Cryptographic Sanctuary Archives authenticate full state and detect manipulation", async () => {
  const sanctuaryData = {
    userContext: { location: "Toronto, Ontario, Canada", hardware_has_webgpu: true },
    answers: { "q-horizon": -1.0, "q-wealth": -0.5 },
    calibratedProfile: {
      topBusiness: { name: "Community Tool Pool" },
      matchedBusinesses: [{ name: "Community Tool Pool" }]
    },
    ieee7012Receipts: [{ id: "IEEE-TEST-01" }],
    cooperativeGpoReceipts: [{ id: "GPO-TEST-01" }],
    calendarEntries: [{ id: "c1", title: "Focus" }],
    contactsEntries: [],
    messagesEntries: [],
    tasksEntries: []
  };

  const archive = await generateExportableSanctuaryArchive(sanctuaryData);
  assert.ok(archive.archive_id.startsWith("SANCTUARY-ARCHIVE-"));
  assert.equal(archive.standard, "CIN-SANCTUARY-ARCHIVE-V1");
  assert.equal(archive.archive_sha256.length, 64);

  // Authentic verification
  const verified = await verifyExportableSanctuaryArchive(archive);
  assert.equal(verified.valid, true);
  assert.equal(verified.digest, archive.archive_sha256);

  // Tamper detection: modifying answers must fail closed
  const tampered = JSON.parse(JSON.stringify(archive));
  tampered.payload.answers["q-horizon"] = 1.2;
  const tamperedCheck = await verifyExportableSanctuaryArchive(tampered);
  assert.equal(tamperedCheck.valid, false);
  assert.ok(tamperedCheck.reason.includes("mismatch"));
});

test("Client Security: In-browser inference credential isolation and SSRF defense", () => {
  // 1. SSRF prevention & strict loopback validation
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://169.254.169.254/latest/meta-data"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://metadata.google.internal/computeMetadata/v1"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://0.0.0.0/test"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "javascript:alert(1)"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://user:pass@127.0.0.1:11434"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://127.0.0.1:11434/api/chat"), true);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://localhost:11434/api/chat"), true);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://evil-proxy.com/api"), false);
  assert.equal(isAllowedInferenceEndpoint("lmstudio", "http://attacker.site:1234/v1"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://192.168.1.1:11434"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://10.0.0.1:11434"), false);
  assert.equal(isAllowedInferenceEndpoint("ollama", "http://172.16.0.1:11434"), false);
  assert.equal(isAllowedInferenceEndpoint("gemini", "https://generativelanguage.googleapis.com/v1beta"), true);
  assert.equal(isAllowedInferenceEndpoint("gemini", "http://generativelanguage.googleapis.com/v1beta"), false);
  assert.equal(isAllowedInferenceEndpoint("gemini", "https://evil-proxy.com/api"), false);

  // 2. Key masking
  assert.equal(maskApiKey(""), "");
  assert.equal(maskApiKey(null), "");
  assert.equal(maskApiKey("short"), "••••••••");
  assert.equal(maskApiKey("AIzaSyB1234567890CXYZ"), "AIza...CXYZ");

  // 3. Credential isolation with session storage fallback
  const mockLocalStorage = {
    _store: {},
    getItem(k) { return this._store[k] || null; },
    setItem(k, v) { this._store[k] = String(v); }
  };
  const mockSessionStorage = {
    _store: {},
    getItem(k) { return this._store[k] || null; },
    setItem(k, v) { this._store[k] = String(v); }
  };

  const validConfig = validateInferenceConfig({
    provider: "openrouter",
    apiKey: "sk-or-v1-abcdef1234567890",
    model: "meta-llama/llama-3.3-70b-instruct:free"
  });

  saveInferenceConfig(validConfig, mockLocalStorage, mockSessionStorage);

  // localStorage must NOT contain plaintext apiKey
  const localParsed = JSON.parse(mockLocalStorage.getItem("cin-inference-config-v1"));
  assert.equal(localParsed.apiKey, "");
  assert.equal(localParsed.provider, "openrouter");

  // sessionStorage holds the key isolated to active browsing tab
  const sessionParsed = JSON.parse(mockSessionStorage.getItem("cin-inference-session-keys-v1"));
  assert.equal(sessionParsed.openrouter, "sk-or-v1-abcdef1234567890");

  // loadInferenceConfig reconstitutes key for active tab
  const loaded = loadInferenceConfig(mockLocalStorage, mockSessionStorage);
  assert.equal(loaded.apiKey, "sk-or-v1-abcdef1234567890");
  assert.equal(loaded.provider, "openrouter");
});

test("WebCrypto: Quest proof-of-work receipt computation and verification", async () => {
  const quest = {
    id: "quest-crypto-01",
    title: "Verify Client-Side Sanctuary Encryption",
    difficulty: "High",
    category: "Security & Cryptographic Verification"
  };
  const proof = "Audited WebCrypto SHA-256 digests and validated credential isolation boundaries.";

  const receipt = await verifyQuestProofOfWorkAsync(quest, proof, null, "agentprune");
  assert.ok(receipt);
  assert.ok(receipt.receiptId.startsWith("SIM-"));
  assert.equal(receipt.proofSha256Hex.length, 64);
  assert.equal(receipt.envelopeType, "WEBCRYPTO_SHA256_RECEIPT_V4");
  assert.equal(receipt.graphCoordinationTrace.topologyId, "agentprune");
  assert.equal(receipt.graphCoordinationTrace.w3cProvDm.standard, "W3C PROV-DM (Moreau & Missier, 2013)");
});


test("WebCrypto: Behavioral Integrity Verification receipts authenticate with SHA-256 and detect tampering", async () => {
  const report = verifySkillBehavioralIntegrity({
    id: "audit-skill",
    name: "Audit Skill",
    declaredPermissions: ["storage:read"],
    handlerSource: "function run() { return 1; }"
  });
  const receipt = await generateSkillIntegrityReceiptAsync(report);
  assert.equal(receipt.verified, true);
  assert.equal(receipt.sha256Digest.length, 64);
  assert.equal(receipt.standard, "W3C PROV-DM (Moreau & Missier, 2013)");
  assert.equal(receipt.entityType, "cin:SkillIntegrityReceipt");

  const check1 = await verifySkillIntegrityReceiptAsync(receipt);
  assert.equal(check1.verified, true);

  // Tampered receipt digest detection
  const tampered = { ...receipt, sha256Digest: "0".repeat(64) };
  const check2 = await verifySkillIntegrityReceiptAsync(tampered);
  assert.equal(check2.verified, false);
  assert.equal(check2.reason, "TAMPERED_RECEIPT_DIGEST");

  // Tampered payload field detection
  const tamperedPayload = JSON.parse(receipt.canonicalPayload);
  tamperedPayload.verdict = "TAMPERED_VERDICT";
  const tamperedReceipt2 = { ...receipt, canonicalPayload: JSON.stringify(tamperedPayload) };
  const check3 = await verifySkillIntegrityReceiptAsync(tamperedReceipt2);
  assert.equal(check3.verified, false);
  assert.equal(check3.reason, "PAYLOAD_FIELD_MISMATCH");
});
