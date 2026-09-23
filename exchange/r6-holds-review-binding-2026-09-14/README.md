# Three Holds confirmations — maker candidate

14 September 2026. T0/off-cliff, report-only exchange preparation. This maker
packet is submitted for independent review. It grants no deployment, source or
schema enactment, real use, full-oracle result or door identity. Root agreed to
the three-act contract and separately authorized the measured direct stale-task
correctness cure. The complete platform goal remains open.

The candidate adds reason-bound, untimed-review server preconditions for
audience discharge, notice ending and overdue-task resolution. Each final
requires its exact preparation commitment. The existing human authority,
reason limits/predicates, business CAS, event literals and default internal
return shapes remain. Handoff has no new wrapper: the selected R3 engagement,
contact-evidence, revision and durable operation mechanism must precede its R6
consumer. The separate selected 10a legacy act is untouched.

## What changed and why

`console/holds_review.py` locks the complete relevant state before reauthenticating
the same cookie. Its HMAC binds the full current five-field actor, exact decoded
reason and proposed stored representation, reviewed target and consequence, and
hidden identity/state dependencies. Public configured actor strings remain
exact; database UUID comparisons use UUID identity. Equivalent uppercase tenant
configuration works with its matching cookie, while a different tenant cookie
refuses. The review grants no new lifetime or access to recipient identities.

Discharge locks existing associated notices, then the audience `FOR UPDATE`,
then checks fresh membership. Notice ending locks notice, deliveries and
audience. Stale resolution locks the task set, then the card `FOR UPDATE`, then
checks fresh membership. Existing FK key-share checks fence subsequent inserts;
the stronger parent lock is intentional. A child committed during a parent wait
causes refusal. The supported mode is one READ COMMITTED transaction: different
isolation modes refuse rather than make a stale-snapshot claim. Directory and
literal FK locks precede final same-cookie authentication. A changed-target
refusal after a wait also reauthenticates, so it cannot mask session expiry.

The task-set routine lives in `escalation.py` and is shared with the direct
`resolve_stale_task` performer. A real probe showed that the old performer let
two direct callers close both tasks while leaving `stale_pending=True` with
zero open tasks. Root authorized this ordinary correction; both callers now
serialize on the complete task set. `_open` is unchanged. Every direct call
opens `conn.transaction()` before the routine and retains that transaction
through its existing task/card writes; this is not a per-statement autocommit
guarantee. The source inventory found the current production resolver caller in
the console route, plus the primitive's test callers. Existing callers retain
their `None` return unless they explicitly request the new result record.

The two event-producing stores optionally return their exact staging INSERT's
`RETURNING` record. The final handler verifies that returned record, actual
actor/reason, affected state and expected queued-row count before allowing the
transaction to commit. An incorrect result rolls back the action, event and
delivery changes. The overdue result comes from its actual task UPDATE RETURNING
and protected row reread; no event is invented for this INTERNAL statespec act.
PostgreSQL transaction-start timestamp semantics remain. A staged event is not
a folded-chain receipt, and the outer review is not new durable historical proof.

## Exact composition

Base: `../r6-freeze-review-binding-2026-09-14/composition-v2/`, cumulative patch
`311ff185c750d2a26f6f90155d6f3f15b843398242b12547c59beaae44b342fe`, manifest
`2cd0f4a05434b9a9e8162ec507d540ace99589d44f4a063e2a26fecc82fbc32b`.

Eight targets are this delta: API, Holds review helper, escalation, protect,
notice lifecycle, new Holds review tests, maintained Holds tests and maintained
reason tests. Two overlap the 25-target base: API and reason tests. The other
23 base targets retain their exact candidate bytes; the cumulative candidate has
31 targets. All 21 frozen actual approval originals remain measured and unchanged.

- `candidate.patch`: `88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8`
- `own-delta.patch`: `0d4ae276d5a99db2518ae1c1c98fcd37940affce29424ef74efde83ebf50f485`
- `source-manifest.json`: `e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2`

The manifest identifies every exact actual original or absence, final candidate
source path/hash, predecessor binding and the eight delta bases. No whole-repo
copy is used. `freeze_packet.py` reconstructs all31 targets from finite actual
original copies using `/usr/bin/patch --batch -p1 --fuzz=0` and verifies every
result hash. `reconstruction.json` records success and removal of its owned
temporary directory. `build.py` materializes the eight-file delta from the exact
base; the new helper and new test file are maintained directly under `files/`.

## Evidence and test scope

The maintained initial four-method baseline failed in six assertions against the
exact composed base: all three preparation paths were absent and all three
reason-only final calls still succeeded. Capture: `baseline-pg.txt`, 15.686s.
The separate direct-resolver regression failed against that base in 15.328s:
expected `(False, 0)`, actual `(True, 0)` for stale flag/open-task count. Capture:
`primitive-regression-red.txt`. The original exploratory diagnostic in
`primitive-probe.txt` deliberately asserted and measured the old bad state; it
is not the green acceptance criterion.

