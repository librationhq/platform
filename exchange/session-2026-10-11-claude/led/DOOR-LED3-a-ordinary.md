# DOOR-LED3-a-ordinary: ordinary door 4884 over LED-3 (`b51c980b4`)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. The hand notes: the uncommitted edit this door saw in the worktree is the LED-3 cure the hand sent to the maker at 04:57 while this door and door 4885 were still reviewing — the hand's error, the second of its kind tonight; the door judged the commit from exports.*

----

I am door 4884 (Claude Opus 5.5). I built none of LED-1, LED-2 or LED-3. I spawned nothing, pushed nothing, fetched nothing and started no container. I did not run `session.py status/resume` or the full oracle. Clock: 05:01 IST, 2026-10-11 (`date`). Python 3.14.3 on macOS.

**Method.** Every run used a fresh `git archive` of a commit, `git init`-ed under `<scratchpad>/4884/` (1.6G, `du -sh`). The archive excluded the walled paths with `:(exclude)sheets`, `exchange/founder-lane` and `exchange/sealed-lane`, and a `tar -tf | grep -c` for walled patterns gave 0 on both tars. Commands ran through a cwd driver with `PYTHONDONTWRITEBYTECODE=1` and `-B`. Two base copies:
- `a2` is `5394d7f0` with LED-2's forward diff applied (`cmp` against its postimage: 0).
- `a3` is `b51c980b` with LED-3's forward diff applied (`cmp`: 0).

**The report file was not written.** The harness tells sub-agents not to write report `.md` files, and the target sits in the hand's checkout, so I did not attempt the save to `…/led/DOOR-LED3-a-ordinary.md`. This text is the whole report.

**W is no longer clean, and I did not change it.** At my first look (`git status --short`, about 04:47) W printed nothing. At 05:01, `git -C W status --porcelain --ignored` shows two uncommitted modified files: `tools/stranger.py` (mtime 04:59:57) and `packages/spine/tests/test_stranger.py` (04:59:45). Their comments cite "door 4886 B1". HEAD is still `b51c980b42ba5fc1ce6d0d0cdfbce445c9e74a90`. Another hand is working in W. This verdict covers commit `b51c980b4` only. I judge nothing in that uncommitted work.

## 1. The delta
- `git diff --numstat 5394d7f0e b51c980b4` matches the stated numstat:
  - `14 0 tools/stranger.py` and `34 0 packages/spine/tests/test_stranger.py`;
  - `138/28/21/21 0` for the four files under `exchange/led3-shadow-refusal-2026-10-11/`.
  - Total: 256 lines added, 0 deleted (awk sum).
- **No sealed path.** `tools/session.py:108` lists 12 sealed paths (read by AST). None of them is among the six changed paths. No root canon is touched.
- **The register.** `tools/stranger_sources.json` binds 14 names, and `test_stranger.py` is not one of them. Neither commit touches the register. The only bound file edited is `tools/stranger.py`. The postimage binds 15 names, and `test_stranger.py` is not among them either.

## 2. Red and green
- **(a) Control.** On `a2`: `check_source OK; files bound: 15`, exit 0.
- **(b) A copy of the guard planted as `tools/ledger_disposition/__init__.py`:**
  - Before (on `a2b`): `check_source OK; files bound: 15`, exit 0. `import tools.ledger_disposition` loads `…/a2b/tools/ledger_disposition/__init__.py`, so the shadow does win the import.
  - After (on `a3b`): exit 1, `packages.spine.tests.stranger_capture.Refused: source is shadowed: tools/ledger_disposition.py`, raised at `tools/stranger.py:167`.
  - The `a3` control still prints OK 15.
- **(c) 5394d7f0's checker planted as `tools/stranger/__init__.py`.** The plant differs from the file by one line (`parents[1]`→`[2]`).
  - The caller prints `check_source OK; files bound: 15 ; checker loaded from …/a3c/tools/stranger/__init__.py`.
  - `test_stranger`: `Ran 35 tests` / `FAILED (failures=1)`. The only failure is the new test, at `test_stranger.py:357`: `AssertionError: Posix[143 chars]…/a3c/tools/stranger/__init__.py') != Posix[143 chars]…/a3c/tools/stranger.py')`.
