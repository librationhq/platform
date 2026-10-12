# DOOR-LED3-e: third-vantage bypass door (ruling 64(b)) over the LED-3 cure delta. Worker 4889

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**I did not save this as a file.** The harness tells sub-agents not to write report `.md` files, and my standing walls say to write nothing in any worktree. Both outrank the brief's "also try". This text is the whole report, for the root to save at `…/led/DOOR-LED3-e-cure-bypass.md`. Clock: 2026-10-11 05:19 IST (`date`).

**Subject**
- BEFORE is `b51c980b4`. AFTER is `a0b48b8a85ac95f665510397c832ba4a3d88eb2a`.
- `git diff --stat` touches 6 paths: `tools/stranger.py` (+9/−5), `test_stranger.py` (+9/−1), three register files (each 1/1), and `HANDOFF.md` (+40).
- W stayed at `a0b48b8a8` throughout, and `status --porcelain` printed 0 lines at the end. The main worktree's status was the same three entries at start and end.

**Method**
- I made `git archive` copies of `b51c980b4`, `a0b48b8a8` and `5394d7f0e` with the walled paths excluded. The walled-pattern `grep -c` over each tar listing gave `0`.
- Each copy got its own `REGISTER.forward.diff` (`apply` 0, `cmp` to the postimage 0). The AFTER `stranger.py` sha256 `e8e8c995…` equals the postimage's pin.
- Every sabotage ran in a fresh `cp -Rc` clone under `S=<scratchpad>/4889/`, using `python3 -I -B`. The exceptions are the `tools/json.py` and verifier stdlib-shadow drives, which ran as scripts under `-B` so `sys.path[0]` is real.
- Environment: Python 3.14.3, macOS (APFS).
- Controls: `check_source` gives `OK; files bound: 15` at both shas, and `test_stranger` gives `Ran 35 failures 0 errors 0 OK` at both.

## 1. Before and after

**`check_source` (`tools/stranger.py`, BEFORE line → AFTER line)**

| id | clause | lines | status |
|---|---|---|---|
| S1 | `required_ids == capture.REQUIRED` | 135 → 135 | unchanged |
| S2 | register keys = the hard-coded 15 | 150 → 150 | unchanged |
| S3 | per-file sha256 | 153 → 153 | unchanged |
| S4 | re-check after replay, and in `validate_child` | 199, 251 → 203, 255 | unchanged |
| N1 | `tools/__init__*`, any root | 161 → 162 | unchanged |
| N2 | `<stem>/` directory | 165 (one `or` chain) → 165 (own `if`), any root | unchanged in effect |
| N3/N4 | `find_spec` origin is None or ≠ `root/name` | 164-166 → 168-171 | **changed: only when `root.resolve() == ROOT` (:167)** |
| X | the verifier is exempt | :164 → :164 | unchanged |

- **AST check.** Remove the shadow `for` loop and `stranger.py` is AST-equal BEFORE vs AFTER (`scripts/astcmp.py`: `True`). So N1, S1–S4 and everything else are byte-equivalent in code; only comments moved (:158-160).
- **The import root is unchanged.** When `root.resolve() == ROOT`, AFTER raises the same message as BEFORE for the same set of names, in sorted order. The one difference: `find_spec` is no longer called for a name that N2 has already refused. Both versions refuse there.

**What a caller with another root loses: N3 and N4.** N3 is "spec None / no origin" and N4 is "the origin is not `root/name`". What such a caller keeps is S1, S2, S3, N1 and N2.
- **BEFORE, the lost clauses refused every clone, honest ones included.** Driven with `scripts/clone.py`: an unplanted clone gave `Refused: source is shadowed: packages/spine/tests/__init__.py`. Those clauses compare in-process origins, which sit under the import root, with `clone/…`. That is door 4886's B1 mechanism. So for a foreign root they never judged the clone.
- **Who relies on it.** At AFTER, `git grep -n check_source` outside `exchange/` finds these callers:
  - `stranger.py:187`, `:203` and `:255` use the default root.
  - `stranger_ceremony.py:91` calls `check_source(ROOT)` with its own `Path(__file__).resolve().parents[1]` (:16), so it is the import root. Driven over a `.so` plant through three spellings: `Refused: source is shadowed: tools/ledger_disposition.py | ceremony ROOT == stranger ROOT: True` each time.
  - `test_stranger.py:346`, `:366`, `:470` and `:516` use the default root.
  - `test_stranger.py:431` and `:435` pass a clone. That is the witness, and it is the only foreign-root caller. No lawful caller outside the witness ever relied on N3/N4 for a foreign root.

**Is the `.resolve()` comparison robust?** Yes, driven with the extension plant `x_so_after`, AFTER, `scripts/drv.py`:
- import via `/private/tmp/…`, default root: `Refused: source is shadowed: tools/ledger_disposition.py | … import-root branch: True`
- import via `/tmp/…` (`/tmp -> private/tmp`), default root: the same line, branch True
- import via `/private/tmp`, root passed as `/tmp/…`: the same line, branch True
- import and root both through a directory symlink `lnk_so_after`: the same line, branch True

