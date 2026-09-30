*Saved by the orchestrator from door 4699's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

## Basis
- I am door 4699 (Claude Opus 5.5). My definition pins extra-high effort and the founder asked for high; I ran as defined. I wrote none of this plan and I built nothing.
- **What I read:**
  - `S/4703/PLAN-E27-CURE.md` and `S/4703/REPORT.md`, whole;
  - `S/4703/witness_scratch.py`, whole;
  - PR-142, whole (`C/exchange/PRESUMED_RULINGS.md:1541–1548`);
  - in W2: M's guards at `:253–280`, `:429–469`, `:759–978` and `:1028–1345`, and `eh_budget` at `:1172–1178`;
  - H at `8e9a12da`: `_start` `:209–233`, `ratify_artifact`/`revoke_artifact` `:266–337`, `claim_handoff` `:743–789`, `_rows` `:953–965`, `_uncertain` `:1001–1006`, `_clock` `:1056–1066` and `_isolated` `:1401–1424`;
  - `triage/release.py::confirm_handoff` (`:48–80`);
  - `store/fold.py:334–335`;
  - the fixtures `test_governed_handoff.py:849–950` and `:2876–2924`, and the stamp assertions found by grep (finding 3).
- **The tip.** W2 is at `8e9a12daa1a1e827421a13e04ec698b807828b31` (`git rev-parse HEAD`), clean.
  - `git log --oneline 0425c9f9..HEAD` lists 5 commits: `99b3b45b` and the SMS unit's four.
  - M and the races module are byte-identical since `0425c9f9` (`git diff --quiet … -- <path>` exits 0 for each).
  - `handoff.py` equals the SMS branch's (`git diff --quiet 249bbac2 HEAD -- …handoff.py` exits 0).
  - `test_governed_handoff.py` differs by one docstring hunk at `@@ -3482`, after every fixture the plan borrows.
  - **So the planner's anchors are untouched by the two integrated units: CONFIRMED.**
- **What I ran, once, sequentially, on my own container:**
  - Worktree: my own detached one at `8e9a12da`.
  - Container: `SPINE_TEST_WORKER=4699`, `spine-intake-test-pg-4699`, port 10200.
  - Script: `S/4699/drive_4699.py`, which is the planner's scratch file re-pointed to 4699 plus two probes of my own (B1, B1c). It edits no product byte.
  - Window: 05:17:37 → 05:17:57 IST.
  - Result: `Ran 12 tests in 20.114s`, `FAILED (failures=8)` (`S/4699/run1.out`; the evidence lines are in `S/4699/run1.log`).
  - Every planner witness is red at this tip exactly as the plan states:
    - W1r and W1p: `('manual_required', 'clock_uncertain', True) != ('queued', None, True)`;
    - W2: `('23514', 'eh_clock_uncertain') is not None`;
    - W3: skew 3.8 ms;
    - W4: skew 2.1 ms;
    - W5: the lock cycle.
  - The probes P1, P1b, P2 and P3 all passed.
  - Local Python is 3.14.3 and psycopg 3.3.4; CI pins 3.12.

## Findings
**1. Does each re-read come after every lock the guard can wait on before it uses the clock?**
- **(a) `eh_attempt_guard`.**
  - The re-read comes after the card and episode locks (M:1045–1047).
  - Two waits remain after it: the INSERT branch's `eh_current_epoch` head row (M:1050 → M:437), and the UPDATE branch's outbox row (M:1078).
  - Every product attempt writer holds both through ROWS (H:953–965): `_intent`, `_recover`, `_restore`, `_enter`, and `_uncertain` after (b).
  - The false-reason test (M:1154) compares against `initial`, which is read under the episode lock. No one can move it during a later wait.
  - **No false reason or false refusal for product callers. CONFIRMED.**
- **(a+) `eh_outbox_guard`.**
  - The re-read comes after the card and episode locks. M:1258 uses it at once, so W2's false refusal is cured.
  - In the claimed branch, `eh_current_epoch`'s head row is held by product callers.
  - **`eh_budget`'s tenant row (M:1175) is NOT held, and the organ's own claim waits there.** Every foreign key to `spine.tenants` takes `FOR KEY SHARE` on the tenant row, and that conflicts with `FOR UPDATE`. Any in-flight campus write therefore blocks it: intake, a human's claim or confirmation on another episode, a page acknowledgement, another worker's organs.
  - After that wait, `eh_budget` counts its window from the stale reading, and the claim stamps `lease_expires_at`, `last_observed_at` and `lease_claimed` from it. **This is B1.**
