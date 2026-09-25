# DOOR 4471: U11g, the reopen performer and the off-span guard (`92bed13b`)

**Checker:** worker 4471, Claude Opus 5.5. I built none of this, spawned no agents, and wrote nothing in the reviewed worktree.

**Ruling 89:** only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.

**Scratch evidence:** `scratchpad/doors/u11g-4471/`: `logs/tip/` (the 17 modules), `logs/sab/` (every sabotage and widening run), `logs/land/`, the probe logs, `probes/probe_lc_4471.py`, `probes/probe_route_4471.py`, `probes/probe_conf_4471.py`, `sabotage.py`, `run_mods.sh`.

**Three departures from the brief, all deliberate:**

- **Where the sabotages and probes ran.** The brief says "in place" but also calls the reviewed worktree read-only. I ran them in a detached scratch worktree at the same commit, `git worktree add --detach … 92bed13b6d16…`. After every sabotage I restored with `git checkout -- <path>` and got `git status --porcelain` = 0 lines (10 of 10, plus both widening experiments). That worktree has been removed.
- **One network call.** Item 7 said "fetch first", so I ran `git fetch origin` once. It touched only the git remote, and `origin/main` was already at `3f0d8c1c`.
- **One tree walk.** I ran one `find . -name '*.pyc' -newer <marker>` over the reviewed worktree to prove nothing was written. It read directory names only, opened no file, printed nothing from a walled path, and matched 0 files.

## Tip pinned

- **Start and end.** `git rev-parse HEAD` = `92bed13b6d1657ef7b84c4ed57f5f5484333f674`, branch `claude/u11g-reopen-guard-4468`, and `git status --porcelain` = 0 lines.
- **Ignored listing.** It was identical before and after (20 `__pycache__` lines, `diff` rc 0). Every run used `PYTHONDONTWRITEBYTECODE=1 python3 -B`.
- **Parent.** The one parent is `4cf9788f`. `git diff --numstat` matches the brief file by file:
  - `console_api.py` 63/8, `confession.py` 120/55, `correction.py` 73/0, `reassess.py` 7/0, `fold.py` 5/0
  - `test_console_holds` 97/6, `test_human_act_actor` 10/1, `test_lifecycle` 173/7, `test_notify_compose` 80/0
- **No test was weakened.** The 14 removed test lines are:
  - a fixture signature widened (`resolve=`);
  - an import list extended;
  - `_lawful` widened to hydrate overlay, `prior_terminal` and `stale_pending`, which makes I2 and I7 checkable;
  - one docstring line;
  - the pin `"notify/correction.py": (1, …)`, moved to `(2, ("correction.issued", "card.reopened"))`.

## Verdict in one paragraph

U11g does what it claims, and I found no BEHAVIOUR or SECURITY defect in its own bytes.

- **The reopen performer.** It is the statespec's own edge, written as a compare-and-swap under the card lock.
  - It is faithful by construction: the guard reads `base` alone, the effect moves `base` and `prior_terminal` alone, and the literal comes from `REFINEMENT`. 0003's I7 CHECK is therefore satisfied by construction too.
  - It reopens from all four REOPENABLE bases. The row, the seal, the fold as a human act and I1–I7 all hold.
  - It refuses eight other bases (nine shapes) by name and writes nothing.
  - It answers one flat 404 across the campus wall, and 401 for no session, a forged cookie and a seat made inactive.
- **The off-span confession.** It is refused by name on all five off-span bases at `protect_complete`, and the bytes are identical afterwards.
- **The reopened card.** The confession rides the frozen audience: no slot, no `impact.expanded`, and `protect` untouched. Over the real send it reaches exactly the named harmed people. I1–I7 hold throughout, and `terminals_unblocked` is true at the end.
- **Reassess.** It now completes the track.
- **The notice-first lock.** It is load-bearing. Without it, approve and reject deadlock, both in the maker's witness and in my own race with a different pause point.
- **Tests and landing.**
  - All 17 modules are green.
  - The maker's four sabotages and four of my own behave as reported.
  - On `origin/main`, where U11f already sits as `c33ea6b2` with the same patch-id, the cherry-pick is conflict-free, then U2g on top is conflict-free too, and everything I ran on the combined bytes is green.
- **Outside the unit.** Finding (1) becomes BEHAVIOUR once U11e lands. I drove it: a resting draft is approved on a `resolved` card, the worker arms it, and I5 breaks. It gates U11e, not U11g.
  - The brief's literal one-line widening turns 82 existing tests red, because their fixtures approve on `triaged` cards.
  - An off-span form of the widening keeps those four modules green and refuses both driven shapes.

---

## 1 · The reopen performer

All probe lines below were driven on the reviewed bytes (the `probe_lc_4471` run: `Ran 12 tests in 16.640s` · `OK`; the `probe_route_4471` matrix run: `Ran 1 test in 16.437s` · `OK`).

**Every REOPENABLE base (P1).** Each is written with 0003's CHECKs satisfied, then `reopen_for_correction(…, actor_ref="dean-rivera", reason=…)`:

- `P1 resolved -> ('reopened_for_correction', 'resolved', 'verified_resolved', 'protect_complete') staged [('card.reopened', {'_actor': {'ref': 'dean-rivera', 'type': 'human'}, 'reason': 'harm found after the card closed', 'prior_terminal': 'resolved'})] broken before [] after []`
- The same holds for the other three bases:
  - `resolved_pending_proof` → `(…, 'resolved_pending_proof', 'verified_resolved', 'protect_complete')`
  - `closed_unverified` → `(…, 'closed_unverified', 'closed_unverified', 'protect_complete')`
  - `closed_not_campus` → `(…, 'closed_not_campus', 'none', 'none')`
  - In each case `broken after []`, and the return is `{card_id, base, prior_terminal, reopened_by}`.
