*Saved verbatim by the orchestrating hand from maker 5105's round-2 SubagentHandback message (M-LOGIN-LOG-1 round 2 on claude/login1-5105, 5de732424..3fe1f0ee3, under ruling 274); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:45 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5105 — LOGIN-LOG-1, round 2 (commits on top of `5de732424`)

All four round-2 items are done and committed on `claude/login1-5105`, now at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`. Every run you named is green at the tip, and nothing is pushed. One thing changed under us: `origin/main` has moved to `659efeedd` (HARDENER-1, #327). That landing already uses register number "32 (provisional)" and touched `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`. So my entry becomes 33 and the rebase needs a merge in those two files. I did not rebase: the brief says commits on top.

## State
- **Start, 12:28:37 IST:** W at `5de732424cec71e3a8c034db646921378af36215`, porcelain 0, 0 containers named 5105.
- I read both doors' reports whole, ruling 274 (`exchange/RULINGS_2026-10-13.md` line 43) and door 5029's A3 (`floors/DOOR-AC16-b-r3-5029.md`, lines 128–136).
- **Close, 12:43:08 IST:** head `3fe1f0ee3`, porcelain 0, 0 containers named 5105.
- I wrote nothing in H. H's porcelain went from 7 lines to 6 during the run; that was other hands.
- My local `main` ref is stale (`a2eed0dfb`), so I took "on main" from `e397136c5` and from `origin/main` `659efeedd`. I fetched nothing; another hand had already updated that ref.

## Commits (`git rev-list --reverse 5de732424..HEAD`)
- **#5 `62ac70679` — the witness, widened.**
  - F5 (5109's A1): a new pgcrypto seat with `"é"*40` as its password (40 characters, 80 bytes) must sign in, 200.
  - F2 at the file descriptors (5109's A2, 5110's A1): fds 1 and 2 point at a temporary file around the logins, and any line carrying a password is counted and never shown.
  - A8: the log test now also drives the broken-hash, 80-byte and multibyte logins, and asserts all six passwords absent (was three).
  - The NOT WITNESSED block now names three gaps: a replaced `sys.stdout` object (as under `unittest -b`), a password sent encoded, and a non-constant-time compare (5110's A4).
- **#6 `8d433ab2d` — `evals/check_pins.py`, comments only.** Nine dated lines appended under the history entry, which stands unedited:

  > DATED CORRECTION 2026-10-13 (door 5109's A3, door 5110's A2), under the same rulings: "The door was 5029 (its A3)" above promoted a recommendation to a demand. Door 5029's A3 called the login pre-existing design outside its unit, worth a docket line and not its unit's to cure. The demand is item 51 of the 2026-10-11 founder batch (investigator 5093's finding) and ruling 270's question, which names item 51. The entry's words stand unedited; the seal and both constants are unaffected. Ruling 274 of 2026-10-13: his rulings are his act for this pin.

  The file's syntax tree is identical to the previous commit's (`AST identical (comments only changed): True`). `check_pins.py`: `• §22 seal: ✓ intact (5 blocks)`, exit 0.
- **#7 `521912230` — `session.py`, docstring only.**
  - A6: a correct `$2b$` hash now signs in, where pgcrypto refused it. The CHECK already allowed `$2[aby]`, no seat has such a hash, and the docstring names this as a benign widening.
  - 5110's A7: "~~about 6-10ms~~ faster (STRUCK 2026-10-13, door 5110's A7: it measured about 4 ms, on main and on this cure alike, on one machine)".
- **#8 `3fe1f0ee3` — the round-2 note under register entry 32.** It contains:
  - both verdicts, quoted with their saved paths;
  - ruling 274;
  - the dated correction of "door 5029's A3 was the demand", using 5029's own words: "Pre-existing design, outside the unit" and "Worth a docket line beside QUEUE-AUTH-1; not this unit's to cure.";
  - the cited records that are not on main (5109's A4, 5110's A3), absent at `e397136c5` and at `659efeedd`: `RULINGS_2026-10-13.md`, `INV-LOGIN-LOG-1-5093.md`, `floors/DOOR-AC16-b-r3-5029.md`, `DOOR-LOGIN-a-5109.md` and `DOOR-LOGIN-b-5110.md`. `FOUNDER-BATCH-2026-10-11.md` is on main, but its item 51 is not (0 matches for `LOGIN-LOG-1`). All of these are tracked on H's records branch and must land with or before this unit through the records landing;
  - the `$2b$` widening and the struck latency figure;
  - every round-2 assertion before and after, and every red;
  - what is not cured (5110's A6; 5109's A5 commit shape; the gate's bcrypt precondition);
  - the number collision with main;
  - the doors owed;
  - the revert line, including 5110's A5 note.

All commits carry `Claude-Session` and both `Co-Authored-By` lines (Fable 5.1 and Opus 5.5).

## Reds and greens (passwords redacted; every round-2 capture holds 0 copies of either fictional password string)
- **Widened witness at the round-1 fix:** `Ran 4 tests in 18.969s` · `OK`.
- **O3**, a character cut instead of a byte cut (`password[:72].encode()`): `Ran 4 tests in 20.503s` · `FAILED (failures=1)`, with `AssertionError: 401 != 200 : {"detail":"sign-in refused — …"}` on the multibyte seat.
- **O5**, the password printed to stdout: `Ran 4 tests in 18.329s` · `FAILED (failures=6)`, each `AssertionError: 1 != 0 : the process wrote the password to its stdout or stderr (the lines are counted, never shown)`.
- **O6**, the same to stderr: `Ran 4 tests in 17.784s` · `FAILED (failures=6)`, the same message six times.
- **Main's `session.py` put in place:** `Ran 4 tests in 18.339s` · `FAILED (failures=7)`. All six password subtests fail with `DETAIL … '<redacted>'` lines, and the broken hash gives `500 != 401`.
- Each sabotage was restored with `git checkout`. The O5 and O6 captures in my scratch do hold the fictional passwords that the sabotage itself printed from the other three tests, outside the capture window. They are not reproduced here.

## Runs at the tip, one per shell call (`SPINE_TEST_WORKER=5105`, bcrypt from my scratch site)

| Run | Result |
|---|---|
| the witness | `Ran 4 tests in 19.631s` · `OK` |
| `test_session` | `Ran 18 tests in 18.691s` · `OK` |
| `test_session_oidc` | `Ran 40 tests in 48.301s` · `OK` |
| `test_health_seam` | `Ran 31 tests in 20.501s` · `OK` |
| `test_section22_seal` | `Ran 12 tests in 0.469s` · `OK` |
| `test_api` | `Ran 23 tests in 46.923s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 42.137s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 12.774s` · `OK` |
| `test_stranger` | `Ran 34 tests in 5.762s` · `OK` |
| `evals/check_pins.py` | all five lines ✓, `• §22 seal: ✓ intact (5 blocks)`, exit 0 |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **Person-data guard over `5de732424..HEAD`** (`check_landing.py --base 5de732424 --head HEAD`): `• person-data: ✓ clean over 86 added line(s) in 4 file(s)`; append-only ✓, digests ✓.
  - The same run gives `✗ REFUSED — check(s) 1, 3`. That is expected: my maker commits carry no `Landing-Basis`, which the landing declares under ruling 274. The sealed path in this delta is `evals/check_pins.py`.
- **Ruling 123:** 14 bound files, 0 digest mismatches at HEAD, none of them in `e397136c5..HEAD`, and `stranger_sources.json` untouched.

## Files changed in round 2 (`git diff --numstat 5de732424..HEAD`; sha256, first 16 hex, at the tip)

| + | − | File | sha256/16 |
|---|---|---|---|
| 9 | 0 | `evals/check_pins.py` | ae4a3fed9d9ad242 |
| 14 | 0 | `exchange/CHECKER_CHANGES.md` | 042db696b1a61b56 |
| 6 | 1 | `packages/spine/api/session.py` | 4d827e41562fa4fa |
| 57 | 5 | `packages/spine/tests/test_login_never_logs_the_password.py` | f04eabf00aeee48e |

## What I did not do, and why
- **No rebase onto `659efeedd`.** The brief says commits on top. The register renumbering (32 → 33) and the merges in `ARCHITECTURE_MAP.md` and `CHECKER_CHANGES.md` are the hand's.
- **No §18 edit in `3_Engineering.md`.** It was not asked. Its row cites "door 5029's A3" as the source of the finding, not as a demand, which is accurate. It does not cite ruling 274; adding a dated line there is the hand's call.
- **5110's A6** (nothing ties the workflow's install line to `pyproject.toml` except the drift guard and the seal) predates this unit and is named, not fixed.
- **5109's A5:** the landing must be one commit, or every commit in its range must carry the basis. That is the hand's.
- **5109's A7 and 5110's A5:** the gate interpreter on this machine needs `bcrypt==5.0.0` before the oracle runs. I installed it only into my scratch.
- **Not measured:** CI, Python 3.12, Linux, a Docker build.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/login1-5105 revert 3fe1f0ee3 521912230 8d433ab2d 62ac70679`, then round 1's `5de732424 ece8bbe77 4658b898e 889897b04`.
- `8d433ab2d` and `4658b898e` move sealed files and need the landing's dated founder basis.
- Reverting `ece8bbe77` after any `$2b$` hash has been written would lock that seat out, failing closed. No such hash exists today.

## Branch
`claude/login1-5105` at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`, local only, not pushed.

## Doors owed
- The ordinary door and the 64(b) bypass door, both on the delta `5de732424..3fe1f0ee3`.
- At landing, the records door reads the five sealed paths: `.github/workflows/ai-code-gates.yml`, `3_Engineering.md`, `Dockerfile`, `evals/check_pins.py`, `packages/spine/pyproject.toml`.

Scratch, all under `…/scratchpad/5105/`: the round-2 captures `r2-*.out`, and `sabotage_5105.py`, now with O3, O5 and O6.
