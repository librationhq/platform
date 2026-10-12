*Saved verbatim by the orchestrating hand from maker 5094's round-2c SubagentHandback message (M-AC5-FLOOR-1 round 2c on `claude/ac5-floor1-5094`, `f3f78b137..c51cfacca`: the hand's C5 reversal built — arming by base — with the stop check between cards and the doors' remaining items; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:55 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5094, round 2c on `claude/ac5-floor1-5094`, from `f3f78b137` to local tip `c51cfacca8ff74b4b24633e26e013cf2015ee7cf`. **Pushed nothing.** No fetch, no `gh`, no agents spawned, no walled path opened, no `cd` in a chain.

**Outcome:** all eight items are built, one commit each. The hand's reversal is in: a card found on `understanding` (a crash strand) is armed at pass start, and a card on `received` is armed at its receipt, landing at once when that is already past. `_understand` now checks for a stop between cards. Every witness was red first, either on the prior code or under a reproduced sabotage. All runs you listed are green at the tip. The ruled numbers did not move (4.5, 6.0, the breaker's five, 20 s), and `TAIL_DRAIN_SECONDS` stays 4.

## State
- **Start, 02:23:14 IST on 2026-10-13.** W HEAD `f3f78b137`, porcelain 0, no container named 5094. I read both round-2 door reports whole.
- **Close, 02:52:44 IST.** W HEAD `c51cfacca`, porcelain 0, 0 containers named 5094.
- **H** is still at `a2eed0dfb`, but its porcelain now reads 7, not 5. I wrote nothing to H; the two extra entries are the hand's own, presumably the saved door reports.

## Commits, with the reds and greens verbatim
Every sabotage was restored from a pristine copy with `cmp` = 0.

1. **`c71113aef` — arm by base.**
   - `_pending_cards(with_age=True)` now also returns `c.base`, which joins the `GROUP BY`. `_understand` passes `None` for a card on `understanding`, else `picked_at - age + BUDGETS["card_landing_seconds"]`.
   - In the docstring, the round-2 paragraph and its comment are struck through and marked WITHDRAWN. The new paragraph says which clock arms for which base, cites both A1 findings by their saved paths, and discloses the band from 4.5 s less setup up to 4.5 s, which still lands at once.
   - FM-8a/8b now use strands: an old card moved to `understanding` by `enter_understanding`'s compare-and-swap, with no lease held. FM-8a measures from the worker's start (`clock_timestamp()`), a lower bound on pass start. FM-8c is new.
   - FM-8c, red on `f3f78b137`: `AssertionError: 5.612442 not less than or equal to 4.8 : the young card landed 5.612 s after its receipt (the old one 10.590 s after its own)` / `Ran 1 test in 32.952s`.
   - The reshaped FM-8a/8b pass on `f3f78b137`: `Ran 2 tests in 35.026s` / `OK`. After the cure, all three pass: `Ran 3 tests in 70.113s` / `OK`.
   - SB-8s (a strand armed at receipt like any other card):
     - FM-8a: `AssertionError: 0.065327 not greater than or equal to 4.2 : the strand landed 0.065 s after the worker started`.
     - FM-8b: `AssertionError: 1 != 0 : the strand was LANDED`.
     - `Ran 3 tests in 39.287s`.
2. **`8c340fa9f` — the stop check between cards.** `if _stop_requested(): break` sits at the top of the loop. The `TAIL_DRAIN_SECONDS` comment and both PS-106 amendments each gain a dated correction: the arithmetic is for one card in flight; the slice and the hold do not stack; a strand holds setup + 4.5 s; the multi-card case is now bounded.
   - FM-10b is new: three strands, a hanging mind, and the stop asked as the first card is handed off the beat. A refusing mind then concludes the strands the stop left behind.
   - Red on `c71113aef`, through the probe that prints the assertion's argument: `PROBE assertLessEqual(15.307511334074661, 9.5)` / `AssertionError: … a stop taken during a hold took 15.31 s against 9.5 s` / `Ran 1 test in 37.240s`.
   - Green: `PROBE assertLessEqual(6.042396957986057, 9.5)` / `Ran 1 test in 28.083s` / `OK`.
   - SB-10 (the new check removed): `AssertionError: 15.115829583024606 not less than or equal to 9.5` / `Ran 1 test in 35.152s`.
3. **`aba874224` — the register's journey-4 basis, corrected** by a dated line. Door 5098 measured the restart card at 1.727 s, receipt-armed. The round-2 claim is withdrawn together with the decision. Since `c71113aef` the restart card is a strand on `understanding`, armed at pass start.
4. **`aa947e48f` — FM-7 checks the pickup's report.** It wraps `worker.beat` and asserts that at least one pickup ran and that every pickup's keys lie within {"errors", "understanding"}.
   - Red under SB-7b: `AssertionError: Lists differ: [['dispatch', 'emergency_handoff', 'errors[83 chars]er']] != []` / `Ran 1 test in 30.519s`.
   - Green: `Ran 1 test in 32.026s` / `OK`.
