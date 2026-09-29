*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4703's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*


# PLAN — the E-27 cure (residual E-27; PR-142 (3)): each store guard reads its clock after its row locks, and `_uncertain` takes the siblings' lock order

I wrote this plan as INVESTIGATOR 4703 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high, and I ran as defined. I built nothing and edited no tree. I measured the witness cores from my own scratch worktree and container. This text is my whole hand-back; I wrote no report file.

**Verdict:** there are five hunks, each with its own witness, and all five witnesses are measured red on the base in 3 of 3 runs:
- (a) `eh_attempt_guard`;
- (a+) `eh_outbox_guard`;
- (c) `eh_permit_guard`;
- (d) the INSERT branch of `eh_episode_guard`;
- (b) `_uncertain` takes ROWS first, because the lock-order inversion is measured as a wrong outcome.

**One correction to my first report comes first; see Basis.** The outbox guard's outcome is not the "same absorbing outcome".

## Basis

**The tips**
- **Pinned tip.** Pinned to `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`, as the brief asked. I ran everything from a detached scratch worktree at that sha and have now removed it.
- **W2 moved twice during my work:**
  - to `99b3b45b`, which changes `tools/stranger_sources.json` only (one line; PR-141);
  - then to `8e9a12daa1a1e827421a13e04ec698b807828b31`, which integrates the SMS unit as `710a5c1b`, `aee161c7`, `1c49eeeb` and `8e9a12da`.
- **What 8e9a12da contains:**
  - `git diff --quiet 249bbac2 8e9a12da -- packages/spine/triage/handoff.py` exits 0. The organ file is the SMS branch's own.
  - `git diff --quiet 0425c9f9 8e9a12da -- db/migrations/0127_governed_emergency_handoff.sql packages/spine/tests/test_governed_handoff_races.py` exits 0.
  - Amendment 2 is not yet integrated.

**The SMS branch's `handoff.py`**
- `git diff 276fde73 249bbac2` has hunks only at:
  - the pass-1 nomination comment and the new `_SMS_ONLY_ENGAGED`;
  - `sweep`'s docstring;
  - the pass-1b loop, which calls `_discover`. That makes it a second product caller of hunk (d)'s branch.
- Anchors re-taken with `git show 249bbac2:… | grep -n`:
  - moved by +24: `_pre` 922→946, `_rows` 929→953, `_uncertain` 977→1001, `_discover` 985→1009, and `_enter`'s two `_uncertain` calls 1291/1306 → 1315/1330;
  - unchanged: `claim_handoff` :743 and `_start`'s `lock_timeout` :212.
- The SMS unit touches none of my anchors.

**Amendment 2** (investigator 4692's PLAN-V2, §8 "The cut", read whole; door 4699's re-check, read whole, including A6)
- **Its M hunks** are both inside `eh_episode_guard`'s UPDATE branch:
  - one line is added to the binding refusal (M:880–884);
  - the S2 read (M:926–927) is replaced, two lines for two.
  - So every M line after :884 moves by +1. My attempt, outbox and permit anchors therefore move by +1.
  - My hunk (d) sits in the same function's INSERT branch (M:772), before both of its hunks, with about 108 lines between. No line is shared.
