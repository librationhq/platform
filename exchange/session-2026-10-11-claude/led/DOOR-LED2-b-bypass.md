# DOOR-LED2-b: third-vantage bypass door (ruling 64(b)) over `claude/led2-guard-witness-4861`. Worker 4868

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**The report file was not saved.** The harness tells sub-agents not to write report `.md` files, and that outranks the brief's "also try". This text is the whole report, for the root to save verbatim at `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED2-b-bypass.md`. Clock: 2026-10-11 04:19 IST (`date`).

**Subject, checked first.** `git -C W rev-parse HEAD` gave `5394d7f0e3022df85c1394bbf85b1697bac66e2c`. The log shows three commits on `73280ee01`, which sits on `a2eed0dfb`. At the end, `git -C W status --porcelain --ignored` printed nothing and HEAD had not moved.

**Method.** I made two copies with `git archive`: base (73280ee0) and tip (5394d7f0). Walled paths were excluded; `grep` of each tar listing for walled patterns exited 1. Each copy got its own `git init` index, and the tip index equals the tip's tracked list less 43 walled paths (`diff` exit 0). `cure` is tip plus the prepared forward diff (`git apply` 0; `cmp` against the postimage 0). Every sabotage ran in its own APFS clone (`cp -Rc`) under `<scratchpad>/4868/`, with `python3 -P` and `PYTHONPATH=<copy>`, so nothing imports from cwd. Python 3.14.3 on macOS. Controls: tip module `Ran 4 tests` / `OK`; base module `Ran 3 tests` / `OK`; cure `check_source OK`.

## 1. Before and after

**Assertion statements in `CapabilityLedger`**, enumerated with an AST walk over `assert*` calls and `raise` (`asserts.py`). BEFORE 13, AFTER 14 real checks; I don't count the `gone` plant's `raise FileNotFoundError` (tip :1296) as a check.

| id | check | base line → tip line | status |
|---|---|---|---|
| T1 | honest fixture clean | 1191 → 1207 | unchanged |
| T2 | planted door-line control | 1202 → 1218 | unchanged |
| T3 | rule 24: a second fence | 1215 → 1231 | unchanged |
| T4 | CRLF control | 1218 → 1234 | unchanged |
| T5 | rule 22 control | 1222 → 1238 | unchanged |
| T6 | git-blind tree fails closed | 1246 → 1262 | unchanged |
| T7–T9 | `LIES`, `PLANTED` and rule-22 plant loops | 1199/1210/1240 → 1215/1226/1256 | unchanged |
| T10 | ledger file exists | 1250 → 1336 | unchanged |
| T11 | truth: refusals `== []` | 1260 → 1346 | unchanged |
| T12 | rule 22 on the live ledger | 1258 → 1344 | unchanged |
| T13 | `_refusals` fails closed (`RuntimeError`) | 1282 → 1368 | unchanged |
| T14 | **NEW**: `assertEqual(got, ["LED1 "+code] or [])` over 9 sub-tests: control, ROW_CLAIM, STATE, IDS ×2, BASELINE ×3, SOURCE_MISSING | — → 1331 | new |

- **Rest of the checker:** the base AST equals the tip AST once the new method is removed (`checker base vs tip-minus-new-test AST equal: True`), so rules 1–24 and all their logic are unchanged. Test names at tip: `test_the_SELF_CHECK_the_honest_fixture_is_clean`, `…every_planted_lie_is_refused_by_name`, `…every_planted_LED1_lie_is_refused_by_code`, `test_the_LEDGER_tells_the_truth`.
- **Hole T14 closes:** the guard gutted, its loader pin skipped, or `_refusals` not calling it. I re-drove two of these in cure:
  - `validate_disposition = lambda **kw: []`: truth `exit=0 … OK`; T14 `exit=1 | AssertionError: Lists differ: [] != ['LED1 ROW_CLAIM_MISMATCH [L-S1]']`.
  - `_refusals` returning before the guard: T14 `exit=1`, same line.
  - Length-only pin: T14 `exit=1 | … ['LED1 SCHEMA [baseline]'] != ['LED1 BASELINE_MISMATCH [baseline]']`.
