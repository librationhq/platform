# Durable attempt and attempt-owned health preparation

T0 off-cliff source preparation for a prospective T2 change. This is an unnumbered fictional mechanism, not an applied migration, enacted Q5 amendment, qualified provider, dispatch capability, or landing. `schema.sql`, `helper.py`, and `INTERFACE.md` are the implementation packet. The independently authored `tests/` packet is separate. No target import, SQL execution, provider call, key access, or canonical edit was performed by this maker. Static verification parsed the whole helper AST and read the complete SQL; PostgreSQL syntax and behavior still require the independent finite rehearsal.

The actual registry and retained pass supply attempt identity. Admission records exact current configuration/qualification epochs, route revision/row, manifest commitment, pass generation, stage, and supplied real same-pass prior-round run IDs. Every supplied dependency must resolve, so an extra unknown UUID cannot disappear behind a matching stage list. It never performs a latest-run lookup. U5 is structurally unasked in the selected actual pipeline. The database stamps admission time. One pass/stage has one immutable attempt ID; uncertain commit is reconciled with that same ID, never with a replacement inference. The observation fields deliberately remain `not_assessed` / `fictional_unverified`.

Health admission and revalidation hold the actual current registry/pass/attempt before the provider row. Fixed definer functions, with exact fictional scope/session-role checks and no ambient search path, own global health mutations and probe-row locks. An ordinary runner receives no direct health UPDATE privilege merely to revalidate a probe. No role or EXECUTE grant is seated by this schema. Fixture grants are fictional and must be reviewed separately. Definer functions and protected tables must be created by the existing trusted schema/table owner; this packet grants no permission to assume that identity.

Historical release and settlement deliberately omit current-positive qualification and current-head equality. Expiry, withdrawal, or pass supersession cannot erase a real response or strand an owned probe. Exact `(tenant, attempt, nonce)` ownership and a separate acquisition timestamp prevent an old response/release from clearing or renewing a replacement. A terminal row and its optional single health sample commit atomically. Repeating identical terminal ID/facts reads the original receipt; a different ID or snapshot refuses. This operation cannot add a second sample for later facts.

The selected `BREAKER` dictionary and round/structural-input constants are imported from the **whole actual pipeline module**. The helper compares the exact source vector with the SQL protocol before health-affecting work; disagreement fails closed. SQL preserves the selected 10-sample window, effective four-sample floor, 50-percent error/slow threshold, 30-second open interval, 20,000-ms slow criterion, and 120-second probe lease, including below-floor behavior and re-stamping while open. This is an explicit implementation of this vector, not a claim of general parameter equivalence. The eventual test selection must admit the real pipeline import closure; constants must not be extracted or replaced to shrink it.

Settlement accepts only validated primitive closed facts: no raw output, prompt, stream, wire identity, exception prose, or signature assertion. The trusted recorder must derive `completed_valid` / `model_declined_valid` from actual parsed and schema-valid completion; neither a caller constructor nor `terminal_seen` establishes that fact. A solely local setup/control/cleanup failure has no sample. Known refusal or primary transport/deadline/output failure retains a false sample, including with a secondary cleanup fault. A local-failure label cannot conceal a declared primary provider error. No-call observations cannot claim usage. Token observations are bounded signed-64-bit integers; existing `ai_runs` integer columns remain a separate range/integration obligation.

The authoritative source behavior preserved here distinguishes captured input from present effect eligibility. Ordinary report/vocabulary changes may leave a current captured request/parser usable while refusing its stale machine tail. This packet does not add universal live-vector equality. Before any real disclosure, the future wire admission producer must separately establish current access, purpose, retention/source availability and applicable privacy authority. Historical capture is not that permission.

## Required coherent integration

