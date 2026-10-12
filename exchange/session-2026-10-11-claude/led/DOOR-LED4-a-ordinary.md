*Saved verbatim by the orchestrating hand from worker 4909's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:17 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR-LED4-ordinary: door 4909 over `claude/led3-shadow-refusal-4873` at `9279bf362`

**Setup.** I built none of LED-1 to LED-4. Clock: 2026-10-11 06:14 IST, read with `date`. W is at `9279bf3629089b90815330e01347cfee24c6604e`; at the end, `status --porcelain --ignored | wc -l` gave `0`.
- **Copies.** All under `<scratchpad>/4909/`, taken by `git archive`. The walled paths were excluded at extraction, then `rm -rf`'d without being opened.
  - `tree`: the tip, with its forward diff applied (`apply --check` 0, `apply` 0, `cmp` against the postimage 0).
  - `led3`: `a0b48b8a8` with its own diff applied (`cmp` 0).
  - `unapplied`: the tip with no diff applied.
- **Environment.** Python 3.14.3 on macOS 26.6.2 arm64, APFS. `$TMPDIR` folds case (`TREE exists: True`). The copies hold 0 `__pycache__`.
- **Control.** `Ran 38 tests in 6.833s` / `OK`.
- **What I read.** `M-LED4-report.md`, `DOOR-LED3-b-bypass.md`, `DOOR-LED3-d-cure-ordinary.md` and `DOOR-LED3-e-cure-bypass.md`. The brief's `-d-delta-`/`-e-delta-` names do not exist (A5).

## Mandate

### 1. Sabotages
Driver `scripts/sab.py`. Each sabotage ran in a fresh `cp -Rc` copy as a one-hunk replacement (asserted unique), with `tools/stranger.py` re-pinned in the applied register, and `test_stranger` run whole.

| sabotage (line at tip) | verbatim result | maker's claim |
|---|---|---|
| S1 `:135` → `if False:` | `(case='selection')` `AssertionError: Refused not raised` · `Ran 38 tests in 5.628s` · `FAILED (failures=1)` | holds |
| S2 `:150` | `(case='coverage dropped')` and `(case='coverage added')`, both `Refused not raised` · `FAILED (failures=2)` | holds |
| S4 child `:204` → `if False:` | `(case='file')` `Tuples differ: (0, None) != (1, 'Refused: source differs from reviewed[35 chars].py')`; `(case='file and register')` `(0, None) != (1, 'Refused: source changed during replay')` · `FAILED (failures=2)` | holds |
| S4 parent `:256` reads the register JSON unchecked | `Refused not raised` · `FAILED (failures=1)` | holds |
| `:168` back to `root.resolve() == ROOT` | `(spelling='TREE')` `Tuples differ: ('admitted\n', []) != ('admitted\n', ['packages.spine.tests.stranger_capture.Re[52 chars]py'])` · `FAILED (failures=1)` | holds |
| `:171` back to the `.resolve() !=` compare | `(spelling='TREE')` `('', ['packages.spine.tests.stranger_captur[61 chars]py']) != ('admitted\n', …)` · `FAILED (failures=1)`. The honest variant is falsely refused, so this fails closed. | holds |
| B1 restored, `:168` → `if True:` | ERROR ×2 (`Refused: source is shadowed: packages/spine/tests/__init__.py`); FAIL ×4, three drift-after cases plus the drift test `'source is shadowed: packages/spine/tests/__init__.py' != 'source is shadowed: tools/ledger_disposition.py'` · `FAILED (failures=4, errors=2)` | holds |

**The two A2 guts, also driven.** The root-bytes compare gives `FAILED (failures=2)` and the guard-exempt gut gives `FAILED (failures=3)`. Both match the maker.

**Answer.** Every new witness fails at the point the maker names.

### 2. Are the stand-ins honest?
I traced the one test with `sys.settrace` (`scripts/trace_s4.py`; result `run 1 failures 0 errors 0`).

- **`check_source` calls, by caller and line:**
  - `('child', 188, …replay-none)` and `('child', 204, …replay-none)`, then the same pair for `replay-file` and for `replay-file and register`;
  - `('validate_child', 256, …parent-root)` twice;
  - `('completed_child', 626, …/tree)`, which only builds the fixture.
