*Saved verbatim by the orchestrating hand from door 5110's round-2 SubagentHandback message (DOOR-LOGIN-b round 2, the ruling-64(b) bypass door over LOGIN-LOG-1's delta `5de732424..3fe1f0ee3`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:00 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5110, round 2: ruling 64(b) bypass door over LOGIN-LOG-1, delta `5de732424..3fe1f0ee3` on `claude/login1-5105`

**No blocking finding in round 2.** None of the checks I enumerated before and after is weakened, skipped or given a bypass. The round-1 SAFE stands.

**Clock and state** (`date`): start Tue Oct 13 12:45:23 IST 2026, close Tue Oct 13 12:58:26 IST 2026.
- W at start and close: porcelain `0`, HEAD `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`.
- Containers named 5110: 0 at start and 0 at close.
- I wrote nothing in W or H. Every file I wrote is under `…/scratchpad/5110/r2/`.

**The four commits** (numstat `git diff --numstat 5de732424 3fe1f0ee3`):

| Commit | File | + | − |
|---|---|---|---|
| `62ac70679` | `tests/test_login_never_logs_the_password.py` | 57 | 5 |
| `8d433ab2d` | `evals/check_pins.py` | 9 | 0 |
| `521912230` | `api/session.py` | 6 | 1 |
| `3fe1f0ee3` | `exchange/CHECKER_CHANGES.md` | 14 | 0 |

The tip was exported with `git archive 3fe1f0ee3 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. The export holds no `*DOSSIER*`, `crucible/ANSWERS*` or `.env`. bcrypt 5.0.0 comes only from `scratchpad/5110/site`. No password or hash is printed below.

## Charge 1: `evals/check_pins.py` +9, and the sealed check

**Comments only.** `scripts/astdiff.py` comparing `5de732424` with `3fe1f0ee3` gives:
- node-type multiset delta `{}`;
- docstring-stripped AST dump diff of `0` lines.

So `CANON_SECTION22_MANIFEST`, `CANON_SECTION22_SHA256`, `_BEGIN`/`_END` and `section22_manifest()` are all unmoved. Re-derived at the tip with the file's own extractor:
- `sha256(derived manifest) = d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`
- `derived == CANON_SECTION22_MANIFEST: True`
- `check_pins.py`: vision, contract and floors ✓; `• §22 seal: ✓ intact (5 blocks)`; canonical set ✓; exit 0.

**The dated correction is honest against door 5029's A3** (`floors/DOOR-AC16-b-r3-5029.md:131–134`).
- The door wrote: "Pre-existing design, outside the unit" and "Worth a docket line beside QUEUE-AUTH-1; not this unit's to cure."
- The correction says the round-1 entry "promoted a recommendation to a demand". It renders A3 as "pre-existing design outside its unit, worth a docket line and not its unit's to cure". That is unquoted and faithful.
- It moves the demand to item 51. That item exists in `FOUNDER-BATCH-2026-10-11.md:365` ("### 51 — LOGIN-LOG-1: … the one small cure needs a dependency you pin").
- Ruling 270's question names item 51, and ruling 274 (`RULINGS_2026-10-13.md` line 43) reads "Your rulings are your act for this pin".
- The entry above it stands unedited; the correction is appended.

**SEALED ∩ round-2 diff = `['evals/check_pins.py']` only** (`r2/sealed3.py`, synthetic trailers over the real paths and shas):

| Basis | Round-2 delta | Whole unit, `e397136c5..3fe1f0ee3` (5 sealed paths) |
|---|---|---|
| `founder 2026-10-13 · rulings 259 (class 6) and 270` | ADMIT (`✓ 1 sealed path(s) touched, every commit in range declares the founder's own dated word`) | ADMIT |
| `founder 2026-10-13 · anything at all` | ADMIT | ADMIT |
| `founder 2026-02-30` | REFUSE | REFUSE |
| `unattended` | REFUSE | REFUSE |
| no basis | REFUSE | REFUSE |
| the maker's commits as committed | REFUSE | REFUSE |

## Charge 2: the widened witness

**AST, before → after.** Removed node types `{}`. Assertion sites go from 10 to 13 (`assertEqual` 7→10; `assertTrue` 1, `subTest` 1, raise 1 unchanged). What moved:
- the subTest loop goes from 3 secrets to 6;
- each subtest gains an fd-level assertion, `sum(secret in ln for ln in printed.splitlines()) == 0`;
- a new F5 test asserts `(40, 80)` and a 200 for the multibyte seat.

The (200, 401, 401) status assertion, the positive control, F3 and F4 are unchanged. The −5 lines are comment lines plus one tuple line that grew; no assertion is weakened.

**The fd-level F2 measures its claim.** fds 1 and 2 are pointed at a `TemporaryFile` around the drive, with flushes before the restore. The oracle runs `python -m unittest <modules>` with piped stdout/stderr and no `-b` (`evals/statespec_shards.py:353–355`). So the capture is live in the gate, not only on my machine.

**Sabotages of `session.py`.** Each was applied to a copy and restored (`restored; cmp equal: True`); the final `diff -rq r2/tip r2/sab` exits 0.

