*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4703's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*


# INVESTIGATOR 4703: can a claim that commits during an uncertain-send write make the store commit a false `clock_uncertain`? (residual E-27; door 4699 A2; PR-138 (3))

**Verdict: yes.** On the real schema, `eh_attempt_guard` committed `manual_required`/`clock_uncertain` in **40 of 40** driven races (20 in each of two full runs). It did so in **0 of 20** controls and in **0 of 5** late trials, where the guard's caller got 55P03 and wrote nothing. The false reason is written when all three of these hold:
- the organ's `_uncertain` reads the guard's clock;
- it then waits on the card lock of a human `claim_handoff`;
- the claim's write and commit land inside the 250 ms lock wait.

On this machine the claim's write and commit always fit, in 21.6–34.7 ms.

No clock ran backwards. The store's two readings are 2.8–6.8 ms apart and in true order. The guard compared a reading taken before its wait against one committed during it.

The chance of this in real operation is **not established**. By reading, a lawful claim and an `_uncertain` write can meet only through an administrator deactivating the task owner outside the product (see Reach).

Report text only; no file was written (the harness refuses sub-agent report files). The brief governs. My definition pins extra-high effort; the founder asked for high. I ran as defined.

## Basis
- **The product candidate (W2).** `~/.codex/worktrees/platform-landing/Libration AI Platform`, branch `codex/governed-handoff-root-r3`.
  - HEAD at start: `1be34465a26686865a02027b66069b2bfc4de706`, as the brief expected.
  - HEAD at closure: `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`. W2 moved during my run through two test-only commits, `a2a0b71e` and `0425c9f9`. Only `packages/spine/tests/test_governed_handoff_races.py` changed, in hunks at :1969 and after.
  - `git diff --quiet 1be34465 0425c9f9 -- db/migrations/0127_governed_emergency_handoff.sql packages/spine/triage/handoff.py packages/spine/tests/test_governed_handoff.py packages/spine/tests/db_util.py` exits 0. So M and H, and every fixture I used, are byte-identical at both tips. The races apparatus I imported (`CutCCursor`, `cutc_watch`, :283–335) sits before the changed hunks.
- **Where I ran.** A detached scratch worktree at `1be34465` (`S/4703/wt`, now removed). I never edited W2 and ran nothing from it; I only read it with `git`.
- **Files read by the drive at run time (sha256):**
  - M = `db/migrations/0127_governed_emergency_handoff.sql`: `62cf1dce03550cff6a0d61ec4248ce03c1fc8d911e9b9533cc09b8e312d5d7d5`
  - H = `packages/spine/triage/handoff.py`: `48521c0fd316aa807183ff47a72a566957ebeb1c306358c6db15646fa1368ca3`
