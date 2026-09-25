# DOOR 4495: U11j, a reopened card's stale drafts and the discharge/approval race (`85c43276`)

**Checker:** worker 4495, Claude Opus 5.5. I built none of this, spawned no agents, and wrote nothing in the reviewed worktree.

**Ruling 89:** only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.

**Scratch evidence:** `scratchpad/door4495/`
- `logs/tip/` holds the 12 mandated modules. `logs/land/` holds the landing trio and the probes on the combined bytes.
- `logs/sab/{S1,S2,S3,D1,D3}/` holds every mutant run.
- `logs/probe_tip_1.log` (10 drives), `logs/probe_tip_p8.log` (the tenancy drive) and `logs/probe_tip_2.log` (the two isolation/lock-shape drives) hold the tip probes.
- The probe module is `probe_u11j_4495.py`, with 13 drives. It reuses `test_lifecycle.Lifecycle`'s database and helpers. The runners are `sabotage.py` (exact single-match replacements), `run_mods.sh` and `run_sab.sh`.

**Departures from the brief, all deliberate:**
- **Where the mutants ran.** The brief calls the reviewed worktree read-only and also says to re-drive S1 and S2 in place. I ran every mutant in a detached scratch worktree at `85c43276`. Its bytes are identical: the `git ls-tree -r HEAD` diff against the reviewed tree is empty. After each run I restored with `git checkout -- <path>`, and `git status --porcelain` was 0 every time (5 of 5).
- **One network call.** Item 6 says "fetch first", so I ran `git fetch origin` once. `origin/main` stayed at `829dc8de`.
- **Git objects.** The cherry-picks and one `git write-tree` wrote unreferenced objects to the shared store. No ref moved. I created two scratch worktrees (sabotage, landing) and removed both.
- **Probes against the reviewed tree.** The tip probes ran with the reviewed worktree as cwd, under `PYTHONDONTWRITEBYTECODE=1 python3 -B`. They wrote nothing there (see "Tip pinned").

## Tip pinned

- **Start and end.** `git rev-parse HEAD` = `85c4327656b93ca03f7cc669b8d49650e0a0ff37` on `claude/u11j-reopened-drafts-4488`. `git status --porcelain` = 0 lines.
- **Ignored listing.** `git status --porcelain --ignored` was identical before and after (3 `__pycache__` lines). `find packages -newer <start marker> -type f` was empty.
- **Parent.** The one parent is `8f821b5d`. `git diff --stat 8f821b5d..HEAD` shows 3 files, +279/−5, matching the brief: `compose.py` 41 (+39/−2), `protect.py` 24 (+22/−2), `test_lifecycle.py` 219 (+218/−1).
- **My database.** `SHOW default_transaction_isolation` = `read committed`. `SHOW deadlock_timeout` = `1s`. Both matter to item 2.

## Verdict in one paragraph

U11j does what it claims, and I found no BEHAVIOUR or SECURITY defect in its bytes.

- **A1 is closed.** I drove door 4482's exact road with real acts wherever an act exists: the discharge route, the attestation route, the reopen route, the real `_arm_approved` (committed) and the approve route. The stale ordinary draft is refused by A1's sentence. It stays `draft`, nothing is armed, the route answers 409, and the world is byte-identical afterwards.
- **The correction still runs on a reopened card.** Its own notice, through the console's confession route, approves, flies and resolves. The stale draft then takes its named end (reject → 200).
- **`harm_correction` is the right discriminator today.** It is written once, at the one INSERT, from a parameter that only C1b sets true, and nothing updates it.
- **The reopened exemption is exactly as wide as the frozen path needs.** I found a normal path where the correction must ride a discharged newest slot (P3). The exemption cannot admit an ordinary draft, because A1 runs first.
- **A2 is closed in both orders and a third interleaving.** Exactly one act passes and the other refuses by name.
- **The lock-order table holds at every lock site.** The one possible cycle (serve against discharge) does not form: the discharge refused in 0.0 s. The control, which locks the slot under the card, produced `DeadlockDetected`, so the probe would have seen a cycle.
- **Tests and landing.** The 12 modules are green. S1, S2 and S3 are red as reported. The landing on `origin/main` (U11h, U11f-b ×2, U11j) is conflict-free and green.
- **Advisories.** Six: two witness gaps (the exemption, and the lockless read), the isolation assumption, `discharge_audience`'s base, the route docstring, and the discriminator's ceiling.

---

