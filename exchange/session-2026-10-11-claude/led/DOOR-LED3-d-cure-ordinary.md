# DOOR-LED3-d-cure-ordinary: ordinary door 4888 over the LED-3 cure delta (`b51c980b4` → `a0b48b8a8`)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

I am door 4888 (Claude Opus 5.5) and I built none of LED-1/2/3. Clock: `date` read 05:08:52 IST at the start and 05:18:11 IST near the end, on 2026-10-11. Python 3.14.3 on macOS.

**What I touched.** I pushed nothing, fetched nothing, started no container and spawned nothing. I did not run `session.py status/resume` or the full oracle.

**W stayed clean.** W is at `a0b48b8a85ac95f665510397c832ba4a3d88eb2a`. At the end, `git -C W status --porcelain --ignored | wc -l` gave `0` and the `__pycache__` count was `0`.

**Method.**
- I made `git archive` tars of `a0b48b8a8` and `5394d7f0e`, excluding the walled paths. A `tar -tf | grep -cE` over the walled patterns gave `0` for both.
- The copies live under `<scratchpad>/4888/`:
  - `c` is the tip with LED-3's forward diff applied;
  - `l2` is `5394d7f0e` with LED-2's forward diff applied.
  - For both: `apply --check` 0, `apply` 0, `cmp` against the postimage 0.
- Every run used `PYTHONDONTWRITEBYTECODE=1` and `-B`, with cwd set by `runin.py`.
- I copied door 4886's `sabotage.py` and `probe.py` to `4888/from4886/` and wrote nothing under `4886/`.

**The report file was not written.** My harness forbids sub-agent report `.md` files, and a door writes nothing in any worktree. This text is the whole report. The hand may save it to `…/led/DOOR-LED3-d-cure-ordinary.md`.

## 1. The delta
- **Numstat.** `git diff --numstat b51c980b4 8f5acd95a` gives `9 1 packages/spine/tests/test_stranger.py` and `9 5 tools/stranger.py`. `git diff --numstat 8f5acd95a a0b48b8a8` gives `40 0 …/HANDOFF.md`, plus `1 1` each for `REGISTER-POSTIMAGE.json`, `REGISTER.forward.diff` and `REGISTER.inverse.diff`.
- **Paths.** `--name-only` gives exactly those 6 paths. There are 61 added lines (`grep '^+'`, which agrees with numstat).
- **Nothing sealed, no canon, no register edit.** `SEALED` at `tools/session.py:108` has 12 entries; the changed paths ∩ SEALED = `[]` and ∩ canon = `[]`. `tools/stranger_sources.json` is not changed.
- **Nothing else in the checker set moved.** `git diff --quiet` over `evals scripts .github tools/stranger_sources.json tools/stranger_ceremony.py tools/ledger_disposition.py tools/session.py stranger_capture.py verifier` gave rc 0.
- **`test_stranger.py` is unbound.** It is not among the current register's 14 names, nor the postimage's 15 (`post.py`: `False`, `False`).

## 2. B1 re-driven (copies of `c`; verbatim)

**(a) Control.**
- The frozen caller, run as written in `POSITIVE-CHECK-SOURCE-CALLER.md:8`: `check_source OK; files bound: 15`, rc 0. The `/tmp` spelling gives the same.
- `test_stranger`: `Ran 35 tests in 5.053s` / `OK`.

**(b) Door 4886's sabotage, no re-pin.** `test_stranger` gives `Ran 35 tests in 5.341s` / `FAILED (failures=1)`.
- `FAIL: test_source_drift_and_loader_error_refuse_before_execution`
- `AssertionError: 'source is shadowed: tools/ledger_disposition.py' != 'source differs from reviewed contract: packages/[40 chars]s.py'`

**(c) The same sabotage plus a re-pin** (`repin.py`: `e8e8c995 -> 2c567639`). `Ran 35 tests in 5.741s` / `FAILED (failures=1)`, with the identical failure and assertion. So the witness bites, not the digest loop.

**(d) B1 restored** (`if root.resolve() == ROOT:` → `if True:`, re-pinned `→ aa21c603`). `Ran 35 tests in 5.246s` / `FAILED (failures=1)` on the drift witness:
- `AssertionError: 'source is shadowed: packages/spine/tests/__init__.py' != 'source is shadowed: tools/ledger_disposition.py'`

