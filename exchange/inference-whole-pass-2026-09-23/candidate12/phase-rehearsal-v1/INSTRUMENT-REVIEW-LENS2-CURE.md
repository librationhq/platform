# Lens 2 — cure verification for the P1 (absent pinned runtime) and the P2 (stdin-retry hang)

Written by the same report-only door lens that produced `INSTRUMENT-REVIEW-LENS2.md`.
Method unchanged: static and read-only — hashing, `ast`, `json`, `grep`, `git`. Nothing under
review, nothing under `/private/tmp/libration-living-loop-runtime-a616srbn`, no docker, no
psql, no runner, no helper, no test was executed. Every README, PLAN, RESULT, REVIEW and
pre-check report below is treated as a claim by another hand; the only evidence I rely on
for the verdict is what I hashed and read myself. Entries are appended in the order found.

## 1. Branch state and the reviewed instrument's bytes (measured)

- `git rev-parse HEAD` = `1779ec0e` on `claude/checkpoint-continuation-20260923`; its parent is
  `b021ccb3` (the commit the accountable hand named), whose parent is `c484288d` (the commit I
  reviewed). The message said HEAD was `b021ccb3`; the tree has moved one commit further
  ("the living-loop runtime restored byte-identical to RUNTIME-v2, with its door and its record").
  I report against `1779ec0e`.
- `git diff --name-status c484288d HEAD -- .../candidate12/phase-rehearsal-v1/` shows exactly two
  additions, `INSTRUMENT-REVIEW.md` and `INSTRUMENT-REVIEW-LENS2.md`, and no modification.
- Re-hashed now: `phase-rehearsal-v1/run_db.py` = `7d4818a1…439de1`, `SELECTION.json` =
  `6dce2dbd…8493d`, `parent-300.py` = `aa5d458e…548df`, `preflight-v5.py` = `82a8d306…355ec`,
  `RUNTIME-v2.json` = `9b9aca92…60946` — all identical to the pins I reviewed. v1's runner and
  selection are unchanged.
- Working tree carries four untracked paths from other hands plus this file; I did not read them.

## 2. The RUNTIME-v2 closure, re-hashed independently (the P1's ground)

Every item below was read and `sha256`-hashed by my own stdlib script against the manifest
`RUNTIME-v2.json` (`9b9aca92…`, unchanged), not taken from any result file.

| Group (definition) | Items | Present and exact | Missing | Changed |
|---|---|---|---|---|
| `files` | 574 | 574 | 0 | 0 |
| `wheels` | 16 | 16 | 0 | 0 |
| `installation_evidence` (c380 worktree, absolute paths) | 5 | 5 | 0 | 0 |
| `host_system.evidence` | 3 | 3 | 0 | 0 |
| `python` (`venv/bin/python`) | 1 | 1 | 0 | 0 |
| **Closure as the executor and the pre-check define it** | **599** | **599** | **0** | **0** |
| plus `host_system.version_file` (also one of the 574) | 1 | 1 | 0 | 0 |
| plus the docker CLI (`/usr/local/bin/docker`, `e3d9f77f…`) | 1 | 1 | 0 | 0 |
| plus the selection's public CA bundle | 1 | 1 | 0 | 0 |

Byte counts, where recorded, also match. Further facts the helper's `load_manifest` demands,
re-derived: the 574 resolved file paths are unique; `venv/pyvenv.cfg`, `required_native`
(`psycopg_binary/.dylibs/libpq.5.dylib`), `required_pydantic_native` and both external OpenSSL
images are in the bound files; the two `required_image_paths` have no standalone origin on disk;
kernel and product identity equal the manifest. The restored `pyvenv.cfg` reads
`home = /opt/homebrew/opt/python@3.12/bin` / `version = 3.12.14` / `command = … -m venv --copies
<target>/venv`, and `venv/bin/python` is a regular file (a copy, not a symlink), consistent with
the original `--copies` creation. On 2026-09-24 ~01:10 the same measurement gave 568 absent of
these items; it now gives 0 absent, 0 changed.

**The P1's ground — "the pinned runtime is materially absent" — no longer holds.**

## 3. The restoration packet, measured against its own claims

- The seven packet files are committed at HEAD and their working-tree bytes equal the committed
  blobs. `RESTORATION-RESULT.json` records `plan_sha256 = 3b17417a…` and
  `review_sha256 = dc7b9eb3…`; the PLAN and REVIEW in the tree hash to exactly those values, so the
  result binds the plan and the review that exist. `restore.py` hashes to the PLAN's `executor`
  pin (`a964046e…`, 7,503 bytes).
- RESULT: `create_venv` returncode 0 (1.92 s), `install` returncode 0 (0.72 s), neither timed out,
  both reaped; each command's `output_sha256` equals the packet's `create_venv.txt` (0 bytes) and
  `install.txt` (4,466 bytes). `closure_count` 599, `drift` `[]`, `passed` true, no `error`.
- `install.txt` shows pip processing the sixteen wheels from `<target>/wheels/` under `--no-index`
  against this worktree's `requirements.proposed.txt`; the remnant is at
  `/private/tmp/libration-living-loop-runtime-a616srbn.purged-remnant-2026-09-24` (present; its
  mtime is the purge-time stamp 00:00:18), and the restored directory's mtime is 01:23:44.
