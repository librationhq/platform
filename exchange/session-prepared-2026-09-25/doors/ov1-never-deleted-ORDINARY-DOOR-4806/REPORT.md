*Saved by the orchestrator from door 4806's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4806 — the ORDINARY door on OV-1 (the flood queue is never deleted from; ruling 160), branch `claude/ov1-never-deleted-build-4787` at `985fec62`

## Basis

- **Who I am.** Door 4806, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined and note the difference here.
- **What I made.** None of what I judge: not the plan (4754), not its door (4761), not the witnesses (4770), not the build (4787). I spawned no agents, pushed nothing, used no `gh` and no network, and edited no tree except my own scratch.
- **Tips, read from W2's object store:**
  - the judged tip `985fec6261d7caeb23a35f2f5d65fd6588fa0039`, tree `ec0dc36c633d1bcb6b140ceed7a406f4d9d0f122`;
  - seven commits on the witness tip `0a948bfb66e84bd4cf52710f92215afc83a19bee`, which sits on r17 `d3c31be4` (the ancestor test exits 0);
  - `git diff --stat 0a948bfb 985fec62` reports `9 files changed, 385 insertions(+), 64 deletions(-)`;
  - `tools/stranger_sources.json` is not among the 9 paths;
  - no sealed, canon, `exchange/`, `evidence/` or `session/` path is among them;
  - W2 holds no remote-tracking ref for the build branch (only `origin/claude/ov1-never-deleted-witness-4770`).
  - I never opened the maker's worktree. I used two detached scratch worktrees of my own, `<S>/4806/wt` and `wt2`.
- **Read whole:**
  - my brief and the standing door brief;
  - `THE_HANDOFF.md` §2, §3 and §8 (with §8.8); `TESTING_DOCTRINE.md`;
  - `STANDING_AUTHORITY.md` rules 28, 34–38, 64 and 89;
  - `CHECKER_CHANGES.md`: preamble, entries 1–3 and 18–20, and the L8 note;
  - ruling 160 with the hand's reading (`origin/main:exchange/RULINGS_2026-09-30.md:282`), and rulings 172–174 in C (records branch only);
  - the plan, door 4761's report, maker 4770's brief and report, and builder 4787's brief and report;
  - every changed file's diff, and `damper.py`'s changed regions in their functions;
  - `worker.py` and `0129` whole.
- **Ran:** worker 4806, container `spine-intake-test-pg-4806`, one run at a time, through `<S>/4806/run_4806.py`. That runner records HEAD, the dirty count, `packages.__file__` (my tree in every run) and the interpreter's own exit status.
- **Clock (`date`, IST):**
  - start 04:00:11, Thu 1 Oct 2026;
  - the harness cut my session after about 04:28; I resumed at 07:18:17;
  - closure 08:21:00 IST (02:51:00 UTC).
- **On the cut.** The coordinator told me to re-run anything that was mid-flight. The sabotage batch had been started at 04:19:02 and completed at 04:47:09 (`sigma_exit=0`, all 27 restores `cmp_exit=0 porcelain=clean`). I re-ran it whole anyway, 07:49:57–08:20:48, and the figures below come from that re-run. Every one of the 27 σ diffs is byte-equal between the two runs, and every red and green outcome is the same in both. The first run's logs are kept under `<S>/4806/run1/`.

## Findings, by charge

**1. Red first, by my own run; the witnesses untouched.**
- **At `0a948bfb`** (dirty 0): `Ran 8 tests in 122.016s` / `FAILED (failures=4, errors=4)`, exit 1. The reds are each 4770 names:
  - W1: ERROR `InsufficientPrivilege: permission denied for table intake_overflow` at `test_drain_worker.py:600`;
  - W2(a): ERROR, `ValueError … missing 'source'` then `InsufficientPrivilege` (:710);
  - W2(b): ERROR, `InsufficientPrivilege` (:723);
  - W2(c): FAIL, `'permission denied for table reports' not found in 'permission denied for table intake_overflow'` (:746);
  - W2(d): ERROR, `InsufficientPrivilege` (:758);
  - W2(e): FAIL, `'overflowed' != 'admitted'` (:807);
  - W-A1: FAIL, `(RaiseException, IntegrityError) not raised` (:820);
  - W3: FAIL, `10800.056316 not less than 60` (`test_damper.py:1242`).
