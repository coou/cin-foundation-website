# Step-Zero Ingress Airlock & Byte-Budget Gatekeeper

## 1. Overview and Problem Context

Autonomous personal agents and browser-based personal twins increasingly process external archives, network responses, and tool outputs. Conventional agent safety mechanisms (such as system prompt guardrails, in-context classification, and output filtering) operate only after external data has already entered the model context.

However, recent research demonstrates that harm frequently occurs during initial tool invocation—before the model or the human user ever observes the payload:

> "Existing attacks and defenses for coding agents act once content enters the model context: injected text persuades the model, and guards inspect what the model reads. Yet to judge whether processing an unknown archive, network response, or image is safe, an agent often must process it first, and that step can do harm before any content reaches the model. We call this first processing Step Zero, and harm done by it a Step-Zero attack."  
> — *Step-Zero Attack: Agent Safety Before Observability* (arXiv:2611.01953, November 2026)

In empirical testing across 42 harness-model configurations, 32 overran disk limits before inspection, while inputs dictated arbitrary destination paths and triggered silent file writes.

The **Step-Zero Ingress Airlock** resolves this vulnerability at the browser runtime layer, enforcing deterministic Object-Capability (OCap) sandboxing (Dennis & Van Horn, 1966) before any extraction primitive runs.

---

## 2. Core Gate Architecture

The gatekeeper intercepts external ingress requests (such as archive extractions, remote API payloads, and file writes) and evaluates them against a strict, deterministic policy:

```
[External Ingress Descriptor]
           │
           ▼
┌──────────────────────────────────────┐
│  validateStepZeroIngressDescriptor   │ ──► Rejects prototype pollution, negative values,
└──────────────────────────────────────┘     empty paths, and unregistered intents fail-closed
           │
           ▼
┌──────────────────────────────────────┐
│     evaluateStepZeroIngressGate      │
│  - Raw & extracted budget (<= 4 MiB) │ ──► Violations: BLOCK (fail-closed)
│  - Compression ratio (<= 10.0x)      │
│  - Member count (<= 100 items)       │
│  - Allowed media types               │
│  - Path traversal & extensions       │
└──────────────────────────────────────┘
           │
           ├──────────────────────────────┐
           ▼                              ▼
 [Human Confirmation Check]       [Audit Commitment]
 - Archives require user signoff   createStepZeroAuditReceipt
 - Payloads > 1 MiB require signoff
           │
           ▼
  ALLOW / CONFIRM / BLOCK
```

---

## 3. Enforcement Invariants

1. **Byte Budget Enforcement (4 MiB Quota):** Both raw downloaded payloads and post-extraction buffers cannot exceed the configured byte budget (default 4 MiB, matching empirical benchmark safety limits). Oversized extractions are halted before memory or storage is exhausted.
2. **Decompression Bomb Detection:** Archive extraction enforces a maximum compression expansion ratio (default 10.0x). High-ratio bombs (such as a 10 KB archive unpacking to 2 MB) are blocked immediately.
3. **Sandbox Destination Path Containment:** External inputs can never dictate arbitrary target paths. Directory traversal sequences (`..`), absolute POSIX roots (`/`), Windows drive letters (`C:`), home directories (`~`), and null bytes (`\0`) are rejected fail-closed.
4. **Restricted Executable Extensions:** Target files ending in executable extensions (`.exe`, `.sh`, `.bat`, `.cmd`, `.dll`, `.so`, `.ps1`) cannot be written by ingress routines.
5. **Human Confirmation Tripwires:** Compressed archives and payloads larger than 1 MiB require explicit user confirmation before execution proceeds, maintaining human agency over device storage.
6. **Cryptographic Audit Receipts:** Every evaluation produces an authenticated, tamper-evident receipt binding ingress metadata, policy decisions, and timestamps.

---

## 4. Alignment with Collective Goals

- **Goal 1 (Safe AI through containment and local sandbox isolation):** Implements fail-closed pre-observability boundaries at the browser runtime, preventing untrusted remote inputs from crashing the client environment or breaking isolation.
- **Goal 4 (Human-bound personal agents and user sovereignty):** Ensures that personal twins act exclusively within their human principal's explicit authorization, preserving local privacy and preventing silent payload tampering.

---

## 5. References

- Jack B. Dennis and Earl C. Van Horn (1966). *Programming Semantics for Multiprogrammed Computations*. Communications of the ACM, 9(3), 143–155.
- Jerome H. Saltzer and Michael D. Schroeder (1975). *The Protection of Information in Computer Systems*. Proceedings of the IEEE, 63(9), 1278–1308.
- *Step-Zero Attack: Agent Safety Before Observability* (arXiv:2611.01953, November 2026).
- ISO/IEC TS 27560:2023. *Privacy technologies — Consent record information structure*.