Applying this schema alone would break the legacy writers. It revokes `spine_app` INSERT/UPDATE/DELETE/TRUNCATE on `provider_health`; ALWAYS guards also refuse other ordinary direct writers. `packages/spine/understand/health_store.py` currently uses `_ensure` INSERT and unconditional UPDATE in `record`, `admit`, and `release_probe`. `packages/spine/worker.py:durable_health` assembles that writer; the selected completion pipeline still calls its `record`, `admit`, and `release_probe`. Those call sites must move together to the same attempt protocol. The pure `DbProviderHealth.is_open` SELECT used by the intake/console safety-line readers remains a read and needs no new mutation authority. Tests that directly write legacy health must be migrated explicitly, never granted a bypass.

Still missing: production verifier/issuer/currentness authority and reserved enactment; an actual durable before-connect/before-request dispatch producer; accepted attempt/run association and qualified dependency acceptance; wire identity qualification; current reuse checks; durable late observation and safety consumer; queue/proof/metering integration. `call_started` is a trusted runner observation, not a durable authorization receipt. Release before wire remains a caller obligation until that dispatch producer exists. Generic local exceptions/process control in the existing pipeline must not be misclassified as provider failures during integration. The provider must run outside all owners. Unknown commit after a real call requires exact-ID reconciliation, not another call.

## Exact source basis

All paths below are repository-relative public/exchange sources. Whole files were read; the hashes bind this preparation, not a runtime pass.

| Source | SHA-256 |
| --- | --- |
| `exchange/qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md` | `9968ea755940f834fcc76e04eadcb82899f4bd7e19a4931ccf01e6bc5f873676` |
| `exchange/inference-qualification-foundation-2026-09-19/ORDERING-PROPOSAL.md` | `28c4cd784510cac6049b5d59175e5eb21ec25fa6a917eec423db67aa0bdb8cd8` |
| `exchange/inference-qualification-foundation-2026-09-19/qualification_candidates.py` | `a47c9b7230453ae4d38adff4f6633870c761e068170057e3a5cf782d9ee39430` |
| `exchange/inference-qualification-store-2026-09-19/helper.py` | `2895b70b7e2f780917d3f2fe066252e54e5578af79e215aeaf3871e575f81703` |
| `exchange/inference-qualification-store-2026-09-19/schema.sql` | `8a388cfeadb4a55e740c659b465fc42ca652ec5c9bb7f035af77d1a8e5217630` |
| `exchange/understanding-pass-basis-2026-09-19/candidate01/pass_basis.py` | `7a4bd305e5a0be5505a9b7cd5f8da24b7eb03e9dba0ac0c077e0d9d554148914` |
| `exchange/understanding-pass-basis-2026-09-19/candidate01/runs.py` | `8e0e08068a5ee5e4cf585b22014b64ad742bea5fe5cfe0a8c501fd285a6b80b4` |
| `exchange/understanding-pass-basis-2026-09-19/candidate02/schema.sql` | `c25653bba35b9b1713fbf7cb52b2c5e4b51fcb088aeb75c905cbd4a6b603e4f1` |
| `exchange/inference-attempt-completion-2026-09-19/candidate01/pipeline.py` | `ffca55065be38efaa98ea386b7d7606a0695a096037c68398df4420a4a04bbe2` |
| `exchange/inference-transport-observations-2026-09-19/candidate05/client.py` | `55395d75933eeb8dc652cbf3ba501b942b6a973fbf1926b08c59d5b40d125803` |
| `packages/spine/understand/health_store.py` | `ff91022806b64c0ffa2cc3246d58e6af3a6da8ce9b273adea243b71eb2a4c860` |
| `packages/spine/understand/router.py` | `b0e3a43471dd4ac88c96effb76632e653620601887a7179755f1e7b82317361b` |
| `db/migrations/0066_the_breaker_holds_state.sql` | `47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/candidate01/security_fence.py` | `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/tenant-context-errors/candidate01/tenancy.py` | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |

Independent source review and actual ordinary-role, rollback, concurrency, 120-second lease, exact-ID retry and closed-fact tests are required before this preparation earns any behavioral claim. The schema contains no production grants or new qualification/policy thresholds.