**`test_stranger` assertions.** The AST walk (`scripts/asserts.py`, `assert*`/`fail*` calls plus `assert` statements) gives:
- BEFORE: **103** assertions in 35 tests. AFTER: **106** in 35 tests.
- Removed: none. Added: 3, all in `test_source_drift_and_loader_error_refuse_before_execution`:
  - a new `assertRaises` at :430;
  - `assertEqual` at :432, the directory message;
  - `assertEqual` at :436, the drift message.
- The old `assertRaises` (:434) now binds `as refused`.
- The rest of the module is AST-equal outside that test (`True`).

## 2. Bypass hunt (AFTER, register applied); every verdict is driven

Door 4885's cases, each run at BEFORE and AFTER (`scripts/cases.py`). Every verdict is identical at the two shas except the last row:

| case | AFTER, verbatim | BEFORE |
|---|---|---|
| timestamp pyc, poisoned | `check_source OK; files bound: 15 \| guard POISONED: True \| flags dont_write_bytecode: 1 isolated: 1` | identical: pre-existing |
| unchecked hash pyc | identical line | pre-existing |
| `tools/json.py`, run as a script in `tools/` | `path0 is tools/: True \| check_source OK; files bound: 15 \| guard POISONED: True / SHADOW tools/json.py executed` | pre-existing |
| in-process `sys.modules` injection | `sys.modules injection: check_source OK; files bound: 15 \| guard POISONED: True` | pre-existing |
| guarded injection in `packages/__init__.py` | `check_source OK … POISONED: True`; `test_stranger` `Ran 35 failures 0 errors 0 OK` | pre-existing |
| relative symlink / absolute symlink / hardlink | `check_source OK; files bound: 15 \| guard POISONED: False` ×3 | identical |
| hardlink, edited through the other name | `Refused: source differs from reviewed contract: tools/ledger_disposition.py` | identical |
| `tools/Ledger_Disposition/__init__.py` | `Refused: source is shadowed: tools/ledger_disposition.py` | identical |
| `verifier/verify_libration_export/` + `verifier/__init__.py` | `check_source OK` (exempt) | identical |
| `verifier/json.py`, verifier run by path | `check_source OK`; the run prints `SHADOW … executed` | pre-existing |
| one guard byte + register re-pinned (A3) | `check_source OK` | identical |
| register drops the guard | `Refused: source contract coverage changed`; `test_stranger` `Ran 35 failures 4 errors 44 FAILED` | identical |
| careful checker shadow `tools/stranger/__init__.py` (skips the guard digest and every shadow clause) + gutted guard | `check_source OK`; `test_stranger` `failures 2`: :357, and the drift test `Refused not raised` | `failures 1` (:357 only): **stronger now** |

**New to this delta: a clone root (not the import root), `scripts/clone.py`**

| plant | AFTER | BEFORE |
|---|---|---|
| none | `returned contract (ADMITTED)` | `Refused: source is shadowed: packages/spine/tests/__init__.py` |
| `tools/ledger_disposition/__init__.py` (the guard copied) | `Refused: source is shadowed: tools/ledger_disposition.py` | the `packages/spine/tests/__init__.py` line |
| `tools/__init__.py` | `Refused: source is shadowed: tools/__init__.py` | the same |
| `tools/ledger_disposition.cpython-314-darwin.so` beside an intact `.py` | **`ADMITTED`** | the `packages/…/__init__.py` line |
| `stranger_capture.cpython-314-darwin.so` | **`ADMITTED`** | the `packages/…/__init__.py` line |

- **The extension in a clone is admitted.** At BEFORE it was refused, but only as part of B1's blanket refusal. At LED-2's base no shadow clause existed. The `ponytail:` at :158-160 names this ceiling and the upgrade (PathFinder over root).
- **Judgment: not a route that matters.**
  - Calling `check_source(clone)` imports nothing from the clone.
  - Every process that imports the bound modules (the `_child` at :187, `validate_child` at :255, the oracle shard, the ceremony) calls it with its own import root. There the origin clause runs: the plants' `-I -B` child refuses the `.so` (the `N34_off` sabotage below turns that plant red).
  - No lawful caller needs import resolution for a foreign root.

**A process whose root differs from ROOT only by a symlink** is treated as the import root: `lnk_so_after` and the `/tmp` spelling above give `import-root branch: True` and refuse the `.so`.

**The drift witness**
- **One raise site.** `source differs from reviewed contract:` is raised at exactly one place, `stranger.py:154`. The name in the message comes from the loop variable. No shadow clause emits that text, so a wrong clause cannot satisfy :436 without being written to forge this very string.
- **Ordering: both clauses are witnessed on one clone.**
  - :429 plants the directory, and :430-432 expect N2's message.
  - :433 writes the drift with the directory still present. S3 (:153) runs before N1/N2, so the digest message wins.
  - Under an S3 gut, N2 answers with `source is shadowed: tools/ledger_disposition.py` instead, and the test goes red (driven, §3).
  - Under an N2 gut, :430 gives `Refused not raised`.
