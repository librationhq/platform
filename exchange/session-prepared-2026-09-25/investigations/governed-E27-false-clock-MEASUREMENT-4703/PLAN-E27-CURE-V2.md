*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4703's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*


# PLAN v2 — the E-27 cure: every store guard reads its clock after the waits it can meet, and `_uncertain` takes the siblings' lock order (residual E-27; PR-142 (3), PR-150)

**Verdict: six hunks and seven witnesses, every witness measured RED on the product tip in 3 of 3 runs and on the amendment branch in 1 of 1.**
- Door 4699's B1 is cured by its own hunk (a++), whose witness W6 is red by 5.2–7.0 ms of stamp skew.
- The permit guard now takes the tenant row before its re-read (A1). Its new witness W3b is red by 10.4–11.7 ms.
- One new finding, measured and not planned here: a named human's `owner_claimed` fact is stamped 14.5–16.8 ms before a commit its own staged row waited behind (probe P4). I propose opening it as its own residual.
- The false refusal at the budget's cap edge cannot be witnessed without a real wait of about 70 s. The unit claims it by reading, and names the one misplacement no witness bites.

## Basis
**Who and how.** I am INVESTIGATOR 4703 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high, and I ran as defined. I built nothing and edited no tree. This text is the whole plan; I wrote no report file. No command was refused by the harness.

**What I read, whole:**
- my brief for this round;
- door 4699's report (`C/exchange/session-prepared-2026-09-25/doors/governed-E27-cure-PLAN-DOOR-4699/REPORT.md`);
- its drive (`S/4699/drive_4699.py`) and logs (`run1.out`, `run1.log`);
- PR-150 (`C/exchange/PRESUMED_RULINGS.md:1606–1613`);
- the amendment branch's two commits (`77e8455a` tests, `ca85a7df` fix).

`C` is `~/Work/.libration-platform-worktrees/claude-continuation-20260923`. `S` is `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad`.

**The tips.**
- **Product tip (W2):** `8e9a12daa1a1e827421a13e04ec698b807828b31`, clean, at the start and at the end of this work. It is the SMS unit integrated over `99b3b45b`.
- **The second amendment is built and not integrated:** branch `claude/gh-0127-amendment-2-4706`, tip `ca85a7dfaf1ba5b64058f19e5306095fda300622`, off `8e9a12da`. `git diff --stat 8e9a12da ca85a7df` gives:
  - M +2/−1;
  - `handoff.py` 35 changed lines;
  - the races module +294/−55.

**Anchors, re-derived with `grep -n` on `git show <tip>:<path>`.** Each is given as tip / amendment. Anchors are named by function and statement; the maker re-greps on the base it builds on.

| Where | Tip `8e9a12da` | Amendment `ca85a7df` |
|---|---|---|
| **M** (`db/migrations/0127_governed_emergency_handoff.sql`) | | |
| `eh_episode_guard` DECLARE | 762 | 762 |
| its INSERT-branch `…emergency_handoff_heads WHERE tenant_id=NEW.tenant_id FOR UPDATE;` | 772 | 772 |
| `eh_attempt_guard` | 1028 | 1029 |
| its DECLARE | 1032 | 1033 |
| its `e:=(… x.episode_id=NEW.episode_id);initial:=e;` | 1047 | 1048 |
| `eh_budget` | 1172 | 1173 |
| its tenant `FOR UPDATE` | 1175 | 1176 |
| `eh_outbox_guard` | 1212 | 1213 |
| its DECLARE | 1215 | 1216 |
| its `e:=(… x.episode_id=a.episode_id);initial:=e;` | 1224 | 1225 |
| its claimed-branch `epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);PERFORM spine.eh_budget(NEW.tenant_id,moment);` | 1265 | 1266 |
| `eh_permit_guard` | 1317 | 1318 |
| its DECLARE | 1319 | 1320 |
| its `o:=(SELECT x FROM spine.emergency_handoff_outbox x …);` | 1332 | 1333 |
| its `PERFORM spine.eh_budget(NEW.tenant_id,moment);` | 1335 | 1336 |
| **H** (`packages/spine/triage/handoff.py`) | | |
| `_start`'s `lock_timeout` | 212 | 212 |
| `claim_handoff` | 743 | 743 |
| `_PAGE_OWED` | 928 | 922 |
| `_pre` | 946 | 940 |
| `_rows` | 953 | 947 |
| `_uncertain` | 1001 | 995 |
| `_discover` | 1009 | 1003 |
| `_intent` | 1176 | 1169 |
| `_enter` | 1250 | 1243 |
| `_enter`'s two calls of `_uncertain` | 1315 and 1330 | 1308 and 1323 |
| `_dispatch` | 1340 | 1333 |
| **Races** (`test_governed_handoff_races.py`) | | |
| the cure class | 1614 | 1629 |
| `_session_gone` | 1700 | 1719 |
| `_probe` (added by the amendment) | — | 1725 |
| E-W7 | 1953 | 2179 |
| E-W7b | 1999 | 2225 |
| the `PR-125 (3)` section rule | 2041 | 2267 |
| P-W2 | 2168 | 2394 |
| P-W2's σ line | 2184 | 2410 |