- **At the tip:** `Ran 8 tests in 128.717s` / `OK`. Then `test_drain_worker` and `test_damper` whole: `Ran 79 tests in 157.292s` / `OK`.
- **The builder touched no witness byte.** My AST and source comparison of the four witness segments, between `0a948bfb` and the tip:
  - `TheFloodDrainsAsTheAppRole`, `TheQueueAsTheAppRole`, the OV-1 header and helpers, and `test_every_QUEUE_READ…`: AST EQUAL and source EQUAL for all four;
  - the header's source sha `4e31b8925051b98c` equals the builder's figure.
  - The builder's edits to the two modules are the seven incumbent moves only.

**2. Ruling 160 against the bytes.**
- **One definition of finish.** `_FINISH_SQL` (`damper.py:958-961`) sets `drained_at = now()`, `payload = '{}'::jsonb` and `report_id = %s`, with `drained_at IS NULL` in the WHERE. All three branches use it:
  - the transfer (`:1019`, with the `rowcount != 1` check);
  - the poison arm (`:1069`): it finishes first and files only when `rowcount == 1`;
  - the sweep (`:1172`).
- **No queue DELETE remains in runtime code.** `git grep -i -E 'DELETE[[:space:]]+FROM[[:space:]]+(spine\.)?intake_overflow'` over every tracked file except tests, `exchange` and `evidence` exits 1 with nothing printed.
- **Every reader reads the active set:**
  - `_CLAIM_SQL` (`:537`), `_BACKLOG_COUNT_SQL` (`:561-562`), `_UNCHANNELED_CLAIM_SQL` (`:1112-1116`) and `_AGE_SQL` (`:1465`);
  - `worker._QUEUED_CHANNELS_SQL` and `_STILL_QUEUED_SQL` (`worker.py:105-115`);
  - the console's `0023` view already filtered on `drained_at IS NULL`.
- **`InsufficientPrivilege`** is re-raised beside `WORLD` (`:1048-1050`) and is not added to it.
- **My own drive** (`<S>/4806/drive_4806.py clean`, through `POST /api/reports` and `worker.drain_tick`):
  - Role: `('spine_app','postgres',False,False)`. Privileges on the queue: SELECT, INSERT and UPDATE true; DELETE and TRUNCATE false.
  - Flood and drain: 20 admitted, 1 `queued`, a real wait of 60.3 s, then the beat answered `{'drained': 1, 'swept': 0, 'expired_keys': 20, 'age_seconds': None}`.
  - The row afterwards: `(True, {}, None, names the stored report=True)`. Its JSON holds neither the words nor the contact. The report is stored once, and there are 0 dead letters.
  - Writes to the finished row, as `spine_app`:
    - un-mark, rewrite, re-link and even a no-op UPDATE → `RaiseException P0001 'a finished queue row does not change: its words are gone and what it became is its record'`;
    - DELETE and TRUNCATE → `InsufficientPrivilege 42501`;
    - the row is unchanged afterwards.
  - A report-less finish of an active row with no dead letter: the statement's rowcount was `[1]`, then at COMMIT `RaiseException P0001 'a queue row finished with no report must have become a dead letter'`. The row stayed active with its words.
  - The next arrival: `(200,'admitted')`, stored once.
- **Catalog read in the same run:**
  - both triggers are `tgenabled='A'`; the tie is deferrable and initially deferred;
  - the three indexes are partial on `drained_at IS NULL` under their own names;
  - the composite FK `(tenant_id, report_id) → spine.reports(tenant_id, report_id)` exists;
  - the CHECK `intake_overflow_a_finished_row_holds_no_words` exists.
- **The guard on a dead-letter-finished row** (`drive2_4806.py`): un-mark, re-link and un-mark with `{}` are all refused by the guard's sentence.
- **My own attack**, recorded as A1: as `spine_app`, I finished an active row while naming an *unrelated, existing* report of the same campus. It **COMMITTED** (`rowcount=1`). The words are gone, there are 0 dead letters, and the guard makes the row terminal.