- `verified_resolved` and `protect_complete` are kept, which 0003's I3 needs for the return to `resolved`.
- **The fold.** `P1 fold resolved [('human', 'dean-rivera', {'reason': …, 'prior_terminal': 'resolved'})]`, and the same for all four. `P1 quarantined card.reopened 0`.
- **Through the route (R5/R7).**
  - All four bases answer `200 {'card_id': …, 'base': 'reopened_for_correction', 'prior_terminal': <base>, 'reopened_by': 'dean-rivera'}`.
  - `_fold_clean` passes, and the sealed actors are `[('human', 'dean-rivera')]` for each.

**Refused by name, nothing written (P2).** For each shape, I compared the card row (`c::text`), its audience rows, its notice rows, its approval count, its staging rows and its snapshot count, before and after. All were identical.

- The shapes were `triaged`, `received`, `understanding`, `triage_review`, `routing_exception`, `active`/`guiding`, `active`/`protect_complete`, `merged`/`protect_complete`, and an already `reopened_for_correction` card.
- Each raised `ValueError card '…' is '<base>': §5.9 reopens for correction only from closed_not_campus · closed_unverified · resolved · resolved_pending_proof (a merged card reopens through its survivor, never here)`.
- Through the route (R4/R6) the answers were 409 for `triaged`, `active` and `merged`, and for a second reopen of the same card.

**Blank names, absent ids and the other campus (P3, R1–R3).**

- **Blank actor or reason.** Each is a `ValueError` before any read: `a reopen is a named human's act — never anonymous` and `a reopen states why a closed record is being reopened`. The card is unchanged.
- **Absent id.** `LookupError no card '…' is readable in this tenant`.
- **Another campus's `resolved` card, asked in this tenant.** The same `LookupError`, and that card is byte-identical.
- **That card asked under the other tenant's id on this session.** `assert_session_tenant` refuses it with a `ValueError` (`the session's tenant is UUID('…0001') and this work is for '…'`).
- **At the route.**
  - An absent id and the other campus's card both answer 404. `same detail: True`, and `== _FLAT_MISS: True`.
  - Unauthenticated calls are refused: `R1 no session -> 401`, `R1 forged cookie -> 401`, and `R1 signed-in seat made INACTIVE -> 401`. The last is `spine.operators.active = false`, the non-operator case.
  - Bad bodies are 422: `{'reason': 'ok', 'reopened_by': 'ghost'}`, `actor_ref`, `""`, `"   "` (the in-handler twin, whose sentence is `a reopen carries its reason — …`), `two\nlines`, `tab\there`, 2001 characters, `{}`, and a non-UUID path.

**Races (P11, P12).**

- **Two reopens of one card.** The first was paused inside its transaction, after its lock and update. The second was seen waiting on a lock, and then refused by name: `{'waited': True, 'first': 'ok', 'second': "ValueError: card '…' is 'reopened_for_correction': §5.9 reopens for correctio…"} card.reopened staged 1`.
- **A confession racing a reopen at pending-proof.** The confession waited at the card lock. After the reopen committed, it read the new base and took the frozen path: `{'waited': True, 'reopen': 'ok', 'confession': '<notice id>'} ('protect_complete', ['served']) impact.expanded 0 broken []`.

**The bypass of `commit_action`, judged.**

- **Measured (P4).** On a `resolved` card:
  - `P4 commit_action base-only -> ('CheckViolation', 'prior_terminal_discipline')`
  - `P4 commit_action {'expect_resolve': 'verified_resolved'} -> ('CheckViolation', 'prior_terminal_discipline')`
  - The card is unchanged after both.
  - The engine's fiction would also write `resolve='none'` and `protect='none'` in base-only mode (`P4 fiction effect …: reopened_for_correction none none`), which is the clobber the maker names.
- **Faithful to the model.**
  - The guard is `lambda s: s.base in REOPENABLE` (`model.py:326`). It reads `base` alone, so `CardState(base=Base(row[0]))` (`correction.py:146`) is exact rather than a fiction, and the base is read under the lock in the same transaction (`correction.py:139-143`).
  - The effect is `_set(s, base=REOPENED_FOR_CORRECTION, prior_terminal=s.base)` (`model.py:327`). The UPDATE writes exactly those two columns from `after` (`correction.py:155-158`), and every other axis stays as stored, which is what the effect also does. So the stored after-state equals `effect(real before)`.
  - The literal is `_literal("reopen_for_correction")`, which reads `REFINEMENT` → `("card.reopened",)` (`model.py:793`), staged in the same transaction (`correction.py:160-167`).
- **The CHECK is satisfied by construction.**
  - `prior_terminal_discipline` holds because the base is `reopened_for_correction` and `prior_terminal` is the old base, which is non-null.
  - The column CHECK `prior_terminal IN (4 values)` holds because the guard admits only REOPENABLE, and REOPENABLE is exactly those four.
  - I2, I3 and I4 are vacuous on `reopened_for_correction`.
  - Sabotage S2 below shows the column CHECK is the backstop when the guard is skipped. D4 shows `prior_terminal_discipline` is the backstop when `prior_terminal` is not written.
- **Is a unit now owed that makes `commit_action` read the real axes and write `prior_terminal`? Yes (advisory, A3).** This is the fourth hand-rolled mover beside the engine:
  - U11d's `complete_protect`;
  - U11e's `resolve_pending_proof` CAS (at `701a7d00`, `worker.py::_terminal`);
  - U11f/U11g's `impact_expanded` CAS in the confession;
  - U11g's reopen.

  The next movers the model already declares cannot ride today's engine at all. `reterminalize` clears `prior_terminal`, and its guard reads obligations, notices, overlay and stale. `reopen_verdict_error` also clears `prior_terminal`. The unit should be named "the engine reads the real card", and it is owed before the reterminalize performer.

## 2 · The guard and the frozen path

**Off the live span, every base at `protect_complete` (P5).**

- The card was completed (`_completed`), minted while active, then written to each base in turn.
- Each got `compose_and_approve_confession` → `ValueError card '…' is '<base>' with its protect track complete: a confession seats a newly owed audience only while the card is active, … The route is reopen_for_correction (POST /cards/{id}/reopen; a merged card reopens through its survivor) …`.
- Each gave `identical: True broken []` (the same six-part bytes comparison as P2) for `resolved_pending_proof`, `resolved`, `closed_unverified`, `closed_not_campus` and `merged`.
- So there is no slot, no `impact.expanded`, no notice and no approval.

**Through the console route at pending-proof (C1).** The harming notice was flown over `run_send` to the harmed resident and one bystander, and then resolved. The card was written to `resolved_pending_proof`, and the correction was sealed and folded.

- `C1 confession route on pending-proof -> 409 card '…' is 'resolved_pending_proof' with its protect track complete: …`. The detail contains `POST /cards/{id}/reopen`.
- **What the 409 left behind (finding 2, measured):** `{'snapshots': (1, 2), 'staged': ([…'impact.assessed'…], […'impact.assessed', 'impact.assessed'…])}`. So the only effects are one new `impact_snapshots` row and one new staged `impact.assessed`. Notices, approvals, the outbox, the card row and the audiences are all unchanged.
- **The orphan itself:** `harm_correction True recipient_count 1 trace keys ['corroborated_by_one_reason', 'declared', 'edge_types', 'high_need', 'reason_count', 'reason_refs', 'stale', 'under_doubt'] | the operator's words in the snapshot row: False | staged impact.assessed: … words in it: False | approvals binding it: 0`. See §6(2).

