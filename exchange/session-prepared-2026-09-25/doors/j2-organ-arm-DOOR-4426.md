# DOOR 4426: J2 organ 9 + the fourth `sweep_stale` arm (branch `claude/j2-organ-arm-4422`)

*Independent checker, worker id 4426, Claude Opus 5.5. I built none of this. Report only: I edited no file in any worktree. Under ruling 89 only a BEHAVIOUR or SECURITY finding blocks.*

## The tip pinned

```
$ git rev-parse HEAD 9c4fcac58ed6e51b295d7cd198667074e50fac3c 9c4fcac5^ origin/claude/j2-organ-arm-4422 origin/main
8da1ea72c3e32f467371acd20ed271deadcef37d   (branch tip: adds only the maker report)
9c4fcac58ed6e51b295d7cd198667074e50fac3c   (the code commit reviewed)
50e5fd614d1db998ca000f3cfd6c0d83505d6955   (its parent = the stated base)
8da1ea72c3e32f467371acd20ed271deadcef37d   (pushed branch = tip)
555d21e45d93a373c92f6ebf99b384982c6759fc   (origin/main has MOVED one commit since the build: "shred: a model's paraphrase gets a home a shred can reach")
```
`git diff --name-only 50e5fd61..9c4fcac5` returns exactly the six files. `git diff --quiet 9c4fcac5 8da1ea72 -- packages db` reports no difference, so the tip adds nothing under `packages/` or `db/`. Worktree `git status --porcelain` is empty.

## 1 · Behaviour against rulings 74 and 75

**The arm's clock (ruling 74), `packages/spine/escalation.py:267-306`.**
- It uses the sealed value. A `LEFT JOIN LATERAL` reads `(s.payload->>'ack_deadline')::timestamptz` from the newest `route.resolved` row for the card (`:273-279`, `ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1`). The predicate is `CASE WHEN r.ack_deadline IS NOT NULL THEN r.ack_deadline < now() ELSE now() - c.created_at > make_interval(mins => %s) END` (`:285-288`). The 240-minute row is used only when no sealed deadline exists. When a sealed deadline exists, the row is never consulted, including for a card older than 240 minutes. HELD.
- The seal writer is `route_card` → `commit_action(..., "routing_success", payload)` with `"ack_deadline": outcome.ack_deadline.isoformat()` (`route/apply.py:343-373`). `REFINEMENT` maps `routing_success` and `manual_route` both to `route.resolved` (`statespec/model.py:760`, `:762`). The deadline is `now + ack` from the graph policy node per urgency (`route/resolve.py:206-210`, `:385-405`).
- An override-routed card carries no sealed deadline. `override()` (`route/apply.py:389-425`) seals the payload `{"owner_ref", "override_reason", "overrides": "routing_exception", "_actor"}` through `manual_route`, and it has no `ack_deadline`. Its `route.resolved` row is therefore the newest, `payload->>'ack_deadline'` is NULL, and the card falls to the row by birth age. HELD. The arm comment says "nothing else" and omits the `overrides` key (advisory A3).
- The 240-minute number is not hard-coded. It is `_clock_minutes(cur, "waiting_card_escalation")` (`escalation.py:153`, `:114-126`), which reads the ratified 0115 row (`0115:152`, 240) re-authorised by 0118 (`0118:31-37`). `_CARD_WAITING_BASES` is unchanged (`:110-111`). No policy key was added and no migration was touched. **No ratified number was widened.**
- The payload's `clock` value is correct in both branches. `{"clock": "ack_deadline", "deadline": <sealed>}` or `{"clock": "waiting_card_escalation", "clock_minutes": <row>, "card_created_at", "deadline": created_at + row}` (`:291-298`), plus `resolve` and `card_id` (`:303-304`), plus `_open`'s `kind`, `task_id` and `_actor` (`:330-333`). The kind is `card_waiting_owner_assigned` and the literal is `report.stale_escalated` (`:301-302`), exactly as ruling 74 names them.
- Idempotence: the arm goes through the unchanged `_open` (`:309-338`), `INSERT ... ON CONFLICT (tenant_id, card_id, kind) WHERE resolved_at IS NULL DO NOTHING`, against 0115's `escalation_one_open_per_kind` (`0115:62-64`, a partial unique index on the same columns, `WHERE resolved_at IS NULL`). This is witnessed by `test_the_routed_clock_is_IDEMPOTENT_across_beats`: the second sweep has `routed_tasks == 0`, with one task and one seal.
- The tuple predicate is `c.base='active' AND c.resolve='owner_assigned' AND NOT EXISTS (assignment_states a ... a.state IN ('assigned','assignee_acknowledged'))` (`:280-284`). The state vocabulary is exactly `('unassigned','assigned','assignee_acknowledged')` (`0007_retention_and_residue.sql:33-34`), and `mirrored_from_cmms` is a boolean column (`:37`), so the predicate is complete.
- `assign/store.py` is untouched (not in the diff).

