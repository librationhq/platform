## Verdict

**The API supports much of the witness contract, but needs three finite clarifications before executable witness work.** This checks B’s API, not my own witness acceptance.

Verified the complete20,163-byte record, SHA256 `e55e95c034e436da8e37429c7587a5ccbfa091f91a398e280b1f6ed88ae415bc`, and F’s complete4,153-byte recheck.

### 1. Step mapping is unspecified

**Location:** §§2–3, `ExecutionRequest.allowed_steps`, `ExecutionHandle.attempt` and fixed factory integration.

Ledger steps are uppercase `U1…U8`; the actual pipeline/factory uses lowercase `u1…u8`. No conversion is specified. A natural `u1` lookup can therefore reach `REQUEST_MISMATCH`, preventing T20/T21’s positive path.

**Smallest correction:** define the closed seven-entry mapping at the fixed integration boundary:

`u1→U1, u2→U2, u3→U3, u4→U4, u6→U6, u7→U7, u8→U8`.

Keep pipeline/parser inputs lowercase and ledger/request/probe identities uppercase. Explicitly refuse `u5/U5`, unknown values and duplicate mapped slots; do not infer arbitrary case normalization.

### 2. Amount’s nonnegative domain is missing

**Location:** §2, `Amount`, `SlotTerms`, `AccountTerms` and custody/origin validation.

Count explicitly excludes negatives. Amount permits `Known[Fraction]` without an equivalent restriction. The accepted plan’s positive denominator and integral components do not exclude a negative numerator. Protected provenance authenticates an input; it does not state its numeric domain.

For example, negative pending liability could reduce the headroom calculation rather than refusing.

**Smallest correction:** require nonnegative known rates, allocation, incurred/pending/reserved/remaining amounts and extra/shared ceilings at their validation consumers. Preserve explicit known zero and Unknown. Reject negative inputs before origin installation or reservation; retain malformed observation evidence without converting it to zero. No implicit refund credit is established.

### 3. Live-run handle access is not defined

**Location:** §§2–4, `PreparedRehearsal`, `run_rehearsal`, `ProbeEvent` and handle methods.

Standalone `reserve_execution` returns an `ExecutionHandle`. During the actual internally reserved `run_rehearsal`, however:

- probes expose IDs/references, expressly excluding handles;
- `RunReceipt` arrives after completion and contains a receipt, not a handle;
- snapshot/publication/observation APIs require original handles;
- no lookup or accessor is specified.

Thus controls needing the original live execution/attempt handles cannot assume they may construct them from probe IDs or attach a separately reserved execution.

**Smallest correction:** specify a LOCAL_FAKE-only checked accessor to the original live execution handle, plus a qualified durable receipt lookup for crash/uncertain-commit inspection. These must not arm, reset, release liability or reconstruct lost L/B markers. Alternatively, document an equally concrete existing consumer that supplies these observations without bypassing the real run.

## Compatible parts

The contract correctly distinguishes:

- immutable L/B records created under S from later callback delivery;
- request-call entry from endpoint-observed bytes;
- unknown amounts/counts/booleans from zero or false;
- terminal/local close from settlement;
- exact monetary retention from cap blocking;
- authenticated runtime operations from privileged setup;
- LOCAL_FAKE probes from REAL authority.

Probe placement outside S and transactions supports forced ordering. Named ledger operations support valid-runtime privilege controls; actual enforcement remains a runtime obligation.

PS71–87/PR264–265 supersede the API record’s historical registration status. Auxiliary descriptor preparation is permitted; rows, roles, setup and execution remain unproved.

No new policy question is established. No file, source investigation, code, import, test or runtime activity occurred. All holds remain.

**Stopped for preservation and root adjudication.**