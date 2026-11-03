# Reconsider Memory Retrieval Gate for Personal AI Assistants

Client-side memory gating and boundary enforcement in the user's browser runtime, grounded in the Reconsider framework (Guo et al., arXiv:2610.09470) and Authorization Before Context audience invariants (Liu, arXiv:2608.17148).

---

## Why this exists

Modern personal AI assistants maintain long-term memory across sessions to personalize conversations, recall preferences, and track obligations. However, possessing an accurate memory does not mean an assistant should surface that memory unconditionally. As demonstrated by recent human-computer interaction research (Guo et al., 2026), uncalibrated memory retrieval creates severe interpersonal friction:
1. **Jarring boundary violations:** Surfacing highly vulnerable recollections (past health diagnoses, grief, traumatic breakups, or financial distress) during lighthearted, casual conversations feels intrusive and socially tone-deaf.
2. **Contextual obsolescence:** Stale or superseded historical preferences can override current user intent without explicit confirmation.
3. **Cross-audience memory leakage:** When external software tools, third-party plugins, or multi-party conversation participants enter a session, injecting private personal memories into prompt context exposes private data across security boundaries. Once unauthorized facts enter prompt context, post-hoc filtering often fails because the language model has already observed the sensitive details.

The Reconsider Memory Retrieval Gate resolves this by evaluating every candidate recollection through a deterministic five-check procedure before it ever enters prompt context:
- **Relevance:** Does the recollection meaningfully clarify or resolve the user's current request?
- **Sensitivity:** Does the memory touch high-vulnerability personal domains such as health, grief, relationship distress, or finances?
- **Social boundaries:** Does bringing up the memory align with the conversational tone and comfort expectations of the current social setting?
- **Recency:** Has temporal drift or superseded status rendered the historical fact outdated?
- **Audience:** Do all current session participants and active software tools have explicit authorization to observe this memory?

The gate routes each candidate recollection into one of four deterministic handling modes:
- `use_direct`: The memory is relevant, audience-authorized, and socially appropriate to include directly in prompt context.
- `use_indirect`: Sensitive details are abstracted into high-level conceptual guidance without exposing private specifics.
- `ask_first`: The assistant prompts the user for explicit confirmation before bringing up the sensitive or stale memory.
- `withhold`: The memory is completely suppressed from active working context to prevent boundary violations or audience leaks.

---

## Outcomes

### Outcome 1 [want]: Tactful memory usage that respects conversational comfort
People interact with personal assistants without fearing that private vulnerabilities will be blurted out unexpectedly during casual conversation.
*Example:* A person asks their on-device assistant for lunch recommendations while chatting casually at work. The assistant recalls a sensitive medical record indicating that the user had emergency gallbladder surgery the previous year and must avoid high-fat meals. Instead of jarringly mentioning the emergency surgery, the gate selects `use_indirect`, passing only the high-level dietary constraint ("prefer low-fat and non-greasy options") into the recommendation context.

### Outcome 2 [avoid]: Cross-audience memory leakage to external tools or session participants
Without model-neutral audience boundaries, an assistant that learned a private financial balance or health condition during a private session might recall and include that fact in a prompt while interacting with an external scheduling plugin or guest user.
*Example:* A user activates a third-party restaurant booking plugin to reserve a table. When evaluating candidate memories, the gate observes that the active audience includes the external booking plugin, which is not in the private financial memory's authorized audience list. The gate immediately evaluates `withhold`, blocking the memory from entering context before the language model executes.

### Outcome 3 [want]: Confirmation before acting on stale or superseded historical preferences
People evolve over time; preferences and life situations change. The assistant avoids assuming that past statements remain permanently authoritative without verification.
*Example:* A user asks the assistant to help draft an introductory email for a professional contact. The assistant retrieves a note from 10 months earlier mentioning an old employer. Recognizing that the note exceeds the recency threshold, the gate selects `ask_first`, enabling the assistant to ask: "You previously mentioned working at TechCorp. Does this affiliation still apply?" rather than inserting outdated information automatically.

---

## How this fits

- **Builds on:** Extends the browser runtime twin core (`portal/assets/twin-core.js`), dialogue privacy manager (`portal/twin/DIALOGUE-PRIVACY.md`), and attribute exposure budget auditor (`portal/twin/ATTRIBUTE-EXPOSURE-LEDGER.md`).
- **Differs from or challenges:** Challenges naive semantic-similarity retrieval (vector search) that injects top-k memory matches into prompts based solely on mathematical proximity. The Reconsider gate treats memory search as a relational and security trust boundary, enforcing deterministic sensitivity, social context, and audience checks.
- **Duplicates:** None. Does not duplicate natural language sentiment analysis or database storage; provides client-side pre-generation gating and tamper-evident decision receipts.
- **Feeds:** Feeds browser prompt assembly, conversational companion cards in the twin portal, and local verifiable audit receipts.
- **Open tension:** Balancing conversational fluency against excessive confirmation prompts (`ask_first`). If the gate prompts too frequently for trivial recollections, user experience degrades; if it prompts too rarely, boundary violations occur. The gate addresses this with clear sensitivity domain thresholds and configurable policy weights.

---

## Status and limits

- **Tested:** Tested across 330 automated unit tests in `portal/test/twin-core.test.js`, verifying prototype-pollution immunity, fail-closed parameter validation, audience boundary enforcement (Authorization Before Context invariant), relevance thresholding, social context evaluation, indirect abstraction, stale memory prompting, tamper-evident cryptographic receipt generation, and receipt authentication.
- **Not done:** Does not fine-tune local embedding representations or replace neural re-ranking layers; operates as a deterministic, fail-closed policy gate between local vector/episodic memory retrieval and model prompt generation.
