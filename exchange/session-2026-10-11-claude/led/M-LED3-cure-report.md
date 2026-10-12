# M-LED3 cure round: maker 4873, door 4886's B1

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Not saved as a file:** the harness refuses sub-agent report files. This text is the whole report. Clock: 2026-10-11 05:05 IST (`date`).

## Subject
- **Worktree:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`, branch `claude/led3-shadow-refusal-4873`.
- **Built on:** `b51c980b4`.
- **New tip:** **`a0b48b8a85ac95f665510397c832ba4a3d88eb2a`**, local only. **NOT PUSHED.**
- **W is clean:** `git status --porcelain --ignored` printed nothing.
- **What I read:** door 4886's report, whole. Its `sabotage.py` and `probe.py` were copied to `<scratchpad>/4873/door4886-copy/`; nothing was written under 4886's directory.
- **Environment:** Python 3.14.3, `PYTHONDONTWRITEBYTECODE=1` and `-B` on every run.
- **Scratch trees:** made with `git archive` with walled paths excluded. The walled-pattern `grep -c` printed `0` (rc 1) for each.

## Commits (numstat)
1. **`8f5acd95af10f3697b4bab194b3f29b566985acb`** "LED-3: a clone root keeps its digest semantics, and the drift witness names its refusal (door 4886 B1)"
   - `9 1 packages/spine/tests/test_stranger.py`
   - `9 5 tools/stranger.py`
2. **`a0b48b8a85ac95f665510397c832ba4a3d88eb2a`** "LED-3: re-prepare the register re-binding after the B1 cure"
   - `40 0 exchange/led3-shadow-refusal-2026-10-11/HANDOFF.md`
   - `1 1` each for `REGISTER-POSTIMAGE.json`, `REGISTER.forward.diff`, `REGISTER.inverse.diff`

## Files at the tip (sha256; lines)
| file | sha256 | lines |
|---|---|---|
| `tools/stranger.py` | `e8e8c995ede142ce298e6e03a0ad32828b68e92306fc18a02d5205d9b7e9218b` | 335 |
| `packages/spine/tests/test_stranger.py` (unbound) | `c4a138b9993eb9752e535116bac756398f6b32eda5c9f13cb808fca8e8f33bb9` | 749 |
| `REGISTER-POSTIMAGE.json` (2706 bytes) | **`63d7cf9453812e3be03c494c29a9dd7aa138a6281623c451d3bfe9dc723f3399`** | — |
| `REGISTER.forward.diff` (1869 bytes) | `ca082cb16bf172ff893e12052ed10bc138058e9b205cf5ecc130e46ab49d3700` | — |
| `REGISTER.inverse.diff` (1869 bytes) | `5608e173ae32f0fec01b19615a4f23ea627d097c645b5a8e5e62e8140b2258a6` | — |
| `HANDOFF.md` | `9bff0bcefd327bb4970fae0028e70ba0fe6665107e6318f96ee0784b85f32d32` | 178 |

## The cure
1. **The drift witness names its refusal.** `test_source_drift_and_loader_error_refuse_before_execution` now asserts `str(exception)` equals `source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
2. **The origin clause is limited to the import root.** It runs only when `root.resolve() == ROOT`. The `tools/__init__*` clause and the `<stem>/` directory clause run for any root. The `ponytail:` now says that a clone root gets the two filesystem clauses alone, with PathFinder over the root as the upgrade.
3. **A clone-root witness of the directory clause.** In the same test, before the drift is written, a planted `tools/ledger_disposition/` directory makes the clone refuse `source is shadowed: tools/ledger_disposition.py`. The drift then refuses `source differs …`.

**Test count:** 35 test methods, unchanged. The drift witness gains 3 assertion calls.

## Red first (copies of `b51c980b4` with its LED-3 diff applied)
- **(1) alone, under the door's sabotage** (the digest raise replaced by `pass`): `FAILED (failures=1)`, with `AssertionError: 'source is shadowed: packages/spine/tests/__init__.py' != 'source differs from reviewed contract: packages/[40 chars]s.py'`.
- **(1) alone, with the checker intact:** `Ran 1 test` / `OK`.
- **(3) against the uncured checker:** `FAILED (failures=1)`, with `AssertionError: 'source is shadowed: packages/spine/tests/__init__.py' != 'source is shadowed: tools/ledger_disposition.py'`.