- **`child()` lines executed:** 183–191, 193–197, 199–201 and 203–214. Lines 192, 198 and 202 are the three refusals the test does not provoke.
- **Where the stand-ins enter:** only at three lines:
  - `:196`, the loader, which returns an empty suite;
  - `:200`, `run_suite` replaced by `replay`, seen called from `:200` three times;
  - `:203`, `complete_exports`, which returns `{}`.
- **What runs for real:** everything else. That is the Store, the OpenSSL check, Capture, `capture.activated`, the `tests_complete` check, both `check_source` calls, `store.audit()`, the catch-all at `:208–212` and `write_json`.
- **`validate_child` lines executed:** 219–226, 228–231, 233–236, 238–239, 241–244, 246–248, 256–259 and 261–262, including the real `validate_lifecycle` and `audit_exports`.
- **Verdict: honest.** The assertions are on the real child's exit code and report. The `'file'` case shows that `:204` calls `check_source` (S3 raises inside it). The `'file and register'` case shows the `!= source` compare.
- **Scope.** The child's calls take the clone branch, so the find_spec clause is not exercised there. That is not S4's subject.
- **The class-level `loadTestsFromNames` patch** is confined to the `with` block at `test_stranger.py:509–513` and restored on exit.

### 3. Local gate or CI
- **The gate.** `scripts/land.sh:537` runs `evals/run_evals.py`. Its `spine-statespec` row (`run_evals.py:65`) sweeps `test*.py` (`statespec_shards.py:140`).
- **CI.** `ai-code-gates.yml:108` runs the same oracle on `ubuntu-latest` (`:42`) with Python 3.12 (`:53`).
- **CI's subTest set, simulated.** `scripts/nocase.py` sets `variant.exists()` → `False` in the unbound test, on the already-sabotaged copies, on macOS:
  - samefile revert: `Ran 38 tests in 5.532s` / `OK`
  - origin revert: `Ran 38 tests in 5.947s` / `OK`
  - B1 restored: `FAILED (failures=4, errors=2)`
  - S1: `FAILED (failures=1)`
- **Witnessed in both oracles:** S1, S2, S4 child, S4 parent, B1 restored and the two A2 guts. For CI this rests on the simulation alone.
- **Local gate only:** the samefile and origin reverts, and only on a host whose temp filesystem folds case. CI never witnesses them.

**My judgment: acceptable, not blocking.**
- **The rule I apply.** Under the testing doctrine §1 (S1), a test has signal when a sabotage turns it red. That holds on exactly the host class where the hole exists.
- **Why CI's silence is not a missing witness.** On a case-keeping filesystem `TREE` is a different directory and the register read refuses first, so the reverted code opens no hole there.
- **The gate binds.** By §3.13 the gate is a necessary oracle for every landing that goes through `land.sh`.
- **What is wrong is the silence.** CI prints the same `Ran 38 tests` / `OK` while it checks two fewer sabotages, so the count needs a definition and split (§3.3/§3.14). See A1.

### 4. The `OSError`
Driver `scripts/inject_caller.py`: the frozen caller's body, run after a fake `sys.modules['tools.ledger_disposition']` was injected.

| injected `__spec__` | LED-4 | LED-3 `a0b48b8a8` |
|---|---|---|
| origin `/nonexistent/fictional/ledger_disposition.py` | rc=1 `FileNotFoundError: [Errno 2] No such file or directory: '/nonexistent/fictional/ledger_disposition.py'` | rc=1 `…Refused: source is shadowed: tools/ledger_disposition.py` |
| `None` | rc=1 `ValueError: tools.ledger_disposition.__spec__ is None` | same |
| origin is another existing file | rc=1 `…Refused: source is shadowed: tools/ledger_disposition.py` | same |

**The parent and the child under that injection** (`scripts/inject_parent.py`):
- Control `supervise`: `{'child_exit': 0, 'evidence_complete': True, 'error': None}`.
- Injected `supervise`: `{'child_exit': 0, 'evidence_complete': False, 'error': "FileNotFoundError: …"}`.
- Injected `child()`: `exit 1 | evidence_complete False | error FileNotFoundError: …`.

**How each path handles it:**
- `validate_child` does not catch the exception. It propagates to the `except BaseException` in `supervise` (`stranger.py:286–287`), and `main` returns 1 (`:332`).
- In the child, the catch-all at `:208` takes it.
- The ceremony catches `OSError` (`stranger_ceremony.py:326`; I read this, I did not drive it).