- **(c) `eh_permit_guard`.**
  - The re-read comes after `eh_current_epoch` and the outbox lock (M:1330–1332). `eh_budget`'s tenant row remains after it.
  - In the product the claim, earlier in the same `_intent` transaction, already holds that row, so the product permit never waits there.
  - The fixture's lone permit does wait there. My B1c measured it: reserved_at `23:47:54.230337` against the holder's pre-commit clock `23:47:54.241170`. `pg_locks` showed a granted `tuple` lock on `spine.tenants` and an ungranted `transactionid` ShareLock. A1.
- **(d) the INSERT branch of `eh_episode_guard`.**
  - The re-read comes after the card and head locks (M:770–772).
  - No lock is taken before the clock's last use in that branch (M:776, M:788, M:801, M:968–971).
  - **CONFIRMED.**

**2. Two clock reads in one guard are sound.**
- Nothing reads `moment` between the DECLARE and the re-read:
  - attempt guard: M:1033–1047 (context, immutability, the reads and the locks);
  - outbox guard: M:1216–1224;
  - permit guard: M:1320–1332;
  - episode INSERT: M:766–772.
- Nothing stores the first value.
- The permit guard's `epoch` came from `eh_current_epoch`'s own post-lock clock (M:441), but it carries no timestamp (M:464–468).
- Successive guards in one transaction each read after the one before, so every "not after now" check compares a fresh reading with an earlier stamp.
- **CONFIRMED.**

**3. Stamps now land later by the wait. Does any reader refuse a lawful move, or pass an unlawful one?**
- The "not after now" checks (M:839, M:1258, M:454, M:1048) read after their row locks, so they see nothing later than their own clock.
- The organ's regression reads (`_recover`, `_restore`) run under ROWS with a fresh `clock_timestamp()`.
- Readers of `lease_expires_at` (M:1333, M:1364, `_EXPIRED`, `_RECONCILE`, `_recover`, `_wait_old_lease`) see a lease measured from the real claim. With the fresh clock, M:1275 (settle before expiry) and M:1333 (permit on an expired lease) now decide at the true time. M:1278 still binds a settle to its own `not_seen` time.
- `enter_before` and `reserved_at` stay equal to within 10 s (`eh_permit_shape`). A later `reserved_at` precedes any fence that follows its commit (M:1364, M:1022).
- The budget window counts a later-stamped permit a little longer, which is the conservative direction.
- No false admit appears anywhere.
- **No incumbent witness pins the arithmetic to the earlier clock.**
  - `test_governed_handoff.py:1053–1055` asserts `before ≤ reserved_at ≤ after` and `enter_before − reserved_at = 10` (the same reading).
  - Races `:1405–1419` time the budget window from `min`/`max(reserved_at)`.
  - Found by `git grep -n -E "lease_expires_at|enter_before|reserved_at" -- 'packages/spine/tests/*.py'`, then reading each assertion.

**4. (b): the lock orders after `_uncertain` takes `_rows`.**
- `_uncertain` now locks the card, then the head row, the episode, and the outbox and attempt rows (H:959–965).
- `claim_handoff` locks the card, then the episode (H:765–768), and never the head row or the attempt row.
- The confirmation locks the card (`release.py:52–56`), then the episode and the outbox rows through its mirror (M:1477–1481).
- `acknowledge_page` takes the episode through the page mirror (M:1491) without the card, and waits on no one.
- Ratify and revoke take the head table in ROW EXCLUSIVE before the tenant row (H:274–278, H:311–314), so `_pre`'s SHARE serializes them.
- The card comes first in every pair that shares it, so **no cycle remains with `_uncertain`. CONFIRMED.**
- A pre-existing cycle not made by this plan (by reading, the E-26 class): a claim's `eh_budget` holds the card `FOR UPDATE` while waiting for the tenant row. Another worker's fold holds `KEY SHARE` on that tenant row and waits on that card for its events' foreign key. The claim's 250 ms `lock_timeout` breaks it as contention.

**5. The witnesses.**
- **E27-W1 through W5.**
  - Failure modes, constructions, first reds and one-hunk sabotages are as stated. Each is red at this tip.
  - Each σ reddens only its own witness:
    - W1's waiter bypasses `_uncertain`;
    - W2, W3 and W4 never write an attempt through `_uncertain`;
    - W5's outcome does not depend on any guard's clock.
  - "The race was not run" is a FAIL in every construction: the observation, the claim or holder error, and the 55P03 branches in W4 and W5.
  - Two small ERROR paths exist: A4.
  - No witness can pass without its wait observed: `assertTrue(seen)` requires the holder's pid in `pg_blocking_pids`.
- **W1's waiter.** The planner's reason is sound. With (b), `_uncertain` waits in `_rows` before its trigger, so W1p goes green under σ(a) and has no signal (doctrine §3).
- **Is the organ's own path witnessed?** No committed test holds `_uncertain` racing a claim after the cure.
  - Each of its two protections has a red witness: W1 for (a), and W5 for (b), which W5 drives through the organ's own `_uncertain`.
  - That is enough under the doctrine only if the unit's evidence records W1p itself:
    - green on commit 2 and on each single-hunk σ tree;
    - red with both hunks removed.
  - I would require that record (A3), not a committed test.

