# Journey 2 organ + arm: MAKER cure report, worker 4429 (door 4426's advisories)

*Report-only. Maker ≠ checker: I cure what door 4426 raised and judge nothing; the same door re-checks. No claim below goes beyond what I ran and pasted. Where something is reasoned rather than run, the text says so.*

## Who, where, on what

- **Maker:** worker id 4429, Claude Opus 5.5, delegated (never the accountable hand).
- **Branch and worktree:** `claude/j2-organ-arm-4422` at `/Users/deepankerseth/Work/.libration-platform-worktrees/j2-organ-arm-4422`. No other worktree was created.
- **Starting state:** `git status` said `nothing to commit, working tree clean`, and HEAD matched `origin/claude/j2-organ-arm-4422` at `8da1ea72c3e32f467371acd20ed271deadcef37d`. That commit is maker 4422's report, sitting on the code commit `9c4fcac5`.
- **Read first:** `MAKER-REPORT-4422.md` (this directory), and the door's report `…/scratchpad/doors/j2-organ-arm-DOOR-4426.md` (read-only, outside the repo).
- **Also read, read-only:** in the orchestrator's worktree, one `ls` of `exchange/journey2-wiring-2026-09-24/` and one `grep` of its `DESIGN-INVESTIGATION.md`, to get the design's words on `failures` (line 256: "with the card id and the exception type").
- **Walls held.** Not opened: `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`.
  - No sealed file, P0 file or migration was touched. The five changed code files are listed below.
  - Not run: the oracle, `scripts/land.sh`, `crucible/boot.sh`, `test_fictional_register.py`, and any module outside the four named.
  - No container other than `spine-intake-test-pg-4429` was named, started, stopped or removed.
  - Every added fixture value is fictional: `rowan.second@example.edu` and `555-0199`, plus the pre-existing `seat-locksmith-day` and `dispatch.rivera`.

## Per advisory: what I did and where

**A1: the living loop now asserts the arm's escalation on purpose.** I chose to assert the escalation rather than move the fixture.

Where (`packages/spine/tests/test_living_loop.py`):
- `:529` adds the read-only helper `_routed_tasks`.
- **Beat 1, `:692-704`.** A comment names the mixed clock. The test then asserts `b1["stale"]["routed_tasks"] == 1` and that the card carries exactly one `card_waiting_owner_assigned` task, still open.
- **Beat 2, `:720-737`.** The test asserts `again["stale"]["routed_tasks"] == 0`. It then reads the arm's seal from the folded chain, through the file's existing `_payloads` (`:1715`, `spine.events`), and checks four things:
  - `kind == card_waiting_owner_assigned`;
  - `clock == ack_deadline`;
  - the payload's `deadline` equals the `ack_deadline` sealed in the card's own `route.resolved`;
  - `NOW < deadline < datetime.now(timezone.utc)`.
- **End of the story, `:1109-1115`.** After every beat, exactly one task of that kind was ever opened and it is still open. The chain carries exactly the one seal read at beat 2.

*Why the seal is read after beat 2 and not beat 1:* beat 1 stages the seal after its own fold. The `chain` organ runs before `stale` in `beat`, at `worker.py:1179` versus `:1211`, so the seal reaches the chain only at beat 2's fold.

*Why assert instead of moving the fixture, which is the choice the brief asked me to explain:*
- **The deadline is set by the beat's clock plus a 5-minute ack.** The sealed deadline is `beat now + ack`. The loop's graph has no `governed_by` policy, so `ack = _UNGOVERNED_ACK = 5 min` (`route/resolve.py`, `_clocks`).
- **The mixed clock is a fixture fact.** `_beat` passes `now=NOW` to every beat, and `NOW` is fixed in the real past for 0051's sake (the constant's own comment). `sweep_stale` measures by the database's `now()` (its docstring: "`now` is … deliberately unused"). Production beats have no fixed past: `main` calls `run_forever(…, understanding=…, window_at=…)` with no `now`, so `beat` takes `datetime.now(timezone.utc)` (`worker.py:1144`).
- **Moving the deadline into the database's future has two levers, and neither keeps the story truthful.**
  - **(i) Give the campus an ack longer than the gap between `NOW` and the wall clock.** That invents a policy no campus has, and it is a fuse that burns down every day. The file's own confession-expiry comment records exactly that rot: `NOW + 2 days` stopped being in the future at 2026-08-14T14:00Z.
  - **(ii) Move the beat's clock.** `_beat` passes `now=NOW` at 28 `self._beat(` call sites, and the file's seven direct `worker.beat(…, now=NOW)` calls pin the same clock. Only the process-entry test runs `worker.main` / `run_forever` on the wall clock. That `now` also reaches the pipeline and the drafting: for example, `assess_and_draft(…, now=now)` is called at `worker.py:602`, while the fixture's memberships are stamped from `NOW`. I did not measure what else would move. That change belongs to a unit whose subject is the fixture's clock, not to A1.
