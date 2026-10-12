*Saved verbatim by the orchestrating hand from worker 5025's final SubagentHandback message (M-AC5, the model-down campaign on claude/ac5-model-down-5025; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:48 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5025 — AC-5 model-down campaign. Final report. Clock: `date` reads Mon Oct 12 05:45:36 IST 2026.

## 0. State, measured first, as the coordinator asked (both messages)
- `date` at the second resume: Mon Oct 12 05:35:35 IST 2026. HEAD was `fb8772785`. `git status --porcelain` showed two untracked files: `evidence/ac5/ac5-full-20261011T191605.json` and `.submissions.jsonl`. `docker ps -a`: no container named 5025. No `ac5_campaign` process running.
- **Both of your premises were wrong when I measured them. Nothing was lost.**
  - **First message ("terminated at test_pipeline").** test_pipeline had already passed on `8a24b0a3a` (`Ran 82 tests in 74.684s` / `OK`). The limit fell while the first full campaign was running in the background. That campaign ran to its end (`end 2026-10-11T16:09:37Z`) and wrote its record.
  - **Second message ("that run died mid-flight").** The scratch log `full2.log` says `RED · …/ac5-full-20261011T191605.json · sha256 b11f034c…`, then `exit=1`, then `end 2026-10-11T21:00:11Z`. `exit=1` is the runner's exit code for a RED verdict, not a crash. The record files are stamped 02:30 IST.
- What was done at each break:
  - At the first break: `12ba93369` and `8a24b0a3a` were committed.
  - After it I found a defect: the first record held three load averages with ten-digit fractions, and the person-data register refused it. I moved that record out of the tree, fixed the writer (`f3006617f`), committed the evidence README (`fb8772785`) and re-ran the whole campaign.
  - At the second break that re-run had already finished. All that remained was to commit its record and re-run the modules. That is now done (§3).