**Which of the amendment's hunks touch or move mine.** None touches mine.
- **M.** It adds one line to `eh_episode_guard`'s binding refusal (tip :884) and rewrites the S2 read (tip :926–927) two lines for two. So my `eh_attempt_guard`, `eh_outbox_guard` and `eh_permit_guard` anchors move by +1. Hunk (d) sits in the same function's INSERT branch (:772), before both and about 110 lines from them.
- **H.** Its hunks (`_BINDABLE`, `_CURRENT`/`_RESTORABLE`, the `_recover` comment, `_restore`) all precede `_uncertain` and move it from 1001 to 995.
- **Races.** Its hunks are the cure class docstring (+4 at old :1620), `_probe` after `_session_gone`, E-W6 replaced, AM2-W2…W4 inserted after E-W6b, and P-W3's note (old :2216). My insertion is at the cure class's end, after E-W7b, and P-W2's σ line is a different method. No line is shared.

**What I ran.**
- **Script:** `S/4703/witness_scratch_v2.py`, outside every tree. It holds seven witness cores plus W1p, P3 and P4.
- **Where:** my own detached scratch worktree, with `SPINE_TEST_WORKER=4703`, container `spine-intake-test-pg-4703`, port 5501+4703 = 10204, one `db_util.start_db()` per run, sequentially.
- **On the product tip:** three runs, `v2tip1..3.out/.log`, 06:28:59 → 06:29:58 IST. Each printed `Ran 10 tests`, `FAILED (failures=8)`.
- **On `ca85a7df`:** one run, `v2amd.out/.log`, 06:31:21 → 06:31:41 IST, `Ran 10 tests in 19.728s`, `FAILED (failures=8)`.
- **The eight failures** are every witness plus W1p; the two probes (P3, P4) passed. Locally I ran Python 3.14.3 and psycopg 3.3.4; CI pins 3.12.

**The record correction stands, confirmed by the door (PR-150 (6)).** The outbox guard's defect is a false refusal of a lawful move plus one filed failure (`_isolated` → `_clock` is refused by M:908–909). It is not an absorbing reason.

## The hunks
Commit 2 of the unit (commit 1 is the tests) changes three paths: M, H, and the races module (P-W2's dated sentence). Each M hunk keeps its guard's DECLARE initializer, and nothing reads `moment` before the re-read (door finding 2).

The "waits that remain" follow door finding 1's model. **Reach** means one of:
- *product/1W*: a product caller with one worker;
- *product/2W*: two workers on one campus;
- *fixture*: only a fixture or apparatus statement.

**The effect** is a false reason, a false refusal, or a stale stamp.

**The tenant row, by grep.** Its only `FOR UPDATE` holders in the tree are `eh_artifact_prepare` M:495, `eh_revocation_prepare` M:600, `eh_budget` M:1175, `ratify_artifact` H:277 and `revoke_artifact` H:313. That comes from a `git grep` over `db/` and `packages/` with tests excluded; its exit status was hidden by a pipe, and the lines were printed. Every foreign key to `spine.tenants` takes `FOR KEY SHARE` on that row, which only `FOR UPDATE` blocks.

**(a) `spine.eh_attempt_guard()` — the clock re-read after the card and episode locks**
```diff
  e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);initial:=e;
+ -- E-27 (PR-142 (3)): the clock is read again under the card and episode locks; a
+ -- reading taken before a lock wait is older than what the lock's holder committed.
+ moment:=clock_timestamp();
  IF TG_OP='INSERT' AND moment<e.last_observed_at THEN PERFORM spine.eh_refuse('eh_clock_uncertain'); END IF;
```
- **Readers:**
  - the clock uses M:1048/1073/1097/1103/1121/1126/1145/1148/1154/1156/1159/1163;
  - the stored `last_observed_at`, every fact's `observed_at`/`effective_at` (M:707), attempt `observed_at` (M:1145) and `first_deadline_missed_at` (M:1163), read by M:839, M:1258, M:454, the organ's `_recover`/`_restore` regression reads, `_episode` and the ledger.
- **Incumbent witnesses it meets:** every attempt write, e.g. gh:1061, :1996, :3061, and races P-W2/P-W3/P-W4 and the dispatching beats. All are green by reading (door finding 3).
- **Waits that remain:**
  - the INSERT branch's `eh_current_epoch` head row (M:1050 → :437): fixture only (the organ's `_intent` holds ROWS); stale stamp;
  - the UPDATE branch's outbox row (M:1078): fixture only (every product writer holds ROWS; `_uncertain` too, after (b)); stale stamp. There is no false reason, because M:1154 compares with `initial`, read under the episode lock;
  - after-trigger foreign-key checks (the INSERT's, and the staged facts' tenant `KEY SHARE`): fixture only. Product writers hold the head row or `_pre`'s SHARE on the head table, which serializes every tenant `FOR UPDATE` holder above. Stale stamp.