- **Database.** The suite's own `db_util.start_db()` with `SPINE_TEST_WORKER=4703`:
  - container `spine-intake-test-pg-4703`, port 5501+4703 = **10204**, image `pgvector/pgvector:pg18`;
  - 127 migrations; server `18.6 (Debian 18.6-1.pgdg12+2)`; server default `lock_timeout` 0; `deadlock_timeout` 1s.
  - The live function `spine.eh_attempt_guard()` was checked with `pg_get_functiondef`: it declares `moment` before its card `FOR UPDATE` (`true` in each run's schema line).
- **Runtime.** Python 3.14.3 and psycopg 3.3.4 locally. CI pins Python 3.12; this is not the same interpreter.
- **Artefacts** (all under `S = /private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4703/`):
  - `drive.py` — the one drive script.
  - `run2.log` / `run2.out` — primary run: 20 race, 10 control, 5 late, 20 reach. 03:31:57 → 03:32:34 IST, exit 0.
  - `run1.log` / `run1.out` — replication: 20 race, 10 control, 20 reach. 03:30:47 → 03:31:21 IST, exit 0. It used the same script before the late arm was added.
  - `smoke.out` — a one-trial-per-arm shakedown (race 1/1 false reason; control 1/1 none). I don't count it in any total.
  - Both logs end in their `SUMMARY` line.
- **Before any record or command chain** I read `exchange/THE_HANDOFF.md` §8 and its index. I used no pipes for exit statuses and no `cd`.

## The five claims, each CONFIRMED / WRONG / NOT ESTABLISHED
I re-read each anchor at `1be34465` (Read of M:1020–1210 and H:180–240 and H:730–1520) and ran `grep -n "clock_timestamp()" M`.

1. **CONFIRMED.**
   - `spine.eh_attempt_guard()` is defined at M:1028. Its DECLARE at M:1032 is `moment timestamptz:=clock_timestamp()`. The row locks come after it: the card `FOR UPDATE` at M:1045, then the episode at M:1046.
   - The live function in the database has the same order.
   - Measured: A's wait was inside `UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=$1 …` (`pg_stat_activity.query`). It was `wait_event_type='Lock'`, `transactionid`, with `pg_blocking_pids` equal to B's pid, in 20/20 race trials.
2. **CONFIRMED.**
   - The uncertainty branch is M:1116–1123. `e.last_observed_at:=moment` is at M:1121, and the outcome_observed proof at M:1122–1123.
   - The clock branch is M:1154–1157: `IF moment<initial.last_observed_at` writes `manual_reason:='clock_uncertain'` at M:1156.
   - `initial` is read after the locks (M:1047), so it sees what a writer committed during the wait.
   - Nuance: the branch fires only if `e.phase<>'human_confirmed'` and the episode is not already manual for a non-recoverable reason (M:1154–1155).
3. **CONFIRMED, with one precision.**
   - `_uncertain` (H:977–982) opens a transaction and runs `_pre` (H:922, which is `_start` plus two table locks). Then it runs one `UPDATE … SET uncertainty_cause=…`, with no `_rows` (H:929).
   - Precision: PostgreSQL takes the attempt row's own lock for that UPDATE before the BEFORE trigger fires. It takes no card, episode or outbox row lock before the trigger.
   - Every sibling that moves an existing episode takes `_rows` first: H:1004, 1038, 1049, 1072, 1117, 1161, 1237, 1338, 1363.
   - `_discover` (H:985–994) takes only `_pre`; it inserts a new episode.
4. **CONFIRMED.**
   - `claim_handoff` (H:743) locks the card (H:765–766), then the episode `FOR UPDATE` (H:767–768), and writes the episode (H:785–787).
   - Neither the function nor the triggers its write fires lock an attempt row:
     - the episode guard's owner_claimed branch (M:853–865);
     - `z_eh_stage_capture` for this table only inserts staging (M:741–746);
     - `zz_eh_episode_mirrors` enters its `FOR UPDATE OF o` loop only on a new absorbing manualization (M:1513–1520).
   - Corroborated by measurement: in 40/40 races A held the attempt row while B wrote and committed, with no timeout and no deadlock.
5. **CONFIRMED for every write transaction; not literally for every transaction.**
   - `_start` sets `lock_timeout = '250ms'` (H:212). It is used by `_pre` and so by every performer move, and by ratify (H:273), revoke (H:310) and `load_authority` (H:444). `claim_handoff` sets its own 250 ms (H:749).
   - Three read-only transactions set none: `read_artifact` (H:341), `read_handoffs` (H:582) and `read_card_handoff` (H:724). The nominations (H:1403) run outside a transaction.
   - Measured, late arm, 5/5: A left its wait after 250.734–251.341 ms with `LockNotAvailable`, SQLSTATE `55P03`, "canceling statement due to lock timeout". Nothing of A was written: `uncertainty_cause` NULL, outbox `claimed`, `recovery_pending` false, and no `outcome_observed` fact.

**None of the five is wrong. The measurement is not moot.**

## The drive
- **What it does.** `S/4703/drive.py` chdirs into the scratch worktree and asserts worker 4703, container and port. It calls `db_util.start_db()` and then runs these arms:
  - **race**: B is paused before its write and released only on an observation of A waiting.
  - **control**: the same, but B commits with its write not sent.
  - **late** (run 2 only): B is released only on a second observation, that A's call has left its wait. This was added to measure claim 5's 55P03 half; nothing was released on elapsed time.
  - **reach**: B runs unpaused and alone.
- **Order.** Race, race, control repeated, so the arms interleave under the same load; then late; then reach.
- **Every trial is a fresh fictional campus and episode.** It builds them with the suite's own fixtures, through `GovernedHandoffCutBFinalCases` (test_governed_handoff.py:2876):
  1. `setUp` = `handoff_isolated_store_fixture` (:796): a new synthetic tenant with `dean-rivera` copied.
  2. `_distinct_owner_artifact` (:2904): the artifact is owned by `fictional-duty-owner` and ratified through the real route and fold.
  3. `handoff_web` and `handoff_fold`: a card.
  4. `_discover` (:2919): the episode, phase `queued`.
  5. In one transaction as `spine_app`: `_prepare`, `_claim`, `_permit` (:884–906). This leaves an attempt `prepared`, its outbox `claimed`, and a permit reserved.
  6. Deactivate the task owner, as the incumbent sequential test does at :3075.

  I chose this over `_prepared_claim` (:908) because a claim is lawful only when the task owner is inactive or null (H:776–783). `test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history` (:3061) is exactly this state claimed and then made uncertain sequentially, so the race is its interleaving.
- **Start state asserted every trial:** phase `queued`, `recovery_pending` false, outbox `claimed`, `uncertainty_cause` NULL, owner = the deactivated owner.
- **Connections.** All three use the owner DSN (`db_util.DSN`), as the suite's performer witnesses (`cutc_beat` on `case.conn`) and the claim route under test (`SPINE_DATABASE_URL=db_util.DSN`) do. Triggers are `ENABLE ALWAYS`, so they fire for this role. RLS is present in the schema but bypassed by this role; I did not exercise it.
- **How B is paused.** B calls the product function `H.claim_handoff` itself. It runs on the suite's apparatus `cutc_watch` (races :328; a `CutCWatch` connection with `CutCCursor`), whose `before_statement` hook runs before each statement is sent.
  - The hook blocks just before B's write (H:785). That is after its two `FOR UPDATE`s, its owner-active read (H:779) and `_actor` (H:784); so B holds the card and episode row locks.
  - In the control arm, a one-method subclass of `CutCCursor` does not send that one UPDATE. The same pause runs first, and the function then continues (`_episode` read) and commits normally.
  - Run 2 confirms: control B sent no episode write (10/10) and committed (10/10); race B sent it (20/20).
  - A bound breach (20 s) aborts B, which rolls it back; that is never a release. It never fired.
- **A.** A calls the product function `H._uncertain(A, T, attempt, 'callback_error')` itself, in a thread.
- **How A's wait is observed.** A third connection busy-polls `pg_stat_activity` for A's pid. It releases B at the first row with `wait_event_type='Lock'`, recording `wait_event`, `pg_blocking_pids`, the ungranted `pg_locks.locktype`, and `clock_timestamp()-pg_locks.waitstart`. Observation took 0.114–0.928 ms of wait age.
- **What is read afterwards,** from the store:
  - the episode's phase, manual_reason, recovery_pending, revision, last_observed_at and owner;
  - the attempt's status and `uncertainty_cause`, and the outbox `state`;
  - every staged `redirect.handoff_progress` fact for the card, in `staging_seq` order;
  - whether a page is owed, by the product's own predicate `H._PAGE_OWED` (H:904–905);
  - whether an on-call contact is configured;
  - the product read `H.read_card_handoff` for trial 0 of each arm;
  - the DB clock before and after each trial.
- **Walls.** No clock override, no trigger disablement, no `session_replication_role`. No `acceptance_` method was run, and no beat or sweep.

## Results
**Counts.** An outcome is the store's committed state after both A and B returned, or A's SQLSTATE if A raised.

| run | arm | n | false `clock_uncertain` committed | 55P03 | recorded without `clock_uncertain` | other |
|---|---|---|---|---|---|---|
| run 2 | race | 20 | **20** | 0 | 0 | 0 |
| run 2 | control | 10 | 0 | 0 | **10** | 0 |
| run 2 | late | 5 | 0 | **5** | 0 | 0 |
| run 1 | race | 20 | **20** | 0 | 0 | 0 |
| run 1 | control | 10 | 0 | 0 | **10** | 0 |

**What each arm left in the store** (run 2):
- **Every race:** `manual_required`/`clock_uncertain`, `recovery_pending` true, revision 7, outbox `reconcile`, `uncertainty_cause='callback_error'`, `_PAGE_OWED` true. The facts after the start are `owner_claimed` → `outcome_observed` → `manual_required(clock_uncertain)`.
- **Every control:** `queued`, manual_reason null, `recovery_pending` true, revision 5, outbox `reconcile`, `_PAGE_OWED` false. The one new fact is `outcome_observed`.
- **Every late trial:** `queued`, `recovery_pending` false, revision 5, outbox `claimed`, cause null. The one new fact is `owner_claimed`, which is B's.

**No clock ran backwards.** The driver set no clock. Measured by the store's own clock:
- In 40/40 races, A's reading (the `outcome_observed` fact's `observed_at`) is **earlier** than B's (the `owner_claimed` fact's `observed_at`), by 2.851–4.363 ms in run 2 and 2.809–6.779 ms in run 1.
- Both readings lie inside that trial's DB-clock bracket, taken before B started and after both returned.
- This is the order the drive imposed: A was observed waiting inside its trigger before B's write was sent.
- The committed `last_observed_at` equals A's earlier reading in 40/40. The guard itself **moved the episode's `last_observed_at` backwards**, from B's value to A's.