**The route the 409 names, then the confession (C2, C3).**

- `C2 reopen route -> 200 {… 'base': 'reopened_for_correction', 'prior_terminal': 'resolved_pending_proof', 'reopened_by': 'dean-rivera'}`.
- `C2 confession route on the reopened card -> 200 {… 'state': 'approved', 'approved_by': 'dean-rivera', …}`.
- `C2 confession slot 0 approved bound to the orphan: False | audiences True | protect protect_complete | impact.expanded 0 | broken []`.
- `C3 confession sent to ['+15550170'] | harming notice reached ['+15550170', '+15550171'] | reach outcomes {'corr-001': 'reached'}`.
- `C3 after the confession resolves: reopened_for_correction protect_complete ['served'] broken [] terminals_unblocked True`.

**Two slots, and the maker's own witness.**

- The maker's test (one slot) is green: `test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience`, inside `Ran 28 … OK`.
- In my P7, a confession was made while active (slot 1 seated, `impact.expanded` 1), then the card was resolved, reopened, and given a second confession:
  - `P7 notices (id, slot, state, harm_correction): [(0, 'notice_resolved', False), (1, 'notice_resolved', True), (1, 'approved', True)] harming notice slot [0]`
  - `P7 c2 bound True audiences unchanged True ('protect_complete', ['served', 'served']) impact.expanded 1 broken []`
  - Flying and resolved, `broken []`, then `terminals_unblocked True`, and `reterminalize enabled True`. The model would let the card return here, but nothing performs that edge (A4).

**`(active, guiding | protect_complete)` still reopens the track.**

- U11f's two witnesses are green: `test_a_CONFESSION_REOPENS_a_completed_track…` and `test_a_CONFESSION_on_a_GUIDING_track…`.
- P7's active-time confession shows the same live behaviour: `('protect_complete', ['served', 'served']) impact.expanded 1` after it flew and resolved.

**Is `MAX(audience_idx)` the right slot? Who does the correction reach? No BEHAVIOUR finding.**

- A slot carries no people. `spine.audiences` is `(tenant_id, card_id, audience_idx, status, discharge_reason, discharged_by, created_at)` (`0003_cards_and_tuple.sql:87-101`). No membership column exists, and no consumer derives recipients from `notices.audience_idx`: `grep audience_idx` in non-test spine finds only slot bookkeeping in `protect.py`, `lifecycle.py:389`, `holds.py`, `draft.py` and `compose.py`.
- The send resolves recipients from the approval's snapshot (`send.py:499-510`, `a.artifact->>'snapshot_id'`). The confession's approval binds its own fresh mint (`bound … True`; `bound to the orphan: False`). That mint is `mint_correction_audience`'s snapshot of exactly the named `harmed_recipients` (`confession.py:88-227`: "the audience is NAMED, not computed").
- So the correction reaches every person the human named, and only them. That is identical to the active-state C1 law, and it is G-4's letter: "a harm_correction reaches those `harmed_recipients[]`".
- It does not reach the harming notice's other recipients in either state. That is C1's design, not the slot: C3 above shows the bystander reached by the harming notice and not by the confession.
- The slot only decides which served or discharged row the notice's foreign key points at. `_end_notice` re-marks only `unserved` slots (`lifecycle.py:383-392`), so the frozen audiences never move (`audiences True`).
- The one reading that would reach the whole audience of record is the reopen row's "fresh notice lifecycle on the frozen audience-of-record" for a non-harm material-error correction. That is unbuilt in both states, and it is not U11g's.