**Is the sealed value's store ever emptied?** The maker's claim is "the fold marks rows folded, never removes them".
- The fold writes `event_staging` only as `UPDATE spine.event_staging SET folded = true` (`store/fold.py:451`, `:477`; the quarantine path copies the row out and also only marks it, `:463-480`).
- `git grep` for `DELETE FROM spine.event_staging` or `TRUNCATE ... event_staging` over production `packages db scripts tools web` (tests excluded) at `9c4fcac5`: 0 hits. It is also 0 hits at `origin/main` (`555d21e4`; its new 0124 does not mention `event_staging`).
- The only `UPDATE spine.event_staging` in production at either revision is the two fold lines above, which write `folded` only and never the payload.
- Tests do delete staged rows: `test_console.py:2129`, `test_console_quarantine.py:155,180`, `test_damper.py:70`, `test_human_act_actor.py:395`.
- **The schema does not forbid DELETE.** `crucible/BOOK_II_THE_RATIFIED_DESIGN.md:1400-1414` records "not forbidden by anything in the schema" (doubt-margin F3), and `0014:6`'s "never deletes" is a comment.
- The claim therefore holds as a fact of every production path, not as a constraint. The same invariant is already load-bearing for `compose_packet` (`workorder/store.py:47-53`) and `assign/store.py:455-461`. If a staged `route.resolved` were ever removed, the arm would fall to the 240-minute row and the payload would say `clock: waiting_card_escalation`. That is a disclosed degradation, not a silent one, and no path produces it. **Not a behaviour finding. Advisory A2.**

**Organ 9 and ruling 75, `packages/spine/worker.py:959-1053`.**
- It withholds on every beat. The `owed` predicate is at `:1003-1008` and the `elevated` predicate at `:1009-1012`. The count query `SELECT count(*) ... WHERE {owed} AND {elevated}` (`:1015-1017`) has no LIMIT, so every elevated card in the whole owed set is counted on every call. The window query is `WHERE {owed} AND NOT {elevated} ORDER BY c.created_at, c.card_id LIMIT CARDS_PER_BEAT` (`:1018-1023`). The belt inside the loop is `_card_is_elevated` then `withheld += 1; continue` (`:1035-1037`). Nothing is drafted for an elevated card, and `elevated_withheld` rides in the beat's return (`:1050-1052`) under `out["workorder"]` (`:1190-1191`).
- SQL equivalence to `_card_is_elevated` holds. The reader is `SELECT bool_or(shield_level = 'elevated') FROM spine.reports WHERE tenant_id=%s AND card_id=%s` → `bool(row and row[0])` (`route/apply.py:273-284`). The organ uses `EXISTS (SELECT 1 FROM spine.reports r WHERE r.tenant_id=c.tenant_id AND r.card_id=c.card_id AND r.shield_level='elevated')`. Both are true if and only if at least one of the card's reports is `elevated`, so a card with one elevated report among several is withheld by both. `bool_or` ignores NULLs and a card with no reports gives NULL→False; EXISTS gives false in both cases. `shield_level` is `CHECK IN ('default','elevated')` (`0004:76`). **Equivalent.**
- `draft_work_order` has exactly one production caller, this organ (`git grep` for `draft_work_order(` and `OwnStore(` outside tests finds only `worker.py:1030`, `:1038`), so no other path drafts for an elevated card.
- Empirically, `test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed` checks `elevated_withheld == 1` on two consecutive calls, no `work_orders` row and no `workorder.*` seal. It passes (my run, below).

## 2 · Security and tenancy

- The organ calls `assert_session_tenant(cur, tenant_id)` (`worker.py:1014`) before its first set read (`:1015`). The arm sits inside `sweep_stale`, whose guard is at `escalation.py:151`, before all four arms. Every organ and arm query carries an explicit `tenant_id` predicate and runs on the beat's single tenant-GUC connection. `event_staging` is under the `tenant_isolation` RLS policy (`0002:168`). The LATERAL joins on `s.tenant_id = c.tenant_id`. **No cross-tenant path found.**
- The organ has no new write path. It writes only through `draft_work_order(conn, tenant_id, card_id, port=OwnStore(conn, tenant_id))` (`:1030`, `:1038`). Its own SQL is three SELECTs. `OwnStore.create` is a SELECT (`workorder/store.py:715-733`). The arm writes only through the pre-existing `_open`.
- **No secret and no person-data were added.** A grep of the added lines for emails, URLs and phone numbers finds only `555-0177`, which is in the reserved fictional 555-01xx range and already in `test_workorder.py` at `50e5fd61`. The other fixture values are `dispatch.rivera`, `seat-locksmith-day` and `SEAT = "dean-okonkwo"`, and all of them pre-exist at `50e5fd61` (`test_assignment.py:100`, `test_stale_clock.py:33`, `:61`).
- **No sealed file, no P0 file and no migration were touched.** The six files are disjoint from `tools/session.py:108-121`'s `SEALED` list, from the P0 0124 files and from `db/migrations/`.
- The brief's literal `git diff --name-only origin/main..9c4fcac5` now lists 22 paths only because origin/main moved (it shows 555d21e4's 16 files as reverse differences). Against the stated base it is the six.

## 3 · The maker's deviation (set-read exclusion)

