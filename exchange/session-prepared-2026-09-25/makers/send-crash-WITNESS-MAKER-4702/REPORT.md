*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4702's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4702 — send-crash recovery's witnesses, committed red (G-A10-a; plan v3; PR-129, PR-134, PR-136, PR-137)

My definition pins xhigh effort. The founder asked for high. I ran as defined.

## Summary
The witnesses are built. One commit on my own branch adds one class, `SendCrashRecovery`, and its module-level apparatus to one file. Nothing was pushed and no pull request was opened.

On the pinned base every witness fails at the first assertion its docstring names. None errors, and nothing I started outlives a run.

I made three changes beyond the plan's text, each explained below:
- **Test order:** I-1 is named to sort last.
- **Wider cleanup:** each witness's cleanup also uses the incumbent sweep and resume, not only the withdraw route.
- **A conditional wait:** a report waits when the campus's admission window is full.

Without them, the plan's campus-wide precondition cannot hold before the build for every witness.

## Basis
- **Base pinned:** `1be34465a26686865a02027b66069b2bfc4de706`.
- **W2's HEAD when I began:** the same sha. The first command, `git -C "<W2>" merge-base --is-ancestor 1be34465… HEAD`, gave `exit=0`.
- **W2 at the end:** `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`. It moved forward only:
  - the ancestor check still gives `ancestor-exit=0`;
  - the two new commits are `a2a0b71e` and `0425c9f9`, both test-only by their subjects;
  - `git diff --stat` over `test_send_deferral.py`, `notify/` and `worker.py` printed nothing.
- I never edited W2 and ran nothing from it. My only git commands against W2 were the brief's ancestor check, the brief's `worktree add`, and read-only `rev-parse`, `log` and `diff`.
- **WT:** `~/Work/.libration-platform-worktrees/gh-send-crash-witness-4702`
- **Branch:** `claude/gh-send-crash-witness-4702`
- **Tip:** `55a1000cae07b2b794e26698f1da4c1047ecf867`, tree `d323321071a6715352ecc477e4441dbb76acf77a`, parent `1be34465`. Not pushed, per the brief, so there is no pushed sha.

