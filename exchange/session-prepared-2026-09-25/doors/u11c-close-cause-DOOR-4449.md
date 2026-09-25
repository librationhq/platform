# DOOR 4449: F-008 (A), our own close takes a typed cause (`c1d042fc`, branch `claude/u11c-close-cause-4443`)

Checker: worker 4449, Claude Opus 5.5. I built none of this and spawned no agents. I opened no walled path and read no vault. I wrote nothing in the worktree: `git status --porcelain --ignored --untracked-files=all` gave the same 216 lines before and after every run (`diff` rc=0). All 216 are ignored `__pycache__` entries, and there are 0 tracked changes. Sabotages and probes ran on a scratch copy in my scratchpad (`git archive c1d042fc packages db` → `git init` → one commit; 353 files = `git ls-files packages db`; the six changed files' sha256 match the tip's). Under ruling 89 only a BEHAVIOUR or SECURITY finding blocks; everything else here is advisory.

## 0. The tip

    $ git rev-parse HEAD                     → c1d042fc34d7d5f699875a9928ef65357782c163
    $ git log --oneline -2                   → c1d042fc workorder, console: F-008 (A) …  /  d6693095 evidence: the two doors on item 1 …
    $ git diff --stat d6693095 c1d042fc      → 6 files changed, 468 insertions(+), 57 deletions(-)
    $ git log --oneline d6693095..95a4e2b8   → six instrument/record commits (95a4e2b8 … 4372e53e)
    $ git diff --stat d6693095 95a4e2b8 -- <the six files>   → (empty)

The brief's claim about main holds: origin/main `95a4e2b8` moved by six commits and touches none of the six files. The local `main` ref (`555d21e4`) is stale and behind origin/main. That does not matter here.

## 1. Behaviour against the ruling

The ruling (FORKS.md:396-400): *"(A) — our own close finishes the work, with a typed cause. `close_work_order` takes a typed cause; when the cause says the work is done it walks `resolve_work_done` exactly as their record's close does; a plain lease release still walks nothing."*

**1a. A `done` close takes the same walk as `record_poll`, from one copy of the code.** Both callers use `_walk_to_work_done` (workorder/store.py:282-298): the close at :772-773 and `record_poll` at :493-494.
- **`record_poll` is unchanged, shown by AST comparison against the parent:**
  - Apart from its closed-walk block and docstring, the function is AST-identical (16 = 16 statements; signature identical).
  - The old guard `result.status == 'closed' and tracks in ((active,acknowledged),(active,in_progress))` equals the new pair: `result.status == 'closed'` at the call site plus the helper's `tracks not in (…): return`.
  - The two `commit_action` calls are AST-identical (2 = 2), and the inner `tracks[1] == 'acknowledged'` test is identical.
- **Driven (probe P5, unmutated copy)** — their close on an acknowledged card, on an in-progress card, and on an unacknowledged card:
  - `acknowledged` → `('active','work_done')`, adding only `['workorder.closed']`;
  - `in_progress` → `work_done`, adding only `['workorder.closed']`;
  - `owner_assigned` → stays `owner_assigned`.
- **Sabotage S6** removes the helper's walk-through (the `resolve_start` step from `acknowledged`). It fails both callers' witnesses; see §4.

**1b. The close is atomic with its seal, under the card lock.**
- **Order of operations.** `with conn.transaction()` (store.py:754) opens first. The card is then locked `SELECT base, resolve … FOR UPDATE` (:757-760), before the row moves in `_move` (:766-770; nested, so a savepoint). The walk (:772-773) runs inside the same block. The console's `_conn()` is `autocommit=True` (console_api.py:327-328), so this is a real BEGIN/COMMIT.
- **If the walk refuses, the close rolls back. It does not seal.** Probe P1 patched `resolve_work_done` to raise after `resolve_start` had already run.
  - `P1 raised: probe: the walk refused`
  - `P1 wo state after: linked`
  - `P1 tracks before/after: ('active', 'acknowledged', 'impact_assessing') ('active', 'acknowledged', 'impact_assessing')`
  - `P1 new literals: []`

  Through the route, that refusal would become a 409 carrying the engine's sentence.