## 1 · A1, driven

**The door 4482 road**
- Source: `probe_tip_1.log`, `test_p1`. Every step is a real act unless marked WRITTEN.
1. `_drafted(routed=True)` gave `('active', 'owner_assigned', 'guiding', None) ('guiding', ['unserved']) ('draft', 0, False, False)`, with the draft resting.
2. `POST /api/console/cards/{id}/audiences/0/discharge` gave `200 {… 'audience_idx': 0, 'status': 'discharged', 'discharged_by': 'dean-rivera'}`, then `('protect_complete', ['discharged'])`.
3. Approving on `(active, protect_complete)` answered U11f's sentence: `card '759c070d-…' has completed its protect track — …`.
4. Attestation:
   - WRITTEN: the resolve axis to `work_done`, because the fixture card never took the work-order road.
   - WRITTEN: a `claim.ratified`, staged as `test_verification._card` stages it.
   - Real: `POST …/attest-verification` gave `resolve -> verified_resolved`.
5. WRITTEN: the organ's moves (U11e's organ is at neither this tip nor `main`). These are CASes over the model's own guards:
   - `active → resolved_pending_proof` requires `verified_resolved`, `protect_complete` and nothing in flight;
   - then `→ resolved`.
   - The result was `('resolved', 'verified_resolved', 'protect_complete', None) ('protect_complete', ['discharged'])`, and `_lawful` was `[]` after each move.
6. `POST /cards/{id}/reopen` gave `200 {'base': 'reopened_for_correction', 'prior_terminal': 'resolved', 'reopened_by': 'dean-rivera'}`.
7. `record_approval`:
   `card '759c070d-…' is 'reopened_for_correction': §5.9's reopen opens a fresh correction lifecycle on the frozen audience-of-record, so only the correction's own notice is approved here — ordinary notice 'aa84a584-…' is not one, and its only lawful ends are reject or withdraw`
   - It is A1's sentence, not the slot's. The probe asserts `"was discharged by a named human"` is absent.
8. The real worker's `_arm_approved`:
   - inside a rolled-back transaction: `armed 0`;
   - committed: `rail rows for the draft 0`.
9. Approve route: `409 card '…' is 'reopened_for_correction': §5.9's reopen op…`.
10. `world identical after store+worker+route: True | notice ('draft', 0) | mark echoed False | handle echoed False`.
    - "World" means the card row text, the audience rows text, the notice rows text, the approval count, the snapshot count, every staged literal in order, and the rail count.
11. The draft's lawful end: `reject route -> 200 rejected`, and `_lawful` gave `[]`.

**The served road: the stale draft refused, the correction approved, flown and resolved**
- Source: `test_p2`.
- `_completed` plus a resting redraft gave `('protect_complete', ['served']) ('draft', 0, False, False)`.
- Then: attestation route, correction route (folded), organ writes, reopen route. The card read `('reopened_for_correction', 'verified_resolved', 'protect_complete', 'resolved') ('protect_complete', ['served'])`.
- **The stale draft:** A1's sentence, `armed 0 | route 409 | identical True`.
- **The correction's own notice**, through the console's `POST /cards/{id}/confessions`:
  - `200 {'state': 'approved', 'approved_by': 'dean-rivera'}`
  - The row reads `('approved', 0, True, True)`, with `protect ('protect_complete', ['served']) | impact.expanded 0`.
- **Its end:** WRITTEN flight (`_fly`), then `POST /notices/{id}/resolve` gave `200 notice_resolved`.
- **Then the stale draft:** `reject route -> 200 rejected`. The final card was `('protect_complete', ['served'])`, and `_lawful` gave `[]`.

**Is `harm_correction` the right discriminator? Yes, today (by reading).**
- **One writer, at insert.** `compose.py:539-547` (`compose_notice`) is the only `INSERT INTO spine.notices` in the tree. The column is written from the `harm_correction` parameter, whose default is `False`. 0086 adds it `NOT NULL DEFAULT false`, with no trigger.
- **The callers.** There are two production callers of `compose_notice`:
  - `draft.py:134` (`assess_and_draft`) never passes it, so its notices are ordinary;
  - `confession.py:562-585` (C1b) passes `harm_correction=True`.