## 3 · Reassess and the race

**P6's shape (P9).**

- `P9 before reassess ('guiding', ['served']) broken []`
- `P9 reassess invalidated -> ('protect_complete', ['served']) broken []`
- `P9 re-approval -> card '…' has completed its protect track — …`
- The maker's `test_a_REASSESSMENT_taking_the_LAST_notice_out_of_flight_completes` is green.
- The lock order is notice (the CAS, `reassess.py:196-208`) then card (`complete_protect`, `reassess.py:216`), the same as `_end_notice` and `record_approval`.

**Approve against reject on one draft, with my own pause point (P10).** I patched `compose.artifact_hash`, which `record_approval` evaluates inside its write transaction after both of its locks. That is a different point from the maker's `snapshot_commitment`. The reject ran on a second connection, a third connection watched `pg_stat_activity`, and both actors ran under `statement_timeout = '15s'`.

- **At the tip:** `{'waited': True, 'approve': 'ok', 'reject': "ValueError: notice '…' cannot be rejectd: it is 'approved' and reject moves only from d…"} final notice state approved`.
- **With the notice-first lock removed (S4):** `{'waited': True, 'reject': 'DeadlockDetected: deadlock detected\nDETAIL:  Process 966 waits for ShareLock on transaction 929; blocked by process 965.…', 'approve': 'ok'}`.
- **The maker's witness under S4:** `AssertionError: DeadlockDetected('deadlock detected … CONTEXT:  while locking tuple (0,20) in relation "cards"') is not an instance of <class 'ValueError'>`.

## 4 · Security and tenancy

**Every new or changed statement carries its own tenant and uses `%s` parameters:**

1. `correction.py:139-141`: `SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE`. `assert_session_tenant` runs first (`:138`).
2. `correction.py:155-158`: `UPDATE spine.cards SET base = %s, prior_terminal = %s WHERE tenant_id = %s AND card_id = %s AND base = %s`, with 5 placeholders and 5 parameters.
3. `correction.py:160-167`: `INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) VALUES (%s, %s, %s, %s)`. The tenant is a value, and the card is the one just read under the tenant predicate.
4. `confession.py:447-449`: `SELECT base, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE`, changed from `SELECT 1`.
5. `reassess.py:216`: `complete_protect(cur, tenant_id=…, card_id=…)`. Its lock, CAS and three subqueries each carry `tenant_id = %s` (`lifecycle.py:207-230`), and the notice-to-card binding was verified first (`reassess.py:86-96`).
6. The route has no SQL of its own. The tenant comes from `SPINE_TENANT_ID`, and `_conn()` seats the same GUC.

**No SQL is built with f-strings.** The added lines hold f-strings only in the `ValueError`/`LookupError` sentences (`confession.py:544`, `correction.py:144-152`). The literal `{id}` in the confession's sentence sits in a non-f fragment, so it prints as written.

**The seal cannot be staged without a human (P13).** I folded hand-staged rows:

- `{'no _actor': ([], ['human-act literal without its human: card.reopened'])`
- `'human blank ref': ([], ['human-act literal without its human: card.reopened'])`
- `'declared system_job': ([('system_job', 'zq.probe')], [])}`

A declared machine actor folds faithfully; that is ruling P-5's line, unchanged. The one producer always writes `{"type": "human", "ref": actor_ref.strip()}` after refusing a blank name. D2 below shows three witnesses go red if it ever writes `system_job`.

**The route.** It is behind `Depends(require_operator)`, which is asserted by identity in the maker's test. It answered 401 three ways (R1), and `ReopenIn` is `extra="forbid"`.

**Fixtures.** The added numbers are `+15550187` to `+15550189` (555-01xx). There is no email address. The seats are fictional. My probes used `+1555016x` and `+1555017x`, the seeded seats, and fictional refs.

**No security finding.** One landing note (A7): at U11g's own tip, which predates U2f, a lone-surrogate `reason` gets 500 from FastAPI's default validation handler (`UnicodeEncodeError … surrogates not allowed`), and every 422 echoes the refused input (`echoes the mark: True`). That is the router-wide class U2f cured on main. On the combined `main + U11g + U2g` bytes the same probe reads `R8 NUL -> 422 … echoes the mark: False` and `R8 surrogate -> 422 {"detail":[{"type":"string_unicode","loc":["body"],"msg":"Invalid input."}]} | echoes the mark: False`.

## 5 · Tests, verbatim