**Sound.** A withheld card never gets a work order, so it stays owed forever. With a per-card-only decision (design §3.1), ten older withheld cards would occupy the `LIMIT CARDS_PER_BEAT` (`worker.py:288`, 10) oldest-first window on every beat and starve every younger card. This is exactly the defect organ 6 records being refused for (`worker.py:868-875`: "leaving them to occupy the ten slots FOREVER … The EXISTS is what makes this window self-clearing").
- Already-ordered cards are excluded by the design's own pre-filter `NOT EXISTS work_orders ... state <> 'closed'`. That mirrors 0040's lease `WHERE state <> 'closed'` (`0040:79-81`) exactly and is not a deviation.
- **`elevated_withheld` counts the whole owed set:** the count query has no LIMIT (`:1015-1016`). The belt adds only cards elevated after the set read.
- One limit on the claim: the count and the window are two autocommit statements. A card elevated between them is in neither for that one beat, a transient undercount (A7). No elevation producer exists on main (design §2.6).
- **Organ order matches design §3.1:** `organ("ratified", ...)` at `:1180`, `organ("workorder", ...)` at `:1190`, `organ("stale", ...)` at `:1201`. The living-loop `stopped_before` roster lists `"workorder"` between `"ratified"` and `"stale"`.

## 4 · Tests (my runs, worker id 4426, from the worktree root, in the ordered sequence)

```
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_walk_join
Ran 1 test in 16.139s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_stale_clock
Ran 22 tests in 16.077s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_workorder
Ran 68 tests in 16.880s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_living_loop
Ran 18 tests in 23.801s
OK
$ docker ps -a --filter name=spine-intake-test-pg-4426
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```
The container `spine-intake-test-pg-4426` is on port 9927 (`db_util.py:24-27`). `test_living_loop`'s `tearDownClass` removed it.

**Two extra read-only probes, disclosed.** Both are from `scratchpad/door4426_probe*.py`. Each imports one of the four modules and wraps `worker.beat` to record its return. Neither changes a file.
- (i) The single test `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`. Its `tearDownClass` removed the container.
- (ii) The whole `test_stale_clock` module. It left the container up, and I removed it:
```
$ docker rm -f -v spine-intake-test-pg-4426
spine-intake-test-pg-4426
$ docker ps -a --filter name=spine-intake-test-pg-4426
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```
The harness allowed the removal. I touched no other container; `spine-intake-test-pg-4427`, `-1019` and `-732` were seen and left alone.

**Probe results.**
- (i) beat 1: `stale= {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0, 'routed_tasks': 1}`, `workorder= {'drafted': 1, 'in_flight': 0, 'push_failed': 0, 'elevated_withheld': 0, 'stranded': 0, 'failures': []}`. Beat 2: `routed_tasks: 0` and `drafted: 0, in_flight: 0`. `routed_tasks: 1` recurs at beats 4 and 11. See A1.
- (ii) the bare beat on the stale-clock campus: `workorder= {'drafted': 10, ..., 'failures': []}` and `errors= {}`.

**Nothing weakened by construction.**
- Test counts are 18→22, 66→68, 18→18 and 1→1, by `grep -c '^    def test_'` at `50e5fd61` vs `9c4fcac5`.
- The four removed test lines are restructurings. The `understood == 0` assertion is kept via `again`, and the chain-literal list gains `workorder.linked`. No skip or expectedFailure was added.
- The one `assertGreaterEqual(out["stranded"], 1)` (`test_workorder.py`, stranded test) has a stated reason, the shared class campus `T1`. It is paired with exact per-card assertions: one `draft` row and one `workorder.drafted` seal.
- Every new assertion can fail against a plausible defect, with the coverage gaps listed in A4.
- The added fixtures are fictional only (§2).

## 5 · The maker's claims, checked

| Claim (MAKER-REPORT-4422.md) | Result |
|---|---|
| Built on `50e5fd61`, unmoved | HELD at build time (parent = `50e5fd61`). origin/main has since moved to `555d21e4`. The file sets are disjoint (`comm -12` of the two name lists = 0), so a rebase is needed with no textual overlap. |
| Six files, +/− and line totals and sha256/16 | HELD, all six byte-for-byte (`git diff --numstat`; `git show 9c4fcac5:<f> \| wc -l`, `\| shasum -a 256 \| cut -c1-16`). |
| Organ placement, `assert_session_tenant` first, the pre-filter mirrors 0040, oldest first + card-id tiebreak | HELD (`worker.py:1014`, `:1003-1008` vs `0040:79-81`, `:1021`). |
| `EXISTS` ≡ `_card_is_elevated`'s `bool_or`; the count is over the whole owed set; the belt is kept | HELD (§1, §3). |
| "the fold marks rows folded, never removes them" | HELD for the fold and for every production path. The schema permits DELETE, and tests use it (A2). |
| `override()` seals no deadline | HELD. "nothing else" is slightly wrong: the payload also has `overrides` (A3). |
| Payload fields and the `routed_tasks` return key | HELD (`escalation.py:291-306`, `:330-333`). |
| Tests: 22/68/18/1 OK | HELD, reproduced independently (above). |
| "none weakened, skipped or deleted" | HELD (§4). |
| Fixtures fictional | HELD (§2). |
| Three trailers | HELD. `git interpret-trailers --parse` returns `Landing-Basis: ...`, `Co-Authored-By: Claude Fable 5.1 <...>` and `Claude-Session: ...`. |
| Pushed tip readable from `origin/claude/j2-organ-arm-4422` | HELD (`8da1ea72`). |
| Container 4422 "most likely still present" | NOT OBSERVED. My first `docker ps -a` listed only `-4427`, `-1019` and `-732`. I did not touch 4422 or investigate it. |
| `_log_beat` needs no change | HELD. Its filter is truthiness (`worker.py:1568-1570`), and sibling organs already return non-empty dicts every beat. |

