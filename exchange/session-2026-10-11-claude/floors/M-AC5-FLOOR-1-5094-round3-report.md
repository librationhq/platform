*Saved verbatim by the orchestrating hand from maker 5094's round-3 SubagentHandback message (the AC-5 cure, round 3 on `claude/ac5-floor1-5094`, `742552a29..97455c346` — two wording corrections and the floor's record; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:47 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5094, round 3 on `claude/ac5-floor1-5094`, from `742552a29` to local tip `97455c34692d07074e769bc9cae88f53ca6c161e`. **Pushed nothing**; origin still holds `742552a29`. No fetch, no `gh`, nothing written to H, no walled path opened.

**Outcome:** the two wording corrections the doors owed and the floor's record are in, three commits on top, all words. No behaviour changed: `worker.py`'s AST, with docstrings removed, is identical to `742552a29` (`True`). Every run you listed is green at the tip.

## State
- **Start, 17:37:45 IST on 2026-10-13.** W HEAD `742552a29`, porcelain 0, no container named 5094. I read three reports whole: `DOOR-AC5F1-a-r2d-5097.md` (SAFE), `DOOR-AC5F1-b-r2d-5098.md` (SAFE) and `INV-AC5-RERUN-5114.md`.
- **Close, 17:46:21 IST.** W HEAD `97455c346`, porcelain 0, 0 containers named 5094. H is now at `e30ee3934`; I wrote nothing there.

## Commits, and every changed sentence old → new
Old words are struck in place with `~~ ~~`; every register and PS addition is appended.

1. **`61a1d48a8` — 5097's round-2d A1, the spend bound, in `_off_the_beat`'s `ponytail:`.**
   - **Old (struck):** "The overshoot is then at most (the passes admitted in one such window + the one a serial gate also allows) x one pass's maximum spend (eight steps at up to `MAX_TOKENS_PER_STEP` out, plus input) — bounded by the arrival rate, through the damper's admission ceiling, not by the number of tails."
   - **New:** "CORRECTED 2026-10-13 (round 3; door 5097's round-2d A1, correcting its own round-2c A7): that undercounts. The passes already in flight when the true total crosses the ceiling count too — each was admitted lawfully and runs all its remaining rounds, and a pass lasts at most three rounds, about 3 x 30 s = 90 s; a serial gate allows one. So the reasoned bound is (the passes admitted in the ~90 s before the true crossing + those admitted in the <= 30 s lag after it) x one pass's maximum spend (seven dispatched calls — U5 is never asked — at up to `MAX_TOKENS_PER_STEP` out, plus input): still bounded by the arrival rate, through the damper's admission ceiling; still unmeasured."
   - "Eight steps" became "seven dispatched calls", from 5097's own note that U5 is never dispatched.
   - A dated line is added under entry 32 with the same correction. The PS-106 lines never carried the bound, so no PS line was needed.
2. **`416604a4e` — 5098's round-2d A3, "past 5.0 s for any strand", qualified in all three places.**
   - **In `_understand`'s docstring,** old (struck): "— past 5.0 s for any strand, young ones included".
   - **New, beside it:** "(CORRECTED 2026-10-13, round 3; door 5098's round-2d A3: past 5.0 s whenever its age plus setup at the fetch exceeds about 0.5 s, which covers every strand a restart or a pickup leaves; a strand seated about 0 s before the fetch, as FM-10b's are, lands before 5.0 s)".
   - **PS-106:** an appended line qualifies its round-2d "Past 5.0 s for any strand, young ones included" in the same terms.
   - **Register:** an appended line under entry 32 qualifies the round-2d words line's "past 5.0 s, journey 4's young card included" in the same terms.
3. **`97455c346` — the floor's record**, a dated note under entry 32, in the hand's terms and no stronger.
   - Investigator 5114 re-ran the AC-5 campaign (FULL, seed 5025) on a combined scratch tree: main `659efeedd` + the instrument `ffa1b9009` + this cure `742552a29` + AC5-ORDER-1 `f49fc4b61`, re-keyed to migration 0130.
   - It read GREEN in all three runs (`INV-AC5-RERUN-5114.md`; record `ac5-full-20261013T080111.json`, sha256 `76c0d282b0a0a86621d44cde3f2de52503a4c7561f773d39501ef66794ebbc67`). Mode A's maximum was 4.631 s, the first run's queue mechanism is gone, and 0 cards were inverted.
   - Its graded run spanned a laptop sleep in its untimed warm-up. So the hand carries it as the first GREEN with that disclosure, and rests the ledger row on a clean awake re-run at the landing turn.
   - I added two limits from the investigator's own report, which only narrow the claim: the split of the 0 inversions between AC5-ORDER-1 and this cure is not established, and the worker ran at `--interval 0`, so the shipped cadence was not measured.
   - The note says the record is not carried by this branch and its path is the session's.

## Runs at the tip `97455c346` (one per call, `SPINE_TEST_WORKER=5094`)
| run | result |
|---|---|
| AST comparison, docstrings removed, `worker.py` at `742552a29` vs HEAD | `True` |
| `test_ac5_floor1` (load 4.78) | `Ran 14 tests in 156.140s` OK |
| `test_pipeline` | `Ran 82 tests in 72.505s` OK |
| `test_worker_seams` (load 9.70 on 10 CPUs) | `Ran 19 tests in 113.905s` OK |
| `test_suite_integrity` | `Ran 6 tests in 47.242s` OK |
| `test_fictional_register` | `Ran 13 tests in 14.584s` OK |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Person-data guard over `742552a29..HEAD`:** 22 added lines in 3 files, kinds `none` in each.
- **Commit messages:** all 3 flag `email`, which is the required `Co-Authored-By` trailer. With that line removed, all 3 read `none`.

## Files (numstat `742552a29..97455c346`)
| sha256 (16) | lines | file | +/− |
|---|---|---|---|
| ccb4bceed35b8395 | 2821 | packages/spine/worker.py | +17 −3 (docstrings only; the 3 removed lines are the struck sentences' own lines, re-written with `~~`) |
| 9d93bd21ea4e09d2 | 804 | exchange/CHECKER_CHANGES.md | +3 −0 |
| b6f265feb4f2af52 | 214 | exchange/PROVISIONAL_SETTINGS.md | +2 −0 |

## Doors owed
Door 5097 and door 5098, at the landing round, reading this round's delta (`742552a29..97455c346`) together with the landing.

## Not done
- **The 9.5 s worst-case stop, the burst limit and the spend overshoot are still unmeasured.**
- **The drain on a raise out of `run_forever` is still unwitnessed.**

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094 revert --no-edit 97455c346 416604a4e 61a1d48a8`

To go further back, continue with round 2d (`742552a29 ffd86fe77 09d76d257 438abf078 d70dab3a1`) and the earlier rounds as entry 32 gives them.

Tip: `97455c34692d07074e769bc9cae88f53ca6c161e` (local, not pushed).
