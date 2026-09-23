# Restore-reach tenant unit — frozen maker candidate

T0 / off-cliff; exchange-only; 2026-09-15. Maker: delegated agent
`/root/holds_independent_review_two`. I authored this candidate and do not review
or approve it. A nonauthor review remains required. No implementation landing,
product/canon/Git/ref change, activation, authority, or outward action is claimed.

This candidate moves restore-reach preparation and confirmation onto the existing
owned tenant transaction. The common 61-file dispatcher/session selection is the
base; the result selects 62 files, including 59 Python files. Only
`console_review_escalation_resolution` and `console_resolve_escalation` change at
runtime. Holds and Freeze function deltas are absent and must be composed by the
accountable hand separately.

| Frozen input | SHA-256 |
| --- | --- |
| Base `exchange/dispatch-session-integration-2026-09-15/source-manifest.json` | `b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11` |
| `source-manifest.json` | `98509bc4e97ada29b56cd703a80827ac278dbf9a77cf929dc391cab4fcdb8a39` |
| `candidate.patch` | `b6594822a5dcb9b891b25a25959800196a4235af635513c3425f2b6c1bccc5c4` |
| Candidate `console_api.py` | `fbc601cc5b15cf648cde83a38ea606288dfc3e582d17fe5c16dcfa6a8eef9364` |
| Candidate `test_console_escalations.py` | `4ec91edf6f410e48f69300659ff73f45c5b06a228bc73abec2be948e803fe372` |
| Candidate `test_restore_reach_review.py` | `4bef7e382ea5ac861d85cca1dd7558cccfb99d5eaf81a8cd68b78b5132734742` |
| New `test_restore_reach_transactions.py` | `52ec8e8b33b53792f2f96bf9d14e5f1f5d3d2866b3a402919fd773519fc1a1e1` |

The source manifest names every selected file and digest, plus the three existing
targets' exact originals. Applying the patch to those originals reconstructs the
four candidates byte-for-byte with zero fuzz or offset. All 59 selected Python
files compile. An AST comparison finds precisely the two authorized API functions
changed. These measurements are in `source-verification.json` and
`reconstruction.txt`; the reconstructed files are retained.

## Runtime behavior

Each route now enters `tenant_connection(tenant_id)`. Existing helper callbacks
use `_require_operator_in_transaction(conn, session_cookie)` on that same
connection. The existing helper still locks and binds the live notice, task,
operator, tenant, reason, and review commitment; the performer still owns its
inner savepoint. Its autocommit precondition is unchanged. No helper, permission,
lock order, actor binding, review artifact, event payload, or policy text changes.
The confirmation function's implementation docstring now describes the actual
outer transaction and inner savepoint.

A target or directory domain refusal can occur after a lock wait but before the
helper's normal reauthorization callback. Both routes recheck the current cookie
while the outer tenant owner is held, after the helper's savepoint has unwound,
before propagating `LookupError`, `PermissionError`, or `ValueError`. An expired
or disabled session consequently receives the existing flat 401 instead of
post-wait task or resolver detail. Ordinary wrong-state and missing-record
responses preserve the existing ValueError→409 and LookupError→404 mappings.
There is no new PostgreSQL exception mapping: raw database failures propagate as
errors. The outer error boundary includes COMMIT. Unknown SQL faults do not enter
the domain recheck on an aborted transaction.

Closing this task records the named human's account. It establishes neither
delivery nor comprehension. No new authority or policy wording is introduced.

## Ordinary test maintenance and execution

`test_console_escalations.py` extracts the existing fixture body into
`prepare_escalations_fixture`; an AST comparison proves that extracted body is
unchanged. The original class and both dependent classes each explicitly call the
real `db_util.start_db()`. `test_restore_reach_review.py` uses a module-qualified
fixture reference instead of importing a TestCase class into discovery. Its 12
existing methods and assertions remain, alongside the original 20 Escalations
methods. The new transaction module has five methods; it reuses those fixtures
and helper operations and adds maker-authored transaction challenges. Its pool
and wait instrumentation reuse established bounded fixture patterns. These are
maker results, not independent-review results or 37 independent journeys.