## BLOCKING findings (behaviour or security)

None.

## Advisory findings (non-blocking under ruling 89)

- **A1 · The living loop now escalates its own card, unasserted.** `test_living_loop.py:100` fixes `NOW = 2026-08-12 14:00 UTC`, so `route_card` seals an `ack_deadline` weeks before the database's `now()`. The new arm then opens `card_waiting_owner_assigned` and sets `stale_pending = true` on the freshly routed card in beat 1 (and on the cards routed at beats 4 and 11; probe (i)). The flagship test passes without noticing. Production is unaffected: the only production callers of `route_card` (`walk.py:113`, `worker.py:911`) take the beat's `now`, which is wall-clock in `run_forever` (`worker.py:1134`). Worth either asserting it (the loop witnessing the arm on purpose) or noting it. The root is a mixed clock: the sealed value comes from the caller's `now`, and the arm compares it with the database's `now()`.
- **A2 · Staged rows are only conventionally permanent.** DELETE on `spine.event_staging` is not forbidden by the schema (BOOK_II F3). The arm, `compose_packet` and `assign/store.py` all depend on it. A BEFORE DELETE/TRUNCATE guard would make it law. That is a migration and his to decide.
- **A3 · Comment accuracy.** `escalation.py:250-251` says override seals "`owner_ref`, `override_reason`, `_actor` and nothing else". It also seals `overrides` (`route/apply.py:418-423`). The substance, no `ack_deadline`, holds.
- **A4 · Test gaps (the code is correct by reading).**
  - (a) No witness for a future sealed deadline on a card older than 240 minutes, which would prove the sealed clock replaces the row rather than OR-ing with it.
  - (b) The elevated test passes with either the SQL exclusion or the belt alone, so the deviation's own reason (window starvation) has no witness. An example would be 11 elevated cards older than one plain card.
  - (c) No organ-9 witness for a card with one elevated report among several.
  - (d) The stranded test's `stranded == SQL count` repeats the organ's own query, and its assertions cannot tell the pre-filter from the lease. The living loop's second-beat `in_flight == 0` is the pre-filter's only witness.
- **A5 · `failures` carry the exception sentence.** Organ 9 records `f"{type(exc).__name__}: {exc}"` (`worker.py:1048-1049`), where design §3.1 said id + type. `RedactedPacketView`'s refusal echoes the value (`workorder/contract.py:193-196`). This is the same pattern as organs 1 and 6 (`:539-540`, `:613-614`, `:952-953`). Packet strings are graph node ids constrained to `^[!-~]{1,64}$` (`0045:73`), so I found no person-data path.
- **A6 · Starvation ceiling for failing cards.** A card that raises before the lease INSERT on every beat stays in the oldest-first window, and ten such cards would starve younger ones. I found no deterministic cause: node ids are name-shaped by schema, and port failures leave `stranded` rows that exit the set. Worth one `ponytail:` line.
- **A7 · Transient undercount.** A card elevated between the count and the window statements is in neither for one beat. This is theoretical today, since there is no elevation producer.
- **A8 · Fail-loud blast radius.** One malformed `ack_deadline` string in any `route.resolved` payload in a tenant makes the whole arm's query raise on every beat. It is loud, in `errors["stale"]`, and arms 1-3 have already committed. The only writers are `route_card` (isoformat) and `manual_route` (absent), so this is not reachable today.
- **A9 · Re-open after resolution.** When a human resolves the routed task without assigning, it re-opens (and pages after hours) on the next beat, and assigning does not close it. This is the family behaviour of all four arms (design §3.2; `test_paging.py` `test_i`), not new.
- **A10 · Before landing.** Rebase onto `555d21e4`. Other beat-driving or sweep-calling modules (`test_confession`, `test_paging`, `test_triage_exits`, `test_model_routing`, `test_console_dispatch`) were run by neither the maker nor me. Organ 9 now drafts work orders on every beat in their campuses. The oracle decides.
- **A11 · Record note, not code.** The maker identifies as Claude Fable 5.1 (report header and commit trailer). The orchestrator's standing principle makes hands Opus 5.5 by default, with named exceptions.

## What I could not verify

- The full spine suite and the oracle (walled). This includes every module outside the four, in particular those in A10 and `test_pipeline::walk_known`.
- `sheets/DISPATCH_LANE.md`'s sealed-vs-typed mark (walled). Ruling 74 says it is untouched, and `assign/store.py` is untouched.
- Performance at volume of the per-card LATERAL. It is served by the index `event_staging_card_literal (tenant_id, literal, card_id)` (`0013:68-69`). I did not measure it.
- The history of the maker's container 4422.

SAFE

---

## ADDENDUM, 2026-09-24: re-check of `4275fdfd` (follow-up maker 4429), same door, worker id 4426

