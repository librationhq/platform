*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file (green/, red/, sigma/, drive/, the runners) are the door's own.*

*The harness refused the report file: its standing instruction to sub-agents is "Do NOT Write report/summary/findings/analysis .md files". I did not route around that, so this message is the whole report. The intended path was `…/scratchpad/4678/REPORT.md`, and it was not written.*

# DOOR 4678 — ordinary door on maker 4677's unit C-P (the Cut C performer)

Door 4678, Claude Opus 5.5. My definition pins xhigh effort and the founder asked for high; I ran as defined. Written 2026-09-29, 22:26–23:11 IST (read from `date`).

- **Unit:** WT = `~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677`, branch `claude/gh-cut-c-performer-4677`.
- **What I wrote:** nothing in any worktree. My files are only under `…/scratchpad/4678/`:
  - `green/`, `red/`, `sigma/`, `drive/`;
  - `run_green.sh`, `chain_after_green.sh`;
  - `volumes_before.txt` and `volumes_after.txt`;
  - `design_old.md`, `design_new.md` and `design_diff.py`.
- **Scratch worktree:** `…/4678/wt` was created with `git worktree add --detach` and removed afterwards.

## Basis
- **The tip.** First command, `git -C "<WT>" rev-parse HEAD`, printed `419912b4d656bd05387c81cd1ee55fede789f59e` (exit 0). `status --porcelain` printed nothing (exit 0).
  - At the end, HEAD is the same and `status --porcelain | wc -l` is `0`.
- **The four commits.** `git log --format='%H %P %ci %s' 9887e5b5..HEAD` shows four linear commits:
  - `56e24dfe` at 19:43:48 +0530;
  - `95cbe78f` at 19:44:02;
  - `56bd1484` at 19:44:12;
  - `419912b4` at 19:44:26.
  - No commit post-dates the maker's interruption (about 19:50). Nothing from the void `final/` run is used here.
- **What I read first:** the brief whole; the maker's REPORT and brief; plan v2 whole; contract §4–§7 and its appendices; TC's U/S rows; PR-117, PR-119, PR-121, PR-123 and PR-124; door 4659's REPORT-v2; door 4672's report and re-check; THE_HANDOFF §3.17–§3.18, §8 and §8.8; TESTING_DOCTRINE.
- **Code read:** the new code in `handoff.py` (:784–1362), `paging.py` (:340–428), the diff of `worker.py`, and in 0127: `eh_episode_guard`, `eh_invalid_reason`, `eh_outbox_guard`, `eh_permit_guard`, `eh_validate_entry`, `eh_page_guard` and `eh_predecessor(_stage)`.

## 1. The maker's disclosures, re-derived
- **RED at the base, re-run by me.** Scratch worktree at `9887e5b5`; C-W methods and the Walking test only (`-k test_C_W -k test_cut_b_ready_folded_authority`), worker 4678.
  - Handoff module: `Ran 10 tests in 127.460s` / `FAILED (failures=15)`.
    - Walking fails at H:769: `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`.
    - C-W24 fails at H:3575: `[] != [('observed', 'refused')]`.
    - C-W2 fails at H:3438 (`0 != 1`), C-W3 at H:3503 (`[] != [('<card>',)]`) and C-W4 at H:3545 (`None != 'waiting_proof'`).
    - C-W13 fails at H:3652 in all six subtests, with the two exact expected strings.
    - C-W28 fails at H:3689 (`{'armed': 0, …} != {'unconfigured': …}`), C-W30 at H:3721 (`0 != 1`), C-W15 at H:3783 (`0 != 1`) and C-W29 at H:3879 (`[] != [None]`).
  - Races module: `Ran 21 tests in 109.639s` / `FAILED (failures=20)`. Each failure is at the line and message the maker lists; C-W16a's is R:976 `[] != [('reconcile', 1)]`.
  - C-W23c was `ok` on the base, as disclosed. There were no ERRORs.
  - These agree with the maker's §1 failure for failure.
- **Every witness it says it turned is `ok` at the tip** (item 4 below). There is no witness the maker could not turn, and none it called wrong.
- **Journey 1's path:** SR-2's prediction was not taken; PR-121 (i)'s second path was (item 4).
- **The decisions as built**, one line each:
  - Decision A3: handoff.py:847 `_EXPIRED`, :855 `_RECONCILE` (store match at :861) and :865 `_RESTORABLE` (store match or no attempt, :874). Three SELECTs in that order, each `LIMIT n` (:1352–1358), fresh-first inside each ORDER BY.
  - Decision A4: :1293 re-raises `not_fictional` or a closed connection. Other refusals go to `failures` (:1305). The four contention codes are counted (:792, :1296).
  - Decision A5: :1251–1269 (:1262 is the `outcome_commit_ack_uncertain` write; :1264 the `eh_attempt_immutable` test). `callback_error` is at :1245–1249.
  - Decision A6: :814–817, with both predicates literal. The reason is read by `SELECT spine.eh_invalid_reason(h)` under ROWS at :963–965.
  - Decision A7: paging.py:367–373.
  - Decision A9: the `_drift` docstring at :977–985 and the classification at :1302.
  - PR-121: (ii) the status is passed through at :1240–1243; (iii) the label is stated at :983–985.
  - PR-123: `_clock` at :990–1000. The regression checks are at :1042–1043 and :1089–1090, and the dispatch is at :1289–1290 and :1300–1301.
  - PR-124: nominations are plain SELECTs at :1308–1312. Advance then B happens at :1272–1279.