- **The lock is load-bearing.** In probe P6 another connection holds the card row, uncommitted, already moved to `acknowledged`. The `done` close waits for it and then walks from the tuple it reads after the wait: `P6 close waited (s): [1.51]`, `P6 final tracks: ('active', 'work_done', 'impact_assessing') wo: closed`.

**1c. `released` and `cancelled` walk nothing and seal no `verification.*` word.** The witness `test_an_OWN_close_with_a_DONE_cause_walks_resolve_work_done_and_a_RELEASE_walks_nothing` runs both causes on acknowledged cards. It asserts the tracks are unchanged and that the literals are `before + ["workorder.closed"]` only. The `done` leg also asserts that no `verification.*` word appears. Probe B made a note-less `released` close through the route: `200`, and `tracks after released: ('active', 'owner_assigned')`.

**1d. The walk at acknowledgment time (assign/store.py:476-497). My judgement: it follows from the ruling itself. It is not new behaviour.**
- **Why it follows.** "Exactly as their record's close does" covers both halves their close already has: the walk at close time in `record_poll`, and the walk at acknowledgment time in `acknowledge` (arc 3b). Without the second half, a `done` close that lands before the ack leaves the card at `acknowledged` for good. S4 proves the witness for this bites.
- **It went beyond the orchestrator's brief.** That is a process note, not a behaviour defect.
- **What changed:** only the predicate. The SELECT adds `payload->>'cause'` (the WHERE clause is unchanged), and the test became `finished = sealed is not None and (sealed[0] == "workorder.record_poll" or sealed[1] == "done")` (:488-490).
- **Existing paths:**
  - A card with no own close: unchanged.
  - A card whose own close is not `done`: its cause is not `done` and its ref is `workorder.close` or a human handle, so nothing walks. S2 proves the witness bites.
  - One exception is a type confusion; see advisory A1.
- **A double walk is impossible.** The acknowledgment-time walk only runs when `resolve_now == 'owner_assigned'`, read FOR UPDATE (:445). The close's walk only runs when the tuple is `(active,acknowledged)` or `(active,in_progress)` (store.py:293). Every step is a compare-and-swap. Probe P4 opened a second work order on a card already at `work_done` and closed it `done`: `tracks after second done: ('active', 'work_done', …)`, with one new literal, `['workorder.closed']`.

**1e. An old-style seal with no `cause` walks nothing.** Reading the predicate: `payload->>'cause'` is NULL and the ref is `workorder.close`, so `finished` is False. Driven in probe P2, using the exact pre-ruling write (`_move` with `{wo_id, reason, _actor: system_job/workorder.close}`) and then an ack: `P2 tracks after ack: ('active', 'acknowledged', 'impact_assessing')`. No such row can exist in a real database anyway: `close_work_order` had zero production callers before this commit.

## 2. Security

**Every new or changed SQL statement is parameterized and carries its own `tenant_id = %s`:**
1. console_api.py:3257-3258: `SELECT 1 FROM spine.work_orders WHERE tenant_id = %s AND wo_id = %s` (new).
2. workorder/store.py:758-760: `SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR UPDATE` (new in the close).
3. assign/store.py:476-484: `SELECT payload->'_actor'->>'ref', payload->>'cause' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal = 'workorder.closed' AND (payload->>'wo_id')::uuid = %s …`. Only the projection was widened; the WHERE clause is unchanged.

The new path also reaches four statements that did not change, each tenant-scoped:
- store.py:746-747 `SELECT card_id …`;
- `_move`'s `UPDATE … WHERE tenant_id = %s AND wo_id = %s AND state = ANY(%s)`;
- `_seal`'s INSERT (tenant as a column value);
- `commit_action`'s `UPDATE … WHERE tenant_id = %s AND card_id = %s …`.

`test_tenancy_guard` gave Ran 11 OK.