**(a+) `spine.eh_outbox_guard()` — the clock re-read after the card and episode locks** (witness W2)
```diff
  e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id);initial:=e;
+ -- E-27: read again under the card and episode locks (as in eh_attempt_guard).
+ moment:=clock_timestamp();
  IF TG_OP='INSERT' THEN
```
The same statement text also sits in `eh_permit_guard`. The outbox guard's copy is the one directly after its two `FOR UPDATE`s.
- **Readers:** M:1258 (the refusal W2 bites), 1266 (`lease_expires_at`, read by M:1333, M:1364, `_EXPIRED`, `_RECONCILE`, `_recover`, `_wait_old_lease`), 1269, 1275, 1286, 1296, 1300, 1307, 1310.
- **Incumbent witnesses it meets:** `_claim` gh:894, `_settle` gh:950, the mirrors (M:1481, M:1517; C-W23b), C-W27 and every `_intent`.
- **Waits that remain:**
  - the claimed branch's head row and tenant row, both now before (a++)'s re-read;
  - other branches' after-trigger staged-fact `KEY SHARE`: fixture only (W2's cancellation); stale stamp.

**(a++) `spine.eh_outbox_guard()`, claimed branch — B1: the tenant row locked, then the clock re-read, before the budget** (witness W6)
```diff
-  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);PERFORM spine.eh_budget(NEW.tenant_id,moment);
+  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);
+  -- E-27 B1 (PR-150): the campus's tenant row is locked, then the clock read again, so the
+  -- budget counts its window and the lease is stamped from a reading taken after every wait.
+  PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;moment:=clock_timestamp();
+  PERFORM spine.eh_budget(NEW.tenant_id,moment);
```
- **Lock order is unchanged:** the tenant row stays after card → head → episode (ROWS), exactly where `eh_budget` already took it. `eh_budget` now re-takes a held lock.
- **Readers:** `eh_budget`'s window (M:1176–1177), `lease_expires_at`, `last_observed_at`, the `lease_claimed`/`lease_reclaimed` fact, and M:1307/1310.
- **Incumbent witnesses it meets:** every `_intent`, and the cap witnesses C-W21a–c (sequential; green by reading).
- **Waits that remain:** none inside the branch. The after-trigger staged-fact checks meet a tenant row this transaction holds `FOR UPDATE` and a card ROWS holds. Complete for product/1W.

**(c) `spine.eh_permit_guard()` — the tenant row locked, then the clock re-read, after the epoch's locks and the outbox lock** (witnesses W3 and W3b; A1 adopted, because W3b is red)
```diff
  o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);
+ -- E-27 (PR-150 A1): the tenant row the budget locks is locked first, then the clock is read
+ -- again, after the epoch's card, head and episode locks and the outbox lock.
+ PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;
+ moment:=clock_timestamp();
  IF o.state IS DISTINCT FROM 'claimed' OR o.lease_expires_at<=moment OR o.pinned_epoch IS DISTINCT FROM epoch
```
- **Lock order:** the tenant row stays last, now before M:1333's check instead of after it (a refused permit has merely taken it early).
- **Readers:** M:1333, 1335, `reserved_at`/`enter_before` (M:1338, read by M:1364, M:1022, M:1177), M:1340, M:1342.
- **Incumbent witnesses it meets:** `_permit` gh:899, and every `_intent`.
- **Waits that remain:** the INSERT's after-trigger foreign-key check on its attempt row. That is fixture only (the organ's `_intent` holds the attempt row through ROWS, or inserted it); stale stamp.