- **"What I did not do" and "could not verify":** re-read, and restated where they bear on my items below.

## 2. Shape
- **Numstat.** `git diff --numstat 9887e5b5 HEAD` (exit 0) names exactly six paths:
  ```
  15	12	ARCHITECTURE_MAP.md
  1	1	design/console/DESIGN.md
  91	0	packages/spine/paging.py
  1	1	packages/spine/tests/test_living_loop.py
  592	2	packages/spine/triage/handoff.py
  19	2	packages/spine/worker.py
  ```
- **`handoff.py` removed lines.** `git diff … -- packages/spine/triage/handoff.py | grep -c '^-[^-]'` → `2`. Both are module-docstring lines:
  - `proof; they are not cryptographic HTTP-session provenance. No provider,`
  - `discover/sweep, retry, clock firing or dispatch is implemented in this cut.`
  - They are re-added inside `~~…~~` with a dated "RETIRED by Cut C (PR-117)" note. No code line was removed, so this is judged harmless.
- **Byte identity.** Each `git diff --quiet 9887e5b5 HEAD -- <p>` returned `exit=0` for:
  - `db/migrations`, `handoff_fake.py`, `release.py`, `console_api.py`, `statespec/model.py`, `store/fold.py`;
  - both governed test modules, `test_migrations.py`, `test_tenant_coherence.py`;
  - `verifier/EXPORT_FORMAT.md`, `db/apply_harness.py`, `test_journey_1_member_reports.py`.
  - The sealed set from `tools/session.py` SEALED, plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md` and `CLAUDE.md`, in one command: `exit=0`.
  - `git diff --name-only 9887e5b5 HEAD -- exchange/ | wc -l` → `0`.
- **Map.** `python3 -B tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0). The map hunk is the regeneration's output:
  - `97 modules · 474 public symbols` → `476`;
  - two symbol lines (`def page_emergency_handoffs`, `def sweep`);
  - `10 organs` → `11 organs`, with row 1 `emergency_handoff | sweep | — | —`;
  - the other rows renumbered, and the dispatch seam column `adapter` → `sms_adapter`.
- **Living-loop hunk** (`@@ -1284,7 +1284,7 @@`):
  ```
  -            ["understanding", "lifecycle", "dispatch", "last_inch", "chain",
  +            ["emergency_handoff", "understanding", "lifecycle", "dispatch", "last_inch", "chain",
  ```
- **DESIGN.md.** `git diff -U0 … -- design/console/DESIGN.md | grep '^@@'` → `@@ -930 +930 @@`: one line, row A35. My word diff shows only:
  - the heading gains "0120's three page words (`page.sent`, `page.acknowledged`, `page.stale_escalated`), 0122's two assignment words (`assign.reassigned`, `assign.acknowledged_on_behalf`)";
  - `31` → `30`, and "0127's three" → "two";
  - the clause "and `redirect.handoff_progress`, staged CARD-SCOPED … — and no organ code creates an episode yet" is deleted;
  - `TWO` → `THREE`, with `redirect.handoff_progress` added to that list;
  - `81` → `80`.
  - The backticked `event:` tokens (regex `` `event:[a-z0-9_.]+` ``): 85 occurrences, 83 distinct, identical in order before and after (`True`).
  - The migrations' `event_literals` INSERTs confirm 0120 = `page.acknowledged`, `page.sent`, `page.stale_escalated` and 0122 = `assign.acknowledged_on_behalf`, `assign.reassigned`.

## 3. The performer against the contract and the decisions
- **(a) Entry.** :1336–1337 checks `conn.isolation_level not in (None, READ_COMMITTED)`, then `_connection(conn)` runs at :1338. The messages are exactly `"This act requires READ COMMITTED."` and (in `_connection`, :193) `"This act requires an idle autocommit connection."`. C-W13 is green (item 4).
- **(b) Transactions.** All nine internal transactions are `with conn.transaction(), conn.cursor()` (:937, 947, 960, 994, 1005, 1028, 1073, 1117, 1192). Each is entered only after the previous block has exited: `_uncertain` runs in the `except` outside the fence block. There is no SAVEPOINT. `grep -n 'psycopg.connect\|Connection.connect\|\.connect(' handoff.py` printed nothing (exit 1).
- **(c) Passes.**
  - Pass 3 is three arms in the decided order with the store match (Decision A3, above).
  - The one manual arm is keyed on `eh_invalid_reason`, with the reason read under ROWS in the same transaction (:963–973; :1121 and :1136–1138 in B).
  - `grep -n "'artifact_missing'\|'artifact_revoked'\|'release_changed'"` (and the double-quoted forms) over `handoff.py` printed nothing (exit 1).
  - `_manual`'s only literal reasons are the performer-owned `clock_uncertain` (:1000), `ladder_exhausted` (:1148) and `adapter_missing` (:1151). Each is admitted only by its own guard branch (0127:904–913), and any other reason must equal `eh_invalid_reason` (0127:914).
  - Every nomination is a plain SELECT outside a transaction (`_nominate` :1308–1312; paging :358–374).
