# Independent member-to-report binding review

Reviewer: `/root/member_binding_review_one`, 2026-09-15. I built none of the
candidate, its cure, or the fourteen executed regressions. T0/off-cliff,
exchange-only source and evidence review. The review authorizes no enactment,
merge, real-data use, provider action, or expansion of member authority.

**No material defect found in the bounded member-to-receipt binding change.**
The passing runtime is the root's execution; I executed zero API/DB tests. I
independently inspected the source, test instruments, harness, both captures,
and selected source bindings. This is not approval of the whole receipt backend.

## Exact candidate and evidence

The authority basis is the founder's goal-objective attachment, the explicit
member-session interface, and the root's bounded review assignment. I reviewed
the packet README, CURE_REVIEW, implementation and cure diffs, report model and
route, complete receipt module, member session module and SQL, selected tenant
transaction and API database helpers, both test modules, runtime fixture and
INSERT witness SQL, runtime harness and manifests, and baseline/candidate logs.

The candidate runtime manifest is
`d6a300840f315f5c1dde514b84f94518c226f6f41738c633b0fac664b5dc5f44`.
Its parsed content equals `candidate01/inputs.json`, and its harness hash matches
the actual `run.py`. Seven independently rehashed source bindings agree with
both the manifest and the captured loaded-module record:

| Binding | SHA-256 |
| --- | --- |
| API app | `e1537d40f6e9ce3c529eb2d6a36987379125b4e344f73f4d9bbbefccfc3fedb4` |
| Receipt intake | `1d9f1c04adabfcc54d98b33a3a1713fcd0decbd8f9f5b84306c2d6415cc8bae6` |
| Member session | `68d7870e24998c0cdddec75f0ebb2224811e19dcac6dbede8420e116a0761b46` |
| API database helper | `1ee11469bce223a5a4a710ed7ff6b87567674f0011c1ecc8ae2f36f40b67f63f` |
| Tenant transaction | `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784` |
| Ordinary binding tests | `9fe38d13fd8378ee2f2ede15039966869bf8d5cdc941778e000c9fd4bde3dfc2` |
| Lock-wait test | `cfbb0d4034d790aa3f2387b7d84a77d4a5a60a7f7402d2aaa6bf2aed206fec92` |

The app, receipt, ordinary-test and lock-wait baseline snapshot files also
rehash to their snapshot manifest and the original `baseline01/inputs.json`
bindings. I did not independently rehash all 237 runtime inputs or inspect
unrelated sealed, parked, or stopped-path dependencies.

`review-evidence.json` records these measurements and the captured run split;
its SHA-256 is `11efd99040ed81466b16a9baa065caab094e081baa729add873584ffd50f2b26`.
The root's candidate result and child result hashes are respectively
`a10886e73cac5a18783a3feb3d937b3c35a4ab632894dc1b4e9ab5da79bf3ad4` and
`0ac615f92444870dcfb8f5c1d057326c32d13d77921950e719b063b67832fe69`.

## Findings and reasoning

1. **Identity is witnessed within acceptance.** The HTTP edge obtains only the
   cookie and a scope precondition from the request. The strict report body
   cannot assign tenant, tier, member identity or provenance. The callback runs
   inside `accept_receipt`'s owned transaction and binds the durable member UUID
   plus `authenticated_member`; the caller's contact does not select that UUID.
   A missing cookie alone permits unverified intake. A present invalid cookie
   propagates 401 instead of silently downgrading.

2. **The scope value is a consistency check, not a credential.** The expected
   tenant/session must match the resolved cookie session. A valid cookie with
   missing/stale/foreign scope refuses 409; supplying a session UUID without its
   bearer does not authenticate. The app's callback preserves the channel used
   by the request lock. It does not mutate request identity or commit the caller's
   transaction. This approves that concrete callback, not arbitrary callbacks
   with freedom to change the lock namespace or transaction.

