# Independent complete-delta review three

**REFUSED — P2 ordinary regression integration.** The new `SessionTransactions` class fails the existing database-lifecycle AST check. I found no new runtime defect in the inspected six-target delta and eight executed PostgreSQL methods. These are separate conclusions. I authored none of the six changed targets and read no current peer final report.

The reviewed README is `aaa1e1907f256e710aa64e9eb23417d2f2ac6344ad0831625ec5f36ccfa698b6`, source manifest `ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d`, and evidence manifest `c615f03576a16d313159b50886bc0f0f8ef7192bf09b4197fcb64df9b3e66a90`. The complete incremental patch is `0aba628ae5becf02b2c7c37918eda66a7ad5cf8a84177427718a5e12123eaccc`. Both this six-target patch and the five-target API patch reconstructed exactly with zero fuzz/offset. All58 selected sources, both parent manifests and each changed original were hash checked. All six candidate sources compile. The old tenancy source is a byte-identical prefix of the new helper. `source-verification.json` contains the precise source mapping.

## F1 — P2: the new class is incompatible with the maintained lifecycle check

`files/packages/spine/tests/test_session_transactions.py:22` delegates `setUpClass` by alias. Its class contains `db_util.DSN` and `psycopg.connect` uses, but no call named `start_db`. The unchanged `packages/spine/tests/test_suite_integrity.py:281`, method `test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE`, marks such a class as an offender (the AST loop is329–348).

I ran that exact existing method with a facade returning **only this one candidate file** from its glob:1 method,1 assertion failure,0 errors, identifying `test_session_transactions.py::SessionTransactions`. This was not a repository scan or full oracle. `structural_probe.py`, `structural.txt` and `structural.json` preserve the executable counterexample and hashes.

The delegation does actually invoke database creation in the runtime tests. I am not claiming it inherits another class's database. The defect is compatibility with the existing ordinary gate. The smallest honest cure gives this class a real visible `db_util.start_db()` call and reuses separately factored fixture seeding without starting twice. A dummy call, no-op alias or weakened checker would not repair that integration. This review does not accept an unfinished successor on intent.

## Runtime and admission findings

The new connection owner makes the session cookie/password/validated-subject reads explicit READ COMMITTED units with LOCAL tenant context. The same acting connection supplies post-lock authentication, eliminating a nested checkout while preserving the initial cookie dependency and full live actor comparison. The notice/refusal domain transactions become savepoints; no new acting permission or source reader role appears in the delta. The complete action context is inside the narrow exception mapping, so a successful response cannot escape before COMMIT. The existing operator/tenant locks precede fresh cookie/directory checks.

`pg01` ran **8/8 methods**,0 failures/errors,48.05 seconds: five independently authored controls and three maintained compatibility witnesses. The independent controls established:

- A deliberately unknown deferred23514 at rejection COMMIT remains500, rather than a false success or a known409. It rolls back the rejection/event, clears ownership/context, and a later rejection succeeds on the same one-slot client-pool backend. The exact captured constraint is `review_three_unmapped`; its deferred function also requires the current LOCAL tenant.
- An altered ownership marker rolls back an app-role card insertion. A later unit recovers from a savepoint SQL failure and commits a new card visible from another connection; idle context stays empty.
- Actual operator-row lock waits followed by cookie expiry refuse both approval and rejection with401 using a max-size-one pool. Fresh sign-in/review subsequently completes each act once.
- Five foreign/malformed/session-flow forms refuse401 before database checkout.
- A separately recorded **inherited spelling gap** remains: Python UUID accepts `urn:uuid:...`, but both the original and new public resolver pass that raw signed `op` to PostgreSQL and raise22P02. The new internal resolver has the same gap. Ordinary login produces the canonical directory UUID and succeeds; the counterexample requires a server-signed test claim. This does not establish an untrusted-cookie bypass or a new regression, but forbids claiming every Python-accepted or malformed signed claim becomes the flat401. Normalize or explicitly reject the admitted non-PostgreSQL spelling in a later bounded cure; no new authority is required.

The maintained witnesses independently rerun the actual named deferred `card_hold_i5`→409/rollback/rejection-recovery case, all three directory paths across A→B→A with tenant-RLS on one physical backend, and the corrected source-backed correction/freeze fixture. Their assertions passed. The correction fixture retains its original approval/event and tests the new correction separately; it does not qualify the human nomination/reopen journey.

The integration pool connections use `SET ROLE spine_app` from the fictional fixture login; this measures the actual non-owner/NOSUPER/NOBYPASS current role, not custody of a deployed app login. The client pool is not a server transaction proxy. The helper's exclusive cooperating synchronous-connection contract, registry/thread/nonce checks, refusal of ambient or inherited context, and reset/reapply-LOCAL sequence are coherent within that scope. It cannot undo an explicit earlier COMMIT issued by arbitrary trusted body SQL, as the source already admits.

## Copy and limits

I independently classify all seven new fixed helper diagnostics as routine factual engineering refusals: invalid tenant UUID; no active owner for this caller/tenant; active context no longer matching its owner; required idle autocommit connection; existing connection owner; required READ COMMITTED isolation; and refused inherited tenant context. Each states the branch's measured mechanical precondition. None echoes private identifiers, asserts missing business records, grants a human role, or claims an approval/send occurred. The exact strings are preserved in the foundation README and helper. Their routine classification does not enact D10 or approve consequential action copy. Existing API action wording is unchanged.

ARCHITECTURE §§7.1–7.2 remains the acceptance basis: full role/zone/shield authorization, every tenant-query unit, reset-on-checkin and actual server-pooler multiplexing are broader owed work. The separate29-method ordinary foundation proposal is not part of this frozen six-target subject or its executed count. The existing signed-claim spelling gap is recorded above. Migration/P0/current-number integration, privileged deployment, other API/worker families, actual provider/IdP behavior, the separate adversarial examination and landing remain unqualified.

Only the owned review folder and fictional fixture changed. Worker4317/loopback9818 used Python3.12.14 and pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, no pull,1GiB/2CPU/256PIDs and label `tenant-session-review-three-20260915-4317`. Each of three class fixtures was removed with its volumes after label verification; final worker absence and unchanged inputs are recorded. No runtime remains. No product/canon/Git, protected/parked source, provider, full scan or full oracle was changed or run.

REFUSED for F1. Runtime evidence does not override the regression-integration refusal.