**3. A1 (the dead-letter tie) on the arrival path, re-driven.** I applied s04 (the transfer names no report) to my copy, uncommitted, and restored it with `cmp_exit=0`.
- **What happened:**
  - `POST /api/reports` answered `(500, 'Internal Server Error')`;
  - `submit_report` raised `RaiseException P0001 'a queue row finished with no report must have become a dead letter'`, and `in WORLD: False`;
  - stored: queued text 0, first arrival 0, second arrival 0;
  - the queue row is `(finished False, holds its words True, names a report False)`;
  - dead letters 0.
- **Judgement: the right failure.**
  - It is loud, and the queued person's words are kept on an active row.
  - The arriving person's words are not stored, and their page says so honestly: `ReportPage.tsx:155`, "Not received…". This is the incumbent behaviour for every non-poison drain failure inside an arrival.
  - It arises only under a defect: on clean bytes no product path finishes a row without a report or an open dead letter.
  - The alternative, a terminal and invisible loss of the queued words, is worse.
  - `0129:41-44` and the product commit's message both state the arrival rollback.
- **The deploy line** (A2, `0129:81-86`): "stop the intake worker AND every API process before applying this file, and start both on the new code".
  - It is sufficient by my reading. Every caller of `submit_report`, `drain_overflow`, `sweep_unchanneled`, `readmit_quarantined` and `drain_tick` lives in `api/app.py` (the web and SMS routes), `api/console_api.py` (readmit), or the worker.

**4. The 22 sabotages, re-derived and re-applied to my copy of the tip.**
- Each was one exact-replacement hunk, asserted to match once, uncommitted. Each was followed by a restore, `cmp` against `git show HEAD:<f>`, and a clean porcelain: 27 of 27 restores clean in both runs.
- My 23 diffs (22 plus x1) equal the builder's `<S>/4787/sigma/*.diff` byte for byte, except the `@@` line numbers, which moved because the builder applied them at `8bf8c4cf`, before the `ponytail:` commit.
- **Re-run results:**
  - **s01:** W1 FAIL `(16, 0, 59.789104) != (2, 0, None)`; the first run gave 15. It is the same assertion as the builder's `(9, …)` and 4770's `(3, …)`. The first number is the beat's headroom; see B1.
  - **s02:** W1 `(2, 0, 58.53…)`, W2(e) `(0, 0, 0.04…)` and W3 `10800.06…`.
  - **s03:** 4 ERRORs `CheckViolation … holds_no_words`, in W1, W2(a), W2(b) and W2(d). It is an ERROR on the shared statement, as the builder says.
  - **s04:** W1 ERROR `RaiseException … dead letter`.
  - **s05:** W2(a) `Lists differ: [] != [...]`.
  - **s06:** W2(b) `UniqueViolation … one_open_dead_letter_per_overflow_row`.
  - **s07:** W2(b), W2(e) and W3, each the same `UniqueViolation`.
  - **s08:** W2(c) `InsufficientPrivilege not raised`.
  - **s09:** W2(d), 2 subtests, `CheckViolation`.
  - **s10:** W2(d) `RaiseException`.
  - **s11:** W2(d) `ForeignKeyViolation not raised`.
  - **s12:** W2(e) `'overflowed' != 'admitted'` and the neighbour plan test `Seq Scan`. **W1 was green in both of my runs.**
  - **s13:** W-A1 not raised.
  - **s14:** W2(a) ERROR `RaiseException`, and W-A1 `[] != [1]`.
  - **s16 and s17:** W3 (Sort, then Seq Scan).
  - **s18:** W3 (it took `claim_by_channel`).
  - **s19:** W3.
  - **s21:** only `test_drain_claim_is_indexed_at_flood_scale`.
  - **x1:** only that same plan test; `test_claim_order_matches_the_law` stays green.
  - **Uncaught:**
    - s15: W2 plus the whole of `test_damper`, including the two-drainer race test, `Ran 64 tests … OK`;
    - s20: `Ran 10 … OK`;
    - s22: `Ran 8 … OK`.
- **Is any uncaught hunk a landing risk? None is:**
  - **s15** reversed: two racing drainers both file, and 0110's unique index refuses the second dead letter loudly. Loud, not lossy, and A11 is accepted in writing.
  - **s20** costs size only; a finished row's channel is NULL, so the full index serves the same plans.
  - **s22** cannot fire under `FOR UPDATE`.
  - **s21's** predicate is redundant for correctness, since `source_channel = %s` never matches a finished row's NULL channel; the plan test is its right witness.
