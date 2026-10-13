*Saved verbatim by the orchestrating hand from maker 5094's round-2d SubagentHandback message (M-AC5-FLOOR-1 round 2d, c51cfacca..742552a29); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:21 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5094, round 2d on `claude/ac5-floor1-5094`, from `c51cfacca` to local tip `742552a29eae34d5e60d65b25797c26af225485c`. **Pushed nothing.** No fetch, no `gh`, no agents spawned, no walled path opened, no `cd` in a chain.

**Outcome:** door 5098's B1 is cured. FM-8a now witnesses a young strand, and it goes red under the door's SB-8y. Its advisories A1 to A3 are tightened, and 5097's A1 and A5 to A7 are written up, dated and append-only. All runs you listed are green at the tip; the load stayed above the CPU count throughout, and FM-10 did not false-red. `test_ac5_floor1` runs 14 tests, not the 15 you expected: I built the young strand as a leg inside FM-8a, as the brief worded it ("a young-strand case in FM-8a"). No behaviour changed this round, and the ruled numbers did not move.

## State
- **Start, 07:43:45 IST on 2026-10-13.** W HEAD `c51cfacca`, porcelain 0, no container named 5094. I read both round-2c door reports whole. Load was 19.99 / 16.67 / 13.76 on 10 CPUs.
- **Close, 08:05:58 IST.** W HEAD `742552a29`, porcelain 0, 0 containers named 5094.
- **H** is now at `ee828ab2a` with porcelain 13. That is the hand's own work; I wrote nothing to H.

## Commits, with the reds and greens verbatim
Every sabotage was restored from a pristine copy with `cmp` = 0.

