# Tenant-owned session and notice-action transactions — work in progress

2026-09-15. T0/off-cliff exchange candidate. Root owns the API integration and tests. The separate tenant-transaction foundation is a dependency, not a completed qualification claim. No product/canon/Git/protected/parked changes.

Scope: three session-directory read paths; same-acting-transaction post-wait authentication for GET approval review and notice approval/refusal review/confirmation. Other console, worker, intake and provider transaction families remain unqualified. No new grants or tenant authority.

Acceptance: actual bounded pool exhaustion regression; fresh signature/expiry/live seat after lock waits; unchanged artifact/reason/actor binding; committed success and rolled-back failure; non-owner directory RLS; owned LOCAL context on each migrated unit. Client-pool evidence is not transaction-proxy qualification.

Baseline01: one expected failing test, zero errors/skips. Actual `PoolTimeout` after 0.50s from post-lock `require_operator` nested checkout; no approval recorded. Existing `spine_app` role, one physical connection. 269 inputs unchanged; owned worker4316 removed with volumes. This measures one exhausted-pool configuration, not production frequency.