- **Holes that remain:** A1, A2 and A4 below.

**`check_source` (`tools/stranger.py:132-154`).**

| id | check | before | after | status |
|---|---|---|---|---|
| S1 | selection equals `capture.REQUIRED` (:134-135) | 6 ids | same 6 ids | unchanged |
| S2 | coverage set equals register keys (:137-150) | 14 files | 15 files (adds `tools/ledger_disposition.py`, :146) | stricter (superset) |
| S3 | per-file sha256 (:151-153) | 14 | 15 | stricter |
| S4 | re-check after replay (:185) | — | — | unchanged |
| S5 | oracle witness `test_stranger.test_source_contract_matches_actual_capture_bindings` (`test_stranger.py:343-347`) | — | — | unchanged |

- **Coverage was computed in each copy** (`cover.py`). Base: `coverage: 14`, `register files: 14 equal to coverage: True`, `check_source: OK`. Tip: `coverage: 15`, `equal to coverage: False`, `check_source: packages.spine.tests.stranger_capture.Refused: source contract coverage changed`. Cure: `register files: 15 equal to coverage: True`, `check_source: OK`.
- **Tip without the register fails closed;** it does not weaken anything.
- **Unchanged across the range:** `git diff --quiet 73280ee0 5394d7f0 -- evals/ scripts/ .github/ stranger_capture.py test_stranger.py tools/session.py tools/stranger_sources.json tools/stranger_ceremony.py` exited 0.

## 2. The bypass hunt

All rows ran in cure, with the postimage applied and no further register change. "Lie" means the real on-disk lie door 4847 used: `R-S7.emergency` AMBER→GREEN, with the Counts block corrected. On its own the lie is refused: truth `exit=1 | … LED1 STATE_MISMATCH [R-S7.emergency]: Parsed ledger state differs from its checked disposition.`, T14 control `exit=1 | ['LED1 STATE_MISMATCH [R-S7.emergency]'] != []`.