| Sabotage | Result |
|---|---|
| Round-1 A1 re-driven: `print(..., password, file=sys.stderr)` | **now red**: `FAILED (failures=6)`, ×6 `1 != 0 : the process wrote the password to its stdout or stderr (the lines are counted, never shown)` |
| O3: a character cut `password[:72].encode()` | `FAILED (failures=1)`, `401 != 200` on F5 |
| Mine: a logger with `propagate=False` and a `StreamHandler()` | `FAILED (failures=6)`: the root-logger check misses it and the fd check catches it |
| Mine: `os.write(2, …password…)` | `FAILED (failures=6)` |
| Mine: `print(password)` to stdout, plain run | `FAILED (failures=6)` (block-buffered stdout, flushed inside the window) |
| Mine: the same print under `unittest -b` (a replaced `sys.stdout` object) | `OK`. This is exactly the gap the NOT WITNESSED block names; the oracle does not run `-b` |
| Mine: a logger with `propagate=False` and a `FileHandler` to a log file | `OK`, while the file received 10 password-bearing lines (counted, never shown). Not named in the NOT WITNESSED block (see A1) |
| Main's `session.py` put in place | `FAILED (failures=7)`: six `DETAIL … <redacted>` leaks plus `500 != 401`. The capture holds 0 fictional password strings and 0 multibyte password runs |

At the tip the witness gives `Ran 4 tests in 20.801s` · `OK`.

## Charge 3: `session.py` +6 −1

Docstring only. Docstring-stripped AST diff is 0 lines and the raise count is 17 = 17. Both new sentences match what I measured in round 1:
- "a CORRECT `$2b$` hash now signs in, where pgcrypto refused it": my round-1 probe gave `pgcrypto verifies a bcrypt-minted $2b$ hash: False`.
- The struck latency figure, "about 4 ms, on main and on this cure alike, on one machine": my round-1 medians were 3.94 ms and 4.26 ms.

## Charge 4: ruling 123 and the register

**RULING 123:** `r2/r123.py` over `e397136c5..3fe1f0ee3` gives:
- 14 bound files;
- `bound ∩ diff: []`, which also covers the delta;
- `stranger_sources.json in diff: False`;
- `check_source: PASS (returned contract with 14 files)` on the round-2 indexed tip.

**`CHECKER_CHANGES.md` is append-only.** Numstat `14 0`, zero deleted lines; the single hunk is `@@ -740,0 +741,14 @@` and appends after the old end at line 740.
- The note carries every round-2 assertion before → after and every red. The red counts match what I drove: O3 1, the stderr print 6, main 7.
- It quotes my round-1 sentences exactly: "My part is answered: what moved is exactly what the pin needs and nothing else."; "The pin's reach is not weakened".
- Its claim that the cited records are "tracked on the hand's records branch" now holds: `git -C H ls-tree -r --name-only HEAD` (`ef1f1508c`) lists all five records.

## Charge 5: modules at the round-2 tip, one per shell call (`SPINE_TEST_WORKER=5110`)

| Module | Result |
|---|---|
| The witness | `Ran 4 tests in 20.801s` · `OK` |
| `test_session` | `Ran 18 tests in 21.718s` · `OK` |
| `test_session_oidc` | `Ran 40 tests in 43.014s` · `OK` |
| `test_health_seam` | `Ran 31 tests in 19.725s` · `OK` |
| `test_section22_seal` | `Ran 12 tests in 0.349s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 38.750s` · `OK` |
| `test_fictional_register` (indexed copy, 1762 files) | `Ran 13 tests in 12.684s` · `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 4.683s` · `OK` |

Further checks:
- `evals/check_pins.py`: exit 0, as above.
- Person-data guard (check 5, called directly over `5de732424..3fe1f0ee3`): `• person-data: ✓ clean over 86 added line(s) in 4 file(s)`; recount `86 over 4 paths`. Hash-shaped and key-shaped strings on the added lines: 0.

## BLOCKING

**None.**

## Advisory

- **A1. The NOT WITNESSED block does not name file-based application logs.** A logger with `propagate=False` and a `FileHandler` stays green: driven `OK`, while the log file received 10 password-bearing lines.
  - It escapes both the root-logger check and the fd check. The shipped code has no such handler, so no path is open.
  - One clause in the NOT WITNESSED block would make the disclosure total.
- **A2. The replaced-`sys.stdout` gap is real, named and outside the gate.** A print under `unittest -b` stays green (driven). The oracle runs without `-b` (`statespec_shards.py:353–355`), so this is only a caution for anyone who runs the witness under a buffering runner.
- **A3. Round 1's remaining advisories are carried, not cured.** These are the maker's "Not cured, named" items: the workflow install line is tied to the declaration only through the drift guard and the seal (round-1 A6), and the gate interpreter needs `bcrypt==5.0.0` installed (round-1 A5). Register numbering 32 → 33 and the rebase onto `659efeedd` are the hand's; I have not read that merge.

## Could not verify

- The rebase onto `origin/main` `659efeedd` and its merge of `ARCHITECTURE_MAP.md` and `CHECKER_CHANGES.md`. They are not built, so not read.
- No CI run, no Python 3.12, no Linux, no Docker image build.
- The full oracle was not run (outside my lane).
- Door 5109's round-2 findings were not read.
- Whether ruling 274's declaration satisfies the founder's own reading is his record. The machine check reads only the shape and the date.

SAFE
