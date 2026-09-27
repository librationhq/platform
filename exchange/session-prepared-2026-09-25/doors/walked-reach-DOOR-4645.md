*Landed copy: 17 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# DOOR 4645 — G-J3-e independent source and functional review

## Verdict and exact boundary

**SAFE for the scoped local source cure at `25dc69f71d4402d7a98899a92683f7039a46b3bd`, base `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.** I authored none of this unit. No blocking source finding was established. This is not an oracle, CI, security-assessment, production-delivery, formal E* admission, or ledger-GREEN verdict. The maker's future GREEN proposal, conditioned on admission and landing, also needs the separate CLI/platform disposition below before I can endorse it.

Read-only on source/canon; own temporary report/logs only. T2 cliff-adjacent review of task and event behavior, entirely fictional local fixtures. Assigned existing managed checkout `~/.codex/worktrees/platform-landing/Libration AI Platform`, branch `codex/walked-reach`, clean at initial and final inspection. No agents spawned; no fetch, gh, push, PR, merge, deploy, installation, new worktree, novel mutation/security probe, vault, .env or prohibited-lane read. No session status command. The explicitly commissioned full existing terminal module ran unchanged; its pre-existing checks are not new security/verifier work by this door.

Read the full maker report (retrieving truncated spans separately), the entire new test module, product diff and module header, generated map diff and journey header correction; Card first, START_HERE, Codex adapter, relevant THE_HANDOFF walls/doctrine; capability-ledger header and G-J3-e; testing doctrine §§1–5 and admissions; PR-18/19; only the named PR-25 section in the parent's evidence checkout. THE LAWS acknowledged. Source is evidence; I did not change canon.

Pins copied from my tool output:
```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/platform-landing/Libration AI Platform/1_Vision.md
```

## Source judgment

1. **Closure semantics and grain.** `derive_unreached` is unchanged from base. It continues reporting actual failed delivery; the writer separately omits persons with any `resolved_at IS NOT NULL` task at tenant + notice + member. Migration 0095's constraint requires that resolution to carry a nonblank human and reason, with 0107's visible-character constraints also in the existing schema. This follows PR-18/19, not a new transport receipt. Another notice or another person has a distinct obligation. Cases a and g demonstrate these controls, with g explicitly fixture-level.
2. **Stable lock and fresh snapshot.** Both writers lock the existing notice with FOR NO KEY UPDATE before task mutation. Existing task locks alone cannot cover zero matching task rows. For this pair, notice→task order is consistent. Each per-task transaction explicitly sets READ COMMITTED before queries; the closure query is a separate statement after the parent lock. Thus a resolver that commits while an opener waits is visible to the closure statement, even when the connection default is REPEATABLE READ. An opener winning first either leaves the existing open row unchanged or inserts one atomically; the later resolver closes it. The partial unique index remains a second concurrent-opening defense. Tests b, c, e and f exercise distinct relevant orderings; c was already green at base.
3. **Transaction contract and callers.** The opener now refuses both autocommit=False and non-IDLE autocommit sessions before derivation/writes. The resolver keeps its old autocommit=False refusal and adds non-IDLE refusal. This prevents savepoint nesting and inherited caller snapshots. The two production call sites I found and read are `worker._sweep` (worker `_connect` uses autocommit=True and tenant setup) and the guarded console escalation resolve route (`console_api._conn` autocommit=True). The route takes the resolver from the operator session. No current production caller needs a change. The ordinary affected tests passed. New case d measures opener refusal in an explicit transaction on an autocommit connection; the existing console test measures the resolver's autocommit=False refusal. I did not separately execute a new resolver non-IDLE-autocommit test; source review covers that new branch.
4. **Reduced-role compatibility, source conclusion only.** Migration 0116 already grants spine_app SELECT/INSERT/UPDATE on spine tables; therefore the new notice locking read requires no added privilege. Notice and task RLS policies key on current tenant (0003/0007), and the new queries carry tenant predicates; resolver join equates both notice and tenant. Existing assertions of session tenant remain. Runtime connections in these fixtures use postgres; the source and runtime checks must not be relayed as a new measured non-superuser lock/RLS proof. No privilege or policy was changed, and this review is not a security assessment.
5. **Refusal and missing parents.** The opener preserves derivation's refusal rows and scoped handling before task mutation. Its parent-lock fetch result is not explicitly checked; a valid derived row has a notice, and schema FK prevents a task without that parent. If the parent were removed or became unavailable between statements, insertion or later card lookup fails rather than committing an unsealed task. Resolver keeps its task CAS and separate missing/already-closed refusal, then refuses/rolls back if the notice card cannot be read. Named/missing/cross-tenant/second-resolve route tests pass. No silent successful closure was found. Deliberate corruption of these invariants was not newly injected.
6. **Atomicity.** Task insert and its opening staging row remain in one transaction; skipped closure obligations create neither. Resolution and its staging event remain in one transaction, and the existing per-act CAS prevents a second resolution event. Continue inside the transaction exits the context cleanly and bypasses the returned standing-task append. The new public witness reads folded events plus only NOT-folded staging, avoiding the maker's first fixture double count.
7. **Scope and cost.** Same-notice recipients serialize for each short transaction, including a check of a task already standing; other notice locks are independent. NO KEY UPDATE avoids conflict with ordinary FK KEY SHARE. This is not a throughput, starvation or performance-floor measurement. Other operations may also contend on a notice; the claim is the lock scope, not a campus-wide absence of contention.
8. **Historical rows deliberately remain.** If an earlier bug already left a resolved row plus a later open row, this code suppresses new openings but does not auto-close the old open row. It may remain in the queue and may page under existing paging rules. That is disclosed in the writer and maker report, is the PR-25 boundary, and does not block prevention of new duplicates. It MUST remain beside any capability claim; this is no historical cleanup/migration verdict.
9. **Truthful text and diff scope.** Four paths only: writer, new test module, dated append beneath journey 3's old gap, generated map inventory. The journey's original assertions are unchanged and still read only the apology queue in its sixth leg. The new correction points to the new focused witness and leaves admission separate. The writer crosses out its now-wrong old reopen claim and supplies the new scope, including historical residue. Immutable migration prose is historical, not newly endorsed. The maker separately identifies correction._reach_holds's older EVERY docstring versus its ANY implementation; I make no claim to cure that older text.

## Witness and fixture review

The public case a drives report, approve, human task resolve and queue HTTP routes; real worker beats; actual task/event/page seam records; then the ordinary published verifier in a separate process on route-served exports. It asserts preservation after three further beats, genuine failed transport still present, another person's existing task, and the same person's new-notice task/page. The model/transport/TSA are the existing fakes. A page row is not a real notification or human receipt. The exported ordinary CLI ending is not evidence that the entire product journey is complete; terminal itself is unconfigured in the red beat output, honestly reported.

Case b pauses only after the real derivation and uses public resolve; e/f pause only immediately before the real insert. They do not fake SQL answers. e/f release the first writer only after PostgreSQL reports a blocker or the competitor has actually completed; a completed future's exception is re-raised. Each thread result is consumed. Event waits are bounded (10/12s), DB statement/lock waits are bounded (10/8s), and futures use bounded result waits; finally always releases the paused thread before executor shutdown. Case c has a bounded two-party barrier. These are schedule witnesses, not proof against every conceivable schedule or workload.

Cleanup is registered before borrowed class acquisition: environment restored last; client then connection then own database closed through LIFO class cleanups, including partial setUpClass failure. This avoids inheriting/discovering LivingLoop's test class. Per-test connections register a cleanup before connect via an owned list; _authority and _skeptic register their temporary directories before generating content. No future remains after executor scope. New fixture notices are unique and history/queue checks are scoped to notice/person. The shared fixture and API login are deliberate; these cases do not exercise breaker-failure paths requiring LivingLoop.setUp's breaker reset. Full combined execution passed, demonstrating no observed contamination in that requested order, not a randomized-order proof. db_util.stop_db itself does not assert removal; my final Docker inspection supplies that missing resource witness.

## Independent red provenance

I first established exact final HEAD and empty git status. `git diff base c41670e7 -- packages/spine/notify/restore_reach.py` produced no output. Then I switched the clean checkout to detached `c41670e7d45219886858db59d3aaa63e4eff506e`, the tests-only commit. No product injection or patch was used. The first switch failed with sandbox `index.lock: Operation not permitted`; approved escalation succeeded. Initial test setup failed at Docker socket access, ran 0 tests, and is retained separately below: this is a sandbox permission error, not product red and not automatic-review rejection. Approved escalation then ran the actual red suite using only worker 4645 (port 10146).

Actual red command in the assigned checkout:
```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4645 python3 -m unittest packages.spine.tests.test_walked_reach -v
exit 1
Ran 7 tests in 16.759s
FAILED (failures=7)
```

Seven failures means six failing methods plus b's second failing subcase: a + b(False) + b(True) + d + e + f + g. c passed.
- a: repeated beat returned last_inch.opened=1 and page.high_need_pages=1 after human resolve.
- b both cases: queue contains the reopened resolved person after stale derivation.
- d: required ValueError not raised inside caller-owned transaction.
- e and f: two task rows rather than one.
- g: the returned new openings include the previously closed Wren in addition to newly owed Nadia.
- c: exactly-one-first-opening control green at baseline, never represented as red-first.

I restored `codex/walked-reach` at the exact final source and rechecked clean state before final tests.

## Final validation and counts

Final command in the assigned checkout, existing dependencies, worker 4645:
```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4645 python3 -m unittest packages.spine.tests.test_walked_reach packages.spine.tests.test_restore_reach packages.spine.tests.test_console_escalations packages.spine.tests.test_paging packages.spine.tests.test_journey_3_recipient_guided packages.spine.tests.test_terminal_organ -v
exit 0
Ran 80 tests in 112.127s
OK
```

Each line below refers to that complete combined invocation at `25dc69f71d4402d7a98899a92683f7039a46b3bd`; counts extracted by module from its verbose test lines, not asserted from recollection:
- test_walked_reach GREEN — packages.spine.tests.test_walked_reach: 7 tests.
- test_restore_reach GREEN — packages.spine.tests.test_restore_reach: 16 tests.
- test_console_escalations GREEN — packages.spine.tests.test_console_escalations: 16 tests.
- test_paging GREEN — packages.spine.tests.test_paging: 12 tests.
- test_journey_3_recipient_guided GREEN — packages.spine.tests.test_journey_3_recipient_guided: 1 test.
- test_terminal_organ GREEN — packages.spine.tests.test_terminal_organ: 28 tests.

7 + 16 + 16 + 12 + 1 + 28 = 80. Full output retained below. The deprecation warning about httpx is not a failure; no dependency was installed. Architecture map regeneration, all five deterministic check_landing checks over exact base→final, and git diff --check passed. No whole oracle or CI was run.

## Proposed E* and ledger disposition, not an edit

Recommend this exact method for a **dated §2 admission**:
`packages/spine/tests/test_walked_reach.py::WalkedReach::test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page`.

It qualifies both by the public report/approve/resolve/beat→stored queue record read back via its own public reader, and by the route-served export's published-verifier ending. The queue/history establishes the narrow walked-reach capability; the CLI separately establishes the exported ordinary record. Both are real dependencies of this exact method. This report does not silently strip off the CLI dependency or convert its platform limits to a pass.

No admission is made for b–g. They remain named regression/preservation controls for the recorded failure modes, including g's deliberate delivery seating, not new public E* journeys. No carve-out automatically claimed. No formal SIGNAL/S2 or mutation-based KEEP/DELETE disposition is established, since no mutation run against current E* was commissioned or executed. Maker chronology distinguishes the initial witnesses from separately added f/g before final cure commit; my independently replayed red proves those final test bytes fail on unchanged baseline, not that I witnessed the maker's earlier editing clock.

The reviewed ledger row is RED and remains unchanged by this review: no landing or ledger edit occurred. After source landing, the narrow capability is built and witnessed locally; **recommend AMBER until the separate admission/tracked evidence and applicable CLI-platform qualification are settled**. A GREEN recommendation must be a separately reviewed record naming the qualifying E* or carve-out witness and its platform basis, not this maker's proposal alone.

Preserve the ledger header exactly in substance: the general law says a door's could-not-verify keeps a row AMBER. The old HEDGED list is now empty because door 4579 verified specified witnesses at OpenSSL 3.0.13 on Ubuntu 24.04 under amd64 emulation, while its provenance residues remain. That record did not run this new module/method. Its qualifications include the runner readme's package string, no CI process printing its own OpenSSL, amd64 emulation on arm64, and byte-equality of the Python build to CI's tool-cache copy unverified. I have read those qualifications in the current ledger header, not independently re-executed door 4579. **I could not verify this new method on CI's interpreter/OpenSSL/platform; my local Python 3.14.3 / OpenSSL 3.6.3 pass is not that measurement.** Do not silently inherit a 4579 pass for an unrun witness or discard the general rule because static HEDGED is empty.

Proposed mechanism cell remains maker's exact narrow set:
`packages.spine.notify.restore_reach::open_restore_reach_tasks; packages.spine.notify.restore_reach::resolve_restore_reach_task; organ:last_inch`.
Floor remains `n/a`; evidence must become a tracked report, not this temporary path. Capability language must retain: human claim, not transport receipt; tenant/person/notice grain; pre-existing duplicate-open-row residue; fake model/transport/TSA; seam pages; named concurrency controls; local-only platform witness. Main ledger unchanged.

## Could not verify and limitations

- No full local oracle, CI, production or real notification delivery; no new OpenSSL-platform reproduction, no security assessment, no new proof fault injection.
- No newly executed reduced-role happy-path lock transaction; compatibility is source review against existing grants/RLS, not a runtime proof.
- No arbitrary-order/long-soak/concurrency performance or every-schedule guarantee. Lock strategy is notice-wide within each short transaction, with no new production timeout or retry machinery.
- Existing historical duplicate tasks remain possible and visible. No migration/cleanup was requested or performed.
- Formal E* admission and ledger status change are separate records for the accountable hand; no S2 claim.
- Cost/token telemetry unavailable; cost unavailable, not zero. Clock observed by clock tool: 2026-09-27 23:27:54 UTC (2026-09-28 in Asia/Kolkata). Test durations are per invocation, not total review wall time.

## Owned resource closure and final source

The executed red and green test processes, and the initial denied setup process, completed; no test process was left running by this door. Dedicated worker was 4645 only. Final docker inspect exit 1:
```text
[]
error: no such object: spine-intake-test-pg-4645
```
This confirms own container absent; no assertion about other workers. Source status returned no output. Final identity:
```text
25dc69f71d4402d7a98899a92683f7039a46b3bd
codex/walked-reach
```
Final source digests independently measured:
```text
352543434b152dd20dd2205cc620874b9d007a8bced108ad842e0554e2c2dc46  packages/spine/notify/restore_reach.py
c6d20f5666604d4460f77b3f4526586ef0eb4a1e75d5414e4cb0a3f1feea1702  packages/spine/tests/test_walked_reach.py
021ea45e202ef3754845b4b7ba17d6a288b2f2de8b1e74a8b4ed5f731cdca772  packages/spine/tests/test_journey_3_recipient_guided.py
f84c94da57b1328ef9ceef72714102265e7729a3a04dacdc6fc3babff4a6ec0f  ARCHITECTURE_MAP.md
```

Explicit stop: this report completes my delegated local review. Parent owns adjudication/admission and any later landing ceremony; no further source or external action is armed by this door.

## Retained actual outputs

### Initial sandbox-only setup failure (not product red)

```text
setUpClass (packages.spine.tests.test_walked_reach.WalkedReach) ... ERROR