- **Red first.** I copied LED-3's `test_stranger.py` (an unbound file) into a copy of `a2`. The new test gives `Ran 1 test` / `FAILED (failures=4)`, one failure per plant, each `Lists differ: [] != ['packages.spine.tests.stranger_capture.Re[..].py']`.
- **(d) Plants removed, on `a3`.** The frozen caller prints `check_source OK; files bound: 15`. The modules:

| module | result |
|---|---|
| test_stranger | `Ran 35 tests in 6.143s` / `OK` |
| test_stranger_ceremony | `Ran 14 tests in 65.219s` / `OK` |
| test_stranger_namespace | `Ran 14 tests in 0.013s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 43.734s` / `OK` |
| test_capability_ledger | `Ran 4 tests in 5.303s` / `OK` |

- **LED-3's tip with the register NOT applied.** The caller refuses: `Refused: source contract coverage changed`. `test_stranger` gives `Ran 35 tests` / `FAILED (failures=4, errors=44)`.
- **The three clause sabotages.** My script `sab.py` makes one string replacement and asserts it matched once. It then swaps `tools/stranger.py`'s digest in the register, also asserting one match. Re-pins: `init` 15656906→320eb432, `dir` →85a5f076, `spec` →0a97419e. In each case the caller still prints OK 15, and `test_stranger` gives `Ran 35 tests` / `FAILED (failures=1)`, red on exactly one plant:

| clause removed | the one plant that turned red |
|---|---|
| `tools/__init__*` check | `plant='tools/__init__.py'` |
| directory check | `plant='tools/ledger_disposition/README'` |
| `find_spec` check | `plant='tools/ledger_disposition.cpython-314-darwin.so'` |

## 3. The root-semantics change (maker concern 1)
I listed every caller with `git -C W grep -n 'check_source\|source_identity'`, walled paths excluded.
- **`tools/stranger.py:183` and `:199` (the child) and `:251`.** All three use the default `ROOT`. The child is launched as a script, by absolute path, from the same tree (`:302`).
  - I emulated the child's script-mode context: `runpy.run_path` of `<a3>/tools/stranger.py`, with `<a3>/tools` at `sys.path[0]` and cwd outside the copy. Result: OK 15.
  - The same through the `/tmp` symlink spelling: OK 15.
  - On `a3b` (the planted copy): refused as shadowed.
- **`tools/stranger_ceremony.py:91`** calls `check_source(ROOT)`, where `ROOT` is the ceremony's own tree, put on `sys.path` at `:16–19`. I drove the CLI verify path as `python3 -B <copy>/tools/stranger_ceremony.py verify --report <{}> --payload-root <dir>`, with cwd outside the copy, in five runs:
  - on `a2` and on `a3`, each through both `/private/tmp` and `/tmp` spellings;
  - on `a3` with `PYTHONPATH=<a2>`.
  - Every run reached `verify_report`. The output shows `"refusals": ["identity: Refused: report shape", …]` and no top-level `refusal`, so `source_identity` passed.
  - On `a3b` it raised `Refused: source is shadowed: tools/ledger_disposition.py`.
  - `test_stranger_ceremony` never exercises `source_identity`. It passes a synthetic `SOURCE` (`test_stranger_ceremony.py:21`, `:88–89`). It is green per (d).
- **`test_stranger.py`, the same-tree callers:**
  - `:346`, `:462` and `:508` use the default root.
  - The new test's subprocess (`:365–366`) imports from `tree` and checks `tree`.
- **`test_stranger.py:429`, `check_source(clone)`,** is the only caller whose root is not the importing tree. It expects a refusal and still gets one, but now any refusal satisfies it. See B1.
- **No tracked script calls either function.** A grep of the tracked `.py`/`.sh` files under `evidence/` and `exchange/` printed nothing.
- **No test replaces a bound module in-process.** The only `sys.modules` substitution sites are `test_stranger.py:31`, `:133` and `test_journey_4_maintainer_recovers.py:487`, and none uses a bound name.
- **Result: no lawful caller now refuses falsely.** The cost of the change is the masking in B1.

