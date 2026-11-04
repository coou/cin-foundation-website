# Client-Side Outbound PrivacyChecker & Contextual Integrity Interceptor

## Why this exists

Large Language Model (LLM) agents operating on behalf of individuals or small businesses increasingly execute multi-turn workflows through external tools, Model Context Protocol (MCP) integrations, and Agent-to-Agent (A2A) peer networks. While models can identify sensitive information and articulate privacy principles abstractly in isolated prompts, empirical research demonstrates a severe "judgment–action gap" (Wang et al., *Privacy in Action: Towards Realistic Privacy Mitigation and Evaluation for LLM-Powered Agents*, arXiv:2509.17488, EMNLP 2025): without deterministic outbound mediation, leading models inadvertently leak private user facts (such as credentials, financial account numbers, or confidential health records) in over 33%–36% of live multi-agent execution turns.

Rooted in Helen Nissenbaum's Contextual Integrity framework (`Nissenbaum, 2004`), **PrivacyChecker** acts as an inference-time interceptor in the personal twin's local execution environment. Before any message, tool call argument, or A2A payload is transmitted across the network, the interceptor analyzes the transmission context—evaluating sender role, recipient identity, transmission channel, purpose binding, and payload sensitivity. Empirical evaluation shows this contextual mitigation drops privacy leakage by more than 75% (down to 7.30%–8.32%) while preserving task utility and user helpfulness.

The client-side outbound PrivacyChecker provides:
1. **Contextual Integrity Verification:** Checks that every outbound data attribute adheres to authorized information flow norms governing the recipient's role and declared purpose.
2. **Fail-Closed Attribute Gating:** Detects sensitive attributes (including bearer tokens, payment card sequences, national identifiers, and private credentials) and evaluates deterministic `ALLOW`, `REVISE`, or `BLOCK` verdicts before wire dispatch.
3. **Verifiable Audit Receipts:** Issues immutable `PrivacyCheckerReceipt` records bound to deterministic 53-bit context fingerprints (`computeContextFingerprint`), giving users and external auditors tamper-evident receipts of mediated transmissions.
4. **Plain-Language Summaries:** Translates gating decisions into clear, jargon-free explanations so individuals immediately understand why a disclosure was permitted, redacted, or blocked.

---

## Outcomes

### Outcome 1 [want]: Contextual Integrity verification at outbound tool and peer boundaries
Every outbound communication dispatched by a local twin or personal agent is evaluated against contextual norms before transmission.
*Example:* A personal assistant preparing to call an external weather lookup tool accidentally includes the user's unmasked home street address in the query parameters. PrivacyChecker intercepts the payload, flags the address as unnecessary for a general regional forecast, and returns verdict `REVISE` with an automated suggestion to minimize the location to a city or postal district.

### Outcome 2 [avoid]: Judgment-action gap leaking sensitive credentials or PII in tool arguments
Autonomous agents must not emit raw authorization tokens, financial credentials, or private diagnostic facts into unencrypted logs or third-party webhooks.
*Example:* An agent summarizing a dispute with an insurer generates an outgoing message to a public customer service forum containing an unredacted policy claim number and diagnostic code. The interceptor catches the restricted pattern, issues a `BLOCK` verdict, and logs the prevention event without leaking user data.

### Outcome 3 [want]: Tamper-evident privacy inspection receipts
Users maintain an immutable on-device audit trail verifying that outbound transmissions were screened and authorized.
*Example:* A small clinic twin coordinates referrals with an affiliated medical laboratory via P2P Agent-to-Agent messaging. For each authorized referral envelope, PrivacyChecker produces a cryptographically bound `PrivacyCheckerReceipt` linking recipient, purpose, data sensitivity level, and verdict timestamp for HIPAA compliance auditing.

---

## How this fits

- **Builds on:** Builds upon `portal/assets/twin-core.js` capability grant tracking, access request evaluation (`evaluateAccessRequest`), and deterministic context hashing (`computeContextFingerprint`). Grounded in Helen Nissenbaum's Contextual Integrity theory and empirical findings from Wang et al. (arXiv:2509.17488).
- **Differs from or challenges:** Challenges unverified agent prompt instructions that trust the language model to self-censor its own outbound tool calls; enforces deterministic client-side code execution at the socket/API dispatch boundary.
- **Duplicates:** None. Complements incoming capability gating by focusing strictly on outbound communications, payload attribute leakage, and contextual transmission norms.
- **Feeds:** Feeds Studio 1, Studio 2, and Studio 4 in the twin workbench interface (`portal/twin/index.html`), P2P QUIC messaging, and future multi-agent mediation layers.
- **Open tension:** Balancing automated redaction (`REVISE`) suggestions against domain-specific specialized formats (such as technical error payloads or authorized encrypted tokens).

---

## Status and limits

- **Tested:** Tested across 15+ dedicated unit tests in `portal/test/twin-core.test.js`, validating schema normalization, prototype pollution prevention, benign message passing, credential/PII blocking, active grant checking, receipt generation and verification, tampering detection, and plain-language summary generation.
- **Not done:** Does not perform semantic NLP embedding classification; utilizes deterministic regular expression pattern matching and declared attribute classifications suitable for low-overhead client-side browser execution without heavy transformer weights.
