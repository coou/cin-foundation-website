# Host-Grounded Actuation Verifier & Evidence Loop (`VerifyLoop`)

## Why this exists

Modern autonomous AI agents frequently perform long-horizon actions across software interfaces—such as updating local profiles, scheduling tasks, caching keys, or dispatching peer messages. However, models deployed without host-grounded runtime verification often produce hallucinated completion claims (such as reporting "Task successfully completed!" or "Payment dispatched" when the underlying mutation was silently dropped, rejected by the environment, or corrupted).

As established by Ying et al. (*Coati: Host-Grounded Execution for Installable Mobile GUI Agents*, arXiv:2611.02644; Signal S-20261103-3416), reliable client-side agent execution requires **host-grounded execution**: the AI model proposes an intended action and expected state outcome, but runtime evidence recorded directly by the host environment (such as DOM state transitions, local storage deltas, network acknowledgment status codes, or runtime observer logs) determines whether the actuation actually succeeded.

The Host-Grounded Actuation Verifier (`VerifyLoop`) implements this deterministic safeguard for the personal twin:
1. **Actuation Claim Validation:** Before or alongside action dispatch, the agent must register a structured actuation claim specifying the target resource, action type, claimed outcome, and expected state digest.
2. **Independent Host Evidence Recording:** The host environment captures objective telemetry (observed state digest, execution status code, observation timestamp) and binds it with a deterministic host fingerprint.
3. **Fail-Closed Evidence Verification:** The verifier inspects the claim and host evidence against temporal consistency, status code boundaries, and state digest equality. If evidence is missing, delayed beyond the freshness window, reporting an execution error, or exhibiting a state discrepancy, the action is marked ungrounded or mismatched.
4. **Tamper-Evident Evidence Receipts:** Upon verification, the system issues an immutable evidence receipt bound by a 14-character hexadecimal commitment hash, enabling auditability across multi-step agent trajectories.
5. **Plain-Language Telemetry:** Clear, human-readable explanations inform users whether actions were verified by objective host evidence or blocked due to runtime discrepancies.

---

## Outcomes

### Outcome 1 [want]: Verified execution grounded in objective host evidence
When an agent twin carries out a critical local mutation (such as storing an encrypted preference or modifying a calendar event), the user receives deterministic assurance that the action truly completed as claimed, backed by matching host state digests and status codes.
*Example:* A local scheduling assistant claims it added a clinic appointment to the on-device calendar. The host-grounded verifier compares the agent's expected state digest with the host DOM observer's recorded state. With matching digests and an HTTP 200 acknowledgment, the verifier certifies the action as grounded and issues a cryptographic evidence receipt.

### Outcome 2 [avoid]: Hallucinated completion and silent failure accumulation
Without host-grounded verification, an agent might report successful completion when a network socket timed out or local storage quota was exceeded, leading to silent state corruption or incomplete workflows.
*Example:* An agent twin attempts to write an updated privacy policy preference to local storage, but the browser quota is exceeded, causing a silent failure. Because the host status code is an error and the observed state digest does not change, the verifier flags the actuation as ungrounded, preventing downstream tasks from proceeding on false assumptions.

### Outcome 3 [want]: Tamper-evident receipts for multi-agent delegation
When personal twins coordinate across peer agents or downstream sub-agents, each actuation step emits a verifiable commitment receipt, allowing upstream coordinators to independently confirm that claimed tasks were genuinely executed before releasing subsequent workflow steps.
*Example:* A personal twin delegates a document formatting task to a helper agent. The helper agent cannot simply return "done"; it must supply a host-grounded evidence receipt that binds the output digest to the host file system observer, ensuring complete accountability.

---

## How this fits

- **Builds on:** Extends the personal twin's runtime safety architecture (`portal/assets/twin-core.js`), building upon deterministic action gating and capability token boundaries.
- **Differs from or challenges:** Challenges unverified model self-reporting where agents declare their own success without host-level proof. In this architecture, the model's claim is merely a proposal; host-recorded evidence is the sole decider of truth.
- **Duplicates:** None. Does not duplicate natural language sanitization or static information flow filters; it specifically verifies post-actuation state transitions against host runtime telemetry.
- **Feeds:** Feeds Studio 1, Studio 2, and the runtime monitoring dashboard in `portal/twin/index.html`, and provides foundational evidence receipts for multi-agent delegation protocols.

---

## Status and limits

- **Tested:** Tested across 10 automated unit tests in `portal/test/twin-core.test.js` (part of the 340-test suite). Tests verify schema validation, prototype pollution defense, state digest discrepancy detection, temporal anomaly rejection, evidence receipt generation, tamper detection, and plain-language summary formatting. All tests run deterministically in under 80ms.
- **Not done:** Automated injection into external browser extensions and native Android accessibility services: the current reference implementation operates inside the client-side Web / DOM and LocalStorage sandboxes. Full OS-level hook integration remains an ongoing platform capability.