- C1a's `confession.py:228` is the snapshot lineage (`seal_assessment`), not a notice.
- **Nothing rewrites it.** I checked all 10 production `UPDATE spine.notices` sites (`send.py:602, 976`; `confession.py:598, 1403`; `reassess.py:201`; `compose.py:839`; `lifecycle.py:258, 292`; `console_api.py:1981`). They write only `state`, `expiry`, `approval_id`, `correction_event_id` and `instruction`.
- **So an ordinary draft can never carry the flag.** And a `harm_correction` notice on a reopened card is only ever C1b's in-transaction approval. It never rests, because C1b composes and approves atomically, and `reassess_notice` refuses a confession. That makes `harm_correction` exactly "the correction's own notice" for now. Its ceiling is advisory A6.

**The reopened exemption: exactly as narrow as the frozen path needs**
- **Where it sits.** The check order at the tip is:
  1. OFF_SPAN (`compose.py:781`);
  2. A1 (`:791-802`);
  3. U11f (`:803-812`);
  4. the slot read (`:819-821`), with its exemption (`:822`).
- **What reaches it.** A1 refuses every non-`harm_correction` notice on a reopened card before the slot is read. So the exemption only ever fires for a `harm_correction` notice on a reopened card, which is C1b riding the newest slot (`confession.py:470-484`, `audience_idx -= 1`).
- **It is needed on a normal path, driven (`test_p3`, real acts throughout except the organ's moves and `_fly`):**
  1. The confession on an ACTIVE card: `('approved', 1, True, True) ('guiding', ['served', 'unserved'])`. It seated slot 1.
  2. A named human recalls it: `withdraw route -> 200 withdrawn ('guiding', ['served', 'unserved'])`.
  3. Discharge of slot 1: `200 ('protect_complete', ['served', 'discharged'])`.
  4. Attestation, organ writes, reopen: `('protect_complete', ['served', 'discharged'])`.
  5. A NEW correction's confession: `200 approved`. The row reads `('approved', 1, True, True) | slot 1 status discharged`.
  6. Resolve route: `200 ('protect_complete', ['served', 'discharged'])`, and `_lawful` gave `[]`.
- **Without the exemption (mutant D1)**, step 5 answers `409 … audience 1 of card '…' was discharged by a named human … may be withdrawn or rejected`. That is the reopened correction refused, and the whole C1 rolled back. No test notices (advisory A1).
- **It cannot let an ordinary draft through.** P1 above is an ordinary draft on a reopened card over a discharged slot, and it meets A1's sentence. S1 shows the coupling: with A1 gone, the same draft is `APPROVED`. That is door 4482's harm back, which makes A1 the thing that keeps the exemption narrow. The suite catches it (the S1 table below).

## 2 · A2, driven, and the lock order

**The duel: two connections, each with `statement_timeout = '20s'`**
- My harness pauses the real act with a cursor subclass right after a named statement, so its locks are held. The pause points differ from the maker's patch points (`snapshot_commitment` and `complete_protect`).
- While paused, it starts the other act and watches `pg_stat_activity` for it. Slot 1 is owed beside slot 0 (written), as in the maker's shape.

| Drive | First act paused after | Second act | Outcome, verbatim |
|---|---|---|---|
| P4 | the approval's **card** lock (`SELECT base, protect … FOR NO KEY UPDATE`) | the discharge was seen `('Lock', 'SELECT 1 FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPDATE', True)`, i.e. waiting at its new card lock and blocked by the approval's pid | `approve: approval 946ef8cb…`, `discharge: ValueError: audience 0 has a notice in flight (approved) — …`; world `('approved', 0) ('guiding', ['unserved', 'unserved']) \| discharge seals 0 \| mark echoed False` |
| P4b | the approval's **notice** lock only | the discharge was not blocked at all: `('finished-without-waiting',)`, committed first | `discharge: dict`, `approve: ValueError: audience 0 of card '240fb368-…' was discharged by a named huma…`; world `('draft', 0) ('guiding', ['discharged', 'unserved']) \| approvals 0` |
| P5 | the discharge's **CAS** | the approval was seen `('Lock', 'SELECT base, protect FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPDATE', True)` | `discharge: dict`, `approve: ValueError: audience 0 of card 'c1a59dd6-…' was discharged by a named huma…`; world `('draft', 0) ('guiding', ['discharged', 'unserved']) \| approvals 0 \| armed 0 \| mark echoed False` |

The maker's two witnesses are green at the tip (`Ran 34 … OK`) and red under S2 and S3 (§4).

**The slot read takes no lock: sound, at READ COMMITTED**
- **One writer.** The only writer of `'discharged'` in the tree is `protect.py:147`. The four writers of `spine.audiences` are `protect.py:147`, `confession.py:498`, `lifecycle.py:385` and `draft.py:121`.
- **The discharge holds the card through commit.** It takes the card lock (`protect.py:132-134`) before its CAS and holds it until commit.
- **The approval reads after the card lock is granted.** `record_approval` reads the slot (`compose.py:819-821`) after its own card lock (`:777-779`). The two NO KEY UPDATE locks conflict.
- **Why that is enough.** Each statement at READ COMMITTED takes a fresh snapshot after the lock is granted. So the approval sees any committed discharge, and no uncommitted one can exist while it holds the card.
- Driven: P4b and P5 (refused by name), and S3 (dropping the read makes the discharge-first duel pass both acts).
- **The isolation assumption is real (P5rr).** I re-ran P5 with the approval's session at REPEATABLE READ. The approval waited at the card lock, then read its older snapshot and approved over the seal:
  `P5rr outcomes: {'discharge': 'dict', 'approve': 'approval 51d982ac…'} | world ('approved', 0) ('guiding', ['discharged', 'unserved'])`.
- **Production is not exposed.** The server default is `read committed` (measured), and nothing in the tree raises the level for this act. The only isolation code sits in `console/queue.py:350, 449` (reads) and `notify/dispatch.py:209` (a check). This is advisory A2.
- **The read must also stay lockless (mutant D3, P10).** The drive: a serve holds slot 0 while an approval of a second draft on slot 0 holds the card.
  - At the tip: `approval seen: ('finished-without-waiting',)`, both commit, `_lawful` `[]`.
  - With the read "hardened" to `FOR SHARE`: `approval seen: ('Lock', 'SELECT status FROM spine.audiences …')` → `approve: DeadlockDetected: deadlock detected …`.
  - `test_lifecycle` stays green under D3 (`Ran 34 … OK`), so nothing guards the choice. This is advisory A2.

**The lock-order table, checked against every lock site**
- Source: `grep -rnE 'FOR NO KEY UPDATE|FOR UPDATE|FOR SHARE|FOR KEY SHARE' packages/spine` (non-test), plus every implicit row lock from an `UPDATE`/`INSERT` on `cards`, `audiences` and `notices`.

| Act | Order found | Matches the maker? |
|---|---|---|
| `record_approval` | notice NKU (`compose.py:774-776`) → card NKU (`:777-779`) → slot read, no lock (`:819`) → approvals INSERT, notice UPDATE, staging | yes |
| `_end_notice` resolve/expire | notice UPDATE (`lifecycle.py:257-262`) → delivery UPDATE (`rows_may_exist`) → slot `served` UPDATE (`:384-392`) → `complete_protect` card NKU (`:214-215`) → card UPDATE | yes; P6 saw the serve holding slot and notice and waiting at `:214` |
| withdraw / reject / withdraw_approved | notice UPDATE → delivery count, no lock → card | yes |
| `reassess_notice` | notice CAS (`reassess.py:200-205`) → `complete_protect` | yes |
| `discharge_audience` | card NKU (`protect.py:132-134`) → slot CAS (`:146-158`) → staging → `complete_protect` card (re-take, `:258`) | yes |
| C1b | card NKU (`confession.py:449-451`) → new slot INSERT (`:497-500`; none on a reopened card) → card UPDATE (`:530-534`) → its notice (compose + nested approval) | yes |
| `reopen_for_correction` | card NKU (`correction.py:138-141`) → card UPDATE | yes |
| `send.py` | notices (`:602`, `:976`) and delivery rows; no card or slot | yes |
| verification `:219`, workorder `:474/:759`, ratify `:274`, assign `:110-118/:424`, `app.py:327`, console `:3197` | card `FOR UPDATE` first. None of these files names `spine.notices` or `spine.audiences`; `app.py`'s notice reads sit in `notice_page`, not in `deflection_rendered` | yes |
| `draft.py` | slot INSERT … ON CONFLICT DO NOTHING (`:119-122`) and card CAS (`:190`), each autocommit | yes |
| outside the table | `escalation.py` (tasks → card); `walk.py:218`, `pipeline.py`, `release.py:49`, `apply.py:235` (card only); `health_store`, `damper`, `fold.py:231`, `envelope.py` (other tables); `freeze.py:136` (no lock) | no new edge |

- **The cycle probe (P6, the maker's shape).** The real discharge was paused right after its card lock. The real `resolve_notice` ran:
  - `serve seen waiting: ('Lock', 'SELECT 1 FROM spine.cards WHERE tenant_id = $1 AND card_id = $2 FOR NO KEY UPDAT', True) | rows held by the serve: {'slot': 'LOCKED by the serve', 'notice': 'LOCKED by the serve'}`. The locks were confirmed from a third connection with `NOWAIT`.
  - On release: `discharge: ValueError: audience 0 has a notice in flight (notice_active) — …`, with `spans {'discharge_after_release': 0.0, 'serve': 0.07}`.
  - The world after: `('notice_resolved', 0) ('protect_complete', ['served']) | discharge seals 0`, and `_lawful` gave `[]`.
  - **No deadlock.** The CAS skipped the row on its snapshot's in-flight notice and never waited.
- **The control (P7).** The same, except the paused discharge first ran `SELECT … FROM spine.audiences … FOR NO KEY UPDATE` under the card:
  - `serve: DeadlockDetected: deadlock detected DETAIL: Process 1018 waits for ShareLock on transaction 1113; …`, with `spans {'serve': 1.01, …}`.
  - So the probe would see a cycle if the discharge ever locked the slot under the card.

## 3 · Security and tenancy

**New or changed SQL, each with its own tenant**
1. `compose.py:819-821`: `SELECT status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND audience_idx = %s`, with the parameters `(tenant_id, card_id, audience_idx)`. `card_id` and `audience_idx` come from the notice row read under `tenant_id = %s`.
2. `protect.py:132-134`: `SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE`, after `assert_session_tenant` (`:119`).
   - **Driven across tenants (P8b).** A T1 session named a second, fictional campus's card: `LookupError: no audience 0 is readable for card '75f2c022-…' | {'other card': "free while T1's discharge held its lock"} | T2 slot unserved`. It locked nothing, the CAS missed, and nothing was written.
   - A ghost card gave `LookupError` too (P8).
3. **Tests.** The new code has 11 `execute` calls. The 8 that touch tables each carry `tenant_id = %s` (`test_lifecycle.py:1279, 1290, 1306, 1310, 1322, 1354` (the INSERT names `tenant_id`), `1453, 1457`). The other three are the tenant GUC, `SET statement_timeout`, and a `pg_stat_activity` read by pid (`:1393`).

**The rest of the checks**
- **No f-string SQL.** `git diff 8f821b5d 85c43276 | grep '^+' | grep -c 'execute(f'` = **0**. The added f-strings are the two sentences (`compose.py:797-802`, `:823-828`) and test messages and URLs.
- **⌁ and ⚑.** `git diff 8f821b5d 85c43276 | grep '^[-+]' | grep -c '[⌁⚑]'` = **0**.
- **Fixtures.** The only numbers added are `+15550170` to `+15550173`. No email address was added. My probes used `+15550180`–`+15550191`, fictional refs, and a synthetic second tenant (`door-4495-other`, "Other Campus (fictional)") in my own database only.
- **Value-free sentences.**
  - A1 carries `card_id` (the notice row), `base` (the card row) and `notice_id`.
  - The slot sentence carries `audience_idx`, `card_id` and `notice_id`.
  - My reasons carried `zq4495mark`. It came back in no store sentence and no route body (`mark echoed False` in P1, P4 and P5). The approver's handle is absent (P1).

**No security finding.**

## 4 · Tests, verbatim

These ran from the reviewed worktree root as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4495 python3 -B -m unittest -v packages.spine.tests.<m>`, one module per process, on `spine-intake-test-pg-4495` at port 9996. There were no skips: the only "skip" matches are test names.

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.664s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 25.259s` · `OK` |
| `test_notify_compose` | `Ran 24 tests in 32.331s` · `OK` |
| `test_console_approve` | `Ran 12 tests in 16.304s` · `OK` |
| `test_lifecycle` | `Ran 34 tests in 18.319s` · `OK` (31 → 34, the three U11j witnesses listed `ok`) |
| `test_console_holds` | `Ran 27 tests in 20.583s` · `OK` |
| `test_confession` | `Ran 53 tests in 22.161s` · `OK` |
| `test_console_reject` | `Ran 14 tests in 32.300s` · `OK` |
| `test_reassess` | `Ran 4 tests in 15.706s` · `OK` |
| `test_verification` | `Ran 19 tests in 16.659s` · `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 17.213s` · `OK` |
| `test_living_loop` (last) | `Ran 18 tests in 25.140s` · `OK` |

My probes at the tip: `Ran 10 tests in 18.276s` · `OK`, `Ran 1 test in 16.105s` · `OK` (P8), and `Ran 2 tests in 16.213s` · `OK` (P5rr, P10). One earlier attempt of the last pair errored on my own missing fixture nodes, not the code; I fixed it and re-ran.

**Mutants.** Each is an exact single-match replacement (`sabotage.py`), restored with `git checkout -- <path>`, and porcelain was 0 after each.

| # | Mutant | Verbatim result |
|---|---|---|
| **S1** | A1 dropped (`if reopened and not harm_correction:` → `if False:`) | `test_lifecycle` `Ran 34 tests in 18.069s` · `FAILED (failures=1)`: `test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved`, `AssertionError: Tuples differ: ('approved', 1) != ('draft', 0)`. My P1/P2 (`Ran 2 tests in 16.282s` · `FAILED (failures=2)`) give `record_approval -> APPROVED` and `(1, 409, False) != (0, 409, True)`, i.e. armed, with the world changed. |
| **S2** | The discharge's card lock dropped | `test_lifecycle` `Ran 34 tests in 17.746s` · `FAILED (failures=2)`: both race witnesses fail with `BOTH acts passed on one slot: {…}`. My P4/P5 (`Ran 3 tests in 15.844s` · `FAILED (failures=2)`) give `{'approve': 'approval cd31d302…', 'discharge': 'dict'}` and `{'approve': 'approval 885887f1…', 'discharge': 'dict'}`. |
| S3 (maker's) | The slot check dropped (`and not reopened` → `and False`) | `test_lifecycle` `Ran 34 tests in 17.451s` · `FAILED (failures=1)`: `test_a_DISCHARGE_holding_the_card_makes_a_racing_APPROVAL_refuse`, `BOTH acts passed on one slot`. My P4b/P5 (`Ran 2 tests in 15.909s` · `FAILED (failures=2)`) show both acts passing. |
| D1 (mine) | The reopened exemption dropped (`… and not reopened:` → `…:`) | **The suite is green:** `test_lifecycle` `Ran 34 tests in 17.140s` · `OK`, `test_confession` `Ran 53 tests in 21.129s` · `OK`, `test_console_holds` `Ran 27 tests in 20.118s` · `OK`, `test_living_loop` `Ran 18 tests in 24.828s` · `OK`. Only my P3 is red (`Ran 2 tests in 15.896s` · `FAILED (failures=1)`): `409 != 200 : {"detail":"audience 1 of card '…' was discharged by a named human — …"}`. See A1. |
| D3 (mine) | The slot read given `FOR SHARE` | **The suite is green:** `test_lifecycle` `Ran 34 tests in 18.049s` · `OK`. My P10 is red (`Ran 1 test in 16.882s` · `FAILED (failures=1)`): `approve: DeadlockDetected`. See A2. |

**Container.**
- `docker ps -a --filter name=spine-intake-test-pg-4495` listed `spine-intake-test-pg-4495 | Up 40 seconds`.
- `docker rm -f -v spine-intake-test-pg-4495` printed the name, rc 0.
- The filter now lists 0. I touched no other container.

## 5 · The findings outside the unit, judged

**(a) `discharge_audience` never checks the card's base: advisory, because no harm is reachable today**
- **The model.** `discharge_audience_{i}` requires `s.audiences[i] is Aud.UNSERVED and s.base is Base.ACTIVE` (`model.py:537-541`). The store reads no base.
- **Written shapes (P9).** A discharge through the console route on a card written to `(closed_not_campus, guiding, [unserved])` or `(reopened_for_correction, guiding, [unserved])` answers `200`. It seals `protect.obligation_discharged` (`seals 1`) on a base where the model forbids the act.
- **No production writer moves a card off `active` at this tip.** The base writers are:
  - `walk.py:218` and `understand/pipeline.py`, which are pre-triage;
  - `route/apply.py:235`, via `commit_action` for routing, `manual_route`, `operator_ratify`, `early_not_campus` (pre-active bases only: `triage/ratify.py:357, 428`) and the resolve axis;
  - `correction.py:156`, the reopen, which runs only from a base that is already off-span.
- **U11e's organ adds no owed slot.** It is not on `main`, and it moves only `(…, verified_resolved, protect_complete)`. `complete_protect`'s CAS guarantees no owed slot at completion, and nothing seats a slot afterwards without reopening the track to `guiding` on `active`. C1b's CAS is at `confession.py:530-534`, and `draft.py`'s slot 0 already exists.
- **A reopened card carries only ended slots.** P1: `discharge on reopened (slot discharged) -> 409 … already 'discharged'`.
- **So no non-active card carries an owed slot on the normal path.**
- **The cure** (a few lines, not literally one): select `base` in the new lock statement and refuse unless `active`, keeping the no-row → `LookupError` path. It is owed before any writer can leave `active` with an owed slot. That is not true today, because the model's terminal edges all require the discharge law.

**(b) The approve route's docstring: advisory, confirmed.**
- `console_api.py:1700-1709` lists U11f's and U11h's 409s, but neither of U11j's two:
  - an ordinary notice on a reopened card;
  - a notice over a discharged slot.

## 6 · Landing

- `git fetch origin`: `origin/main` = `829dc8de` (unchanged).
- `git cherry -v origin/main` shows U11h (`8f821b5d`) still off `main` on both branches, U11f-b as `974c7f9e` and `5159d6f7`, and U11j as `85c43276`.

**The picks,** in a scratch worktree at `origin/main`, `cherry-pick --no-commit` in order:

| Pick | Result |
|---|---|
| `8f821b5d` (U11h) | auto-merged `console_api.py`, `test_lifecycle.py`; 0 unmerged |
| `974c7f9e` (U11f-b) | auto-merged `test_full_loop_rehearsal.py`, `test_lifecycle.py`; 0 unmerged |
| `5159d6f7` (U11f-b follow-on) | clean; 0 unmerged |
| `85c43276` (U11j) | auto-merged `test_lifecycle.py`; 0 unmerged |

**Conflicts: none.**
- `git diff --cached --check` was clean, and there were no conflict markers.
- The pick came to 13 files, +734/−110 against `main`, as tree `64b8584d`.
- `compose.py` and `protect.py` on the combined bytes are byte-identical to U11j's tip (`git diff 85c43276 -- …` = 0 lines). U11f-b edits `confession.py`, `model.py` and others, not these two.

**On the combined bytes** (one module per process):
- `test_lifecycle` `Ran 34 tests in 17.560s` · `OK`
- `test_console_holds` `Ran 27 tests in 19.806s` · `OK`
- `test_living_loop` `Ran 18 tests in 24.861s` · `OK`
- My probes P1–P9 (with P8b): `Ran 10 tests in 18.196s` · `OK`

**Cleanup.** Both scratch worktrees were reset (porcelain 0) and removed. `git worktree list` no longer shows them.

## 7 · The maker's claims

| Claim | Held? |
|---|---|
| `compose.py` +39/−2 touches `record_approval` only; under U11h's locks the order is OFF_SPAN → A1 → U11f → slot | **Held.** `compose.py:774-828`; the diff also adds the `Aud` import and the docstring paragraph. |
| A1 = `reopened and not harm_correction`, read from the notice row; the sentence names §5.9's fresh correction lifecycle and reject/withdraw | **Held.** Verbatim in §1; the lawful end driven (reject → 200). |
| The slot check under the card lock refuses a discharged slot unless the card is reopened, with a sentence naming the sealed discharge and §5.9 | **Held.** Verbatim in P4b and P5. |
| `discharge_audience` takes the card `FOR NO KEY UPDATE` before its CAS; two comment fixes | **Held.** `protect.py:120-134`, `:230-233`, `:255-257`. The belt comment is true by reading: `withdraw_approved` and `reassess`'s edge both call `complete_protect` before commit. |
| `test_lifecycle` 31 → 34, with the witnesses as described | **Held.** `Ran 34`; each witness is red under its mutant. |
| The lock-order table | **Held** at every site (§2). |
| The one possible cycle is avoided by the CAS skipping the in-flight slot; the probe refused in 0.0 s and the control deadlocked | **Held, reproduced.** P6 gave `discharge_after_release 0.0`; P7 gave `DeadlockDetected`. |
| Fourteen modules OK | **Not verified as a set.** The brief names 12, and all 12 of mine are green. |
| S1, S2, S3 red | **Held**, verbatim in §4. |
| The judgement call on the reopened exemption | **Held, and needed on a normal path** (P3). No test witnesses it (D1, A1). |
| Outside the unit: the docstring; `discharge_audience` never checks base; "one line" | **Held** as to the gaps. The cure is a few lines, and it is advisory (§5a). |

---

## BLOCKING findings

**None.** I found no BEHAVIOUR or SECURITY defect in U11j's bytes.
- A1 and A2 from door 4482 are closed, driven through the console with real acts.
- The race is exclusive in both orders.
- The new card-first lock adds no deadlock at any lock site.

## Advisory

- **A1: the reopened exemption has no witness.**
  - **Needed on a normal path (P3):** a confession on the active card is withdrawn by a named human, its slot discharged, the card resolved and reopened, and a new correction's confession rides that discharged newest slot.
  - **Dropping the exemption (D1)** leaves `test_lifecycle`, `test_confession`, `test_console_holds` and `test_living_loop` green. The reopened confession would then be refused with a sentence telling the operator to withdraw or reject it.
  - **Cure:** carry P3's shape into `test_lifecycle`.
- **A2: the slot read must stay lockless, and it assumes READ COMMITTED.**
  - A `FOR SHARE` "hardening" (D3) passes the suite and deadlocks an approval against a concurrent serve on the same slot (P10).
  - At REPEATABLE READ, the approval reads a pre-discharge snapshot and both acts pass (P5rr).
  - Production runs at the server default, `read committed` (measured), and no path raises it.
  - **Cure:** state both in the comment at `compose.py:813-818`. A `SHOW transaction_isolation` belt, like `dispatch.py:209`'s, is optional.
- **A3: `discharge_audience` reads no base (§5a).** It is unreachable on the normal path today, and driven only on written shapes (P9). Add the `base = 'active'` refusal under the lock the act now holds. It is owed before any writer can leave `active` with an owed slot.
- **A4: the approve route's 409 list** (`console_api.py:1700-1709`) should name U11j's two refusals.
- **A5: the store is stricter than the statespec on A2's shape.**
  - `notice_submit_j` and `notice_approve_j` (`_prog`) never read the slot's status, and `discharge_audience_i` never reads its notices.
  - The model therefore still enables "approve over a discharged slot" on `active`, which the store now refuses. This is the safe direction, but the law lives only in the store.
  - Carry it into the model the next time the model is touched. Door 4482 framed A1 the same way.
- **A6: the discriminator's ceiling.**
  - `harm_correction` means "the correction's own notice" only while the confession is the only correction re-notify.
  - Canon's reopen row (ARCHITECTURE.md:1429) opens the correction-only state for "a `harm_correction` **or material error**", and G-4 (`:1445`) names a reporter-facing correction. A future non-harm correction notice on a reopened card would meet A1's refusal.
  - No such path exists today (`correction.py`'s header: the non-harm re-notify wiring "is NOT built here").
  - Mark it where that path lands, for example with a lineage key such as `correction_event_id`.

## Could not verify

- **The maker's "fourteen modules" as a set.** The brief names 12, and those are green.
- **The resolve road to `work_done`.** It was written, not walked, because the fixture card never took the work-order road. The attestation itself ran through its real route.
- **The organ's moves.** They were written as model-guarded CASes. U11e's organ is at neither this tip nor `main`, and the landing brief did not include it.
- **Flight.** `_fly` writes `dispatching`/`notice_active` directly. There was no real wire.
- **Deadlock freedom beyond what I drove:**
  - the interleavings P4, P4b, P5, P6, P7, P10 and P5rr;
  - the maker's two witnesses.

  Everything was at READ COMMITTED except P5rr, and I did no stress run. Cycle freedom elsewhere is argued from the lock-site table, not driven.
- **The founder's ruling on door 4482's A1 question.** The brief says it was settled on canon's letter. I read ARCHITECTURE.md:1429-1445 and nothing further.
- **Walled and not opened:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`. No vault path was given and none was read. I did not run the full oracle, `land.sh`, `boot.sh`, `test_fictional_register.py` or `test_landing_control`.

## Cost

- **Agents:** one (this door, Opus 5.5). No sub-agents.
- **Database work:** 33 test processes, all on `spine-intake-test-pg-4495`, which is now removed:
  - 12 mandated modules;
  - 3 landing modules plus 1 landing probe run;
  - 4 tip probe runs (one was my own fixture slip, re-run);
  - 13 mutant runs (S1 2, S2 2, S3 2, D1 5, D3 2).
- **Scratch worktrees:** two (sabotage, landing), both removed.
- **Tokens:** about 0.33 M by the harness counter.

SAFE
