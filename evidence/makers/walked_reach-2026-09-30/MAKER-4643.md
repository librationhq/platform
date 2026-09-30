*Transformed at landing (door 4708's A4; PR-154 (2)): after copy-report.py made this copy, maker 4715's script copy_all.py prefixed 5 line(s) of the form `<64 hex digits>  <path>` (the digest-claim shape that evals/check_landing.py's check 4 reads as a claim about the landing's own tree) with `[sha256 line, transformed at landing]` followed by one space, and wrote this paragraph; nothing else differs from copy-report.py's output. The original is `exchange/session-prepared-2026-09-25/makers/walked-reach-MAKER-4643.md` on the branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`, sha256 aed4d3e94c00a696e99bbeafbd2be052a0d73820ae93b6eadf15e8350ec66a0f.*

*Landed copy: 15 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4643 — G-J3-e local preparation

## 1. Result and boundary

Local source preparation is complete at `25dc69f71d4402d7a98899a92683f7039a46b3bd` on `codex/walked-reach`, based on exact `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. No push, PR, merge, deploy, fetch, gh call, remote status command, independent approval or whole-oracle claim. This is the maker's evidence, not the checker verdict. Parent and a separate checker own admission and landing.

Declared before editing: **T2, cliff-adjacent** existing reach/closure and task/event creation, fictional sandbox only. No actual messages, person-data, transport-state invention, channel-clock movement, classification/policy change, permission widening, new schema or migration edit. No spawned agents. Parent applied investigate; no second skill setup was run. Own database identity was worker **4643**, container `spine-intake-test-pg-4643`, port **10144** (5501 + 4643). It is absent after cleanup.

Assigned checkout was clean at `dbbe5a2910bf7052ad40ffe2287202649668c6ab` on `codex/process-export-witness`; a new branch was created from the instructed base, preserving that old branch. Required managed-checkout and Docker operations used tool-approved escalation; no auto-review denial occurred. A nonessential process-list read was denied by the sandbox and was not escalated; completed tool sessions and their logs supplied run status.

Pins, pasted from tool output:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
[sha256 line, transformed at landing] 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

## 2. Failure model and relevant recorded decisions

`derive_unreached` reads actual delivery projections. After human closure, the failed projection correctly remains failed. The writer's former docstring and immutable 0091 migration explicitly treat resolution as freeing the partial unique index's OPEN slot. A subsequent sweep therefore inserts another task and stages another `restore_reach.opened`; paging arm 3 sees the new high-need task and writes another page. The public red run measured exactly `last_inch.opened=1` and `page.high_need_pages=1` after the named console resolve.

PR-18 sets the bar at resolved by a named human. PR-19 makes ANY such resolution terminal at person + notice grain. `correction._reach_holds` already reads `bool_or(resolved_at IS NOT NULL)` per tenant/notice/person. The cure applies that existing reading to task opening; it does not recast the human's claim as a transport receipt. `ARCHITECTURE.md` last-inch and guard-terminal sections, read-only migrations 0091/0095, capability ledger G-J3-e/header, testing doctrine §§1–5 and admission appends, paging's third arm, worker caller and the named tests informed this work. No vault, .env or never-open lane was read.

Failure modes sent to parent before code: repeated reopening/re-paging, closure after derivation, concurrent first insertion, stale transaction snapshots, and incorrect grain dropping other people/new notices. Initial existing-row locking candidate was rejected before coding because zero existing rows provide no stable lock: another sweep can create and a human resolve a task before the waiting sweep inserts. Parent accepted stable parent serialization and said it would record that engineering choice as PR-25. This report does not assert that record has landed.

## 3. Implementation, transaction contract and caller survey

Both `open_restore_reach_tasks` and `resolve_restore_reach_task` now acquire a **notice row FOR NO KEY UPDATE before any task mutation**, in the same notice → task order. The stable row exists before the first task, so no empty-key phantom escapes. NO KEY UPDATE is compatible with the KEY SHARE acquired by ordinary FK references. Each task still has its own transaction and opening/resolution event staging remains atomic with the task change.

The opener reads ANY resolved task at **tenant_id + notice_id + member_ref** in a separate statement after acquiring the lock. It omits those obligations from its returned task list. This preserves the worker `_sweep` return's meaning: a resolved person is not counted as a standing task. `derive_unreached` is byte-unchanged as a transport diagnostic, including clocks, refusal classifications and the high-need derivation; the public witness explicitly still observes Wren's failed projection and her presence in that diagnostic.

Both mutations require an **idle AUTOCOMMIT connection**, with each transaction explicitly selecting READ COMMITTED. Opener autocommit/idle refusal is new; resolver already refused autocommit=False and now additionally refuses a manually entered transaction on an autocommit connection. This prevents a task transaction collapsing into a savepoint or retaining a stale caller snapshot. The stale-derivation witness also uses a connection configured REPEATABLE READ, so the API's per-task contract cannot silently depend on that connection setting.

Production call survey: `worker._sweep` calls the opener; worker connection construction uses autocommit. Console resolve uses the existing autocommit connection/require_operator route. Diagnostic callers include policy-floor tests and were left unchanged. Existing direct fixture callers were inspected; affected restore/console modules and terminal behavior ran green. No caller needed a source edit. Existing console refusal/tenant tests still pass.

Tradeoff: task mutations for different recipients **on one notice serialize** for their short per-task transaction. Other notices/campuses are independent. No campus/advisory lock, rollback/retry loop or schema change was added. No throughput/floor benchmark was performed; this is correctness evidence, not a performance claim.

## 4. Ordered red-first preparation and exact scope

The initial test attempt exposed a fixture-accounting error: folded staging rows remain present, so UNION of all staging plus events counted an opening twice. The fixture was corrected to include only NOT folded staging before the recorded functional red. That setup error is not claimed as product evidence; the preserved functional-red log below fails on actual duplicate behavior.

1. `a71a9b057fc0af32d7ac14c769f3ce2946ac1b9d`: initial functional red committed with product unchanged. Five methods ran; four methods failed, with two failed subcases inside method b, hence unittest reports **5 failures**. Method c (concurrent first sweeps) passed at baseline and is a preservation control, not claimed red-first.
2. Cure authored and initial five-method green obtained. Coverage audit found the existing-open resolve timing case omitted from the initial witness. Parent approved adding that original-plan failure class separately. Cure bytes saved to `/private/tmp/walked-cure.patch`; baseline product restored; new case f failed with **two task rows instead of one**.
3. `1f6588a9081c8af8e7244c1e72310ac76ec9cd8d`: separate added timing witness committed, not retroactively claimed in a71a9b05. Exact saved cure restored. Six methods passed; affected five modules then passed **73** tests: restore_reach **16** + console_escalations **16** + paging **12** + journey3 **1** + terminal_organ **28** = **73**.
4. Coverage audit also named the distinction between preserving an existing other person's task and opening a newly owed other person's task on that same notice. Parent requested the latter. Exact cure saved as `/private/tmp/walked-cure-exact.py`; baseline product restored; fixture-level case g failed because the closed person's task was recreated. `c41670e7d45219886858db59d3aaa63e4eff506e` committed that test separately.
5. Exact cure restored byte-for-byte (`cmp` exit 0), final focused module **7 tests, 18.728s, OK**. No product bytes changed after the affected 73-test run. Cure committed at `25dc69f71d4402d7a98899a92683f7039a46b3bd`. The architecture map reflects one added test module, not new product mechanisms.

Commit order (newest first, tool output):

```text
25dc69f71d4402d7a98899a92683f7039a46b3bd fix: keep a named humans resolved last inch closed
c41670e7d45219886858db59d3aaa63e4eff506e test: keep another persons notice obligation after closure
1f6588a9081c8af8e7244c1e72310ac76ec9cd8d test: witness resolve during an existing task sweep
a71a9b057fc0af32d7ac14c769f3ce2946ac1b9d test: witness walked reach reopening after human closure
```

Four source paths only, exact HEAD digests:

```text
[sha256 line, transformed at landing] 352543434b152dd20dd2205cc620874b9d007a8bced108ad842e0554e2c2dc46  packages/spine/notify/restore_reach.py
[sha256 line, transformed at landing] c6d20f5666604d4460f77b3f4526586ef0eb4a1e75d5414e4cb0a3f1feea1702  packages/spine/tests/test_walked_reach.py
[sha256 line, transformed at landing] 021ea45e202ef3754845b4b7ba17d6a288b2f2de8b1e74a8b4ed5f731cdca772  packages/spine/tests/test_journey_3_recipient_guided.py
[sha256 line, transformed at landing] f84c94da57b1328ef9ceef72714102265e7729a3a04dacdc6fc3babff4a6ec0f  ARCHITECTURE_MAP.md
```

`test_journey_3_recipient_guided.py` changed only by a dated header correction beneath the old known-gap prose; its assertions are unchanged. Old migrations, canon/ledger/doctrine, gates and historical rows/events were not edited. Generated map inventory is the fourth path. `git diff --check` exited 0.

## 5. Witness scope, limits and proposed ledger disposition

Primary public witness candidate (exact ledger syntax):

`tests/test_walked_reach.py::WalkedReach::test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page`

It drives public report/approve/resolve/queue routes and real worker beats, fake transport responses, existing page seam rows and unchanged ordinary `_skeptic` ending through the published verifier. It checks one opening and one named resolution, original task/history preservation over three more beats, no new task or page, transport failure still reported honestly, another person's existing task still standing, and the same person's obligation/page on a new notice. The model/transport/TSA are existing living-loop fakes; page rows are the actual seam implementation, not real human delivery. No new verifier fault-injection, cryptographic probe or security assessment was introduced.

Timing/fixture supplements, same module/class:
- `test_b_a_resolve_after_derivation_is_seen_at_write_time`: actual public resolve between derivation and write, with/without an existing task, controlled by thread events, connection default REPEATABLE READ.
- `test_c_concurrent_first_sweeps_open_only_once`: concurrent first writers still create exactly one opening (baseline-green preservation control).
- `test_d_caller_owned_transactions_are_refused_before_any_write`: write contract refusal.
- `test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep`: zero-row INSERT boundary, actual PostgreSQL blocker list or completion establishes ordering.
- `test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep`: existing-open INSERT boundary, resolver shares serialization.
- `test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task`: later other-person failure seated by fixture; public resolve/queue, direct sweep, correct person grain.

The timing helpers invoke real product functions/SQL and only pause execution; no return/query is faked. They use bounded thread waits, statement/lock timeouts and PostgreSQL blocker observations, never sleeps as proof. New resources register cleanup before acquisition; the borrowed class setup has pre-registered cleanup for partial setup failure. No TestCase class is imported into discovery or inherited wholesale.

Exact proposed mechanism cells:
`packages.spine.notify.restore_reach::open_restore_reach_tasks; packages.spine.notify.restore_reach::resolve_restore_reach_task; organ:last_inch`

Proposed G-J3-e capability text:
“A last inch resolved by a named human stays closed for that person on that notice. Later worker beats preserve the task/history and create no duplicate high-need page; other people and new notices remain owed. Transport failures stay failures. Existing duplicate open tasks from before this cure are not retroactively closed. Public route/beat witness uses the living-loop fake transport/TSA and page seam; concurrency/person-grain controls use explicitly named fixture timing.”

**Disposition now: local preparation only; leave the main ledger RED until landing.** If landed before formal admission, do not call the row GREEN: it lacks this new witness's dated E* admission and the independent tracked door report. A door may recommend the public method for §2 admission (it ends in the route-served export's ordinary published-verifier verdict); parent must make that separate record and name its actual tracked evidence path. After those requirements and the landing oracle are satisfied, GREEN for this narrow G-J3-e capability is proposed. Floor remains `n/a`. The helper tests are not assumed E* or carve-outs. **No formal SIGNAL/S2 claim**: E* under mutations was not run.

## 6. Deferred/refused scope and next action

- Existing duplicate open rows/history from before this cure remain intact and may still appear/page. Cleanup/migration is separate work, not silently performed here.
- No promise about actual delivery, real on-call receipt or broader journey completion. High-need classification/page gate untouched.
- `correction._reach_holds` has an older local docstring saying “every” even though its implementation and enclosing explanation read ANY. It was not changed outside the assigned source scope; the implemented bool_or is the decision this cure follows.
- No new schema/index, policy, permission, provider or person-facing/auth change.
- Whole oracle, CI, formal E* admission and independent review were **not run/performed by this maker**. All five `check_landing` checks are structural/local, not that missing oracle/review.
- No source edits or external landing actions remain active in this maker. **Next action: parent dispatches independent checker on this committed range, adjudicates evidence/admission, then performs the full landing ceremony.**

## 7. Clocks, cost and final cleanliness

Local runtime printed Python **3.14.3** and OpenSSL **3.6.3 (9 Jun 2026)**. This is not a CI interpreter/OpenSSL claim. Preserved clock observations: clock tool **2026-09-27 23:14:58 UTC**; shell UTC clock **2026-09-27 23:19:51 UTC** (2026-09-28 in Asia/Kolkata). Test durations are copied in the logs below and are per invocation; none is represented as whole-task wall time. Token/cost telemetry was unavailable to this maker; **cost unavailable**, not zero.

`git status --short` after the cure commit returned no output (clean). `docker inspect spine-intake-test-pg-4643` exited 1 with no such object, establishing removal of this dedicated test container. No claim is made about other workers' resources.

## 8. Full retained validation outputs

### Initial functional red, product unchanged; five methods, one method has two failing subcases

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_walked_reach -v
exit: 1
```

Output:

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page (packages.spine.tests.test_walked_reach.WalkedReach.test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page) ... FAIL
test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) ... 
  test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=False) ... FAIL
  test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=True) ... FAIL
