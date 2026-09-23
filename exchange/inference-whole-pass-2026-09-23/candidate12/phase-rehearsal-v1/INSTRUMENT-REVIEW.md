# Independent instrument review — source12 dispatch11 (`phase-rehearsal-v1`)

**VERDICT —** TWO VERDICTS, KEPT DISTINCT.
- **The instrument's logic: APPROVED.** This covers the exact disabled launcher and selection below. It is the independent launcher/instrument review that its enabling successor must bind. Neither lens found a P0 or P1 defect in the runner, the parent or the selection.
- **Readiness to run: NOT READY.** The bound runtime has been purged (§5). The second lens's refusal (§6) stands until two things are true: the runtime is proven byte-identical to RUNTIME-v2, and an out-of-instrument drift pre-check is clean. That lens will be asked to confirm the cure.

This is a T0/off-cliff static review of the exact disabled launcher. It is not an execution, timing, integration, landing or platform verdict. No target module was imported or executed. No SQL was applied. No socket was opened by reviewed code. No container, test, launcher or runtime was run. The commands actually run were stdlib hashing, AST parsing and diffing; a read-only `docker image inspect` and a `docker ps -a` name filter; and a filesystem read of the bound runtime path.

## 0. Reviewer and independence

- **Reviewer:** Claude Code (Opus 5.5), in a session under the founder's live command of 2026-09-24, which reads in part: *"First complete the independent source12 dispatch-instrument review."*
- **Authorship:** I authored none of the following: source12, its composition, the 11 test methods, the relay, the preparation, this instrument, its parent, the runtime-gate helper or the runtime.
- **What I read:**
  - the checkpoint's `HANDOFF.md` and `AUTHORITY-AND-STATE-REVIEW.md` (state records by the prior hand);
  - the maker's `README.md`, `STATIC.json` and `BINDINGS.json` — treated as claims and re-derived below, never as evidence;
  - the two prior independent reviews, which I consumed but did not re-perform.
- **Second lens:** a fresh-context lens reviewed the runner, parent and helper for false-PASS paths. It shared no context with me or the maker. Its verdict and my adjudication are in §6.

## 1. Exact bytes reviewed

| Artifact | sha256 |
|---|---|
| `candidate12/phase-rehearsal-v1/run_db.py` (runner) | `7d4818a1bc6c9a6b9dac56cbd54e5e6dd2f4d40b51fb96dcb33b4e0f8d439de1` |
| `candidate12/phase-rehearsal-v1/SELECTION.json` | `6dce2dbd5507696fc7abfff1e888a50fd730efca07f6e321a5ed30969ac8493d` |
| `candidate12/phase-rehearsal-v1/launcher.patch` | `194ba8b6a3c52ea35d47d5391fa365cbab8203b21953ffc93bde15ea0a78c064` |
| `candidate12/phase-rehearsal-v1/BINDINGS.json` | `4a381afeac33ad49514ebe9ffafd34f847bed8860a85071b74494d500962d847` |
| `candidate12/phase-rehearsal-v1/README.md` (maker note) | `61c5a0255932bbe6f6cc20f651220066fe1d59b3add1a1bd21986319578ef391` |
| `candidate12/phase-rehearsal-v1/STATIC.json` (maker note) | `ac9353c1138bbe864e4fe768642bc1cf7bef23bb1341db316accc0dfb3de6f57` |
| `exchange/inference-ordered-observer-2026-09-20/rehearsal/parent-300.py` (span L1–167) | `aa5d458e6cdaf4ecc921554b0e32c3f1f75d19972d98dae3c6f13c2c20e548df` |
| `exchange/living-loop-runtime-qualification-2026-09-19/preflight-v5.py` | `82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec` |
| `exchange/living-loop-runtime-qualification-2026-09-19/RUNTIME-v2.json` | `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946` |
| `candidate12/phase-regression-preparation/PREPARATION.json` | `5f3adf4a0b85d42dedb53709cf2002952f94173b4994e123f9d9c305f0389493` |
| `candidate12/phase-regression-preparation/BINDINGS.json` | `95de1e9532446578448d0477659dbe32008005e5b4b346d145de9b6edc7f78d9` |
| `candidate12/BINDINGS.json` (source12) | `cd4761052115ff07bf49da28be0ad39f0b8d22dc150daa388f5f7326a7150821` |
| consumed: `candidate12/SOURCE-REVIEW.md` | `49dbe0fbc6b8dd16b1cba6c85fdc73ed848c97bb31992a180cf0c2500ced067d` |
| consumed: `candidate12/phase-regression-preparation/SOURCE-TEST-REVIEW.md` | `5299ac17f40c924326c6eb5507438d3899dc0e1a091f6d6fa7cee841573d40ed` |

