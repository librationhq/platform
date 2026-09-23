# Tenant-owned sessions and notice actions — scoped integration

2026-09-15. T0/off-cliff exchange candidate. The five root-owned API/test targets compose with the separately authored tenant-transaction helper. Neither is enacted. No product/canon/Git/protected/parked resource was changed in this work. Independent final review is in progress.

## What changes

The three session-directory lookups (signed cookie, sandbox password and validated IdP subject) now run inside an explicit READ COMMITTED transaction with LOCAL tenant context. The cookie-only public FastAPI dependency is unchanged. Cross-campus/malformed claims still refuse before opening a connection. The new internal helper re-verifies the current signed cookie and live directory row on an already-owned acting connection.

GET approval review, and approval/refusal review plus final confirmation, use that owned connection for post-lock authentication. Existing notice, actor, parent and freeze locks remain. Their domain transactions become same-tenant savepoints within the outer owned unit. Exact artifact, reason, actor and key binding remain; an action records and commits before a successful response can escape. The existing narrow named-card-hold exception mapping includes the real outer COMMIT.

The new small api/db.py owns checkout and transaction lifetime. Production still opens a direct psycopg connection; substituting a bounded client pool is test plumbing, not a new deployed pool. Other console and all worker/intake transaction families remain unmigrated. No provider, identity purpose, privilege, schema, action authority or user-facing wording is added by the API delta. The helper's seven internal diagnostics receive separate independent classification.

The older correction-lock fixture falsely represented a correction by setting harm_correction without a source. It now approves an actual original, captures the named fictional harmed member through mint_correction_audience, and composes the correction. Failure assertions preserve the original approval/event and demand no new correction approval. This is fixture preparation, not qualification of the complete human nomination/reopen journey.

## Actual verification

| Capture | Result |
| --- | --- |
| baseline01 | One failing test, no errors/skips. Actual second checkout from post-lock require_operator exhausts max-size-one spine_app pool after0.50s; no approval.269 inputs unchanged. |
| candidate01 |40 methods:37 pass,2 failures,1 error. All three failures concern obsolete correction fixtures missing required source capture. Plain approval/refusal, non-owner pool, directory, ordinary auth/wait controls pass.275 inputs unchanged. |
| candidate02 |40/40 pass after fixture repair and moving the refusal mapping around the complete owned transaction.275 inputs unchanged. |
| reviewer-two/baseline01 | Independent actual terminal-card deferred card_hold_i5: initial API returns500 at COMMIT, no approval/events and clean context; later lawful rejection succeeds. Independent companion ownership/RLS control passes. This refusal is preserved in BASELINE-REFUSAL.md. |
| candidate03 | Final test module5/5 pass. Includes the exact independently authored terminal-card regression, copied unchanged with attribution. COMMIT produces intended409, zero approval/events, terminal base intact, clean context; subsequent rejection200.274 inputs unchanged. |

Candidate02 and candidate03 use identical production sources; candidate03 adds the one independently authored test and its imports. These are separate runs, with overlapping coverage, not45 distinct cases or a new full-suite run. The final source compiles; both the root-only five-target delta and combined six-target delta reconstruct exactly with no fuzz/offset. The manifest selects58 targets over the frozen server-v3 composition and named public dependencies; the patch itself is an incremental six-target change, not a standalone58-file build or composition of later dispatch/storage/origin successors.

Concrete positive evidence: actual max-size-one psycopg_pool with existing spine_app (NOSUPERUSER/NOBYPASSRLS, non-owner) completes approval and rejection with exactly one event each. All three directory paths respect tenantA→B→A on one physical backend. Unscoped operator reads obey RLS; idle reads see no tenant rows. No new grant is introduced. Unowned/wrong-tenant private lookup refuses. Current expiry, key rotation, actor disable/rename, notice/parent/freeze waits, changed reviews, duplicate final requests and event failure remain covered by the named suites. Actor/role/zone/shield authorization beyond those existing mechanisms is not established here.

The existing pinned PostgreSQL18 image ran only fictional data on owned worker4316/loopback9817, with no pull,1GiB/2CPU/256PIDs and label-checked removal including volumes. Every completed root run records the worker absent. Independent runs have their own assigned fixtures and reports. No real provider/IdP call, external data, full oracle, or deployment occurred.

## Exact evidence and remaining work

source-manifest.json binds every selected source and the two parent manifests. evidence.json binds root captures, source snapshots and reconstruction records. Candidate01/used and candidate02/used preserve exact predecessors. The natural commit-boundary test is credited to reviewer TWO and its method AST is unchanged. Existing tests remain ordinary discoverable tests; the helper's separate29-method harness is explicitly packet-only and is not silently added to the gate.

Before landing: resolve every actual reviewing refusal, integrate the required ordinary regression coverage, qualify the complete intended source composition/current migration sequence, obtain the full oracle and required reviews under enacted authority. The historical127 fixture does not establish current125-after-P0 migration ordering or privileged installation. No P0 package was opened or duplicated.

Full §7.2 acceptance still requires migrating every tenant-query unit, actual server transaction-pooler multiplexing/reset qualification, and its ordinary gate coverage. This client-pool proof cannot substitute for that. The strict dispatch wire/event P0, database-loss ordering, complete correction/role journeys, real integrations and all other full-platform acceptance obligations remain open. There is no complete-platform, adversarial-readiness, real-use or landing claim.

Explicit next work: consume both independent final rechecks of these exact sources; cure material findings before broader composition. No implementation source changes after this freeze without a new evidenced successor.
