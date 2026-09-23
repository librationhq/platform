# Independent reconciliation source/test review

2026-09-19 — T0/off-cliff, source-only review of prospective T2 work. I made none of this helper, fixture or nine tests. I read their complete bytes, README/manifests, the actual reused receipt resolver, relevant real publisher and retention/origin machinery, and the retry contract. No target import, SQL, Docker, test execution or source mutation. **No material source/test defect found; ready for a separately reviewed finite launcher. Nine results remain unestablished.**

| Frozen input | SHA-256 |
| --- | --- |
| `reconciliation.py` | `41f6e4cf36d60f02cd5b11821fd601b4ee627ddc1ca3df37fb6eba932bf3d286` |
| `tests/test_reconciliation.py` | `38984ece3acf8c3f3b139771dc2b1087871f6540ba47b446da29397b89f78b4b` |
| `tests/fixture.sql` | `ddc8d569906ac127df2dff6580fa0ca614709a1c39d0d97773de5c2f90b1294a` |
| `tests/PREPARATION.json` | `7bf61234665644dd20857eb6838d146b5d84d1d2db319f3d3de4ed48de0c82df` |
| `SOURCE-BINDINGS.json` | `a7e74a41fc4897bf6dffb24ecf6f028fcd8dd232419507faefddaba508cdfa0f` |
| `README.md` | `0505b61ff0edf710418e1be797a044feb59011234a0df4da1a5ff72d372cd3b1` |

Isolated stdlib bytes/JSON/AST checks matched all 185 structured reference occurrences in the two manifests and materialized SQL recipe. There are exactly eighteen whole modules, six actual empty package files and nine complete test methods. Explicit `METHODS`/`load_tests` produces exactly the declared identities. The 132-file prefix plus unchanged retention SQL plus fixture yields 134 inputs and digest `c17c59e151fdf85471243a720502c4f52615742d8b7c3829fd74dab4f454071c`. All selected modules parse without execution. The prior binding-helper thirteen-pass audit is separate evidence and must be bound by the future launcher.

## Reader semantics and concurrency

Envelope/context/proposal authentication happens before database access. The helper then requires the real thread-owned READ COMMITTED transaction and **prior** admission mode, reacquires actual source X, locks the card UPDATE, then exact raw staging SHARE and any outcome-linked quarantine SHARE. Missing/shared mode refuses rather than upgrading after possible authority locks. Authentication, role, territorial scope, shield permission and their retained locks remain explicit caller duties; possession of the envelope or this mechanical fence supplies none of them.

The fresh witness/outcome query follows the raw locking statement, including any wait. Positive `absent` requires coverage true and no witness, prior/current raw row or exact outcome; it cannot result from a privilege/owner/SQL exception. Retained-only, wrong association, unreadable/altered payload or unavailable quarantine stays `unavailable`. A positively matched existing receipt does not depend on still-positive capture coverage. That preserves historical reconciliation without reopening new-act eligibility.

The unchanged resolver establishes exact staging/outcome/card/literal/actor association. The new layer additionally checks the complete actual source record against the authenticated record commitment. Pending/quarantine actor transport must be exactly the human `{type,ref}` shape before that field alone is separated; sealed records use actual actor columns and complete body. Quarantine source shape and availability are exact. No previous actor/predecessor is guessed from today's card, no later same-content act is substituted, and no new ID/write/commit is performed.

The actual publisher locks chain state then raw rows; this helper never takes chain state. Its raw-before-quarantine order matches publication. The selected event schema supplies no card FK lock that would reverse this order. Raw SHARE blocks supported publication/edit/erasure; quarantine SHARE blocks edit/erasure; immutable witness/outcome/event identity supplies the remaining retained relationships. The source X lock excludes supported new ratification producers and coverage invalidation while the read owner lives. These are cooperating-owner guarantees, not an assertion about every privileged maintenance sequence.

## Test and fixture adequacy

The positive cases use the real ratifier with the original operation UUID, real fold, actual source/outcome rows, raw cleanup and a later deliberate reratification. Repeated reads assert no extra source/outcome counts. Quarantine comes from a narrowly conditioned real event trigger failure, with its actual CheckViolation reason asserted, followed by real deletion or edit/availability invalidation. Payload/reason/actor/extra-field mismatches and erased raw rows never become absence. Coverage loss blocks absence while exact pending and sealed receipts remain readable. Wrong envelope/key/context/proposal, missing typed ownership, no/shared admission and actual insufficient privilege are distinct negative paths.

Concurrency methods cover producer commit/rollback before reader admission; publisher-before-reader commit/rollback and reader-before-publisher; pending and quarantine erasure before/after the reader with commit/rollback controls. Each schedule requires the actual expected PID from `pg_blocking_pids`, not elapsed sleep, and checks the resulting receipt/state. These prepared waits are falsifiable evidence obligations, not already observed events.

Application and dedicated eraser connections are real ordinary roles. Tests check non-superuser/non-bypass status, no privileged membership/table ownership, FORCE RLS and actual app locking/read permissions; the app lacks raw DELETE while the eraser lacks raw payload SELECT/INSERT. The fixture grants only the stated prospective fence/witness/invalidation capabilities for fiction. Admin supplies synthetic initial records and blocker observations, not the subject result. The publisher fault predicate is restricted to the named fictional application, role, tenant slug and ratification literals. It alters no production policy or source body. Fixed loopback DSNs, statement/lock/connect timeouts, separate worker connections, cancellation and asserted joins bound the prepared runtime work. The job application names fit PostgreSQL's limit.

## Limits carried forward

The tests' authority and review-state sections are fictional inputs, not a qualified authorization producer. This pass, if earned, cannot establish a real HTTP route, lost-response/commit-uncertainty handling, fresh-state confirmation, authorization revocation during a read, key rotation/retention, protected projection, evidence recovery/discharge, general erasure policy or complete platform acceptance. `absent` is tenant-scoped qualified absence only—not global UUID availability, proof of no effects or permission to restage. An invisible conflicting global key may still abort the eventual producer; it must not prompt identity replacement. A separate reviewed launcher must preserve these boundaries, whole-module origins, exact nine IDs, ordinary-role execution and strict failure reporting.