- **What the exact message does not prove (A2).** It proves the digest compare fired. It does not prove the compare used the register.

## 3. Nothing red turned green (gut, register re-pinned for `tools/stranger.py`, `test_stranger` whole; `scripts/guts.py`)

| sabotage | BEFORE | AFTER |
|---|---|---|
| S1 → `if False:` | `Ran 35 … OK` | `Ran 35 … OK` |
| S2 | `OK` | `OK` |
| **S3** (`if capture.digest(...) != expected:` → `if False:`) | **`Ran 35 failures 0 errors 0 OK`** | **`FAIL … test_source_drift_and_loader_error_refuse_before_execution \| + source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py / Ran 35 failures 1`** (cured) |
| S4 | `OK` | `OK` |
| N1 off | — | `failures 1` (plant `tools/__init__.py`) |
| N2 off | — | `failures 2` (plant `…/README`; the drift test `Refused not raised`) |
| `root.resolve() == ROOT` → `False` | — | `failures 1` (the extension plant) |
| → `True` (B1 back) | — | `failures 1` (the drift test, diff line `+ source is shadowed: tools/ledger_disposition.py`) |
| → `root == ROOT` (no resolve) | — | `OK` (unwitnessed) |
| N4 without `.resolve()` | — | `OK` (unwitnessed, as at BEFORE per the maker) |

**The LED-2 doors' five `check_source` sabotages (`scripts/sab.py`), identical at BEFORE and AFTER:**
- one byte: `Refused: source differs from reviewed contract: tools/ledger_disposition.py`
- gut: the same line
- early (the `_refusals` rename): `… packages/spine/tests/test_capability_ledger.py`
- drop: `Refused: source contract coverage changed`
- extra key: the same line

## 4. Discovery unchanged
- **Glob:** `evals/statespec_shards.py:140` reads `GLOB = "test*.py"`.
- **No new subpackage:** `git diff --name-status b51c980b4 a0b48b8a8 -- packages/` prints only `M packages/spine/tests/test_stranger.py`. The test subdirectories are `corpus` and `golden` at both shas.
- **No skip or try/except in the changed test:** `grep -cE '\bexcept\b|try:|skip|SkipTest|expectedFailure'` gives 9 BEFORE and 9 AFTER over the module, and 0 over :418-443. A looser `except` pattern reads 11 → 13 only because it matches `refused.exception` at :432 and :436.
- **The plants' `-I -B` line (:365):** `caller = [sys.executable, '-I', '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); '`

## BLOCKING

**None.**
- For the import root, every check that existed at BEFORE is code-equivalent at AFTER, and every driven bypass verdict is unchanged.
- The only narrowing (N3/N4 for a foreign root) removes a clause that, for a foreign root, only ever refused, honest clones included. No lawful caller relies on it.
- S3's gut is red again.

## Advisory

- **A1. On case-insensitive APFS, a case-variant spelling of the import root falls into the clone branch.** That direction fails open.
  - Driven: import `x_so_after`, root passed as `X_SO_AFTER`, gives `check_source OK; files bound: 15 | … import-root branch: False`, although the process imports that `.so`. BEFORE refused (the blanket reason).
  - `Path.resolve()` does not canonicalise case.
  - No caller passes a case-variant root: the only explicit-root product caller passes its own `__file__`-derived ROOT, driven True three ways.
  - `root.samefile(ROOT)` would close it. Neither `.resolve()` in :167 nor the one in N4 has a witness (§3).
- **A2. The drift witness proves that the digest compare fired, not that it compared against the register. This is pre-existing.** Two partial S3 guts stay green at AFTER and at LED-2's `5394d7f0e` (`Ran 34 … OK`, driven):
  - comparing the clone with `ROOT`'s bytes instead of `expected`, which leaves the real root's binding unchecked;
  - exempting `tools/ledger_disposition.py` from the digest loop.

  One more case would bite both: tamper a clone's register digest for the guard and assert the refusal names it.
- **A3. S1, S2 and S4 guts stay green at both shas.** This is door 4885's A1, unchanged.
- **A4. Every route in door 4885's A2 is still open, with verdicts identical to BEFORE:** pyc poisoning, a `tools/<stdlib>.py` shadow, a guarded `packages/__init__.py` injection, `sys.modules` injection, the verifier stdlib sibling, and the same-tree re-pin.

## Could not verify
- I ran no full oracle, CI, Linux or Python 3.12.
- I ran `test_stranger_ceremony`, `test_stranger_namespace`, `test_suite_integrity` and `test_capability_ledger` on none of my sabotages.
- I planted no `.pth` or `sitecustomize`.
- I tested the case-variant behaviour on APFS only.
- I did not drive A2's proposed witness.
- Scratch is left under `S/` (`scripts/`, `c_*`, `g_*`, `s_*`, `clones/`, `x_so_*`) for re-check.

SAFE