test_c_concurrent_first_sweeps_open_only_once (packages.spine.tests.test_walked_reach.WalkedReach.test_c_concurrent_first_sweeps_open_only_once) ... ok
test_d_caller_owned_transactions_are_refused_before_any_write (packages.spine.tests.test_walked_reach.WalkedReach.test_d_caller_owned_transactions_are_refused_before_any_write) ... FAIL
test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep)
Pause immediately before INSERT: with no stable parent lock, ... FAIL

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
AssertionError: Lists differ: [{'task_id': 'a0fa2eb5-f740-4c11-814f-e19f[300 chars]ed'}] != []

First list contains 1 additional elements.
First extra element 0:
{'task_id': 'a0fa2eb5-f740-4c11-814f-e19f1de35d7e', 'member_ref': 'loop-wren', 'notice_id': '4a4d3b38-c453-4f49-bb5e-312057e4c24d', 'reason': 'channel_failed', 'high_need': True, 'opened_at': '2026-09-27T23:11:14.774181Z', 'notice_owner_ref': 'seat-loop-desk', 'notice_urgency': None, 'notice_harm_correction': False, 'notice_state': 'approved'}

+ []
- [{'high_need': True,
-   'member_ref': 'loop-wren',
-   'notice_harm_correction': False,
-   'notice_id': '4a4d3b38-c453-4f49-bb5e-312057e4c24d',
-   'notice_owner_ref': 'seat-loop-desk',
-   'notice_state': 'approved',
-   'notice_urgency': None,
-   'opened_at': '2026-09-27T23:11:14.774181Z',
-   'reason': 'channel_failed',
-   'task_id': 'a0fa2eb5-f740-4c11-814f-e19f1de35d7e'}] : stale derivation recreated the resolved task