**(d) `spine.eh_episode_guard()`, INSERT branch — the clock re-read after the card and head locks** (witness W4)
```diff
  PERFORM 1 FROM spine.emergency_handoff_heads WHERE tenant_id=NEW.tenant_id FOR UPDATE;
+ -- E-27: a discovery that waited on the card or the head is stamped after the wait.
+ moment:=clock_timestamp();
  src:=spine.eh_predecessor(NEW.tenant_id,NEW.card_id);
```
- **Readers:** M:776 (`origin_at`, `discovery_only` only; `_OWED`'s S1 and `_episode`), M:788 (expiry), M:801, M:968–971.
- **Incumbent witnesses it meets:**
  - the discovery fixtures (gh:861, gh:2919, races :1631), C-W10, the SMS unit's pass-1b witnesses in `test_overlay_release.py`;
  - `db/apply_harness.py::probe_0127_governed_handoff` (:204), not moved.
- **Waits that remain:**
  - after-trigger foreign-key checks (tenant `KEY SHARE`; artifact `KEY SHARE`). Every in-flight organ claim or permit holds the head row, so discovery already waited at :772. Ratify and revoke are serialized by `_pre`. No statement locks an artifact row `FOR UPDATE` (`git grep … emergency_handoff_artifacts … FOR UPDATE` exits 1). So this is fixture only (a typed INSERT without `_pre`); stale stamp.
  - **A7/E-31 is not refuted.** My re-read of `_discover` (H:1009–1019), the INSERT branch (M:768–803) and `eh_predecessor` (M:370–418) finds no read of the card's overlay. Not planned here.

**(b) `packages/spine/triage/handoff.py::_uncertain` takes ROWS(ep) first** (witness W5)
```diff
-def _uncertain(conn, tenant_id, attempt_id, cause):
+def _uncertain(conn, tenant_id, ep, attempt_id, cause):
     """TC U1 in a new top-level transaction: the possible entry owes reconciliation (reconcile, P)."""
     with conn.transaction(), conn.cursor() as cur:
         _pre(cur, tenant_id)
+        _rows(cur, tenant_id, ep)  # E-27: the siblings' order — the card before the attempt row, never after
         cur.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s"
@@ _enter, the _CallbackError handler
-        _uncertain(conn, t, attempt, "callback_error")
+        _uncertain(conn, t, ep, attempt, "callback_error")
@@ _enter, Decision A5's probe
-            _uncertain(conn, t, attempt, "outcome_commit_ack_uncertain")
+            _uncertain(conn, t, ep, attempt, "outcome_commit_ack_uncertain")
```
- **Readers:** its two calls only. There is no stored value.
- **Incumbent witnesses it meets:** P-W2, P-W3, P-W4 (sequential; green by reading). P-W4's committed half still gets `eh_attempt_immutable` (M:1040–1041).
- **P-W2's docstring (A5, THE_HANDOFF §3.15's second-site rule).** Append one dated sentence after its σ line (tip :2184 / amendment :2410): "(E-27, PR-150: `_uncertain` now takes the episode — the call is `_uncertain(conn, t, ep, attempt, "callback_error")`; this σ removes that call.)"
- **Cost (A6).** `_uncertain` now waits in ROWS behind any other ROWS holder on the campus (the head row), and behind a claim or confirmation holding the card. A 55P03 after 250 ms loses the `callback_error` mark:
  - the outbox stays `claimed`;
  - `_enter`'s `failures` append after the call is skipped, and `_isolated` counts `contention`;
  - D recovers the attempt by lookup after the 10 s lease, as for every sibling.
- **Waits that remain after its UPDATE:** none. The guard re-takes held locks, and the staged facts' tenant `KEY SHARE` has no `FOR UPDATE` holder able to run beside the head row.

**Found while planning, NOT planned here — proposed residual (measured by probe P4).**
- **The class:** a guard's stamp is taken before an after-trigger foreign-key wait. It is product/1W for one act: a named human's `claim_handoff`.
- **What happens:** the claim stamps `owner_claimed` in `eh_episode_guard`'s UPDATE branch. Its staged fact's foreign key then waits `KEY SHARE` on the tenant row that the organ's `_intent` on another episode holds `FOR UPDATE` in `eh_budget`, or, by reading, that a ratification or revocation holds.
- **Measured:** P4, 3 of 3 on the tip (15.0, 15.5, 16.8 ms) and 1 of 1 on the amendment (14.5 ms). The claim waited in its UPDATE on a `transactionid` ShareLock, with a granted `tuple` lock on `spine.tenants`.
- **Its effect is a stale stamp only,** bounded by the claim's 250 ms `lock_timeout`. There is no false reason or refusal, because M:839 runs before the wait.
- **The confirmation is not affected, by reading.** Its first staged INSERT (`release.py`) takes the `KEY SHARE` before any guard clock.
- **Cure shapes:**
  - FIRST: `claim_handoff` takes `SELECT 1 FROM spine.tenants WHERE tenant_id=%s FOR KEY SHARE` before its UPDATE;
  - SECOND: the same lock and a re-read at the start of the UPDATE branch.
- **Why it is not here:** it is outside PR-142 (3)'s frame and changes a human act's path. I recommend the orchestrator open it as its own residual, with P4 as its witness construction.

