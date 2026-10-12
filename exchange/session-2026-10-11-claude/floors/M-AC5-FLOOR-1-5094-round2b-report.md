*Saved verbatim by the orchestrating hand from maker 5094's round-2b SubagentHandback message (M-AC5-FLOOR-1 round 2b on `claude/ac5-floor1-5094`, `8388595c9..f3f78b137`: `TAIL_DRAIN_SECONDS` 5 → 4 by the hand's PS-106 decision, the registers, the FM-6 citation; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:57 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5094, round 2b on `claude/ac5-floor1-5094`, from `8388595c9` to local tip `f3f78b13731264a8ceee8cd33e2609d696ab5521`. **Pushed nothing.** No fetch, no `gh`, no agents spawned, and no walled path opened.

**Outcome:** `TAIL_DRAIN_SECONDS` is now 4, its reason is in the code and both registers, and every run you listed is green at the tip. No witness went red on the new value, so no witness's assertion moved; FM-10's bound moved with the constant.

## State
- **Start, 13:48:22 IST.** W HEAD was `8388595c9`, porcelain 0, no container named 5094.
- **Close, 13:56:42 IST.** W HEAD is `f3f78b137`, porcelain 0, 0 containers named 5094. H is unchanged at `a2eed0dfb` with porcelain 5.

## Commits
1. **`80b1cb3a9` — `TAIL_DRAIN_SECONDS` 5 → 4** (`worker.py:382`).
   - The code comment gains a dated line, `~~5~~ → 4 — SET BY THE HAND 2026-10-12 (round 2b)`, with the arithmetic: 1 s slice + 4.5 s hold + drain = 10.5 s at 5 (past the 10 s grace), 9.5 s at 4 (inside it). A tail that needs more is cut either way, with its calls unsealed. The old comment had not quoted the value; the struck 5 sits in the new line.
   - FM-10's bound is computed from the constants (`1.0 + P.BUDGETS["card_landing_seconds"] + worker.TAIL_DRAIN_SECONDS`, `test_ac5_floor1.py:490-491`), so it moved to 9.5 by itself.
   - FM-10 through the probe (which prints the figure; it is not a witness): `PROBE assertLessEqual(3.475331333000213, 9.5)`, `Ran 1 test in 30.989s`, `OK`.
   - FM-5, both legs: `Ran 1 test in 29.501s` / `OK`. Its first leg still holds because the ~1.4 s tail is under the 4 s drain.
2. **`485bcdc49` — the registers**, append-only (0 removed lines).
   - `exchange/PROVISIONAL_SETTINGS.md`: a dated PS-106 amendment giving 5 → 4 at `worker.py:382 @ 80b1cb3a9`, the arithmetic (9.5 s against the 10 s grace; 10.5 s before), what is given up, the measured 3.48 s, and what would change it: the grace, or the hold before a landing (`card_landing_seconds`, his).
   - `exchange/CHECKER_CHANGES.md`: a dated line under ruling 235 saying the hand set the value in round 2b, and why. It also says no assertion changed (FM-10's bound follows the constants; FM-5's first leg still holds) and that the revert order now begins with round 2b's commits.
3. **`f3f78b137` — the FM-6 citation.** It is kept, and the same docstring now says the file is the campaign session's record of investigator 5091's report: untracked when written, landing with the session's records under the same path. Words only.

## Runs at the tip `f3f78b137` (one per call, `SPINE_TEST_WORKER=5094`)
| run | result |
|---|---|
| `test_ac5_floor1` | `Ran 12 tests in 126.143s` OK |
| `test_worker_seams` | `Ran 19 tests in 106.135s` OK |
| `test_living_loop` | `Ran 20 tests in 37.291s` OK |
| `test_suite_integrity` | `Ran 6 tests in 35.508s` OK |
| `test_fictional_register` | `Ran 13 tests in 12.977s` OK |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Person-data guard over `8388595c9..HEAD`:** 13 added lines in 4 files, kinds `none` in each.
- **Commit messages:** all 3 flag `email`, which is the required `Co-Authored-By` trailer. With that line removed, all 3 read `none`.

## Files (numstat `8388595c9..f3f78b137`)
| sha256 (16) | lines | file | +/− |
|---|---|---|---|
| f41403f944ac8b38 | 2734 | packages/spine/worker.py | +6 −1 |
| c82972b5b03f2176 | 679 | packages/spine/tests/test_ac5_floor1.py | +4 −0 |
| 5f0c532d8cefd7d0 | 751 | exchange/CHECKER_CHANGES.md | +1 −0 |
| 6a33cad7a388e5de | 206 | exchange/PROVISIONAL_SETTINGS.md | +2 −0 |

The one removed line in `worker.py` is `TAIL_DRAIN_SECONDS = 5`. `pipeline.py`, `walk.py` and `ARCHITECTURE_MAP.md` are unchanged in this round.

## Not done
- **The 9.5 s worst case is not measured.** It is arithmetic; the measured figure, 3.48 s, is for a stop taken after the landing.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094 revert --no-edit f3f78b137 485bcdc49 80b1cb3a9`

To go further back, continue with round 2's order (`8388595c9 b235c3c9b f108c8e4f ab604505a 4a0125a86 2a0dca1da 8c6db0378 ed753efa0 be49ff853 f4e97b1f7 17a96157c`), then round 1's (`54f07d2a5 59e998f0c d86e47790 d4be31840 3c5665b34 a2046a38d 2ed7619f4 76f17c887`).

Tip: `f3f78b13731264a8ceee8cd33e2609d696ab5521` (local, not pushed).