======================================================================
FAIL: test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) (previously_open=True)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 219, in test_b_a_resolve_after_derivation_is_seen_at_write_time
    self.assertEqual(self._queue(notice), [],
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
                     "stale derivation recreated the resolved task")
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: [{'task_id': '49e3b40f-d95f-417f-8d2d-9918[300 chars]ed'}] != []

First list contains 1 additional elements.
First extra element 0:
{'task_id': '49e3b40f-d95f-417f-8d2d-9918396556ef', 'member_ref': 'loop-wren', 'notice_id': '2cabb030-b883-40dd-8441-05a6a7fb0d8e', 'reason': 'channel_failed', 'high_need': True, 'opened_at': '2026-09-27T23:11:14.892371Z', 'notice_owner_ref': 'seat-loop-desk', 'notice_urgency': None, 'notice_harm_correction': False, 'notice_state': 'approved'}

+ []
- [{'high_need': True,
-   'member_ref': 'loop-wren',
-   'notice_harm_correction': False,
-   'notice_id': '2cabb030-b883-40dd-8441-05a6a7fb0d8e',
-   'notice_owner_ref': 'seat-loop-desk',
-   'notice_state': 'approved',
-   'notice_urgency': None,
-   'opened_at': '2026-09-27T23:11:14.892371Z',
-   'reason': 'channel_failed',
-   'task_id': '49e3b40f-d95f-417f-8d2d-9918396556ef'}] : stale derivation recreated the resolved task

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
Pause immediately before INSERT: with no stable parent lock,
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_walked_reach.py", line 311, in test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep
    self.assertEqual(len(tasks), 1, "a first-insert race recreated the task")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 2 != 1 : a first-insert race recreated the task