*Appended. The sections above are unchanged: they judge `9c4fcac5`, and the `SAFE` above is that verdict. This addendum judges the new tip. Report only: I edited no file in any worktree.*

### The tip pinned

```
$ git rev-parse HEAD origin/claude/j2-organ-arm-4422 4275fdfde590364745f62854c0fd7f09bb342448^ origin/main
4275fdfde590364745f62854c0fd7f09bb342448
4275fdfde590364745f62854c0fd7f09bb342448
8da1ea72c3e32f467371acd20ed271deadcef37d      (parent = the tip I reviewed; 9c4fcac5 unchanged beneath it)
555d21e45d93a373c92f6ebf99b384982c6759fc      (origin/main, still one commit ahead of the base; A10 stands)
$ git diff --numstat 8da1ea72..4275fdfd
223 0 exchange/journey2-wiring-2026-09-24/MAKER-REPORT-4429.md
5   4 packages/spine/escalation.py
47  0 packages/spine/tests/test_living_loop.py
14  0 packages/spine/tests/test_stale_clock.py
137 0 packages/spine/tests/test_workorder.py
12  2 packages/spine/worker.py
```
No sealed file, no P0 file and no migration is touched. `git status --porcelain` shows 0 lines before my runs and 0 lines after them.

### (1) The one production behaviour change: organ 9's `failures` carry the id and the type only

**The executable change is exactly one expression, confirmed by AST.** I compared `ast.dump` of each file at `8da1ea72` and `4275fdfd`:
- `escalation.py`: **0 AST lines changed**. A3 is comment-only.
- `worker.py`: the only AST change is the `JoinedStr` `f"{type(exc).__name__}: {exc}"` becoming `Attribute(Call(type, exc), '__name__')`, at `worker.py:1059-1060`. The A6 `ponytail:` block (`:1019-1025`) and the §3.1 comment (`:1054-1057`) are comments.

**No message text can leak through this entry.** It is now `{"card_id": card_id, "error": type(exc).__name__}`: a uuid string and a Python class name. Class names are fixed by code; I found no exception class whose name is built from data. The witness confirms this, and I confirmed it by sabotage in (3), mode `a5`.
- One scope note, not a regression. An exception raised outside the per-card `try` still reaches `beat`'s `organ()` wrapper as `errors["workorder"] = f"{type}: {message}"`. That covers the tenant guard and the three set reads (`worker.py:1014-1033`). Those sentences are code-owned and SQL-owned, the same for every organ, and are not person-bearing on any path I found. Organs 1 and 6 keep the message in their per-card failures, which is out of A5's scope (N4).

**No reader depended on the old string.**
- I ran `git grep -E "_draft_work_orders|elevated_withheld|\[\"workorder\"\]|'workorder'\]"` over every tracked path except the walled ones. Outside the tests and the exchange reports, it hits only `worker.py` itself (`:959`, `:998`, `:1061`, `:1201`).
- The only production consumer of a beat's return is `_log_beat` (`worker.py:1574`, fed at `:1610-1611`), which `json.dumps` it and parses nothing.
- The test readers are `test_workorder.py:2388` (`failures == []`), `:2423` (card-id membership) and the new `:2565`. None reads the message.

### (2) A1: the living loop asserts the arm on its own card

What it asserts:
- **Beat 1** (`test_living_loop.py:692-704`): `b1["stale"]["routed_tasks"] == 1`, and `_routed_tasks(card) == [True]`, which is all tasks of the kind, open or resolved (`:529-536`).
- **After beat 2** (`:720-737`): `again["stale"]["routed_tasks"] == 0`. Then, read from the folded chain (`_payloads`, `:1715-1723`, `spine.events`), the escalation's `(kind, clock) == ("card_waiting_owner_assigned", "ack_deadline")`, its `deadline` equals the card's own sealed `route.resolved` `ack_deadline`, and `NOW < deadline < datetime.now(timezone.utc)`.
- **At the story's end** (`:1109-1115`): still exactly one task, still open, and exactly one such seal in the chain.

**The story is truthful. I checked each clause against the bytes.**
- `NOW` is fixed in the real past because of 0051's freshness trigger: `test_living_loop.py:95-100`.
- `route_card` seals the deadline from the beat's `now`. `_beat` passes `now=NOW` (`:497-505`), and `resolve()` returns `ack_deadline=now + ack` (`route/resolve.py:206-210`).
- The loop's graph has only a `route_to` edge and no `governed_by` policy (`:397-403`). So `ack` is `_UNGOVERNED_ACK = 5 min` (`route/resolve.py:382`, returned at `:393`), and the deadline is `NOW + 5 min`.
- `sweep_stale` reads only the database clock (`escalation.py:134-139`).
- Production passes no `now`: `main` → `run_forever(..., understanding=..., window_at=...)` (`worker.py:1703-1705`) → `beat`'s `now or datetime.now(timezone.utc)` (`:1144`).
- The seal is read after beat 2 because `chain` (`:1179`) runs before `stale` (`:1211`).
- One wording nit: the comment says the beat "tells a named human". In `_beat` the page organ is unconfigured (no `window_at`), so what is witnessed is an open task a named human can answer, not a telling (N3).