`candidate12/` abbreviates `exchange/inference-whole-pass-2026-09-23/candidate12/`. Every digest above was recomputed in this session from a fresh checkout of `c484288d93b029e7efeb4d3fe08cf7b5a3459622`, not from the original c380 worktree.

## 2. The checklist: what was checked, and how

**Runner.** I read all 416 lines.
- Only `bindings` and `child` differ in AST from the qualified v8 runner. `snapshot`, `public_ca_observation`, `subject_modules` and `main` are AST-identical.
- The top-level constant differences are exactly three: the docstring, `ROOT = HERE.parents[3]` (correct, because this directory sits one level deeper than v8's) and `SELECTION_SHA`.
- `launcher.patch` is byte-identical to a fresh `difflib.unified_diff` of the two runners.
- `main()` refuses unless `execution_enabled` is true and exactly three reviews are bound and rehash (run_db.py:394–397).

**Parent.**
- The selected span is the whole of `parent-300.py`: one undecorated `def`, lines 1–167, whose span hash equals the file hash, `aa5d458e…`.
- Its only delta from `parent-240.py` is 360→420 and 240→300 (`parent-budget.patch`).
- Every free name it uses is defined in the runner: `DOCKER`, `DOCKER_HOST`, `DOCKER_SHA`, `HERE`, `IMAGE`, `OUTPUT`, `PYTHON`, `Path`, `RUNTIME_SHA`, `SELECTION_SHA`, `bindings`, `hashlib`, `json`, `os`, `signal`, `snapshot`, `subprocess`, `sys`, `time`, `uuid`.
- The lifecycle, in order:
  1. It creates a fresh `run01` (`exist_ok=False`) and an empty `DOCKER_CONFIG`, and passes an explicit `--host`.
  2. It uses the exact image by ID (arm64/linux, `--pull=never`) under a label-owned name, with 1 GiB, 2 CPUs and 256 pids.
  3. It publishes a single loopback port, `127.0.0.1:9878`, verified from `inspect`, and waits at most 30 s for readiness.
  4. It applies the SQL through `psql -X -v ON_ERROR_STOP=1` in bound order, recording each file only on success.
  5. It starts the child with `-I -S -B -X pycache_prefix`, through a stdin bootstrap that re-hashes the runner. The child gets its own session and only `PATH`, `PSYCOPG_IMPL` and `TZ` in its environment.
  6. The child has a 300 s deadline inside the parent's 420 s. On expiry the parent sends the process group TERM, waits 3 s, sends KILL and reaps it.
  7. It removes only the inspected owned ID, with `-v`, and cuts off signals before writing results.
- The parent's pass requires all of: child exit 0, a child pass, no drift, no interruption, no cache, a reaped child, an absent container, 154 SQL files applied and all three output hashes present.

**Selector.** The SELECTION/PREPARATION logic recomputes exactly as claimed:
- 41 aliases, four of them empty packages. These are v8's 48, minus the seven named unrelated aliases, with source12's product values substituted in, plus the reviewed test and relay.
- 11 IDs: the nine original `CompositionContracts` IDs plus the two new ones.
- The configuration and instrument contract equal v8's apart from two descriptive keys, and the runtime reference equals v8's.
- The forbidden-code identity list equals the preparation's.
- The runner's import finder serves only selected aliases, from snapshot-verified bytes. It refuses unselected `packages.*` and every repository-alias prefix.

**Source/test closure.**
- All 669 path/sha references `bindings()` demands (364 unique paths) are present, with matching sha256 and byte counts, in the fresh checkout. None references c380.
- Three demanded paths lie outside the tree: the Homebrew `threading.py`, the Homebrew CA bundle and the runtime interpreter. All three match today.
- All 41 selected modules rehash. The selected test (`5ff8d0f4…`), relay (`4ceb3017…`) and composition (`4745a9ec…`) are the bytes the source/test review approved.
- The helper's import gate:
  - sets `sys.path` to exactly the stdlib, `lib-dynload` and the pinned site-packages;
  - installs itself as the only meta-path finder, with the runner's selected-alias finder ahead of it;
  - refuses `.pyc` loads and any unpinned file outside the stdlib;
  - requires `-I -S -B` and a fresh, absent pycache prefix.
- So repository code can enter only as the 41 selected files.

**Call guards.**
- `sys.settrace` and `threading.settrace` are installed after definition import (run_db.py:314). They refuse the 11 named code objects, and any frame whose globals are the selected `pipeline` module's dict (run_db.py:305–311).
- All 11 names exist at their selected definitions:
  - `fold.py:180`;
  - `pipeline.py`: lines 857, 862, 962, 1000, 1048, 1070, 1796 and 1869;
  - `router.py:162`;
  - `provider.py`: lines 122 and 168.
- No selected module imports `pipeline`. AST inspection finds only event-name strings, in `pass_basis`, `pass_basis_contracts` and `attempt_store_contracts`. No pipeline-defined object is therefore reachable from the tests, so the rule can't fire spuriously through an import edge.
- A refused call is recorded before the guard raises. CPython unsets a trace function that raises, which fails `call_guard_intact_through_cleanup`. Both are sticky fails.
- No selected module starts threads at import or starts raw `_thread` threads. `pipeline.py` imports `_thread` only for a `LockType` check (L221).
- `pass_input_contracts.render_without_reads` swaps only the profile hook, not the trace hook, and restores it. The runner fails any profile left installed (run_db.py:348).

**Network scope.**
- The audit hook admits only the following. Everything else it refuses: process spawn, DNS, `sendto`/`sendmsg` and named `ctypes.dlopen`.
  - socket creation: AF_INET/SOCK_STREAM only;
  - connect: `127.0.0.1` on 9878, 9890 and 9891;
  - bind: 9890 and 9891;
  - `getaddrinfo`: numeric `127.0.0.1` on those ports.
- None of the 41 selected modules uses `asyncio`, `socketpair`, `AF_UNIX`/`AF_INET6`, `subprocess` or `ctypes`, so removing the `AF_UNIX` allowance strikes no selected code.
- The relay creates AF_INET sockets only. It binds `127.0.0.1:9891`, its peer binds `127.0.0.1:9890`, and it connects upstream only to `127.0.0.1:9878`.
- The test's `configure()` admits exactly the two DSNs the runner builds: run_db.py:320–321 against the test's L39–47.

**SQL order.**
- All 154 entries are identical, in path, sha and order, to the qualified v8 selection's, and all rehash.
- Migrations 0001–0123 come first, gapless and ascending. After them come 31 `exchange/` SQL files: prospective schemas, fixtures, legacy bootstraps and grants.
- Index 152 is `candidate06/schema.sql`, which is the source12 schema. The last file is `regression-grants.sql`.
- The tree's newer `0125_the_review_opening_stays_private.sql`, the unfinished approval cure, is correctly not applied, because the set is pinned by content, not by directory.

**Cleanup.**
- The container's identity is checked (name, owner label, image and ID) before any use or removal.
- Only the inspected ID is removed, with `-v`, and its absence is re-verified.
- The child's process group is killed. The child's own threads are joined within a shared 10 s.
- The test's cleanup closes its non-daemon relay and peer servers (each joins its threads), joins dispatch jobs within 12 s, and fails on any survivor.
- Current state, read-only: no `libration-source-fence-*` container exists, and no `run01` exists.

**Bounds.**
- The 300 s child and 420 s parent bounds hold in the code (parent-300.py:5 and :105) and in `bindings()` (run_db.py:132–137).
- The qualified predecessor ran 37 methods at child 248.4 s and parent 270.6 s within the same bounds. This cohort is 11 methods, 9 of them among those 37.

## 3. Findings, most severe first (this review and the adjudicated second lens)

None at P0. The one P1 is environmental. §6 adjudicates it, and it is not a defect in the instrument's logic.

- **P2-1 (this review).** RUNTIME-v2 binds eight evidence files by absolute path inside another hand's worktree, `/Users/deepankerseth/.codex/worktrees/c380/…`: five `installation_evidence` files and three `host_system.evidence` files.
  - `preflight-v5.py`'s `load_manifest` drift-checks them through `pinned_items`, and the runner adds them to its own drift list (run_db.py:161–162).
  - They match today, so nothing is blocked. But a run on this machine depends on that worktree staying intact, and the instrument cannot run on another machine without a successor.
  - It cannot produce a false PASS: a missing or changed file fails closed.
  - Keep c380 intact until every run that binds RUNTIME-v2 is done. A future runtime successor should bind repository-relative copies instead.
- **P2-2 (second lens; mechanism confirmed by measurement).** `parent-300.py` feeds the runner's 25,855 bytes to the child through `communicate(input=source, timeout=0.25)`, then retries with `input=None`.
  - **The mechanism.** The bound stdlib registers stdin for writing only when that call's `input` is truthy (`subprocess.py:2098` in the pinned Python 3.12.14). So a retry never resumes the saved remainder and never closes stdin.
  - **Measured on this Mac,** with the same interpreter and the parent's exact loop:
    - a child that starts reading at once receives all 25,855 bytes;
    - a child that starts reading after 0.6 s blocks on stdin until killed.
  - **The consequence.** Inside the instrument this would be a deadline kill at 300 s: a spurious FAIL, never a false PASS.
  - **Adjudication: kept for this run.**
    - This lifecycle is the qualified one; v8 and its predecessors ran green through it. A replacement would be a new, unqualified mechanism.
    - The trigger is interpreter start-up above 250 ms. It is controlled by launching on a quiet machine with the interpreter pre-warmed (§8).
    - The signature is recorded, so a hang is diagnosed as this defect and never as product behaviour: an empty `child-terminal.txt`, `Test child exceeded its deadline`, and no `child-results.json`.
  - **Cure, docketed** for the next instrument generation with this measurement as its witness: write stdin from a helper thread and loop on `process.wait`.

- **P3-1 (this review).** run_db.py:319 records `forbidden_call_module_globals_retained = forbidden_pipeline_globals is pipeline.__dict__`. This is true by construction, since a module's `__dict__` cannot be rebound, and it gates nothing. Read it as an observation, never as a check.
- **P3-2 (this review).** The README and SELECTION call the predecessor's `AF_UNIX` allowance "unused". The predecessor's hook allowed `AF_UNIX` creation and recorded only refusals, so its outcome cannot show non-use.
  - The removal is supported independently by this review's static scan (§2, network scope).
  - The residual is that a runtime library path could still create such a socket. If one did, the run would fail closed (a false RED), never produce a false PASS.
- **P3-3 (second lens).** `threading.settrace` reaches only threads started afterwards through `threading.Thread`. `threading.settrace_all_threads` (3.12) would also reach pre-existing threads. The closure starts threads only through `threading.Thread` during tests, so nothing escapes today.
- **P3-4 (second lens).** Reloading a selected module, or deleting it from `sys.modules`, would re-execute it with new code objects and a new globals dict, defeating both the code-identity rule and the globals rule. Both lenses confirmed that no selected module uses `importlib`, `reload` or `sys.modules`. A future runner should refuse a second `exec_module` per alias.
- **P3-5 (second lens).** The audit hook does not refuse `ctypes.dlsym` or `ctypes.call_function`, `compile`/`exec` events, or file I/O. It is a scope guard, not a sandbox, as the runner itself declares for native libpq. The closure uses none of these.
- **P3-6 (second lens).** 420 s is a main-work bound.
  - Cleanup's docker calls get 20 s each beyond it.
  - The child gets its full 300 s only if that much remains after the SQL. v8's setup took about 22 s: parent 270.6 s minus child 248.4 s.
- **P3-7 (second lens).** Three pieces of polish:
  - `startup` is unbound in `child()`'s `finally` if a failure lands between the import gate and `module_origins`. That only obscures a run that has already failed.
  - `client` (run_db.py:278) is unused.
  - `required_reviews` binds review files by hash, not by their subject. So the enabling review must confirm that each bound review names this exact runner.

## 4. Residual limits a static review cannot remove

- **The parent's verdict rests on the child's own record and exit status** (parent-300.py:133–134).
  - Selected code that wrote a forged `child-results.json` and then left through `os._exit`, which is not an audited event, could make the parent read a PASS. Nothing reviewed does this, and the tests are independently reviewed.
  - So the post-run independent audit must read the saved outputs themselves, never `passed` alone:
    - `tests.txt`: the 11 exact IDs `ok`, `Ran 11 tests`, `OK`;
    - `child-results.json`: `tests_run` 11; failures, errors and skips 0; the exact `test_ids`; `forbidden_calls`, `audit_refusals`, `runtime_drift`, `input_drift`, `startup_module_drift` and `unexpected_live_threads` all empty; `call_guard_intact_through_cleanup` and `test_profiles_restored` both true;
    - `parent-results.json`: exactly 154 successful `psql` records, and container removal re-verified.
- **Native libpq sockets are outside Python's audit hook.** They are bounded by the DSNs that `configure()` admits, not by interception.
- **The expiry method's 5,000 ms qualification window runs under the call guard's per-call trace overhead.**
  - A setup that misses the window fails visibly, because the test does not manufacture time.
  - Such a failure requires diagnosis, not a retry or a relaxed clock.
- **Out of scope by construction:** timing acceptance (AC-5), whole-worker behavior and provider qualification.

## 5. Runnability today (a measured state, not an input to the verdict)

**Missing.** At the bound runtime path `/private/tmp/libration-living-loop-runtime-a616srbn`, measured 2026-09-24:
- 552 of 574 RUNTIME-v2 files are missing;
- all 16 staged wheels are missing;
- the directories are stamped 2026-09-24 00:00, consistent with macOS's nightly clean of `/private/tmp`.

The interpreter binary itself still matches (`30b2a6bf…`). In this state `bindings()` would refuse on drift, before any container is created but after `run01` exists (§6).

**Quiet machine, measured later on 2026-09-24:**
- the other hand's gate had exited;
- no `spine-intake-test-pg-*` or `spine-scratch-pg` container was running;
- `main` had not moved.

The quiet-machine condition in §8 held at that moment. It must be re-measured immediately before launch.

**Still intact:**
- the Docker CLI, `e3d9f77f…`, equal to its pin;
- Docker Desktop, running;
- the exact image `sha256:2ba9ca5f…`, cached (`pgvector/pgvector:pg18`, arm64/linux);
- the host, macOS 26.6.2 build 25G83, equal to the recorded one;
- the Homebrew CA bundle and `threading.py`, both equal to their pins.

**Recoverable without download.**
- All 16 pinned wheels are in the local pip HTTP cache, and each hashes to its recorded sha256 (16 of 16).
- The runtime manifest holds no bytecode, and the recorded install was offline, hash-required and no-compile. So a rebuild at the same path could plausibly reproduce every manifest byte.
- Whether it actually does is a measurement to make after a separately reviewed reconstruction. If it does not, every runtime pin moves, and a reviewed successor chain follows.

## 6. Second lens and adjudication

The second lens returned **REFUSE**, with one P1, one P2 and several P3s. It ran as a fresh-context sub-agent on the strongest available model and saw none of this review. It also stated: *"runner logic itself carries no P0/P1 defect I could find"*. Its report is filed verbatim beside this review as `INSTRUMENT-REVIEW-LENS2.md`.

My adjudication, finding by finding:

- **P1 — the pinned runtime is absent, so an enabled run now is a certain spurious RED that also consumes `run01`.**
  - **Agreed as a readiness finding.** I measured the same purge independently (§5).
  - **Its sharpening is new and correct.** `parent-300.py` creates `run01` before `bindings()` runs, so a run launched into a drifted environment would spend its output slot proving nothing.
  - **Adjudicated as cured by preconditions, not by an instrument change.** The two preconditions:
    1. the runtime restored byte-identical to RUNTIME-v2 by the separately reviewed restoration packet (`exchange/living-loop-runtime-restoration-2026-09-24/`), from local wheels verified against their recorded sha256, with no download;
    2. an out-of-instrument, read-only drift pre-check, immediately before invocation, of everything `bindings()` and the helper will demand.
  - **Its third cure is declined for this run:** moving `OUTPUT.mkdir` after `bindings()` in a successor parent. The reason is the same as for P2-2: it replaces the qualified lifecycle. It is docketed with that cure.
  - **This P1 binds until the lens itself confirms the cure** against the restoration result and the pre-check.
- **P2.** See §3, P2-2. It is confirmed by measurement, kept with controls, and its cure is docketed.
- **P3s.** Accepted, as §3's P3-3 to P3-7.
- **Its re-derivations agree with this review everywhere they overlap:**
  - all 364 bound references match;
  - 41 modules, 154 SQL files and 11 test IDs;
  - no selected module imports `pipeline`;
  - the AF_INET-only rule is compatible with the closure;
  - the parent span is exact;
  - the test's `configure()` admits exactly the runner's DSNs.

## 7. What a later PASS would and would not establish

**It would establish only** that these 11 exact methods pass, under all of these conditions:
- on these exact bytes: 41 aliases, of which 34 are prospective modules under `exchange/`, and the other 7 come from `packages/`, namely four package initializers plus `reasons.py`, `router.py` and `pii.py`;
- on this exact 154-file schema: 123 landed migrations plus 31 unlanded `exchange/` SQL files;
- with this fictional role;
- on this host-bound runtime;
- under these real clocks.

That is component evidence for the source12 dispatch seam.

**It would not establish:**
- source12 worker behavior. Source11's worker run failed, and the source12 worker adapter is disabled and unreviewed.
- Integration into `packages/` or the landed migration chain. 0124 belongs to P0, and 0125 is unfinished.
- Arrival-to-visible or any other AC-5 timing.
- Any real provider or model qualification.
- Q5 responsibility.
- Any part of functional platform completion.

## 8. What the enabling-only successor must be

1. **A new sibling directory** at the same depth, for example `candidate12/phase-rehearsal-v2/`, so that `ROOT` stays `parents[3]`. This directory and its bytes stay untouched.
2. **Only these changes:**
   - in SELECTION: `execution_enabled` becomes `true`;
   - `required_reviews` holds exactly three path+sha entries: `candidate12/SOURCE-REVIEW.md` (`49dbe0fb…`), `phase-regression-preparation/SOURCE-TEST-REVIEW.md` (`5299ac17…`) and this review;
   - `format` and `unmet_prerequisites` are made truthful;
   - a `disabled_predecessor` pointer binds this directory's runner and selection;
   - in run_db.py: `SELECTION_SHA` and its docstring.
   - Nothing else in either file changes.
3. **A non-maker review of that delta** before any invocation. It must also confirm that each bound review names this exact runner (§3, P3-7).
4. **The runtime proven byte-identical to RUNTIME-v2:**
   - all 574 files, the 16 wheels, and the installation and host evidence, with no drift;
   - the second lens then confirms its P1 cured (§6).
   - The alternative is a reviewed runtime successor.
5. **Immediately before invocation:**
   - the out-of-instrument drift pre-check is clean;
   - no `spine-intake-test-pg-*` or `spine-scratch-pg` container and no `run_evals`/`statespec_shards` process is running on this machine;
   - the selected interpreter has just been pre-warmed (§3, P2-2).
6. **The invocation must satisfy `require_flags` for the parent too:**
   - the selected interpreter, with `-I -S -B` and `-X pycache_prefix=<phase dir>/parent-pycache-absent`;
   - `--runner-sha <runner>` and `--preflight-result-sha e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132`;
   - an outer supervisor that allows more than 420 s plus cleanup.
7. **Exactly one run.** Consume it, verify the container is absent, and complete the independent audit of §4 before anything else runs.