## The witnesses
**Placement and cost.**
- **Where:** `test_governed_handoff_races.py`, class `GovernedHandoffCutCPerformerCure`, appended after `test_E_W7b_…` and before the `PR-125 (3)` rule (tip :2041 / amendment :2267), under one sub-heading comment.
- **The class docstring** gets one dated sentence appended after the amendment's.
- **Apparatus methods** go beside the witnesses (not after `_session_gone`, where the amendment put `_probe`): `_thread`, `_observed`, `_claimant`, `_paused_claim`, `_rows_holder`, `_key_share_holder`. Borrowed fixtures are class attributes, as `GovernedHandoffCutBFinalCases` does.
- **Shard:** shard 1. `partition(discover(), 6)` at 0425c9f9 put races in shard 1 and gh in 6; the tip adds no module. The apparatus lives there, and no module moves.
- **Cost:** the seven cores measured **2.466 / 2.409 / 2.320 s** per run on the tip and **2.440 s** on the amendment (`--durations`, this machine, other agents' load).
- **Relayed, not re-measured by me:** shard 1 at 927.1 s at `1be34465` (`C/exchange/session-prepared-2026-09-25/shards-whole-1be34465-20260930/whole-output.txt:6`) against the 1,800 s cap; the amendment adds its own witnesses.

**Common construction.**
- **Holders:**
  - the claim is the test's own `cutc_watch(db_util.DSN, db_util.TENANT, before_statement=hook)`, paused before `UPDATE spine.emergency_handoffs SET owner_operator_id=`;
  - a ROWS locker is the organ's `_pre` and `_rows` in a transaction the test holds open;
  - a `KEY SHARE` holder is an ordinary card INSERT held open.
- **Every holder RAISES if not released within 30 s (A4).**
- **Observation:** a third connection polls `SELECT wait_event_type,pg_blocking_pids(pid) FROM pg_stat_activity WHERE pid=%s` until it sees `'Lock'` with the holder's pid, bounded at 10 s and stopping early if the waiter ends.
- **Release happens only on that observation. Every "the race was not run" outcome FAILS, never passes and never ERRORs (A4):**
  - not observed → `assertTrue(seen, 'the race was not run: …')`;
  - holder error → FAIL;
  - a waiter's 55P03 → `fail('the race was not run: … inside the organ\'s 250 ms lock_timeout (55P03)')` where the waiter carries one;
  - any other waiter error goes through `refusal()`.

**Where no 55P03 can arise.** W1r, W2, W3 and W3b use waiters with no `lock_timeout` (the server default is 0), and their holders never wait. W4, W5 and W6's waiters carry the organ's 250 ms. Their holders' remaining work after release (one INSERT, or three `SELECT … FOR UPDATE` or a clock read, plus COMMIT) is measured at 1.9–7.0 ms.

**Each witness below gives its first red on the product tip, verbatim from `v2tip1.out`, and its sabotage (σ) after the cure.** Every red recurred in runs 2, 3 and the amendment run.

| # | name | hunk | failure mode (one sentence) |
|---|---|---|---|
| W1 | `test_E27_W1_an_uncertain_write_that_waited_behind_a_named_humans_claim_writes_no_false_clock_uncertain` | (a) | A claim committed while an uncertainty write waits on the card makes the attempt guard commit a false, absorbing `clock_uncertain`. |
| W2 | `test_E27_W2_a_lawful_cancellation_that_waited_behind_a_claim_is_not_refused_as_a_clock_regression` | (a+) | A lawful outbox move that waited behind a committed claim is refused `eh_clock_uncertain`. |
| W3 | `test_E27_W3_a_permit_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp` | (c) | A permit that waited on the head row is stamped before a stamp its holder wrote meanwhile. |
| W3b | `test_E27_W3b_a_permit_that_waited_behind_a_campus_write_is_stamped_after_its_commit` | (c) | A permit that waited on the tenant row is stamped before the holder's commit. |
| W4 | `test_E27_W4_a_discovery_that_waited_behind_another_episodes_rows_is_stamped_after_their_stamp` | (d) | A discovery that waited on the head row is stamped before its holder's stamp. |
| W5 | `test_E27_W5_an_uncertain_write_and_a_sibling_holding_rows_never_meet_in_a_lock_cycle` | (b) | `_uncertain` holds the attempt row while waiting for the card, a ROWS sibling waits on that row, and the mark is lost to 55P03. |
| W6 | `test_E27_W6_the_organs_claim_that_waited_behind_a_campus_write_is_stamped_after_its_commit` | (a++) | The organ's claim that waited in the budget's tenant lock is stamped, and its budget counted, before the holder's commit. |

**W1 (hunk (a)).**
- **Construction:**
  1. `_distinct_owner_artifact`, `gh.cutc_card`, `_discover`.
  2. `_prepare`, `_claim` and `_permit` as `spine_app`.
  3. The artifact owner is disabled.
  4. The claim is paused.
  5. The waiter is the fixture statement `UPDATE spine.emergency_handoff_attempts SET uncertainty_cause='callback_error' …`, in its own transaction.
- **Docstring (A2, exact):** "Its waiter is the suite's fixture statement (the one `_execution_uncertain` runs), standing for any attempt writer that reaches this guard's clock before the card lock. The organ's own `_uncertain` did reach it — residual E-27, measured 40 of 40 by investigator 4703 and 1 of 1 by door 4699 — and, after this unit's hunk (b), it takes ROWS first, so its trigger reads the clock only after the card; the fixture statement keeps this witness on hunk (a) alone."
- **Assertions:**
  1. observed;
  2. the claim committed;
  3. no waiter error;
  4. `(phase, manual_reason, recovery_pending) == ('queued', None, True)`;
  5. operations `['owner_claimed','outcome_observed']`;
  6. rising stamps.
- **First red:**
  `AssertionError: Tuples differ: ('manual_required', 'clock_uncertain', True) != ('queued', None, True)` … `: a claim committed while the uncertain write waited made the store write manual_required/clock_uncertain; facts [('owner_claimed', None, '2026-09-30T00:59:16.848699Z'), ('outcome_observed', None, '2026-09-30T00:59:16.845188Z'), ('manual_required', 'clock_uncertain', '2026-09-30T00:59:16.845188Z')]`
- **σ:** delete (a)'s lines → RED at step 4.

**W2 (hunk (a+)).**
- **Construction:** as W1, but with `_prepare` only. The waiter is `UPDATE spine.emergency_handoff_outbox SET state='cancelled' …`, which is lawful because the disabled owner gives `owner_unavailable`.
- **Docstring:** "Its state is constructed by the apparatus; no product path was observed to reach it: every product writer of an outbox row holds the episode's card first."
- **Assertions:**
  1. observed; the claim committed;
  2. `refusal(error) is None`;
  3. `('cancelled','manual_required','owner_unavailable')`;
  4. operations `['owner_claimed','manual_required']`.
- **First red:** `AssertionError: ('23514', 'eh_clock_uncertain', 'CheckViolation', 'eh_clock_uncertain') is not None : a lawful cancellation that waited behind a committed claim was refused`
- **σ:** delete (a+)'s lines → RED at step 2. W6 stays green.

**W3 (hunk (c), the head-row wait).**
- **Construction:**
  1. `gh.cutc_ratify`; two episodes; ep1 gets `_prepare` and `_claim`.
  2. The locker holds PRE and ROWS(ep2).
  3. The waiter is the fixture permit INSERT for ep1.
  4. On the observation, the locker inserts ep2's attempt and commits.
- **Docstring:** "Its state is constructed by the apparatus; no product path was observed to reach it: the organ's permit INSERT follows ROWS and its own claim's budget lock in the same transaction."
- **Assertion:** `reserved_at >=` the locker's `attempt_prepared.observed_at`.
- **First red:** `AssertionError: datetime.datetime(2026, 9, 30, 0, 59, 17, 499893, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) not greater than or equal to datetime.datetime(2026, 9, 30, 0, 59, 17, 502653, tzinfo=datetime.timezone.utc) : the permit is stamped reserved_at before the stamp of the transaction it waited behind`
- **Skew:** 2.8 / 3.5 / 3.4 ms on the tip; 3.6 ms on the amendment.
- **σ:** (c) placed before `eh_current_epoch` → W3 RED, W3b green.

**W3b (hunk (c), the tenant-row wait; door 4699's B1c).**
- **Construction:** as W3's ep1. The holder is a card INSERT held open (`KEY SHARE` on the tenant row). The waiter is the fixture permit INSERT, which waited with a granted `tuple` lock on `spine.tenants`.
- **Docstring:** as W3.
- **Assertion:** `reserved_at >=` the holder's pre-commit `clock_timestamp()`.
- **First red:** `AssertionError: datetime.datetime(2026, 9, 30, 0, 59, 17, 788448, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) not greater than or equal to datetime.datetime(2026, 9, 30, 0, 59, 17, 798817, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) : the permit is stamped reserved_at before the commit it waited behind in eh_budget`
- **Skew:** 10.4 / 11.4 / 11.7 ms on the tip; 12.6 ms on the amendment.
- **σ:** delete (c)'s tenant-lock line → W3b RED, W3 green.

**W4 (hunk (d)).**
- **Construction:** `gh.cutc_ratify`; ep2 discovered; card3 carded. The locker holds PRE and ROWS(ep2). The waiter is the organ's `H._discover` on card3.
- **Docstring:** "The pause is the apparatus's. One worker reaches the card-lock variant behind a named human's confirmation (door 4699 A7); two workers on one campus reach this head-row variant; no run has observed either in the product."
- **Assertions:**
  1. observed;
  2. the locker committed;
  3. a 55P03 → "race not run";
  4. `discovered == 1`;
  5. the `discovered` stamp `>=` the locker's stamp.
- **First red:** `AssertionError: datetime.datetime(2026, 9, 30, 0, 59, 18, 60373, tzinfo=datetime.timezone.utc) not greater than or equal to datetime.datetime(2026, 9, 30, 0, 59, 18, 62362, tzinfo=datetime.timezone.utc) : discovery is stamped before the stamp of the transaction it waited behind`
- **Skew:** 2.0 / 1.9 / 2.0 ms on the tip; 1.9 ms on the amendment.
- **σ:** delete (d)'s lines → RED at step 5.

**W5 (hunk (b)).**
- **Construction:** one episode with `_prepare`, `_claim` and `_permit`. The locker runs PRE and ROWS, paused before its head statement (after the card). The waiter is the organ's `H._uncertain`. The cycle is observed as the locker blocked by the waiter.
- **Docstring:** "The pause is the apparatus's; a second worker's move on the same episode reaches this schedule by reading; no run has observed it."
- **Assertions:**
  1. observed;
  2. a 55P03 with the cycle → FAIL with the cycle sentence; without the cycle → FAIL "the race was not run: …";
  3. `('reconcile','callback_error',True)`.
- **First red:** `AssertionError: the uncertain write and a sibling holding ROWS met in a lock cycle: the write held the attempt row while it waited for the card, the sibling's ROWS waited on that row, and the write got 55P03`. In every run the store was left at outbox `claimed`, cause null.
- **σ:** delete (b)'s `_rows` line → RED at step 2.