**The assertion is sound.** `NOW < deadline` holds for any positive ack. `deadline < wall clock` holds for any clock after 2026-08-12T14:05Z. The database clock and the wall clock are the same host clock, and weeks of margin swamp any skew. The equality with the sealed `ack_deadline` pins that the arm used the sealed value.

**It pins the mixed clock rather than hiding it. I ran my own sabotage (below):**
- `a1`: the arm's LATERAL returns NULL, so it ignores the seal and falls to the 240-minute row. The flagship test goes red at beat 1 with `0 != 1 : {... 'routed_tasks': 0}`.
- `a1story`: the arm compares the sealed deadline with the story's `2026-08-12 14:00+00` instead of the database's `now()`, which un-mixes the clock. It goes red at the same line.

So the witness's green depends on the arm reading the sealed value and on the database clock being the arm's clock. It also names both clocks in the comment and in the `NOW < deadline < now` line. If either the fixture's clock or the sweep's clock changes, the test fails and says which story moved.

### (3) The four witnesses and the sabotage probes

**My instrument.** I did not reuse the maker's scripts. `scratchpad/door4426_sabotage.py` wraps `psycopg.connect` with a `cursor_factory` that rewrites ONE production query shape in process, or swaps one function in memory. It runs the named witnesses and counts the rewrites (`hits`). It edits no repo file, and all its runs use worker id 4426. Verbatim tails:

```
a  (arm: CASE → OR of the two clocks), the WHOLE test_stale_clock module
Ran 23 tests in 16.852s / FAILED (failures=1)
SABOTAGE a: hits=23 ran=23 failures=1 errors=0
  FAILED: test_a_FUTURE_sealed_deadline_keeps_an_OLD_card_off_the_row | ... the two clocks were OR-ed, not chosen
b  (maker's: organ 9's window loses `AND NOT {elevated}`; count query kept)  ELEVEN + BEAT_WITHHOLDS
Ran 2 tests in 16.022s / FAILED (failures=2)
SABOTAGE b: hits=3 ran=2 failures=2 errors=0
  FAILED: test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one | ... STARVED ...: {'drafted': 0, ..., 'elevated_withheld': 21, ...}
  FAILED: test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed | AssertionError: 2 != 1
bdesign  (the design's per-card-only shape: window exclusion removed AND the count query zeroed; belt alone)  same two tests
Ran 2 tests in 15.941s / FAILED (failures=1)
SABOTAGE bdesign: hits=8 ran=2 failures=1 errors=0
  FAILED: test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one | ... STARVED ...: {'drafted': 0, ..., 'elevated_withheld': 10, ...}
cboth  (count + window + belt all judge bool_and, "every report elevated", instead of "any")  test (c)
Ran 1 test in 15.831s / FAILED (failures=1)
SABOTAGE cboth: hits=5 ran=1 failures=1 errors=0
  FAILED: test_ONE_ELEVATED_report_among_SEVERAL_withholds_the_card | AssertionError: 0 != 1 : {'drafted': 1, ...}
csql   (SQL only)   Ran 1 test in 16.300s / OK   SABOTAGE csql: hits=4 ran=1 failures=0 errors=0
cbelt  (belt only)  Ran 1 test in 15.611s / OK   SABOTAGE cbelt: hits=0 ran=1 failures=0 errors=0
d  (window loses the work_orders pre-filter; lease kept)  PRE_FILTER + the old STRANDED test
Ran 2 tests in 15.588s / FAILED (failures=1)
SABOTAGE d: hits=2 ran=2 failures=1 errors=0
  FAILED: test_the_PRE_FILTER_not_the_LEASE_keeps_a_LIVE_order_out | '<card uuid>' unexpectedly found in ['<card uuid>'] : ... the pre-filter did not hold it
a5  (9c4fcac5's own `_draft_work_orders`, extracted with `git show` and exec'd into the worker module)  the A5 witness
Ran 1 test in 16.262s / FAILED (failures=1)
SABOTAGE a5: hits=1 ran=1 failures=1 errors=0
  FAILED: test_a_FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE | {'card_id': '<card uuid>', 'error': 'RuntimeError'} not found in [{'card_id': '<card uuid>', 'error': 'RuntimeError: <the fixture's fictional 555-01xx sentence>'}]
a1 / a1story  (see (2))  Ran 1 test / FAILED (failures=1), `0 != 1 : {... 'routed_tasks': 0}`, hits=1 each
```

**Reading, witness by witness.**
- **(a) Discriminates, and it is the only witness that does.** Under `a`, 22 of 23 tests stay green, so no earlier witness could see an OR-ed clock. This matches the maker's (a) result.
- **(b) Discriminates.** Under `bdesign` (the per-card-only design the maker deviated from), the pre-existing `test_the_BEAT_WITHHOLDS` stays green and only the new ELEVEN witness fails. That was my original A4(b) point, now closed.
  - A precision note on my own A4(b) wording (N5). Under the maker's narrower sabotage `b`, where the count query is kept, the old BEAT witness also turns red in an isolated run: the kept count plus the belt count the same card twice, giving `2 != 1`. The maker's (b) result reproduces.