Intermediate captures are retained. `first-green.txt` has four passing methods;
`expanded-tests.txt` has 15. `race-tests.txt` has 22 methods with one fixture
failure from an absent literal; the fixture now uses the existing
`notice.stale_escalated`, with no vocabulary expansion. The first 98-method
compatibility run exposed an actual enum/string comparison error in preparation:
the store still refused the write, but preparation had incorrectly passed an
in-flight notice. The comparison now uses the statespec enums' string values,
and a maintained test checks preparation itself for every in-flight state.
The next 100-method compatibility run passed in 109.601s. The added direct
`_open`-first control initially observed the wrong blocking backend; its corrected
capture passes and preserves the earlier failure. None of these intermediate
results is silently substituted for the final frozen-source run below.

The final finite selection contains 103 test methods: 29 new Holds review/direct
concurrency methods, 19 maintained Holds methods, 17 existing lifecycle methods,
18 existing stale-clock methods, two maintained reason-route methods and 18
predecessor notice-action-review methods. Subtests are not counted separately.
It covers same-target duplicate finals, changed targets and exact task sets,
queued-row identity changes despite equal counts, raw/recorded reasons, current
actor/key changes, post-wait expiry including changed-state refusal, missing and
cross-campus targets, actual insert association despite a prior matching stage,
atomic rollback on result mismatch, card-less task handling, both FK insertion
orders, two direct resolvers, both `_open` orders, unique open-task dedup and
transaction/isolation requirements. Existing folding, ending and reason guards
remain exercised rather than replaced with tests of an HTTP status alone.

Command:

```text
/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r6-holds-review-binding-2026-09-14/run.py --worker 4286 --compatibility
```

The runner checks all31 composed source hashes and both patches before loading.
It uses existing Python3.12.14/psycopg3.3.4, existing local PG18 image, owned worker
4286, loopback9787, 1GB/2CPU/256PID limits and label `r6-holds-review-binding`.
There is no pull/install/provider operation. It refuses occupied ownership or
port and performs label-checked cleanup. The inherited Starlette/httpx warning
is retained. Two early runner setup failures—wrong relative root, then Docker
socket access without escalation—are separate captures, not red product tests.
The authorized bounded Docker runs used narrow sandbox escalation.

## Review copy and unresolved boundaries

`CONTRACT.md` has the exact final wire shapes and appended identity precision.
The raw reason is its decoded string/codepoints, not JSON escape spelling.
Python3.12 supplies the recorded trimmed representation for discharge and notice
ending; stale resolution records the raw string. The following added factual
refusals require two independent D10 classifications; no founder authorship or
enactment is claimed:

- “This review cannot be used for this action. This attempt did not record the
  action. Review it again before confirming.”
- “No open escalation task is readable for this action in this campus.”
- “The task set changed. Read the current tasks before resolving this escalation.”
- “Escalation resolution requires one enclosing transaction.”
- “Escalation resolution requires READ COMMITTED isolation.”

The last two are primitive requirements; the HTTP review refuses unsupported
isolation before it can reach the second one. Generic ineligible review refusals
replace the prior route's state-specific hints; the maintained tests still
check all states, no mutation and current target results. This does not adopt
the old discharge claim that no notice can ever be sent afterward. Current
obligation disposition and future notice authority remain separate. No permanent
send prohibition is added, and the primitive's old surrounding prose is not a
new policy grant.

The terminal-hold defect remains an explicit full-platform dependency: the
maintained actual-PG witness still demonstrates terminal state with an unserved
audience and live notice. This delta does not change terminal/merge/proof law.
The direct stale correction prevents the demonstrated race; it does not fabricate
or backfill reconciliation of preexisting stale flags with no open tasks. Any
accepted legacy deployment requiring such repair needs its own truthful,
reviewed reconciliation. No existing-data absence claim is made.

No UI is changed; the actual Holds consumer still needs its selected Q6 native
review implementation and truthful copy. Empty rereads are not confirmation of
an uncertain earlier request. Durable navigation recovery, persisted full outer
review/actor history, historical receipt reconciliation, complete R3, full
oracle, reserved enactment and an independent door remain owed. READ COMMITTED
supported-writer ordering is the measured boundary; arbitrary privileged SQL,
schema migrations or a new future reopening/authority epoch are not silently
qualified. There is no maker SAFE verdict.

## Final frozen-source result

103 selected test methods passed in 111.382 seconds on Python3.12.14. The final capture verifies worker4286 absent after label-checked cleanup. A post-run check reverified all31 candidate sources, both patches and all21 frozen actual originals, and established the `_open` performer text remains identical. No required candidate edits followed this run.

Final capture `final-tests.txt`: `126e02c77f42077b0b298091f7e942a5f42a3beda5d050bb89e5c6c40ec9286c`.

Post-run `verification.json`: `1a9dc9d92d74912de9e95cc3d3ad40671f39a66273326b79f0e9ec6d3185eb06`.

This bounded maker work is complete and stopped pending two independent reviews and D10 classifications. Root retains the full-platform goal and consumer/R3/reconciliation/enactment dependencies.

Document-binding correction: after the implemented-scope clarification was appended to CONTRACT.md, verification.json was refreshed for that document only. Its current digest is `478b58162fcb0d06f0ceb2d2c58fc64b6a6c497271ea31b78dad266b2fd6ec45`; candidate source, patches and test capture are unchanged.
