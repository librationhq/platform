# FD1c source repair successor — 2026-10-05

T2; execution and activation cliffs remain off. D is the product maker. A's independent source door found three defects in the preserved checkpoint; root independently confirmed them and authorized these finite source repairs under the existing maker brief. This is an unaccepted local source successor, with all subject execution still UNRUN.

## Basis and retained history

- Immediate predecessor: `6afb6538be230431db50323901ffd265063133c3`, tree `c0556a458ea1599b835733a69a1a3c31c51dca3f`; its source and original three records remain in Git history.
- Original product basis: `17aecbdbdeb339509d9fdecf78a4e020fce0dff8`.
- Existing maker charge: `exchange/session-prepared-2026-09-25/briefs/CODEX-FD1C-NATIVE-REPORTING-PRODUCT-MAKER-2026-10-05.md`, 9461 bytes / SHA256 `dd0d8ec42deb1834074fce7e644b4e348af3be45b8d362298d29a65cfcefdfad`.
- Independent finding: `exchange/session-prepared-2026-09-25/doors/CODEX-FD1C-PRODUCT-SOURCE-INDEPENDENT-DOOR-2026-10-05.md`, 10144 / `14277994b025989abe325d2c9e314f3f9edd0dbf20367fb97e39746f040fe634`. This finding is a local continuation record until its own backup is verified.
- Accepted R2 plan: `exchange/session-prepared-2026-09-25/investigations/CODEX-FD1C-R249-COMPLETE-PLAN-R2-2026-10-04.md`, 39454 / `837d501800eaacb9c03eb3a203f3417db95ea33c20c86fe37ee7e53ab8e8a1da`.
- Root reported the normal original-checkpoint backup equal to 6afb before these edits. This successor is not pushed.

The original HANDOFF.md, MANIFEST.json and STATIC-CHECKS.json remain byte-identical. These R2 records describe the newly authored source; they do not relabel the original source pins or any retained native evidence.

## Three authored repairs

1. **Lineage cursor boundary.** The per-row lineage phase becomes true before acquiring the linkage cursor. It stays true through lookup, matched linkage, DELETE and transaction exit. Only an earned NO_WEB_MAPPING return clears it. Cursor-acquisition/lookup/invariant/constraint/exit errors therefore reach the original rethrow boundary. Pre-hook poison and WORLD classification text and behavior are unchanged by the source delta.

2. **Transaction lifetime.** `ordinary_receipt_transaction(conn)` uses a connection-bound ContextVar and ExitStack. The context encloses the actual transaction, so matched Authority leases release after its commit or rollback. `submit`, `submit_report` and `drain_overflow` establish or reuse this scope. Opportunistic nested savepoints reuse the same connection's outer stack; they do not release it at helper return. The helper retains a lease before deciding CLOSED/expired/LINKED or encountering a matched invariant/SQL error. The stack also retains leases across multiple rows until the owning entry transaction/batch exits.

   NO_WEB_MAPPING returns before any web lease or owned-scope requirement, preserving legacy drainage under an unbound web profile. A mapped drain inside an arbitrary enclosing transaction fails closed unless its caller established this lifetime scope before the real outer transaction. IDLE is checked before entering an owned transaction; a savepoint alone cannot establish ownership. Producer and helper call signatures are unchanged. Direct mapped helper callers must establish the same context around their actual transaction; this is an explicit witness/deployment binding, not an inferred global completion guarantee.

   Acquisition failure enters no retained lease; an acquired lease is released by ExitStack even on an exceptional transaction exit. Restoring the context token does not discard that stack. stop_and_wait/rollback_and_wait continue to use the existing active count and condition; no external restore/key/generation/worker adapter is fabricated. No cross-thread/async connection transfer or multi-node quiescence claim is earned by this finite source interface.

3. **Committed invalid body.** After exact-row authority and challenge checks, known InvalidFields on COMMITTED becomes RequestConflict. The existing native conflict renderer returns409, bounded escaped read-only values from this request and the owned receipt link, with no producer or editable resend action. ISSUED InvalidFields retains422 correction. Malformed transport, authority loss and other service faults keep their existing fixed paths. Earlier stored words are not retrieved for conflict refill.

Only `packages/spine/intake/damper.py` and `packages/spine/intake/web_attempts.py` change. The API renderer, app registration, SQL draft and frontend bytes remain unchanged.

## Actual inert checks and preserved diagnostic

- 24b908: initial write saved the web-attempt source after AST/compile checks, then stopped at a damper exact-text assertion caused by one continuation indentation space. 5093b7 proved that partial state and unchanged damper; 9df01e inspected the literal. No guard refusal occurred and no subject ran.
- e8cccc: only the intended damper edit saved; AST/compile passed without execution.
- b59962: complete two-module diff read.
- cad627: AST/compile, exact inverse reproducing both predecessor modules, every unchanged top-level function/class comparison, all seven unchanged payloads, original records/frontend and empty diff-check passed. No subject import or test occurred.

The inverse proves the finite edit boundary; it is not behavioral proof. Runtime suppliers for the new stdlib ContextVar/ExitStack use and actual connection/cursor/transaction behavior must be joined by the separate operation review before execution.

## Remaining complete acceptance work

A/root must independently review this frozen successor and bind the independent witnesses. No independent witness, apparatus or selector was edited. All thirteen behavioral families, genuine native cursor/lookup/constraint/transaction-exit faults, stop/rollback races through actual commit, CLOSED/expired/no-mapping cases, opportunistic and multiple-row drainage, and committed-invalid409/restored ISSUED422 controls remain UNRUN here.

The report-FK/source-lifecycle join remains unqualified: the SQL NO ACTION references and CLOSED state are not a physical-erasure proof. Root must qualify the actual lifecycle and lawful control-metadata ordering from admitted source. Policy duration, source clocks, external generation/key/cleanup/read scope/readiness adapters, numbered migration allocation/execution and real serving remain unresolved. No privacy policy, retention term, source erasure mechanism or external authority was changed.

This successor earns no product acceptance, publication/main integration, full gate/CI, provider/paid/real use, transport/AT/global guarantee or automatic retry. All prior holds and the original complete-plan obligations survive.

Signed: D / Codex, product maker; different source/result review remains owed.