**One full trial's record** (run 2, race #0; printed verbatim from `run2.log`):
```
outcome false_clock_uncertain_committed | A: "returned" | B: "committed" | a_pid 994 b_pid 992
observation {"blocking_pids":[992],"locktype":"transactionid","query":"UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=$1 WHERE","wait_age_at_observation_ms":0.235,"wait_event":"transactionid","wait_event_type":"Lock"} | polls 10
timings_ms {"b_paused_before_a_start_ms":0.081,"observed_to_b_commit_sent_ms":18.669,"observed_to_b_commit_ms":25.247,"a_wait_est_ms":25.482,"observed_to_a_done_ms":66.34}
db_clock {"db_clock_before":"2026-09-29 22:02:15.104248+00:00","a_uncertain_moment":"2026-09-29T22:02:15.123525Z","b_claim_moment":"2026-09-29T22:02:15.126613Z","db_clock_after":"2026-09-29 22:02:15.191719+00:00"}
start {"attempt":{"status":"prepared","uncertainty_cause":null},"episode":{"first_deadline_missed_at":null,"first_due_at":"2026-09-29 22:03:15.000201+00:00","last_observed_at":"2026-09-29 22:02:15.060732+00:00","manual_reason":null,"owner_operator_id":"7f1ee19c-7d9a-47be-88e9-4d68ce961b5a","page_id":null,"page_status":"not_due","phase":"queued","recovery_pending":false,"revision":4},"outbox_state":"claimed"}
after.episode {"phase":"manual_required","manual_reason":"clock_uncertain","recovery_pending":true,"revision":7,"last_observed_at":"2026-09-29 22:02:15.123525+00:00","owner_operator_id":"875c5d45-2462-4125-b7fc-08e79decc2f4","page_id":null,"page_status":"not_due","first_due_at":"2026-09-29 22:03:15.000201+00:00"}
after.attempt {"status":"prepared","uncertainty_cause":"callback_error"} | outbox reconcile | page_owed True | oncall_configured False
 fact {"staging_seq":5,"revision":1,"operation":"discovered","from_phase":null,"to_phase":"queued","reason_code":null,"observed_at":"2026-09-29T22:02:15.015174Z","actor":{"ref":"emergency_handoff_worker","type":"system_job"}} data {"origin_basis":"callback_stage"}
 fact {"staging_seq":6,"revision":2,"operation":"attempt_prepared","from_phase":"queued","to_phase":"queued","reason_code":null,"observed_at":"2026-09-29T22:02:15.034263Z","actor":{"ref":"emergency_handoff_worker","type":"system_job"}} data {"request_sha256":"5cd58760d4886bd6e756d48d66d911aa78a67ff07923e4142582618d81fb645a"}
 fact {"staging_seq":7,"revision":3,"operation":"lease_claimed","from_phase":"queued","to_phase":"queued","reason_code":null,"observed_at":"2026-09-29T22:02:15.052718Z","actor":{"ref":"emergency_handoff_worker","type":"system_job"}} data {"claimant":"fictional-store-claimant","lease_expires_at":"2026-09-29T22:02:25.052718Z","lease_generation":1}
 fact {"staging_seq":8,"revision":4,"operation":"permit_reserved","from_phase":"queued","to_phase":"queued","reason_code":null,"observed_at":"2026-09-29T22:02:15.060732Z","actor":{"ref":"emergency_handoff_worker","type":"system_job"}} data {"enter_before":"2026-09-29T22:02:25.060732Z","reservation_horizon_seconds":70,"reserved_at":"2026-09-29T22:02:15.060732Z","rolling_window_seconds":60,"settings_version":1}
 fact {"staging_seq":9,"revision":5,"operation":"owner_claimed","from_phase":"queued","to_phase":"queued","reason_code":null,"observed_at":"2026-09-29T22:02:15.126613Z","actor":{"ref":"dean-rivera","type":"human"}} data {"reason":"Fictional duty officer takes the task.","request_id":"19437056-63f7-4877-b5c4-0fbe2438834c"}
 fact {"staging_seq":10,"revision":6,"operation":"outcome_observed","from_phase":"queued","to_phase":"queued","reason_code":null,"observed_at":"2026-09-29T22:02:15.123525Z","actor":{"ref":"emergency_handoff_worker","type":"system_job"}} data {"cause":"callback_error","outcome":"unknown","provenance":"execution_uncertainty","receipt_sha256":null}
 fact {"staging_seq":11,"revision":7,"operation":"manual_required","from_phase":"queued","to_phase":"manual_required","reason_code":"clock_uncertain","observed_at":"2026-09-29T22:02:15.123525Z","actor":{"ref":"emergency_handoff_worker","type":"system_job"}} data {}
B statements sent, in order: 1 SELECT spine.current_tenant() · 2 SET LOCAL lock_timeout='250ms' · 3 SET LOCAL statement_timeout='2000ms' · 4 LOCK TABLE spine.operators IN SHARE MODE · 5 LOCK TABLE spine.tenants IN SHARE MODE · 6 SELECT 1 FROM spine.operators o JOIN spine.tenants t … o.active AND t.synthetic · 7 SELECT card_id FROM spine.emergency_handoffs … · 8 SELECT card_id FROM spine.cards … FOR UPDATE · 9 SELECT owner_operator_id,claim_requests,phase,recovery_pending FROM spine.emergency_handoffs … FOR UPDATE · 10 SELECT active FROM spine.operators … · 11 SELECT set_config('app.handoff_actor_id',%s,true) · [pause, released on the observation] 12 UPDATE spine.emergency_handoffs SET owner_operator_id=%s,claim_request=%s … · 13–15 the _episode reads
```
(The last line joins the tool's one-statement-per-line output with `·`; the statement texts are verbatim except where marked `…`.)

**Timing table** (run 2, every trial). The columns are defined as:
- **wait age at obs** = `clock_timestamp()-pg_locks.waitstart` for A's ungranted lock, read in the observing query. DB clock.
- **obs→B commit** = the driver's `time.monotonic()` when `claim_handoff` returned (COMMIT acknowledged), minus its value at the poll that first saw A in `Lock`.
- **A wait until A done (est.)** = wait age + (A's return − observation). This mixes the DB clock and the driver clock.
- **B−A clock** = B's `owner_claimed` `observed_at` minus A's `outcome_observed` `observed_at`. DB clock.

| arm | # | outcome | wait age at obs (ms) | obs→B commit (ms) | A wait until A done (ms, est.) | B−A clock (ms) |
|---|---|---|---|---|---|---|
| race | 0 | false_clock_uncertain_committed | 0.235 | 25.247 | 66.575 | 3.088 |
| race | 1 | false_clock_uncertain_committed | 0.703 | 23.963 | 66.265 | 3.388 |
| control | 0 | recorded_without_clock_uncertain | 0.331 | 2.583 | 41.987 | — |
| race | 2 | false_clock_uncertain_committed | 0.128 | 23.255 | 66.164 | 2.853 |
| race | 3 | false_clock_uncertain_committed | 0.427 | 22.116 | 65.157 | 3.053 |
| control | 1 | recorded_without_clock_uncertain | 0.507 | 2.969 | 42.934 | — |
| race | 4 | false_clock_uncertain_committed | 0.388 | 23.44 | 66.633 | 3.382 |
| race | 5 | false_clock_uncertain_committed | 0.513 | 23.38 | 65.884 | 3.385 |
| control | 2 | recorded_without_clock_uncertain | 0.123 | 2.789 | 42.194 | — |
| race | 6 | false_clock_uncertain_committed | 0.222 | 21.907 | 65.992 | 2.987 |
| race | 7 | false_clock_uncertain_committed | 0.233 | 24.794 | 66.873 | 3.275 |
| control | 3 | recorded_without_clock_uncertain | 0.509 | 2.526 | 42.258 | — |
| race | 8 | false_clock_uncertain_committed | 0.511 | 22.347 | 63.722 | 3.306 |
| race | 9 | false_clock_uncertain_committed | 0.928 | 25.36 | 71.536 | 4.363 |
| control | 4 | recorded_without_clock_uncertain | 0.492 | 2.896 | 62.857 | — |
| race | 10 | false_clock_uncertain_committed | 0.558 | 22.789 | 66.958 | 3.292 |
| race | 11 | false_clock_uncertain_committed | 0.114 | 22.353 | 66.241 | 3.018 |
| control | 5 | recorded_without_clock_uncertain | 0.385 | 2.665 | 43.042 | — |
| race | 12 | false_clock_uncertain_committed | 0.487 | 24.739 | 71.076 | 3.384 |
| race | 13 | false_clock_uncertain_committed | 0.399 | 27.388 | 76.473 | 3.692 |
| control | 6 | recorded_without_clock_uncertain | 0.356 | 2.485 | 41.96 | — |
| race | 14 | false_clock_uncertain_committed | 0.221 | 21.637 | 61.273 | 2.851 |
| race | 15 | false_clock_uncertain_committed | 0.449 | 22.873 | 65.659 | 3.168 |
| control | 7 | recorded_without_clock_uncertain | 0.265 | 2.806 | 43.045 | — |
| race | 16 | false_clock_uncertain_committed | 0.37 | 24.766 | 67.972 | 3.082 |
| race | 17 | false_clock_uncertain_committed | 0.341 | 24.96 | 68.623 | 3.561 |
| control | 8 | recorded_without_clock_uncertain | 0.494 | 2.412 | 45.244 | — |
| race | 18 | false_clock_uncertain_committed | 0.555 | 22.04 | 65.802 | 3.539 |
| race | 19 | false_clock_uncertain_committed | 0.762 | 24.296 | 68.595 | 3.93 |
| control | 9 | recorded_without_clock_uncertain | 0.497 | 3.751 | 46.422 | — |
| late | 0 | 55P03 | 0.57 | 277.35 | 251.075 | — |
| late | 1 | 55P03 | 0.691 | 276.669 | 251.022 | — |
| late | 2 | 55P03 | 0.891 | 273.527 | 250.734 | — |
| late | 3 | 55P03 | 0.449 | 276.352 | 250.884 | — |
| late | 4 | 55P03 | 0.793 | 275.268 | 251.341 | — |

Run 1, same definitions: race obs→B commit 20.912–34.682 ms, control 2.343–3.028 ms. The full per-trial table is in `run1.log`.

**The timing question, answered.** A's 250 ms budget runs from its `waitstart`.
- In every race, B's write and commit landed within 0.114–0.928 ms (wait age) plus 21.637–34.682 ms (obs→B commit) of A's wait start, so inside the budget.
- In every late trial, A was left waiting past the budget. It got 55P03 at about 251 ms and wrote nothing.

## Reach
**Measured: how long `claim_handoff` holds the card lock.** B ran unpaused and alone on a fresh episode each time; N = 20 per run, 20/20 committed in each. The hook is driver-side; each figure starts when the card `FOR UPDATE` (H:765) returned to the driver. "Median" is the 11th of 20 sorted values.

| run | hold before the write (ms) | total hold (ms) | write sent → COMMIT sent (ms) |
|---|---|---|---|
| 2 | 0.833–1.938 (median 1.157) | 23.35–29.382 (median 25.22) | 16.483–21.8 |
| 1 | 0.807–1.446 (median 1.113) | 22.088–27.418 (median 25.07) | 15.711–19.578 |

"Hold before the write" ends when the write (H:785) is about to be sent; "total hold" ends when `claim_handoff` returned.

**What that implies (measurement plus reading).** When a claim and an `_uncertain` write are both in flight on one episode, the false reason is committed exactly when A's trigger reads its clock inside the claim's pre-write window. That window runs from the claim's card lock to its own guard's clock: about 1 ms here, plus the UPDATE's transit.
- If A reads its clock before the claim's card lock, A wins the lock and nothing goes wrong.
- If A reads it after the claim's guard clock, A's clock is later and the branch does not fire.
- The claim's write and commit (about 16–22 ms) always fit A's 250 ms here. So when the window is hit, the reason is committed; that is 40/40 when forced.

**Whether the two can meet in the product at all (reading, not measured):**
- A lawful claim needs the task owner inactive or null; otherwise it refuses `already_owned` (H:776–783).
- A fence that reaches `accept` has just passed `eh_validate_entry` → `eh_current_epoch`. That requires the task owner active (M:1357 → M:459 → M:426–427), under a SHARE lock on `spine.operators` that the fence holds until it ends (H:1236 → H:216–217).
- `_uncertain` runs only after a fence (H:1291, H:1306).
- No product code deactivates an operator. `git grep -n -i -E "UPDATE +spine\.operators"` and a `SET … active` pattern over `db packages scripts tools`, tests excluded, both exit 1.
- So via the accept path, the claim can meet `_uncertain` only if all of this happens:
  - an out-of-band deactivation of the task owner commits after a failed or ACK-lost fence;
  - a claim started after that deactivation takes the card lock;
  - both happen before `_uncertain`'s trigger clock, within about a millisecond of it.
- The lookup-only arm of the fence (H:1256–1260) does not run `eh_validate_entry`. `load_authority` (H:509–514) checks only the artifact's ratifier and owner, so a task owner disabled earlier, after a prior claim, may already be inactive there. I did not trace that arm to a full schedule.

**How often this occurs in real operation: not established.** One machine (Darwin, Docker, PG 18.6), with other agents' containers possibly running; I did not measure the load.

**The defect is in the guard, not the claim.** Any committed episode write that advances `last_observed_at` while `eh_attempt_guard` sits between its clock and its locks produces it. By reading, the claim is the only product writer that:
- holds the card lock,
- does not lock the attempt row first,
- advances `last_observed_at`,
- and leaves the phase live.

Every performer move takes `_rows`, which locks the attempt rows (H:939–941), so A would wait before its trigger. The confirmation holds the card but ends `human_confirmed`, which M:1154 excludes. Only the claim was measured.

## What a person sees
- **The episode read** (the product's `read_card_handoff`, behind the console card read, console_api.py:3555–3557; race #0, run 2):
  - phase `manual_required`, manual_reason `clock_uncertain`, recovery_pending `true`;
  - owner `dean-rivera`, `active`;
  - attempt 0 `prepared` with outbox `reconcile`.
  - The control's read says `queued`, null reason, recovery_pending `true`, owner `fictional-duty-owner`/`disabled` (B's write was not sent), outbox `reconcile`.
- **The claimant's own reply** (reading only, not logged): `claim_handoff` returns `_episode` read inside its own transaction (H:788), while A is still blocked on B's card lock. So the human who claimed is told `queued`, recovery_pending false. Milliseconds later the store says `clock_uncertain`.
- **The page.** `_PAGE_OWED` (H:904–905) is true in 20/20 race reads and false in 10/10 control reads, both taken before the first due time. The false reason therefore makes a page owed at once.
  - Pass 5 would page the on-call contact (H:1344–1347). With none configured, as on these campuses, it marks `unconfigured_contact` (H:1348–1352).
  - The page carries no reason: `page.sent` holds page_id, subject, contact, channel, ack_deadline and actor (paging.py:272–280).
  - No beat was run.
- **The ledger.** The card's staged `redirect.handoff_progress` facts are:
  - `owner_claimed` by a human, at time T_B;
  - then `outcome_observed` by the system, at T_A;
  - then `manual_required`, `reason_code: clock_uncertain`, at T_A.

  T_A is less than T_B, so the record's own timestamps run backwards against its revisions. It looks like the regression it names, but it is the guard's stale reading. The console has no sentence for this literal (web/src/console/lexicon.ts:260–272, `'event:redirect.handoff_progress': null`), so the Ledger renders it raw.
- **It is absorbing** (reading):
  - `_DUE` (H:894–901) dispatches only `queued` or `awaiting_human`;
  - `_RESTORABLE` (H:881–891) and the guard's restore arm (M:921–925) restore only `adapter_missing`/`backend_unavailable`.
  - Only a human confirmation (M:939–953) moves the episode on. The contact ladder stops.

## Options for a cure
None built or measured; maker ≠ checker. No incumbent witness bites the defect or any cure. `git grep clock_uncertain -- packages/spine/tests` returns only test_beat_watch.py:325, an unrelated `unchanged_completion_with_clock_uncertainty`. A witness written first and red on this tip is owed; the drive's race arm is its shape (40/40 red).

**(a) The guard reads its clock after its row locks: an in-place amendment of M.** 0127 has been amended in place 12 times on this branch (`git rev-list --count main..1be34465 -- M`). It is absent from the local `main` ref (`cc207fd5`); I did not fetch.
```diff
@@ M:1032 (spine.eh_attempt_guard DECLARE)
- moment timestamptz:=clock_timestamp(); new_state text; unknown_provenance text;
+ moment timestamptz; new_state text; unknown_provenance text;
@@ M:1045-1047
  PERFORM 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=e.card_id FOR UPDATE;
  PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=NEW.tenant_id AND episode_id=NEW.episode_id FOR UPDATE;
+ -- Read under the row locks: a clock read before a lock wait is older than what a
+ -- writer committed during the wait, and that is not a clock regression.
+ moment:=clock_timestamp();
  e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);initial:=e;
```
- **What reads `moment`.** Only M:1048, 1073, 1097, 1103, 1121, 1126, 1145, 1148, 1154, 1156, 1159 and 1163, all after :1046. Nothing between :1033 and :1046 reads it.
- **What changes.** The stored `last_observed_at`, `observed_at` (M:1145) and `first_deadline_missed_at` (M:1163) move later by the wait.
- **Readers of `last_observed_at`** are the "not after now" checks at M:839, M:1258, M:454, H:1075 and H:1120. They run after this commit.
- **Residual.** The outbox lock at M:1078 is taken after the new clock read. Every product locker of an outbox row takes the card first (`_rows` H:935–941; the mirrors M:1402/1481/1517 run inside card-holding transactions), so by reading there is no wait there.
- **Incumbent witnesses it would meet.** Every attempt write runs it, for example:
  - test_governed_handoff.py :1061 `test_unknown_provenance_has_no_fictitious_lookup_and_cannot_advance`;
  - :1996 `test_execution_uncertainty_uses_closed_nonnull_contract_causes`;
  - :3061, the sequential form of this race;
  - races P-W2 :2154, P-W3 :2197 and P-W4 :2243 (line numbers at `1be34465`).

  None would go red for the cure, and none would bite if it were undone.

**(b) `_uncertain` takes `_rows` first, as its siblings do** (H only):
```diff
@@ H:977
-def _uncertain(conn, tenant_id, attempt_id, cause):
+def _uncertain(conn, tenant_id, ep, attempt_id, cause):
     """TC U1 in a new top-level transaction: the possible entry owes reconciliation (reconcile, P)."""
     with conn.transaction(), conn.cursor() as cur:
         _pre(cur, tenant_id)
+        _rows(cur, tenant_id, ep)  # ROWS(ep) first, as every sibling: the guard then reads its clock after any wait
         cur.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s"
@@ H:1291
-        _uncertain(conn, t, attempt, "callback_error")
+        _uncertain(conn, t, ep, attempt, "callback_error")
@@ H:1306
-            _uncertain(conn, t, attempt, "outcome_commit_ack_uncertain")
+            _uncertain(conn, t, ep, attempt, "outcome_commit_ack_uncertain")
```
- **Callers.** Those two only (`grep -n "_uncertain("`: :977, :1291, :1306).
- **Effect.** A waits, if at all, in `_rows` before its UPDATE, so the trigger's clock is read after the claim commits.
- **It also removes a lock-order inversion** (reading, not measured). Today `_uncertain` holds the attempt row while it waits for the card, the reverse of `_rows`' order: card → heads → episode → outbox+attempts. Against a sibling this would end in 55P03, since lock_timeout 250 ms is less than deadlock_timeout 1 s.
- **Costs.** It takes the tenant's head row `FOR UPDATE` (H:936), as every sibling does. It leaves the guard's trap for any future caller that skips `_rows`.
- **P-W4's committed half** still gets `eh_attempt_immutable` (M:1040–1041), now after the locks.
- **Incumbent witnesses it would meet.** Races P-W2 (:2154, whose σ names `_uncertain(conn, t, attempt, "callback_error")`), P-W3 (:2197) and P-W4 (:2243). None races a claim.

**(c) Both (a) and (b).**

**Sibling guards** (`grep -n "clock_timestamp()" M`, each read):
- **Clock read after its locks or at use, which is fine:** :161 (column default), :441 `eh_current_epoch` (after :436–438), :556 `eh_artifact_prepare` (after :492/:495), :622 `eh_revocation_prepare` (after :598–600), :991 `eh_observation` (called under its caller's locks), :1196 and :1202 `eh_invalid_reason` (comparisons), :1362 `eh_validate_entry` (after :1358–1359, the correct shape) and :1446 `eh_page_guard` (a comparison).
- **The same clock-before-locks shape:**
  - :762 `eh_episode_guard`, INSERT branch only; its locks are at :769–772. It could stamp an early `origin_at`/`last_observed_at`. It writes no false reason by reading.
  - :1215 `eh_outbox_guard`; its locks are at :1222–1223. Its check at :1258 refuses `eh_clock_uncertain`, and the organ turns that refusal into a real absorbing `clock_uncertain`: `_isolated` H:1395–1396 → `_clock` H:1032–1042. **This is a latent sibling with the same outcome.** Every product outbox writer I traced holds the card first (H:1161/1203, H:1072/1101, and the mirrors).
  - :1319 `eh_permit_guard`; its locks come at :1330 via `eh_current_epoch` and at :1331. It could write stale `reserved_at` and `last_observed_at` (:1338–1340). Its one product caller, `_intent` H:1206, holds `_rows`.
- **(a+) optional, not measured:** the same move in the outbox guard (the clock after :1224) and the permit guard (after :1332).

**Recommendations.**
- **First: (a).** It is the root cause, one moved line in the one function every caller routes through, and it closes the measured path for any present or future caller. Consider (a+) with it for the outbox guard, whose refusal is escalated to the same absorbing reason.
- **Second: (b)**, if an in-place amendment of 0127 is not admissible now. It closes the only product path measured and touches only Python.
- (c) only if the lock-order inversion is judged worth closing in the same landing; I did not measure it.

## Could not verify
- **Any cure's effect:** none built or run.
- **Real-operation frequency:** not established. I did not drive the correlated schedule (a deactivation queued behind a fence, then the claim and `_uncertain` released together). I did not trace the lookup-only fence arm (H:1256–1260) followed by an ACK loss to a full schedule.
- **The claimant's HTTP reply during the race:** by reading H:788 only; not logged.
- **The page actually sent, and the beat's handling of the episode afterwards:** no beat was run. The page was established only by the `_PAGE_OWED` predicate, and the campuses had no on-call contact.
- **Co-writers other than the claim:** by reading only.
- **The organ's accounting of a 55P03 inside `_enter`'s handler:** by reading only. The error escapes to `_isolated` as `contention` (H:1391–1392), the `failures` entry at H:1292 is skipped, and the outbox stays `claimed` for pass 3.
- **RLS:** not exercised; the owner DSN bypasses it.
- **Environment:** Python 3.14.3 locally, not CI's 3.12. One machine; its load was not measured.
- **The local `main` ref:** may be stale; no fetch, no network used.

## Closure
- **Containers absent.** `docker ps -a --filter name=spine-intake-test-pg-4703` printed nothing. `docker inspect` exits 1 for each of my three containers: `33310137707e` (smoke), `977854b48b26` (run 1) and `5a6756ebfe91` (run 2).
- **Volumes gone by id.** `docker volume inspect` exits 1 for each:
  - `1feea43fbbdf70381d88e812001e843c2a2526d52024e3758ddc6eaa20ca130c`
  - `0e63fcf82e1cf8a334c82dcc00f6f34abc7302e4d30d49d06c487d4b068cd9fc`
  - `d8963a3abbdee88018ed3a12076d457a75dc4b22e80d8d8c7c18d80f913fca94`
  - `db_util.stop_db` runs `docker rm -f -v` in the drive's `finally`.
- **No process of mine alive.** `pgrep -fl "4703/drive.py"` exits 1; nothing listens on port 10204 (`lsof` exits 1).
- **Scratch worktree removed.** Before removal it showed `git status --porcelain` empty and `git diff --stat HEAD` empty at `1be34465`. `git worktree remove --force` exited 0, and `worktree list` no longer shows it.
- **Nothing else touched.** Nothing was written into any tree, under `exchange/` or into W2. No other agent's container was touched. What remains under `S/4703/` is only `drive.py`, `run1.log`, `run1.out`, `run2.log`, `run2.out` and `smoke.out`.
