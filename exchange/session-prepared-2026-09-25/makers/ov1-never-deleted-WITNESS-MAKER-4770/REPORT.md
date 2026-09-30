*Saved by the orchestrator from maker 4770 (OV-1 witnesses, red first)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4770 — OV-1-W: the witnesses for "the flood queue is never deleted from" (ruling 160), red first

Clock (`date`, IST): brief read 23:22:12 on Wed 30 Sep 2026; closure 00:16:37 on Thu 1 Oct 2026. I ran as Claude Opus 5.5 at the effort my agent definition pins (extra-high), which I cannot read back from inside the run; the founder asked for high. I spawned no agents, did not push, and landed nothing.

## Summary
- **Commit:** `0a948bfb66e84bd4cf52710f92215afc83a19bee`, "test: OV-1's witnesses, red first — the flood queue is never deleted from, and the runtime's role drains it (ruling 160)".
  - Branch `claude/ov1-never-deleted-witness-4770`, one commit on the base.
  - Tip tree `c4a60ca1e71082f1ee0bebc8fb83c105f1968adc`.
  - **Not pushed**, as the unit brief says. The ref exists only in W2's local object store.
- **What the unit now does:** eight witnesses of plan OV-1 (W1, W2 a–e, W-A1, W3). Seven of them run as `spine_app` and prove that role in the run; W3 reads as the owner by the plan's design. All eight are red at the base for the reasons the plan names. All eight go green on a throwaway probe of the plan's design plus the hand's A1. No product byte, no migration, no map change.
- **Files changed:**

  | file | lines after | +/− | sha256 (16 hex) |
  |---|---|---|---|
  | `packages/spine/tests/test_drain_worker.py` | 834 | +365 −1 | `1a2ca4626c52759a` |
  | `packages/spine/tests/test_damper.py` | 2250 | +47 −0 | `2b11fc65d89ddf37` |

- **Revert:** `git revert --no-edit 0a948bfb66e84bd4cf52710f92215afc83a19bee`. Before any landing, the branch can simply be dropped.

## Basis
- **Built on:** r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`.
  - Worktree added exactly as briefed: `git -C "<W2>" worktree add -b claude/ov1-never-deleted-witness-4770 "$HOME/Work/.libration-platform-worktrees/ov1-never-deleted-witness-4770" d3c31be4…` → "HEAD is now at d3c31be4c".
  - `packages.__file__` printed in every run: `…/ov1-never-deleted-witness-4770/packages/__init__.py`.
- **Read whole:**
  - both briefs;
  - the plan, `investigations/ov1-ov2-flood-queue-PLAN-INV-4754/PLAN.md` in C;
  - door 4761's report;
  - ruling 160 and the hand's reading (`git show 85434a0e:exchange/RULINGS_2026-09-30.md`, BATCH 10);
  - `THE_HANDOFF.md` §2, §3, §8 (with §8.8);
  - `TESTING_DOCTRINE.md` and `STANDING_AUTHORITY.md`;
  - `damper.py`, `worker.py`, `test_drain_worker.py`, `db_util.py`, and the relevant parts of `app.py`, `console/queue.py`, 0010, 0023, 0100, 0110, 0116 and `test_suite_integrity`.
- **Verified against the bytes:**
  - `origin/main` in W2 is `85434a0e4…`; 85434a0e is an ancestor of it (exit 0).
  - r17 is still `d3c31be4`.
  - The probe diff's sha256 prefix `6c6e609c34f3e15a` equals the plan's.
  - The plan's partition claims hold: `test_drain_worker` shard 6, `test_damper` 5, `test_console` at 130,807 bytes.
- **Brief or plan facts found wrong or moved:**
  1. **The ALWAYS anchor moves 106 → 108, not the plan's 107 (§4.1), once A1 is taken.** Measured on my probe, where A1's constraint trigger is also `ENABLE ALWAYS`: `AssertionError: 108 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`. `test_schema_immutability` requires every trigger to be ENABLE ALWAYS, and it was green on that probe.
  2. **A1 changes two of the plan's constructions.** The born-finished rows of W2(e) and W3 have `report_id` NULL, and without a dead letter A1 refuses them at commit. So each fixture row carries the open dead letter it became, and W2(e) asserts "quarantine unchanged (= CAP)" in place of the plan's "quarantine 0".
  3. **A1's deferral meets a savepoint (measured by σ s04).**
     - `_drain_locked`'s `conn.transaction()` is a savepoint inside `drain_tick`'s own transaction. A deferred A1 refusal therefore fires at the tick's outer commit, outside the poison arm.
     - The whole tick rolls back and raises `psycopg.errors.RaiseException` from `drain_tick`. It is loud, nothing is quarantined, and the row stays active.
     - The same applies, by reading only (not measured), to the opportunistic drain inside `submit_report`'s arrival transaction.
     - The builder should know this.
  4. **Trailer lines.** The standing brief names two Co-Authored-By lines; the unit brief names one (Opus). I followed the unit brief.
  5. **The standing brief's `main` is superseded.** It says `aec4670b`; `origin/main` is now `85434a0e`, which the unit brief itself cites. This is a later tip, not an error.

## What was built (plan OV-1 §5, §8 step 1)
**`test_drain_worker.py`** (shard 6, unchanged)
- A header names the failure modes F1–F6 before the witnesses; F6 is the hand's A1.
- Shared helpers:
  - `APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")` (the incumbent idiom);
  - `_app_conn()` asserts `(current_user, rolsuper, rolbypassrls) == ("spine_app", False, False)`.
