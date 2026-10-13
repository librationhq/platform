*Saved verbatim by the orchestrating hand from investigator 5114's SubagentHandback message (INV-AC5-RERUN: the AC-5 campaign instrument re-run, FULL, seed 5025, on the combined scratch tree `19131764e` = main 659efeedd + the instrument ffa1b9009 + the cure 742552a29 + AC5-ORDER-1 f49fc4b61 re-keyed to 0130; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

INVESTIGATOR 5114: the AC-5 floor re-run on the combined scratch tree. Report only.

**The verdict, in the instrument's words:** GREEN. All 3 runs passed; the graded run is run 1, whose maximum latency is 4.631174 s.

**Caveat before you rely on it:** the graded run 1 is the one run that spanned a laptop sleep. That sleep fell only in its untimed start-up and warm-up. All 600 timed rows were received and seen on the queue outside the sleep window.

I am Claude Opus 5.5 (`claude-opus-5-5`). Every clock below is `date` on this machine, IST, unless a value is marked as UTC from a record.

Nothing was edited, committed, pushed or fetched in H. I used no `gh` and spawned no agent. I wrote only under `<scratchpad>/ac5-rerun/`. I opened no walled path, and no search printed a line from one.

## 1. The combined tree
- **Tips checked first** with `git -C H rev-parse`. They match the brief:
  - `claude/ac5-model-down-5025` = `ffa1b90097d3…`
  - `claude/ac5-floor1-5094` = `742552a29eae…`
  - `claude/ac5-order1-5104` = `f49fc4b61258…`
  - The base `659efeedd75d…` is H's `origin/main`.
  - H's local `main` ref is stale at `a2eed0dfb`. I used the sha, not the ref.
  - The three branches are independent: each pair's merge-base is `a2eed0dfb`, except order1, which is based on `e397136c5`.
- **The clone:** `git clone --no-checkout H <scratchpad>/ac5-rerun/clone`, local, no network. Then `checkout -b ac5-rerun 659efeedd`.
- **The scratch commits, oldest first (full sha, then its parents):**
  1. `43a622b1a41e094e63e4a1d8448cefff14e79aa8`, the merge of model-down-5025. Parents `659efeedd`, `ffa1b9009`.
  2. `4f1a8e02912b570752b1c0612045d0fede6199a1`, the merge of floor1-5094. Parents `43a622b1a`, `742552a29`.
  3. `daca2989b17701d8b961d9e24f974e766c623a50`, the merge of order1-5104. Parents `4f1a8e029`, `f49fc4b61`.
  4. `19131764ed62426342bc6c985dd7af26a918805b`, the re-key to 0130 (one commit, not a merge). This is HEAD, the measured tree. `git status --porcelain` counts 0, and the record's `code_dirty` is `[]`.
- **Conflicts:** they arose only in files the brief allows (`exchange/CHECKER_CHANGES.md` three times, `ARCHITECTURE_MAP.md` twice). No product code or other test conflicted.
  - **The register:** each time I deleted the `<<<<<<<` and `>>>>>>>` lines and replaced the `=======` line with one empty line. `git diff --numstat` against each side then shows +N −0, so both sides are whole: +35/+35, then +76/+70, then +17/+146.
  - **The map:** both list lines kept, in sorted order (`test_ac5_floor1.py`, then `test_ac5_model_down.py`). Both migration rows kept.
  - `test_migrations.py` and `PROVISIONAL_SETTINGS.md` merged cleanly. As door 5112's A2 predicted, that left two `"0129"` keys in `ALLOWED_WEAKENINGS`.
- **The re-key (commit 4). Every byte I moved:**
  - I renamed the file with `git mv` from `db/migrations/0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql` to `0130_…`.
  - In that file, two edits:
    - Line 1, `-- 0129_a_card_landed…sql —` became `-- 0130_…`.
    - The self-record, `VALUES ('0129', …)` became `VALUES ('0130', …)`.
  - In `test_migrations.py`, two edits:
    - The comment's first line, `# 0129 re-states the same view…`, became `# 0130 …`.
    - The key `"0129": ["CREATE OR REPLACE VIEW"],` became `"0130": …`.
  - In `ARCHITECTURE_MAP.md`, the row `| \`0129_a_card_landed…\` |` became `0130_…`.
  - Diffstat: 3 files, +5 −5.
  - **Left unmoved, and a landing must move them:**
    - The migration header's provisional paragraph (lines 4–10).
    - The register entry's prose `"0129"`.
    - The comment line `# entry with its migration if another 0129 lands first.`
    - **One that door 5112's A2 list does not name:** the view's own `COMMENT ON VIEW` text at line 124, `'Since 0129 (ruling 264), …'`. That is product metadata, stored in the database.