======================================================================
ERROR: setUpClass (packages.spine.tests.test_walked_reach.WalkedReach)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 45, in setUpClass
    loop.LivingLoop.setUpClass.__func__(cls)
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_living_loop.py", line 405, in setUpClass
    db_util.start_db()
    ~~~~~~~~~~~~~~~~^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/db_util.py", line 65, in start_db
    raise RuntimeError(f"container start failed: {r.stderr.decode()}")
RuntimeError: container start failed: permission denied while trying to connect to the docker API at unix://~/.docker/run/docker.sock


----------------------------------------------------------------------
Ran 0 tests in 0.465s

FAILED (errors=1)
```

### Executed baseline red

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page (packages.spine.tests.test_walked_reach.WalkedReach.test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page) ... FAIL
test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) ... 
  test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=False) ... FAIL
  test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=True) ... FAIL
test_c_concurrent_first_sweeps_open_only_once (packages.spine.tests.test_walked_reach.WalkedReach.test_c_concurrent_first_sweeps_open_only_once) ... ok
test_d_caller_owned_transactions_are_refused_before_any_write (packages.spine.tests.test_walked_reach.WalkedReach.test_d_caller_owned_transactions_are_refused_before_any_write) ... FAIL
test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep) ... FAIL
test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep) ... FAIL
test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task (packages.spine.tests.test_walked_reach.WalkedReach.test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task)
Fixture-level person grain: a notice-wide closure predicate would ... FAIL

======================================================================
FAIL: test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page (packages.spine.tests.test_walked_reach.WalkedReach.test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 134, in test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page
    self.assertEqual(beat["last_inch"]["opened"], 0, beat)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1 != 0 : {'errors': {}, 'understanding': {'understood': 0, 'recovered': 0, 'drafted': 0, 'to_a_human': 0, 'failures': []}, 'lifecycle': {'expired': 0}, 'dispatch': {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}, 'last_inch': {'opened': 1, 'standing': 1, 'refused': 0}, 'chain': {'sealed': 3, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'}, 'terminal': {'unconfigured': 'sign + trusted_ca_pem (the anchor, and the authority the export is verified against)'}, 'ratified': {'routed': 0, 'drafted': 0, 'unclaimed': 0, 'failures': []}, 'workorder': {'drafted': 0, 'in_flight': 0, 'push_failed': 0, 'elevated_withheld': 0, 'stranded': 0, 'failures': []}, 'stale': {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0, 'routed_tasks': 0}, 'page': {'stale_pages': 0, 'pages_sent': 0, 'quarantine_pages': 0, 'high_need_pages': 1, 'reason': 'window_open'}}

======================================================================
FAIL: test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=False)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 219, in test_b_a_resolve_after_derivation_is_seen_at_write_time
    self.assertEqual(self._queue(notice), [],
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
                     "stale derivation recreated the resolved task")
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: [{'task_id': '17108988-00d8-4e4e-84f1-c286[300 chars]ed'}] != []

First list contains 1 additional elements.
First extra element 0:
{'task_id': '17108988-00d8-4e4e-84f1-c286bee61ea0', 'member_ref': 'loop-wren', 'notice_id': '5445a1c7-6cc8-4ffb-b702-3778478bb450', 'reason': 'channel_failed', 'high_need': True, 'opened_at': '2026-09-27T23:25:44.892338Z', 'notice_owner_ref': 'seat-loop-desk', 'notice_urgency': None, 'notice_harm_correction': False, 'notice_state': 'approved'}

+ []
- [{'high_need': True,
-   'member_ref': 'loop-wren',
-   'notice_harm_correction': False,
-   'notice_id': '5445a1c7-6cc8-4ffb-b702-3778478bb450',
-   'notice_owner_ref': 'seat-loop-desk',
-   'notice_state': 'approved',
-   'notice_urgency': None,
-   'opened_at': '2026-09-27T23:25:44.892338Z',
-   'reason': 'channel_failed',
-   'task_id': '17108988-00d8-4e4e-84f1-c286bee61ea0'}] : stale derivation recreated the resolved task

======================================================================
FAIL: test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=True)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 219, in test_b_a_resolve_after_derivation_is_seen_at_write_time
    self.assertEqual(self._queue(notice), [],
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
                     "stale derivation recreated the resolved task")
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: [{'task_id': 'a12ca647-86f3-40c6-84af-1a79[300 chars]ed'}] != []

First list contains 1 additional elements.
First extra element 0:
{'task_id': 'a12ca647-86f3-40c6-84af-1a79b5c545c7', 'member_ref': 'loop-wren', 'notice_id': '8848301d-2f38-4f77-aa75-d2014b36574e', 'reason': 'channel_failed', 'high_need': True, 'opened_at': '2026-09-27T23:25:44.982100Z', 'notice_owner_ref': 'seat-loop-desk', 'notice_urgency': None, 'notice_harm_correction': False, 'notice_state': 'approved'}

+ []
- [{'high_need': True,
-   'member_ref': 'loop-wren',
-   'notice_harm_correction': False,
-   'notice_id': '8848301d-2f38-4f77-aa75-d2014b36574e',
-   'notice_owner_ref': 'seat-loop-desk',
-   'notice_state': 'approved',
-   'notice_urgency': None,
-   'opened_at': '2026-09-27T23:25:44.982100Z',
-   'reason': 'channel_failed',
-   'task_id': 'a12ca647-86f3-40c6-84af-1a79b5c545c7'}] : stale derivation recreated the resolved task

======================================================================
FAIL: test_d_caller_owned_transactions_are_refused_before_any_write (packages.spine.tests.test_walked_reach.WalkedReach.test_d_caller_owned_transactions_are_refused_before_any_write)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 248, in test_d_caller_owned_transactions_are_refused_before_any_write
    with self.assertRaisesRegex(ValueError, "AUTOCOMMIT.*idle|idle.*AUTOCOMMIT"):
         ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: ValueError not raised

======================================================================
FAIL: test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 254, in test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep
    self._insert_resolve_race(previously_open=False)
    ~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 320, in _insert_resolve_race
    self.assertEqual(len(tasks), 1, "a first-insert race recreated the task")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 2 != 1 : a first-insert race recreated the task

======================================================================
FAIL: test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 257, in test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep
    self._insert_resolve_race(previously_open=True)
    ~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 320, in _insert_resolve_race
    self.assertEqual(len(tasks), 1, "a first-insert race recreated the task")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 2 != 1 : a first-insert race recreated the task

======================================================================
FAIL: test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task (packages.spine.tests.test_walked_reach.WalkedReach.test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task)
Fixture-level person grain: a notice-wide closure predicate would
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 340, in test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task
    self.assertEqual({r["member_ref"] for r in opened if r["opened"]},
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                     {NADIA}, "closure crossed the person boundary")
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Items in the first set but not the second:
'loop-wren' : closure crossed the person boundary

----------------------------------------------------------------------
Ran 7 tests in 16.759s

FAILED (failures=7)
```