These ran from the reviewed worktree root with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4471 python3 -B -m unittest -v packages.spine.tests.<m>`, one module per process, in the brief's order, on `spine-intake-test-pg-4471` at port 9972. There were no skips: the only "skip" matches are test names.

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.633s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 24.931s` · `OK` |
| `test_statespec` | `Ran 33 tests in 3.321s` · `OK` |
| `test_human_act_actor` | `Ran 10 tests in 16.283s` · `OK` |
| `test_confession` | `Ran 53 tests in 21.190s` · `OK` |
| `test_lifecycle` | `Ran 28 tests in 16.876s` · `OK` |
| `test_console_holds` | `Ran 27 tests in 20.628s` · `OK` |
| `test_notify_compose` | `Ran 24 tests in 31.495s` · `OK` |
| `test_reassess` | `Ran 4 tests in 15.531s` · `OK` |
| `test_correction` | `Ran 7 tests in 15.682s` · `OK` |
| `test_console_route_guard` | `Ran 7 tests in 0.021s` · `OK` |
| `test_console` | `Ran 55 tests in 16.384s` · `OK` |
| `test_console_dispatch` | `Ran 22 tests in 17.312s` · `OK` |
| `test_console_approve` | `Ran 12 tests in 16.296s` · `OK` |
| `test_verification` | `Ran 19 tests in 16.715s` · `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.625s` · `OK` |
| `test_living_loop` (last) | `Ran 18 tests in 25.323s` · `OK` |

**Sabotages.** Each was an exact single-match replacement (`sabotage.py`), run in the detached scratch worktree. S1–S4 are the maker's; D1–D4 are mine.

| # | Mutant | Verbatim result |
|---|---|---|
| **S1** | The off-span branch → `if False:` | `test_lifecycle` `Ran 28 tests in 17.845s` · `FAILED (failures=1)`: `test_a_CONFESSION_OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen`, `AssertionError: ValueError not raised`. My P5 fails too. `test_console_holds` is `OK`. |
| **S2** | `if not act.guard(before):` → `if False:` | `test_console_holds` `Ran 27 tests in 20.570s` · `FAILED (errors=1)`: `test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing`, `psycopg.errors.CheckViolation: … violates check constraint "cards_prior_terminal_check"`. My P2 errors the same way. `test_lifecycle` is `OK`. |
| **S3** | Reassess's `complete_protect` → `pass` | `test_lifecycle` `Ran 28 tests in 16.887s` · `FAILED (failures=1)`: `test_a_REASSESSMENT_taking_the_LAST_notice_out_of_flight_completes`, `('guiding', ['served']) != ('protect_complete', ['served'])`. `test_reassess` is `OK`. |
| **S4** | `record_approval`'s notice lock → `pass` | `test_notify_compose` `Ran 24 tests in 32.721s` · `FAILED (failures=1)`: `test_an_APPROVE_racing_a_REJECT_on_one_draft_does_not_DEADLOCK`, `DeadlockDetected`. My P10 records `DeadlockDetected`. |
| D1 | The frozen branch → `if False:` | `test_lifecycle` `FAILED (errors=1)`: `test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience`, `ValueError: card '…' is 'reopened_for_correction' with its protect track complete …` |
| D2 | The reopen seal's actor → `system_job` | `test_console_holds` `FAILED (failures=1)` (the sealed actor). `test_human_act_actor` `FAILED (failures=1)`: `test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` (the 1→2 pin). `test_lifecycle` `FAILED (failures=1)`. |
| D3 | The frozen slot forced to `0` | `test_lifecycle` `OK`, `test_confession` `OK`: **unwitnessed by the suite**. Only my P7 fails (`0 != 1`). See A5. |
| D4 | The reopen's UPDATE drops `prior_terminal` | `test_console_holds` `FAILED (errors=1)` and `test_lifecycle` `FAILED (errors=1)`: `CheckViolation … "prior_terminal_discipline"`. |

After every run, `git checkout -- <path>` left `git status --porcelain` = 0 lines.

**Container.**

- `docker ps -a --filter name=spine-intake-test-pg-4471` listed `spine-intake-test-pg-4471 | Up 43 seconds` after the last run.
- `docker rm -f -v spine-intake-test-pg-4471` printed the name, rc 0.
- The filter now lists 0 containers. I touched no other container.

## 6 · The four findings outside the unit

### (1) `record_approval` off `active`: confirmed, and BEHAVIOUR once U11e lands. It gates U11e, not U11g.

**The normal path, every step a lawful act that exists today or at U11e's tip:**

1. The worker's `assess_and_draft` drafts a routed card: `(active, guiding, [unserved])` with the draft resting.
2. A named human discharges the slot through `POST /cards/{id}/audiences/0/discharge` (`console_api.py:1332`). `discharge_audience` refuses only a notice in flight (`protect.py:128-142`), and a draft is not in flight, so `complete_protect` runs: `P8 … after discharge (draft resting) ('protect_complete', ['discharged'])`.
3. U11f's refusal holds while the card is active: `P8 … approve on (active, protect_complete): REFUSED: … has completed its protect track`.
4. Verification attestation takes `resolve` to `verified_resolved`.
5. U11e's organ (`701a7d00` `worker.py::_terminal`) selects `(active, verified_resolved, protect_complete)`. Its `_real_state` hydrates only `holds.in_flight` notices (`worker.py:1162-1163` in that commit), and the model agrees the draft does not block: `P8 … model resolve_pending_proof enabled with the draft resting: True`. The organ moves the card to `resolved_pending_proof`, and to `resolved` in the same beat if the proof verifies.
6. `POST /notices/{id}/approve` (`console_api.py:1673`) → `record_approval` refuses only `(active, protect_complete)` (`compose.py:750-751`).

**Driven, with the base written as the organ writes it:**

- `P8 resolved_pending_proof model approve/submit enabled here: [] | store record_approval: APPROVED | notice now ['approved'] | broken [] | seal_proof enabled False | worker _arm_approved armed 1 on rail 1`
- `P8 resolved model approve/submit enabled here: [] | store record_approval: APPROVED | notice now ['approved'] | broken ['inv_terminals_clean'] | seal_proof enabled False | worker _arm_approved armed 1 on rail 1`