- **(d) B.**
  - The ACK is the normal return of the block (:1179–1180), and `body_done` is set at :1167.
  - U8 (:1168–1178): no call and no lookup; `log.warning` prints the attempt id and generation; `OperationalError` is re-raised with the id when `conn.closed`.
- **(e) C.1 and C.2.**
  - `load_authority` is resolved as the module global at :1189, in its own transaction. The fence then does, in order:
    - PRE and ROWS (:1193–1194), then the re-read (:1195–1204);
    - the capability check (:1207–1212);
    - `fake.lookup` (:1213) before `eh_validate_entry` (:1221–1223), which is the last SQL before `fake.accept` (:1228);
    - the outcome UPDATE in the same block (:1236–1243), with `over_budget` counted at :1233.
  - `callback_error` is handled at :1229–1230 and :1245–1250.
  - Decision A5 is handled at :1251–1267.
  - Driven: D1, D4 and D9 (below).
- **(f) D.**
  - It looks up first and never accepts (:1052).
  - The settle target comes from `eh_invalid_reason` (:1057–1060).
  - On a store mismatch or no fake it makes no lookup and no append; only the U1 mark on an expired claim is written (:1044–1051).
- **(g) Decision A4.** `not_fictional` escapes at :1293. Everything else goes to `failures` or is counted as contention (:1296–1305).
- **(h) PR-123.**
  - A refusal named `eh_clock_uncertain` goes to `_clock` first (:1300–1301).
  - D and S2 return `regressed` before any lookup (:1042, :1089), and `_isolated` then runs `_clock` (:1289–1290).
  - No `not_seen` is appended under a regression. This is established by reading only, because a regression cannot be constructed.
- **(i) The worker organ.**
  - The diff shows `handoff_fake = adapter if type(adapter) is GovernedHandoffFake else None` and `sms_adapter = …` at worker.py:1655–1656.
  - One bare `organ("emergency_handoff", lambda: sweep(…))` with no seam sits at :1695–1697, immediately before `organ("understanding", …)`.
  - `sms_adapter` is used at :1712 and :1714. `awk` over `beat` shows no other `adapter` use, and the chain organ is unchanged.