**W6 (hunk (a++); door 4699's B1 construction).**
- **Construction:**
  1. `gh.cutc_ratify`, `gh.cutc_card`, `_discover`, `gh.cutc_fake`.
  2. The holder is a card INSERT held open.
  3. The waiter is the organ's `H._dispatch(W, T, episode, fake, claimant, out)`.
  4. It is observed waiting in `UPDATE spine.emergency_handoff_outbox SET state='claimed' …` on the holder's `transactionid`.
  5. On release, the holder reads `clock_timestamp()` and commits.
- **Docstring:** "A product path with one worker: the holder is an ordinary campus write (a card inserted, whose foreign key holds FOR KEY SHARE on the campus's tenant row); the organ's own claim waits behind it in the budget's lock — measured by door 4699 and by investigator 4703."
- **Assertions:**
  1. observed;
  2. the holder committed;
  3. a 55P03 → "race not run";
  4. no other error;
  5. one `lease_claimed`;
  6. **`lease_claimed.observed_at >=` the holder's pre-commit clock**.
- **First red:** `AssertionError: datetime.datetime(2026, 9, 30, 0, 59, 18, 863563, tzinfo=datetime.timezone.utc) not greater than or equal to datetime.datetime(2026, 9, 30, 0, 59, 18, 869117, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) : the organ's claim is stamped before the commit it waited behind in eh_budget`
- **Skew:** 5.6 / 7.0 / 5.2 ms on the tip; 5.4 ms on the amendment. The send otherwise completed every time (`claimed 1, entered 1, accepted 1, failures []`).
- **σ:** delete (a++)'s two statements → RED at step 6. W2 stays green.

**The false refusal at the cap's edge (decision 1).** It **cannot be witnessed without a real wait of about 70 s**:
- `eh_budget` counts permits with `reserved_at>moment-interval '70 seconds'` (M:1176–1177);
- a stale `moment` only miscounts a permit that aged out during the wait, i.e. one reserved about 70 s before the decision;
- `reserved_at` is stamped by the permit guard from the database clock (M:1338), which no witness may move.

The only construction is therefore an `acceptance_`-class one (like `acceptance_C_W22`), which this unit does not plan. **What the unit claims:** by reading, the tenant lock and the re-read precede `PERFORM spine.eh_budget(NEW.tenant_id,moment)`, so the budget counts from the post-wait reading. W6 witnesses that reading through the lease stamp, which the same branch writes from the same variable. **The one misplacement no witness bites:** the re-read placed after the budget call. Then the budget reads the stale clock and the lease the fresh one, and W6 stays green. The door checks it by reading.

**The organ's own race, W1p, is kept as EVIDENCE, not a committed test (A3).**
- **What the maker keeps:** `e27_w1p_evidence.py`, outside every tree. It is `test_W1p_organ_waiter`'s core and helpers from `S/4703/witness_scratch_v2.py`, looped as 10 fresh-campus trials per run, writing one JSON line per trial and a final summary line: `W1p <tree>: false clock_uncertain k/10`.
- **Where it runs:** with the maker's own worker id, in a detached scratch worktree of commit 2, on four trees, each sabotage applied uncommitted and reverted, with `git diff --quiet` exiting 0 after each:
  - commit 2 → expected 0/10;
  - σ(a) → 0/10;
  - σ(b) → 0/10;
  - σ(a)+σ(b) → 10/10.
- **Where it is kept:** the script and its four logs are handed back with the maker's report. The orchestrator files them beside it (`C/exchange/session-prepared-2026-09-25/makers/<E-27 cure maker>/`). The report quotes the four summary lines.

**The σ logs of all seven witnesses are mandatory evidence** from commit 2's tree.

## What is not made, and why
- **The false refusal's own witness** (about 70 s; see above).
- **W1p as a committed test.** It has no single-hunk signal, so it is evidence only (A3).
- **The residual waits** listed under each hunk. All are fixture only, and each writes a stale stamp; none writes a false reason or a false refusal.
- **The human claim's after-trigger stamp** (P4). Proposed as its own residual, above.
- **E-31** (A7, the overlay not re-read): not this unit's, and my re-read does not refute it.
- **E-26 / A8** (the fold/claim cycle): not this unit's.
- **The reach of the false reason in real operation** stays not established (PR-142 (4)).
- **The false record already possible: nothing is owed.**
  - "None" rests on these facts:
    - there is no deployment;
    - 0127 is absent from the local `main` ref (`git ls-tree` printed nothing at `cc207fd5`);
    - every suite database is created by `db_util.start_db()` and removed with its volume (`docker rm -f -v`);
    - no incumbent test races a claim against an uncertainty write;
    - every false `clock_uncertain` episode I wrote lived only in my own container, which is removed: 41 in my first measurement, 6 in v1's runs, and 8 in this round's runs (W1r and W1p, four runs);
    - I did not look inside other agents' containers.
  - An existing false reason would remain. It is append-only (M:1667–1672) and absorbing, and a named human's confirmation (M:939–953) is its only exit.

## What a person sees
This is after the cure, in the race my drive forces.
- **Measured stand-in, P3** (sibling order; 3 of 3 on the tip): the episode reads `queued`, reason null, `recovery_pending` true (revision 6), attempt `callback_error`, outbox `reconcile`.
- **The ledger:** `owner_claimed` (human `dean-rivera`, e.g. `00:59:15.681254Z`), then `outcome_observed` (`execution_uncertainty`, e.g. `00:59:15.702420Z`). The stamps rise with the revisions, and no `manual_required` appears.
- **The page:** none owed until the first due time (`_PAGE_OWED`, tip H:928; by reading).
- **The claimant's reply:** `queued`, P false, read inside the claim. By reading.
- **Under (a) alone** the end state is the same by reading; that was not measured.
- **In W6's schedule** nothing changes that a person relies on. The send already completes on the base; after the cure the lease and its fact are stamped after the campus write they waited behind. By reading, a claim the window admits at the cap's edge is no longer held.

## Checker changes, bound and sealed files
- **No incumbent witness is changed, replaced, weakened or deleted.** Seven witnesses are added; additions are not checker changes (doctrine §6). So no bypass door and no register entry are owed.
- **P-W2's dated sentence** is words-only and changes no assertion, which is not a register entry (PR-128 (3)'s precedent).
- **The bound files** (`tools/stranger_sources.json`: fourteen files, door-confirmed at the tip) include none of M, H or races. **The sealed set** (`tools/session.py:108–121`, plus the brief's list) includes none of them either.
- **Instruments.** The door confirmed each at the tip: no new `ENABLE ALWAYS`, RLS, `_WEAKENING` spelling, `eh_refuse`, trigger or policy; anchors 104 and 63, `ALLOWED_WEAKENINGS["0127"]`, the refusal census and map row `7 | 30 | 37 | 7 | 0` unchanged; `_uncertain` private. **Hunk comments must avoid the weakening spellings.**
- **Done means:**
  - commit 1 red on BASE at the seven named assertions;
  - commit 2 green;
  - the seven σ logs;
  - the W1p evidence record;
  - the races, `test_governed_handoff`, `test_overlay_release`, `test_migrations`, `test_archmap` and `test_suite_integrity` modules run whole;
  - numstat equals the three paths;
  - bound and sealed `git diff --quiet` exits 0;
  - container and volume closure.

## For the founder
None. No word, page, route or rule changes. A false reason and a false refusal stop being written, and stamps move later only by a lock wait. P4's residual is for the orchestrator to open.

## What changed since v1
- **B1 cured:** new hunk (a++) with witness W6, measured red.
- v1's refuted premise ("tenant-row holders are serialized behind the head row …") is struck. The tenant row's `FOR UPDATE` holders and its `KEY SHARE` takers are enumerated from the bytes.
- **A1:** hunk (c) now locks the tenant row before its re-read, with new witness W3b (red) beside W3. Each has its own σ.
- **A2:** W1's docstring is replaced by the drafted true sentence.
- **A3:** W1p is recorded as evidence, with its protocol.
- **A4:** W2 uses `refusal()`, and every holder raises when unreleased.
- **A5:** P-W2's dated sentence is now required.
- **A6:** (b)'s cost is stated.
- **A7 → E-31** and **A8 → E-26** are noted, not planned. My re-read does not refute A7.
- **New:** "the waits that remain" is given per hunk with reach and effect, and the P4 finding (the human claim's after-trigger stamp) is measured and proposed as a residual.
- **Anchors** are re-derived on `8e9a12da` and `ca85a7df`. Every witness is re-measured red on both.

## Could not verify
- **No cure was applied** (maker ≠ checker). Every green after the cure, every σ's red, and W1p's four-tree record are predicted by construction.
- **The false refusal** rests on reading (about 70 s needed).
- **Reach not observed** in the product for W4, W5 or P4's ratification variant.
- **Relayed:** shard times.
- **Organ-private names:** the witnesses import `_pre`, `_rows`, `_uncertain`, `_discover` and `_dispatch`. A rename would surface as an ERROR, not an assertion. They exist at both tips, so every first red above is an assertion.
- **This round's volume ids were not captured.** Their removal rests on `stop_db`'s `-v` and on the container's absence.
- **The grep of tenant-row lockers** can miss unusual statement forms.

## Closure
- **Container absent.** `docker ps -a --filter name=spine-intake-test-pg-4703` printed nothing.
- **No process or port left.** `pgrep -fl "4703/witness_scratch"` and `lsof -iTCP:10204` both exit 1.
- **Scratch worktree removed.** Both checkouts I used were clean (`git status --porcelain` empty). Each `worktree remove --force` exited 0, and `worktree list` shows no 4703 entry.
- **The tips are untouched.** W2 is still at `8e9a12da` and clean, and the amendment branch is still at `ca85a7df`. No other agent's container was touched, and nothing was written into any tree or under `exchange/`.
- **What remains under `S/4703/`:**
  - `witness_scratch_v2.py`, `v2tip1..3.out/.log`, `v2amd.out/.log`;
  - v1's `witness_scratch.py` and `witness1..3.*`;
  - the first measurement's `drive.py`, `run1/2.*`, `smoke.out`;
  - the two event captures.
