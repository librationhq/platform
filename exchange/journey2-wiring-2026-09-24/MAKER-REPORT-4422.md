# Journey 2 wiring — MAKER report, worker 4422 (organ 9 + the fourth arm)

*Report-only. Maker ≠ checker: nothing here is reviewed by its author; a separate door does that. No claim below goes beyond what was run and pasted.*

## Who, where, on what

- **Maker:** worker id 4422, model Claude Fable 5.1, delegated (never the accountable hand).
- **Tip built on:** `origin/main` = `50e5fd614d1db998ca000f3cfd6c0d83505d6955` (`50e5fd61`, "doctrine: the sealed pair stops teaching a retired rule"), read back from `git rev-parse origin/main` after `git fetch origin main` — the expected tip, unmoved.
- **Branch / worktree:** `claude/j2-organ-arm-4422` at `/Users/deepankerseth/Work/.libration-platform-worktrees/j2-organ-arm-4422`, created with `git worktree add -b … origin/main`. The orchestrator's worktree (`…/claude-continuation-20260923`) was read only, for the design (`exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` §0–§8) and rulings 74 and 75 of `exchange/RULINGS_2026-09-24.md`; nothing was written there.
- **Walls held.** Not opened, listed or read: `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`. No key and no person-data printed; every fixture value is fictional (`example.edu`, `555-01xx`). No sealed-set file, no P0 file, no migration touched (`git diff --name-only 50e5fd61..` is exactly the six files below). Not run: the oracle, `scripts/land.sh`, `crucible/boot.sh`, any full-tree scan, `test_fictional_register.py`.

## What was built

**(a) Organ 9, `_draft_work_orders`** in `packages/spine/worker.py` — called from `beat` after `ratified` and before `stale` (`organ("workorder", …)`, no seam). One guarded set read (`assert_session_tenant` first) over cards at `base = 'active'`, `resolve IN ('owner_assigned','acknowledged','in_progress')` with no `spine.work_orders` row `<> 'closed'` — the pre-filter mirrors 0040's lease predicate — oldest first with the card-id tiebreak, `LIMIT CARDS_PER_BEAT`; per card, `draft_work_order(conn, …, port=OwnStore(conn, tenant_id))` under per-card `try/except` isolation. Outcomes counted: `drafted`, `in_flight` (the typed `Refused(in_flight)`), `push_failed` (unreachable through `OwnStore`), `elevated_withheld`, `stranded` (rows at `draft`/`pushed`), `failures` (card id + exception type only). **Ruling 75:** elevated cards are withheld and counted on every beat and nothing is drafted for them — the set read excludes them with the same aggregation `_card_is_elevated` uses (`EXISTS` over all the card's reports ≡ its `bool_or`) and counts them, and `_card_is_elevated` itself stays as the belt inside the loop. Events sealed on the own-store path: `workorder.drafted`, `workorder.pushed`, `workorder.linked` — all ratified in 0002; no new literal; ZERO migrations.

