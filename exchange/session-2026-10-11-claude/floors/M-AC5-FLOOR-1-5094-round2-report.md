*Saved verbatim by the orchestrating hand from maker 5094's round-2 SubagentHandback message (M-AC5-FLOOR-1 round 2 on `claude/ac5-floor1-5094`, `54f07d2a5..8388595c9`: door 5098's B1–B3 and A1–A3, the hand's C5 decision (FM-8), door 5097's A2/A4/A5 and the words; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:47 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5094, round 2 on `claude/ac5-floor1-5094`, from `54f07d2a5` to local tip `8388595c9cda6e603fbac9717429b331d265f672`. **Pushed nothing.** No fetch, no `gh`, no agents spawned, and no walled path opened.

**Outcome:** all ten items are built, one commit each (item 10 is two commits). Every new or strengthened witness was red first: on the current code where a cure was built, under a reproduced sabotage where it was a witness gap. All runs you listed are green at the tip. The ruled numbers did not move: 4.5, 6.0, the breaker's five and 20 s.

## State
- **Start, 13:12:01 IST.** W HEAD was `54f07d2a5`, porcelain 0, no container named 5094. I read both door reports whole.
- **Close, 13:45:39 IST.** W HEAD is `8388595c9`, porcelain 0, 0 containers named 5094. H is unchanged at `a2eed0dfb` with porcelain 5.
- **One container left behind, now removed.** My `test_triage_exits` run left `spine-intake-test-pg-5094` running. That module's `setUpClass` calls `start_db()` and its `tearDownClass` never calls `stop_db`, which is a leak that already exists on main. I removed it with `docker rm -f -v`.

## Commits, with the reds and greens verbatim
Every sabotage was restored from a pristine copy and checked with `cmp` (=0 each time).

1. **`17a96157c` — old cards keep the full pass window (your decision; new FM-8).**
   - `_understand` passes the receipt-armed deadline only when `age < card_landing_seconds`, else `None`.
   - Its docstring says which clock arms and that the 4.5–5.0 s band is given up. The retired comment is struck through, not deleted.
   - Red on the current code:
     - `FAIL: test_FM8a… AssertionError: -0.029157999999999795 not greater than or equal to 4.2 : the old card landed -0.029 s after its pass started`
     - `FAIL: test_FM8b… AssertionError: 1 != 0 : the old card was LANDED, so the machine never routed it and organ 1 drafted nothing`
     - `Ran 2 tests in 34.078s` / `FAILED (failures=2)`
   - FM-8b uses a mind that takes 0.2 s per step, so the red does not depend on a thread race.
   - Green: `Ran 2 tests in 33.380s` / `OK`.
2. **`f4e97b1f7` — 5098 B1, FM-2 gets a lower bound** of ≥ 4.5 − 0.3 s.
   - Red under SB-2b: `AssertionError: 2.085543 not greater than or equal to 4.2 : … the worker's card clock was cut short of the ruled 4.5 s` / `Ran 1 test in 24.714s`.
   - Green: `Ran 1 test in 24.349s` / `OK`.
3. **`be49ff853` — 5098 B2, FM-7 counts `worker._seal` calls inside the window.**
   - Red under SB-7: `AssertionError: 1 != 0 : 1 chain seal(s) inside the 4.58 s window after the first beat…` / `Ran 1 test in 24.483s`.
   - Green: `Ran 1 test in 24.773s` / `OK`.
