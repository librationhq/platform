*Saved verbatim by the orchestrating hand from door 5109's round-2 SubagentHandback message (DOOR-LOGIN-a round 2, the ordinary door over LOGIN-LOG-1's delta `5de732424..3fe1f0ee3`); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:59 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5109, round 2: LOGIN-LOG-1, `5de732424..3fe1f0ee3` (report only)

**Verdict: SAFE.** Round 2 cures my A1, A2, A3, A6 and A8 and door 5110's A7. I drove the cures myself and checked the record against its sources: the witness now refuses the sabotages that got past it in round 1, and nothing in this round changes code. The three gaps the witness now names are real; I drove each one green. Nothing is blocking. The conditions carried from round 1 are still open and are the hand's (Advisory A3).

**Unit and clock.**
- Start, 12:45:17 IST: W at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`, porcelain 0, four commits on `5de732424` (`62ac70679`, `8d433ab2d`, `521912230`, `3fe1f0ee3`), 0 containers named 5109.
- Close, 12:57:49 IST: the same HEAD, porcelain 0, 0 containers named 5109.
- H's porcelain is 7 lines at close. I did not measure it at the start of round 2, and I wrote nothing in H.

**How I worked.**
- I exported the tip with `git archive 3fe1f0ee3 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` into `scratchpad/5109/r2/`: `tip/`, `work/` for sabotages, and `idx/` (git-indexed, 1762 files, equal to the tip's tracked files minus the walls).
- A walled-name `find` printed nothing.
- bcrypt came from my scratch site only. Every run used `SPINE_TEST_WORKER=5109`, one per shell call.
- No password or hash appears below. A `grep` for the fictional strings, and a count of `é`×40, finds 0 copies in the red capture (32 `<redacted>` markers).

## 1. My A1: the multibyte seat (F5)
- At the tip, F5 is `ok` and the module gives `Ran 4 tests in 20.503s` · `OK`.
- **O3 re-driven** (`password[:72].encode()`): `FAILED (failures=1)`, on `test_a_multibyte_password_past_72_bytes_signs_in_as_pgcrypto_hashed_it`, with `AssertionError: 401 != 200`.
- **Main's `session.py` in place:** `Ran 4 tests in 21.964s` · `FAILED (failures=7)`. All six password subtests fail (right, wrong, unknown handle, broken hash, past 72 bytes, multibyte past 72 bytes), and the broken hash gives `500 != 401`.

## 2. My A2: the descriptor capture
- **O5** (print to stdout): `FAILED (failures=6)`, each `AssertionError: 1 != 0 : the process wrote the password to its stdout or stderr`.
- **O6** (print to stderr): `FAILED (failures=6)`, with the same message.
- Both captures had stdout sent to a file, so stdout was block-buffered. The witness's flushes before and after `dup2` held.
- **The NOT WITNESSED block is honest.** I drove each of its three named gaps, and each stays green:
  - O5 under `python -m unittest -b`: `OK`;
  - O7, a non-constant-time compare (`bcrypt.hashpw(pw[:72], stored) == stored`): `OK`;
  - O8, the password sent to SQL hex-encoded as an extra parameter: `OK`.
- The oracle's runner does not buffer: `evals/statespec_shards.py:353-355` runs `python -m unittest` with piped stdout and stderr and no `-b`. So the descriptor capture is live in the gate and in CI.
- Every sabotage was restored, and `cmp` against the tip blob gave 0 after each.

## 3. My A3: the corrected demand
- **`check_pins.py`:** +9 −0, all nine lines comments, appended under the 2026-10-13 history entry, which is unedited.
  - `ast.dump` of `5de732424:evals/check_pins.py` and the tip's file prints `identical: True`.
  - `python3 -B -P evals/check_pins.py`: exit 0, "§22 seal: ✓ intact (5 blocks)", vision and contract pins ✓.
  - The recomputed `sha256(section22_manifest())` is `d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e` = `CANON_SECTION22_SHA256`.
  - The correction names item 51 and ruling 270's question as the demand, and cites ruling 274. That matches `exchange/RULINGS_2026-10-13.md:43` ("Your rulings are your act for this pin").
- **The register quotes door 5029 exactly against `floors/DOOR-AC16-b-r3-5029.md:131,134`.** "Pre-existing design, outside the unit" is A3's own heading at line 131. "Worth a docket line beside QUEUE-AUTH-1; not this unit's to cure." is verbatim at line 134.
- **The register's quotes of both round-1 doors are exact.** I checked them with `grep -F` against H's `DOOR-LOGIN-a-5109.md` and `DOOR-LOGIN-b-5110.md`: each quote matched once, both BLOCKING sections read **None.**, and both last lines read `SAFE`.

## 4. A6, A8, and 5110's A7
- **`session.py`:** +6 −1. An AST comparison with docstrings stripped against round 1 prints `identical modulo docstrings: True`, and the hunk lies inside `login`'s docstring.
- **A6:** the docstring names the `$2b$` widening in the terms I measured in round 1 (200 at the tip, 401 on main).
- **A8:** the log test now drives and asserts all six passwords absent. That is 6 subtests, each with three assertions (server log, logging records, file descriptors).
- **5110's A7:** the latency figure is struck and dated (cosmetic note in Advisory A2).

## 5. My A4 / 5110's A3: the cited records
- The register names five records that are not on main. Measured with `git ls-tree` at `e397136c5`, at `origin/main` `659efeedd` and at the tip, all five are absent at all three: `RULINGS_2026-10-13.md`, `INV-LOGIN-LOG-1-5093.md`, `floors/DOOR-AC16-b-r3-5029.md`, `DOOR-LOGIN-a-5109.md`, `DOOR-LOGIN-b-5110.md`.
- `FOUNDER-BATCH-2026-10-11.md` is present at all three, with 0 matches for `LOGIN-LOG-1`.
- The register's statement of this is exact.

## 6. Multisets
- **The witness, +57 −5.** All five removed lines come back in extended form: the F2 comment, the F4 comment's closing line (its "." becomes ";"), two NOT WITNESSED comment lines, and the subtest tuple's closing line.
- Assertion calls go from 8 to 11, and none of round 1's is missing. The three new ones are the descriptor count, F5's length check and F5's status check. The tests go from 3 to 4.
- **The register, +14 −0**, appended after entry 32. Round 1's lines stand, and the false sentence is corrected by a dated note, as the append-only law requires.

## 7. Module runs at the tip, one per call
The witness ran in `tip/`; everything else in `idx/`.

| Module | Result |
|---|---|
| witness | 4 OK |
| `test_session` | 18 OK |
| `test_session_oidc` | 40 OK |
| `test_health_seam` | 31 OK |
| `test_section22_seal` | 12 OK |
| `test_api` | 23 OK |
| `test_suite_integrity` | 6 OK |
| `test_fictional_register` (indexed) | 13 OK |
| `test_stranger` (indexed) | 34 OK |

- `check_pins.py`: ✓, as in §3.
- `tools/archmap.py --check`: "byte-equal to regeneration".
- **Person-data guard** (`check_landing.py`, read-only from W): over `5de732424..3fe1f0ee3`, "✓ clean over 86 added line(s) in 4 file(s)" (9+14+6+57). Over the whole unit `e397136c5..3fe1f0ee3`, "✓ clean over 377 added line(s) in 12 file(s)".
- Both landing-checker runs give `✗ REFUSED — check(s) 1, 3`, because no maker commit carries a basis. The sealed path in round 2's delta is `evals/check_pins.py`.
- **Ruling 123:** 14 bound files, 0 digest mismatches, none in round 2's diff.

## BLOCKING
**None.**

## Advisory
- **A1. The three named ceilings are real, and no cure is demanded.**
  - A replaced `sys.stdout`, an encoded password and a non-constant-time compare each stay green (O5 under `-b`, O8, O7, all driven).
  - The block names them truthfully, and the gate does not run under `-b`.
- **A2. The latency strike is not a byte-for-byte strike, which is cosmetic.**
  - The original bytes were "~6-10ms". The docstring now strikes "~~about 6-10ms~~", re-worded probably because `~` collides with Markdown's `~~`.
  - The register quotes the original correctly.
  - The "about 4 ms" figure is door 5110's measurement, relayed. I did not time anything.
- **A3. Conditions carried from round 1, still open and the hand's.**
  - My A5: the landing must be one commit, or every commit in the range must carry `Landing-Basis: founder 2026-10-13 · rulings 259 (class 6) and 270`. Round 2 adds a second sealed-path commit (`8d433ab2d`, `check_pins.py`), and the delta is again REFUSED on checks 1 and 3.
  - My A7: bcrypt must be installed in the gate's interpreter on this machine.
  - My A4: the five records named above must land with or before this unit.
- **A4. The rebase onto `origin/main` `659efeedd`.**
  - Main's register already carries `## 32 (provisional)` (its line 727), so this entry becomes 33.
  - Main's move since `e397136c5` overlaps this unit only in `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`.
  - No sealed path moved on main since the base (an empty `git diff --name-only` over all twelve), so the seal stays exact if the merge leaves the sealed files alone.
  - After the rebase: re-run `archmap --check` and `check_pins.py`, then a records read of the rebased tip.

## Could not verify
- Door 5110's latency figure.
- CI on Linux or Python 3.12, and a Docker build. Neither was run.
- The rebased tip, which does not exist yet.
- Ruling 274 itself: I read the hand's untracked record of it, not his act.
- The full oracle and `land.sh`, which are on the never-line.

**Disclosures.**
- I re-read door 5029's round-3 report, lines 128–136, and both saved round-1 door reports in H, read-only.
- Everything I wrote is under `…/scratchpad/5109/r2/` (the captures `*.out`, and the copies `tip/`, `work/` and `idx/`), plus my scratch script `bin/sab.py`, extended with O6, O7 and O8.

SAFE