## 1. Built on
`a2eed0dfb`. Branch `claude/ac5-model-down-5025` in worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac5-model-down-5025`.

## 2. Files changed (a2eed0dfb..c5df50611)
`+/-` lines from `git diff --numstat`; `wc -l` at the tip; sha256 first 16 hex.

| file | +/- | lines | sha256 |
|---|---|---|---|
| evals/ac5_campaign.py | +1190/-0 | 1190 | 75ed8656838132fd |
| packages/spine/tests/test_ac5_model_down.py | +296/-0 | 296 | 1fc05cc7721b3d69 |
| packages/spine/tests/db_util.py | +7/-1 | 88 | 925cdee7d794d1c8 |
| ARCHITECTURE_MAP.md (regenerated) | +2/-1 | 1619 | 8255e9b6ec11d8d0 |
| evidence/ac5/README.md | +23/-0 | 23 | e581b1cadb4f75a5 |
| evidence/ac5/ac5-full-20261011T191605.json | +2401/-0 | 2401 | b11f034cc55f6467 |
| evidence/ac5/ac5-full-20261011T191605.submissions.jsonl | +600/-0 | 600 | 870e32f782c89082 |

Commits, oldest first:
- `12ba93369` — the engine, the smoke and the pin.
- `8a24b0a3a` — the warm-up is cleared once a minute; inversions carry their evidence.
- `f3006617f` — the record writer rounds every float.
- `fb8772785` — the evidence README.
- `1ba162fed` — no ten-digit run left in the witness's own source.
- `c5df50611` — the run record.

## 3. Module table (all on the tip c5df50611, one module per shell call, SPINE_TEST_WORKER=5025)
| run | verbatim result |
|---|---|
| test_ac5_model_down | `Ran 12 tests in 153.479s` / `OK` |
| test_pipeline | `Ran 82 tests in 89.890s` / `OK` |
| test_console | `Ran 54 tests in 36.489s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 31.001s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 49.945s` / `OK` |
| test_fictional_register | `Ran 13 tests in 13.490s` / `OK` |
| tools/archmap.py --check | exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| full campaign `python3 -P evals/ac5_campaign.py` | `RED · …/evidence/ac5/ac5-full-20261011T191605.json · sha256 b11f034cc55f64675875a44fef6eecef2846afd20148e71bcdfed6d23be2fc6d`, `exit=1`; wall 6246 s, from 19:16:05Z to 21:00:11Z |

Containers named 5025 at the end: `0`.

## 4. What the full campaign measured
- **Record:** `evidence/ac5/ac5-full-20261011T191605.json`. It names `code_sha fb8772785…`, `code_dirty []`, and the raw-rows file with sha256 `870e32f7…`.
- **Verdict: RED.** The graded run is run 2, the worst of three.
- **Clean on every count:** 600 of 600 receipts became actionable; 0 lost; 0 unadmitted; every planned shape was realized; 0 truncated queue pages; 0 worker beat errors; 0 harness errors. Preload was 1000 cards against at most 429 created per run. The database pins took (cpus 2.0, memory_gib 8.0).

| run | mode A within 5.0 s · max · p95 · inverted | mode B within 5.0 s · max · p95 · inverted |
|---|---|---|
| 0 | 50/100 · 18.048 s · 17.020 s · 11 | 100/100 · 4.966 s · 4.825 s · 1 |
| 1 | 51/100 · 17.748 s · 17.424 s · 5 | 98/100 · 5.139 s · 4.811 s · 3 |
| 2 | 50/100 · 21.554 s · 18.122 s · 7 | 95/100 · 5.502 s · 4.930 s · 5 |

**Mechanism 1 — the 5.0 s floor.**
- In every extreme-latency episode, every card after the first went over 5.0 s: 144 of 144 over three runs.
- The first card of each episode stayed within the floor in 31 of 36 episodes (4.565–5.788 s).
- Cause: the worker runs one pass at a time (`worker._understand`). After a card lands at `card_landing_seconds` 4.5, its pass keeps waiting on U1 until the first-progress budget runs out at 6.0 s (`pipeline._land_the_card`, then the re-await). The next card waits behind that.
- The other shapes all stayed within the floor: refusal and 5xx 120 of 120 (max 2.153 s), open breaker 240 of 240 (max 1.241 s).
- Half-open probe cards: 7 of 60 over (max 5.502 s).

**Mechanism 2 — ordering inversion.**
- Every low-confidence-language (LEP) card that landed on the card deadline was inverted: 32 of 32. Until its pass sealed `pipeline_degraded`, it sat behind an earlier ordinary card.
- Cause: `understand.card_landed` does not feed `card_triage_signals.degraded`. Migration 0114's header says it was "deliberately not widened".
- No tripwire card (27 landed on the deadline) and no card on any other path was inverted.
- **This collides with a recorded design (0114) and with the ratified "zero ordering inversion". It is a fork for the founder, not a fix for a maker.**

**Caveats.**
- The host was shared: 5 other containers ran throughout, and load average rose to 27–32.
- The API, the worker and the generator ran unpinned.
- Whether the probe-card and first-card overruns are load-driven is not established.
- Instrument margin: observed latency minus recorded latency is at most 0.348 s. Grading uses the observed figure, which is the upper bound.

**The first full record (not committed).** It ran on `8a24b0a3a`, 14:21:56Z to 16:09:37Z, sha256 `a99e847bb4df150c`. It is held at `<scratchpad>/5025/first-record/`. It agrees with the committed record: RED on the same two clauses, 144/144 later onset cards over, 46/46 LEP cards on the deadline inverted.

## 5. Red first (each witness bitten by a sabotage)
- **Pin.**
  - Before `limits` existed: `Ran 2 tests in 0.001s` / `FAILED (errors=1)` (TypeError).
  - After: `Ran 2 tests in 0.000s` / `OK`.
  - Sabotage, the pin applied to every start: `FAILED (failures=1)` on `test_the_default_start_carries_no_pin`.
- **Four detectors in one run.** S1 the onset gate never refuses; S2 loss not counted; S3 inversion never recorded; S4 the per-card floor removed; plus S6 below. Result: `Ran 10 tests in 158.022s` / `FAILED (failures=6)`.
  - PREOPENED: `OnsetRuleViolation not raised`. DROPPED: `'r0-3' not found in []`. LATE: `'r0-3' not found in []`. REORDERED: `'r0-10' not found in []`.
  - The two other failures were knock-on effects, and I hardened the test for each. 25 != 20 came from S1 posting timed cards into the refused episode; the test now excludes that episode. 1 != 5 came from S6's negative latencies falling outside the histogram; the histogram is now total.
- **S6 alone** (latency measured from the generator's acknowledgement instead of the sealed receipt): `Ran 10 tests in 149.076s` / `FAILED (failures=20)`, every failure in the receipt-moment test.
- **Rounding.**
  - Before `render` existed: `FAILED (errors=1)`.
  - With the rounding removed: `FAILED (failures=1)`, both times (the first version used literal floats, the cured one arithmetic floats).
  - Clean: `OK`.
- **Disclosure:** the onset, loss, inversion, floor and receipt-moment witnesses were written after the first draft of the engine. Their red was shown by sabotage, not by writing them before the code.

## 6. What the brief asked that I did not do, and why
- **The worker and API are not under `--cpus 2 --memory 8g`.** The only local image is PostgreSQL's, and building THE ONE IMAGE needs network. Marked `ponytail:` in the code.
- **No kernel-level network profile.** The one-bar link is emulated at the application boundary, on the provider double and on the generator's client. Marked `ponytail:`.
- **The real wire client is not exercised.** The double sits at the `call` seam and raises the client's own exception classes.
- **Mode-A episodes start from a cleared breaker.** The harness clears the breaker row; a healthy group then fills the window and the onset gate measures it before failure begins. Natural recovery would take about 180 s per episode. Disclosed and marked `ponytail:`.
- **The shipped worker interval was not measured.** The campaign runs the worker at `--interval 0`. At the shipped 30 s beat the floor cannot be met from receipt; that is reasoning from the code, not a measurement.
- **The smoke does not assert the floor or the inversion clause.** It computes and prints them only, because asserting an unruled product finding would block every landing. It does assert zero silent loss.
- **No CHECKER_CHANGES entry.** `db_util`'s optional `limits` parameter is a fixture change and moves no check's teeth. That is my judgment; please confirm it.
- **Nothing pushed, no pull request.** The brief says local only.
- **Gate cost:** the smoke adds about 143–153 s to one statespec shard (measured locally).

## 7. Disclosures
- **A `cd` in a command chain.** One early read-only command used `cd /tmp && …` to print the ratify bases. Nothing was written.
- **Commit trailers.** I used the brief's trailers, which name Claude Fable 5.1. The maker is Opus 5.5, and the harness asked for different lines.
- **A phone-shaped number in a commit message.** `f3006617f`'s message contains a load-average float of the shape the person-data register refuses. History is append-only, so I did not amend it. Check 5 reads only the net diff, which is clean. Whether a landing message carries that text is the hand's call.
- **Two tracked files the register refuses, at two commits.** At `f3006617f` and `fb8772785`, `evals/ac5_campaign.py` and `test_ac5_model_down.py` held literals of that shape. I had not re-run the register after `f3006617f`; I caught it when staging the record, and `1ba162fed` cured it.
- **Two orphaned processes, once.** I named a class attribute `run`, which clashed with `TestCase.run` and aborted unittest before teardown. That left two of my own processes and my container behind. I stopped them by PID (`kill 39951 39952`, no pkill), removed the container, and added a watchdog so a child exits when its parent dies.

## 8. Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-model-down-5025 revert --no-edit c5df50611 1ba162fed fb8772785 f3006617f 8a24b0a3a 12ba93369`

## 9. Branch
`claude/ac5-model-down-5025` at `c5df50611e06d1b8bb98e49401436f86166a7d56`. Committed locally, not pushed, as the brief requires.