## 4. The new test
- **No skip, and no try/except around an assertion** (`test_stranger.py:351–381`, read whole). The plants run inside `subTest`.
- **Each plant runs in a fresh `python -I -B`** (`:365–366`).
- **Cleanup holds even on failure.** The tree lives under `self.root`, a `TemporaryDirectory` registered with `addCleanup` (`:18–20`). I set `TMPDIR` to an empty directory for three runs: two failing (sabotage `init`, sabotage `spec`) and one passing (`a3`). Each time 0 entries were left (`find -mindepth 1 | wc -l`). A `TimeoutExpired` would skip the per-plant `unlink` (`:379`), but not the directory cleanup.
- **The extension suffix is derived, not a macOS literal:** `importlib.machinery.EXTENSION_SUFFIXES[0]` (`:370`). Here it reads `['.cpython-314-darwin.so', '.abi3.so', '.so']`.
- **The time is bounded.** The test alone took 0.39 s, 0.38 s and 0.38 s wall in three runs. Each subprocess has `timeout=60` (`:378`).

## 5. The postimage
My script `post.py` reads each file with `git show` and hashes it.
- **Digests of the three registers:** the current register is `288e00212f35ca26`, LED-3's postimage is `abda5c0613a20e79`, and LED-2's postimage is `6802d3fdd25b3b10`.
- **Postimage against HEAD:** 15 names, and 15 of 15 equal the HEAD blobs.
- **Against LED-2's postimage:** exactly 1 value differs, `tools/stranger.py` `400c897000ede200`→`15656906308e3c53`. The non-file keys are equal.
- **Against the current register:** 3 values differ:
  - `test_capability_ledger.py` `dc209f8b`→`66defa4a`;
  - `tools/ledger_disposition.py` is new, `b990539e`;
  - `tools/stranger.py` `e5bb2bbf`→`15656906`.
- **The forward diff** applied cleanly to a fresh copy, and `cmp` against the postimage gave 0.
- **The inverse diff:** `--check` 0, `apply` 0, `cmp` against `git show b51c980b4:tools/stranger_sources.json` 0. The result's sha256 is `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.
- **Sizes and digests** (`wc -c`, `shasum -a 256`): 2706, 1869 and 1869 bytes, and 2603 for the current register. All match what `HANDOFF.md:29–60` states.
- **HANDOFF.md:**
  - `:20–25` states the supersession;
  - `:117–123` states the ruling-194/123 conditions. The citations are right: `RULINGS_2026-09-30.md:15` is ruling 123's heading and `:444` is ruling 194.
  - It names no account path, hostname, URL, scratch path or vault name (scan in §6).
- **Main's register is a different file.** It is `5ad0f492…`. `288e0021` is the LED stack's register, changed from main's by one line in `73280ee01` (`git diff --stat a2eed0dfb 73280ee01`).

## 6. Disclosure
- **All 256 added lines.** `grep '^+' | grep -vE '^\+\+\+ (b/|/dev/null)'` gives 256, equal to numstat.
  - Main's `pii.non_fictional_pii` (from `git show a2eed0dfb:packages/spine/pii.py`): 0 hits.
  - My regexes for account paths, URLs and hostnames, emails, credential shapes, IPv4 addresses, scratch or private-tmp paths, and vault or walled names: 0 hits each.
- **Commit messages.** The only pii hit is the mandated `Co-Authored-By … noreply@anthropic.com` trailer (twice).
- **Commit metadata.** The author and committer of both commits are a personal mail address (I name the class, not the value). Main already carries that class in 1560 author/committer fields (`git log a2eed0dfb --format='%ae%n%ce' | grep -c gmail.com`). No new class enters.

## 7. Facts the landing message may claim (re-derived above)
- **Numstat:** as in §1. **Digests:** `tools/stranger.py` `15656906…`, 331 lines; `test_stranger.py` `aa3af0cb…`, 741 lines.
- **Red and green:** the before/after results in §2 (a)–(c), the red-first `failures=4`, and the five module counts 35/14/14/6/4.
- **The three clause sabotages:** each turns exactly its own plant red.
- **The register:** 15 of 15 equal HEAD; 1 value differs from LED-2's postimage; 3 differ from `288e0021`; the inverse diff restores `288e0021`.
- **What it may NOT claim:** that every check in `check_source` keeps a witness with signal (B1).

## BLOCKING