**What that means.**

- The store approves what the model forbids. `_has` admits only `active | reopened_for_correction` (`model.py:564-571`).
- The worker arms the notice, because `_arm_approved` (`worker.py:729-744`) has no card-base predicate, and nothing in `dispatch.py` or `send.py` reads `spine.cards`. So it flies to the audience a named human discharged.
- On `resolved` it breaks I5.
- **Today it is unreachable.** `git grep` over `origin/main` finds no production writer of `resolved_pending_proof`, `resolved`, `closed_unverified`, `merged` or `late_not_campus`. The not-campus route is `early_not_campus` from pre-routing bases, where no draft exists. So it does not block U11g. It becomes reachable the moment U11e lands.

**The one-line widening, measured both ways:**

- **W1, the brief's literal form** (refuse unless base ∈ {active, reopened_for_correction}), turns 82 tests red:
  - `test_lifecycle` `FAILED (errors=14)`
  - `test_confession` `FAILED (errors=52)`
  - `test_notify_compose` `FAILED (failures=1, errors=9)`
  - `test_console_approve` `FAILED (failures=7)`

  The reason is that the suite's fixtures approve on `triaged` cards (`test_confession.py::_a_signed_notice` inserts `base 'triaged'`, and `test_lifecycle.py::_drafted(routed=False)`). Production drafts only on routed cards.
- **W2, the off-span form**, refuses `base IN ('resolved_pending_proof','resolved','closed_unverified','closed_not_campus','merged')` or `(active, protect_complete)`:
  - All four modules pass: `test_lifecycle` `Ran 28 … OK`, `test_confession` `Ran 53 … OK`, `test_notify_compose` `Ran 24 … OK`, `test_console_approve` `Ran 12 … OK`.
  - Both P8 shapes are refused: `REFUSED … notice now ['draft'] … armed 0 on rail 0`.
- **Recommendation.** Carry W2, with its own sentence (the U11f sentence says "completed its protect track", which is wrong for this cause), in U11e or in a small unit landing before it. Adopt the model's full `active | reopened` set later, once the fixtures route their cards.

### (2) The orphan: harmless, and not a leak of the operator's words

This is measured in C1 above.

- **What each refused attempt leaves:** one `impact_snapshots` row (`harm_correction` true, `recipient_count` 1, traces carrying membership refs, not names) and one staged `impact.assessed` with a system actor, holding counts and ids only.
- **What it does not carry:** the correction's reason appears in neither row (`False`/`False`).
- **Whether anything reads it:** no approval binds it (`0`), and the lawful confession after the reopen binds its own fresh mint (`bound to the orphan: False`).
- **The cost:** a permanent, honest record of a computation that happened, one per refused attempt. It also shows as an extra `impact.assessed` in the card's ledger.
- **Why it is still worth fixing:** it breaks C1c's own discipline, "THE THREE REFUSALS THAT USED TO SEAL AN ORPHAN NOW LAND ABOVE C1a's SEAL" (`confession.py`, the `authorize_confession_send` docstring). The cure is a `(base, protect)` read in `_authorize_under_the_lease` before the mint (`confession.py:1368`), keeping C1b's locked check as the authority. Advisory (A1).

### (3) A terminal card whose track is not complete: confirmed, pre-existing, not reachable in production today

**Driven (P6)** on `(closed_not_campus, guiding, [served])`, which is model-reachable: `P6 model late_not_campus enabled at (active, guiding, [served]): True -> closed_not_campus guiding`. A snapshot was minted while the card was active, then a direct `compose_and_approve_confession` gave:

`P6 closed_not_campus/guiding confession -> ('APPROVED', ('approved', 1), ('guiding', ['served', 'unserved']), 1, ['inv_terminals_clean'])`

So a slot was seated, `impact.expanded` was sealed, an approved notice now sits on a terminal card, and I5 is broken.

**Why production cannot reach it today:**

- C1a refuses every terminal (`criteria/people.py:258-262`, `assert_active_card`).
- `early_not_campus` cards carry no signed notice.
- No terminal mover can race C1a and C1b yet.

**The cure** (advisory, A2) is to widen the refusal to `rowcount == 0 and (protect == 'protect_complete' or base in TERMINALS)`.

### (4) G-4 against the settled shape

**Driven (C4).**

- A `resolved` card was reopened.
- A correction named the harmed resident and one resident who was never in the harming notice's sealed audience: `outsider in the frozen (harming) audience: False`.
- The confession was sent to `['+15550172', '+15550174']`, the harmed resident and the outsider. The bystander was not reached.
- `impact.expanded on the card: 0`. The naming was sealed by `('human', 'dean-rivera')` in `correction.issued`.
- The card ended `reopened_for_correction protect_complete ['served'] | broken []`.

The founder question is below.

## 7 · Landing

