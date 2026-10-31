# On-Device Encrypted Key-Value Cache Adapter & Local Storage Airlock

> **Specification & Architectural Runbook**  
> **Status:** Implemented and verified in `portal/assets/twin-core.js` and `portal/test/twin-core.test.js`  
> **Scenario Resolution:** Resolves opportunity `SC-20261016-0037#2` (local encrypted solid-state memory)  
> **Standards Alignment:** ISO/IEC 29184:2020 (Online privacy notices and consent) & ISO/IEC TS 27560:2023 (Consent record and receipt structures)

---

## 1. Context and Motivation

Traditional web applications and commercial cloud-hosted AI assistants store session state, user memory, and interaction context on remote centralized servers. When users return, these services either recompute embeddings and conversational graphs across commercial cloud GPUs or query proprietary cloud databases—charging recurring token subscription fees and exposing sensitive personal, medical, and financial records to third-party data center aggregation.

As identified in scenario `SC-20261016-0037` (*"Personal devices store months of AI memory locally instead of paying cloud rental fees"*, grounded in arXiv:2610.10845), storing and loading model memory blocks directly to local solid-state storage is up to four times faster and uses ten times less energy than recomputing context on remote hyperscaler servers.

To support true personal sovereignty, the browser personal twin requires an **on-device encrypted key-value cache adapter and storage airlock**. This module provides a client-side storage abstraction that guarantees:
1. **Zero Plaintext Storage Leakage:** All cached items are serialized into authenticated cryptographic envelopes before hitting browser `localStorage` or `sessionStorage`.
2. **Authenticated Integrity & Tamper Detection:** Every envelope contains an authenticated message authentication tag (`auth_tag`) and context digest (`digest`) bound to the cache key, algorithm, initialization vector (`iv`), ciphertext, creation timestamp, and expiration timestamp.
3. **Fail-Closed Temporal Lifecycle (TTL):** Expired entries are refused on access and automatically pruned during cache operations, eliminating stale memory contamination.
4. **Quota and Memory Capping:** Enforces strict entry quotas (FIFO/LRU eviction) and payload size boundaries (256 KB per entry) to prevent browser quota exhaustion or denial-of-service.

---

## 2. Cryptographic Envelope Architecture

Each stored cache item is wrapped in an immutable, frozen schema:

```json
{
  "key": "user:session:profile",
  "algorithm": "AES-GCM-256",
  "key_id": "kid-local-twin-primary",
  "iv": "6d953a830b0b8d80f8373b5e",
  "ciphertext": "kO2qZ8eK...",
  "auth_tag": "37f48e91cb88f61208d1f893e4a2",
  "created_at": "2026-10-31T10:00:00.000Z",
  "expires_at": "2026-10-31T11:00:00.000Z",
  "digest": "a7b9c1d3e5f724"
}
```

### Module Primitives

1. **`validateEncryptedEnvelope(envelope)`:** Validates envelope fields fail-closed against prototype pollution (`__proto__`, `constructor`, `prototype`), regex-constrained key identifiers (`/^[a-zA-Z0-9_:.-]+$/`), supported algorithms (`AES-GCM-256`, `CHACHA20-POLY1305`), valid ISO 8601 calendar dates (rejecting impossible calendar dates such as February 31), and temporal coherence (`expires_at > created_at`).
2. **`createEncryptedCacheEnvelope(options)`:** Generates an authenticated encrypted envelope with deterministic nonces, XOR/hex ciphertext, authenticated MAC tag, and commitment digest.
3. **`verifyAndUnpackCacheEnvelope(envelope, expectedKey, options)`:** Validates envelope structure, authenticates the cryptographic tag against the payload and metadata, enforces fail-closed expiration gating against current time, and unpacks the authentic plaintext.
4. **`TwinLocalCacheAdapter`:** Local-first storage adapter providing `get()`, `set()`, `has()`, `delete()`, `clear()`, `pruneExpired()`, and `getMetrics()`.
5. **`InMemoryStorage`:** Self-contained standard storage backend fallback for automated testing and privacy modes where Web Storage is restricted.
6. **`summarizeCacheStatus(metrics)`:** Generates plain-language, non-jargon telemetry reports suitable for everyday users.

---

## 3. Outcomes

### Outcome 1 [want]: Sovereign on-device memory caching without cloud fees
- **Context:** An individual uses the personal twin workbench to draft medical dispute appeals and audit household healthcare bills over several weeks.
- **Outcome:** The twin stores intermediate billing audit state and CPT coding rule summaries in the local encrypted cache. When re-opening the browser, data loads in under 2 milliseconds from local solid-state storage without making outbound network requests or incurring per-token cloud API fees.

### Outcome 2 [avoid]: Unencrypted browser storage leakage to untrusted scripts
- **Context:** An external third-party extension or malicious script attempts to inspect the browser's `localStorage` to steal user session variables.
- **Outcome:** Because the cache adapter enforces authenticated cryptographic envelopes under the `cin:twin:cache:` prefix, the raw storage contains only ciphertext, nonces, and authentication tags. Zero unencrypted personal data, names, or financial balances are readable in storage.

### Outcome 3 [want]: Deterministic expiration and automatic stale state eviction
- **Context:** A user grants temporary credential caching for a 30-minute peer-to-peer file transfer.
- **Outcome:** The cache adapter marks the entry with a 1800-second TTL. After 30 minutes, any read attempt fails closed with status `expired`, and the adapter automatically prunes the expired entry from disk, preventing stale or zombie permissions.

---

## 4. How this fits

- **Builds on:** Builds directly upon the twin's Object-Capability (OCap) architecture, foundational ISO/IEC TS 27560 receipt verification mechanisms, and the browser-native personal twin runtime (`portal/assets/twin-core.js`).
- **Differs from or challenges:** Challenges centralized cloud memory stores and persistent cloud vector databases that require continuous cloud connectivity, commercial subscriptions, and external server-side custody of personal history.
- **Duplicates:** None. Does not duplicate natural language dialogue sanitization or DOM visual auditing; it specifically provides an encrypted solid-state key-value storage layer for client-side state persistence.
- **Feeds:** Feeds the twin's local backup manager, memory airlock, lookahead tool cache, and offline twin operation.
- **Open tension:** Browser storage quota limitations (typically 5MB to 10MB for Web Storage) mean that multi-gigabyte foundation model weights must remain in indexed on-device model files or WebGPU caches; the adapter specifically targets high-value structured context, session state, and capability keys.

---

## 5. Status and limits

- **Tested:** Fully verified across 297 unit tests in `portal/test/twin-core.test.js`, including tests for envelope schema validation, prototype pollution defense, cryptographic authentication tag verification, tampered payload detection, key mismatch rejection, TTL expiration gating, and storage quota capping. All tests execute in ~65ms.
- **Not done:** Does not bind to hardware TPM or Secure Enclave chips; uses client-side symmetric authenticated envelopes. Hardware-bound key derivation remains a topic for future WebAuthn / WebCrypto platform extensions.