- **(j) `page_emergency_handoffs`.**
  - `assert_session_tenant` comes first (:359), then `_ack_minutes` (:360).
  - `_page` and `sweep_pages` are unchanged: the paging diff is additions only, after :335.
  - The owed predicate is at :367–373 (Decision A7's reading).
  - `unconfigured_contact` is written only from `not_due` (:386–396). `extra={}` is at :384.
  - The stale arm is restricted to `subject_kind = 'emergency_handoff'` (:402).
- **(k) Logs.** `grep -n 'log\.' handoff.py` finds only :1174 and :1266. Both carry record ids only. D4's captured line is `WARNING:packages.spine.triage.handoff:emergency_handoff: outcome ACK uncertain; attempt 53869806-cfb6-4c24-bf7f-bab67e6627cc already observed`.

## 3b. The root's five points
- **(i) Pass 5 is not isolated.** Established by my drive D7: `_page` was patched to raise, and a beat was run with no seam.
  - The result was `errors {"emergency_handoff": "RuntimeError: fictional page transaction fault"}`, `organ_present false`.
  - Meanwhile the episode's U0 manualization had committed: operations `["discovered","manual_required"]`, phase `manual_required/adapter_missing`. So passes 1–4's work is committed but uncounted.
  - The failure is visible, never silent. No witness requires isolation: C-W15 does not, and plan §3.1's "Pass 5 is independent of every other pass" describes its selection predicate.
  - worker.py's own convention (`_Partial`, :1643–1644 and :1671–1673) keeps a report beside its error. **Advisory A1.**
- **(ii) The return shape.**
  - `grep -n -E "\['(exhausted|settled|cancelled|prepared)'\]|get\('(…)'"` over both modules found one hit, R:1536. That is an outbox-state list, not an organ key.
  - `_log_beat` (worker.py:2216–2227) reads no key.
  - The shape is disclosed in the maker's §9. **Advisory A2.**
- **(iii) `recovered` and the missing close.**
  - `recovered` counts every appended lookup, `unavailable` and `conflict` included (:1065).
  - A known outcome with P false writes no close, and the guards need none: `eh_episode_guard`'s recovery branch runs only when P goes true→false (0127:866–874). C-W8 (a claimed row with P false and a known `accepted`) is green.
  - The P-true close (S5a) was driven in D9 and behaves.
- **(iv) The batch limit.** Confirmed: `_start` (handoff.py:219–225) refuses `configuration_missing` unless the row `== SETTINGS`. A differing row lets no transaction commit; nominations would still use 20.
- **(v) Imports.** `paging.py` imports only `json`, `datetime`, `reasons` and `tenancy` (`grep -n import`). `env -C "<WT>" python3 -B -c "import packages.spine.worker …"` printed `import ok True True`, and importing `paging` alone does not load `triage.handoff` (`False`).

## 4. GREEN, re-run by me
Worker 4678, sequential, one container, from WT's root: `SPINE_TEST_WORKER=4678 python3 -B -m unittest -v packages.spine.tests.<m>`. The beat-caller list from `git grep -l -E '(^|[^a-z_])beat\(|run_forever\(' -- 'packages/spine/tests/*.py'` has 16 modules, all run here: archmap, confession, the two governed modules, journeys 1–5, living_loop, paging, process_export, terminal_organ, triage_exits, walked_reach and worker_seams.
```
test_governed_handoff rc=0 wall=630s | Ran 91 tests in 628.985s | OK
test_governed_handoff_races rc=0 wall=237s | Ran 32 tests in 236.601s | OK
test_living_loop rc=0 wall=35s | Ran 20 tests in 33.917s | OK
test_journey_1_member_reports rc=0 wall=20s | Ran 1 test in 19.610s | OK
test_archmap rc=0 wall=5s | Ran 13 tests in 4.959s | OK
test_confession rc=0 wall=23s | Ran 53 tests in 22.220s | OK
test_journey_2_operator_accepts rc=0 wall=20s | Ran 1 test in 19.146s | OK
test_journey_3_recipient_guided rc=0 wall=28s | Ran 1 test in 27.940s | OK
test_journey_4_maintainer_recovers rc=0 wall=26s | Ran 1 test in 25.567s | OK
test_journey_5_verifier_establishes rc=0 wall=19s | Ran 1 test in 18.686s | OK
test_paging rc=0 wall=17s | Ran 12 tests in 15.834s | OK
test_process_export rc=0 wall=18s | Ran 1 test in 18.293s | OK
test_terminal_organ rc=0 wall=24s | Ran 28 tests in 22.944s | OK
test_triage_exits rc=0 wall=16s | Ran 36 tests in 16.151s | OK
test_walked_reach rc=0 wall=19s | Ran 7 tests in 18.279s | OK
test_worker_seams rc=0 wall=105s | Ran 19 tests in 104.495s | OK
test_migrations rc=0 wall=1s | Ran 10 tests in 0.406s | OK
test_tenancy_guard rc=0 wall=16s | Ran 11 tests in 16.579s | OK
test_suite_integrity rc=0 wall=35s | Ran 6 tests in 34.015s | OK
test_access_matrix rc=0 wall=16s | Ran 6 tests in 15.780s | OK
test_assignment_words rc=0 wall=15s | Ran 5 tests in 15.695s | OK
test_console_lexicon rc=0 wall=1s | Ran 17 tests in 0.375s | OK
test_console_design rc=0 wall=0s | Ran 20 tests in 0.140s | OK
test_human_act_actor rc=0 wall=17s | Ran 10 tests in 16.511s | OK
test_notice_templates rc=0 wall=96s | Ran 47 tests in 95.416s | OK
```
- **Handoff module counts:** 91 `ok`, 0 `FAIL`/`ERROR`.
  - The Walking test (log l.88–89) reads `test_cut_b_ready_folded_authority_requires_first_fake_receipt (…GovernedHandoffCutBWalking…) ... CUT_B_BEFORE_TARGET_ASSERTION {… "receipt_count": 1, … "accepted_calls": 1 …}`, then `ok`.
  - Each of `test_C_W24`, `test_C_W2`, `test_C_W3`, `test_C_W4`, `test_C_W13`, `test_C_W28`, `test_C_W30`, `test_C_W15` and `test_C_W29` ends `... ok`.
- **Races module counts:** 32 `ok`, 0 `FAIL`/`ERROR`. Each of these is `ok`:
  - C-W16a, C-W16b, C-W16c, C-W27;
  - C-W21a, C-W21b, C-W21c;
  - C-W10, C-W11, C-W17;
  - C-W23a, C-W23b, C-W23c;
  - C-W14, C-W18, C-W6, C-W7, C-W8, C-W9;
  - C-W19, C-W20.
- **Journey 1** is green and unchanged (`git diff --quiet 9887e5b5 HEAD -- …test_journey_1_member_reports.py` → exit 0). My own observer (`drive/j1_watch_4678.py`, journey 1 unchanged, `Ran 1 test in 20.303s` / `OK`) shows:
  - BEAT 4: `discovered: 1`, progress `('discovered', None, 'waiting_proof', None)`, episode `('waiting_proof', None, 'not_due', 'callback_stage')`, sealed 1, quarantined 0.
  - BEAT 5: `('human_confirmed','waiting_proof','human_confirmed',None)`, sealed 2.
  - It was never manualized and `page_status` stayed `not_due`. **That is PR-121 (i)'s second path, not SR-2's**, as the maker says.
- WT is clean after all runs: `status --porcelain | wc -l` → `0`.

## 5. σ, applied by me
- **Method.** Each σ is a one-hunk exact replacement in the scratch worktree (`sigma/apply.py`; each `diff -U0 | grep -c '^@@'` → 1; diffs in `sigma/sigma_*.diff`). The witness runs, then journey 1 and `test_living_loop` (E\*), then `git checkout` of the file; `git diff --quiet` → `exit=0` after every σ.
- **(i) C-W16a** — settle `("pending", t, attempt)` regardless of `eh_invalid_reason`.
  - RED at R:986 in all four subtests: `AssertionError: Tuples differ: ([('reconcile', 1)], [{'episode_id': '4528d14[55 chars]n'}]) != ([('cancelled', 1)], [])`, with error class `CheckViolation`. `Ran 1 test in 30.057s` / `FAILED (failures=4)`.
  - E\*: journey 1 `Ran 1 test in 20.081s OK`; living loop `Ran 20 tests in 34.170s OK`.
- **(ii) C-W11** — trust the nomination: `_intent`'s re-read reduced to `WHERE h.tenant_id=%s AND h.episode_id=%s`.
  - RED at R:835 for the loser: `AssertionError: Tuples differ: ([{'episode_id': '3d0c9ea0-edd4-4580-a247-d[61 chars]: 0}) != ([], {'drift': 0, 'cap': 0})` (`CheckViolation`). `Ran 1 test in 17.194s` / `FAILED (failures=1)`.
  - E\*: journey 1 20.925 s OK; living loop 34.552 s OK.
- **(iii) C-W29** — drop pass 4's `" AND h.phase IN ('queued','awaiting_human')"`.
  - RED at H:3879: `AssertionError: Lists differ: [] != ['202d144a-e160-428b-a57b-a58f13a50842']`. `Ran 1 test in 79.113s` / `FAILED (failures=1)`.
  - E\*: journey 1 20.308 s OK; living loop 33.987 s OK.
- **(iv) C-W8** — D calls `fake.accept` (same bytes, a syntactically valid entry) instead of `lookup`.
  - RED at R:597 in all three campuses: `AssertionError: {'accepted': 1, 'replay': 1} != {'accepted': 1}`. `Ran 1 test in 29.563s` / `FAILED (failures=3)`.
  - E\*: journey 1 20.116 s OK; living loop 34.358 s OK.
- **(v) C-W13** — drop the two-line `isolation_level` check.
  - RED at H:3652 for `psycopg_repeatable_read` and `psycopg_serializable`: `AssertionError: None != 'HandoffRefused: This act requires READ COMMITTED.'`. `Ran 1 test in 17.047s` / `FAILED (failures=2)`.
  - E\*: journey 1 20.049 s OK; living loop 34.265 s OK.
- **Result.** Every named σ reddens its witness, and neither E\* module reddens on any of them. So each witness is the only refuser of its σ among journey 1 and the living loop: KEEP by the doctrine's table. The full E\* set of 200 was not run.

## 6. The acceptance methods and the runtime
- I ran no `acceptance_` method.
- **Local wall times:** the governed module took 630 s (`Ran 91 tests in 628.985s`) and the races module 237 s (`Ran 32 tests in 236.601s`).
- **Shards.** `statespec_shards.partition(discover(), 6)` at WT puts `test_governed_handoff_races` in shard 1 (26 modules) and `test_governed_handoff` in shard 6 (25 modules), out of 153 modules.
- **The recorded baseline.** C's PRESUMED_RULINGS.md:1369 (PR-120) gives d5ddb3f4's "per-shard: 602.1/756.4/699.9/576.2/612.6/913.7 s". Read as shards 1–6 in order (the record does not label them), shard 6 was 913.7 s and shard 1 was 602.1 s before C-W and C-P.
- **Arithmetic, not a measurement.**
  - Shard 6: 913.7 + (628.985 − 444.039, the maker's base run of the same module with C-W red) ≈ 1,099 s, plus C-W's own additions over d5ddb3f4 (door 4672's ~125 s) and 4664's methods. That is roughly 1,220–1,300 s.
  - Shard 1: 602.1 + at most 236.6 ≈ 839 s.
  - Both sit under the ~1,500 s line and the sealed 1,800 s cap. **No automatic witness needs to move on this arithmetic.** Local times are not CI times.

## 7. The living-loop element (E-1)
- It is exactly one element, first in the list, in its own commit (`419912b4`, numstat `1 1 packages/spine/tests/test_living_loop.py`).
- The subject names the five conditions. The body says the register entry, both doors and the digest line are the hand's, and gives the revert.
- The maker wrote nothing into `exchange/` (`git diff --name-only 9887e5b5 HEAD -- exchange/ | wc -l` → `0`).

## 8. DESIGN.md A35
- Only row A35 moved, as item 2 shows (one `@@` line): 31→30, TWO→THREE, 81→80, the clause removed, the heading repaired. The `event:` list is byte-identical in order.
- `test_console_lexicon`: `Ran 17 tests in 0.375s` / `OK`.

## 9. The commits
- **`git log --format='%H %s' 9887e5b5..HEAD`:**
  - `419912b4d656…` — `test: the living loop's stopped-before list names the emergency_handoff organ (E-1; PR-115's conditions: register entry, ordinary door, bypass door, revert, digest)`
  - `56bd148474e0…` — `chore: ARCHITECTURE_MAP.md regenerated for the emergency_handoff organ`
  - `95cbe78f34bb…` — `feat: the governed handoff performer — the worker organ, first and ungated, and §11-A35's bucket that it moves`
  - `56e24dfe8e31…` — `feat: the governed handoff performer — discovery, the non-dispatch transitions, intent, the fence and recovery (A, A′, B, C, D)`
- **Trailers.** `git log -1 --format=%B <c> | git interpret-trailers --parse` prints four lines for each commit: the brief's `Landing-Basis: founder 2026-09-29 · PR117/PR119/PR121/PR123/PR124 Cut C performer under live continuation`, `Claude-Session: 1aea38f1-…` and `Co-Authored-By: Claude Fable 5.1 …`, plus a disclosed fourth, `Co-Authored-By: Claude Opus 5.5 …`.
- **Manifests.** Each `Work manifest:` block equals `git show --numstat --format=''` for its commit:
  - `91 0 paging.py` and `592 2 handoff.py`;
  - `1 1 DESIGN.md` and `19 2 worker.py`;
  - `15 12 ARCHITECTURE_MAP.md`;
  - `1 1 test_living_loop.py`.

## 10. Bypass question, by reading and by drive
Does the performer ever:
- **write a manual reason it computed itself?** No. Only the three performer-owned reasons, each held by its own guard branch; invalid-authority reasons come from `eh_invalid_reason` under ROWS (item 3c).
- **accept without a same-ID lookup?** No. The only `fake.accept` is :1228, after `fake.lookup` at :1213 in the same fence transaction with the same attempt and hash. D2 shows zero lookups and zero accepts when the fence refuses first.
- **retry an accept?** No. No loop surrounds :1228; `callback_error` and Decision A5 write `_uncertain` only. D4 shows accept count 1 across two beats; D1 and D9 show no `replay`.
- **open a second connection?** No; the grep printed nothing.
- **read the fake's SQLite file?** No. There is no `sqlite` in `handoff.py` (`awk 'NR>=784' | grep -i sqlite` → nothing).
- **disable or bypass a guard?** No. No `DISABLE TRIGGER`, `session_replication_role` or `SET ROLE` in the new code (grep → nothing).
- **use `now` for a decision?** No. `sweep` takes no `now`; decisions compare `clock_timestamp()`. `time.monotonic()` is only the `over_budget` observation (:1226–1233), and C-W30 is green.
- **touch the fold?** No. No `fold_staging` or fold call.

## 11. Resource closure (23:10 IST)
- `docker ps -a --filter name=spine-intake-test-pg-4678` printed nothing.
- `docker volume ls -q` is identical to my before-listing (`diff` exit 0): `7e6cf19d 9cd26430 892c55f8 b68ff35d d8b0b02e d79c49f5`. None is mine.
- The process grep for my runners, drives and `SPINE_TEST_WORKER=4678` found nothing (exit 1).
- The scratch worktree was clean (`status --porcelain | wc -l` → 0 at `419912b4`), then `git worktree remove` exited 0 and the path is gone.
- Door 4679's container and files were not touched.

## The maker's own disclosures
- **The interruption:** confirmed. All four commits predate it (Basis), and `final/` was not used.
- **Seven unwitnessed paths.** I drove them on my container from `drive/drive_4678.py`, with no clock override and no worktree edit: `Ran 8 tests in 117.604s` / `FAILED (failures=1)`.
  - **S1 origin correction (D5): behaves.**
    - The construction is B's Origin test: B's typed discovery as the fixture act, the stage committed in an earlier transaction.
    - Beat 1 gives `origin_corrected: 1`. `origin_at` moves 17:39:00.102628 → 17:39:00.100983 (= `early`), basis `callback_stage`, `first_due_at` = early+60 s. Beat 2 adds nothing and `failures` is `[]`.
    - Through pass 1 alone this is not reachable by my reading, because the overlay and the stage commit together.
  - **`callback_error` (D1, and D9 after a real accept): behaves.**
    - D1 beat 1: `accept_calls 1`, `failures [{'episode_id': …, 'error': 'RuntimeError'}]`, attempt `prepared/callback_error/reconcile`, P true, zero receipts.
    - D1 after the lease: `recovery_completed` → `lease_reclaimed` → one receipt at generation 2, calls `{"accepted": 1}`.
    - D9: the known `accepted` is found by lookup and `recovery_completed` is written in the same beat (S5a), with P false, one governed contact and no `replay`.
  - **Decision A5, live connection, fence committed (D4): behaves.** A test-side `psycopg.Connection` subclass forwards the fence's COMMIT and then raises. Result: one log line, `closed false`, one receipt, accept 1, `failures []`, and nothing more on a second beat. The not-committed half is not constructible (Could not verify).
  - **Clock regression:** not drivable, because it needs a clock override. Plan R16 states that reason.
  - **Capability-mismatch `store_refused` (D2): behaves.**
    - It is driven with a test-side `load_authority` returning `dataclasses.replace(…, contacts=…)`.
    - Result: lookup 0, accept 0, `failures [{…, 'error': 'HandoffRefused'}]`, claimed at g=1; after the lease, one receipt at g=2.
    - It is unreachable in production by reading, because the request snapshot is guard-derived from the same immutable artifact.
  - **`first_due_at_db` null:** unreachable by reading.
    - `first_due_at` is null only for `discovery_only` (0127:776–778). `eligible` and `awaiting_fold` always carry `origin_at` (0127:345–346, :366).
    - So every `queued` episode has a `first_due_at`. Not driven.
  - **Restoration for a known-refused latest attempt (D3): MISBEHAVES → B1.**
  - Also driven: **no-attempt restoration (D8)** behaves. Beat 1 has no seam and gives `adapter_missing`; beat 2 has the seam and gives `seam_restored` → dispatch → `{"accepted": 1}`.
- **Four deviations**, none changing behaviour:
  - the count-key subset is telemetry (3b(ii));
  - `_uncertain` inside PRE(t) adds only lock prelude, and D1, D4 and D9 show both writes work;
  - discovery failures keyed `card_id` is telemetry;
  - the advance inside pass 4's handler still starts the next contact in the same beat (C-W2 and C-W24 green).
- **Journey 1:** confirmed as the maker reports (item 4).

## BLOCKING

**B1. S2 restoration leaves an emergency handoff ladder silently parked in `awaiting_human` after a known-refused contact.** This is an unwitnessed path that misbehaves when driven.
- **The drive** (`drive_4678.py::test_D3`, two-contact artifact, the fake refuses contact 0):
  - Beat 1 gives attempt `[0,'observed','refused',…]` and `awaiting_human`.
  - After `entry_at` + 60 s, a beat with no seam gives `advanced: 1` then `manual: {adapter_missing: 1}`, at `contact_index 1` with no attempt at index 1.
  - The seam returns: `restored: 1`, and the episode is `phase 'awaiting_human', contact_index 1, manual_reason None`.
  - Three further beats move nothing. Each organ reports only `{held:{drift:0,cap:0}, pages:{…0}}`, with no failure and no hold.
  - Operations end at `…'contact_advanced','manual_required','seam_restored'`. The store holds `{'refused': 1}`, so contact 1 is never contacted.
  - The episode never reaches `ladder_exhausted` or manual, and no further page is owed (`page_id` rule; one page per subject).
  - The drive asserts the contract's continuation and fails: `AssertionError: {'refused': 1} != {'refused': 1, 'accepted': 1}`.
- **The cause in the performer.** `_restore` selects the episode's latest attempt by `ORDER BY x.contact_index DESC LIMIT 1` (handoff.py:1078–1080). `_RESTORABLE` does the same (:866–869). It writes `awaiting_human` when that attempt is `observed/refused` (:1093–1096), but the attempt is not at `h.contact_index`. Pass 4's `_intent` then joins the attempt at `h.contact_index` and returns `None` whenever it is not `observed` (:1140–1142), so neither the advance nor `ladder_exhausted` is ever tried.
- **What the specification says.** TC S2 ("restored_phase is queued for no/current unentered intent, or awaiting_human for a known refused **current** intent") and plan v2 §4's S2 row (C-PLAN-v2:447, "or `'awaiting_human'` for a known-refused current attempt"). Contract §4 bounds the ladder: "The last known outcome plus its no-human-ack deadline produces manual ladder_exhausted".
- **The guard shares the defect.** 0127's `seam_restored` branch also reads the latest attempt and admits `awaiting_human` there (0127:926–932). It is byte-identical and outside this unit, but it is why the write commits instead of failing closed.
- **Reachability.** Any beat run without the fake while a refused contact's next contact comes due, followed by the seam's return. That is exactly the case S2 restoration exists for.
- **The cure is the orchestrator's to dispatch.** Options:
  - (a) in the performer, restore only when the latest attempt is the current one, and otherwise leave the episode honestly `adapter_missing` (visible, paged), a fail-closed path that needs no guard change;
  - (b) a reviewed 0127 amendment making `seam_restored` read the current attempt and admit `queued`/`no_intent`.
  - Either way a red-first witness is owed; D3's construction is its model.

## Advisory
- **A1. Pass 5 is not isolated from the organ** (root 3b(i); drive D7).
  - A page-pass exception drops the whole organ value, while passes 1–4 have already committed. D7 shows `errors {"emergency_handoff": "RuntimeError: …"}`, no organ value, and a U0 manualization committed but uncounted.
  - It is visible, not silent, and no witness or contract sentence requires isolation.
  - worker.py's `_Partial` convention (:1643–1644, :1671–1673) is the incumbent way to keep "both are true".
- **A2. The organ's counts differ from plan §1 and in places overstate** (root 3b(ii)/(iii)).
  - `prepared`, `settled`, `cancelled` and `exhausted` are absent (disclosed); `origin_corrected` is added.
  - `recovered` counts `unavailable` and `conflict` lookups (:1065).
  - Decision A5's committed case counts `entered` but not `accepted` (D4 organ `{'entered': 1}` beside a recorded accepted receipt).
  - A known outcome found at the fence counts `accepted` though no accept ran.
  - It is telemetry only: no witness and not `_log_beat` reads a key.
- **A3. The Decision A5 and U8 branches do not check that the connection is IDLE before their "new top-level transaction"** (:1176–1178, :1254–1262).
  - psycopg 3.3.4 makes a transaction outer only when `pgconn.transaction_status == IDLE` (`transaction.py::_push_savepoint`).
  - So a no-sqlstate error that left the connection open and INTRANS would turn `_uncertain` and every later move of the beat into SAVEPOINTs inside the uncommitted fence.
  - I could not construct such a state with real psycopg: a lost ACK closes the connection. Plan §3.4's certain-rollback condition names IDLE; checking `conn.info.transaction_status` there would close it.
- **A4. Witnesses are owed for the paths that behaved when driven.** Each of these has no committed witness:
  - S1 through the beat (D5);
  - `callback_error`, before and after a real accept (D1, D9);
  - S5a's close with P true (D9);
  - Decision A5's committed live case (D4);
  - the capability-mismatch refusal (D2);
  - no-attempt restoration (D8).
  - Only R16 has a reason stated in the plan (§5, §8.4). The constructions exist in `…/4678/drive/drive_4678.py`, as scratch, never committed.
- **A5. A persistent refusal after B re-claims every lease period and spends a counted, never-refunded permit each time.**
  - These are the fence's `store_refused`, the `first_due_at_db` refusal, and a `store_refused` from C.1, which is not in `_MOVED`. D2 shows the cycle: generation 1 then 2, two permits.
  - Every such case is unreachable by my reading, since each needs a corrupted immutable row. If one ever arose it could consume the tenant's 10-per-70-s cap.
- **A6. The E\* column is measured against journey 1 and the living loop only** (item 5): every σ left both green. Doctrine §3 step 4 asks for all 200 E\* tests; the rest were not run.
- **A7. Records.**
  - The "no organ code creates an episode yet" clause in A35 was deleted, not struck through. Both briefs say "strike"; the row's own precedent is plain replacement.
  - `56e24dfe`'s subject names A, A′, B, C and D but the commit also carries `paging.py`'s pass 5 (its body says so).
  - Each commit carries a fourth trailer, `Co-Authored-By: Claude Opus 5.5` (disclosed; lawful by door 4672's reading of `check_landing.py`, which I did not run).
  - My `event:` token count (85 occurrences, 83 distinct) differs from the maker's "91 distinct" because the regexes differ. Order identity holds either way.

## Could not verify
- **Clock regression and PR-123:** built by reading only. Driving it needs a database clock override, which is forbidden.
- **Decision A5's "fence did not commit" half:** not driven. It would need a COMMIT left unsent on a connection that stays open, a protocol state I would have to invent.
- **`first_due_at_db` null:** unreachable by reading; not driven.
- **The `acceptance_` methods** (C-W15c, C-W22, and the 30-minute page acceptance PR-110 owes because `paging.py` changed): not run, as the brief orders.
- **CI shard times:** item 6 is arithmetic on local times and PR-120's unlabelled per-shard list. The ordering of that list as shards 1–6 is my reading.
- **The full E\* set of 200:** not run under any σ; only journey 1 and the living loop were.
- **DESIGN.md's claim that `Ledger.tsx` renders `redirect.handoff_progress`:** not driven. I observed only that journey 1's facts are sealed by the chain organ (sealed 1→2, quarantined 0).
- **`check_landing.py`:** not run on the four commits.
- **The A35 heading's NINETY-ONE arithmetic:** not reconciled.
- **Bypass door 4679's findings:** not known to me.
- **Contention codes 57014, 40P01 and 40001:** handled by reading only. Only 55P03 is witnessed, by C-W17.

REFUSED