## The file changed (the only one)
| path | lines | numstat | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/tests/test_send_deferral.py` | 328 → 1783 | `1455	0` | base `2a62540af35484b1` → tip `d39581d62aa17456` |

- **One hunk only:** `@@ -326,0 +327,1455 @@`.
- **Nothing removed:** `git diff … | grep -c '^-[^-]'` → `0`.
- **Nothing above changed:** the first 326 lines hash `3b21df2988ac2ea9` at both base and tip. The base's last two lines (`if __name__ == "__main__":` / `unittest.main()`) are still the file's last two lines.
- **Not touched:** none of the fourteen files bound by `tools/stranger_sources.json`, the JSON itself, or any sealed file.

## The witnesses
Final bytes, command `SPINE_TEST_WORKER=4702 python3 -B -m unittest -v --durations 0 packages.spine.tests.test_send_deferral.SendCrashRecovery`. Summary: `Ran 10 tests in 79.006s` / `FAILED (failures=10)`, `real 79.83`, exit 1. Of the 10 tests, 10 are `FAIL:` and 0 are `ERROR:`.

| witness | failure mode | first red as run | sabotage as designed |
|---|---|---|---|
| W1, end to end | a stranded `dispatching` notice never activates; a `sending` row never reaches an honest state; recovery re-sends; the sweep takes a young row; the operator is not shown the unknown | `FAIL: test_W1_a_SEND_CRASH_recovered_ONCE_and_a_STRANGER_verifies_it (…)` / `AssertionError: 'dispatching' != 'notice_active'` at (d) | remove the `activate_stranded` call. The cookieless 401 is a carved-out security refusal and its σ is not counted. |
| I-1 | a dead claimant's item stays `claimed` for ever; a post-fence strand stays `executed` for ever | `FAIL: test_the_DEAD_CLAIMANT_and_the_POST_FENCE_STRAND_are_each_SENT_ONCE_I_1 (…)` / `AssertionError: Lists differ: [] != [('loop-okafor', '1ce2fd0d-375d-4227-a52e-[119 chars]e6')]` | remove the reaper's claimed arm |
| I-B1a | a claimant past its fence dispatches over a `pending` item | `FAIL: test_I_B1a_a_STALE_CLAIMANT_woken_after_a_RESET_MINTS_NOTHING (…)` / `AssertionError: False is not true : (1) Y never reached a claim: …` | delete the claimant's lock statement: red at "approved with zero rows" |
| I-B1b | a reset over a held claimant; a healthy beat waits on a stalled claimant's lock | `FAIL: test_I_B1b_the_REAPER_never_WAITS_and_never_RESETS_a_HELD_item (…)` / `AssertionError: 0 not greater than or equal to 1 : (2) the reaper did not count the held item as contended: …` | remove `SKIP LOCKED` from statement 1: red at (1). This is the only σ; PR-137 A6 dropped the second. |
| I-B1c | the claimant commits between statements 0 and 1, and the reset lands over the dispatched notice | `FAIL: test_I_B1c_STATEMENT_2_spares_a_DISPATCHED_notice (…)` / `AssertionError: False is not true : (1) Y never listed the item and opened its per-item transaction: …` | σ-B1-3, drop statement 2: red at (2) |
| I-B1d | a claimant waits without bound on a reaper holding its item | `FAIL: test_I_B1d_the_CLAIMANT_never_WAITS (…)` / `AssertionError: False is not true : (1) Y never reached its statement 2 holding the item: …` | remove `SKIP LOCKED` from the claimant's lock: red at (2) |
| I-B2 (S1–S6, the population) | the reset takes an item it must spare | `FAIL: test_I_B2_the_GUARD_spares_EVERY_PAST_SEND (…)` / `AssertionError: {} != {'loop-okafor': 'gateway_accepted', 'loop-[90 chars]sed'}` (S2 re-sent) | one per assertion class, as the plan lists them: `n.state='approved'` → S1; notice and rows legs → D1–D3; lease → S4; revocation clause → S3; its "no live token" half → S5; expiry clause → S6 |
| I-R (with Q, the expired case) | a retried or expired approved send is shown nowhere; a draft's live arm is listed | `FAIL: test_I_R_the_READ_shows_what_only_a_HUMAN_can_end (…)` / `AssertionError: Tuples differ: ('executed', 0) != ('executed', 1)` (E after b4) | drop `executed` from the read's rail states → E; drop the expiry arm → Q; drop `n.state='approved'` → C |
| I-2 | a second worker's sweep fails its beat or seals twice | `FAIL: test_I_2_TWO_WORKERS_sweep_ONE_ROW_once (…)` / `AssertionError: 0 != 1 : the stale row was not swept exactly once across two workers` | remove the per-row `except EpochStale` in `mark_ambiguous` |
| A5 | a failing recovery step stops fresh sends | `FAIL: test_A5_a_FAILING_RECOVERY_STEP_leaves_the_DRAIN_running (…)` / `AssertionError: 'reap: RuntimeError: fictional fault' not found in '' : …` | let a step's exception propagate out of `_recover_sends`: "sent" goes red |

Every `(…)` is the dotted id `packages.spine.tests.test_send_deferral.SendCrashRecovery.<name>`, verbatim in the log.

Declared, not witnessed, with a comment where a reader would look for the missing test:
- **σ-B1-2, the merged statement:** comment above I-B1c, citing the door's measured B6.
- **The subsumed legs:** comment above I-B2. They are `_EXECUTED_STRAND`'s rows leg alone, and its own `o.state = 'executed'`.

**Green at birth:** none.

## THE INTERFACE AS WITNESSED (choices the plan does not fix; test, line in the tip file)
1. **The claimant's refusal (I-B1a 1088–1091, I-B1d 1319–1321; helper `_refusals` at 874):**
   - it must sit under the drain entry's `"refused"` key, i.e. an `EpochStale`, not `"error"`;
   - its sentence must contain the outbox id;
   - it must contain PR-137's whole phrase `returned to re-validation, or held by another process at this moment; this dispatch mints nothing`.

   The plan's INTERFACE section quotes only the last clause; its §1.3 and PR-137 give the whole phrase, which is what I assert.
2. **The read's entries carry exactly the interface fields, no more:** `refused` == `RAIL_REFUSED` (I-R 1588); `unknown` == `RAIL_UNKNOWN` (W1 1695).
3. **ID format:** the read's `card_id` and `notice_id` are the canonical UUID strings the console routes return (I-R 1590; W1's filter).
4. **I-R's `refused` list is exact:** after b6 it holds P, E and Q and nothing else (1579–1584); after the three withdrawals it holds none of them (1598).
5. **W1's `unknown`:** exactly one entry for its notice, `("sms", 1)` (1693).
6. **I-B1d:** the reaper's own beat reports `recovered.executed_strands == 1` (1333). The plan asserts only the item's state.
7. **W1's beat 2:** `errors == {}` (1676). The plan asserts this of beat 1 only.
8. **W1's verified export:** Tam's moves are exactly `[queued→sending, sending→outcome_ambiguous]` (1706). The plan says one of each.
9. **W1's detail:** `stuck in sending > {A}s`, with A = `getattr(worker, "SEND_AMBIGUOUS_AFTER_SECONDS", 60)` (1667, 1678).
10. **I-B1c:** after statement 0 lists X's item, the next top-level BEGIN on Y's connection is that item's per-item transaction (1219).
11. **Cleanup's dependencies:** `_end_own` relies on three things staying (575, 581):
    - `mark_ambiguous(conn, tenant_id=…, older_than_seconds=…)` keeps working with `out=` optional;
    - `resume_send` stays (plan D3);
    - the withdraw route stays.
12. **Apparatus names (mine, not product):**
    - claimants `fictional-<name>` (756), `fictional-child`, `fictional-faulted`, `fictional-a5`;
    - child exit codes 29, 41 and 31 (as the plan);
    - the constants `REACHED`, `SENT`, `MINTS_NOTHING` and the six hook texts;
    - the test method names.

## Module summaries (final bytes; sequential; one container, `spine-intake-test-pg-4702`, port 10203)
| run | result line | wall | exit |
|---|---|---|---|
| the class (red) | `Ran 10 tests in 79.006s` / `FAILED (failures=10)` | real 79.83 | 1 |
| module, as collected | `Ran 16 tests in 95.908s` / `FAILED (failures=10)`, 6 `ok` = the six `Deferral` tests, 0 `ERROR:` | real 96.49 | 1 |
| module, as a script (`python3 -B packages/spine/tests/test_send_deferral.py -v`) | `Ran 16 tests in 94.124s` / `FAILED (failures=10)`, the same 6 `ok`, 0 `ERROR:` | real 94.72 | 1 |
| `test_suite_integrity` | `Ran 6 tests in 34.618s` / `OK` | real 34.78 | 0 |
| `test_archmap` | `Ran 13 tests in 4.898s` / `OK` | real 5.02 | 0 |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | real 1.07 | 0 |
| `test_tenancy_guard` (not in the brief's list; the standing law requires it for any added SQL) | `Ran 11 tests in 16.313s` / `OK` | real 16.48 | 0 |
| module at the BASE, before any edit | `Ran 6 tests in 16.285s` / `OK` | real 16.61 | 0 |

- Earlier runs on bytes that differed only in two comment sentences and the `_refusals` key gave the same outcomes. Class: 79.03 s and 78.19 s, 10 failures, 0 errors. Module: 93.8 s and 94.1 s.
- No test was timing-flaky. Every run gave the same verdict.

## Runtime and shard
- `partition(discover(), 6)` read-only, at base and tip:
  - 153 modules both;
  - `test_send_deferral` in shard 4 both, and not in `HEAVY`;
  - modules that changed shard: `[]`; shard 4 is identical, 25 modules.
- The brief says the shard measured 545.2 s at the base. The plan cites 553.0 s from another capture. I measured neither.
- **A red run is not the green run's time.** Red, the class took 79.0 s, of which 53.2 s is I-1's admission-window wait; every other witness took ≤ 2.93 s.
- I did not measure the green class time or the shard's green time. The plan projects about 210 s added; that is not measured.

## The real waits (for the builder)
1. **W1's one real wait:** until the database's `now()` passes Tam's `updated_at` plus A (60 s), about 60 s from the child's death, bounded at 120 s. Measured under my scratch emulation (below): W1 took 63.164 s and 62.771 s.
2. **`_admitted`, the admission window:** it waits only when the campus has admitted 20 unverified reports in the trailing 60 s. The class posts 21. It waits for the oldest report to age out, bounded at 90 s.
   - It engaged in every red run at I-1: 53.115 s and 53.231 s.
   - It did not engage in the emulation runs, where W1's wait cleared the window (I-1 took 1.9 s).
   - Whether it engages on a green run is not measured.
3. **Bounds that are not waits:** children 120 s (`subprocess.run(timeout=120)`), joins 60 s, pause waits 60 s. Each ends on an observed condition: the hook's event, a thread ending, or a backend's `pg_stat_activity` lock wait.

## What I did not do, and where I departed from the plan
- **No build, push, PR, land or report file.** No product code, no bound or sealed file, nothing under `exchange/`.
- **Test order and cleanup (the class docstring says why).** The plan's precondition is campus-wide and its cleanup is withdraw-only. Before the build, three witnesses leave residue that neither can end:
  - W1 and I-2 leave a `dispatching` notice with a `sending` row;
  - I-1 leaves a `claimed` item.

  So `_end_own` also ends a witness's own residue through the incumbent `mark_ambiguous(…, 0)` and `resume_send`, run only after every thread and child has ended. I-1 is named `test_the_…_I_1` to sort last, following `test_living_loop.py`'s U11i precedent. Without this, later witnesses would fail at their preconditions instead of their named reds.
- **The admission wait (`_admitted`) is my addition.** It is a second, conditional real wait, measured above.
- **I-2's wait:** the plan writes `_until(paused, 60)`. I wrote `_until(paused or A finished, 60)`, the same form the plan uses in I-B1a, so the pre-build red lands at the named assertion instead of a 60-s bound.
- **I-B1b (1) and I-B1d (2):** each also reads the peer's backend in `pg_stat_activity`, so a sabotaged lock wait fails at once instead of at a 60-s join. The named assertion is unchanged.
- **Pause waits** use `release.wait()` with no timeout. Release comes only from the witness or its cleanup, never from a clock.
- `_health_outcomes` is not borrowed; nothing uses it.
- I did not measure the shard's green time and ran no oracle, journey, `test_living_loop` or `test_stranger`.

## Scratch validation beyond the brief (never committed)
The file is `S/4702/emulate.py`. It emulates the build's effects so my constructions and tails past each first red could run:
- incumbent `_activate` and `mark_ambiguous(60)` for W1;
- a targeted statement-3 reset of the items the plan names (S2 and S5; E; notices 1 and 2), chosen by each test's own notice order and never by the guard's predicate;
- a stub of the read built from plan §1.4's SQL.

Final-bytes run: `Ran 10 tests in 87.144s` / `FAILED (failures=8)`.
- **I-R and W1 pass whole.** W1 includes `_one_authority` plus the published verifier's GREEN over the whole campus and Tam's two moves.
- **I-B2 and I-1 pass every assertion up to the `recovered` counts,** which nothing emulates.
- The other six fail exactly as before.

This is evidence about my witnesses' fixtures only. It is not evidence of any build, and the stub read is mine, not the builder's.

## What I could not verify
- Any witness green against a real build; none exists.
- Any sabotage's red; none was applied.
- The post-first-red paths of I-B1a–d, A5 and I-2, including the lock interleavings on the real schema. The door measured shaped tables only.
- CI's Python 3.12. I ran 3.14.3 with psycopg 3.3.4.
- The suite image's minor version.
- Whether the admission wait engages on a green run.
- The green time of the class and of shard 4.

## Revert
`git -C "~/Work/.libration-platform-worktrees/gh-send-crash-witness-4702" revert --no-edit 55a1000cae07b2b794e26698f1da4c1047ecf867`

## Commands and their result lines (the rest are in the tables above)
- `git -C "<W2>" worktree add "<WT>" -b claude/gh-send-crash-witness-4702 1be34465…` → `HEAD is now at 1be34465 …`
- `git -C "<WT>" commit -q -F S/4702/commit-msg.txt` → `commit-exit=0`
- The commit message ends in one contiguous trailer paragraph:
  - `Landing-Basis: founder 2026-09-30 · PR137 send-crash recovery witnesses under live continuation`
  - `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
  - `Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>`
  - `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` — the fourth line, naming me, is disclosed.