- **Asserting says what the beat did and why, which is the root the door named.** The clock facts are pinned as `NOW < deadline < wall clock`. If the fixture's clock is ever moved, that line flags the story change instead of the story silently changing.

**A3: comment accuracy, `packages/spine/escalation.py:250-255`.** The comment now reads: `override` seals "`owner_ref`, `override_reason`, `overrides` and `_actor` — never an `ack_deadline`". I checked this against `route/apply.py::override`, whose payload has exactly those four keys. Only the comment moved; the old words stay in git at `9c4fcac5`. This is a direct correction on an unlanded work branch, not a strike-and-keep of landed text.

**A4: witnesses.**

- **(a) `packages/spine/tests/test_stale_clock.py:469`, `test_a_FUTURE_sealed_deadline_keeps_an_OLD_card_off_the_row`.**
  - Setup: a card at `(active, owner_assigned)`, 300 minutes old (past the 240-minute row), whose sealed `ack_deadline` is 30 minutes ahead.
  - After a sweep, the card has no task and `stale_pending` is false.
  - No other arm can touch this card: `active` is not in `_CARD_WAITING_BASES`, and the card has no notice and no assignment.
- **(b) `packages/spine/tests/test_workorder.py:2467`, `test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one`.**
  - Setup: `CARDS_PER_BEAT + 1` elevated cards (eleven today). Each is refused into `routing_exception` by `route_card` and placed at `(active, owner_assigned)` by `override()`. All eleven are older than one plain routed card, and all twelve sit at the head of the campus's line.
  - One organ call drafts the plain card, which reaches `linked`.
  - `elevated_withheld` rises by exactly eleven, measured against the organ's own count taken before, while the window holds ten.
  - None of the eleven gets a `work_orders` row.
- **(c) `packages/spine/tests/test_workorder.py:2497`, `test_ONE_ELEVATED_report_among_SEVERAL_withholds_the_card`.**
  - Setup: a card routed while its one report was plain; then an elevated report and another plain one are inserted after it.
  - The organ gives it no row and no `workorder.*` seal, and `elevated_withheld` rises by exactly one.
- **(d) `packages/spine/tests/test_workorder.py:2524`, `test_the_PRE_FILTER_not_the_LEASE_keeps_a_LIVE_order_out`.**
  - Setup: a card that already holds a `linked` work order, drafted by hand through `draft_work_order` and `OwnStore`, placed at the head of the window.
  - `worker.draft_work_order` is spied on with `mock.patch.object(…, wraps=draft_work_order)`.
  - The spy never receives that card, and `in_flight == 0` on the call.
- **Shared scaffolding.**
  - `test_workorder.py:14` imports `contextlib`, and `:22` imports `from unittest import mock`.
  - `:2433-2465` adds `_rolled_back`, `_first_in_line` and `_wo_states`.
  - Every new organ witness runs inside `with self.conn.transaction()`, abandoned by the file's existing `_RollbackProbe`, so the shared campus `T1` keeps nothing from them. The store's own `conn.transaction()` blocks nest as savepoints.
  - Inside one transaction `now()` is a single instant, so `_first_in_line` sets `created_at` explicitly: each witness card goes to `min(created_at) - k minutes`. `test_stale_clock._card` already moves `created_at` the same way. A grep over `db/migrations` for `ON spine.cards` / `ON spine.reports` finds only grants, revokes and an index, and no trigger. The runs below confirm that neither the `created_at` update nor the extra report INSERT is refused.
  - Evidence that nothing leaks, as observed in the run: unittest ran (b), (c) and the A5 witness before the pre-existing exact `elevated_withheld == 1` assertion in `test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed`, and that test stayed `ok`.

**A5: failures carry the card id and the exception type only.**
- **Where:** `packages/spine/worker.py:1054-1059`. The entry is now `{"card_id": card_id, "error": type(exc).__name__}`, and the comment cites design §3.1.
- **Why it was safe to change:** no test on the branch asserts the message. The only readers of organ 9's `failures` are `test_workorder.py`'s `out["failures"] == []` and `[f["card_id"] for f in out["failures"]]`, found by grepping the four modules plus `packages evals tools` for readers of the organ.
- **Witness:** `packages/spine/tests/test_workorder.py:2546`, `test_a_FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE`. `draft_work_order` is patched to raise `RuntimeError("call rowan at 555-0199 about it")` for one card. The entry is exactly `{"card_id": card, "error": "RuntimeError"}`, and `555-0199` appears nowhere in the organ's return.
- **Scope:** this is the only line of production behaviour this commit changes, as the brief's A5 directs. Organs 1 and 6 still use the same `f"{type(exc).__name__}: {exc}"` pattern (`worker.py:614`, `:778`, `:953`). The door named that pattern, the brief scoped A5 to organ 9, and I did not touch those lines.