- **`git diff --stat -M 659efeedd..HEAD`:** 17 files, +6479 −50.
  - `worker.py` +424 −…, `pipeline.py` 38, `walk.py` 12.
  - `db_util.py` 8, `test_migrations.py` +12, `stranger_sources.json` 2.
  - The 0130 migration +131.
  - Three test modules (+913, +340, +214).
  - `evals/ac5_campaign.py` +1215.
  - The first run's three evidence files.
  - `CHECKER_CHANGES` +128, `PROVISIONAL_SETTINGS` +19, map +4.

## 2. The tree is sound
Each command ran alone, from the clone, through `inclone.py` (Python's `os.chdir` then exec, so nothing runs if the chdir fails), with `SPINE_TEST_WORKER=5114 PYTHONDONTWRITEBYTECODE=1`. Python 3.14.3.

| check | result |
|---|---|
| `python3 -m unittest packages.spine.tests.test_migrations` | `Ran 10 tests in 0.452s` OK |
| `test_ac5_floor1` | `Ran 14 tests in 156.164s` OK |
| `test_lep_landing_floor` | `Ran 2 tests in 17.800s` OK |
| `test_triage` | `Ran 19 tests in 17.535s` OK |
| `test_pipeline` | `Ran 82 tests in 71.570s` OK |
| `tools/archmap.py --check` | exit 1, the map is stale (see below) |
| apply harness, wrapper `apply_5114.py`, container `spine-scratch-pg-5114` | exit 0 |

- **Why I dropped `-P` for the tests:** `python3 -P -m unittest` cannot import `packages` (it drops the working directory from the path). The shard runner itself uses `sys.executable -m unittest` with `cwd=ROOT` (`evals/statespec_shards.py:354-355`).
- **The stale map:** it differs from regeneration on exactly two count lines. I regenerated to scratch only (`archmap-regen.md`) and diffed:
  - `**164 files** … 155 match` should read `**167 files** … 158`.
  - `**129 migrations**` should read `**130 migrations**`.
  - Every list line and every migration row equals regeneration. The two lines are a merge artifact: three branches each bumped the same count line from one base. I did not regenerate the committed map.
- **The apply harness:** 130 `• applied` lines, among them:
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
  - `• applied 0130_a_card_landed_for_low_confidence_language_keeps_its_floor.sql · sha reconciled 17f20d06cd88…`
  - `• 0113: card_deadline floors gated (true) and honors the guard ungated (false) — the widened §5.1a(iv) law holds live`
  - It ended `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`, and removed its own container.

## 3. The paid-run check: no paid or network model call, no image pull
I read `evals/ac5_campaign.py` whole.
- **The mind is a stub.** It is `FaultDouble` (`:268-303`), passed as `call=` to `W.Understanding` inside `worker_main` (`:356-361`). That calls `W.run_forever(..., understanding=mind, ...)` directly.
- **The real client is never built on this path.** It is built only in `assemble_understanding`. Its one caller is `worker.main` (`worker.py:2797`), which the campaign never calls. `run_forever` (`worker.py:2642-2649`) only adds `connect`.
- **No key is read.** The campaign file never mentions `ANTHROPIC_API_KEY`. The worker's key read (`worker.py:2352`) lives on the `assemble_understanding` path.
- **The calendar seam is stubbed:** `_window` returns `"business_hours"` (`:306-308`).
- **Preload uses an in-process lambda** (`:830-836`).
- **Dispatch, terminal and the other adapter organs report `unconfigured`** with no adapter, signer or CA (`worker.py:2074-2091`). The record's own `model.serving` reads "FaultDouble at the pipeline call seam, inside the worker process; no provider, no network".
- **One image.** `pgvector/pgvector:pg18` (`db_util.py:10`) was already local (`docker image ls`: `2ba9ca5f2e7d`), so no pull happened. The record's `image_id` is `sha256:2ba9ca5f2e7daa0f…`, the same as the first run's. The box is `--cpus 2 --memory 8g` (`db_util.py:54`, `start_db(limits=True)`).

## 4. Host readings and the run
- **The gate:** `gate_and_run.py` took pairs of `uptime` readings 60 s apart, a new pair every 5 min, and started only when both 1-minute averages were ≤ 8. `sysctl -n hw.ncpu` = 10. All readings, 1-minute / 5-minute / 15-minute averages:
  - Before the gate: 12:55:26 14.10/12.16/11.03; 13:04:30 9.01/8.24/9.27.
  - pair1: 13:10:10 8.12/8.40/9.05; 13:11:10 7.62/8.04/8.87 (not quiet).
  - pair2: 13:15:10 7.76/7.40/8.33; 13:16:10 8.03/7.41/8.26 (not quiet).
  - pair3: 13:20:10 11.48/9.15/8.75; 13:21:10 12.94/9.99/9.10.
  - pair4: 13:25:10 9.32/10.09/9.41; 13:26:10 8.74/9.71/9.31.
  - pair5: 13:30:10 5.86/7.91/8.62; 13:31:10 6.29/7.72/8.50. QUIET, after waiting 1260 s.
- **The run:** `python3 -P evals/ac5_campaign.py --seed 5025 --out <scratchpad>/ac5-rerun/out`, from the clone, with `SPINE_TEST_WORKER=5114`. That is FULL mode, the same mode and seed as the committed record.
  - Uptime at FULL-START, 13:31:10: 6.29/7.72/8.50. At FULL-END, 15:29:53: 6.36/7.19/8.72.
  - Exit 0.
  - stdout and stderr, whole, are in `out/stdout.txt` (291 bytes, the verdict line only).
- **Readings I took during the run:**
  - 14:35:04 20.61/24.67/17.91, and 14:35:26 16.90/23.53/17.66. Both during run 1's untimed warm-up, just after the wake below.
  - 15:16:33 8.62/11.73/11.87, inside run 2's timed phase. That 5-minute average is above 10 CPUs.
- **The host slept mid-campaign (`pmset -g log`):**
  - It entered "Clamshell Sleep" at 14:03:56 and woke fully ("lid … HID Activity") at 14:29:41. In between there were seven short DarkWakes, about 109 s in all.
  - Run 1 started at 08:32:45Z (14:02:45 IST), so its start-up, preload and warm-up spanned the sleep. Its first provider call (warm-up) was at 14:06:31, during a dark wake.
  - **Measured:** 0 of 600 timed rows were received or observed inside 08:33:56Z–08:59:41Z (`compare.py` over the rows). Run 1's first timed receipt was 09:07:44Z (14:37:44 IST), 8 minutes after the wake.
  - The gate's monotonic wall was 5708.4 s, against 7123 s by the wall clock. The 1414.6 s difference is the sleep.
  - At 14:36:02 the container's clock sat between two host clock reads 0.23 s apart.
  - No sleep was logged after 14:29:41 through the end.
- **Cleanup:** `stop_db` removed `spine-intake-test-pg-5114`, and the apply harness removed `spine-scratch-pg-5114`. `docker ps -a` at 15:31:25 shows only two containers exited 4 weeks ago (`-1019`, `-732`), not mine. `pgrep -fl ac5_campaign` printed nothing (exit 1). The instrument's temporary directory is gone.

## 5. The record
- **The verdict line, verbatim:** `GREEN · /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/ac5-rerun/out/ac5-full-20261013T080111.json · sha256 76c0d282b0a0a86621d44cde3f2de52503a4c7561f773d39501ef66794ebbc67`
  - `shasum -a 256` gives the same value.
  - The rows file `ac5-full-20261013T080111.submissions.jsonl` hashes to `14b809a107cb08aa53051fb2ed1676297db55d6e3350dcb13d019217a1cd0248`, equal to the record's `artifacts` entry.
- **Top level:** verdict GREEN, `graded_run` 1, seed 5025. Config full: 3 runs, `warmup_s` 600, preload 1000, mode A refusal 20 / 5xx 20 / extreme latency 60, mode B open 80 / half-open 20.
- **Per run.** Latency is observed-actionable minus the sealed receipt; p95 is nearest-rank.

| run | UTC span | duration | mode A: within / max / p95 | mode B: within / max / p95 | lost, over, inverted, unadmitted, mismatched | reasons |
|---|---|---|---|---|---|---|
| 0 | 08:01:11–08:32:44 | 31 min 33 s | 100/100, 4.619741 s, 4.603745 s | 100/100, 4.606425 s, 4.592982 s | all `[]` | `[]` |
| 1 | 08:32:45–09:28:12 | 55 min 28 s wall (includes the sleep) | 100/100, 4.631174 s, 4.593715 s | 100/100, 4.607823 s, 4.592085 s | all `[]` | `[]` |
| 2 | 09:28:13–09:59:52 | 31 min 39 s | 100/100, 4.62302 s, 4.589422 s | 100/100, 4.602832 s, 4.581752 s | all `[]` | `[]` |

  - **Every run alike:**
    - preloaded 1000, created 429, admitted 429, `not_admitted` `[]`
    - truncated pages 0, `harness_errors` `[]`, worker `beats_with_errors` 0
    - mode B priming 0, 20 episodes
    - histograms: A has 40 in [0.5, 1.0) and 60 in [4.5, 5.0); B has 80 in [0.0, 0.5) and 20 in [4.5, 5.0)
  - **Observer polls:** 26,676, 27,412 and 27,717.
- **The pins block,** the record's `database_host_config`. This is the instrument's six-field, unit-converted subset of `docker inspect`'s HostConfig (`_pins`, `ac5_campaign.py:520-528`), not the HostConfig verbatim. The same in all 3 runs:
  - `cpus` 2.0, `memory_gib` 8.0, `memory_swap_gib` 16.0
  - `cpu_quota` 0, `cpu_period` 0, `cpuset_cpus` ''
  - I could not re-inspect: the container was removed by design.
- **The host block:**
  - cpus 10, `docker_vm_cpus` 10, `docker_vm_memory_gib` 15.35, platform `macOS-26.6.2-arm64-arm-64bit-Mach-O`
  - `unpinned`: api (uvicorn), worker, generator, observer
  - Load at the run boundaries: 6.29 at start, then 7.98, 6.59, and 6.36 at end. `other_containers_running` 0 at every boundary. The first run had 5.
- **The environment:**
  - `code_sha` `19131764ed62…`. Schema: 130 migrations applied, latest `0130`, `migration_files_sha256` `53d0f503…`.
  - `worker_interval_s` 0, `pace_s` 3.2, `poll_s` 0.05.
  - Budgets: `card_landing_seconds` 4.5, `first_progress_seconds` 6.0. Breaker: window 10, rate 0.5, minimum samples 4, open 30 s, latency 20000 ms.
  - The artifact hashes equal the tips' blobs (`git show <tip>:<file> | shasum`):
    - `worker.py` `3748849b…` and `pipeline.py` `e0da205f…` = `742552a29`; `walk.py` is byte-equal too.
    - `ac5_campaign.py` `160d70d0…` and `db_util.py` `925cdee7…` = `ffa1b9009`.
    - `queue.py` `47af3756…` = `659efeedd`.

## 6. Against the committed first run
Same instrument, same seed and mode. Both measured with my `compare.py`; the first run's figures reproduce 5091's table.
- **First run, recalled:**
  - Sha `b11f034c…`, rows `870e32f7…`, the same in the clone. RED; the three runs read 50/51/50 of 100 within for mode A; maximum 18.05/17.75/21.55 s.
  - Its reasons:
    - Run 0: `mode_a: 50 over 5.0 s`, `mode_a: 11 priority card(s) behind an earlier ordinary one`, `mode_b: 1 priority card(s) behind an earlier ordinary one`.
    - Run 1: `mode_a: 49 over`, `mode_a: 5 … behind`, `mode_b: 2 over`, `mode_b: 3 … behind`.
    - Run 2: `mode_a: 50 over`, `mode_a: 7 … behind`, `mode_b: 5 over`, `mode_b: 5 … behind`.
- **Mechanism 1, the queue behind each card's U1 tail.** It is gone by these measurements, all over the 36 extreme-latency episodes:

| quantity | first run | this run |
|---|---|---|
| mean latency, positions 1→5 | 4.83 / 8.10 / 11.19 / 14.49 / 17.52 s | 4.568 / 4.568 / 4.566 / 4.566 / 4.568 s |
| range | 4.565–21.554 s | 4.517–4.631 s |
| over 5.0 s, positions 1→5 | 5 / 36 / 36 / 36 / 36 | 0 at every position |
| gap between consecutive landings (n = 144) | min 6.067, median 6.303, max 8.968 s | min 3.137, median 3.204, max 3.285 s (the 3.2 s arrival pace) |

- **The margin (C5).** Record latency minus 4.5, on the 240 deadline-landed cards, measures receipt to arm plus the landing:
  - First run: median 3.659, max 16.890 s. This run: median 0.005, max 0.019, min −0.007 s. A landing transaction can therefore start about 7 ms before receipt + 4.5 s by the database clock.
  - Observed minus record (commit plus poll): first run median 0.060, max 0.348 s; this run median 0.054, max 0.126 s.
  - Half-open probes: first run 4.640–5.502 s, 7 of 60 over. This run 4.526–4.608 s, 0 over.
- **Per shape, this run:**
  - extreme latency (n=180): max 4.631 s
  - half-open (n=60): max 4.608 s
  - 5xx: max 0.890 s
  - refusal: max 0.693 s
  - open breaker (n=240): max 0.344 s
  - Every planned shape was realised as intended (0 mismatched).
- **Mechanism 2, ordering.** Inverted 0 in every run and mode, against 32 in the first run (mode A 11+5+7, mode B 1+3+5). This run has 31 LEP cards landed on their card deadline (the first had 32).
  - **Attribution is not established.** This one combined run cannot split the effect between AC5-ORDER-1's migration (0130 here) and the cure. 5091 predicted the cure alone would leave 32 inverted (§4), but that is reasoning, not measured.
- **Anything worse:** I found nothing worse in the measured quantities. Headroom under the 5.0 s floor is thin: the worst card was 4.631 s, 0.369 s under.

## What I could not verify
- **The sleep, and whether run 1 counts.** Whether the sleep during run 1's untimed start-up and warm-up left that run's timed phases in a state unlike runs 0 and 2 is not established. The rule is the worst complete run is graded, and the graded run is run 1. Without it, the worst run is run 2 (max 4.62302 s), still GREEN on every clause. Whether run 1 counts, or a clean re-run is owed, is the hand's call. A re-run is about 95 minutes plus the host gate; I have not done one.
- **Host load.** The instrument records load only at run boundaries. My 15:16:33 reading had a 5-minute average of 11.73 during run 2's timed phase.
- **Whether a real landing produces these bytes.** Records, register numbers, the map regeneration, the un-moved `"0129"` texts (including `COMMENT ON VIEW` line 124), and anything landing in between would differ. Nor whether `origin/main` has moved past `659efeedd`: I did not fetch.
- **The shipped worker cadence.** The campaign runs the worker at `--interval 0`. The shipped worker's cadence (`BEAT_SECONDS`, PS-106's pickup between beats) is not measured.
- **The ratified box.** The API, worker and generator run unpinned on the host.
- **Not exercised by this instrument:** bursts, the probe-queue production case, and the maker's "9.5 s worst case".
- **The pins block** was not re-inspected after the run.
- **My own token cost** is unmeasured.

