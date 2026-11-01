# Attribute-Centric Privacy Ledger & Exposure Budget Auditor (RootGuard & ISO/IEC TS 27560:2023)

## Why this exists

Modern conversational AI assistants and autonomous personal twins frequently process multi-turn dialogues containing sensitive personal attributes—such as healthcare billing codes, household schedules, tax identifiers, and location coordinates. Traditional prompt-sanitization and per-turn filter architectures evaluate each query independently, ignoring cumulative information release over time. As demonstrated by recent research on multi-turn agent privacy (RootGuard, arXiv:2605.03188), adversaries or curiosity-driven conversational flows can combine seemingly innocuous fragments across successive turns to reconstruct high-sensitivity user profiles.

Furthermore, international technical standards like **ISO/IEC TS 27560:2023** (*Privacy technologies — Consent record information structure*) mandate that data processing disclosures be bound to machine-readable records with verifiable purposes, data categories, and auditable receipts.

The Attribute-Centric Privacy Ledger and Exposure Budget Auditor bridges this gap by enforcing client-side privacy accounting directly inside the browser's local sandbox:
1. **Attribute Dependency & Sensitivity Tiers:** User attributes are classified into explicit sensitivity tiers (`critical`, `high`, `moderate`, `low`, `public`), each bound to strict frequency limits per session.
2. **Multi-Turn Exposure Budget:** Rather than treating conversational turns in isolation, the twin maintains a persistent on-device exposure ledger that tracks cumulative disclosure risk across interactions. When a query would exhaust the remaining privacy budget, the twin rejects the transaction fail-closed.
3. **Egress Boundary Enforcement:** Critical and high-sensitivity attributes are strictly blocked from external endpoints unless accompanied by explicit out-of-band user authorization.
4. **ISO/IEC TS 27560 Verifiable Receipts:** Approved attribute exposures generate machine-readable, tamper-evident disclosure receipts bound to a deterministic context commitment hash.

---

## Outcomes

### Outcome 1 [want]: Bounded multi-turn attribute disclosure without cumulative leakage
Individuals can engage in complex, multi-turn conversational assistance knowing that the twin tracks and bounds total exposure of sensitive personal facts across the entire session.
*Example:* A patient uses their local twin to audit ambiguous hospital charges. Over four conversational turns, the twin references the relevant medical billing code and facility ZIP code. When an external billing API requests the patient's full medical record number, the twin blocks the disclosure because critical medical identifiers are prohibited from external egress without explicit out-of-band authorization.

### Outcome 2 [avoid]: Silent statistical profile reconstruction across independent turns
Without persistent multi-turn accounting, an external assistant or compromised subagent could repeatedly sample individual non-critical facts (like ZIP code, daily schedule, and household category) across dozens of turns until the user's complete private routine is de-anonymized.
*Example:* A scheduling assistant repeatedly queries a household's calendar availability. After reaching the maximum allowable exposure limit for moderate location attributes, the twin flags the interaction with status `require_consent`, prompting the user for explicit confirmation before disclosing additional details.

### Outcome 3 [want]: Standardized, machine-readable consent and exposure receipts
Users and independent privacy auditors receive tamper-evident disclosure receipts conforming to ISO/IEC TS 27560 metadata specifications.
*Example:* Following a local insurance billing audit, the user inspects their twin's local audit trail and views a structured receipt containing schema version `ISO-IEC-TS-27560-DPV-v1.0`, unique receipt ID, processing purpose `medical_billing_audit`, and a cryptographic commitment hash confirming the exact attributes evaluated.

---

## How this fits

- **Builds on:** Extends the twin's Object-Capability (OCap) architecture, client-side dialogue privacy manager (`portal/twin/DIALOGUE-PRIVACY.md`), and ISO/IEC TS 27560 consent lifecycle auditor (`portal/twin/CONSENT-LIFECYCLE.md`).
- **Differs from or challenges:** Challenges stateless, per-turn prompt filters that evaluate requests in isolation without memory of prior disclosures. In the twin, privacy is formulated as an ongoing attribute exposure budget grounded in the RootGuard framework (arXiv:2605.03188).
- **Duplicates:** None. Does not duplicate natural language regex filtering or form field validation; it provides structured, multi-turn quantitative privacy budgeting and standardized receipt generation.
- **Feeds:** Feeds Card 5B in `portal/twin/index.html`, on-device agent tool mediation, and local compliance telemetry.
- **Open tension:** Calibrating risk weights across highly diverse personal attributes: different households prioritize location, financial, or medical attributes differently. The twin provides configurable risk weights while maintaining conservative, fail-closed defaults.

---

## Status and limits

- **Tested:** Tested across 305 automated unit tests in `portal/test/twin-core.test.js`, verifying attribute schema validation, boundary conditions, prototype pollution defenses, multi-turn ledger accumulation, frequency limit enforcement, external egress blocks on critical attributes, receipt commitment generation, and tamper detection.
- **Not done:** Does not implement differential privacy noise injection over continuous vector embeddings; enforces discrete count and risk-weighted exposure caps. Vector differential privacy remains an area for future on-device model research.