**(b) The fourth `sweep_stale` arm** in `packages/spine/escalation.py`, after the assignment-ack arm, before the return: `kind='card_waiting_owner_assigned'`, literal `report.stale_escalated` (existing), through the unchanged `_open` (task idempotent under 0115's `escalation_one_open_per_kind`, seal, `stale_pending = true`). Predicate: `base = 'active' AND resolve = 'owner_assigned' AND NOT EXISTS` an open (`assigned` / `assignee_acknowledged`) assignment row. **Ruling 74, the clock:** a `LEFT JOIN LATERAL` reads the newest `route.resolved` payload's `ack_deadline` from `spine.event_staging` (the fold marks rows `folded`, never removes them); where it exists the arm escalates on `ack_deadline < now()`; where it does not (an override-routed card — `override()` seals no deadline) the card falls to the ratified `waiting_card_escalation` row of 0115 (240 min) by birth age, measured by the database clock like the sibling arms. Payload: `clock: 'ack_deadline'` or `clock: 'waiting_card_escalation'`, `deadline` (the sealed value, or `created_at + 240 min`), `card_id`, `resolve`, plus `clock_minutes` and `card_created_at` on the row branch, plus `_open`'s own `kind`, `task_id`, `_actor`. Return gains `routed_tasks`. No ratified number widened, no policy key added, `assign/store.py` untouched.

**(c) Tests** — added, none weakened, skipped or deleted:
- `test_stale_clock.py`: `_sealed_route` fixture; `test_a_ROUTED_card_nobody_ASSIGNS_escalates_on_its_SEALED_ack_deadline` (past deadline escalates with `clock == 'ack_deadline'` and the sealed value; future deadline does not); `test_an_OVERRIDE_routed_card_falls_to_the_RATIFIED_240_minute_row` (real `override()` on a 300-minute card escalates with `clock == 'waiting_card_escalation'`, `clock_minutes == 240`; a 5-minute one does not); `test_an_ASSIGNED_card_is_the_ACK_arms_and_never_the_routed_clocks`; `test_the_routed_clock_is_IDEMPOTENT_across_beats` (second sweep: `routed_tasks == 0`, one task, one seal); `test_the_beat_carries_the_clock` extended with `routed_tasks` and the `workorder` organ key present and not in `errors`.
- `test_workorder.py`: `test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed` (elevated card refused into `routing_exception`, placed by `override()` at `(active, owner_assigned)`, organ returns `elevated_withheld == 1`, no `work_orders` row, no `workorder.*` seal, and still withheld on the next call); `test_a_STRANDED_pre_crossing_row_is_COUNTED_and_never_REDRAFTED`.
- `test_living_loop.py`: beat 1 of `test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` now asserts `b1["workorder"]["drafted"] == 1`, `elevated_withheld == 0`, one `linked` row whose `their_ref` is its own `wo_id`, the three seals staged in order; the second beat asserts `drafted == 0` and `in_flight == 0`; beat 2's folded chain must carry `workorder.linked`; the `stopped_before` roster gains `"workorder"` between `ratified` and `stale` (the roster's own stated purpose).
- `test_walk_join.py`: the docstring's "no production glue function" clause is struck-and-kept for the work-order hop with a pointer to `worker._draft_work_orders`, as design §3.1 says; nothing else in that file moved.

## Files changed (added / deleted lines from `git diff --numstat`; total lines after)

| file | +/− | lines after | sha256 (first 16 hex) |
|---|---|---|---|
| `packages/spine/worker.py` | +113 / −1 | 1700 | `5984a700f3fd343d` |
| `packages/spine/escalation.py` | +64 / −1 | 402 | `3f60f74cf5300554` |
| `packages/spine/tests/test_stale_clock.py` | +121 / −0 | 615 | `c77836519a853b1d` |
| `packages/spine/tests/test_workorder.py` | +69 / −1 | 2433 | `7c611bd4b5854de8` |
| `packages/spine/tests/test_living_loop.py` | +45 / −2 | 2239 | `ca8b4e944fbc05f4` |
| `packages/spine/tests/test_walk_join.py` | +5 / −1 | 363 | `c7a057edf6f95b65` |

Definition: `shasum -a 256 <file> | cut -c1-16` on the committed bytes of commit `9c4fcac5` (below); `wc -l` for the line totals.

## Tests run — exact commands, container, verbatim result lines