3. **Replay compares both identity class and retained external input.** The
   request lookup remains tenant/channel/key scoped. Comparison additionally
   requires the stored tier and server-recorded session scope. The existing
   external-input tuple includes the durable reporter reference, so another
   member cannot replay merely by supplying the previous UUID as body contact.
   Same-session contact changes do not change the server witness. Missing or
   retired comparison data refuses instead of returning/rebinding an old receipt.
   Scoped and no-header anonymous requests intentionally retain distinct replay
   classes. Session changes intentionally cannot recover an earlier session's
   receipt through this submission route.

4. **The wait cure has its required isolation guard.** `_owned` rejects any
   isolation other than READ COMMITTED. The actual selected `tenant_transaction`
   independently rejects unsupported isolation at entry and validates it again
   before commit. `member_in_transaction` also checks the active tenant owner.
   The current order is request advisory lock, session resolution, replay lookup
   or receipt INSERT. Therefore, under the enforced isolation, session resolution
   uses a snapshot after the completed wait. This is supported by the actual
   lock-wait regression, not an assumption about a database default.

5. **Failure semantics preserve the transaction boundary.** HTTP scope/auth
   refusals exit the acceptance context and roll it back. Psycopg, transaction
   and configuration failures produce a sanitized 503 without stating that no
   acceptance occurred. Receipt acceptance commits before the separate admission
   transaction. Later admission failure cannot retroactively erase the accepted
   identity or claim that the report was not received.

6. **The two baseline failures must remain distinct.** Baseline ran fourteen
   methods: twelve passed, two failed, zero errors/skips. One showed a real
   stale-authorization result after an observed advisory wait: HTTP 200 and one
   receipt after revocation committed. The other compared resolver transaction
   907 to the receipt's later row-version `xmin` 911. That second observation
   did not establish a transaction-boundary bug: admission updates the receipt.
   The fixture-owned AFTER INSERT trigger now records the original INSERT's
   full transaction ID without changing the receipt. The revised assertion
   calls the actual resolver and requires exactly one matching INSERT witness.

7. **Candidate evidence is correctly limited.** Candidate ran the same fourteen
   methods with fourteen passes, zero failures/errors/skips. Its record reports
   237 stable bound entries, 133 SQL inputs and removal of its owned worker;
   baseline reports 236 stable entries and the same cleanup condition. Each
   capture reports 88 loaded modules. These are historical130 SQL composition
   runs plus explicitly added fixture inputs, not current gapless migration,
   full-oracle, production-role or deployment qualification.

## Limits that survive this approval

Member/session rows are not held locked until receipt commit. Revocation,
deactivation or expiry after the final resolver snapshot may race with already
in-flight acceptance. The code and packet disclose that boundary; this review
does not endorse stronger claims that logout cancels accepted work or serializes
every in-flight action. Any later requirement for that stronger guarantee needs
an explicit implementation and new evidence.

This review does not qualify all receipt transfer, ground, fold, quarantine or
normalization behavior, and does not change any existing refusal about those
paths. Their integrity remains a dependency. No stopped investigation was
reopened. Downstream contact lookup from the durable UUID, member own-record
recovery across sessions, inbox, appeals, client composition, browser/assistive
technology behavior, real integration and activation remain outside this result.

## Proposed additional regressions — not executed

`test_member_report_review_one.py` contains four independent methods. Source AST
parsing passed; no app import, runtime or database test was executed here. The
file hash is `68a3967d9463dab4f45cc8a68ec340470f6361d1e4c81c49a5b06c3ec6d4f03c`.

Bind the file as `packages.spine.tests.test_member_report_review_one`, then select
only these four `MemberReportReviewOne` methods, not the inherited original suite:

- `test_unsupported_isolation_refuses_before_identity_or_receipt`
- `test_duplicate_scope_header_refuses_even_when_both_values_are_current`
- `test_legacy_and_scoped_anonymous_replays_remain_separate_classes`
- `test_no_request_key_still_requires_current_member_authority`

The first method contains three isolation subcases; those are not three extra
test methods. Existing member-session and base-test bindings supply all project
dependencies; the only other imports are standard-library modules. No added
SQL, package install, service allocator or independent harness is required.
Root can compose these into a separately reviewed finite follow-up. They are
proposals, not part of the fourteen observed passes or a condition concealed as
an executed check. This review stops after filing the report and proposals.

APPROVED FOR BOUNDED PREPARATION