**A6: the ceiling, marked.** `packages/spine/worker.py:1019-1025` adds a `# ponytail:` comment at the window query. It says:
- the ceiling: a card that raises before the lease INSERT stays owed at the head of the oldest-first window, so ten such cards would hold all ten slots every beat and starve every younger card;
- why no deterministic cause is known: packet strings are name-shaped by schema, and a port error lands after the INSERT and leaves a `stranded` row, which exits the set;
- the upgrade: a per-card failure backoff, or an `attempted_at` column the window orders by, which is a migration.

## My own first run went RED, and why (disclosed)

- **The failure.** The first ordered sequence failed in `test_living_loop` with `ValueError: not enough values to unpack (expected 1, got 0)` at `[escalated] = self._payloads(card, "report.stale_escalated")`.
- **The cause.** I had added a `_payloads` helper that reads `event_staging`. The class already defines a `_payloads(card_id, literal)`, at `:1715` today, that reads the folded `spine.events`. Because it is defined later, it silently replaced mine, and at beat 1 the chain does not yet carry the arm's seal.
- **How I established it.** A read-only probe (below) printed, at that moment, the card's staged row: `('report.stale_escalated', False, 'card_waiting_owner_assigned', …)`. It showed no such event in `spine.events`, and the open task.
- **The cure.** I deleted my duplicate and reused the existing helper, and I moved the seal reads (both `route.resolved` and `report.stale_escalated`) to after beat 2's fold.
- **Between sequence 1 and sequence 2, only two things changed:** that test fix, and the A6 comment's wording ("No cause is known" became "No deterministic cause is known", to say no more than the door found).

## Files changed

Line counts come from `git diff --numstat HEAD` against `8da1ea72` (added / deleted). "Lines after" is `wc -l`. The hash is `shasum -a 256 <file> | cut -c1-16`, computed on the working-tree bytes that this commit stages.

| file | +/− | lines after | sha256 (first 16 hex) |
|---|---|---|---|
| `packages/spine/worker.py` | +12 / −2 | 1710 | `2d88e67935905fcc` |
| `packages/spine/escalation.py` | +5 / −4 | 403 | `09da2ae6af3fce85` |
| `packages/spine/tests/test_stale_clock.py` | +14 / −0 | 629 | `ef23f815cbd4d525` |
| `packages/spine/tests/test_workorder.py` | +137 / −0 | 2570 | `2317378195ccc555` |
| `packages/spine/tests/test_living_loop.py` | +47 / −0 | 2286 | `c0ef6d8134d9a55b` |
| `exchange/journey2-wiring-2026-09-24/MAKER-REPORT-4429.md` (this file) | new | — | not stated inside itself |

Test counts, as unittest's own `Ran N` lines:

| module | before | after | change |
|---|---|---|---|
| `test_stale_clock` | 22 | 23 | +1, A4(a) |
| `test_workorder` | 68 | 72 | +4: A4(b), A4(c), A4(d), A5 |
| `test_living_loop` | 18 | 18 | none added; one existing test extended |
| `test_walk_join` | 1 | 1 | untouched |

No assertion was removed, weakened, skipped or marked expected-failure: the diff has zero deleted lines in the three test files.

## Tests run: exact commands and verbatim result lines

All runs were from the worktree root, one module per process, in sequence. The harness names the container `spine-intake-test-pg-4429` on port 9930 (`db_util.py:24-27`: `5501 + 4429`).

```
$ docker ps -a --filter name=spine-intake-test-pg-4429          # before any run
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

**Sequence 1** (bytes before the living-loop fix; see the section above):
```
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_walk_join
Ran 1 test in 18.859s
OK
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_stale_clock
Ran 23 tests in 18.164s
OK
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_workorder
Ran 72 tests in 18.062s
OK
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_living_loop
Ran 18 tests in 24.206s
FAILED (errors=1)
```

**Read-only debugging probe**, run twice. It runs only `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, and wraps `_payloads` to print the card's staging rows, chain literals and tasks. It is `scratchpad/m4429_probe.py` and edits no repo file.
```
$ SPINE_TEST_WORKER=4429 python3 …/scratchpad/m4429_probe.py
Ran 1 test in 16.205s
FAILED (errors=1)
$ SPINE_TEST_WORKER=4429 python3 …/scratchpad/m4429_probe.py
Ran 1 test in 16.218s
FAILED (errors=1)
```

**Sequence 2, on the final bytes committed here.** Every new test's line reads `... ok`.
```
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_walk_join
Ran 1 test in 16.248s
OK
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_stale_clock
Ran 23 tests in 17.724s
OK
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_workorder
Ran 72 tests in 18.588s
OK
$ SPINE_TEST_WORKER=4429 python3 -m unittest -v packages.spine.tests.test_living_loop
Ran 18 tests in 24.361s
OK
```

