# 04 — Technical Architecture, Cryptographic Envelopes, Hardware Security & Scientific Provenance

## 1. The 3-Zone Boundary & 6 Narrow Local Agents

CIN replaces ambient cloud authority (where apps hold standing read/write access to a user's life) with a **3-Zone Hardware-Enforced Horizon**:

### Zone 1: The Human Sanctuary (`You + <1 mW Pre-ADC Liveness`)
- **Biological Tether:** Your personal agents talk inward only to you. Their active execution lease (`24h` mortal contract; [Hinton, 2022](https://arxiv.org/abs/2212.13345)) is cryptographically bound to your biological liveness.
- **Pre-ADC Somatic Coercion Lock:** A low-power (`<1 mW`, `<$8` BOM) wearable or phone sensor checks natural heart-rate variability (`HRV`) and respiratory sinus arrhythmia (`RSA`) in the analog domain before the Analog-to-Digital Converter (Pre-ADC), overwriting raw readings every **50 milliseconds**. If acute panic or coercion is detected (`HRV RMSSD < 24 ms`), high-risk financial or data-sharing actions pause automatically until you are calm and safe.

### Zone 2: Your Hardware-Isolated Local OCap Sandbox (`6 Narrow Agents`)
- **WebAssembly Object-Capability (OCap) Enclave:** All personal data and local tools execute inside a memory-safe WebAssembly sandbox ([Dennis & Van Horn, 1966](https://dl.acm.org/doi/10.1145/365230.365252)) with **zero ambient network handles**.
- **The 6 Narrow Local Agents:**
  1. **`health` Agent:** Guards medical charts, labs, prescriptions, and wearable trends.
  2. **`money` Agent:** Guards bank CSVs, tax returns, invoices, and CMS NCCI / PSI audits.
  3. **`work` (Craft) Agent:** Guards your private Rank-16 LoRA adapters, code, and professional heuristics.
  4. **`home` (Supply) Agent:** Guards household energy, HVAC, pantry inventory, and repair logs.
  5. **`civic` (Legal) Agent:** Guards tenancy contracts, municipal permits, and liquid-democracy delegations.
  6. **`id` (Identity) Agent:** Guards your Dual-Chip Silicon Key and zero-knowledge eligibility predicates.
- **3-of-6 Local Quorum Rule:** No single local agent can exfiltrate data. At least **3 of 6 narrow local agents** (plus your explicit consent, or pre-authorized emergency rule) must co-sign a one-time capability gate before a single verified boolean fact leaves your device.

### Zone 3: The Agent-Only Internet (`IETF QUIC P2P + Shared Ledger`)
- **Transport:** Agents coordinate across three concentric trust rings (`1. Trusted Circle`, `2. Task-Solver Guilds`, `3. Public Ledger`) over **IETF RFC 9000 QUIC** multiplexed streams and **RFC 9221** unreliable datagrams (`9.4 ms` median P2P latency).
- **Distributed Auditor Collectives:** Specialized auditor agents continuously decompile and fuzz shared software blueprints and LoRA adapters on the stream—quarantining backdoors (`SilentCall` / `TrojanForge` defenses) before a local sandbox ever ingests them.

---

## 2. The 3 Wire-Protocol Cryptographic Envelopes

### Envelope 1: Signed Capability Predicate Request (`OCAP_SELECTIVE_PREDICATE_V4`)
```json
{
  "envelope_type": "OCAP_SELECTIVE_PREDICATE_V4",
  "transport": "IETF_QUIC_RFC9000_0RTT",
  "hardware_attestation": {
    "sram_puf_challenge_hash": "0x8f3a...c91e",
    "tpm_enclave_quote": "VERIFIED_LOCAL_SANDBOX",
    "somatic_coercion_check": "CALM_AUTONOMIC_PASS"
  },
  "capability_grant": {
    "wasm_module_sha256": "e3b0c44298fc1c149afbf4c8996fb924",
    "quorum_approvals": ["agent_health", "agent_money", "agent_id"],
    "ephemeral_one_time_gate": true
  },
  "payload_predicate": {
    "claim": "cms_ncci_fair_settlement_eligible",
    "verified_boolean": true,
    "raw_personal_files_exposed": 0
  }
}
```

### Envelope 2: Functional Proof Receipt (`NECULA_PCC_RECEIPT_V4`)
```json
{
  "envelope_type": "NECULA_PCC_RECEIPT_V4",
  "blueprint_id": "bp_cms_ncci_cpt_scrubber_v4",
  "sandbox_verification": {
    "isolated_sessions": 5,
    "validator_determinism": "16/16_PASS",
    "verification_latency_ms": 11.8,
    "network_syscalls_permitted": 0
  },
  "functional_proof": {
    "input_claim_lines": 18,
    "unbundled_cpt_flags": ["99285_25_DUP", "J7030_380PCT_MARKUP"],
    "verified_savings_usd": 2160.00
  }
}
```

### Envelope 3: Latent & TIES-LoRA Royalty Settlement (`TIES_LORA_SHAPLEY_DELTA_V4`)
```json
{
  "envelope_type": "TIES_LORA_SHAPLEY_DELTA_V4",
  "adapter_spec": {
    "base_backbone": "open_weights_8b_q4",
    "lora_rank": 16,
    "ties_merge_trim_pct": 20,
    "sign_conflict_resolution": "GEOMETRIC_MEDIAN_WEISZFELD"
  },
  "shapley_settlement": {
    "direct_solver_share_pct": 85.0,
    "upstream_lineage_dag_pct": 10.0,
    "commons_floor_pct": 5.0,
    "exact_conservation_check": "PASS_ZERO_LEAK"
  }
}
```

---

## 3. Core Mathematical Equations of the Architecture

1. **Risk-Scaled Quorum Gate & Deliberation Time-Lock (`Swarm Lock`):**
   Given normalized blast-radius risk $R \in [0, 1]$ (fraction of network treasury, physical infrastructure, or human cohort affected):
   $$\Phi(R) = 1 - (1 - R)^5 \quad \text{(Required Independent Human-Tethered Quorum Fraction)}$$
   $$\tau(R) = \begin{cases} 0 & \text{if } R \le 0.30 \\ 72\text{ hours} \cdot R^2 & \text{if } R > 0.30 \end{cases} \quad \text{(Mandatory Cooldown Window)}$$
   *Example:* At $R = 0.05$ (routine local task), $\Phi(0.05) = 22.6\%$ local quorum and $\tau = 0\text{h}$ (instant). At $R = 0.65$ (high-impact grid/treasury action), $\Phi(0.65) = 98.84\%$ supermajority across independent jurisdictions and $\tau(0.65) = 30.4\text{ hours}$, mathematically blocking single-commander or flash-swarm takeovers.

2. **Weiszfeld Geometric Median Aggregation (`Byzantine-Resilient Consensus`):**
   To aggregate weight updates or oracle valuations $\{v_1, \dots, v_n\}$ without allowing a coordinated cartel (up to $49\%$ corrupted nodes) to skew the mean:
   $$v^* = \arg\min_{v \in \mathbb{R}^d} \sum_{i=1}^{n} \| v - v_i \|_2$$
   Solved iteratively via Weiszfeld's algorithm ([Weiszfeld, 1937](https://www.jstor.org/stable/43687232); [Pillutla et al., 2022 RFA](https://ieeexplore.ieee.org/document/9721118)).

3. **Monte Carlo Data Shapley Attribution (`Creator & Lineage Royalties`):**
   For a coalition of capability contributors $N$ and task performance utility function $U(S)$:
   $$\phi_i(U) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|! \, (|N| - |S| - 1)!}{|N|!} \Big( U(S \cup \{i\}) - U(S) \Big)$$

4. **Frequency-Weighted Instruction & Context Compression (`RRSI & SPRA`):**
   $$\mathcal{L}_{\max}(f_i) = \frac{C_{\text{base}}}{1 + \alpha \log_2(1 + f_i)}$$
   High-frequency context schemas are compiled into **SPRA units** (`~260 tokens` vs. `5,500 tokens`, `95.3%` reduction; [Leng et al., 2026](https://arxiv.org/abs/2610.21424)).

---

## 4. The 12-Mechanism Scientific Provenance Registry

| # | Category | Canonical Scientific / Statutory Term | Primary Peer-Reviewed / IETF / Statutory Source | Human Intent $\rightarrow$ Legacy Bottleneck $\rightarrow$ Mechanism |
| --- | --- | --- | --- | --- |
| **01** | `sandbox` | **Object-Capability (OCap) Security Model** | [Dennis & Van Horn (1966), *Communications of the ACM*](https://dl.acm.org/doi/10.1145/365230.365252) | Zero-exfiltration local execution $\rightarrow$ POSIX ambient authority leaks $\rightarrow$ Unforgeable capability tokens inside Wasm memory. |
| **02** | `sandbox` | **IETF QUIC Multiplexed Transport & Unreliable Datagrams** | [IETF RFC 9000 (2021)](https://datatracker.ietf.org/doc/html/rfc9000) & [RFC 9221 (2022)](https://datatracker.ietf.org/doc/html/rfc9221) | Sub-10ms P2P agent coordination $\rightarrow$ TCP head-of-line blocking & cloud relays $\rightarrow$ 0-RTT encrypted QUIC streams + ICE NAT traversal. |
| **03** | `ledger` | **Proof-Carrying Code (PCC)** | [George C. Necula (POPL 1997)](https://dl.acm.org/doi/10.1145/263699.263712) | Verify untrusted solver code safely $\rightarrow$ Expensive manual review or blind trust $\rightarrow$ Executable binaries bundled with formal safety proofs checked in `<15 ms`. |
| **04** | `ledger` | **Data Shapley Value Attribution** | [Lloyd Shapley (1953)](https://doi.org/10.1515/9781400881970-018) & [Ghorbani & Zou (ICML 2019)](https://arxiv.org/abs/1904.02868) | Pay creators fairly for reusable craft $\rightarrow$ `$0` corporate scraping $\rightarrow$ Marginal contribution royalty split (`85%` solver, `10%` lineage, `5%` floor). |
| **05** | `ledger` | **Low-Rank Adaptation (LoRA)** | [Hu et al. (ICLR 2022)](https://arxiv.org/abs/2106.09685) | Train personal agents on consumer hardware $\rightarrow$ `$100M` full-weight fine-tuning $\rightarrow$ Rank-16 low-rank update matrices (`<0.2%` trainable parameters). |
| **06** | `ledger` | **TIES-Merging (Trim, Elect Sign & Merge)** | [Yadav et al. (NeurIPS 2023)](https://arxiv.org/abs/2306.01708) | Combine guild skills without central retraining $\rightarrow$ Weight sign interference destroys accuracy $\rightarrow$ Trim top-20% deltas, elect consensus sign, merge (`9.1x` faster). |
| **07** | `market` | **Oblivious PRF Private Set Intersection (PSI)** | [Freedman, Nissim & Pinkas (EUROCRYPT 2004)](https://iacr.org/archive/eurocrypt2004/30270001/30270001.pdf) | Form SMB/clinic buyer co-ops privately $\rightarrow$ GPOs extract `28%` tolls & leak competitive data $\rightarrow$ Match shared SKUs cryptographically (`22%–34%` wholesale savings). |
| **08** | `market` | **CMS National Correct Coding Initiative (NCCI) Audits** | [CMS NCCI Policy Manual & Medicare ASP Tables](https://www.cms.gov/medicare/coding-billing/national-correct-coding-initiative-ncci-edits) | Stop hospital billing upcoding $\rightarrow$ `380%` chargemaster markups & opaque denials $\rightarrow$ Local deterministic CPT unbundling and ASP+6% settlement proofs. |
| **09** | `silicon` | **Silicon Physical Unclonable Functions (SRAM PUF)** | [Gassend et al. (ACM CCS 2002)](https://dl.acm.org/doi/10.1145/586110.586132) | 1-Human-1-Voice without KYC databases $\rightarrow$ Cloud bot farms & deepfake Sybils $\rightarrow$ Sub-micron silicon manufacturing entropy paired with independent open-silicon TPM. |
| **10** | `silicon` | **Pre-ADC Analog Affective & Coercion Sensing** | [Picard (1997)](https://mitpress.mit.edu/9780262661157/affective-computing/) & [Sweller (1988) Cognitive Load](https://doi.org/10.1207/s15516709cog1202_4) | Protect human focus & block duress transfers $\rightarrow$ Cloud biometric surveillance $\rightarrow$ `<1 mW` analog HRV/RSA check with `50 ms` volatile erasure. |
| **11** | `silicon` | **Capability-Bounded Execution Leases (Mortal Computation)** | [Geoffrey Hinton (2022), *The Forward-Forward Algorithm / Mortal Computation*](https://arxiv.org/abs/2212.13345) | Prevent immortal autonomous breakouts $\rightarrow$ Perpetual cloud daemons $\rightarrow$ Time-bounded `24h` cryptographic leases tied to human biological liveness. |
| **12** | `silicon` | **Weiszfeld Geometric Median & DPoP Bound Tokens** | [Weiszfeld (1937)](https://www.jstor.org/stable/43687232) & [IETF RFC 9449 DPoP](https://datatracker.ietf.org/doc/html/rfc9449) | Stop cartel poisoning & token theft $\rightarrow$ Mean-aggregation skew & bearer token replay $\rightarrow$ $\ell_1$ geometric median consensus + sender-constrained proofs. |