- **Its H hunks** (`_BINDABLE`, `_CURRENT`, `_RESTORABLE`, the `_recover` comment, `_restore`'s read) all lie before `_uncertain`. They move its line numbers and touch none of its lines.
- **Its races hunks** lie in :1579–1950 and at P-W3. Mine is appended at the cure class's end, after E-W7b (0425c9f9 :2037), so no line is shared.
- **Every anchor below is therefore given by function and statement.** Line numbers are those at 0425c9f9 (M, races) or 8e9a12da (H), and the maker re-greps on BASE, which is the tip with both units in.

**What I ran**
- `S/4703/witness_scratch.py` — one scratch unittest module outside every tree. It holds five witness cores plus four probes, P1, P1b, P2 and P3. (P1b was added before runs 2 and 3, so run 1 has only three.)
- It ran three times, each with its own `db_util.start_db()`, on container `spine-intake-test-pg-4703` at port 10204:
  - `witness1.out` / `witness1.log`, 04:46:44 → 04:47:08 IST;
  - `witness2.*`;
  - `witness3.*`.
  - Each run printed `FAILED (failures=6)`: W1r, W1p, W2, W3, W4 and W5 failed. Run 1 ran 9 tests (the probes were ok); runs 2 and 3 ran 10.
- `S` is `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad`.

**CORRECTION to my first report (append-only; it also bears on PR-142 (3)'s words)**
- My first report said, by reading, that the organ turns the outbox guard's `eh_clock_uncertain` refusal into a real absorbing `clock_uncertain` through `_isolated` → `_clock`. **That is wrong. It was measured here:**
  - **P1 (3 of 3 runs).** `_isolated` routes the refusal to `_clock`, whose manualization the episode guard refuses. The organ records `failures: [{episode_id, error: 'CheckViolation'}]` and `manual: {}`. The episode stays `queued` and the outbox stays `pending`.
  - **P1b (2 of 2 runs).** `H._clock` called directly after the race raises `('23514','eh_episode_transition')`. M:908–909 admits `clock_uncertain` only when the guard's own clock is behind `OLD.last_observed_at`.
- So the outbox guard's latent defect is a **false refusal of a lawful move, plus one filed failure under the organ**. It is not an absorbing reason.
- Its race is still constructible red (W2), so rule 3 as worded still makes (a+). The orchestrator may re-weigh it on this corrected premise.

## The hunks
**Commit 2 of the unit** (commit 1 is the tests) changes three paths: M, H and the races module (tests only).

**(a) `spine.eh_attempt_guard()` — MADE** (anchor M:1047 at 0425c9f9, :1048 after amendment 2)

```diff
  PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=e.card_id FOR UPDATE;
  PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id FOR UPDATE;
  e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);initial:=e;
+ -- E-27 (PR-142 (3)): the clock is read again under the card and episode locks; a
+ -- reading taken before a lock wait is older than what the lock's holder committed.
+ moment:=clock_timestamp();
  IF TG_OP='INSERT' AND moment<e.last_observed_at THEN PERFORM spine.eh_refuse('eh_clock_uncertain'); END IF;
```

- **The DECLARE initializer (M:1032) is kept on purpose.** Nothing reads `moment` between it and the new line (M:1033–1047, read). Keeping it makes the one-hunk sabotage exactly "delete the added lines".
- **What reads the changed thing.** Inside the function, only M:1048, 1073, 1097, 1103, 1121, 1126, 1145, 1148, 1154, 1156, 1159 and 1163, all after the new line. It feeds these stored values:
  - episode `last_observed_at`, through the projection;
  - every staged fact's `observed_at`/`effective_at` (`eh_progress_payload`, M:707);
  - attempt `observed_at` (M:1145);
  - `first_deadline_missed_at` (M:1163).
- **Who reads those values:**
  - the "not after now" checks: M:839 (episode guard), M:1258 (outbox guard), M:454 (`eh_current_epoch`);
  - the organ's regression reads, `clock_timestamp()<h.last_observed_at`, in `_recover` and `_restore` (H 1be:1075 and :1120);
  - `_episode`'s public `last_observed_at`;
  - the ledger.

  With no wait, the values are unchanged (the same clock, microseconds later). After a wait, they are later by the wait. Every reader runs after the commit, so a later value cannot fail a reader's check unless a clock truly regresses.
- **Incumbent witnesses it meets** (all green by reading; none waits between the guard's clock and its locks):
  - every attempt write, including `_prepare`, `_execution_uncertain` and receipts in `test_governed_handoff.py`, e.g. :1061, :1996 and :3061 (the sequential form of this race);
  - races P-W2 :2168, P-W3 :2211, P-W4 :2268 and every dispatching beat.
- No incumbent test names `clock_uncertain`. `git grep` over `packages/spine/tests` finds only `test_beat_watch.py:325`, which is unrelated.

**(a+) `spine.eh_outbox_guard()` — MADE by rule 3, on the corrected premise** (anchor M:1224 → :1225)

```diff
  PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=a.episode_id FOR UPDATE;
  e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id);initial:=e;
+ -- E-27: read again under the card and episode locks (as in eh_attempt_guard).
+ moment:=clock_timestamp();
  IF TG_OP='INSERT' THEN
```

The same statement text also occurs in the permit guard. **Anchor by function:** the outbox guard's copy is the one directly after its two `FOR UPDATE`s.
- **Readers.**
  - Inside the function: M:1258 (the refusal), 1265, 1266, 1269, 1275, 1286, 1296, 1300, 1307 and 1310.
  - Stored `lease_expires_at` (M:1266) is read by `eh_validate_entry` M:1364, the permit guard M:1333, the organ's `_EXPIRED`/`_RECONCILE`/`_recover` (H 1be:859/:868/:1079), and the fixture `_wait_old_lease`.
  - Also stored: `last_observed_at`, `first_deadline_missed_at`, the facts, and the budget window (M:1265 → M:1177).
- **Incumbent witnesses it meets:**
  - `_claim` (gh:894), `_settle` (gh:950);
  - the confirmation and absorbing-manual mirrors (M:1481, M:1517; races C-W23b);
  - C-W27 (races :1100);
  - every `_intent`.

**(c) `spine.eh_permit_guard()` — MADE by rule 4** (anchor M:1332 → :1333)

```diff
  PERFORM 1 FROM spine.emergency_handoff_outbox WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id FOR UPDATE;
  o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
+ -- E-27: read again under the epoch's card, head and episode locks and the outbox lock.
+ moment:=clock_timestamp();
  IF o.state IS DISTINCT FROM 'claimed' OR o.lease_expires_at<=moment OR o.pinned_epoch IS DISTINCT FROM epoch
```

- **Readers.**
  - Inside the function: M:1333, 1335 (`eh_budget`), 1338 (`reserved_at`, `enter_before`), 1340 and 1342.
  - `reserved_at` and `enter_before` are read by `eh_validate_entry` M:1364, `eh_receipt` M:1022 and `eh_budget` M:1177.
- **Incumbent witnesses it meets:** `_permit` (gh:899) and every `_intent` (dispatch witnesses; C-W21a–c).

**(d) `spine.eh_episode_guard()`, INSERT branch only — MADE by rule 4** (anchor M:772, not moved by amendment 2)

```diff
  PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR UPDATE;
  IF NOT FOUND THEN PERFORM spine.eh_refuse('eh_episode_transition'); END IF;
  PERFORM 1 FROM spine.emergency_handoff_heads WHERE tenant_id=NEW.tenant_id FOR UPDATE;
+ -- E-27: a discovery that waited on the card or the head is stamped after the wait.
+ moment:=clock_timestamp();
  src:=spine.eh_predecessor(NEW.tenant_id,NEW.card_id);
```

- **Readers.** M:776 (`origin_at`, for `discovery_only` only), M:788 (artifact expiry, now judged after the wait), M:801 (`last_observed_at`) and M:968–971 (the first deadline).
  - `origin_at` is read by `_OWED`'s S1 (`_EARLIER<h.origin_at`, H 1be:847–849) and by `_episode`.
- **The UPDATE branch keeps its DECLARE-time clock.** It is read after the statement's own row lock, and amendment 2's hunks are there.
- **Incumbent witnesses it meets:**
  - `_new_episode` (gh:861), `_discover` (gh:2919), the cure class's `_discovered` (races :1631);
  - C-W10 (races :752; its loser pauses before its INSERT, Python-side, so it never waits in the guard);
  - the SMS unit's pass-1b witnesses in `test_overlay_release.py`;
  - `db/apply_harness.py::probe_0127_governed_handoff` (:204).

**(b) `packages/spine/triage/handoff.py::_uncertain` takes ROWS(ep) first — MADE by rule 5** (anchors at 8e9a12da: `def _uncertain` :1001; calls :1315 and :1330; amendment 2 moves them)

```diff
-def _uncertain(conn, tenant_id, attempt_id, cause):
+def _uncertain(conn, tenant_id, ep, attempt_id, cause):
     """TC U1 in a new top-level transaction: the possible entry owes reconciliation (reconcile, P)."""
     with conn.transaction(), conn.cursor() as cur:
         _pre(cur, tenant_id)
+        _rows(cur, tenant_id, ep)  # E-27: the siblings' order — the card before the attempt row, never after
         cur.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s"
                     " WHERE tenant_id=%s AND attempt_id=%s", (cause, tenant_id, attempt_id))
@@ _enter, the _CallbackError handler
-        _uncertain(conn, t, attempt, "callback_error")
+        _uncertain(conn, t, ep, attempt, "callback_error")
@@ _enter, Decision A5's probe
-            _uncertain(conn, t, attempt, "outcome_commit_ack_uncertain")
+            _uncertain(conn, t, ep, attempt, "outcome_commit_ack_uncertain")
```

- **What changes.** `_uncertain` now reads the card and episode, then `_rows`, which locks the card, the campus head row, the episode, and the episode's outbox and attempt rows (H:953–965). That is the siblings' order.
  - The guard then re-takes locks it already holds, so no new edge appears.
  - No stored value changes.
  - The two calls in `_enter` are the only readers (`grep -n "_uncertain("` at 8e9a12da).
- **Incumbent witnesses it meets:** P-W2, P-W3 and P-W4, which drive `_uncertain` sequentially; green by reading.
  - P-W4's committed half still gets `eh_attempt_immutable` from the UPDATE (M:1040–1041), now after the locks.
  - P-W2's docstring σ quotes the old call text (races :2184). It still identifies the one call, so no edit is required. If exact text is preferred, append a dated sentence, following PR-133 (2)'s precedent.

## The witnesses
**Placement.**
- **Where:** `test_governed_handoff_races.py`, class `GovernedHandoffCutCPerformerCure`, appended after `test_E_W7b_…` (the class end, 0425c9f9 :2037) and before the `PR-125 (3)` section rule.
- **Apparatus with them:** the witnesses sit under one sub-heading comment, with their apparatus methods beside them. The apparatus is placed there and not after `_session_gone`, because amendment 2 inserts `_probe` there.
- **Class docstring:** one dated sentence appended, after amendment 2's.
- **No new class.** The class already builds its own database, so there is no new container.

**Why shard 1.**
- `partition(discover(), 6)`, run at 0425c9f9, puts the races module in shard 1, `test_governed_handoff` in shard 6 and `test_overlay_release` in shard 5. Adding methods to an existing module moves no module (non-heavy modules are dealt alphabetically).
- The apparatus these witnesses need (`CutCWatch`/`CutCCursor`, `cutc_watch` at :283–335) lives in this module.
- Shard 6 is the slowest recorded shard.

**Cost.**
- Measured per-test durations of the five witnesses on this machine, under other agents' load: **2.548 s, 2.966 s and 2.977 s** per run, summed over W1r, W2, W3, W4 and W5 from `--durations`.
- Shard figures recorded by others, which I did not re-measure:
  - shard 1 at 927.1 s and shard 6 at 1,188.2 s, at `1be34465` (`C/exchange/session-prepared-2026-09-25/shards-whole-1be34465-20260930/whole-output.txt:6,33`);
  - the cap is 1,800 s (`run_evals.py`);
  - amendment 2 adds about 16–20 s to shard 1 (derived in its plan).

**Common construction**
- **Fixtures:** the suite's own — the cure class's `setUp` (the isolated store fixture, one fresh fictional campus per method), plus these methods borrowed as class attributes, as `GovernedHandoffCutBFinalCases` does:
  - `gh.GovernedHandoffCutBStore._prepare/_claim/_permit/_row`;
  - `gh.GovernedHandoffCutBRemaining._app`;
  - `gh.GovernedHandoffCutBFinalCases._discover/_distinct_owner_artifact`.
- **Claimant:** `dean-rivera` as a `WitnessedOperator` read from `spine.operators`, with fictional data only.
- **How the claim is paused.** The test's own connection is `cutc_watch(db_util.DSN, db_util.TENANT, before_statement=hook)`. The hook pauses before the statement beginning `UPDATE spine.emergency_handoffs SET owner_operator_id=` (H:785). That is after the claim's card and episode `FOR UPDATE`s, its owner read and `_actor`. Product code is untouched.
- **How a locker is held.** The organ's own `H._pre` and `H._rows` run in a transaction the test holds open, either:
  - before its stamped write (W3, W4); or
  - paused by the same hook before `_rows`' head statement, `SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=%s FOR UPDATE` (H:936) (W5).
- **How the wait is observed.** A third connection polls `SELECT wait_event_type,pg_blocking_pids(pid) FROM pg_stat_activity WHERE pid=%s` until it sees `'Lock'` with the holder's pid among the blockers. The bound is 10 s (monotonic), and polling stops early if the waiter's thread ends.
- **Release happens only on that observation.** A holder whose release never comes raises, which rolls it back. The witness then fails with "the race was not run: …" and never passes.

**E27-W1 — `test_E27_W1_an_uncertain_write_that_waited_behind_a_named_humans_claim_writes_no_false_clock_uncertain`** (hunk (a))
- **Failure mode:** a named human's claim, committed while an uncertainty write waits on the card lock, makes the attempt guard commit a false, absorbing `clock_uncertain`.
- **Construction:**
  1. `_distinct_owner_artifact`, `gh.cutc_card`, `_discover`.
  2. `_prepare`, `_claim` and `_permit` in one `spine_app` transaction.
  3. The artifact owner is disabled (as gh:3075).
  4. The claim is paused.
  5. **The waiter is the suite's fixture statement:** `UPDATE spine.emergency_handoff_attempts SET uncertainty_cause='callback_error' WHERE …`, as `_execution_uncertain` runs it (gh:917–923), in its own transaction under `SET LOCAL ROLE spine_app`.
  6. Observe, release, join.
- **Why the fixture statement and not `_uncertain`:** once (b) exists, `_uncertain` waits in ROWS before its UPDATE and would mask a sabotage of (a).
- **Docstring words:** "its state is constructed by the apparatus; no product path was observed to reach it". After (b) that is true of the attempt guard's unlocked waiter. At the base, the organ's `_uncertain` reaches it: my measurement, 40/40, and W1p here, 3/3.
- **Assertions, in order:**
  1. observed waiting on the claim's pid;
  2. the claim committed;
  3. the waiter raised nothing;
  4. **`(phase, manual_reason, recovery_pending) == ('queued', None, True)`**;
  5. the operations after the start are `['owner_claimed','outcome_observed']`;
  6. `outcome_observed.observed_at >= owner_claimed.observed_at`.
- **First red on the base, verbatim** (run 1):
  ```
  AssertionError: Tuples differ: ('manual_required', 'clock_uncertain', True) != ('queued', None, True)
  … : a claim committed while the uncertain write waited made the store write manual_required/clock_uncertain; facts [('owner_claimed', None, '2026-09-29T23:17:06.201725Z'), ('outcome_observed', None, '2026-09-29T23:17:06.198560Z'), ('manual_required', 'clock_uncertain', '2026-09-29T23:17:06.198560Z')]
  ```
  Red in 3 of 3 runs.
- **Timing.** The waiter has no `lock_timeout` (the server default is 0), and the claim never waits, so a slow machine cannot produce a 55P03. A claim that fails is caught at step 2 ("the race was not run").
- **σ after the cure:** delete (a)'s added lines. By construction it goes RED at step 4, as at the base; (b) cannot mask it.

**E27-W2 — `test_E27_W2_a_lawful_cancellation_that_waited_behind_a_claim_is_not_refused_as_a_clock_regression`** (hunk (a+))
- **Failure mode:** a lawful outbox move that waited on the card lock behind a committed claim is refused `eh_clock_uncertain`, though no clock regressed.
- **Construction:** as W1, but with `_prepare` only, so the outbox is `pending`. The waiter is `UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE …` in its own `spine_app` transaction. It is lawful because the disabled owner makes `eh_invalid_reason` `owner_unavailable` (M:1283–1287).
- **Docstring words, required:** "its state is constructed by the apparatus; no product path was observed to reach it". Every product outbox writer holds the card first (`_rows`, H:953–965; the mirrors run inside card-holding transactions).
- **Assertions, in order:**
  1. observed; the claim committed;
  2. **the waiter's `(sqlstate, constraint)` is None**;
  3. outbox `cancelled` and the episode `('manual_required','owner_unavailable')`;
  4. the operations after the start are `['owner_claimed','manual_required']`.
- **First red, verbatim:**
  ```
  AssertionError: ('23514', 'eh_clock_uncertain') is not None : a lawful cancellation that waited behind a committed claim was refused
  ```
  Red in 3 of 3 runs.
- **Timing:** as W1; no timeout is possible.
- **σ:** delete (a+)'s lines → RED at step 2.

**E27-W3 — `test_E27_W3_a_permit_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp`** (hunk (c))
- **Failure mode:** a permit that waited on the campus head row is stamped `reserved_at` before a stamp the lock's holder wrote while it waited.
- **Construction:**
  1. `gh.cutc_ratify`; two cards, each discovered.
  2. ep1 gets `_prepare` and `_claim`, with no permit.
  3. The locker holds PRE and ROWS(ep2).
  4. The waiter is the fixture `_permit`'s statement, `INSERT INTO spine.emergency_handoff_permits(tenant_id,attempt_id)` (gh:899–906), for ep1 in its own transaction. It waits on the head row inside `eh_current_epoch` (M:437).
  5. On the observation, the locker inserts ep2's attempt (the fixture `_prepare` statement), which stamps `attempt_prepared`, then commits.
- **Docstring words:** as W2. The product permit INSERT follows `_rows` and its own outbox claim, so it never waits here.
- **Assertions:**
  1. observed;
  2. the locker committed;
  3. no error;
  4. **`reserved_at >= ep2's attempt_prepared.observed_at`**.
- **First red, verbatim:**
  ```
  AssertionError: datetime.datetime(2026, 9, 29, 23, 17, 7, 195919, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) not greater than or equal to datetime.datetime(2026, 9, 29, 23, 17, 7, 199823, tzinfo=datetime.timezone.utc) : the permit is stamped reserved_at before the stamp of the transaction it waited behind
  ```
  Red in 3 of 3 runs; the skew was 3.7–4.9 ms.
- **Timing:** the waiter has no timeout, and the locker's `_pre` never waits.
- **σ:** delete (c)'s lines → RED at step 4.

**E27-W4 — `test_E27_W4_a_discovery_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp`** (hunk (d))
- **Failure mode:** a discovery that waited on the campus head row is stamped (`last_observed_at`, the `discovered` fact, and `origin_at` when `discovery_only`) before a stamp its lock's holder wrote while it waited.
- **Construction:**
  1. `gh.cutc_ratify`.
  2. ep2 is discovered; card3 is carded and folded but not discovered.
  3. The locker holds PRE and ROWS(ep2).
  4. **The waiter is the organ's own `H._discover`** on card3, from pass 1 and the SMS unit's pass 1b. It waits at M:772.
  5. On the observation, the locker inserts ep2's attempt and commits.
- **Docstring words:** "the pause is the apparatus's; two workers on one campus reach this schedule by reading (every ROWS locks the campus head row, H:960 at BASE), which no run has observed".
- **Assertions:**
  1. observed;
  2. the locker committed;
  3. a 55P03 → FAIL "the race was not run: the locker did not commit inside discovery's 250 ms lock_timeout (55P03)";
  4. no other error;
  5. `discovered == 1`;
  6. **the `discovered` fact's `observed_at >=` the locker's `attempt_prepared.observed_at`**.
- **First red, verbatim:**
  ```
  AssertionError: datetime.datetime(2026, 9, 29, 23, 17, 7, 700434, tzinfo=datetime.timezone.utc) not greater than or equal to datetime.datetime(2026, 9, 29, 23, 17, 7, 703843, tzinfo=datetime.timezone.utc) : discovery is stamped before the stamp of the transaction it waited behind
  ```
  Red in 3 of 3 runs.
- **Timing:** `_discover` carries `_pre`'s 250 ms. The locker's one INSERT and COMMIT land 2.8–3.4 ms after the waiter's clock, as measured.
- **σ:** delete (d)'s lines → RED at step 6.

**E27-W5 — `test_E27_W5_an_uncertain_write_and_a_sibling_holding_rows_never_meet_in_a_lock_cycle`** (hunk (b))
- **Failure mode:** `_uncertain` holds the attempt row while it waits for the card. A sibling holding ROWS then waits on that row, and the uncertainty write dies with 55P03. The possible entry goes unmarked, although the sibling order would have waited and succeeded.
- **Construction:**
  1. `gh.cutc_ratify`; one episode, with `_prepare`, `_claim` and `_permit`.
  2. The locker runs PRE and ROWS, paused after its card lock (before the head statement).
  3. The waiter is the organ's own `H._uncertain`.
  4. Observe it waiting on the locker, release the locker, then observe whether the locker waits on the `_uncertain` pid (the cycle).
- **Docstring words:** "the pause is the apparatus's; a second worker's move on the same episode reaches it by reading, which no run has observed".
- **Assertions:**
  1. observed.
  2. **If 55P03:** FAIL with "the uncertain write and a sibling holding ROWS met in a lock cycle …" when the cycle was observed, else FAIL with "the race was not run: the sibling did not commit inside the organ's 250 ms lock_timeout (55P03)".
  3. No other error.
  4. The sibling had no error.
  5. `(outbox, cause, recovery_pending) == ('reconcile','callback_error',True)`.
- **First red, verbatim:**
  ```
  AssertionError: the uncertain write and a sibling holding ROWS met in a lock cycle: the write held the attempt row while it waited for the card, the sibling's ROWS waited on that row, and the write got 55P03
  ```
  Red in 3 of 3 runs, with the cycle observed each time. The store after each run: outbox `claimed`, cause null, P false. Nothing was recorded.
- **The sibling order, measured** (P2, 3 of 3 runs): the same schedule with the waiter in (b)'s order (`_pre`, `_rows`, then `_uncertain`'s one statement, re-typed in the scratch driver). The result each time was no cycle, the waiter succeeded, and the store read `reconcile`/`callback_error`/P true.
- **σ:** delete the `_rows` line → RED at step 2 with the cycle sentence.

**Why each hunk has exactly one witness that bites.**
- W1's waiter bypasses `_uncertain`.
- W2–W4 never touch `_uncertain`.
- W5 does not depend on any guard's clock.
- Incumbent tests never wait inside these guards.

**Not written: W1p**, the same race with the organ's `_uncertain` as the waiter. It is measured red 3 of 3 here and 40 of 40 in my measurement. Once (a) and (b) both exist, sabotaging either one alone leaves it green, so it has no signal (doctrine §3).

## What is not made, and why
- **The false record already possible — nothing is owed.** "None" rests on these facts:
  - there is no deployment;
  - 0127 is absent from the local `main` ref (`git ls-tree main -- db/migrations/0127…` printed nothing at `cc207fd5`), and absent from origin/main per plan v2 D-1 (relayed, not re-measured);
  - every suite database is built by `db_util.start_db()` and removed with its volume by `db_util.stop_db()` (`docker rm -f -v`, db_util.py `_RM`);
  - no incumbent test races a claim against an uncertainty write (the claim tests gh:1263 and gh:3061 are sequential; `git grep clock_uncertain` over the tests finds only an unrelated line);
  - the false `clock_uncertain` episodes I wrote (41 in my first measurement, 6 here) were all in my container, now removed;
  - I did not look inside other agents' containers.
- **If a kept episode ever carried one,** the cure changes only future writes. The fact is append-only (`eh_staging_guard` refuses updates and deletes of `redirect.handoff_progress`, M:1667–1672), and the episode stays absorbing. The only exit is a named human's confirmation (M:939–953). A correction fact would be new design, not this unit.
- **Stale-stamp residuals left after the re-reads.** These are the same class as W3 (a stamp, no false reason) and I constructed none of them:
  - the attempt guard's INSERT branch still meets `eh_current_epoch`'s head lock (M:1050) after its re-read, and the UPDATE branch its outbox lock (M:1078);
  - the outbox guard's claimed branch meets `eh_current_epoch` (M:1265, head row) and `eh_budget` (M:1175, tenant row);
  - the permit guard meets `eh_budget`'s tenant row (M:1335 → M:1175).

  By reading, product callers reach these only already holding ROWS (the head row). Tenant-row holders are serialized behind the head row, or behind the head table's ROW EXCLUSIVE, which conflicts with `_pre`'s SHARE. Each is a candidate unit only if a red witness is constructed.
- **The episode guard's UPDATE branch:** its clock is read after the statement's row lock. Its internal locks (M:877 binding; M:937 restoration) are held already by product callers. Not constructed.
- **The reach of E-27 in real operation** stays not established, as recorded (PR-142 (4)). The lookup-only arm is not traced.

## What a person sees
This is after the cure, in the race my drive forces: a named human claims while an uncertain send is recorded.

**The measured stand-in is P3** (3 of 3 runs): the same forced race with the waiter in (b)'s order. Under (a) alone the end state is the same by reading; that was not measured.
- **The episode's read** (`GET /api/console/cards/{card_id}/emergency-handoff` → `_episode`, H:541–556):
  - phase `queued`, `manual_reason` null, `recovery_pending` true (revision 6);
  - owner `dean-rivera`;
  - attempt 0 `prepared`, outbox `reconcile`, cause `callback_error`.
- **The claimant's own reply,** by reading: `queued`, P false. It is read inside the claim's transaction before the uncertainty lands, and it is now consistent with what follows.
- **The page:** none owed. `_PAGE_OWED` needs `manual_required` or a passed first due time (H:928–929 at BASE), so this is by reading; P3 did not record it. The first due time pages as for any unconfirmed episode.
- **The ledger, in order:**
  1. `owner_claimed` — actor human `dean-rivera`, e.g. `2026-09-29T23:17:05.355490Z`;
  2. `outcome_observed` — `{cause: callback_error, provenance: execution_uncertainty, outcome: unknown}`, e.g. `23:17:05.385740Z`.

  The timestamps rise with the revisions, and no `manual_required` appears. The ladder is not stopped: after the lease, pass 3's `_RECONCILE` looks the attempt up (reading).

## Checker changes, bound and sealed files
- **No incumbent witness is changed, replaced, weakened or deleted.** Five witnesses are added.
  - Under doctrine §6 (rulings 64, 89 and 99), deletions and replacements are checker changes; additions are not. So no bypass door and no register entry are owed.
  - The one optional words-only note is on P-W2's docstring (see (b)).
- **Bound files.** None of the unit's three paths (M, H, the races module) is among the fourteen files bound by `tools/stranger_sources.json` (read at 0425c9f9; PR-141 changed only `test_living_loop.py`'s digest).
- **Sealed files.** None is sealed (`tools/session.py:108–121`, plus the brief's list).
- **Instruments, by reading; the maker proves each:**
  - `test_migrations`: no `ENABLE ALWAYS TRIGGER`, RLS or `_WEAKENING` spelling is added, and anchors 104/63 and `ALLOWED_WEAKENINGS["0127"]` are unchanged. The hunk comments must avoid those spellings.
  - `test_archmap`: 0127's row `7 | 30 | 37 | 7 | 0` is unchanged (no new function, trigger or table), and `_uncertain` is absent from the map. Any difference after `python3 tools/archmap.py` is a scope return.
  - Refusal census: no new `eh_refuse`.
  - `test_suite_integrity`: unique names, no skip, no new class.
  - `probe_0127_governed_handoff`: meets hunk (d) and is not moved.
- **Done means:**
  - commit 1 red on BASE at the five named assertions;
  - commit 2 green, with the five σ logs mandatory;
  - the races, `test_governed_handoff`, `test_overlay_release`, `test_migrations`, `test_archmap` and `test_suite_integrity` modules run whole;
  - numstat equals the three paths;
  - bound and sealed `git diff --quiet` exits 0;
  - container and volume closure.

## For the founder
None. No word, page, route or rule changes. A false reason stops being written, and stamps move later only by a lock wait.

## Could not verify
- **No cure was applied** (maker ≠ checker). Every green after the cure and every σ's red is predicted by construction. The only measured stand-ins are P2 and P3, which use (b)'s order.
- **Not yet run on BASE.** The witnesses ran red at `0425c9f9`, not on BASE (SMS plus amendment 2). By reading, neither unit touches these locks, clocks, `_uncertain`, `_rows`, `claim_handoff` or `_discover`'s body. The maker's commit-1 reds on BASE are owed.
- **Reach not established** for W4's and W5's schedules with two workers on one campus; W2 and W3 are apparatus-only.
- **Runtimes** are this machine's, under load. The shard figures are relayed, not re-measured. Locally I ran Python 3.14.3; CI uses 3.12.
- **Closure evidence is incomplete.** For this session's three witness runs, I did not capture the volume ids. Docker's event buffer no longer held those runs' events (my container-name filter returned nothing), so "volume gone by id" is not established for them. It rests on `stop_db`'s `-v` and on the container's absence.

## Closure
- **Container absent.** `docker ps -a --filter name=spine-intake-test-pg-4703` printed nothing.
- **No process or port left.** `pgrep -fl "4703/witness_scratch.py|4703/drive.py"` and `lsof -iTCP:10204` both exit 1.
- **Volumes.** The first measurement's three volumes were confirmed gone by id earlier. For this session's three runs, see "Could not verify".
- **Scratch worktree removed.** Before removal, `git status --porcelain` was empty. `worktree remove --force` exited 0, and `worktree list` no longer shows it.
- **Nothing written elsewhere.** No tree, `exchange/` or W2 was written to.
- **What remains under `S/4703/`:**
  - `witness_scratch.py`;
  - `witness1..3.out` / `.log`;
  - the first measurement's `drive.py`, `run1`/`run2` and `smoke.out`;
  - two event captures, `volume-events.txt` and `volume-events-fg.txt`.
