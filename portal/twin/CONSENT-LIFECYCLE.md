# Client-Side Consent Revocation Manager & ISO/IEC TS 27560:2023 Lifecycle Auditor

## Why this exists

Modern data protection frameworks (such as the European Union General Data Protection Regulation and the Data Governance Act) mandate that individuals possess unambiguous, affirmative rights to grant, inspect, and revoke consent for data processing without penalty or friction. However, legacy cloud applications typically store consent state inside centralized, opaque provider databases where revocation is either asynchronous, unverifiable, or silently ignored by third-party downstream sub-processors.

As demonstrated by research on machine-readable consent structures (Pandit, Lindquist, and Krog, arXiv:2405.04528), implementing standardized consent records and exchangeable consent receipts under **ISO/IEC TS 27560:2023** (*Privacy technologies — Consent record information structure*) bridges this transparency gap. By maintaining consent lifecycle state entirely on the individual's local device, the personal twin ensures that data disclosures are strictly bound by active capability grants, and that any withdrawal immediately issues a verifiable, tamper-evident revocation receipt.

The consent revocation manager and lifecycle auditor provide client-side enforcement across the entire consent journey:
1. **Affirmative Revocation with Cryptographic Proof:** When a person revokes access for an external assistant or service, the twin immediately removes the authorization from the local grant ledger, appends an event to the local audit trail, and generates an ISO/IEC TS 27560 compatible consent revocation receipt bound to a deterministic commitment hash.
2. **Fail-Closed Access Gating:** Any subsequent query from the revoked service is evaluated against both active grants and revocation event logs, immediately rejecting access with an explicit revocation verdict rather than generic fallback.
3. **Structured Verification:** The twin provides offline client-side verification (`verifyConsentRevocationReceipt`) allowing users and independent auditors to authenticate revocation receipts, confirm matching subject and recipient boundaries, verify timestamps, and detect unauthorized payload tampering.
4. **Lifecycle Auditing:** The twin aggregates active, expired, and revoked grants across all interacting services, producing plain-language compliance summaries without remote server dependencies.

---

## Outcomes

### Outcome 1 [want]: Verifiable consent withdrawal without server dependency
Individuals can unilaterally revoke data access for any external assistant or service directly in their browser sandbox, immediately receiving an immutable, machine-readable ISO/IEC TS 27560 revocation receipt that proves exactly what scope was withdrawn, by whom, and when.
*Example:* A user shares temporary calendar availability with an external scheduling assistant. Once scheduling completes, the user clicks Revoke. The twin purges the grant, logs the event, and issues a structured revocation receipt with a 14-hex commitment hash that can be stored in the user's local records or presented to auditors.

### Outcome 2 [avoid]: Zombie grants and silent downstream data continuation
Without affirmative client-side revocation tracking, external services might assume expired or withdrawn permissions remain active, continuing background data queries without notice.
*Example:* A health monitoring app continues polling a user's local dietary facts after the user stopped using the service. The twin's access evaluator intercepts the query, detects the recorded revocation event, and blocks transmission fail-closed with status `revoked`.

### Outcome 3 [want]: Transparent lifecycle auditing across all interacting agents
Users maintain continuous visibility over all granted, expired, and revoked permissions across every external service through deterministic on-device summaries.
*Example:* A small clinic owner audits their twin's active data connections and instantly verifies that out of five total historical connections, three are active, one has expired naturally, and one was revoked following a policy change, with all records verified locally.

---

## How this fits

- **Builds on:** Extends the twin's Object-Capability (OCap) architecture, client-side access request evaluator (`evaluateAccessRequest`), and foundational ISO/IEC TS 27560 grant receipt generator (`createConsentReceipt`).
- **Differs from or challenges:** Challenges reliance on remote server-side consent databases where revocation cannot be independently verified by the individual. In the twin, the user's browser device remains the sole authoritative source of truth for all data disclosure permissions.
- **Duplicates:** None. Does not duplicate natural language dialogue sanitization or form field minimization; it specifically governs structured capability grant lifecycles and cryptographic-style revocation accounting under international standards.
- **Feeds:** Feeds Studio 1 and Studio 4 in the twin workbench interface (`portal/twin/index.html`), client-side access gates, and upcoming multi-party audit protocols.
- **Open tension:** Interoperability with external cloud services that lack native support for ISO/IEC TS 27560 JSON-LD receipt structures: while the twin issues and authenticates standard receipts locally, external endpoints must provide receipt-accepting interfaces to automate bilateral confirmation.

---

## Status and limits

- **Tested:** Tested across 291 automated unit tests in `portal/test/twin-core.test.js`, covering receipt generation, commitment hash verification, adversarial payload tampering detection (modified recipients, altered scopes, forged hashes), temporal validation (rejecting future timestamps and anomalous orderings), and access request evaluation on revoked services. All tests run deterministically in under 250ms.
- **Not done:** Does not sign receipts with asymmetric public-key cryptography (such as Ed25519 or ECDSA); uses deterministic 53-bit context commitment hashing (`computeContextFingerprint`) suitable for client-side browser performance without external cryptographic library dependencies. Asymmetric signing remains an area for future WebCrypto integration.