1. **`d70dab3a1` — 5098's B1, a young strand in FM-8a.**
   - FM-8a now runs two legs, young first. The young strand is seated 1.7 s after receipt (`YOUNG_STRAND_S`, journey 4's measured 1.72 s), then the old one at 5.0 s. Each must land at least 4.2 s after the worker starts.
   - The seat waits 1.7 s rather than the bare no-wait seat the brief suggested. At about 0 s, receipt-armed and pass-start-armed both land about 4.5 s after the worker starts, so the bound could not tell them apart.
   - `_strand(text, age=)` gains a dated correction: journey 4's card is young, and the 5 s shape is the crash-after-the-floor shape. A register line is appended.
   - Red under SB-8y: `AssertionError: 2.72146 not greater than or equal to 4.2 : a YOUNG strand (journey 4's) landed 2.721 s after the worker started: the re-run of a dead worker's pass was not given the window the dead pass had` / `Ran 1 test in 34.338s`.
   - Green: `Ran 1 test in 57.235s` / `OK`.
2. **`438abf078` — 5098's A1 and A2: bounds measured from pass start itself.**
   - A new helper, `_hang_timed`, records each mind call's instant. The first call is the first U1 on the wire, a moment after the pass arms its clock.
   - FM-8a, each leg, must also land at least 4.2 s after its first round went on the wire.
   - FM-8c's old card must land at most 0.3 s after its own first round went on the wire, so "at once" is now checked.
   - Tip figures, from the probe at load about 22:
     - FM-8a young `4.637263` from the worker's start and `4.510746374947682` from the first call; old `4.709171` and `4.5018569159488235`.
     - Measured gap from the worker's start to the first call: 0.127 s and 0.207 s.
     - FM-8c young `4.499486`, old at once `0.0016884589466005517`.
   - Red under SB-8g (a past `received` card given 2 s more): `AssertionError: 1.9804827080266776 not less than or equal to 0.3 : the old card landed 1.980 s after its first round went on the wire` / `Ran 1 test in 50.752s`.
   - Red under SB-8f (a strand armed at the fetch, plus 1 s of setup per card): the start bound passed (`PROBE assertGreaterEqual(4.550867, 4.2)`), and the new bound went red: `AssertionError: 3.3603231670441183 not greater than or equal to 4.2 : a YOUNG strand (journey 4's) landed 3.360 s after its first round went on the wire (1.191 s after the worker started)` / `Ran 1 test in 44.768s`. This is the sabotage the old start-based bound alone would have passed.
3. **`09d76d257` — 5098's A3: FM-7 spies on the organs.** It wraps nine organ functions and asserts none ran inside the interval.
   - Red under SB-7c: `AssertionError: Lists differ: ['_draft_work_orders', '_expire', '_handoff', '_sweep', 'sweep_stale'] != []` / `Ran 1 test in 42.975s`.
   - Green: `Ran 1 test in 35.272s` / `OK`.
4. **`ffd86fe77` — words for 5097's A1, A5, A6 and A7.** Dated and appended in `worker.py`, the PS-106 line and the register; no assertion moved.
   - **A1:** what a strand gives up. Under a hanging mind it lands about age + setup + 4.5 s after receipt, past 5.0 s, and journey 4's card is the example. It also holds the cards fetched behind it.
   - **A6:** the states a card on `understanding` can be in, beyond a crash strand: a live worker's pass whose best-effort landing failed, and a pass another live process holds, which the lease refuses and which is retried and logged at every fetch.
   - **A7:** the spend gate's reasoned time bound (reasoning, not measurement).
   - **A5:** FM-8c's "at once" claim is now checked by commit 2.
5. **`742552a29` — entry 32 continued: the round-2d note.**
   - It quotes the verdicts with their saved paths: door 5097 "**SAFE.**"; door 5098 "**Verdict: REFUSED, on one finding.**" and "RULING 123: not engaged (measured)".
   - It records every red, every changed assertion before → after, the doors owed (5098 first under §4.8b, then 5097, on the delta only) and the revert line.

## Runs at the tip `742552a29` (one per call, `SPINE_TEST_WORKER=5094`)
| run | result |
|---|---|
| `test_ac5_floor1` | `Ran 14 tests in 172.732s` OK |
| `test_pipeline` | `Ran 82 tests in 78.227s` OK |
| `test_worker_seams` | `Ran 19 tests in 113.820s` OK |
| `test_living_loop` | `Ran 20 tests in 41.774s` OK |
| `test_journey_1_member_reports` | `Ran 1 test in 22.135s` OK |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 27.409s` OK |
| `test_suite_integrity` | `Ran 6 tests in 39.839s` OK |
| `test_fictional_register` | `Ran 13 tests in 12.758s` OK |
| `test_tenancy_guard` | `Ran 11 tests in 19.098s` OK |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Load** (`uptime`) around the long modules was 13.88–14.61, above the 10 CPUs.
- **Person-data guard over `c51cfacca..HEAD`:** 143 added lines in 4 files, kinds `none` in each.
- **Commit messages:** all 5 flag `email`, which is the required `Co-Authored-By` trailer. With that line removed, all 5 read `none`.

## Files (numstat `c51cfacca..742552a29`)
| sha256 (16) | lines | file | +/− |
|---|---|---|---|
| 3748849b9d66abdf | 2807 | packages/spine/worker.py | +29 −0 (docstrings only) |
| 9baa331b446e63d9 | 913 | packages/spine/tests/test_ac5_floor1.py | +93 −26 |
| 85b0c8ce2d06fdb5 | 801 | exchange/CHECKER_CHANGES.md | +19 −0 |
| 2d0dae30097b6a43 | 212 | exchange/PROVISIONAL_SETTINGS.md | +2 −0 |

## Not done, and why
- **Journey 4's restart card under SB-8y was not re-probed by me.** The door's probe showed the gap. FM-8a's young leg now catches SB-8y, and journey 4 itself stays green at the tip.
- **The burst limit, the spend overshoot and the 9.5 s worst case are unmeasured.** The new spend-gate words are reasoning only.
- **The drain on a raise out of `run_forever` is still unwitnessed.**

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094 revert --no-edit 742552a29 ffd86fe77 09d76d257 438abf078 d70dab3a1`

To go further back, continue with round 2c (`c51cfacca 6b7795c87 42e6d9589 f491c58ee aa947e48f aba874224 8c340fa9f c71113aef`), then round 2b, round 2 and round 1 as earlier reports and entry 32 give them.

Tip: `742552a29eae34d5e60d65b25797c26af225485c` (local, not pushed).