**Answer: fail-closed on every path.** What changed is the exception type, and the message no longer names the module (A2).

### 5. The HANDOFF section and the postimage
Re-derived:
- **Sizes and digests:** postimage 2706 bytes / `e888bba8…`; forward diff 1869 / `0bb14cd4…`; inverse diff 1869 / `b88ccf17…`.
- **One value moved.** `tools/stranger.py` went `e8e8c995…` → `616ab946…`, which is the tip file's sha256.
- **Pins:** `15 of 15` equal their blob, at `445101d7c` and at `9279bf362`.
- **Tests:** 2 + 1 test methods were added, 38 at the tip.
- **The section's counts hold:** "three items" enumerates three, and the cited door files match.
- **Unapplied run:** `Ran 38 tests in 2.097s` / `FAILED (failures=9, errors=46)`.
  - 53 of the 55 failure/error blocks print "coverage changed".
  - The other 2 are unittest's truncated `stranger_captur[41 chars]ed`. That test's caller, run on the unapplied copy, prints `…Refused: source contract coverage changed`.
  - So "one cause" holds.
- **Counts:** every count names its population.
- **Gaps:** the section has omissions, not false statements (A1, A2).

### 6. Stale prose
None found.
- `stranger.py:155–161` matches the code.
- The ponytail comment at `test_stranger.py:534–536` is true; driven: with `TREE` absent, the samefile revert is green.
- The docstrings at `:456–459`, `:485–488` and `:527–531` match what the tests do.
- `resolve() ==` has no hits in the three files.

## BLOCKING

**None.**

## Advisory

- **A1. CI never checks the samefile and origin reverts, and says nothing about it.**
  - The `TREE` subTest is skipped silently (`test_stranger.py:542`), and the HANDOFF section (`:197–200`) does not state the limit.
  - Cure, records: add one sentence to that section saying the `TREE` subTest is the only witness of these two reverts, and that it runs only where the filesystem folds case (the local gate on macOS), never on `ubuntu-latest`.
  - Optional cure, test: always enter a `TREE` subTest and call `self.skipTest(...)` when the variant does not exist. First check what the doors' "no skip added" scans make of that.
- **A2. A non-existent origin now raises `FileNotFoundError` instead of `Refused`.** It fails closed (§4). Still:
  - The refusal no longer names the module.
  - LED-3's `Refused` is gone for this route.
  - The HANDOFF does not say so.
  - Cure: at `stranger.py:170–171`, compute `same` inside `try: … except OSError: same = False` and refuse when it is not the same. Write the witness first and see it red: an absent-origin injection that asserts `source is shadowed: tools/ledger_disposition.py`. The cure moves a bound digest, so it needs a new register and a door.
- **A3. The S4 witness does not pin the re-check after `complete_exports`.**
  - Driven: moving `:204–205` above `:203` gives `Ran 38 tests in 6.507s` / `OK`.
  - Cure: add a subTest whose `complete_exports` stand-in writes the drift (`side_effect=lambda run: drift(tree, False) or {}`) and expects the `'file'` outcome.
- **A4. The S4 witness reaches `check_source` only through `__defaults__`.**
  - The equivalent call `check_source(ROOT)` goes red: at `:204`, `FAILED (failures=2)`; at `:256`, `FAILED (failures=1)`. These are false reds, so the error is on the safe side.
  - The docstring (`:487–488`) already names the mechanism. Cure: add that consequence to the docstring.
- **A5. The brief's door paths are wrong.** It names `DOOR-LED3-d-delta-ordinary.md` and `DOOR-LED3-e-delta-bypass.md`; the files are `DOOR-LED3-d-cure-ordinary.md` and `DOOR-LED3-e-cure-bypass.md`. Cure: correct the brief only.

## Could not verify

- I ran no Linux, Python 3.12, CI or full oracle. CI's subTest set was only simulated, on macOS.
- I did not run the real replay child, which needs a database worker.
- I did not re-run HANDOFF's results for the ceremony, namespace, suite_integrity or capability_ledger modules.
- The ceremony's handling of `OSError`: read, not driven.
- I did not drive the case of a hardlinked origin admitted by `samefile` (same inode, so same bytes). That is door 4910's lane.
- Whether every future gate host's temp filesystem folds case.
- Scratch is left under `4909/` (`scripts/`, `sab/`, `tree`, `led3`, `unapplied`).

SAFE