- **The fetch.** `git fetch origin` left `origin/main` at `3f0d8c1c`.
- **U11f is already on main,** as `c33ea6b2`: `git show 4cf9788f | git patch-id --stable` = `git show c33ea6b2 | …` = `6762e9c54f8ae91b02e43713ccd0d870280f26ee`. So only `92bed13b` was picked.
- **The U2g branch exists** (`claude/u2g-console-text-4469` = `2964a05c`). `git cherry -v origin/main` shows only `2964a05c` as not yet on main.
- **The picks,** in a scratch worktree at `origin/main`:
  - `git cherry-pick --no-commit 92bed13b…` returned rc 0 with no conflict. It auto-merged `test_lifecycle.py` (main's `wire = "fake"` adapter line), and 9 files were staged, `+628/−77`.
  - `git cherry-pick --no-commit 2964a05c…` returned rc 0 with no conflict. It auto-merged `console_api.py`, and the tree had 13 files, `+1040/−95`.

**On the combined bytes** (one module per process; `test_living_loop` last among the three asked for):

| Module | Result |
|---|---|
| `test_console_holds` | `Ran 27 tests in 20.077s` · `OK` |
| `test_lifecycle` | `Ran 28 tests in 16.894s` · `OK` |
| `test_console_text_boundary` (U2g's; its A2 walks every model validator, `ReopenIn`'s included) | `Ran 5 tests in 16.495s` · `OK` |
| `test_human_act_actor` | `Ran 10 tests in 15.960s` · `OK` |
| `test_living_loop` | `Ran 18 tests in 24.773s` · `OK` |
| `test_notify_compose` (extra, after) | `Ran 24 tests in 31.820s` · `OK` |
| `test_confession` (extra, after) | `Ran 53 tests in 20.974s` · `OK` |
| My route probe | `Ran 2 tests in 15.786s` · `OK`, with NUL and surrogate both 422 and no echo |
| My confession probe | `Ran 2 tests in 16.466s` · `OK`, with the reopened confession flying over main's N2c `send.py` |

- **Cleanup.** I then ran `cherry-pick --quit`, `reset --hard` and `git worktree remove --force` on both scratch worktrees. I also ran `git worktree prune`, which only drops metadata for directories that no longer exist; 39 worktrees are still listed.

## 8 · The maker's claims

| Claim | Held? |
|---|---|
| The card lock reads `(base, protect)`. On `reopened_for_correction` the confession uses `MAX(audience_idx)`, seats no slot, runs no CAS, seals no `impact.expanded`, and leaves protect alone. | **Held.** `confession.py:447-477`; P7, P12, C2, C4; D1. |
| Elsewhere it seats, then runs the CAS. A miss at `protect_complete` raises `ValueError` naming `reopen_for_correction` (`POST /cards/{id}/reopen`; merged → survivor), and the whole act rolls back. | **Held.** `:478-554`; P5 on five bases, bytes identical; C1; S1. |
| `(active, guiding \| protect_complete)` is unchanged. | **Held.** U11f's witnesses are green; P7's active-time confession. |
| A `ponytail:` ceiling sits on the guard-probing derivation. | **Held**, at `:515-521`, and accurate: the guard's remaining clause is the audience bound, which is vacuous on `()`. |
| `reopen_for_correction`: blank refused, one transaction, `assert_session_tenant`, lock first, `LookupError`, the statespec's guard, refusal by name, a CAS writing `base` and `prior_terminal` that keeps resolve and protect, and `card.reopened {prior_terminal, reason}` with a human actor. | **Held.** P1–P3, P11, P13, R1–R7; S2, D2, D4. |
| Not through `commit_action`: the engine never writes `prior_terminal`, so the CHECK refuses it (measured), and it would overwrite resolve and protect. | **Held.** P4, both modes: `CheckViolation prior_terminal_discipline`; fiction effect `none none`. |
| `reassess.py`: `complete_protect` runs after the CAS. | **Held.** P9; S3. |
| `fold.py`: `card.reopened` is in `HUMAN_ACT_LITERALS`. | **Held.** `fold.py:148`; P13. |
| The route sits behind `require_operator`; `ReopenIn` is one plain line with extras forbidden; it answers 401, 422, flat 404 and 409; the route count is 25; the confession route's 409 list names the refusal. | **Held.** R1–R6. `grep -c "^@router.post("` gives 25 at the tip and 24 at `4cf9788f`. The docstring change was checked, and C1 got the 409 carrying `POST /cards/{id}/reopen`. |
| Test counts: holds 25→27, lifecycle 25→28 with `_lawful` widened, compose 23→24 with the race under a 20 s timeout, the pin 1→2. | **Held.** The counts are measured, and no test was weakened. |
| Four sabotages red: `ValueError not raised`, `CheckViolation` on `cards_prior_terminal_check`, the card stays guiding, `DeadlockDetected`. | **Held**, all four, verbatim above. |
| It answers door 4463's A1, A2, A5(i), A6 and A7. | **Held for A1, A2, A5(i) and A6. A7 held in part:** the approve docstring and the ponytail note are done. The escalation "dispose" was declined with a stated reason (the approval clock sweeps only `base = 'active'`, `escalation.py:170-171`). |
| "Sixteen modules OK plus six extra". | **Not verified as a set.** The 17 modules the brief named are all OK. |
| Outside findings (1) to (4). | **All four confirmed by drive.** (1) is classified BEHAVIOUR once U11e lands (§6). |

---

## BLOCKING findings

**None for U11g.** I found no BEHAVIOUR or SECURITY defect in the unit's bytes.

**Outside the unit, BEHAVIOUR that gates U11e:**

- **O1.** Once U11e's organ can move a card off `active`, `record_approval` approves a resting ordinary draft on `resolved_pending_proof` or `resolved`, and the worker arms it for dispatch. §6(1) has the full evidence. Carry the off-span refusal (W2's shape, measured green, with its own sentence) in U11e or in a unit landing before it. The brief's literal "unless active | reopened" form needs the fixtures moved first; as measured, it turns 82 tests red.