- Read statically, `restore.py` mutates the filesystem only by one guarded `os.rename`, three
  `mkdir`s and exclusive-create writes; no delete call exists in it. I did not run it and do not
  re-review it; its independent door (`RESTORATION-REVIEW.md`, "SAFE TO EXECUTE") is a claim I
  consumed, not evidence I relied on. My reliance is on §2.

## 4. The pre-check, measured

- `precheck.py` re-derives, read-only: the v2 runner and selection hashes; `run01` and both
  pycache paths absent; `execution_enabled` with exactly three reviews; every `{path, sha256}`
  reference `bindings()` walks (selection + preparation + source12 basis: 674 items, 368 unique
  paths); helper, manifest and interpreter hashes; the 598-item closure; the `load_manifest`
  structural facts (pyvenv.cfg, natives, version file, product, kernel, image paths); both
  prerequisite records passed; docker CLI hash; the exact image cached (arm64/linux); the public
  CA observation under the pinned interpreter; and a quiet machine (no oracle/rehearsal container,
  no oracle process, ports 9878/9890/9891 free). Its NOT CLEAN report (`…194951Z`, 25/26) fails
  exactly the closure line with the venv files absent; its CLEAN report (`…195355Z`, 26/26) is
  ten seconds after the restoration's directory mtime.
- Coverage against what the run will demand: it covers every **environmental** demand of
  `bindings()` and `load_manifest` that the P1 concerned. It does not replay `bindings()`'s
  **structural** equalities (run_db.py:101-151), which are properties of committed bytes; I
  replayed them myself against the v2 `SELECTION.json` (`e9bca137…`): every block passes, the
  three bound reviews are present and exact, and the v2 runner differs from the reviewed v1
  runner only in its docstring and `SELECTION_SHA` (which equals the v2 selection's hash). The
  v1→v2 selection differs only in `disabled_predecessor`, `execution_enabled`, `format`,
  `required_reviews`, `unmet_prerequisites`. This is a fact I measured, not an enabling review.
- What no pre-check can cover: the invocation line itself. `parent-300.py:2` creates `run01`
  before `require_flags` (:58), the interpreter-identity check (:61) and the image/name checks
  (:63-67), so a wrong flag, a wrong interpreter or a pruned image consumes `run01` exactly as
  the P1 would have. The CLEAN report is evidence of state at 01:23:55 IST only; the runtime
  again lives in the volatile `/private/tmp`.

## 5. The P2 (stdin-retry hang) under the adjudicated controls

The mechanism is agreed and now measured by the accountable hand (§3 P2-2 of
`INSTRUMENT-REVIEW.md`: a child reading at once receives all 25,855 bytes; a child reading after
0.6 s blocks until killed). The hazard fires only if the child's start-to-first-read latency
exceeds roughly the 250 ms window (`parent-300.py:114`, `timeout=min(.25, remaining)`), because
the writer stalls at the 16 KiB pipe after ~32 chunks of `_PIPE_BUF` (512 bytes) and the retry
never resumes (bound `subprocess.py:2098`, `:2168-2170`).

My position: **the controls are adequate for this one run as a risk acceptance, and I do not hold
that the instrument must be cured before the run**, for three reasons. (i) The only failure is a
false RED, never a false PASS, and it leaves a recognisable record. (ii) The instrument-side cure
requires a new pinned parent, a new selection and a new review chain — a larger, unqualified
change than the residual it removes. (iii) v8 and its predecessors passed through the identical
loop. Adequacy is conditional on three things that cost nothing, stated so they can be falsified:

1. **Measure the pre-warm; do not merely perform it.** Immediately before launch, time the exact
   child invocation (`<venv>/bin/python -I -S -B -X pycache_prefix=<some absent scratch path> -c
   'import hashlib,sys; sys.stdin.buffer.read()' </dev/null`) and record the wall time. If it is
   under ~100 ms the window has ≥2.5× margin and the control holds; if it measures ≥150 ms on the
   quiet machine, the control is inadequate and the docketed cure should precede the run.
2. **Sharpen the recorded signature.** An empty `child-terminal.txt` and `child_exit_code -15`
   with `Test child exceeded its deadline.` are common to this hang and to a genuinely slow test
   run. The discriminator is `tests.txt`: the child opens it at run_db.py:329, seconds after start;
   its absence (`output_hashes['tests.txt']` null) with a 300 s deadline kill is this hang, its
   presence is slow tests. Diagnose by that, not by the terminal file alone.
3. **Keep the docketed cure** (write stdin to completion from a helper thread, then loop on
   `process.wait`, or a first `communicate` timeout of several seconds) for the next parent
   generation, with the accountable hand's measurement as its witness.

## 6. Conditions carried with the verdict

- The pre-check must be re-run immediately before the invocation and be CLEAN then; the report in
  hand only proves 01:23:55 IST.
- The invocation must be composed exactly as `INSTRUMENT-REVIEW.md` §8.6 requires (pinned
  interpreter, `-I -S -B`, `-X pycache_prefix=<v2 dir>/parent-pycache-absent`, both SHA pins) and
  read back before Enter, because `run01` is created before those checks run.
- Nothing here is an enabling review of `phase-rehearsal-v2/`, a review of `restore.py`, or a
  statement about the tests; it answers only whether the P1's ground remains and whether the P2's
  controls suffice.

Method disclosure: I hashed and read; I executed nothing under `/private/tmp`, no docker, no
psql, no runner, helper or test. The only file I wrote is this one.

P1 CURED