### Final six-module green

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page (packages.spine.tests.test_walked_reach.WalkedReach.test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page) ... ok
test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) ... ok
test_c_concurrent_first_sweeps_open_only_once (packages.spine.tests.test_walked_reach.WalkedReach.test_c_concurrent_first_sweeps_open_only_once) ... ok
test_d_caller_owned_transactions_are_refused_before_any_write (packages.spine.tests.test_walked_reach.WalkedReach.test_d_caller_owned_transactions_are_refused_before_any_write) ... ok
test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep) ... ok
test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep) ... ok
test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task (packages.spine.tests.test_walked_reach.WalkedReach.test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task)
Fixture-level person grain: a notice-wide closure predicate would ... ok
test_HIGH_NEED_is_the_DECLARED_class_and_R6_PINS_it (packages.spine.tests.test_restore_reach.RestoreReach.test_HIGH_NEED_is_the_DECLARED_class_and_R6_PINS_it)
**FOUNDER RULING R6, FLAG 6 (2026-08-12):** *"high_need == ... ok
test_ONE_GHOST_NOTICE_DOES_NOT_DENY_THE_WHOLE_CAMPUS_SWEEP (packages.spine.tests.test_restore_reach.RestoreReach.test_ONE_GHOST_NOTICE_DOES_NOT_DENY_THE_WHOLE_CAMPUS_SWEEP)
**P2-2 — THE NEVER-DROP MODULE COULD DROP EVERYONE AT ONCE** ... ok
test_a_GHOST_recipient_REFUSES_rather_than_marking_them_ORDINARY (packages.spine.tests.test_restore_reach.RestoreReach.test_a_GHOST_recipient_REFUSES_rather_than_marking_them_ORDINARY)
A delivery row for someone the notice's SEALED snapshot never ... ok
test_a_NON_IMMEDIATE_ruling_REFUSES_because_nothing_can_honor_it (packages.spine.tests.test_restore_reach.RestoreReach.test_a_NON_IMMEDIATE_ruling_REFUSES_because_nothing_can_honor_it)
The two behaviour rows are read, not decoration. There is no ... ok
test_a_REACHED_person_is_NEVER_tasked_and_reach_is_PER_PERSON (packages.spine.tests.test_restore_reach.RestoreReach.test_a_REACHED_person_is_NEVER_tasked_and_reach_is_PER_PERSON)
`gateway-accepted-or-better` is the bar (ARCHITECTURE.md:803), ... ok
test_a_WIRE_REFUSED_send_opens_the_task_with_NO_CLOCK (packages.spine.tests.test_restore_reach.RestoreReach.test_a_WIRE_REFUSED_send_opens_the_task_with_NO_CLOCK)
**FOUNDER RULING R6, FLAG 2 (2026-08-12):** *"a wire-refused ... ok
test_an_UNKNOWN_suppression_reason_REFUSES_rather_than_guessing (packages.spine.tests.test_restore_reach.RestoreReach.test_an_UNKNOWN_suppression_reason_REFUSES_rather_than_guessing)
A fourth suppression word would be a canon question, and ... ok
test_an_UNSEEDED_timeout_REFUSES_and_never_defaults (packages.spine.tests.test_restore_reach.RestoreReach.test_an_UNSEEDED_timeout_REFUSES_and_never_defaults)
D6's lesson, kept: *"a missing policy row is a broken schema ... ok
test_the_CLOCK_SPLITS_BY_NEED_earliest_for_HIGH_NEED (packages.spine.tests.test_restore_reach.RestoreReach.test_the_CLOCK_SPLITS_BY_NEED_earliest_for_HIGH_NEED)
**FOUNDER RULING R5 (frontier council, 2026-08-12), both legs:** ... ok
test_the_FOUR_RATIFIED_ROWS_carry_the_FOUNDERS_hand (packages.spine.tests.test_restore_reach.RestoreReach.test_the_FOUR_RATIFIED_ROWS_carry_the_FOUNDERS_hand)
His slate, as rows. A value nobody ratified is a value nobody ... ok
test_the_HIGH_NEED_person_is_MARKED_and_the_others_are_NOT (packages.spine.tests.test_restore_reach.RestoreReach.test_the_HIGH_NEED_person_is_MARKED_and_the_others_are_NOT)
The founder's fourth clause: an unreached high-need person ... ok
test_the_SUPPRESSED_endpoints_obligation_SURVIVES (packages.spine.tests.test_restore_reach.RestoreReach.test_the_SUPPRESSED_endpoints_obligation_SURVIVES)
Canon's endpoint-invalidation law (ARCHITECTURE.md:462-475): ... ok
test_the_TASK_OPENING_SEALS_the_ratified_word (packages.spine.tests.test_restore_reach.RestoreReach.test_the_TASK_OPENING_SEALS_the_ratified_word)
**FOUNDER RULING R6, FLAG 3 (2026-08-12):** *"task-opening ... ok
test_the_TIMEOUT_EDGE_ITSELF_is_INCLUSIVE (packages.spine.tests.test_restore_reach.RestoreReach.test_the_TIMEOUT_EDGE_ITSELF_is_INCLUSIVE)
The boundary is `<=`, and WALL-CLOCK DRIFT CANNOT WITNESS IT: ... ok
test_the_TIMEOUT_is_a_BOUNDARY_and_it_is_PER_CHANNEL (packages.spine.tests.test_restore_reach.RestoreReach.test_the_TIMEOUT_is_a_BOUNDARY_and_it_is_PER_CHANNEL)
The founder's ratified email window, both sides of it — and ... ok
test_the_task_opens_ONCE_and_the_sweep_may_RE_RUN (packages.spine.tests.test_restore_reach.RestoreReach.test_the_task_opens_ONCE_and_the_sweep_may_RE_RUN)
A sweep runs on a cadence; a cadence is not a change. One OPEN ... ok
test_NO_OTHER_CAMPUSS_person_or_owner_LEAKS_onto_this_seat (packages.spine.tests.test_console_escalations.Escalations.test_NO_OTHER_CAMPUSS_person_or_owner_LEAKS_onto_this_seat)
**F1 — THE LOAD-BEARING ISOLATION PROOF, on the ONE console read ... ok
test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_CLOSE_A_TASK (packages.spine.tests.test_console_escalations.Escalations.test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_CLOSE_A_TASK)
No cookie → the acting-plane guard's flat 401, before the body ... ok
test_a_BLANK_reason_refuses_422_and_the_task_STAYS_OPEN (packages.spine.tests.test_console_escalations.Escalations.test_a_BLANK_reason_refuses_422_and_the_task_STAYS_OPEN)
A walk with no account of itself. `Field(min_length=1)` refuses ... ok
test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT (packages.spine.tests.test_console_escalations.Escalations.test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT)
The whole point of the arc: the unreached HIGH-NEED person the ... ok
test_a_MISSING_or_CROSS_TENANT_task_is_the_FLAT_404 (packages.spine.tests.test_console_escalations.Escalations.test_a_MISSING_or_CROSS_TENANT_task_is_the_FLAT_404)
A fabricated id and a task belonging to ANOTHER CAMPUS answer ONE ... ok
test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person (packages.spine.tests.test_console_escalations.Escalations.test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person)
**THE CAS, AND THE VANISH RACE NAMED.** `resolved_at IS NULL` is ... ok
test_a_SIGNED_IN_seat_SEES_the_last_inch (packages.spine.tests.test_console_escalations.Escalations.test_a_SIGNED_IN_seat_SEES_the_last_inch)
THE POSITIVE CONTROL, and it is load-bearing: a route that ... ok
test_a_body_that_NAMES_A_RESOLVER_is_REFUSED_not_reinterpreted (packages.spine.tests.test_console_escalations.Escalations.test_a_body_that_NAMES_A_RESOLVER_is_REFUSED_not_reinterpreted)
The house posture, third statement of it (`WithdrawIn`, ... ok
test_an_ORPHAN_NOTICE_task_SURVIVES_the_read_rather_than_DROPPING (packages.spine.tests.test_console_escalations.Escalations.test_an_ORPHAN_NOTICE_task_SURVIVES_the_read_rather_than_DROPPING)
**F3 — THE LEFT JOIN, WITNESSED.** `_OPEN` LEFT-joins `spine.notices` ... ok
test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY (packages.spine.tests.test_console_escalations.Escalations.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY)
~~"`restore_reach_tasks` is FORCE-RLS: on a connection whose ... ok
test_spine_console_reader_is_DENIED_on_the_task_tables (packages.spine.tests.test_console_escalations.Escalations.test_spine_console_reader_is_DENIED_on_the_task_tables)
THE MEASURED REFUSAL, recorded as a live assertion rather than a ... ok
test_the_JOINS_OWN_TENANT_LEG_refuses_a_CROSS_TENANT_notice (packages.spine.tests.test_console_escalations.Escalations.test_the_JOINS_OWN_TENANT_LEG_refuses_a_CROSS_TENANT_notice)
**THE BELT'S SECOND LEG, WITNESSED ALONE (the re-door's escalation ... ok
test_the_SCHEMA_refuses_a_close_with_NO_HUMAN_behind_it (packages.spine.tests.test_console_escalations.Escalations.test_the_SCHEMA_refuses_a_close_with_NO_HUMAN_behind_it)
**0095's `restore_reach_resolved_together`.** `_end_notice` ... ok
test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION (packages.spine.tests.test_console_escalations.Escalations.test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION)
**ARC-β DOOR P2-1, CURED RATHER THAN COMMENTED.** That docket says ... ok
test_the_read_carries_the_NOTICES_OWN_CONTEXT_from_the_record (packages.spine.tests.test_console_escalations.Escalations.test_the_read_carries_the_NOTICES_OWN_CONTEXT_from_the_record)
Nothing invented: the notice's own owner and state travel from ... ok
test_the_route_REFUSES_without_a_session_and_the_401_NAMES_NOBODY (packages.spine.tests.test_console_escalations.Escalations.test_the_route_REFUSES_without_a_session_and_the_401_NAMES_NOBODY)
**R3 — THE ONE CONSOLE READ THAT NAMES A PERSON NOW SITS BEHIND ... ok
test_a_after_hours_a_breach_pages_the_oncall (packages.spine.tests.test_paging.PageLane.test_a_after_hours_a_breach_pages_the_oncall)
The 2:14 AM gas leak, carried the last inch: the floor's task ... ok
test_b_one_page_per_subject_never_a_second (packages.spine.tests.test_paging.PageLane.test_b_one_page_per_subject_never_a_second)
Re-sweeping an already-paged breach sends nothing: telling the ... ok
test_c_business_hours_send_nothing_and_say_why (packages.spine.tests.test_paging.PageLane.test_c_business_hours_send_nothing_and_say_why)
During the window the campus watches itself — the sending arms ... ok
test_d_unconfigured_oncall_reports_itself (packages.spine.tests.test_paging.PageLane.test_d_unconfigured_oncall_reports_itself)
A campus with no on-call row gets an honest gap in every beat ... ok
test_e_acknowledgment_is_a_named_humans_act (packages.spine.tests.test_paging.PageLane.test_e_acknowledgment_is_a_named_humans_act)
The on-call answers BY NAME; an unnamed or doubled answer is ... ok
test_f_the_stale_arm_is_window_blind_and_seals_once (packages.spine.tests.test_paging.PageLane.test_f_the_stale_arm_is_window_blind_and_seals_once)
A page unanswered past its clock seals `page.stale_escalated` ... ok
test_g_a_fold_quarantined_row_pages_and_fills_the_reserved_seam (packages.spine.tests.test_paging.PageLane.test_g_a_fold_quarantined_row_pages_and_fills_the_reserved_seam)
The F5 owed pager: a quarantined seal pages the on-call and ... ok
test_h_the_fold_accepts_all_three_ratified_words (packages.spine.tests.test_paging.PageLane.test_h_the_fold_accepts_all_three_ratified_words)
End to end into the chain: the three words fold — the human ... ok
test_i_a_rebreached_subject_pages_anew (packages.spine.tests.test_paging.PageLane.test_i_a_rebreached_subject_pages_anew)
Resolve the task, let the same card breach again: a NEW task ... ok
test_j_the_beat_carries_the_page_organ (packages.spine.tests.test_paging.PageLane.test_j_the_beat_carries_the_page_organ)
The worker's beat runs the lane behind the window seam, and an ... ok
test_k_an_unreached_high_need_member_pages_the_oncall (packages.spine.tests.test_paging.PageLane.test_k_an_unreached_high_need_member_pages_the_oncall)
His 'Both, staged' ruling (2026-08-28), the on-call leg: the ... ok
test_l_only_the_open_high_need_class_pages (packages.spine.tests.test_paging.PageLane.test_l_only_the_open_high_need_class_pages)
A resolved task and a non-high-need task page nothing — and ... ok
test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them (packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them) ... ok
test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card)
Door 4470 A4: `_real_state` reads four clauses off the rows, and ... ok
test_a_CONFESSION_served_BEFORE_the_REOPEN_does_not_RETURN_the_card (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_CONFESSION_served_BEFORE_the_REOPEN_does_not_RETURN_the_card)
F1b: the statespec's guard is true the moment a card is reopened ... ok
test_a_FLIPPED_BYTE_holds_a_RETURNING_card_and_stages_NO_WORD (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_FLIPPED_BYTE_holds_a_RETURNING_card_and_stages_NO_WORD)
F7a — X-11 for the return: every `card.reterminalized` commits ... ok
test_a_FLIPPED_BYTE_holds_a_card_going_BACK_TO_TRIAGE_and_stages_NO_WORD (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_FLIPPED_BYTE_holds_a_card_going_BACK_TO_TRIAGE_and_stages_NO_WORD)
F7a's sibling for the other return (door 4611 A1): the verdict ... ok
test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer) ... ok
test_a_HELD_card_is_NOT_RE_ANCHORED_beat_after_beat (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_HELD_card_is_NOT_RE_ANCHORED_beat_after_beat)
Door 4470 A3: a card held at the terminal earned a new permanent ... ok
test_a_HOLD_carries_ONLY_ITS_OWN_LINES_and_a_STRAY_ROW_is_REPORTED (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_HOLD_carries_ONLY_ITS_OWN_LINES_and_a_STRAY_ROW_is_REPORTED)
Door 4481 A2, against the any-verifies verifier's line shapes ... ok
test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_PENDING_RECALL_completes_and_the_card_RESTS_with_NO_SMS_SEAM)
Door 4613's D5 and A3 (F6 on a campus with no SMS seam): the ... ok
test_a_REWRITTEN_TAIL_EVENT_with_its_leaf_HOLDS_at_merkle (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_REWRITTEN_TAIL_EVENT_with_its_leaf_HOLDS_at_merkle)
Door 4470 A1's second leg (`launder.terminal`): the card's event ... ok
test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS)
Door 4481 A5: with no checkpoint over the card's root the seal's ... ok
test_a_SECOND_CONFESSION_approved_in_the_EXPORT_WINDOW_holds_at_guard (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_SECOND_CONFESSION_approved_in_the_EXPORT_WINDOW_holds_at_guard)
F4a: the organ picks its returning cards, then spends seconds on ... ok
test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY)
Ruling 118, witnesses (a), (b) and the ruling's scope (F2–F5, ... ok
test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH)
Ruling 118, witnesses (c) and (d) (F1, F3, F6, F8, F9). A named ... ok
test_a_card_reopened_at_PENDING_PROOF_returns_THERE_then_SEALS_after (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_card_reopened_at_PENDING_PROOF_returns_THERE_then_SEALS_after)
F7c: §5.9's reopen row includes `resolved_pending_proof`, and the ... ok
test_a_confession_ended_BEFORE_the_REOPEN_its_harmed_UNREACHED_holds_the_return (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_confession_ended_BEFORE_the_REOPEN_its_harmed_UNREACHED_holds_the_return)
B4 (door 4525's second re-check, its E7): a confession that ended ... ok
test_a_confession_whose_HARMED_SET_cannot_be_READ_holds_the_return (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_confession_whose_HARMED_SET_cannot_be_READ_holds_the_return)
C7 (door 4525 B1's family): the return reads each harmed ... ok
test_a_correction_STAGED_after_the_FOLD_holds_the_return_that_BEAT (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_correction_STAGED_after_the_FOLD_holds_the_return_that_BEAT)
A6 (door 4525's re-check, `RC.test_r5_staged_window`): the chain ... ok
test_a_correction_sealed_BEFORE_the_REOPEN_and_never_CONFESSED_holds_the_return (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_correction_sealed_BEFORE_the_REOPEN_and_never_CONFESSED_holds_the_return)
B3 (door 4525's re-check, its D4 shape): the harm found after the ... ok
test_a_correction_the_record_CANNOT_READ_holds_the_return_and_raises_NOTHING (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_correction_the_record_CANNOT_READ_holds_the_return_and_raises_NOTHING)
A11 + A11b (door 4525's second re-check): two corrections the ... ok
test_a_harmed_resident_NEVER_SENT_at_the_sweepers_EXPIRY_holds_the_return_IN_WORDS (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_harmed_resident_NEVER_SENT_at_the_sweepers_EXPIRY_holds_the_return_IN_WORDS)
C2 + C3 (door 4525's B1 by the sweeper, and its could-not-verify ... ok
test_a_harmed_resident_the_machine_will_NEVER_TASK_holds_as_NO_LAST_INCH (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_a_harmed_resident_the_machine_will_NEVER_TASK_holds_as_NO_LAST_INCH)
A10 (door 4525's re-check): `unreached` says the machine is still ... ok
test_an_OPEN_CLOCK_keeps_the_card_ACTIVE_until_a_human_answers_it (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_an_OPEN_CLOCK_keeps_the_card_ACTIVE_until_a_human_answers_it) ... ok
test_an_UNTIED_confession_its_harmed_UNREACHED_holds_the_return (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_an_UNTIED_confession_its_harmed_UNREACHED_holds_the_return)
§11.1 E-d: a harm_correction notice with no tie to a sealed ... ok
test_only_a_card_reopened_from_CLOSED_NOT_CAMPUS_goes_BACK_TO_TRIAGE (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_only_a_card_reopened_from_CLOSED_NOT_CAMPUS_goes_BACK_TO_TRIAGE)
Door 4611 A2 and A10: G-4's reporter-facing branch is ... ok
test_the_ANCHOR_REFUSED_after_the_SEAL_keeps_RESOLVED_and_NAMES_it (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_the_ANCHOR_REFUSED_after_the_SEAL_keeps_RESOLVED_and_NAMES_it)
F8 (door 4465 A1's shape in organ 10): the card seals, and the ... ok
test_the_CARDS_OWN_TOKEN_flipped_HOLDS_it_and_ANCHORS_NOTHING (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_the_CARDS_OWN_TOKEN_flipped_HOLDS_it_and_ANCHORS_NOTHING)
Door 4470 A1: the flipped byte is in the FINALIZING card's own ... ok
test_the_RETURNS_to_the_CLOSED_BASES_and_the_OVERLAY_clause (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_the_RETURNS_to_the_CLOSED_BASES_and_the_OVERLAY_clause)
Door 4525's could-not-verify drive. A card reopened from ... ok
test_the_SEAL_names_only_a_checkpoint_that_VERIFIES_in_either_order (packages.spine.tests.test_terminal_organ.TheTerminalHolds.test_the_SEAL_names_only_a_checkpoint_that_VERIFIES_in_either_order)
Door 4481 A1: the seal named the NEWEST checkpoint over the ... ok

----------------------------------------------------------------------
Ran 80 tests in 112.127s

OK
```

### Architecture regeneration

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

### All five deterministic landing checks

```text
check_landing: base ac26388c7d81  head 25dc69f71d44  4 commit(s)  4 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 4 commit(s), parsed by `git interpret-trailers --parse`
  · 25dc69f declares: unattended · rulings 89 99 100 · PR-18 PR-19 · maker preparation; inde
  · c41670e declares: unattended · rulings 89 99 100 · PR-18 PR-19 · maker preparation; inde
  · 1f6588a declares: unattended · rulings 89 99 100 · PR-18 PR-19 · maker preparation; inde
  · a71a9b0 declares: unattended · rulings 89 99 100 · PR-18 PR-19 · maker preparation; inde
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 416 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```