5. **`f491c58ee` — `assertLessEqual(bound, 10.0)`** beside the bound in both FM-10 and FM-10b.
   - Red with `TAIL_DRAIN_SECONDS = 8` in a sabotage copy: ``AssertionError: 13.5 not less than or equal to 10.0 : the one-card stop bound is 13.5 s, past `docker stop`'s 10 s grace`` (both tests) / `Ran 2 tests in 27.955s`.
   - Green: `Ran 2 tests in 44.273s` / `OK`.
6. **`42e6d9589` — words**, dated and appended, no assertion moved:
   - the given-up band in both the register and the PS row (5098 A6);
   - the spend-gate `ponytail:` corrected: the gate is checked once per pass, so the overshoot has no per-tail round bound (5097 A4);
   - FM-10's docstring sentence about the 4.5 s hold corrected.
7. **`6b7795c87` — FM-12 is two-sided.** A pickup that fails a card must log a line naming it. `_pickup_only` became `_pickup_report`.
   - Green on the current code: `Ran 1 test in 42.125s` / `OK`.
   - Red under SB-12 (`if False:`): `AssertionError: [] is not true : a pickup that failed a card logged nothing` / `Ran 1 test in 37.926s`.
8. **`c51cfacca` — entry 32**, appended to `exchange/CHECKER_CHANGES.md`. It quotes both round-2 verdicts with their saved paths: door 5098 "**Verdict: SAFE.**" and "RULING 123: not engaged (measured)"; door 5097 "**Verdict: SAFE.**". It records the reversal and its two grounds, every red, every changed assertion before → after (12 → 14 tests), the doors owed (5098 then 5097, round 2c's delta only) and the revert line.

## Runs at the tip `c51cfacca` (one per call, `SPINE_TEST_WORKER=5094`)
| run | result |
|---|---|
| `test_ac5_floor1` | `Ran 14 tests in 163.257s` OK |
| `test_pipeline` | `Ran 82 tests in 124.788s` OK |
| `test_worker_seams` | `Ran 19 tests in 129.630s` OK |
| `test_living_loop` | `Ran 20 tests in 43.738s` OK |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 31.415s` OK |
| `test_journey_1_member_reports` | `Ran 1 test in 24.062s` OK |
| `test_suite_integrity` | `Ran 6 tests in 50.114s` OK |
| `test_fictional_register` | `Ran 13 tests in 14.220s` OK |
| `test_tenancy_guard` | `Ran 11 tests in 26.636s` OK |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Person-data guard over `f3f78b137..HEAD`:** 286 added lines in 4 files, kinds `none` in each.
- **Commit messages:** all 8 flag `email`, which is the required `Co-Authored-By` trailer. With that line removed, all 8 read `none`.

## Files (numstat `f3f78b137..c51cfacca`)
| sha256 (16) | lines | file | +/− |
|---|---|---|---|
| 3a91a377eb4539b6 | 2778 | packages/spine/worker.py | +55 −11 |
| 0adfb005a58264b4 | 846 | packages/spine/tests/test_ac5_floor1.py | +196 −29 |
| 5c1ae866fc226a18 | 782 | exchange/CHECKER_CHANGES.md | +31 −0 |
| f1ee583a5534a12a | 210 | exchange/PROVISIONAL_SETTINGS.md | +4 −0 |

`pipeline.py`, `walk.py` and `ARCHITECTURE_MAP.md` are unchanged in this round.

## Not done, and why
- **Journey 4's restart card under the new rule is read, not probed.** That it is a strand armed at pass start rests on the journey's own assertion that the card is on `understanding` after the kill, plus the code; I did not re-run door 5098's j4 probe. The module passes.
- **Neither band's edge is pinned by a witness.** That is disclosed in the register and the PS row.
- **The drain on a raise out of `run_forever` is still unwitnessed.**
- **The burst limit and the spend overshoot are unmeasured.**
- **One fixture leftover is cleaned by the test itself.** FM-10b's stop leaves strands on `understanding`; the same test concludes them with a refusing mind, so no later test sees them.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094 revert --no-edit c51cfacca 6b7795c87 42e6d9589 f491c58ee aa947e48f aba874224 8c340fa9f c71113aef`

To go further back, continue with round 2b (`f3f78b137 485bcdc49 80b1cb3a9`), round 2 (`8388595c9 b235c3c9b f108c8e4f ab604505a 4a0125a86 2a0dca1da 8c6db0378 ed753efa0 be49ff853 f4e97b1f7 17a96157c`), then round 1 (`54f07d2a5 59e998f0c d86e47790 d4be31840 3c5665b34 a2046a38d 2ed7619f4 76f17c887`).

Tip: `c51cfacca8ff74b4b24633e26e013cf2015ee7cf` (local, not pushed).