All four from the worktree root, one module per process, sequentially, with `SPINE_TEST_WORKER=4422`. **Container name and port, said plainly:** `packages/spine/tests/db_util.py` derives both from the worker id — `spine-intake-test-pg-4422` on port **9923** (5501 + 4422), image `pgvector/pgvector:pg18` (the tree's pin in `db_util.IMAGE`). The brief's literal name `spine-j2-4422` is not reachable without editing `db_util.py`, which is outside this unit, so the worker-id name is what ran; no other container was named, started, stopped or removed by me. Each module's `setUpClass` runs the harness's own `start_db()` (`docker rm -f -v` of that one name, then `docker run`), so the same single container identity was re-created per module — four runs, one name.

```
$ SPINE_TEST_WORKER=4422 python3 -m unittest -v packages.spine.tests.test_stale_clock
Ran 22 tests in 17.752s
OK
$ SPINE_TEST_WORKER=4422 python3 -m unittest -v packages.spine.tests.test_workorder
Ran 68 tests in 17.838s
OK
$ SPINE_TEST_WORKER=4422 python3 -m unittest -v packages.spine.tests.test_living_loop
Ran 18 tests in 24.483s
OK
$ SPINE_TEST_WORKER=4422 python3 -m unittest -v packages.spine.tests.test_walk_join
Ran 1 test in 15.354s
OK
```

Counts, defined: unittest's own `Ran N` lines. 22 = 18 pre-existing + 4 added; 68 = 66 + 2; 18 = 18 (an existing test extended, none added); 1 = 1 (docstring only). Python 3.14.3, psycopg 3.3.4, fastapi 0.141.1 on this machine; CI installs 3.12 and this is not the oracle. Every new test's line in the captures reads `... ok`; captures are in the session scratchpad (`run-stale-1.txt`, `run-workorder-1.txt`, `run-living-1.txt`, `run-walkjoin-1.txt`), not committed.

**Container removal — NOT done, said plainly.** The brief asks that the container be removed by id at the end. My `docker rm -f -v <id>` of `spine-intake-test-pg-4422` was refused by the harness's permission classifier ("Interfere With Workloads"), and I did not pursue that outcome another way. `test_workorder` and `test_living_loop` remove it in their own `tearDownClass` (`db_util.stop_db()`), but the last module run, `test_walk_join`, does not call `stop_db`, so **the container `spine-intake-test-pg-4422` (port 9923) is most likely still present** and is the user's to remove. Two containers that are not mine were listed by `docker ps -a` before the runs and were not touched.

## What the design asked that I did NOT do, and why

1. **Elevated withholding decided per card by `_card_is_elevated` alone (design §3.1).** Done in the set read instead, with the reader kept as a belt. Reason: a withheld card never gets a work order, so it stays in the owed set forever; with the per-card decision alone, ten withheld cards older than any new card would fill the `CARDS_PER_BEAT` window and starve every younger card — the exact defect organ 6's docstring records being refused for. The SQL restates the reader's aggregation (`EXISTS` over all the card's reports) so the window self-clears; the count is over the whole owed set, not the window. Named in the organ's docstring.
2. **`test_workorder`'s exact `drafted == 0` and `stranded == 1` (design §3.1 tests).** The fixture campus `T1` is shared by the whole class, so the organ's `drafted` and `stranded` totals depend on which earlier tests ran; asserting them exactly would be a green about test order. The elevated test asserts `elevated_withheld == 1` exactly (mine is the only elevated card that reaches `active`), no row and no seal for the card, and the count on a second call; the stranded test asserts the organ's `stranded` equals the SQL count of pre-crossing rows (the number's own definition), `>= 1`, the card not in `failures`, exactly one `draft` row and exactly one `workorder.drafted` seal.
3. **The optional `test_paging.py` regression guard (design §3.2).** Not added; marked optional there, not asked by the brief, and arm 1 of the page lane does not read `kind`.
4. **The brief's container name.** Explained above; the harness names the container.
5. **Container removal.** Denied to me; explained above.

Everything else in §3.1/§3.2 as scoped by the brief was done: placement, the set, the port, transaction shape, idempotency, the return shape, the `_log_beat` non-change, the header bullet, the docstring strike in `test_walk_join`, the arm's predicate, kind, literal, three writes, the two clocks and the payload naming which ran, `routed_tasks` in the return.

## Ceilings and shortcuts marked in code

- `packages/spine/worker.py`, `_draft_work_orders`: `# ponytail: one port for every campus; a per-tenant port column is a migration and lands with the live adapter.` — the only `ponytail:` mark in this change.

Not marked as ponytail but named in docstrings, as the design names them: no own-store crash-strand completer (`stranded` is counted, the exit is `abandon_draft` by a named human); `push_failed` is unreachable through `OwnStore` today; the arm reads the seal from `event_staging` because the fold never removes a staged row.

## What I could not verify, and what this report is not

- I ran only the four touched modules. `test_paging`, `test_pipeline::walk_known` (organ 9 does not call `understand_and_route`, so its enumeration should be untouched) and the rest of the spine suite were not run here; the oracle decides.
- The `override()` path in `test_stale_clock` runs on hand-inserted cards with no graph; the `route_card` path for the sealed deadline is exercised by `test_living_loop` (a real routing under the beat) and `test_workorder` (a real routing then the organ), while the arm's sealed-deadline witness hand-stages `route.resolved` the way that file's `_card` hand-inserts cards.
- This is a work branch, not a landing: nothing was pushed to `main`, no pull request was opened, no banner was written.

## Commits and the pushed branch

- Code commit (the six files above): `9c4fcac58ed6e51b295d7cd198667074e50fac3c` on `claude/j2-organ-arm-4422`, trailers parsed by `git interpret-trailers --parse` as the three required lines (`Landing-Basis: unattended · ruling 89 · …`, the co-author line, the session line).
- This report is the next commit on the same branch and is the branch tip that was pushed with `git push -u origin claude/j2-organ-arm-4422`; a commit cannot carry its own sha, so the pushed tip's sha is stated in the maker's hand-back message and is readable from `git rev-parse origin/claude/j2-organ-arm-4422`.