**Who is refused (401).** The witness covers a request with no session. Probe C added six more cases, all answered 401 with the flat sentence, and the work order stayed `linked`:
- a rival seat with the rival tenant id;
- a rival seat carrying this tenant's id;
- an unknown operator id;
- a forged cookie;
- a disabled seat trying to log in;
- a session whose seat was disabled after sign-in.

`test_console_route_guard` gave Ran 7 OK, and the route sits behind `Depends(require_operator)` (console_api.py:3220-3223).

**The 404 is flat.** The witness asserts that an absent id and a rival's id get the same detail. In probe B, `404 absent: 404 id echoed: False`, and the detail is the constant `_FLAT_MISS_WORK_ORDER` (console_api.py:310, used at :3261).

**Refused bodies all answer 422.** That covers a bad cause, an extra field (`closed_by`, `_actor`), a control character, and a note that is invisible only.

**Echo — the brief's "never echoed in any response" does NOT fully hold. This is not introduced here, and it is not a leak.** For the four model-level refusals, FastAPI's default handler returns the caller's own value under `detail[].input` (probe A, verbatim):

    bad cause:      422 echoed=True {"detail":[{"type":"literal_error",…,"input":"PROBE-CAUSE-7Q",…}]}
    extra closed_by: 422 echoed=True {…"extra_forbidden","loc":["body","closed_by"],…,"input":"PROBE-EXTRA-7Q"}]}
    control char:   422 echoed=True {…"value_error","loc":["body","note"],…,"input":"PROBE-NOTE-7Q\tsec…
    invisible only: 422 echoed=False {"detail":"a note, when given, is a line a person can read — …"}

- **This is family-wide and predates this commit.** The app registers no `RequestValidationError` handler (`git grep` found nothing in packages). Probe D shows the sibling routes behave the same way: `assign extra: 422 echoed=True`, `attest extra: 422 echoed=True`.
- **The value goes nowhere else.** It returns only to the signed-in caller who sent it, as JSON. It crosses no tenant and reaches no other person.
- **No log carries it.** In probe A I captured 12 log records; 0 contained a marker. Neither the route nor the store logs anything.

**The seal names the signed-in human, and the body cannot change that.**
- The route always passes `actor_ref=operator.handle` (console_api.py:3265), and `require_operator` reads only the signed cookie.
- `CloseIn` is `extra="forbid"` (:3209), so a body naming `closed_by` or `_actor` gets a 422 (probe A).
- The witness asserts the staged `_actor` `{"type": "human", "ref": "dean-rivera"}` and the folded `('human', HANDLE)`.
- S3 (dropping `actor_ref`) fails that witness.

**The 409 carries only the store's sentence (`str(e)` of its ValueError, console_api.py:3266-3271).** Driven verbatim in probe B: `409 work order c797f7fe-… was not in ('linked', 'status_synced'): something else moved it, and this path must not write over whatever that was`. That is the caller's own work-order id and the set of states a close may leave from, nothing more. The 404 pre-check has already bound the id to the session's campus. The other sentences a 409 could carry are the engine's compare-and-swap and guard refusals (about the same card), or ones the model makes unreachable (an unknown cause, a blank actor, a missing order).

**A note-less close folds cleanly:** `B folded: [('human', 'dean-rivera', {'cause': 'released', 'wo_id': …, 'reason': None})]`, and `_fold_clean` found nothing quarantined.

**Fixtures.** I scanned all 468 added lines: no `@` apart from decorators, no run of 7 or more digits, no phone shape, no URL. The fixtures reuse existing fictional seats (`dean-rivera`, `seat-locksmith-day`, `dispatch.rivera`).

## 3. The actor pin in `test_human_act_actor.py`

**MIXED is the honest classification.** Four sites seal `workorder.closed`:
- `record_poll`: `system_job/workorder.record_poll` (store.py:431, 443);
- `abandon_draft`: `system_job/workorder.abandon` (:665-667);
- `close_work_order` with no `actor_ref`: `system_job/workorder.close` (:752);
- the console close: a human (:752-753).

Seating it HUMAN would make the fold refuse the three machine producers. `store/fold.py::HUMAN_ACT_LITERALS` is unchanged, so the fold's runtime behaviour for this literal is unchanged. No runtime code reads MIXED.

**The edit changes data, not how the pin checks.** The diff is +9/−1: one MIXED member with its comment, and the site entry going from `(1, ("workorder.linked",))` to `(2, ("workorder.linked","workorder.closed"))`. The AST scan's count of 2 is true: the manual entry and the close's `{"type": "human", …}` dict. No assertion code changed, tests stay at 10 → 10 and asserts at 37 → 37, and the module runs Ran 10 OK.

**Instrument or not (advisory).** I judge this an ordinary consequence of the change, not a checker or instrument change under rulings 64/89. The pin did its job: it fired on a new site that seals with a human actor. The maker answered with the only true classification and left the scanner, its counts and its assertions alone. For contrast, entry 1 in `exchange/CHECKER_CHANGES.md` did make a test file an instrument change, but that one altered the scanner's mechanism. If the orchestrator reads "a literal added to MIXED" as "a literal excused from a guard", it becomes a register entry plus the bypass door. I do not read it that way, because `workorder.closed` was never in the set of literals the fold refuses.

## 4. Tests

Environment: Python 3.14.3, psycopg 3.3.4, FastAPI 0.141.1, pydantic 2.13.4. Each module ran in its own process from the worktree root: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4449 python3 -B -m unittest -v packages.spine.tests.<module>`. That is container `spine-intake-test-pg-4449` on port 9950.

    test_tenancy_guard        Ran 11 tests in 15.923s   OK   rc=0
    test_suite_integrity      Ran 6 tests in 22.861s    OK   rc=0
    test_console_route_guard  Ran 7 tests in 0.019s     OK   rc=0
    test_workorder            Ran 74 tests in 17.236s   OK   rc=0
    test_console_dispatch     Ran 22 tests in 17.570s   OK   rc=0
    test_console              Ran 55 tests in 16.132s   OK   rc=0
    test_human_act_actor      Ran 10 tests in 16.053s   OK   rc=0
    test_assignment           Ran 28 tests in 15.513s   OK   rc=0
    test_verification         Ran 19 tests in 16.215s   OK   rc=0
    test_living_loop          Ran 18 tests in 24.457s   OK   rc=0   (last)

There was no FAIL, ERROR or skip. The only lines matching "skipped" are test names.

**Nothing was weakened in the tests:**
- test_workorder: 72 → 74 tests, 285 → 303 asserts.
- test_console_dispatch: 21 → 22 tests, 141 → 166 asserts.
- The five removed lines are docstring text, the replaced site entry, and one assertion message rewritten into a truer one.

**Sabotages (scratch copy).** The unmutated copy's control gave `Ran 8 tests … OK`.

| # | mutant | witness | verbatim result |
|---|---|---|---|
| S1 (brief) | `if cause == "done":` → `if False:` (store.py:772) | workorder `test_an_OWN_close_with_a_DONE_cause…`; dispatch `test_the_CLOSE_route…` | `FAILED (failures=1)` each. `Tuples differ: ('active', 'acknowledged') != ('active', 'work_done')` / *"a done close on an acknowledged card did not walk the track — option (B) built under an (A) ruling"*; dispatch: *"the human's done close did not walk the card to work_done"*. The ack twin stays green, correctly. |
| S2 (brief) | `sealed[1] == "done"` → `sealed[1] is not None` (assign/store.py:490) | `test_OUR_OWN_close_BEFORE_the_ack_walks_NOTHING_the_F008_guard` | `FAILED (failures=1)`: *"our own RELEASED close walked the track — F-008 (A) says a lease release walks nothing"* |
| S3 (brief) | `actor_ref=operator.handle` dropped (console_api.py:3265) | `test_the_CLOSE_route_seals_the_SESSIONS_human…` | `FAILED (failures=1)`: `{'ref': 'workorder.close', 'type': 'system_job'} != {'type': 'human', 'ref': 'dean-rivera'}`, *"the close sealed a machine actor — the human who closed it is missing from the record"* |
| S4 (mine) | the acknowledgment-time `done` read dropped | `test_OUR_OWN_DONE_close_BEFORE_the_ack_is_WALKED_by_the_ack` | `FAILED (failures=1)`: *"our done close came before the ack and the ack did not walk the track — no later event re-fires"* |
| S5 (mine) | the `done` walk moved out of the transaction | workorder (8) and dispatch close | **SURVIVES**: `Ran 8 … OK`, `Ran 1 … OK`. Only my probe P1 catches it: `FAILED`, `'closed' != 'linked'`; the work order is sealed closed and the card is half-walked to `in_progress`. |
| S6 (mine) | the helper loses its walk-through from `acknowledged` | all of test_workorder | `Ran 74 … FAILED (failures=2)`: `test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress` and `test_an_OWN_close_with_a_DONE_cause…`. Both callers are witnessed. |
| S7 (mine) | the close's `FOR UPDATE` removed | workorder (11, incl. FOREIGN_closed) and dispatch close | **SURVIVES**: `Ran 11 … OK`, `Ran 1 … OK`. Only my probe P6 catches it: `waited (s): [0.01]`, final `('active', 'acknowledged', …)` under a closed work order, i.e. stranded. |

After every mutation I ran `git checkout -- <path>`, and `git status --porcelain` printed 0 lines. The final sha256 digests are 9ad6225e… / f43ac676… / 938a9b38…, the same as the tip's.

`docker ps -a --filter name=spine-intake-test-pg-4449` showed the header only before, after the module runs, and at the end. Each run's teardown, or the next run's `start_db`, removed the container, so `docker rm -f -v` was not needed and I did not run it. I touched no other container.

## 5. The founder's boundary (advisory, for his digest)

**The question:** must `work_done` reached through our own store's close only ever be asserted by a named human? Or may a machine close (`system_job`) with cause `done` walk the card to `work_done`?

**What the code does today:**
- `close_work_order(…, cause="done")` with no `actor_ref` seals `{type: system_job, ref: workorder.close}` and walks the card to `work_done`. Nothing refuses it.
- The witness pins this deliberately: its `done` leg asserts the machine actor on a close that walks.
- The only production caller is the console route (console_api.py:3263-3265), and it always passes the signed-in session's handle. So no production path produces a machine `done` today.
- Their close (`record_poll`) already moves a card to `work_done` as a machine, under §5.3.
- Option (B)'s "Buys" line (*"`work_done` is never minted by an untyped system act"*) is still kept in one sense: a machine `done` is typed. A machine can still mint `work_done`, though.

**If he rules "a human only":** add one refusal in `close_work_order` (`cause == "done"` and `actor_ref is None` → ValueError) and flip that test leg.

## 6. Claims beyond evidence

**Held:**
- Ten module runs OK. I reproduced the ten modules named in my brief, with the counts above.
- The sabotages. I re-drove the brief's three; each failed its named witness.
- Every sentence in the commit message:
  - typed cause refused at the boundary (`test…RELEASE…`: `finished`, `Done`, `""`, `None` all refused, nothing moves);
  - done walks under the lock, in the sealing transaction (P1, P6);
  - one shared copy (AST check, S6);
  - released/cancelled walk nothing, and no `verification.*` word appears;
  - the ack walks a `done` close that came first (S4);
  - 401/404/409/422;
  - the machine close keeps `system_job`;
  - MIXED;
  - no migration and no new literal (no db/ or statespec file in the diff; `workorder.closed` is registered in 0002:45).
- The route count "TWENTY-FOUR": `grep -c '^@router.post('` gives 24 at the tip and 23 at the parent.

**The three "still open" items are all real:**
- **No web close control.** The only match for work orders under `web/src` is the lexicon line; nothing calls the route.
- **The lexicon.** `web/src/console/lexicon.ts:278` is `'event:workorder.closed': null`.
- **The 409 sentence.** The generic compare-and-swap sentence (quoted in §2) tells an operator whose own earlier close stands that "something else moved it". The maker disclosed this in a `ponytail:` comment at console_api.py:3267-3270.

**A prose nit.** `CloseIn`'s docstring says a bad cause is a 422 "before any connection opens". The session guard (`require_operator`) opens a connection to resolve the seat before FastAPI validates the body. Only the route's own connection is avoided.

## BLOCKING

none.

## Advisory

- **A1. A handle can pass for "their" actor at acknowledgment time.** Latent; not reachable today. Recommended cure: one predicate, ideally in this landing.
  - **The flaw.** The acknowledgment-time predicate (assign/store.py:488-490) reads `_actor.ref` and ignores `_actor.type`. Until this commit only machines sealed `workorder.closed`, so the ref alone identified "their" close. Now a human's handle is stored in that same field. The operators CHECK `^[!-~]{1,64}$` (0092:59-60) admits the handle `workorder.record_poll`.
  - **Driven in probe P3.** The seat was admitted. That human made a RELEASED close, then the owner acknowledged: `P3 tracks after a RELEASED close + ack: ('active', 'work_done', …)`, and the seal was `{'cause': 'released', '_actor': {'ref': 'workorder.record_poll', 'type': 'human'}}`. A released close walked the card, against the ruling.
  - **Not blocking, because no user can reach it.** Seats are created only by migration 0092 and `db/apply_harness.py`. Under SSO, a subject maps onto a seat that already exists and never chooses a handle. And any operator can already close `done` legitimately, so nobody gains power; the harm is a record whose cause contradicts its walk.
  - **Cure:** add `payload->'_actor'->>'type'` to the SELECT and require `system_job` for the "their close" branch.
- **A2. Atomicity and the lock are real but unwitnessed.** S5 and S7 survive every suite witness. My probes P1 (a forced refusal of the walk) and P6 (a concurrent holder of the card row) are ready-made shapes for two witnesses.
- **A3. The pre-ruling seal path is unwitnessed.** The F008 guard twin now uses `released`. P2 is the witness shape. There are no real rows, so the value is low.
- **A4. The 422 echo is family-wide.** It predates this commit. If "never echo a refused value" is meant as law, the cure is one app-level `RequestValidationError` handler that drops `input`, which is a cross-cutting change outside this unit.
- **A5. The 409 sentence is generic.** It also shows for a work order that never crossed. The maker disclosed this.
- **A6. F-007 (A) will need the same walk.** F-007 (A) is ruled but not built at this tip: `acknowledge_on_behalf` (assign/store.py:601-645) takes no step on the resolve track. So a `done` close (or their close) before an on-behalf ack leaves the card at `owner_assigned`, as it already does for their close. Whoever builds F-007 (A) must carry the acknowledgment-time walk, now including `done`, into that path.
- **A7. §5's machine-`done` question belongs in his digest.** It is his to rule.

## Could not verify

- **The maker's own report and runs.** I did not have the maker's report or the transcripts of its six sabotage runs. I re-drove three of them plus four of my own.
- **Which ten modules the maker ran.** I ran the ten my brief names.
- **Non-autocommit callers.** I did not drive a caller holding a non-autocommit connection with a transaction already open. By reading, the close becomes a savepoint, and it stays atomic until that caller commits. Every production caller uses the autocommit `_conn()`.
- **The ack-first interleaving with the real `acknowledge`.** P6 simulated the concurrent holder of the card row in raw SQL. The ordering where the close comes first is covered by `test_OUR_OWN_DONE_close_BEFORE_the_ack_is_WALKED_by_the_ack` and by the order the locks are taken in (card first, in `acknowledge`, `record_poll` and the close).

Scratch evidence, outside the repository: `…/scratchpad/d4449/` (module logs `run-*.log`, sabotage logs `s1…s7-*.log`, probes `probes/probe_store.py` and `probes/probe_route.py` with their logs, and the before/after status snapshots).

SAFE
