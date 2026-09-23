# Actual beat handlers and the existing logger boundary

2026-09-19 · runtime_preflight_review · T0/off-cliff test preparation for the
prospective T2 composition. No target import, SQL, test, Docker, Git, provider,
installation, product or canonical edit occurred. These tests are authored here,
so their independent review and the separately reviewed launcher remain due.

Two methods exercise the complete selected candidate02 worker
`d52f05d248b04b107b4d611a6916e04828b2168c73ed57823554a17912d79377`.
They complement the existing eight passing logger-boundary tests; those saved
results and their outcome audit remain evidence, not a reason to rerun them.
The two methods here have **not run**.

`PREPARATION.json` references the frozen shared module-selection overlay and
its journey base. Derive exactly that overlay's 61 complete modules, including
11 real empty initializers. Do not copy its six tests, fixture, port, or entry
permissions. For this suite use the base first132 SQL inputs, the overlay's
four schema additions, then this fixture: 137 ordered files. Bind only this
test module and its two exact methods. Preserve the qualified pipeline runtime
and passed dependency-preflight prerequisite. Proposed loopback port 9852 is
not allocated or proven available; the future owned runner must bind it
atomically. A historical SQL filename is no migration/landing authorization.

The fixture retains original policies and guards. It adds one restrictive
card SELECT policy, whose SECURITY INVOKER function raises only for an exact
fictional tenant/card and application name, and one BEFORE UPDATE OF
last_beat_at trigger scoped to a different exact fictional tenant/name. All
other rows pass unchanged. No policy is weakened, trigger disabled, role
granted BYPASSRLS, or capture coverage enabled. Bootstrap uses the actual typed
tenant owner/source fence; runtime queries use the genuine ordinary spine_app
role and actual legacy session-tenant guard. The test checks RLS/FORCE RLS,
nonownership, no superuser/BYPASSRLS membership, positive own-row visibility,
negative foreign-tenant visibility, and execute permission on the fault
function. These are disposable fixture grants, not production-role approval.

1. The actual `_pending_cards` SELECT raises P0001/RaiseException with distinct
   fictional message/detail. A tiny Cursor subclass executes real super.execute
   unchanged, retains the genuine exception, then sets the existing shutdown
   flag and bare-reraises. This is explicit scheduling instrumentation, not a
   pure observer. The actual beat organ handler records the error; all later
   organs stop, and actual `_mark_beat` succeeds. Card/report rows and seven
   work-table counts remain unchanged; the database timestamp advances.
2. With shutdown already true, every organ stops. Actual `_mark_beat` raises
   the distinct fixture error; the real last-beat handler preserves its type
   and detail internally, and the stored timestamp remains unchanged. Changing
   only application_name disables that narrowly scoped fault; an all-stopped
   retry advances the timestamp without an organ running or a new SQL error.

Every actual beat and logging call runs under a default-deny profile for all
selected product modules. Only exact beat/queue/mark/tenant-read helpers or
exact logger helpers are admitted, including their nested code. A separate
BaseException prevents forbidden entry from being swallowed as an ordinary
organ error. Recovery, lifecycle, stale/page, routing/draft, dispatch/send,
fold/checkpoint, prompts/model/provider/HTTP, main and run_forever therefore
fail before their bodies. The explicit inert Understanding seams also raise
if invoked. No product callable is replaced; no SQL result is mocked. No
background thread is created by this suite.

An actual logging.Handler observes the existing logger's LogRecord arguments
and formatted JSON. Exact expected schemas contain failed/stopped statuses
only, omit both real SQL message/detail sentinels and fixture IDs, and make no
overall success/health claim. Deep-copy equality and object identity checks
confirm raw errors/stopped lists are not rewritten by logging. The raw returns
are deliberately expected to retain real details: this qualifies the logger
sink, not arbitrary consumers. Logger settings/handlers/filters, profiling and
shutdown state are restored; connections have 3-second connect, 8-second
statement and 5-second lock limits and registered close cleanup.

Limits: no full-beat progress, actual other-organ execution, provider/network,
production stderr/startup logging, comprehensive privacy, recovery discharge,
retention, deployment, landing or whole-platform acceptance is established.
Database publication/fold and sealed chain verification remain unexercised.