**6. The apparatus sentences.**
- **W1's prescribed words are not true in every clause.** "no product path was observed to reach it" is false: 4703's measurement observed the organ's `_uncertain` reach it 40 of 40, and I did 1 of 1 (W1p). A2.
- **W2** is true: every product outbox writer holds the card first.
- **W3** is true of its schedule: the product permit never waits on the head row.
- **W4** is true. It is also incomplete about reach: one worker suffices for the card-lock variant, behind the confirmation's card UPDATE. A7.
- **W5** is true.

**7. Instruments, bound and sealed files.**
- The hunks add no `ENABLE ALWAYS`, RLS, `_WEAKENING` spelling, `eh_refuse`, trigger, policy or `CHECK (`. So anchors 104 and 63, `ALLOWED_WEAKENINGS["0127"]` (`test_migrations.py:142`), the refusal census and the map's 0127 row do not move.
- `_uncertain` is private, so it is absent from the map.
- `test_human_act_actor` pins two `"human"` constants in `handoff.py` (`:344`); (b) adds none.
- `tools/stranger_sources.json` still binds 14 files, and none of the unit's paths is among them (`python3` read at `8e9a12da`).
- None of the paths is in `tools/session.py`'s SEALED list.
- Additions are not checker changes (doctrine §6).
- **All CONFIRMED.**

**8. Shard 1.** The reason is good.
- The apparatus (`CutCWatch`/`cutc_watch`, races `:283–335`) and the cure class both live there.
- `test_governed_handoff` would have to import the races module, which already imports it as `gh`.
- A new module re-deals the shards.
- My run's 12 tests took 20.1 s including the probes, so the five witnesses' figure of about 3 s is consistent.

**9. PR-142 (4).**
- It remains exactly true of the false REASON: nothing here measured real reach, and the lookup-only arm is still untraced.
- It is incomplete for the CLASS. B1 measures the organ's own claim meeting a stale-clock wait with one worker and an ordinary concurrent campus write.

## BLOCKING
**B1. The outbox guard's cure (a+) reads its clock before the one wait in that guard which the organ's own claim meets. After that wait, `eh_budget` can refuse a lawful claim.**

*The wait.* In the claimed branch (M:1265), `eh_budget` takes `SELECT … FROM spine.tenants … FOR UPDATE` (M:1175). That waits behind any campus transaction that inserted a row referencing the tenant, because foreign-key checks hold `FOR KEY SHARE`. The head row does not serialize those transactions.

*Measured once, at `8e9a12da`, by my probe `test_B1_organ_claim_waits_in_budget_behind_a_key_share_holder`:*
- The organ's `H._dispatch` → `_intent` was observed waiting (`seen: true`).
- The statement waiting was `UPDATE spine.emergency_handoff_outbox SET state='claimed' …` (from `pg_stat_activity`), and the ungranted lock was a `transactionid` ShareLock on the holder.
- The holder had only inserted a card.
- The claim then committed and the send completed (`claimed 1`, `entered 1`, `accepted 1`, `failures []`).
- Its `lease_claimed` fact was stamped `23:47:53.843420Z`, 5.8 ms before the holder's pre-commit clock `23:47:53.849236`.
- In `_intent` the outbox guard's DECLARE clock is taken after `_rows` already holds the card and episode, so the base reads at the point (a+)'s re-read would. By reading, the same holds after the cure.

*The false refusal, by reading.* `eh_budget` then counts `reserved_at>moment-interval '70 seconds'` (M:1176–1177) from the stale reading. A permit that left the window during the wait is still counted, so at the cap's edge a claim the window admits at decision time is refused `eh_budget` (`held.cap`).
- It fails safe: the claim is retried the next beat.
- It is pre-existing, and larger at the base.
- It blocks because the brief makes any false refusal after a remaining wait blocking.
- It also blocks because the plan leaves this wait on a premise the bytes refute: "product callers reach these only already holding ROWS … Tenant-row holders are serialized behind the head row, or behind the head table's ROW EXCLUSIVE".
- Taken with W2's own docstring, (a+) cures its guard's apparatus-only wait and leaves the product-reachable one.

*Cure, inside the plan's frame.*
- In the claimed branch, after `eh_current_epoch` and before `eh_budget`, add: `PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE; moment:=clock_timestamp();`. `eh_budget` then re-takes a held lock.
- Its witness is my probe's construction: the organ's `_dispatch` behind a foreign-key `KEY SHARE` holder. It is red at "`lease_claimed.observed_at` ≥ the holder's pre-commit clock"; σ = delete the added lines.
- The plan's residual paragraph must be corrected to match.