----------------------------------------------------------------------
Ran 5 tests in 21.316s

FAILED (failures=5)
```

### Additional existing-task concurrent-resolve red, product restored to baseline

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_walked_reach.WalkedReach.test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep -v
exit: 1
```

Output:

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep) ... FAIL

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

----------------------------------------------------------------------
Ran 1 test in 22.307s

FAILED (failures=1)
```

### Additional person-grain red, product restored to baseline

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_walked_reach.WalkedReach.test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task -v
exit: 1
```

Output:

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task (packages.spine.tests.test_walked_reach.WalkedReach.test_g_a_newly_owed_person_on_the_same_notice_still_gets_a_task)
Fixture-level person grain: a notice-wide closure predicate would ... FAIL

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
Ran 1 test in 17.892s

FAILED (failures=1)
```

### Focused green, initial five-test cure

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_walked_reach -v
exit: 0
```

Output:

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page (packages.spine.tests.test_walked_reach.WalkedReach.test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page) ... ok
test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) ... ok
test_c_concurrent_first_sweeps_open_only_once (packages.spine.tests.test_walked_reach.WalkedReach.test_c_concurrent_first_sweeps_open_only_once) ... ok
test_d_caller_owned_transactions_are_refused_before_any_write (packages.spine.tests.test_walked_reach.WalkedReach.test_d_caller_owned_transactions_are_refused_before_any_write) ... ok
test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep)
Pause immediately before INSERT: with no stable parent lock, ... ok

