# Private saved original 5599

Saved 2026-10-19T03:47:12.919991+05:30. Original: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5599/REPORT.md. Bytes: 4120. SHA256: `c063d252cd5bd7b20feb5acee8c2580d54f422d8fb5e044389b8b4a4b4092190`. Original body follows unchanged; no publication or acceptance is implied.

---

# 5599 — identify actual exclusive-fence refusal in both rotation witnesses

Root MAKER, T2 off-cliff STATIC. Frozen one-file test correction over5595; no production, configuration, schema or acceptance-floor change. Manifest SHA256: `41189713f45ecdb8d4041320fc233457c86c63b98e8e27a324ca724a03c9c977`. Candidate test SHA256: `655f9d14735c4e66bfa27e404048ee9d4340cfe4ff774dc79e63448669edbaea`; bytes: 48960. All119 method definitions in the combined installation/retention/command context remain UNRUN. This maker record is not independent acceptance.

## Corrected cause and control

5596 F1/P2 is accepted. Both the new request-admission fence test and the inherited direct-shared-fence test accepted a generic30ms ServiceUnavailable and a later longer-budget success. Either could confuse admission/SQLite/deadline refusal with actual PostgreSQL fencing. Frozen sources and the original CHANGES REQUESTED judgment remain unchanged.

The successor keeps the real worker rotation on an independent psycopg connection. A narrow observation proxy delegates every actual connection/transaction/cursor operation and intercepts only raw cursor.execute of the exact tenant-bound control-row SELECT FOR UPDATE OF x. It records entry, successful return, or an actual psycopg LockNotAvailable with its SQLSTATE. The wrapper never fabricates an exception or an acquired result; set_config and other statements run through unchanged and cannot supply its fence observation.

Each guarded rotation must now show exactly entered then lock_refused/55P03, and the actual worker schema-check method must not have been called. That pins refusal at exclusive-fence acquisition before subsequent schema/retained/key-journal work. The public sanitized ServiceUnavailable is retained as the service result, but is no longer the evidence for its cause. State-preservation assertions survive. The request-level case still operates inside the actual API service transaction/local read window, so a later SQLite refusal cannot satisfy the expected earlier PostgreSQL observation.

After release, explicit reconciliation restores the worker's ordinary local admission following the refused attempt. Full real rotation then succeeds, with two successful observed acquisitions: the mutation transaction and committed-readback transaction. Both failed and successful rotations receive the existing tc.Budget.start policy. No new threshold is introduced and there is no longer a short-budget/long-budget asymmetry. The request-level test subsequently admits the new committed inventory through the real service. These are prospective assertions, not observed database behavior.

## Actual static verification

Nonexecuting ast.parse succeeds. Exactly two existing test-method ASTs change; one rotation_fence_observer helper is added. All49 other previous method ASTs are identical; all43 installation test names remain, plus unchanged55 command and21 retention dependencies. SOURCE.patch contains the full actual diff. The base file identity is8d7be8e6a58fba231d4467c4a5b95e03b03a311180701887568c87bf8ec92683. Root read the actual dispatcher, provider entry/confirm and budgeted-cursor joins; the observer wraps the raw execute, not the outer adapter that first sets timeouts. Original production sources remain frozen and unmodified.

Fresh independent review of this correction is owed.5597 continues its separate review of frozen5587+5595 and cannot sign these new test bytes implicitly. Runtime driver adaptation, lock behavior, budgets and protocol outcomes remain unqualified; the proxy observes actual calls only when later lawfully executed. The configured inner budget is not an OS hard bound or whole-HTTP claim. This source change does not complete startup, restore, physical crash, process concurrency, backend or full AC acceptance.

No target import/evaluation/compile/test/helper/scanner, SQL/DB/native/process/browser/provider/network/install/host/account/spend or public act occurred. All existing execution holds and5214r4 NOT_READY remain. STOP for this frozen candidate: independent source review next, no runtime firing armed.