## Advisory
- **A1. The permit guard has the same `eh_budget` wait after its re-read.** It is reachable only by a lone permit, as fixtures issue one (B1c measured it, 10.8 ms). Lock the tenant row before (c)'s re-read, or state the residual truthfully.
- **A2. Replace W1's prescribed docstring words.** Say that the fixture statement stands for any attempt writer that reaches the guard's clock before the card lock. Say that the organ's `_uncertain` did (E-27, measured 40 of 40), and that it takes ROWS first after hunk (b).
- **A3. Record W1p as the unit's evidence, not as a committed test.** Run it on commit 2's tree and on each single-hunk σ tree (green in all), and with both hunks removed (red).
- **A4. Make every "not run" outcome a FAIL.**
  - W2's `exc and (exc.sqlstate, exc.diag.constraint_name)` ERRORs on a non-psycopg exception; use the `refusal()` helper.
  - `_rows_holder` continues after 30 s unreleased and does not raise, contrary to the plan's "a holder whose release never comes raises". Make it raise, as the claim's hook does.
- **A5. P-W2's docstring σ quotes `_uncertain(conn, t, attempt, "callback_error")`** (races `:2184`). Give it a dated sentence when (b) changes the call (THE_HANDOFF §3.15's second-site rule), rather than leaving it optional.
- **A6. State (b)'s cost.** `_uncertain` now waits behind any other ROWS holder on the campus (the head row). Its 55P03 then loses the `callback_error` mark, which D recovers after the lease, as for every sibling.
- **A7. Reach, and a pre-existing defect.**
  - One worker reaches W4's card-lock variant: `_discover` can wait behind the confirmation's card UPDATE (`release.py:52–56`). That strengthens (d)'s case.
  - By reading, and outside this unit: `_discover` never re-checks the overlay. A card confirmed between its nomination and its INSERT therefore gets a live episode that never moves: `eh_invalid_reason` gives `human_confirmed`, which `_INVALID` and `_intent` leave alone. That episode is paged once its first deadline passes (`_PAGE_OWED`). It is a candidate residual for the orchestrator; I did not measure it.
- **A8. Record the pre-existing fold/claim cycle** (finding 4) with E-26.

## On the correction to the record
**CONFIRMED, by reading and by measurement at `8e9a12da`.**
- `_isolated` sends `eh_clock_uncertain` to `_clock` (H:1395–1396, H:1056–1066).
- `_clock`'s manualization meets M:908–909, which admits `clock_uncertain` only when `moment<OLD.last_observed_at`, so the episode guard refuses it.
- My P1 logged `failures: [{…, error: 'CheckViolation'}]`, `manual: {}`, episode `queued`, outbox `pending`.
- My P1b logged the waiter refused `('23514','eh_clock_uncertain')` and `_clock` refused `('23514','eh_episode_transition')`.
- So the outbox guard's defect is a false refusal of a lawful move plus one filed failure, not an absorbing reason. PR-142 (3)'s words "the same absorbing outcome" are wrong.

## Could not verify
- **No cure was applied.** Everything after the cure is by reading, including B1's cure.
- **B1's false `eh_budget` refusal** is by reading only. It needs a construction with a real 70 s wait.
- **B1's stamp** is one trial at the base. That it is the same after (a+) rests on reading.
- **Where the organ's claim waited in B1** is shown by elimination, since only the `transactionid` wait was captured there. B1c captured the `spine.tenants` tuple lock directly.
- **The executor order** (a BEFORE ROW trigger's body runs after its row lock) is my knowledge of PostgreSQL, not measured.
- **My container's volume id** was not captured: Docker's event buffer no longer held my run. See Closure.

## Closure
- `docker ps -a --filter name=spine-intake-test-pg-4699` prints nothing; `stop_db` ran `docker rm -f -v`.
- Volumes: `docker volume ls -q` gave 7 ids before my run. After it, the diff shows 1 new id, `47d35e00…`. `docker ps -a --filter volume=` shows it belongs to `spine-intake-test-pg-4693`, created 23:48:30Z, after my run ended at 23:47:57Z. So no volume of mine remains.
- My scratch worktree had `git status --porcelain` empty, then `git worktree remove --force` exited 0. `worktree list` shows no 4699 entry.
- `pgrep -fl "4699/drive_4699.py"` exits 1; `lsof -iTCP:10200` exits 1.
- W2 is still at `8e9a12da` and clean.
- I touched no other agent's container.
- What remains under `S/4699/` from this task: `drive_4699.py`, `run1.out`, `run1.log`, and `volumes-before.txt`, `volumes-after.txt`, `volumes-new.txt`.

REFUSED