## Green (copy of `8f5acd95a` with the regenerated forward diff applied)
- **Register:** `apply --check` 0, `apply` 0, `cmp` 0.
- **Frozen caller:** `check_source OK; files bound: 15` (exit 0). An archive of `a0b48b8a8` with its own diff applied prints the same.

| module | result |
|---|---|
| test_stranger | `Ran 35 tests in 5.022s` / `OK` |
| test_stranger_ceremony | `Ran 14 tests in 64.092s` / `OK` |
| test_stranger_namespace | `Ran 14 tests in 0.015s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 40.214s` / `OK` |
| test_capability_ledger | `Ran 4 tests in 4.927s` / `OK` |

- **Inverse diff:** gives back `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.
- **Door's `probe.py` on the cured tree:** `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. Under the door's sabotage it prints `NO REFUSAL`, the same as LED-2's base.
- **The door's exact sabotage (no re-pin) at the cured tip:** `test_stranger` `Ran 35 tests in 5.175s` / `FAILED (failures=1)`. The failure is the drift witness: `AssertionError: 'source is shadowed: tools/ledger_disposition.py' != 'source differs from reviewed contract: packages/[40 chars]s.py'`. Before the cure this run was `OK`.
- **The four plants**, each through the frozen caller (exit 1 each):
  - the extension `.cpython-314-darwin.so`: `Refused: source is shadowed: tools/ledger_disposition.py`
  - `tools/__init__.py`: `Refused: source is shadowed: tools/__init__.py`
  - `tools/ledger_disposition/__init__.py` (the guard copied): `Refused: source is shadowed: tools/ledger_disposition.py`
  - the bare directory `tools/ledger_disposition/README`: `Refused: source is shadowed: tools/ledger_disposition.py`
- **Unapplied, at the cured tip:** `Ran 35 tests` / `FAILED (failures=4, errors=44)`. That is one cause, `source contract coverage changed`, unchanged from before.

## Sabotages on the cured bytes
The bytes equal HEAD (`e8e8c995…`, `c4a138b9…`). The register was re-pinned to the sabotaged bytes and `test_stranger` run whole each time:

| sabotage | result | red |
|---|---|---|
| no `tools/__init__` clause | `FAILED (failures=1)` | plant `tools/__init__.py` |
| no directory clause | `FAILED (failures=2)` | plant `tools/ledger_disposition/README`, and the drift witness (`AssertionError: Refused not raised`) |
| no `find_spec` clause | `FAILED (failures=1)` | the extension plant |
| origin clause for any root (B1 back) | `FAILED (failures=1)` | the drift witness, `'source is shadowed: packages/spine/tests/__init__.py' != 'source is shadowed: tools/ledger_disposition.py'` |
| the door's digest raise gutted | `FAILED (failures=1)` | the drift witness |
| no `.resolve()` | `OK` | none (unwitnessed, as before) |

## Register
- **Regenerated in place** by LED-2's serializer, which reproduced the current register byte for byte.
- **One value moves:** `tools/stranger.py` `15656906…` → `e8e8c995ede142ce298e6e03a0ad32828b68e92306fc18a02d5205d9b7e9218b`.
- **HEAD check:** every postimage digest equals its HEAD blob at `8f5acd95a`, 15 of 15.
- **HANDOFF.md:** a dated section was appended ("Cure of 2026-10-11 (05:05 IST by `date`)"). Its diff removes 0 lines. Applying the register stays the hand's act under ruling 194 with ruling 123's conditions.

## Not done, and why
- No push, no landing, no edit to `tools/stranger_sources.json`, no `CHECKER_CHANGES.md` entry: the brief forbids them.
- No full oracle, CI, Python 3.12 or Linux runs.
- The `.resolve()` sub-clause still has no witness.
- The open routes from my first report are unchanged: `.pyc` poisoning, a `tools/<stdlib>.py` shadow, unbound package `__init__`s, and `sys.modules` injection.

## Concern
`check_source(clone_root)` now checks digests and the filesystem clauses only; it does not check import resolution. That is the intended semantics, and the `ponytail:` names it.

## Revert
- The cure only: `git revert a0b48b8a8 8f5acd95a`.
- All of LED-3: `git revert a0b48b8a8 8f5acd95a b51c980b4 fe04c1db7`.
- The register after application: `git apply exchange/led3-shadow-refusal-2026-10-11/REGISTER.inverse.diff`.

**Branch sha (local, not pushed): `a0b48b8a85ac95f665510397c832ba4a3d88eb2a`.**