**Door 4886's `probe.py`:**
- `c` gives `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- The (b) copy gives `NO REFUSAL`, the same as 4886 recorded for LED-2's base.

**(e) The four plants, each in its own copy, through the frozen caller** (rc 1 each). The traceback line shows which clause raised:

| plant | refusal | raised at |
|---|---|---|
| `tools/ledger_disposition.cpython-314-darwin.so` | `…Refused: source is shadowed: tools/ledger_disposition.py` | `:171` (origin) |
| `tools/__init__.py` | `…Refused: source is shadowed: tools/__init__.py` | `:163` |
| `tools/ledger_disposition/__init__.py` (the guard copied) | `…Refused: source is shadowed: tools/ledger_disposition.py` | `:166` |
| `tools/ledger_disposition/README` | `…Refused: source is shadowed: tools/ledger_disposition.py` | `:166` |

**(f) The directory clause on a clone root.**
- **The witness.** I read it at `test_stranger.py:419–437`. It plants the directory at `:429`, asserts that refusal at `:432`, then asserts the drift at `:436`.
- **My probe.** `cloneprobe.py` builds the witness's clone shape and reports the raising line. On `c`:
  - `honest clone -> returned contract`
  - `clone + tools/ledger_disposition/ -> Refused: source is shadowed: tools/ledger_disposition.py | raised at tools/stranger.py:166`, which is the directory clause, not `:171`
  - `clone + dir + drift -> Refused: source differs … | raised at tools/stranger.py:154`
- **The same probe on (d):** the honest clone refuses `…packages/spine/tests/__init__.py | raised at tools/stranger.py:171`.

## 3. Semantics
- **Additive over LED-2.** `astcmp.py` compares `l2` with `c`: `prefix equal: True`, `return equal: True`, `inserted statements: 3`, and the only kind among `Return/Pass/Continue/Break/Try/With/Assign/Global/Nonlocal` is `['Assign']`. There are 3 raises, `other functions changed: []`, and the only module-level addition is `import importlib.util` (`diff`).
- **So no LED-2 refusal is lost for any root.** The selection, coverage and digest clauses come before the insertion and are byte-equal.
- **Callers at the tip** (`git grep`, walled paths excluded):
  - `tools/stranger.py:187`, `:203` and `:255` use the default root. The child is launched from the same file (`:306`).
  - `tools/stranger_ceremony.py:91` calls `check_source(ROOT)`, where `ROOT` is resolved (`:16`) and is put on `sys.path` (`:18–19`).
  - `test_stranger.py:346`, `:366` (the plant child, default root inside `tree`), `:421`, `:470` and `:516` use the default root.
  - `test_stranger.py:431` and `:435` pass the clone.
  - Per-file counts are LED-2 5/4/3, b51c980b 6/4/3, tip 7/4/3, for test_stranger / stranger / ceremony (each count includes the defining line).
- **Ceremony CLI.** I ran `python3 -B <copy>/tools/stranger_ceremony.py verify --report <{}> --payload-root <dir>` with cwd outside the copy.
  - On `c` and on `l2`: `"identity: Refused: report shape"`, rc 1, with no top-level `refusal` key, so `source_identity` passed.
  - On `c` via the `/tmp` spelling: the same.
  - On the `__init__.py` plant: `Refused: source is shadowed: tools/ledger_disposition.py`.
- **Result: no caller refuses falsely, and none loses an LED-2 refusal.** Door 4884's A1, the false "shadowed" refusal for an in-process `check_source(other_root)`, is cured: an honest clone now returns the contract.

## 4. Modules (`c`, `git init` + `add -A` + a scratch commit)

| module | result |
|---|---|
| test_stranger | `Ran 35 tests in 5.336s` / `OK` |
| test_stranger_ceremony | `Ran 14 tests in 59.724s` / `OK` |
| test_stranger_namespace | `Ran 14 tests in 0.017s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 36.588s` / `OK` |
| test_capability_ledger | `Ran 4 tests in 4.683s` / `OK` |

**Unapplied tip:** the caller gives `Refused: source contract coverage changed`, and `test_stranger` gives `Ran 35 tests` / `FAILED (failures=4, errors=44)`, all on that single cause.

## 5. Register (`post.py`, reading every file through `git show`)
- **Digests and sizes:**
  - postimage `63d7cf9453812e3b`, 2706 bytes;
  - forward diff `ca082cb1…`, 1869 bytes; inverse diff `5608e173…`, 1869 bytes;
  - LED-2's postimage `6802d3fdd25b3b10`; the current register `288e00212f35ca26`, 2603 bytes;
  - b51c980b's three files `abda5c06` / `951a3b09` / `9624075e`, matching what HANDOFF says they were.
- **Against HEAD:** 15 names, and 15 of 15 equal their HEAD blob at `a0b48b8a8`. `tools/stranger.py` is `e8e8c995ede142ce298e6e03a0ad32828b68e92306fc18a02d5205d9b7e9218b`, 335 lines. `test_stranger.py` is `c4a138b9…`, 749 lines.
- **Against LED-2's postimage:** one value differs, `tools/stranger.py` `400c8970→e8e8c995`. The non-file keys are equal.
- **Against `288e0021`:** three values differ: `test_capability_ledger.py` `dc209f8b→66defa4a`, `tools/ledger_disposition.py` new (`b990539e`), and `tools/stranger.py` `e5bb2bbf→e8e8c995`.
- **The diffs apply both ways.** The forward diff applies to `288e0021`. The inverse diff gives `--check` 0, `apply` 0, sha `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`, and `cmp` against `git show b51c980b4:tools/stranger_sources.json` 0.
- **HANDOFF.md** has 0 deletions (`40 0`) and is 178 lines. The appended section names no private coordinate (§6).

## 6. Disclosure
- **The 61 added lines:** main's `pii.non_fictional_pii` (`git show a2eed0dfb:packages/spine/pii.py`) found 0 hits. My regexes for account paths, scratch/tmp paths, URLs, hostnames, IPv4 addresses, credential shapes and vault/walled names also found 0.
- **Commit messages (80 lines):** 2 hits, lines 28 and 79. Both are the mandated `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` trailer.
- **Author and committer:** all 4 fields are of the personal-webmail class. I name the class, not the value. Main already carries that class in 1560 fields (`git log a2eed0dfb --format='%ae%n%ce' | grep -c`), so no new class enters.

## 7. Facts the landing may claim (re-derived above)
- The numstat and the 6 paths (§1).
- Both digests and line counts (§5).
- Red:
  - (b) and (c), each `FAILED (failures=1)` with the quoted assertion;
  - (d), `FAILED (failures=1)` with the clone-root message.
- The plant refusals and the lines that raise them (§2e).
- Green: 35/14/14/6/4.
- The unapplied result, `failures=4, errors=44`.
- Register: 15 of 15 equal HEAD, 1 value differs from LED-2, 3 differ from `288e0021`, and the inverse diff restores it.
- **Not claimable:** that every sub-clause has a witness (A1).

## BLOCKING

**None.**

## Advisory

- **A1. The new condition's `.resolve()` has no witness.** I went beyond the brief's letter here (item 3 semantics, scratch only).
  - I changed `if root.resolve() == ROOT:` to `if root == ROOT:` and re-pinned (`→ dc9ed907`). `test_stranger` gave `Ran 35 tests in 5.450s` / `OK`.
  - Same sabotage, with the `.so` plant and a caller passing the `/tmp` spelling of the import root: `check_source OK (unresolved spelling of the import root); files bound: 15`.
  - The cured copy with the same plant refuses: `source is shadowed: tools/ledger_disposition.py`.
  - No current caller passes an unresolved spelling. The ceremony's `ROOT` is resolved (`stranger_ceremony.py:16`), and the other callers use the default. The pre-existing `.resolve()` gap in the origin comparison remains, as the maker disclosed.
- **A2. The drift witness writes its drift with the planted directory still present** (`test_stranger.py:429–434`).
  - The digest refusal wins only because the digest loop (`stranger.py:152–154`) runs before the directory clause (`:165`).
  - A reorder would turn the witness red. That fails closed and opens no bypass.
- **A3. Mixed trees: by reading only, not driven.**
  - The case is a process whose `tools.stranger` comes from another checkout, for example a `PYTHONPATH` with another tree ahead of an already-listed ROOT, in the namespace package.
  - There, b51c980b refused as shadowed. The cure accepts on digests plus the filesystem clauses.
  - LED-2 also accepted, so no LED-2 refusal is lost. The maker's ponytail (`stranger.py:158–160`) names this ceiling.
- **A4. HANDOFF's cure section cites `exchange/session-2026-10-11-claude/led/DOOR-LED3-c-ruling123.md`, which is untracked at the tip.** `git ls-tree -r --name-only a0b48b8a8 -- exchange/session-2026-10-11-claude | wc -l` gives `0`. This is door 4884's A2, carried forward.
- **A5. The doors' earlier advisories stand untouched by this delta.** These are door 4884's A3–A6 and door 4885's A1–A7, including the pyc, stdlib-shadow and `sys.modules` routes and the ceremony traceback on a `stranger_capture.Refused`.

## Could not verify
- Linux, Python 3.12, CI, the full oracle and the Docker-backed suites.
- The real replay child, which needs a database worker.
- The maker's three other clause sabotages at the cure (`tools/__init__`, directory, `find_spec`). I did not re-drive them. The plant table in §2e shows each clause raising its own plant.
- A3, which I did not drive.
- Whether ruling 194's permission exists today.
- Anything on a remote.

SAFE