- **(c) Discriminates the aggregation only when both layers are wrong, which is by construction.**
  - Under `cboth` it fails: the mixed card is drafted.
  - Under `csql` the belt still withholds it, and under `cbelt` the belt is never reached (`hits=0`) because the SQL keeps the card out of the window. So either correct layer alone keeps it green, exactly as the maker said.
  - That is why the maker did not sabotage (c): it is an organ-level outcome witness over a two-layer defence, and one-layer sabotage cannot turn it red.
  - Residual gap (N1): no witness pins the SQL's all-reports aggregation on its own. Under `csql` a mixed card would sit in a window slot while the belt counts it, which is the starvation shape again, for mixed cards only. The SQL is `EXISTS`, which is correct by reading (§1 above).
- **(d) Discriminates, and the pre-existing STRANDED test does not.** Under `d` the old test stays green, which confirms my A4(d) observation, and the new witness fails. This matches the maker's (d) result.
- **A5 (run, not only reasoned):** it fails against the reviewed commit's organ.
- **Not vacuous.** `_first_in_line` puts the witness cards at the head of the oldest-first window (`test_workorder.py:2449-2461`; for (b), all eleven elevated cards are older than the plain card, and the plain card is older than every other `T1` card). The sabotage runs above show each witness red when its guard is removed.
- **Isolation holds.** Each new organ witness runs inside `with self.conn.transaction()` and is abandoned by the pre-existing `_RollbackProbe` (`test_workorder.py:45`); the store's own transactions nest as savepoints. The full-module run keeps the pre-existing exact `elevated_withheld == 1` green (below).

### (4) Re-runs: worker id 4426, from the worktree root, in the ordered sequence

```
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_walk_join
Ran 1 test in 16.559s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_stale_clock
Ran 23 tests in 16.307s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_workorder
Ran 72 tests in 17.947s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest -v packages.spine.tests.test_living_loop
Ran 18 tests in 25.526s
OK
$ docker ps -a --filter name=spine-intake-test-pg-4426
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
$ git status --porcelain | wc -l
0
```
The counts are the expected 1, 23, 72 and 18. By `grep -c '^    def test_'`, `8da1ea72` → `4275fdfd` goes 22→23 and 68→72; living loop and walk-join are unchanged.

Container handling:
- The `test_living_loop` tearDownClass removed my container after the ordered run.
- The sabotage runs re-created and removed it through the harness's own `start_db`/`stop_db`. The last runs were living-loop runs, whose teardown removed it.
- The final `docker ps -a --filter name=spine-intake-test-pg-4426` shows it absent, so no manual `docker rm` was needed.
- I touched no other container.

### (5) Is anything weakened?

**No.**
- `git diff 8da1ea72..4275fdfd -- packages/spine/tests | grep -c '^-[^-]'` → `0`: no test line was deleted or edited.
- No skip or expectedFailure was added.
- An AST pass over all four test modules shows no duplicate method names in any class at `4275fdfd`, so no new helper silently replaces an existing one. This is the `_payloads` trap the maker hit and cured, which I checked independently.
- The new imports (`contextlib`, `unittest.mock`) shadow no existing name.
- The added fixture values are fictional: `rowan.second@example.edu` and `555-0199`, in the file's own `@example.edu` / `555-01xx` register. The others are pre-existing.

### Maker 4429's claims, checked

| Claim | Result |
|---|---|
| Parent `8da1ea72`; one commit; three trailers | HELD. `git interpret-trailers --parse` gives `Landing-Basis`, `Co-Authored-By: Claude Opus 5.5` and `Claude-Session`. |
| File table: +/−, lines after, sha256/16 (five files) | HELD byte-for-byte: 1710/`2d88e679…`, 403/`09da2ae6…`, 629/`ef23f815…`, 2570/`23173781…`, 2286/`c0ef6d81…`. |
| Test counts 23/72/18/1, all OK | HELD (reproduced above). |
| Zero deleted lines in the test files | HELD (0). |
| A3: override seals exactly four keys | HELD (`route/apply.py:418-423`). The comment is now accurate. |
| A1 facts: ungoverned ack 5 min; no `governed_by` in the loop graph; `main` passes no `now`; `:1144`; chain `:1179` before stale `:1211` | HELD, every line. |
| Sabotage (a), (b), (d) fail when their guard is removed | HELD, reproduced with my own instrument. |
| (c) not sabotaged because either layer alone keeps it green | HELD (`csql`, `cbelt`). It turns red when both are wrong (`cboth`). |
| A5 fails against the old f-string "by reading" | HELD, and now RUN (`a5`). |
| A6 marked with its ceiling and upgrade path | HELD (`worker.py:1019-1025`). |
| Only one line of production behaviour changes | HELD (AST, above). |

### Disposition of my earlier advisories

- **Cured:** A1, A3, A4(a), A4(b), A4(d), A5.
- **Cured with a residual:** A4(c), now N1.
- **Marked:** A6.
- **Open and out of this unit's scope:** A2 (a migration, his to decide), A7, A8, A9, A10 (rebase onto `555d21e4`; `test_confession`, `test_paging`, `test_triage_exits`, `test_model_routing` and `test_console_dispatch` still unrun; the oracle decides), A11.

### BLOCKING findings on `4275fdfd` (behaviour or security)

None.