----------------------------------------------------------------------
Ran 5 tests in 24.731s

OK
```

### Focused green, six-test revision

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_walked_reach -v
exit: 0
```

Output:

```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page (packages.spine.tests.test_walked_reach.WalkedReach.test_a_PUBLIC_resolve_survives_beats_without_a_new_task_or_page) ... ok
test_b_a_resolve_after_derivation_is_seen_at_write_time (packages.spine.tests.test_walked_reach.WalkedReach.test_b_a_resolve_after_derivation_is_seen_at_write_time) ... ok
test_c_concurrent_first_sweeps_open_only_once (packages.spine.tests.test_walked_reach.WalkedReach.test_c_concurrent_first_sweeps_open_only_once) ... ok
test_d_caller_owned_transactions_are_refused_before_any_write (packages.spine.tests.test_walked_reach.WalkedReach.test_d_caller_owned_transactions_are_refused_before_any_write) ... ok
test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_e_a_first_insert_and_human_resolve_cannot_pass_a_waiting_sweep) ... ok
test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep (packages.spine.tests.test_walked_reach.WalkedReach.test_f_a_human_resolve_serializes_with_an_existing_tasks_sweep) ... ok

----------------------------------------------------------------------
Ran 6 tests in 25.621s

OK
```

### Final focused green, all seven methods

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_walked_reach -v
exit: 0
```

Output:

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

----------------------------------------------------------------------
Ran 7 tests in 18.728s

OK
```

### Affected modules, complete unchanged cure

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4643 python3 -m unittest packages.spine.tests.test_restore_reach packages.spine.tests.test_console_escalations packages.spine.tests.test_paging packages.spine.tests.test_journey_3_recipient_guided packages.spine.tests.test_terminal_organ -v
exit: 0
```

Output:

```text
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
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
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
Ran 73 tests in 131.543s

OK
```

### Architecture regeneration check

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
exit: 0
```

Output:

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

### All five unchanged landing checks

Command (assigned checkout):

```text
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD
exit: 0
```

Output:

```text
check_landing: base ac26388c7d81  head HEAD  4 commit(s)  4 path(s)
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

### Dedicated resource absence

Command (assigned checkout):

```text
docker inspect spine-intake-test-pg-4643
exit: 1
```

Output:

```text
[]
error: no such object: spine-intake-test-pg-4643
```