## Advisory, with the follow-up units I recommend

- **A1: the orphan (outside finding 2).** Hoist a `(base, protect)` read above C1a in `_authorize_under_the_lease`, so the off-span refusal seals nothing irreversible. Keep C1b's locked check.
- **A2: outside finding 3.** Widen the off-span refusal to `rowcount == 0 and (protect == 'protect_complete' or base in TERMINALS)`. P6 shows an approved confession with a new owed slot on a `closed_not_campus`/`guiding` card, with I5 broken. It is not reachable in production today.
- **A3: the engine unit.** `commit_action` should hydrate the real card under the lock, evaluate the model's guard on it, and write every axis the effect moves, `prior_terminal` included. The four hand-rolled movers should then migrate onto it (`complete_protect`, U11e's `resolve_pending_proof`, the confession's `impact_expanded` CAS, and the reopen). It is owed before the next mover.
- **A4: the reopened card has no exit.** Nothing performs `reterminalize` or `reopen_verdict_error`. A reopened card therefore stays reopened after its correction resolves, even though the model already enables the return (P7, `reterminalize enabled True`). That re-creates W4A's missing exit in the store. G-4's reporter-facing branch (no dispatched audience → re-enter triage) is unbuilt too. Follow-up: the reterminalize performer, sealing `card.reterminalized{from_correction}` through the X-11 proof gate, which is U11e's organ.
- **A5: a witness gap.** D3 (the frozen slot forced to 0) leaves the suite green. It is harmless now, because the slot is bookkeeping and the model admits any slot in the reopened state. If the slot is ever meant to matter, add P7's two-slot shape.
- **A6: the surface.**
  - `web/src/console/lexicon.ts:163` `'event:card.reopened': null`: the ledger shows a raw machine word until the founder gives it a sentence (the A35 sheet, alongside door 4463's `impact.expanded`).
  - Nothing in `web/src` calls `/reopen` or `/confessions`, so the 409's named route has no button yet.
- **A7: landing order.** Land U11g on `main`, which carries U2f, as the landing-branch rule already does. At its own tip the new route shares the router's pre-U2f lone-surrogate 500 and 422 echo (§4).
- **A8: small items.**
  - `correction.py:29` imports `route.apply._action` and `_literal`, which are private names. That is honest reuse; rename them to public ones if a fourth caller appears.
  - By reading, not driven: a direct `compose_and_approve_confession` on a reopened card with no audience rows computes slot −1 and fails with a foreign-key `IntegrityError` rather than a named `ValueError`. C1c cannot reach it, because C1a needs a signed notice on the card.
- **A9: door 4463's A7 third bullet.** The escalation clock's "dispose" wording remains open, and the maker declined it with a reason.

## For the founder: G-4 against the settled shape (one paragraph)

Canon's G-4 (`ARCHITECTURE.md:1445`) says a harmed person outside the frozen audience "may be added to `harmed_recipients[]` by operator-ratified `impact.expanded` operating in the reopened state — the frozen audience bounds the notice machinery, never the confession's reach."

The shape U11g settled (door 4463's A2, read from canon's reopen row at `:1429`) seals no `impact.expanded` in the reopened state. The confession rides the frozen slots, and `protect` stays complete, so I1 stays unconditional. Driven (C4): a reopened card's confession reached a resident who was never in the harming notice's sealed audience, and the card carries zero `impact.expanded`. The only record that a named human brought an outsider in is that human's sealed `correction.issued`. Meanwhile, on an active card, U11f's presumed ruling seals `impact.expanded` for every confession, including those naming only people already in the audience.

**The question:** in the reopened state, should naming someone outside the frozen audience also seal `impact.expanded{by, reason}`, as a record-only seal that seats no owed slot and moves no axis? Or is the human-sealed `correction.issued` the ratification G-4 means?

**My recommendation:**

- Keep the notice machinery frozen, as settled.
- Add a record-only `impact.expanded` in the reopened state, sealed exactly when the confession's named set contains people outside the corrected notice's approved snapshot. That is a model edge on `reopened_for_correction` that changes no axis, built as its own small unit.
- At the same sitting, rule on the active-state reading (door 4463's A4), so the word means one thing: "beyond the audience of record".

## Could not verify

- **The maker's full run.** I did not have its "sixteen plus six" module set. I ran the 17 the brief named, plus the landing set.
- **U11e's organ running Path A end to end.** U11e is not on this tip. I wrote the base move the organ makes and read its selection and `_real_state` at `701a7d00`, which hydrate only in-flight notices.
- **A real wire.** Every send used the fixtures' fake SMS adapter through `run_send`.
- **Deadlock freedom beyond the three interleavings I drove:** approve against reject, reopen against reopen, and a confession against a reopen. I did no stress run, and every connection was at READ COMMITTED.
- **Walled and not opened:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`. No vault path was given and none was read. I did not run the full oracle, `land.sh`, `boot.sh`, `test_fictional_register.py` or `test_landing_control`.

## Cost

- **Agents:** one (this door, Opus 5.5). No sub-agents.
- **Database work:** 62 test processes, all on `spine-intake-test-pg-4471`, which is now removed:
  - 17 mandated modules;
  - 7 probe runs (15 probe tests);
  - 19 sabotage runs;
  - 10 runs for the two widening experiments;
  - 9 landing runs.
- **Scratch worktrees:** two (the tip and `origin/main`), both created and removed.
- **Tokens:** about 0.45 M by the harness counter.

SAFE