### New advisory findings (non-blocking under ruling 89)

- **N1 · The SQL's all-reports aggregation has no isolated witness.** Under `csql` (a wrong SQL aggregation, correct belt), (c) stays green while a mixed-report card would occupy a window slot. The code (`EXISTS`) is correct by reading. A witness would need eleven mixed-report cards older than one plain card.
- **N2 · Ruling 74 makes the ungoverned clock load-bearing: 5 minutes.** A seat with no `governed_by` policy node, or an urgency its policy does not name, seals `_UNGOVERNED_ACK = 5 min` (`route/resolve.py:378-383`, `:393`, `:404`, "the TIGHTEST clock"). On such a campus the fourth arm opens a task, and after hours organ 8 pages it, for every routed card left unassigned five minutes after routing. The living loop's graph is exactly such a campus. This is a faithful reading of the ruling and pre-existing sealed behaviour, not a defect of this change. The orchestrator may want the founder to know which number his ruling now reads on an unpoliced graph.
- **N3 · Wording.** In the living-loop comment, "tells a named human" is more than the witness shows: organ 8 is unconfigured in `_beat`, and an open task is what is asserted. The module docstring's story table still omits the escalation (the maker's own item 5).
- **N4 · Message text in other channels.** `errors["workorder"]` from `beat`'s `organ()` wrapper still carries `type: message` for exceptions raised outside the per-card loop, as for every organ. Organs 1 and 6 keep messages in their per-card failures. No person-data path was found; this is the pre-existing family pattern.
- **N5 · A correction to my own A4(b) wording.** The old BEAT witness was blind to the design's per-card-only shape (`bdesign`: green). It is not blind to every removal of the window exclusion: with the count kept (`b`) it double-counts and goes red in an isolated run.

### What I could not verify

- The oracle, and every module outside the four (walled; A10).
- The maker's own scratchpad scripts (`m4429_*.py`). I did not read or run them; I reproduced their claims with my own instrument.
- Whether maker 4429's container was removed (not mine).

SAFE

---

## ADDENDUM 2, 2026-09-24: the landing fix `3718a6a1` (tenancy-guard cure), same door, worker id 4426

*Appended. Nothing above is changed. I edited no file in any worktree and spawned no agents.*

**The tip is pinned.** `git rev-parse HEAD` in `land-j2` gives `3718a6a1cfb27561fc57f96cc3b69be5551a4a89` on `claude/land-j2-2026-09-24`.
- Its parent is `a4b40fc1`, and the branch's merge-base with `origin/main` is `b3c9bc5a`, which is the current `origin/main`.
- The landing branch carries the code I judged. `git diff --stat 4275fdfd a4b40fc1` over the six unit files (`worker.py`, `escalation.py`, and the four test modules) prints nothing, so they are byte-identical to what the first addendum judged.

**(1) The diff.** `git diff --numstat 3718a6a1^ 3718a6a1` gives `6  5  packages/spine/worker.py`, and that is the only file.

**No other line moved (AST check).**
- Of all top-level defs, only `_draft_work_orders` differs. Module-level statements are unchanged.
- Inside it, the two hunks are the only changes: the count statement (−2 +3) and the window statement (−3 +3).

**The placeholders match the parameters.** I rebuilt each statement from the function's own `owed` and `elevated` fragments. `owed` carries one `%s` and `elevated` carries none.

| statement | placeholders | parameters |
|---|---|---|
| count, `worker.py:1015` | 2 | `(tenant_id, tenant_id)` |
| window, `worker.py:1027` | 3 | `(tenant_id, tenant_id, CARDS_PER_BEAT)` |

Each statement's first literal part now reads `...FROM spine.cards c WHERE c.tenant_id = %s AND `.

**The rows are identical.** The predicate is the same tenant conjoined twice, and the ORDER BY and LIMIT are unchanged.

**The cure is real, not an evasion.** I drove the guard's own pure detector, `test_tenancy_guard._unscoped_statements`, over `worker.py`:
- At `a4b40fc1`: `unscoped hits: 2`, for `spine.cards` in the count read and in the window read.
- At `3718a6a1`: `unscoped hits: 0`.

Before the fix both reads were already tenant-scoped at runtime through `{owed}` (§2 of my first review). The refusal was about what the static guard could see, not a cross-tenant leak, and the cure changes no result set.

**(2) Runs,** from the `land-j2` root with worker id 4426:
```
$ SPINE_TEST_WORKER=4426 python3 -m unittest packages.spine.tests.test_tenancy_guard
Ran 11 tests in 15.952s
OK
$ SPINE_TEST_WORKER=4426 python3 -m unittest packages.spine.tests.test_workorder
Ran 72 tests in 17.143s
OK
```

**(3) Clean-up.**
- `git status --porcelain | wc -l` gives `0` before and after the runs, and HEAD is still `3718a6a1`.
- `docker ps -a --filter name=spine-intake-test-pg-4426` shows no rows afterwards. Both modules' `tearDownClass` stop the database, so I needed no manual `docker rm`.
- I touched no other container.

**BLOCKING (behaviour or security) on `3718a6a1`:** none. There are no new advisories. The earlier ones (A2, A7-A11, N1-N5) stand as recorded.

SAFE