**B1. The root-semantics change disarms the oracle's only witness of the source contract's digest clause.** The digest clause is the code at `tools/stranger.py:151–153` that binds reviewed bytes. Its only negative witness is `test_source_drift_and_loader_error_refuse_before_execution`: it changes journey 1 in a clone and asserts `check_source(clone)` raises *some* `Refused` (`test_stranger.py:428–429`, bare `assertRaises`). After LED-3, a clone root is always refused as `source is shadowed`, because `find_spec` resolves against the importing tree (the ceiling the maker named at `:158–159`). So the test passes whether or not the digest comparison exists. Driven with `sab.py digest`, which replaces the comparison with `pass` and re-pins:
- On LED-2's tree (`5394d7f0` with its register applied), `test_stranger` gives `Ran 34 tests` / `FAILED (failures=1)`: `test_source_drift…` with `AssertionError: Refused not raised`.
- On LED-3's tree (`b51c980b` with its register applied), `test_stranger` gives `Ran 35 tests` / `OK`. `test_stranger_ceremony` (14), `test_stranger_namespace` (14), `test_suite_integrity` (6) and `test_capability_ledger` (4) are also all `OK`.
- `git grep` finds no other test that calls `check_source`, so nothing else in the oracle covers the clause.

The same masking covers a sabotage that hashes `ROOT` instead of `root`. So this change lets a later edit delete or mis-root the instrument's central comparison and still pass the oracle green, where LED-2 refused that edit. It is a check acquiring a bypass, at a caller the brief named.

A cure exists, shown only in scratch. Pin the reason at `:428`: `assertRaisesRegex(capture.Refused, 'source differs from reviewed contract')`.
- On a cured copy of `a3`: `Ran 35 tests` / `OK`.
- Cured plus the digest sabotage: `FAILED (failures=1)`, `"source differs from reviewed contract" does not match "source is shadowed: packages/spine/tests/__init__.py"`.

`test_stranger.py` is unbound, so this cure needs no register re-pin. A different cure (the W work-in-progress) changes `tools/stranger.py` and would need a new postimage. Choosing the cure, and whether a re-pin follows, is for the orchestrator to dispatch. A door does not commission it, and I have not judged W's uncommitted edit.

## Advisory

- **A1. Door methods that call `check_source(other_root)` in-process now get a false "shadowed" refusal.**
  - This matches the method recorded at `evidence/doors/rideback-pair-2026-09-30/BYPASS-4722.md:94` (roots assembled from git objects) and the planted-root controls at `LANDING-DOOR-4793.md:52`.
  - Their scripts are untracked, so no tracked caller breaks. A future door must run from inside the root it checks, or the ponytail's `PathFinder` upgrade must be made.
- **A2. `HANDOFF.md:11` cites `exchange/session-2026-10-11-claude/led/DOOR-LED2-b-bypass.md`, which is tracked on no branch I can see.** `git ls-tree -r b51c980b4 -- exchange/session-2026-10-11-claude` lists 0 files. A clone cannot resolve the citation until the records land.
- **A3. Some clauses rest on reading, not on a driven sabotage.**
  - The `.resolve()` clause has no witness; the maker disclosed it.
  - The test's in-process defence of the checker's own shadow is solid for the package route: the directory check reads the tree, not the module.
  - The extension route for the checker itself (`tools/stranger<EXT>`) rests on `stranger.__file__` (`:357`), which a shadow module controls. That route needs a tracked compiled binary. I reasoned it and did not drive it.
- **A4. A source refusal in the ceremony CLI prints a traceback (exit 1), not the JSON refusal.** `stranger_capture.Refused` subclasses `Exception` (`stranger_capture.py:45`), and `stranger_ceremony.py:326` catches `OSError` and `ValueError`, not `Exception`. This predates LED-3; LED-3 adds one more path into it.
- **A5. Two slips in the brief.**
  - "Added lines (248)": numstat gives 256.
  - The caller lines ":165, :181, :233": on this tree they are `:183`, `:199` and `:251`, with `check_source` defined at `:133`.
- **A6. The maker's open routes (concern 2) remain.** These are the `__pycache__` poisoning, a `tools/<stdlib-name>.py`, the unbound package `__init__`s, and `sys.modules`/`.pth`. They predate LED-3 and are not regressions.

## Could not verify
- Linux, Python 3.12, CI, the full oracle and Docker-backed suites. The `.so` plant on Linux rests on reading `EXTENSION_SUFFIXES`.
- The real replay child. It needs a database worker, so I emulated only its import context.
- The checker-extension spoof in A3, which I did not drive.
- The uncommitted edit now in W (another hand's, citing door 4886 B1), which I did not judge.
- Whether ruling 194's permission rule exists today.

REFUSED