**Sabotage probes: can the new witnesses fail?** These were run on the final bytes, are disclosed here, and edit no repo file. `scratchpad/m4429_sabotage.py <mode>` installs a psycopg `cursor_factory` that rewrites ONE production query in-process, runs ONE new witness, and counts the rewrites, so a sabotage that missed its query cannot pass for a witness that failed to notice.
- **(a)** turns the arm's `CASE WHEN r.ack_deadline IS NOT NULL THEN … ELSE … END` into an `OR` of the two clocks.
- **(b)** deletes `AND NOT {elevated}` from organ 9's window, leaving the per-card belt alone.
- **(d)** deletes the `work_orders` pre-filter from organ 9's window, leaving the lease alone.
```
$ SPINE_TEST_WORKER=4429 python3 …/scratchpad/m4429_sabotage.py a
AssertionError: Lists differ: [('card_waiting_owner_assigned', True)] != []
Ran 1 test in 15.360s
FAILED (failures=1)
SABOTAGE a: rewrites=1 failures=1 errors=0
$ SPINE_TEST_WORKER=4429 python3 …/scratchpad/m4429_sabotage.py b
AssertionError: Lists differ: [] != ['linked']
Ran 1 test in 15.348s
FAILED (failures=1)
SABOTAGE b: rewrites=2 failures=1 errors=0
$ SPINE_TEST_WORKER=4429 python3 …/scratchpad/m4429_sabotage.py d
AssertionError: '<card uuid>' unexpectedly found in ['<card uuid>'] : a card holding a LIVE work order was offered to the lease — the pre-filter did not hold it
Ran 1 test in 15.021s
FAILED (failures=1)
SABOTAGE d: rewrites=1 failures=1 errors=0
```
In (d), the card's UUID is elided here; it is a fixture id, not a person.

What the probes did not cover:
- The A5 witness was not run against the old f-string. It fails against it by reading only: the entry would be `"RuntimeError: call rowan at 555-0199 about it"`, not `"RuntimeError"`.
- (c) was not sabotaged. It is an organ-level witness: the set read and the `_card_is_elevated` belt both judge all reports, so either layer alone keeps it green. (b)'s eleven cards each carry a single elevated report, so no witness here isolates the set read's all-reports aggregation from the belt.
- The A1 assertions were not sabotaged.

**The container, after everything:**
```
$ docker ps -a --filter name=spine-intake-test-pg-4429
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```
It was absent. The last process was sabotage (d), which is a `WorkOrderTest` run whose `tearDownClass` calls `db_util.stop_db()`, and that is `docker rm -f -v spine-intake-test-pg-4429` (`db_util.py:49`, `:81-82`). So I ran no `docker rm` myself. Each module's `setUpClass` re-creates that one name through `start_db()`, so a single container identity was used throughout.

Environment: Python 3.14.3 on this machine. CI installs 3.12, and this is not the oracle.

## What I did NOT do, and why

1. **A1's second option, moving the fixture.** The reasons are given under A1 above.
2. **A2**, a DELETE/TRUNCATE guard on `spine.event_staging`. That is a migration; the brief forbids migrations and the door calls it his to decide.
3. **A7, A8, A9, A10, A11.** They are not in the brief.
   - A10's rebase onto `555d21e4` is forbidden to me.
   - A10's other modules (`test_confession`, `test_paging`, `test_triage_exits`, `test_model_routing`, `test_console_dispatch`) were not run: the brief says to run only the touched modules.
   - A11 is a record note about maker 4422, not mine to rewrite.
4. **Organs 1 and 6's failure strings** (`worker.py:614`, `:778`, `:953`). Same pattern, outside A5's scope.
5. **The story table** in `test_living_loop.py`'s module docstring still summarises beat 1 as "understand · route · draft". The witness's comment carries the escalation and its clock; the table was not asked for.
6. **No push to `main`, no pull request, no rebase, no force-push, no oracle.** This is one commit on the work branch.

## Revert

`git revert --no-edit <this commit's sha>` undoes this commit alone: five code/test files plus this report. The sha is stated in my hand-back message, because a commit cannot carry its own sha. While this commit is the tip of `claude/j2-organ-arm-4422`, `git revert --no-edit HEAD` is the same act.

## Commit and push

- One commit on `claude/j2-organ-arm-4422`: the five files above plus this report.
- Its message ends with three contiguous trailers:
  - `Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md (work branch, not a landing)`
  - `Co-Authored-By: Claude Opus 5.5 <the attribution address every commit carries; elided here because the person-data gate admits it under evidence/ only>`
  - `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`
- Pushed with `git push origin claude/j2-organ-arm-4422`. The pushed sha is in the hand-back message and readable from `git rev-parse origin/claude/j2-organ-arm-4422`.