Normal module discovery finds exactly 37 unique IDs: 20 + 12 + 5. Only the two
authorized, unchanged collection/lifecycle checker methods ran, through a
`TESTS.glob` adapter limited to these three test paths. Both pass. The checker
SHA is `126a6ebe5058226ef95ee0b5a549413cb42b38438d8e48a82a860c8e00bcbc01`.
No full checker module, scanner, oracle, or broad test run was executed.

| Run | Result | Binding and cleanup |
| --- | --- | --- |
| `baseline01` | Expected red: 1 test, 1 assertion failure, 0 errors/skips; 15.491 s unittest | 286 bound inputs unchanged; no unbound repository import; owned worker removed |
| `candidate01` | 37 tests pass, 0 failures/errors/skips; 58.504 s unittest | 285 bound inputs unchanged; no unbound repository import; all three owned fixture lifecycles cleaned |
| Finite integrity | 2 checks pass; 37 unique ordinary IDs | Three named test paths only |

The red control overlays only the original API onto the maintained test selection.
Its first preparation is rejected by the test's ownership guard:
`This caller does not own an active transaction for the requested tenant.`
This is an instrumented ownership-invariant failure, not a claim that the
uninstrumented old endpoint spontaneously returns 409. The complete failed
transcript, traceback, inputs, and result are preserved.

The five new methods exercise an actual `spine_app` role with neither superuser
nor BYPASSRLS, nonownership and FORCE RLS on the four relevant tenant tables,
and an actual psycopg pool constrained to one backend. They check:

- Read-only preparation, exact current actor and final returned task fields,
  exact staged closing payload, and a second confirmation producing one total
  closing event.
- Eight actual lock waits: notice, task, operator, and tenant, during both
  preparation and confirmation; token expiry is advanced only after PostgreSQL
  reports the blocker PID. Every case returns the flat 401 with no close/event.
- Twelve further actual waits covering a valid session, disabled seat, changed
  actor, earlier close, earlier close plus expiry, and earlier close plus disabled
  seat in both phases. Current-session refusals conceal the earlier resolver and
  task detail; the prior closing remains the only closing.
- A failure after the performer returns, and an actual unknown SQL function
  after its savepoint releases. Each returns 500, rolls back task and staged
  closing, and recovers once. The unknown-function probe checks behavior and
  rollback; it does not separately capture that error's SQLSTATE.
- Actual deferred constraint-trigger errors at outer COMMIT: `P0001`, `23514`,
  and `XX000`, each captured with the fictional constraint name and observed
  after the route body completes. All remain 500, retain tenant context through
  COMMIT, roll back task/event together, and recover once after removing the
  fictional fault. IntegrityError is not newly mapped to 409 here.
- A clean idle pool return with empty tenant and ownership settings, reuse of
  the same backend, and restoration of its existing `11s` statement timeout.
  Wait probes use `SET LOCAL statement_timeout='6000ms'`.

## Reproduction and limits

The final runtime inputs were bound before either run and were not edited during
execution. `run.py --baseline` executes the red ownership method;
`run.py` executes the 37 candidate methods. Each refuses to overwrite its
existing result directory. Use a separately named reviewer runner/output for a
new execution and assign an unoccupied worker. `run_env.py` resolves the finite
source selection and historical migration aliases. `build_candidate.py` is an
initial development script, not the authoritative final reproduction mechanism;
`candidate.patch` and the exact originals are authoritative.

Runtime: Python 3.12.14 at
`/private/tmp/libration-r6-py312-olh27u7l/bin/python`; cached PostgreSQL image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`.
Worker `spine-intake-test-pg-4317`, loopback `127.0.0.1:9818`, label
`restore-reach-tenant-unit-20260915-4317-5fdd11`. Absence, available loopback port,
and exact cached image were checked before use. Every start used `--pull=never`,
1 GiB, 2 CPUs, and 256 PIDs. Cleanup checked the ownership label before removing
only this container and its volumes; final absence is recorded.

All data and fault injection are confined to the disposable fictional
historical-127 fixture. Temporary trigger/table interventions in ordinary tests
are fixture operations, not product schema changes. These results qualify this
selected restore-reach delta on a client pool; they do not qualify current
migrations, a real server pooler, P0, the entire ancestry, Holds/Freeze composition,
or landing. No protected parked packages, vault/hold-close, sealed/founder,
custody, account settings, provider, or spend surface was accessed. Independent
review and accountable-hand composition are the next work; this maker packet is
stopped at that boundary.