## Disclosures
- **Slip:** one read-only grep command began with `cd /dev/null 2>/dev/null;`, a `cd` in a chain. The `cd` fails, because the target is not a directory, and the grep used absolute paths. Nothing ran in a wrong tree.
- **H moved under me.** H's HEAD moved during my run, from `ef1f1508c` to `29154a268` ("records: the clean milestone…"), and its porcelain is now empty. That was the hand's doing, not mine. The three branch tips and H's `origin/main` are unchanged.
- **Files I wrote, all in `<scratchpad>/ac5-rerun/`:**
  - `clone/` (with the four scratch commits)
  - scripts: `inclone.py`, `apply_5114.py`, `gate_and_run.py`, `compare.py`
  - logs: `t-*.txt` (the step-2 logs), `archmap-regen.md`, `host-readings.txt`
  - `out/`: the record, the rows file and `stdout.txt`

## Cost, for the hand
- **The whole session:** 12:55:26 → 15:32:21 IST, about 2 h 37 min.
- **Building the tree and proving it sound:** about 13 minutes (12:58 → 13:08:09).
- **Waiting for a quiet host:** 1260 s (21 min), 13:10:10 → 13:31:10.
- **The FULL campaign:** 1 h 58 min 43 s wall, 13:31:10 → 15:29:53. About 23.6 min of it the host was asleep; the monotonic clock counts 5708.4 s (95 min 8 s).

The record: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/ac5-rerun/out/ac5-full-20261013T080111.json`