- **`TheFloodDrainsAsTheAppRole`** (W1, end to end; its own `start_db`).
  - Setup: a neighbour tenant with one active row.
  - Through `TestClient`, with `SPINE_DATABASE_URL=APP_DSN`: 20 `POST /api/reports` admitted, then two queued. The queued bodies are asserted on `disposition`, `card_id`, `report_id` and `emergency_redirect`.
  - A real wait for the window, polled every 1 s, bounded at 75 s.
  - The beat: `worker._connect(APP_DSN)` with its role asserted, then `drain_tick`, asserting `(drained, swept, age_seconds) == (2, 0, None)`.
  - Then:
    - each report stored exactly once;
    - both queue rows still present, finished, holding `{}` with a NULL channel, and naming their reports;
    - `row_to_json` holds neither text nor contact;
    - `GET /api/console/queue` shows both cards and an all-zero or null backlog;
    - the next POST is admitted and stored;
    - no dead letter;
    - the neighbour's row is active and whole.
- **`TheQueueAsTheAppRole`** (its own `start_db`; `setUp` cleans with DELETE as the incumbents do and asserts the role):
  - (a) poison is dead-lettered with its words and the row is finished;
  - (b) an unchanneled row is dead-lettered and finished, and not swept twice;
  - (c) a missing permission (REVOKE INSERT on reports, restored in `finally`, plan D7): InsufficientPrivilege naming `reports`, not in WORLD, the row active with its words, nothing quarantined;
  - (d) a finished row refuses un-mark and rewrite (RaiseException carrying the plan's sentence) and DELETE (InsufficientPrivilege); an active row refuses a mark without a scrub (CheckViolation on `intake_overflow_a_finished_row_holds_no_words`) and a finish naming a random report (ForeignKeyViolation on `intake_overflow_finished_names_its_report`);
  - (e) a finished history is not a backlog;
  - **W-A1:** a report-less finish with no dead letter goes through as a statement (`rowcount` 1) and is refused at COMMIT (RaiseException or IntegrityError); the row stays active with its words.

**`test_damper.py`** (shard 5, unchanged)
- `DamperTest.test_every_QUEUE_READ_rides_the_ACTIVE_set_at_flood_scale` (W3).
- Setup: 2,000 finished rows, three hours old, each with its dead letter, plus two active rows; then ANALYZE.
- Asserts:
  - age < 60;
  - the owner's sweep takes exactly 1;
  - `EXPLAIN (ANALYZE)` of `damper._AGE_SQL`, `damper._UNCHANNELED_CLAIM_SQL`, `worker._QUEUED_CHANNELS_SQL` and `worker._STILL_QUEUED_SQL` names its index, with no `Seq Scan on intake_overflow` and no `Rows Removed by Filter`.

## The witnesses
**Red at the commit** (clean tree, HEAD 0a948bfb). Command: `run_4770.py <WT> red_at_commit packages.spine.tests.test_drain_worker.TheFloodDrainsAsTheAppRole packages.spine.tests.test_drain_worker.TheQueueAsTheAppRole packages.spine.tests.test_damper.DamperTest.test_every_QUEUE_READ_rides_the_ACTIVE_set_at_flood_scale` (SPINE_TEST_WORKER=4770) → `Ran 8 tests in 115.267s` / `FAILED (failures=4, errors=4)`, exit 1, wall 115.6 s.

| witness | red (verbatim), test frame | named in the plan? |
|---|---|---|
| W1 | ERROR `psycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow` (chained over the same), at `test_drain_worker.py:600`, the `drain_tick` call | yes, an ERROR (§8) |
| W2(a) | ERROR `ValueError: provenance must carry {source, chain, time} — missing 'source' (§5.0)`, then `InsufficientPrivilege … intake_overflow`, at :710 (drain) | yes |
| W2(b) | ERROR `InsufficientPrivilege: permission denied for table intake_overflow`, at :723 (sweep) | yes (42501) |
| W2(c) | FAIL `AssertionError: 'permission denied for table reports' not found in 'permission denied for table intake_overflow' : …`, at :746 | yes, assertion |
| W2(d) | ERROR `InsufficientPrivilege … intake_overflow`, at :758 (the construction drain) | yes, construction error |
| W2(e) | FAIL `AssertionError: 'overflowed' != 'admitted'`, at :807 | yes, assertion |
| W-A1 | FAIL `AssertionError: (<class 'psycopg.errors.RaiseException'>, <class 'psycopg.IntegrityError'>) not raised`, at :820 | the base measurement the brief asked for: the app role's UPDATE and its commit both succeed |
| W3 | FAIL `AssertionError: 10800.056915 not less than 60 : the queue's age is its FINISHED history's, not the age of what still waits`, at `test_damper.py:1242` | yes, assertion on the age |

- **The restricted role in each run.** The role assertions sit before every red frame, so each passed in the run:
  - `_app_conn` asserts at :521 (called at :565 in W1, and at :673 in every W2 `setUp`);
  - W1 asserts the beat's role at :599, before `drain_tick` at :600.
  - W3 claims no runtime role: it is the owner-side reads and plans the plan designs.
- **Green:** on the probe (below) → `Ran 8 tests in 123.564s` / `OK`, exit 0, wall 123.9 s. The probe's two test files were byte-identical to the committed ones (sha256 `1a2ca4626c52759a` and `2b11fc65d89ddf37` in all three places: committed, probe, worktree).
- **Which of my reds depend on the seven incumbent moves: none.** All eight were green on the probe with none of the moves applied.

**The probe** (measurement only, never committed)
- A detached scratch worktree at `d3c31be4` under `<S>/4770/probe`.
- Contents:
  - investigator 4754's `probe_product.diff`;
  - my `probe_edit_4770.py` (sha256 `3f1e5e238ceb6246`): the four statements hoisted as the plan names them, plus D8's rowcount check;
  - migration `0129_probe_4770_never_deleted.sql` (sha256 `7441f9437cda4bc0`): door 4761's text of §1.1 plus A1 as a deferred constraint trigger, `AFTER INSERT OR UPDATE … DEFERRABLE INITIALLY DEFERRED`, ENABLE ALWAYS, looking up an open dead letter by `staging_row->>'overflow_id'`.
- Kept: the product diff at `<S>/4770/probe_product_4770.diff` (sha256 `ea8576c62a59d489`) and the migration copy. The worktree itself is removed.

**σ for the builder's brief** (`<S>/4770/sigma_4770.py`)
- Method: each σ is one hunk, applied by an asserted exact replacement to the GREEN probe (state digest `24f05b6be2735720`), then run; the file is restored and the digest re-checked. Every σ's restore reads `restored_state=24f05b6be2735720 OK`.
- Diffs are under `<S>/4770/sigma/`; each prefix below is the sha256 of the diff.

| σ | hunk | result (verbatim head) |
|---|---|---|
| s01 `49fc2798b826e96a` | transfer's finish skipped | W1 FAIL `Tuples differ: (3, 0, 59.347228) != (2, 0, None)` |
| s02 `51cabeb95005f5cb` | `_AGE_SQL` loses `drained_at IS NULL` | W1 FAIL `(2, 0, 59.335881) != (2, 0, None)`; W2(e) FAIL `(0, 0, 0.015725) != (0, 0, None)`; W3 FAIL `10800.063226 not less than 60` |
| s03 `f16623490b067a88` | transfer keeps the words | W1 FAIL `(0, 0, None) != (2, 0, None)` |
| s04 `57696b1678a331ee` | transfer names no report | W1 ERROR `psycopg.errors.RaiseException: a queue row finished with no report must have become a dead letter` (at :600; see Basis 3) |
| s05 `724fc27ce2b52547` | poison arm's finish skipped | W2(a) FAIL `Lists differ: [] != [({'source': 'spine.intake_overflow', …` |
| s06 `e6f9bbf0231bb9f5` | sweep's finish skipped | W2(b) ERROR `UniqueViolation … "staging_quarantine_one_open_dead_letter_per_overflow_row"` (second sweep) |
| s07 `55337217436c63b7` | sweep claim loses `drained_at IS NULL` | W2(b), W2(e), W3 ERROR `UniqueViolation … one_open_dead_letter_per_overflow_row` |
| s08 `e6f4b96708cd9e14` | the InsufficientPrivilege classification clause removed | W2(c) FAIL `InsufficientPrivilege not raised` |
| s09 `2b7cef47059591ab` | guard's RAISE removed | W2(d) ERROR ×2 subtests `CheckViolation … "intake_overflow_a_finished_row_holds_no_words"` (the CHECK backs up the guard on these two writes; W2(d) reds on the class) |
| s10 `4790792c66542a2d` | CHECK dropped | W2(d) ERROR `RaiseException: a queue row finished with no report …` at :777 (A1 refuses at the autocommit) |
| s11 `45823dfa85d1b9d2` | FK dropped | W2(d) FAIL `ForeignKeyViolation not raised` |
| s12 `ab7e0a82b2622099` | backlog loses `drained_at IS NULL` | W2(e) FAIL `'overflowed' != 'admitted'`; incumbent `test_a_neighbours_flood_does_not_slow_this_tenants_intake` FAIL `'Seq Scan on intake_overflow' unexpectedly found …`; **W1 green** (the door's S2 note confirmed) |
| s13 `b3ddd52e204e2cef` | A1's RAISE removed | W-A1 FAIL `(… RaiseException …, … IntegrityError …) not raised` |
| s14 `080ad2ec82d519ab` | A1 not deferred | W2(a) ERROR `RaiseException: a queue row finished with no report …`; W-A1 FAIL `Lists differ: [] != [1]` |
| s15 `2fddffbe4fda29be` | poison arm quarantines first, then finishes (A11) | **all W2 green — uncaught** (the known A11) |
| s16 `fe4e9d46aa1ec966` | `_QUEUED_CHANNELS_SQL` predicate | W3 FAIL `Regex didn't match: 'using intake_overflow_claim_by_channel\\b' …` (Seq Scan, `Rows Removed by Filter: 2001`); W1 and W2 green |
| s17 `7adddabca3e344a4` | `_STILL_QUEUED_SQL` predicate | W3 FAIL, same regex (Seq Scan, `Rows Removed by Filter: 2000`); W1 and W2 green |
| s18 `cfc3b02ca7b007fc` | age index not partial | W3 FAIL `Regex didn't match: 'using intake_overflow_age\\b'` (the planner took `claim_by_channel`) |
| s19 `1e2cdd9cf0c21834` | unchanneled index not partial | W3 FAIL `Regex didn't match: 'using intake_overflow_unchanneled\\b'` (it used `intake_overflow_age`, `Rows Removed by Filter: 1`) |
| s20 `75909849a4adda07` | claim index not partial | **all green, including the two incumbent plan tests — uncaught.** A finished row's channel is NULL, so the full index serves the same plans; the cost is size only (plan D3's second) |
| s21 `59c560696492a0f6` | `_CLAIM_SQL` predicate | only the incumbent `test_drain_claim_is_indexed_at_flood_scale` FAIL `'Seq Scan on intake_overflow' unexpectedly found …`; my witnesses green |
| s22 `6db072286db946c7` | D8's rowcount check removed | **all green — uncaught** (it cannot fire) |

- **Hunks no witness of mine catches:** s15 (A11, known), s20, s22, and s21 (caught only by the incumbent plan test).

## Runs
All runs used `<S>/4770/run_4770.py`: `python3 -P -B -m unittest -v`, cwd set to the tree, `PYTHONPATH` = the tree, SPINE_TEST_WORKER=4770. It records the interpreter's own exit status, HEAD and the dirty count.

| run | HEAD, dirty | summary line (verbatim) | exit | wall |
|---|---|---|---|---|
| base `test_drain_worker` | d3c31be4, 0 | `Ran 14 tests in 21.404s` / `OK` | 0 | 21.6 s |
| base `test_damper` | d3c31be4, 0 | `Ran 57 tests in 21.704s` / `OK` | 0 | 21.9 s |
| first red attempt (before commit) | d3c31be4, 2 | `Ran 8 tests in 114.394s` / `FAILED (failures=2, errors=6)`: my fixture bug, W2(e) and W3 `IndeterminateDatatype: could not determine data type of parameter $3`, cured with `%s::text` before the commit | 1 | 114.7 s |
| W2(e) + W3 re-red | d3c31be4, 2 | `Ran 2 tests in 38.396s` / `FAILED (failures=2)` | 1 | 38.6 s |
| probe green | probe | `Ran 8 tests in 123.564s` / `OK` | 0 | 123.9 s |
| red at commit | 0a948bfb, 0 | above | 1 | 115.6 s |
| whole `test_drain_worker` | 0a948bfb, 0 | `Ran 21 tests in 122.329s` / `FAILED (failures=3, errors=4)` = the 7 named new reds; 14 incumbents OK | 1 | 122.7 s |
| whole `test_damper` | 0a948bfb, 0 | `Ran 58 tests in 25.660s` / `FAILED (failures=1)` = W3 only; 57 incumbents OK | 1 | 25.9 s |
| guards: `test_suite_integrity`, `test_fictional_register`, `test_tenancy_guard`, `test_schema_immutability`, `test_tenant_coherence` (full) | 0a948bfb, 0 | `Ran 41 tests in 109.437s` / `OK` (split from the log: 6 + 13 + 11 + 5 + 6) | 0 | 109.8 s |
| `python3 -B -P tools/archmap.py --check` | 0a948bfb | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 | — |
| partition (`discover()` + `partition(…, 6)` imported, never `main()`) | base and commit | 153 modules; `test_drain_worker` shard [6]; `test_damper` [5]; partition sha256 `36018d23f226b66c96e3df6dbaff774f12a507ec49b87100359ff88ef44d4f5d` at **both** | 0 | — |
| probe incumbents (`test_drain_worker` + `test_damper`) | probe | `Ran 79 tests in 139.589s` / `FAILED (failures=9)` | 1 | 139.9 s |
| probe anchors (`test_migrations` + `test_tenant_coherence` + `test_schema_immutability`) | probe | `Ran 21 tests in 33.567s` / `FAILED (failures=4)` | 1 | 33.8 s |

- **The probe's incumbent reds are exactly the plan's seven moves:**
  - `test_drain_worker`:
    - `test_a_standing_tick…` `40 not less than 40`;
    - `test_the_queue_empties…` `40 != 0`;
    - `test_a_row_with_no_source_channel…` `6 != 0`.
  - `test_damper`:
    - `test_any_undrainable_row_quarantines_door_r3a` ×3 subtests `1 != 0 : and never wedges the queue`;
    - `test_data_failures_are_still_poison_door_r5a` `1 != 0`;
    - `test_full_queue_still_drains_door_r2_1` `41 not less than 41`;
    - `test_queue_age_read_is_indexed_at_flood_scale` (Seq Scan on its copy).
- **The probe's anchor reds:**
  - `108 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`;
  - `Lists differ: ['DROP INDEX', 'DROP INDEX', 'DROP INDEX'] != []`;
  - `460 != 456`;
  - `54 != 53`.
  - `test_schema_immutability` was green on the probe.
- **Shard margin:** `test_damper` is now 124,971 bytes against `test_console`'s 130,807. The builder's four `test_damper` moves have **5,836 bytes** before the two modules swap shards (the plan said 8,742 before my W3).

## Instruments
- **My commit moves no anchor, pinned set, gate, `tools/` or `evals/` file, and no bound file.** It only adds tests to incumbent modules. No register entry is owed by it.
- **For the builder** (measured on the probe, not on a build):
  - the ALWAYS anchor 106 → **108** with A1;
  - three `DROP INDEX` allowances;
  - tenant pins 53 → 54 and 456 → 460, as the plan says;
  - the control is the base test over the probe's tree, which is red on exactly those lines.

## Words and screens
- No member or operator sentence is rendered.
- W2(d) pins the plan's machine-voice guard sentence (§1.1 item 4), a database error text: "a finished queue row does not change: its words are gone and what it became is its record".
- A1's refusal text is not pinned. The builder writes it; the probe's wording is mine and was measurement only.

## Departures
- **W1** asserts four keys of each queued body, not `safety_line_elevated`, which reads the breaker and is not OV-1's to pin.
- **W2(e) and W3 fixtures** carry dead letters (Basis 2). W2(e) also asserts `drained == 0` and `age_seconds is None`.
- **W2(a) and (b)** also assert that the dead letter holds the row's words; **W2(b)** asserts the row is not swept twice.
- **W-A1** accepts RaiseException or IntegrityError, because the errcode is the builder's to choose. It pins deferral by the statement's `rowcount` 1 before the commit refuses.
- **One `ponytail:`**, in `test_drain_worker`'s OV-1 header: W1's one real 61 s wait (plan D5). Its ceiling is about 61 s more on shard 6 per run (W1 alone measured 77.7–79.2 s under σ). There is no upgrade path short of the incumbents' backwards receipt rewrite, which D5 refuses for an end-to-end witness.

## For the ledger
- This unit alone moves no row: the witnesses are red and unlanded.
- The build's landing is what plan §8 names: R-S1.overflow-delete RED → AMBER. That is a claim for that landing, not this one.

## Could not verify
- **S2 (doctrine §1):** no σ was run against E\*. Signal was measured within my eight witnesses and the two named incumbent plan tests only.
- **Probe versus build:** every σ result and the anchor figures come from my probe, not from the builder's code.
- **The opportunistic-drain path under A1** (Basis 3) is reasoned from the code, not measured.
- **`db/apply_harness.py`:** not run; it hard-codes the shared `spine-scratch-pg`.
- **W1's console read:** it inherits the plan's §9 ceiling (the `-c role` idiom keeps `session_user=postgres`).

## Closure
- **Worktree:** clean at the tip. `git status --porcelain` counts 0; HEAD `0a948bfb66e84bd4cf52710f92215afc83a19bee`.
- **Probe worktree:** removed (`worktree remove --force`, exit 0); `grep -c /4770/` over `git worktree list` gives 0.
- **Container:** `docker container inspect spine-intake-test-pg-4770` exit 1 (absent). Every stop was `db_util`'s `docker rm -f -v`, so its volume went with it; I did not separately attribute volumes. I touched no other container.
- **Scratch:** only under `<S>/4770/`. That includes the runner, reds, partition, probe-edit and σ scripts, `runs/*.out`, `sigma/*.diff`, `sigma_all.out`, the probe product diff and the migration copy.
- **Harness refusals:** none.
- **My slips, disclosed:**
  1. I ran `git -C <WT> ls-remote --heads origin claude/ov1-never-deleted-witness-4770 2>&1 | head -2` — a network read the standing brief forbids. It was piped, so the exit status I printed was `head`'s, and its own is hidden. It printed nothing. I did not repeat it.
  2. My first red run had a fixture bug in W2(e) and W3 (an untyped `jsonb_build_object` parameter). It was cured before the commit.
  3. One `echo =====` was expanded by zsh (`===== not found`). It was harmless.
- **Cost:** the harness counter went from 14,938,615 (after reading the briefs) to 14,589,643 (at closure), 348,972 tokens. No agents were spawned.
- **Rulings 172–174** (relayed mid-task by the coordinator) are noted. Nothing I wrote says finished rows are kept forever. The witnesses show only that the runtime holds no DELETE.