- The body carries `Work manifest:` / `1455	0	packages/spine/tests/test_send_deferral.py`, equal to `git diff --numstat 1be34465… HEAD`.
- `shasum -a 256` of `HEAD:packages/spine/tests/test_send_deferral.py` → `d39581d62aa17456d4e7cc585c634602bf66e0d3bd4799dc5387260208f051f4`. These are the bytes every final run ran.
- The repo's pii patterns (`packages/spine/pii.py`'s EMAIL and PHONE) over my section → `emails []`, `phones [] []`.

## Slip, disclosed
Early on I ran one read-only compound command with a `cd`: `cd "$WT" && git grep … -- packages ':!packages/spine/tests'`. It is the §3.20 / E-3 shape. It changed nothing, and its search stayed inside `packages`. Every later command used `git -C` or `env -C`.

## Closure
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4702` is empty. The base run left it up, because `Deferral.tearDownClass` has no `stop_db`; every later run's borrowed `tearDownClass` removed it.
- **Processes:** no process of mine is alive. `ps … | grep -E 'test_send_deferral|sendcrash_child|4702'` gives exit 1.
- **Volumes, by id:** none added. Two ids present before are gone now: `79fb9fa9…31e` and `bd00e882…2dc`. They were other agents'; my container did not exist when I listed them, and I touched no other container.
- **WT:** clean, `git status --porcelain` empty.
- **Scratch:** only `S/4702/`.

**Path of this report:** none. The harness refuses a sub-agent's report file, so this message is the whole report. Evidence logs are in `S/4702/`, where S is the brief's scratchpad path: `red-final.log`, `module-collected-final.log`, `module-script-final.log`, `suite-integrity-final.log`, `archmap-test-final.log`, `archmap-check-final.log`, `tenancy-guard-final.log`, `base-module.log`, `emulate-final.log`, `shards-base.json`, `shards-tip.json`, `volumes-before.txt`, `volumes-after.txt`, `commit-msg.txt`, `section.py` and `emulate.py`.