- **s12 and W2(e).** W2(e) went red deterministically in all three agents' runs: a CAP's worth of born-finished rows saturates the backlog by construction. It is a sufficient deterministic witness of s12. W1's refusal of s12 is the race of B1.
- **x1 — owed, for the record.** A later witness unit should make the claim-order law test read the live index (`pg_indexes.indexdef` on a migrated database, or the last migration that creates `intake_overflow_claim_by_channel`) rather than 0010's text. It is not owed by this landing.
- **My own sabotages (none of these were tried by either maker):**
  - **d1:** the guard fires only when `OLD.report_id IS NOT NULL`. All 8 witnesses green: **uncaught**. A2 covers it.
  - **d2:** the tie accepts a reconciled dead letter. W2 green: uncaught, low risk.
  - **d4:** `_FINISH_SQL` loses `AND drained_at IS NULL`. All 8 witnesses plus the two-drainer test green: **uncaught**. A3 covers it.
  - **d5:** the guard's ENABLE ALWAYS dropped. Caught by `test_EVERY_TRIGGER_IN_THE_CORPUS_IS_ENABLE_ALWAYS` (`['…intake_overflow_finished_is_final (O)']`) and the anchor `107 != 108`.

**5. The FK's reach.**
- **Owner DELETE of a named report:** `ForeignKeyViolation 23503 … "intake_overflow_finished_names_its_report"`.
- **No product path deletes a report.** The grep over `packages/spine` (tests excluded), `db`, `tools`, `evals` and `scripts` finds only `db/apply_harness.py:821`. That line removes its own report E2, which no finished row names (the harness's queue inserts are active rows; I read this, I did not run it).
- **Test modules that delete or truncate reports are all green at the tip:**
  - `test_console_quarantine` (`:156`, `:181`, and its `_the_window_rolls` deletes reports without touching the queue);
  - `test_damper`, `test_drain_worker` and `test_api` (each clears the queue first);
  - `test_schema_immutability` (`:335-336`, `TRUNCATE spine.reports CASCADE` in a rolled-back transaction).
  - Runs: group B `Ran 99 tests in 43.782s` / `OK`, group A below, and group C below.

**6. Words.**
- No member or operator sentence is added: no `web/` file and no API string is in the diff.
- Two machine-voice database texts are added, and neither carries person-data:
  - the guard's, pinned by W2(d);
  - A1's, class-only in W-A1.
  - A 500 shows the member only "Internal Server Error", and the page says "Not received…".
- A4's dated corrections keep the old words:
  - `damper.py` 942–948 ("REMOVED" and "DELETED rather than stamped"), 995–999 ("deleted moments later"), 1043–1047 ("DELETES") and 1250–1254 (readmit);
  - `test_console.py` 1012–1019.
- The scrub census (A6) is at `0129:64-79`.
- A grep for `forever|kept for|retain|retention` over the added lines finds only two incumbent senses ("backing off forever", "bricks member intake forever"). "Kept forever" appears nowhere; `0129:45-47` says it "decides nothing about whether or when a finished row is ever removed".
- **The two `ponytail:` tags** each name a ceiling and an upgrade:
  - `0129:55-58`: index rebuilds in-transaction; upgrade to CONCURRENTLY in a non-transactional file;
  - `damper.py:146-148`: schema skew still files as poison; upgrade to D6's second option (re-raise SQLSTATE class 42).
  - A5 covers one understatement in the 0129 tag.

**7. Rule 36.**
- Ruling 160 is the only ruling cited in the diff `d3c31be4..985fec62` and in all eight commit messages (the witness commit's included).
- Rulings 172–174 appear nowhere; the only `17[2-4]` hit is an index hash. **Nothing need be dropped.**
- Ruling 160 is at `85434a0e:exchange/RULINGS_2026-09-30.md:282`, and `85434a0e` is an ancestor of `origin/main` (exit 0). It is not an ancestor of r17 `d3c31be4`, whose file has no ruling numbered 150 or above (count 0). See A8.

**8. Instruments, seconds, the partition, the ledger, closure.**
- **Anchors**, measured by the test's own rule (`strip_comments` then the two regexes):
  - `d3c31be4`: 128 migrations / ALWAYS 106 / ENABLE RLS 64;
  - tip: 129 / 108 / 64.
- **Controls:**
  - the base's `test_migrations.py` and `test_tenant_coherence.py` over the tip tree: `Ran 16 tests in 17.694s` / `FAILED (failures=4)`, exactly `108 != 106`, `['DROP INDEX','DROP INDEX','DROP INDEX'] != []`, `460 != 456` and `54 != 53`. Both files restored with `cmp_exit=0` and porcelain clean.
  - At `68bc592a`: instruments `Ran 21 … FAILED (failures=4)`, the same four.
  - At `68bc592a`: reads `Ran 79 tests in 142.136s` / `FAILED (failures=10)`. That is the seven moves (nine entries; r3a has three subtests), with the builder's values, **plus W1**: see B1.
- **The moves are green at the tip.** Group A (`test_migrations`, `test_tenant_coherence`, `test_schema_immutability`, `test_tenancy_guard`, `test_suite_integrity`, `test_fictional_register`, `test_rls_probe`, `test_access_matrix`, `test_archmap`, `test_capability_ledger`): `Ran 78 tests in 154.694s` / `OK`. Judging these moves as bypass is door 4807's charge, not mine.
- **The map:**
  - `archmap --check` reports "byte-equal to regeneration";
  - `git diff 8bf8c4cf 985fec62 -- ARCHITECTURE_MAP.md` is empty;
  - the `ponytail:` commit is comments only (0129 +4; `damper.py` +4 −3).
- **The partition** (`discover()` and `partition(…, 6)` imported, never `main()`):
  - at `d3c31be4`, `0a948bfb` and the tip: 153 modules, sha256 `36018d23…f5d` at all three;
  - `test_drain_worker` is in shard 6, `test_damper` in 5 and `test_console` in 4;
  - the margin between `test_console` and `test_damper` goes 8,742 → 5,836 → **5,300** bytes (126,047 vs 131,347).
- **Seconds (single runs):**
  - `test_drain_worker`: base `Ran 14 tests in 19.783s`, tip `Ran 21 tests in 121.940s`, about **+102 s on shard 6**;
  - `test_damper`: base `Ran 57 tests in 22.645s`, tip `Ran 58 tests in 24.643s`, about **+2 s on shard 5**;
  - group C (unchanged neighbours) at the tip: `Ran 222 tests in 896.858s` / `OK`, against the builder's 917.169 s at `8bf8c4cf`. That is no move, within run noise.
  - Only the walls of shards 6 and 5 move.
- **`check_landing`**, base `d3c31be4`, head the tip: "✓ all five checks clean", exit 0.
- **The ledger claim** (R-S1.overflow-delete RED → AMBER at landing, GREEN only after W1's E\* admission) agrees with the ledger's own rule (`CAPABILITY_LEDGER.md:7`: E\* grows only by a dated append). The row is at `:335`. The admission should wait for B1's cure.
- **The draft register entry** has the precedent's shape (entries 18 and 19: what changed, why, the rule, commits, doors, ceilings, revert, digest). Its ceilings should gain A2, A3 and B1's cure.
- **EM-2:** see A7.
- **The builder's closure and slips:**
  - container 4787 is absent (`inspect` exit 1);
  - its worktree is listed at `985fec62` (I did not open it);
  - slip 1: `anchors_4787.py` exists in its scratch;
  - slip 2: `archmap` roots at its own file (`tools/archmap.py:43`), so a run from the wrong directory still read its own tree, which is harmless;
  - slip 3 (pipes on read-only commands) rests on its word; no push is visible.

## What a person sees

- **A reporter on the web during a flood** gets the incumbent queued banner (`ReportPage.tsx:172-176`, "…it will be picked up"), or the deflection's queued paragraph (`:220`).
  - As `spine_app` this is now true. In my drive the queued report was stored once after the beat, and the next report was `admitted`, not the 500 of the base.
  - W1 reads both cards and an all-zero backlog through `GET /api/console/queue`.
- **SMS:** the reply at `app.py:816` is unchanged.
- **Operator:** backlog counts fall as the beat drains. The Quarantine card's word "destroyed" is unchanged (the plan's F3).
- **Maintainer:** the beat line is unchanged. A missing permission, or a defect tripping the tie, ends the worker loudly in machine voice, with no person-data.
- No word, no screen, and no DRAFT mark is owed.

## BLOCKING

**B1. W1 is the unit's end-to-end witness and the only witness the ledger row and the E\* admission rest on. It goes red on correct product bytes, because of how its own wait is built.**

*The measurement.* At `68bc592a` the product bytes equal the tip's: `git diff 68bc592a 985fec62 -- packages/spine/intake db/migrations` is the `ponytail:` commit's comments only, and W1's class is byte-equal. There W1 failed: `AssertionError: Tuples differ: (1, 0, 59.338294) != (2, 0, None)` at `test_drain_worker.py:603` (`:617-619` at the tip), in `Ran 79 tests in 142.136s` / `FAILED (failures=10)`.

*The mechanism.*
- W1 waits only `while damper.headroom(...) <= 0: time.sleep(1)` (`:606-610`), then runs one beat.
- `drain_tick` drains one row per transaction only while `headroom > 0` (`worker.py:152-180`).
- So the beat lands only as many of W1's two queued rows as the headroom when the loop exits. The next POST (`:653-655`) is admitted only if roughly fewer than 18 fill reports remain in the window.
- The headroom at exit is however many fill reports left the window during the last 1-second poll. The fill POSTs are about 45–55 ms apart (18–19 POSTs took 0.84–1.06 s in `drive3`).

*Reproduced deterministically,* through the same route, role and beat, with only a gap placed after the first fill POST(s) (`<S>/4806/drive3_4806.py`):
- headroom 1 → `(1, 0, 57.478654)`, and the next POST `(200, 'queued')`;
- headroom 2 → `(2, 0, None)`, but the next POST `(200, 'queued')`. W1's second leg is red.

*Supporting evidence.*
- The beat's headroom under s01 was measured at 3 (4770), 9 (4787), 15 and 16 (mine): a wide spread.
- The builder's "W1's s12 refusal is timing-dependent" is this same race.
- Over my two runs I saw 1 red against 17 greens where W1's path was intact. I did not measure the per-run rate; from pacing I infer a few percent to about one in ten.

*Consequence.* Landing this puts an intermittent red into shard 6 of every later local gate and CI run (r17: "no test is red by design — treat any red as a finding"; doctrine §6: "the oracle stays green").

*Cure.* A witness maker, not the builder (the builder may change no witness byte), changes the wait to the whole window rolling: `while damper.headroom(...) < CAP`. My `drive_clean` measured 60.3 s, so plan D5's real wait is kept. The beat then sees headroom 20 and the next POST sees landed 2, and both legs become deterministic. Then:
- re-run red-first at the witness base, and W1's σ rows s01–s04 and s12 (under s12, W1 then stays green deterministically, and W2(e) plus the neighbour plan test remain its refusers);
- a door checks that delta.

## Advisory

- **A1. The dead-letter tie covers report-less finishes only.**
  - As `spine_app`, a finish of an active row naming an *unrelated existing report* committed (`rowcount=1`): no words, 0 dead letters, terminal, and invisible to every reader. This is door 4761's A1 harm in a variant the hand's shape does not reach. It is reachable only by SQL issued directly as the runtime role, not through any route.
  - Cure (the hand's call): one of
    - require, in the deferred tie, that a named report was inserted by the same transaction (e.g. the report row's `xmin` against `pg_current_xact_id()`);
    - add `UNIQUE (tenant_id, report_id)`, which narrows but does not close the hole;
    - name the residual in `0129`'s header and in the register.
- **A2. The guard on a dead-letter-finished row (`report_id` NULL) has no witness.**
  - Under my d1 all 8 witnesses stay green. The bytes are right today (`drive2`: refused).
  - The CHECK does not back the guard here: an un-mark with `{}` and a NULL report satisfies the CHECK.
  - Cure: a witness maker adds W2(d)'s un-mark leg on a poison-finished row.
- **A3. Two more properties have no witness:**
  - `_FINISH_SQL`'s `drained_at IS NULL` (d4). If it is lost, a losing drainer hits the guard and raises: loud, not lossy;
  - the tie's `reconciled_at IS NULL` (d2), which is low risk.
  - Name both among the register's ceilings, beside s15, s20 and s22.
- **A4. Owed later, not by this landing:** `test_claim_order_matches_the_law` should read the live claim index, not 0010's text (x1). It is a witness unit.
- **A5. Three imprecisions in landed words**, each with its cure:
  - `0129:39-40` says "`drain_tick`'s per-channel transaction". The transaction is per row: one `conn.transaction()` per inner-loop iteration (`worker.py:152-154`). Earlier rows' commits stand. The makers' reports say "the whole tick rolls back", which is wrong in the same way.
  - `0129:26` says "the key 0110 already holds unique". It is unique among *open* dead letters.
  - `0129:55-56` says the rebuilds "block the queue's writes". The `ALTER TABLE` and `DROP INDEX` locks block reads too until commit.
- **A6. `test_console.py:1012-1019`'s dated correction is honest, but the leg's last assertion still measures a DELETE the product no longer performs.** That is the class the old comment itself refused. W1 carries the property, subject to B1. A later unit can finish the row in place, or dispose of the leg under the doctrine.
- **A7. EM-2 integration.**
  - EM-2 is not on r17, so the plan's owner order (EM-2 → OV-1) was not kept; the builder disclosed this.
  - EM-2 has moved since `ef3c77bd`. Its tip `3d383b9d4` now also touches base `damper.py` lines 975–977, inside `_drain_locked`, three lines above OV-1's finish hunk at 980–982. It also touches 1030–1032 and 1159–1164.
  - A scratch `git merge-file` of `damper.py` gives 0 conflicts with either EM-2 tip, and the result parses.
  - Integration must:
    - re-run W1–W3 and W-A1, `test_drain_worker`, `test_damper`, `test_sms_inbound` and journey 1 on the merged tree;
    - note that EM-2 changes `intake_report`, the step inside the transfer, so a failure in its new hold step files a valid report as poison (the comment's A11 point);
    - renumber 0129 and regenerate the map.
- **A8. Rule 36 and rule 38.** Nothing to drop. But r17 at `d3c31be4` does not carry ruling 160. If OV-1 lands on r17 before r17 absorbs `main` at or after `85434a0e`, the landed tree cites a ruling its own file lacks. The messages already name `85434a0e`, so keep that pointer in the landing body.
- **A9. The FK's NO ACTION fixes the order of any future report removal**: finished rows must go first, or the owner's DELETE is refused by name (measured). OV-3 (removal by a maintenance role) should know this.
- **A10. A pre-existing map blind spot, not this unit's.** The map's `CREATE TRIGGER` column does not count `CREATE CONSTRAINT TRIGGER`: `0129` reads 1 while it creates two, and 0126 and 0127 are the same. The map commit's message discloses this.
- **A11. Lean.** D8's rowcount check cannot fire (s22, and its own comment says so). It is kept by the plan's D8 and named; there is nothing else to trim.

## Could not verify

- `db/apply_harness.py`: not run, because it hard-codes the shared `spine-scratch-pg`. Its four-name index census and its report delete at `:821` were checked by reading only.
- The full oracle, CI's Python 3.12 (every run of mine was 3.14.3), and per-shard walls at r17. No capture I can read prints them, so the headroom against the 1,800 s cap is not established; only the module deltas are.
- S2 against E\*: no σ was run against E\*.
- W1's per-run red rate. One natural red in my runs, plus the deterministic mechanism; the "few percent to about one in ten" figure is an inference from pacing, not a measurement.
- A real Gate A login: every drive kept `session_user=postgres` through `-c role`.
- Door 4761's mixed-version harms: not re-driven.

## Closure

- Container `spine-intake-test-pg-4806`: absent (`docker container inspect` exit 1). Every stop was `db_util`'s `docker rm -f -v`. I touched no other container and never `spine-scratch-pg`.
- No process of mine is running (count 0).
- Both scratch worktrees are removed (`git worktree list | grep -c /4806/` → 0). W2's own `git status --porcelain` count is 0.
- I wrote only under `<S>/4806/`: runners, drives, `sigma_4806.py`, `sigma/`, `run1/`, `runs/`, the partition copies, and the `em2/` merge scratch.
- The harness refused nothing. The session cut is disclosed under Basis. The sabotage batch was re-run whole after the resume, with identical outcomes.

REFUSED