4. **`ed753efa0` — 5098 B3 and A3, new FM-10.** A worker with a mind, at the shipped interval, is stopped during the pickup wait.
   - Bound: 1.0 s (door 4588 A1's slice) + 4.5 s (the hold before a landing) + `TAIL_DRAIN_SECONDS` = 10.5 s. The leg also asserts the drain ran, and a second leg covers `--once`.
   - Tip figure, from a probe that prints the assertion's argument (not a witness): `PROBE assertLessEqual(3.494605208048597, 10.5)`, `Ran 1 test in 30.510s` `OK`.
   - Red under SB-8: `AssertionError: 25.39569229213521 not less than or equal to 10.5` / `Ran 1 test in 46.117s`.
   - Red under the door's SB-5 shape: `AssertionError: 0 != 1 : the stop during the pickup wait returned before the landed card's pass sealed` / `Ran 1 test in 21.525s`.
   - Red under SB-5once: ``AssertionError: 0 != 1 : `--once` returned before the landed card's pass sealed`` / `Ran 1 test in 29.624s`.
5. **`8c6db0378` — 5098 A1, FM-3 counts the hand-offs to `_off_the_beat` per card.**
   - Red under SB-3: `AssertionError: 11 != 1 : the picker handed one card off the beat 11 times` / `Ran 1 test in 23.232s`.
   - Green: `Ran 1 test in 23.615s` / `OK`.
6. **`2a0dca1da` — 5098 A2, FM-4 asserts no log line carries the exception message.**
   - Red under SB-4: `AssertionError: True is not false : the tail's log line carried the exception's MESSAGE…` / `Ran 1 test in 22.503s`.
   - Green: `Ran 1 test in 23.157s` / `OK`.
7. **`4a0125a86` — 5097 A4, the DSN is out of the bundle's `repr`.** `connect` is now a closure; new witness FM-11 uses a fictional DSN with `_connect` and `beat` mocked.
   - Red on the current code: `AssertionError: 'not-a-secret' unexpectedly found in "Understanding(…` / `Ran 1 test in 16.804s`.
   - Green: `Ran 1 test in 16.734s` / `OK`.
8. **`ab604505a` — 5097 A5, an idle pickup logs nothing.** A pickup's report is logged only if it has errors or a non-zero count. New witness FM-12.
   - Red on the current code: `AssertionError: Lists differ: ['INFO:packages.spine.worker:beat: {"under[255 chars]]}}'] != []` / `Ran 1 test in 24.051s`.
   - Green: `Ran 1 test in 23.010s` / `OK`.
   - The instrument's own filter on the other branch was not touched.
9. **`f108c8e4f` — 5097 A2, new FM-9 on the living campus.** A card whose pass finishes off the beat is handed off once, its result comes back, no `card_landed` is written, the card is `owner_assigned`, and its notice is in `draft`.
   - Green on the current code: `Ran 1 test in 19.286s` / `OK`.
   - Red under SB-9 (`_off_the_beat` returns `None`): `AssertionError: Lists differ: [('07ea063b-…', False)] != [('07ea063b-…', True)]` / `Ran 1 test in 18.168s`.
   - Red under SB-9b (the organ ignores what it got back): `AssertionError: unexpectedly None : routed off the beat, but organ 1 drafted no notice on the beat` / `Ran 1 test in 18.624s`.
10. **`b235c3c9b` (10a) — words appended in code and witness docstrings.**
    - `_drain_tails`: a cut tail's in-flight calls are never sealed, so the spend meter misses them.
    - The uncapped-tails `ponytail:` gains the spend-gate overshoot.
    - `_pending_cards`: under PS-106 a card that keeps failing is retried every pickup.
    - The witness module's docstring explains why there is no FM-6, quoting `INV-AC5-FLOOR-1-5091.md:173` verbatim, and names the burst limit.

    **`8388595c9` (10b) — the registers, append-only (0 removed lines).**
    - `exchange/CHECKER_CHANGES.md`: a dated correction to "No checker moved". Three existing checkers changed in substance: B1, B3, and journey 4's basis, which `17a96157c` now restores. It also records the numstat (+386 at `54f07d2a5`), round 2's checker changes before → after under rulings 64(b), 89 and 235, the doors owed (5098 first, then 5097) and the revert order.
    - `exchange/PROVISIONAL_SETTINGS.md`: an appended PS-106 amendment naming its witnesses (FM-7, FM-12, FM-5, FM-10) and completing the drain rationale with the hold before a landing.

## Runs at the tip `8388595c9` (one per call, `SPINE_TEST_WORKER=5094`)
| run | result |
|---|---|
| `test_ac5_floor1` | `Ran 12 tests in 130.572s` OK |
| `test_pipeline` | `Ran 82 tests in 69.815s` OK |
| `test_worker_seams` | `Ran 19 tests in 111.015s` OK |
| `test_living_loop` | `Ran 20 tests in 41.012s` OK |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 29.915s` OK |
| `test_journey_1_member_reports` | `Ran 1 test in 23.974s` OK |
| `test_journey_3_recipient_guided` | `Ran 1 test in 29.997s` OK |
| `test_console` | `Ran 54 tests in 19.891s` OK |
| `test_suite_integrity` | `Ran 6 tests in 39.812s` OK |
| `test_fictional_register` | `Ran 13 tests in 13.103s` OK |
| `test_tenancy_guard` | `Ran 11 tests in 20.135s` OK |
| `test_confession` | `Ran 53 tests in 26.092s` OK |
| `test_paging` | `Ran 12 tests in 18.838s` OK |
| `test_terminal_organ` | `Ran 28 tests in 26.330s` OK |
| `test_triage_exits` | `Ran 36 tests in 18.169s` OK |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Person-data guard over `54f07d2a5..HEAD`:** 364 added lines in 4 files, kinds `none` in each.
- **Commit messages:** all 11 flag `email`, which is the required `Co-Authored-By` trailer. With that line removed, all 11 read `none`.

## Files
| sha256 (16) | lines | file | numstat 54f07d2a5..tip | numstat a2eed0dfb..tip |
|---|---|---|---|---|
| 8ea6255ec56ec2d8 | 2729 | packages/spine/worker.py | +51 −8 | +303 −41 |
| 2def0899d6d8dcec | 675 | packages/spine/tests/test_ac5_floor1.py | +294 −5 | +675 −0 |
| 985d3a75218371be | 750 | exchange/CHECKER_CHANGES.md | +17 −0 | +25 −0 |
| 926f04a6ef55cdf5 | 204 | exchange/PROVISIONAL_SETTINGS.md | +2 −0 | +11 −0 |
| e0da205f483e87a1 | 2104 | packages/spine/understand/pipeline.py | unchanged | +34 −4 |
| 4fd63d2404cfe0cb | 238 | packages/spine/walk.py | unchanged | +10 −2 |
| 69bfede63855e7a7 | 1619 | ARCHITECTURE_MAP.md | unchanged | +2 −1 |

## Not done, and why
- **No witness for the drain on a raise out of `run_forever`.** FM-10 says so.
- **No cap on live tails.** It stays a `ponytail:`; the spend-gate overshoot it allows is named and unmeasured.
- **The worst stop time is unmeasured, and by arithmetic it is about 10.5 s.** That is about 0.5 s past `docker stop`'s 10 s grace. I measured 3.49 s for a stop taken after the landing. Shortening `TAIL_DRAIN_SECONDS` would close the gap; it is a PS-106 value, so I left it for you.
- **Not run, as you said:** the two `test_governed_handoff*` modules (the doors' to run), and the campaign re-run.
- **Item 10 is two commits.** The register commit cites the code's numstat, so it had to come after the code commit.
- **FM-9 and FM-8b depend on borrowed fixtures.** They run on a new `Floor1Campus` class built on `test_living_loop.prepare_living_campus` and borrowed LivingLoop helpers, so a change to those fixtures moves these witnesses.
- **An uncommitted citation.** The FM-6 quotation cites `exchange/session-2026-10-11-claude/floors/INV-AC5-FLOOR-1-5091.md`, which is untracked in H and so not in the repository.
- **The walls were named, never opened.**

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-floor1-5094 revert --no-edit 8388595c9 b235c3c9b f108c8e4f ab604505a 4a0125a86 2a0dca1da 8c6db0378 ed753efa0 be49ff853 f4e97b1f7 17a96157c`

To take the whole unit out, continue with the round-1 order: `54f07d2a5 59e998f0c d86e47790 d4be31840 3c5665b34 a2046a38d 2ed7619f4 76f17c887`.

Tip: `8388595c9cda6e603fbac9717429b331d265f672` (local, not pushed).