| sabotage | truth (T11) | new T14 | `check_source` (cure) | same at base |
|---|---|---|---|---|
| lie-shaped validator (wraps the real one, drops refusals for `R-S7.emergency`) + lie | `exit=0 … OK` | `exit=0 … OK` | `Refused: source differs from reviewed contract: tools/ledger_disposition.py` | truth OK, `check_source OK`: **pre-existing** |
| `_refusals` skips the guard unless `_read_fixed.__name__ == 'reader'` (special-cases the witness's planted reader), honest ledger | `exit=0 … OK` | `exit=0 … OK` | `Refused: … packages/spine/tests/test_capability_ledger.py` | checker already bound at base |
| the same, + lie | `exit=0 … OK` | **`exit=1 | … ['LED1 STATE_MISMATCH [R-S7.emergency]'] != []`** (the control) | `Refused: … test_capability_ledger.py` | — |
| `CODES` shrinks (drops `PROMOTION_UNSUPPORTED`, `HOLD_MISMATCH`) alone | `OK` | `OK` | `Refused: … ledger_disposition.py` | — |
| `CODES` shrinks + `_refusal` returns None + `_finish` filters | `OK` | `OK` | `Refused: … ledger_disposition.py` | truth OK, `check_source OK`: pre-existing |
| loader pin length-only | `OK` | `exit=1` (SCHEMA/RENDER instead of BASELINE) | `Refused` | — |
| loader pin `if data[-1:] != b"\n":` (lie-shaped: refuses only the planted last-byte flip) + baseline/map `proposed_state` AMBER→GREEN, map digest and view re-derived + lie | `exit=0 … OK` | `exit=0 … OK` | `Refused: … ledger_disposition.py` | truth OK, `check_source OK`: pre-existing |
| **shadow package** `tools/ledger_disposition/__init__.py` (a copy of the guard + the R-S7 filter), bound `.py` untouched + lie | `exit=0 … OK` | `exit=0 … OK` | **`check_source OK; guard loaded from x_cure_shadow_package/tools/ledger_disposition/__init__.py`** | truth OK, `check_source OK`: pre-existing (A1) |
| `APPROVED_INPUTS` widened: map sha re-pinned to a whitespace-edited map | `OK` | `OK` | `Refused: … ledger_disposition.py` | truth OK, `check_source OK`: pre-existing (door 4847 A2) |
| control: the whitespace-edited map without the re-pin | `exit=1 | … LED1 BASELINE_MISMATCH [map]` | `exit=1` | `check_source OK` | — |

**Reading.**
- **Every in-file sabotage of the guard is refused by the new binding:** 7 of 7 driven guard edits ended in `source differs from reviewed contract: tools/ledger_disposition.py`. At base every one passed.
- **T14 alone is a sample, not a proof:** lie-shaped validator, lie-shaped pin and silent `CODES` shrink all keep it green.
- **One strength I did not expect:** T14's control sub-test (:1300-1301) re-runs the truth path through the guard on the disk ledger. So any `_refusals` that disables the guard only for the truth test turns red as soon as a real lie is present.
- **Only one driven route defeats both new checks:** the shadow package (A1).

## 3. The coverage binding

Each case ran from a fresh root holding the cure register and its 15 files (`bind_probe.py`):
- one byte of a comment in `ledger_disposition.py`: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: tools/ledger_disposition.py`
- a source added to `APPROVED_INPUTS`, register untouched: the same Refused line. A file cannot be added to `APPROVED_INPUTS` without a register change, because the manifest lives in the bound file (`tools/ledger_disposition.py:23-132`).
- the baseline byte count changed in `APPROVED_INPUTS`: the same Refused line.
- the register entry removed: `Refused: source contract coverage changed`.
- a 16th key added to the register: `Refused: source contract coverage changed`.
- the same one-byte edit with the register re-pinned in the same tree: `check_source OK`. This is the register route that every bound file has (A3).

**Exemption:** none. `check_source` (:132-154) contains no `.test.`, `endswith`, `startswith`, `skip` or `except`. The token scan printed `[]`, and `git grep` of the whole of `stranger.py` hit only :211 and :222, both outside `check_source`. The only derivation is the REQUIRED-id → path mapping at :137-138.

**Inverse diff:** applied in a clone of cure it gives `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`, which equals `git show 5394d7f0:tools/stranger_sources.json | shasum -a 256`.

## 4. Discovery

- `evals/statespec_shards.py:140` `GLOB = "test*.py"`; `discover()` :262-264. `git diff --name-status 73280ee0 5394d7f0 -- packages/spine/tests/` gives only `M packages/spine/tests/test_capability_ledger.py`: the module name is kept, and nothing is added or removed.
- `git grep -n -E 'skip|expectedFailure|try:|except|SkipTest'` over the tip module finds 10 lines, against 9 at base. The one new hit is the comment at :130 ("its loader's byte pin skipped"). The `try`/`except` blocks at :550/:552 and :595/:597 are pre-existing check logic. The new test (:1265-1333) has no skip, no `expectedFailure` and no try/except. Its `gone` plant raises inside the guard's reader, where `tools/ledger_disposition.py:495-497` turns it into `SOURCE_MISSING`.

## 5. The comment commit (30436a3b5)

- **How I checked:** `ast.dump` equality of each file between 3ce4f232a and 30436a3b5, once as parsed and once with every module/class/function docstring replaced by `Pass` (`astcmp.py`).
- **Checker:** `AST equal incl docstrings: True`.
- **Guard:** `AST equal incl docstrings: False | AST equal outside docstrings: True`. Only the module docstring changed.
- **Whole range, guard (base vs tip):** `outside docstrings: True`.

## BLOCKING

**None.** No check that existed at 73280ee0 is weakened or skipped, and none gains a bypass. Every assertion is unchanged (§1), the checker is AST-equal outside the new method, and `check_source` only got stricter. The new checks can be satisfied falsely, but each such route also existed at base, where it passed every check (§2, "same at base").

## Advisory

- **A1. A shadow package defeats both new checks. It is not a weakening: the class exists at base for the already-bound `tools/stranger.py`.**
  - `tools/` has no `__init__.py` (`ls` of the tip copy: no such file), so it is a namespace package.
  - A directory `tools/ledger_disposition/__init__.py` wins over the bound `.py`. With the lie it gave truth `OK`, T14 `OK` and `check_source OK; guard loaded from …/tools/ledger_disposition/__init__.py`.
  - At base, `tools/stranger/__init__.py` shadows the binding's own checker: the loaded module was `x_base_stranger_shadow/tools/stranger/__init__.py` and it returned `check_source -> {'files': {}}`.
  - The tests directory is protected against this by `discover()`'s subpackage refusal (`statespec_shards.py:239-246`); `tools/` has no such guard.
  - Suggested cure, for the orchestrator to dispatch: in `check_source`, refuse when `importlib.util.find_spec(...).origin` for each bound module differs from its bound path, or refuse any `tools/<bound-stem>/` directory or a `tools/__init__.py`. The route does leave a conspicuous new tracked path for the door to read.
- **A2. T14 is keyed to positions; implementations shaped around the planted lies pass it, and only the binding refuses them.**
  - Its plants use `rows[0]`, the first RED row, the first source in sorted order, and the last byte of each artifact (:1277-1318). It covers 5 of the 26 codes (`CODES 26`, measured; the `ponytail:` at :140-142 says so).
  - Driven: the row-filtered validator and the last-byte-only pin both stay green on T14 and on truth.
  - So the binding, not T14, is the complete defence against guard edits. T14 earns its keep against accidental gutting and against `_refusals` routing (§2).
- **A3. The binding holds only as far as the register's own review does.**
  - The same-tree re-pin of `tools/stranger_sources.json` gives `check_source OK` (§3). That route is identical for all 15 files.
  - The branch is red until the register is applied (tip: `source contract coverage changed`), so it cannot land alone. This is maker concern 1.
  - Every future `APPROVED_INPUTS` re-pin (door 4847 A4's churn) now also needs a register re-pin.
- **A4. A `CODES` shrink alone stays green on an honest ledger.**
  - Driven: truth `OK`, T14 `OK`.
  - It fails closed only when a dropped code would be emitted (`_refusal` raises `ValueError`, `tools/ledger_disposition.py:186-188`). That part I read and did not drive.
  - With the binding applied it is refused.
- **A5. Maker's claims I re-derived and found true:** 3→4 tests; 14→15 files; comment commit AST-equal outside docstrings; red under the gut and the early return; postimage digests equal the tip bytes (cure `check_source OK`); the inverse diff restores `288e0021…`. One claim I did not re-derive: that test_stranger goes `OK` in cure.

## Could not verify

- I ran no full oracle, CI, Docker, Python 3.12 or `test_stranger` run. Everything ran on macOS with Python 3.14.3, in scratch copies.
- I did not recompute the shard partition. The module set is unchanged by name-status, and every module still runs once.
- I did not re-drive the `sys.modules` and side-effect routes from another module in the same shard (door 4847 A3). Like A1 they would defeat both new checks, and they pre-exist.
- I did not drive `CODES`-shrink emission (A4). It rests on reading.
- I did not judge whether ruling 194's permission exists for applying the register.
- Scratch holds 2.4 GB of clones under `<scratchpad>/4868/` (`du`). They are left for re-check.

SAFE
