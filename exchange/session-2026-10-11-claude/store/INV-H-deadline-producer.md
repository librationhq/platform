# INV-H: what the STORE normal entry needs for its deadline, and whether a road exists that avoids the sealed files

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

Worker 4863, 2026-10-11. Report only: I ran no tests, started no container, fetched nothing, and edited nothing.
Short names used below:
- **W** = the composition worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/store-composition-4859` at `d1f0cba2d`.
- **S** = `W/packages/spine/tests/notification_activation_store_support.py` (42683 bytes, sha `cdac95a1…`; this equals `NORMAL_SUPPORT_PIN` at `native/operate.py:100`).
- **P** = `W/exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06`.
- **C** = the continuation worktree at `e884b36e9`.
- **SW** = `W/packages/spine/tests/test_notification_activation_store_support.py`.

`git diff --stat a2eed0dfb d1f0cba2d -- evals/ .github/ 3_Engineering.md` printed nothing, so W's sealed files are the same as main's.

## Bottom line
1. **What the entry needs.** Before it launches anything, the entry needs a private origin record written by `evals/run_evals.py` (pinned by its bytes) for the command `python3 evals/statespec_shards.py`. The record carries that command's monotonic start time, a finish time of start + 1800, and an operation end at least 150 s before finish. It is tied to the parent-process chain, a nonce, and the source commit and tree (S:358-391). Today the oracle writes no such record (`run_evals.py:267`) and the registry lists no producers (`deadline-producers.json:1`). So even a valid binding is refused with DEADLINE at S:352-353.
2. **A road that avoids the sealed files exists on paper. It is unwritten and no door has judged it.** It works like this: the test reads the kernel's record of when its parent process started. That parent is the statespec runner, and the test checks it really is `python3 evals/statespec_shards.py` running under a `run_evals.py` whose pinned bytes carry `timeout=1800`. Runner start + 1800 is never later than the real kill, because CPython starts the timeout clock only after the child process exists. The support module already has the arithmetic for this: `conservative_deadline` (S:53-71), which has witnesses but no production caller. Its docstring says: "The caller must independently authenticate the original statespec ancestor." The record calls this kind of road possible and not written (P/HANDOFF.md:165). Whether it satisfies Q84 item 6 is for root or the founder to decide.
3. **The deadline is not the only blocker.** The profile is hard-pinned to local macOS CPython 3.14.3 (S:349). CI has no binding, and the Linux profile is unqualified. So CI's shard-6 job will fail on this entry whichever deadline road is taken. Whether the 56 cases fit inside the shard's time cap is not established, because no measured native56 duration exists.
4. **If the sealed road is chosen**, the founder must write an amendment that rewrites two §22 blocks, re-seats the seal, and decides the E4.4 line-budget question (section D).

## A. What `run_installed56` does when a binding is present
**The binding.** `SPINE_STORE_NORMAL_BINDING` names a file, which must be:
- absolute, resolved, owned by the same user, single-link and mode 0600 (S:326-333);
- schema 2, with exactly the keys `{schema_version, repository, subject, tree, acquisition, attempt, native_paths, port, run_prefix, authority_paths, normal}` (S:531-533).

`normal` must hold exactly `{profile_id, deadline_record, deadline_identity, source_admission_record, source_admission_identity, invocation}` (S:345-348).

**The order of checks:**
1. Deadline (S:534).
2. External source-admission receipt (S:535, 395-451).
3. Cached profile pin (S:536-538).
4. Authority refs (S:540).
5. Native role bytes (S:541-545).
6. A fresh attempt directory (S:549-553).
7. Source and deadline checked again (S:567-568).
8. The controller is started with a clean environment (S:570-573) and waited on until `finish` (S:574).
9. After that: source and deadline checked again, and a refusal if now ≥ finish (S:666-669).
10. Validation (S:97-250).

**"Producer" and "origin handoff."**
- The registry must be in state `INDEPENDENTLY_QUALIFIED_ORIGIN_HANDOFF` (S:352).
- The origin's `producer` must be a registered `{path, bytes, sha256}` row with path `"evals/run_evals.py"`, matching that file's current bytes (S:363-369). So a producer is the program that writes the origin record, pinned by its bytes.
- The origin handoff is the record that producer passes to the test, with exactly the keys at S:358-360.

**Checks on the record (S:379-391):**
- The binding's `invocation` must equal the record's six fields.
- `clock_id` must equal this process's monotonic clock, which must be monotonic and not adjustable.
- The chain must hold at least 2 distinct pids, with `chain[0] == original_pid`.
- In the test, `[getppid(), getpid()] == chain[-2:]`; in the controller, `getppid() == chain[-1]`.
- Subject and tree must equal the binding's.
- `0 ≤ start ≤ now`, `finish == start + 1800`, and `now < operation ≤ finish − 150`.
- `command == ["python3", "evals/statespec_shards.py"]`.

**How the deadline is used.** It is one cutoff for the whole command, not a budget per case.
- The controller computes the same pair (`native/operate.py:146`).
- In normal mode it runs to `OP_END`; the 7200 s envelope applies only outside normal mode (`operate.py:642-643`).
- Each case runs to min(OP_END, now+300) (`operate.py:465`).
- Retirement runs to min(FINAL_END, now+75) (`operate.py:397, 604`).
- A late start keeps the original finish (witness at SW:723-729).

**The refusal paths, quoted:**
- `if not value: raise StoreNormalFailure("PRECONDITION")` (S:527-528).
- `if normal["profile_id"] != "local-cpython3143-macosarm64": raise StoreNormalFailure("RUNTIME")` (S:349-350).
- `… producers.get("state") != "INDEPENDENTLY_QUALIFIED_ORIGIN_HANDOFF": raise StoreNormalFailure("DEADLINE")` (S:352-353).
- DEADLINE also for a mismatched record identity (S:354-356), wrong keys (S:361-362), a producer that is not registered or has changed (S:363-369), any failed join (S:379-391), and lateness (S:668-669).
- A timed-out wait becomes public `CANCELLED` (S:631), after a passive custody branch that "may outlast the cap" (S:594-595).
- Anything that is not a `StoreNormalFailure` becomes APPARATUS (test file lines 17-18; S:258-259, 320).

**Without a binding** the result is PRECONDITION. **With a well-formed local binding today** it is DEADLINE, raised before any controller or container starts. The witness at SW:623-640 asserts that `Popen` is not called.

## B. The sealed road the Codex root chose
P/HANDOFF.md:159 describes it: *"In inactive r3 support, _normal_producer359–367 reads only evals/run_evals.py and requires its exact registry row; _normal_handoff399–443 requires oracle/runner stages, the literal statespec command, whole template/clock/nonce/source joins and retained parent chain. prepare_normal_command446–493 issues the prelaunch origin; prepare_normal_worker_binding513–541 generates the real final schema2 record."*

HANDOFF:161 describes current main: the oracle *"performs subprocess.run(...,timeout=1800) and issues no normal handoff"*, and the runner *"launches unittest with no preparation/producer call."*

The r2 review (`C/exchange/CODEX-STORE-COMMAND-BUDGET-TRANSPORT-R2-COORDINATE-QUALIFIED-2026-10-08.md:59-63`) adds three proposed oracle and runner changes:
- The oracle (its lines 331–339) records the time right after `subprocess.run` returns and *"fails when observation is at or after finish"*.
- The runner (its line 395) wraps support preparation in `except Exception`.
- Both load the support module by compiling the exact bytes they hashed.

**Sizes.**

| File | Current (`wc -c`, `shasum`; matches HANDOFF:161) | Proposed r2 = r3 (`C/exchange/CODEX-STORE-COMMAND-BUDGET-TRANSPORT-R3-SOURCE-REVIEW-2026-10-08.md:15`) |
|---|---|---|
| oracle | 19408 / `adb83571…` | 23581 / `a6c6cb73…` |
| runner | 29014 / `581bd90c…` | 31906 / `24d2391d…` |
| support | 42683 | 60355 |
| deadline data | 312 | 504 |

A different pair is bound by Option2: oracle 19679/`42b1938a…` and runner 31139/`af88e9bc…` (HANDOFF:157). Which pair would be seated "remain[s] unresolved" (HANDOFF:163). I did not read either set of proposed files.

**What the entry would receive:** an origin record written by the oracle before it launches the shard command, plus a final schema-2 binding per worker generated by the runner. How the binding path reaches the unittest process is not established, because I did not read the proposed files.

**Status:** r3 is accepted at source level for its two-block change only, "not executed/native/cache/tool-runtime qualification" (r3 review:7). Root chose it as the first candidate (HANDOFF:163, 173; `NORMAL-ENTRY-RECONCILIATION.2026-10-10.json` `.producer_decision`).

## C. Roads that avoid the sealed files
**(1) What the runner already exports.**
- The environment is `dict(os.environ, SPINE_TEST_WORKER=…)` (`statespec_shards.py:351`), and `run_evals.py:267` passes no `env`. So a binding path set before the gate does reach the test with no sealed change. No start time or deadline is exported.
- **The lock file:** the pid is written at `statespec_shards.py:340-344`, after discovery and partitioning (`:425-497`). Its mtime is therefore later than the true start (not conservative), it is a wall-clock time, and the file sits in world-writable `/tmp` at an overridable path (`:115-119, 315-323`). **I reject it.**
- The useful export is implicit: the unittest process's `getppid()` is the runner itself (`:353-356`), and the kernel records when that process started. That leads to road (4).

**(2) Own process start + cap.** The unittest process starts after the runner's discovery and lock, so own start + 1800 is later than the real cutoff by an interval nothing bounds. The module itself forbids this: *"No module, unittest, controller, or child start earns a new 1800 seconds"* (S:59). **I reject it as stated**; using the parent's start instead turns it into road (4).

**(3) A wrapper that is imported first.** `packages/spine/tests/__init__.py` (3966 bytes) already runs code at import time (the network tripwire) and says it is imported before any test module. A timestamp taken there is the unittest process's start, so it has the same flaw as (2). The runner allows it, since a timestamp is not a test (`statespec_shards.py:247-260`), but it adds no honesty. **I reject it.**

**(4) Derive the deadline from the authenticated statespec runner. This is the road the module already anticipates.**
- **The arithmetic exists:** `conservative_deadline` computes finish = observed + 1800 − elapsed_lower_bound − lookup − rounding − launch, and operation = finish − reserve, with reserve ≥ 150 (S:53-71). Witnesses are at SW:476-503. `git grep` shows no production caller.
- **Reading the runner's start time with the standard library:**
  - Linux: `/proc/<ppid>/stat` starttime, counted from boot and not adjustable.
  - macOS: here `time.get_clock_info('monotonic')` reports `mach_absolute_time()`. libproc `proc_pid_rusage` (`ri_proc_start_abstime`) is the matching process-start source, reachable through ctypes; I did not verify it by running it.
  - `ps -o etime` and sysctl `p_starttime` are wall-clock and would break S:381's rule against adjustable clocks.
- **Authentication:**
  - The parent's argv is `python3 evals/statespec_shards.py`, with cwd = the repository.
  - The grandparent runs `evals/run_evals.py`.
  - The registry pins `run_evals.py`'s bytes, as it already does (S:363-369), which carry the literal at `:267`.
  - This is cooperative trust only, which is also all the current design claims (S:340).
- **Why it is conservative:** CPython's `run()` does `with Popen(...) as process: process.communicate(input, timeout=timeout)` (`subprocess.py:554-556`), and `communicate` sets `endtime = _time() + timeout` with `_time` = monotonic (`:1215`, `:54`). So the runner exists before the clock starts, and every preparation step and every other module in the shard counts against the deadline. I verified this in local CPython 3.14.3 only. CI uses 3.12, which I did not check.
- **What changes, all in files that are not sealed:**
  - S: a new state in `qualified_normal_deadline`, the parent-process lookup, a call to `conservative_deadline`, and a `normal` key set with a state field.
  - `deadline-producers.json`: a new state naming the pinned oracle as the source of the cap.
  - `NORMAL_SUPPORT_PIN` at `native/operate.py:100` and `contrasts/operate.py:103`, plus their controller path (`:146`/`:149`), where the chain is one process deeper.
  - The handoff witnesses (SW:623-729). Replacing them is a checker change.
  - The external receipt pins (S:418-431).
- **Honesty:** it meets the brief's definition, because it uses the real shard's clock and the oracle's real cap. Compared with the sealed road it loses an oracle-issued nonce and the oracle-side refusal of a late passing exit.
- **Accepted scope:** the 56 selectors, assertions, fixture and product are untouched (pins at S:37, check at S:151-154). The accepted 56 and 15 keep their recorded scope. Every road needs a fresh native56 run in normal mode, because the accepted run was not in normal mode (`operate.py:642`). Changing the controller pin raises Q84 item 2's "recheck affected proof" question for the 15. r2/r3 changes both controller pins too (r2 review:67), so this cost is the same on both roads.
- **What a door would need:**
  - A source door on the change.
  - Witnesses written red-first by a different author, covering:
    - a hand-run with no statespec parent;
    - a runner not started by `run_evals.py`;
    - changed oracle bytes or a changed cap literal;
    - an adjustable or unavailable clock;
    - an exhausted budget;
    - the deeper chain the controller sees.
  - A sabotage check: substituting the unittest start time must turn a witness red.
  - Root or the founder must decide whether a deadline derived at run time meets Q84 item 6 (*"bind … stricter normal deadline before execution"*) and HANDOFF:165 (*"distinct authentic owner/lineage protocol and schema discriminator"*).

**(5) The record's "externally owned earlier cutoff" (HANDOFF:165).** A launcher would record a monotonic time and then exec `run_evals`. That is conservative, because `run_evals` runs drift, Card and canon-pins first (`run_evals.py:308-310`). But it only works where the launcher is used: `scripts/land.sh:537` and the sealed CI workflow both call `run_evals` directly. It is weaker than (4).

**Not a road:** skipping the test when no binding is present. Q84 item 2 says "Keep native56 in the real normal test path".

## D. The founder act, if the sealed road is chosen
Q84 excludes this: its packet's `.exclusions` reads "No sealed/workflow/oracle/pin edit". Item 4 says: "If one is actually needed, present its exact amendment separately."

The steps the record names:
1. A written amendment (`CAMPAIGN_CONTRACT.md:120-121, 129`; E1.4 at `3_Engineering.md:88`; E4.2 at `:167`).
2. Replace the embedded blocks `evals/run_evals.py` (`3_Engineering.md:962`) and `evals/statespec_shards.py` (`:1514`), then re-materialize them byte for byte (drift guard `run_evals.py:232-259`; recipe `3_Engineering.md:838-844`).
3. Recompute `section22_manifest()` (`check_pins.py:178`) and re-seat `CANON_SECTION22_SHA256` (`check_pins.py:164`, currently `ae2e290f…`; `check_pins.py` is itself sealed). Record its new sha in D-078 (`CAMPAIGN_CONTRACT.md:130`).
4. Add a §18 seal row and a §17 row (precedent at `3_Engineering.md:2191`).
5. Decide E4.4: "≤1,500 lines … within budget at every change" (`:175-176`), against a file that is 2300 lines and 261483 bytes (`wc -c -l`). HANDOFF:163 says: *"Inserting only the two producer deltas does not establish the loadability cure. A lawful current-source pruning/cure≤1500 or a separately accepted reserved loadability/source-home amendment is still missing."* OPTION2-EDITORIAL-1500 (`C/…/CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md:1535-1546`) is inactive.
6. Then the ordinary changes: registry state, the r3 support and controller assembly, and rebinding the receipt (HANDOFF:163).

**The smallest packet for him to ratify:**
- the two complete proposed files, their diffs against `adb83571…`/`581bd90c…`, and their door;
- the resulting manifest digest;
- the E4.4 decision;
- the amendment text with its §18 and §17 rows.

The workflow block stays unchanged.

## E. Cost in the gate
- **No measured duration exists.** `native-source.json` has no timing field (its keys are `schema_version, basis, selectors, authority_provenance, inputs, product_graph`). The normal-entry door says: "accepted native56/15 contain no established overall elapsed evidence" (`C/exchange/CODEX-ACT1-STORE-NORMAL-ENTRY-INDEPENDENT-DOOR-2026-10-08.md:96`).
- **Limits:** 300 s per case (`operate.py:465`), 60 s readiness (`:505`), 75 s retirement (`:397`). Every case creates its own container (`:479-488`) and applies 128 migrations plus 0129 (S:155-158, 194-200).
- **Placement:** shard 6 of 6, with 26 modules including `test_governed_handoff`. I computed this by copying the logic of `statespec_shards.py:268-282` over `test*.py` in W: 157 modules, entry at position 83.
- **Last recorded full local oracle** (2026-09-30, 153 modules, a different partition): per-shard 929.3/685.6/807.2/507.9/555.3/1143.1 s, wall 1143.2 s (`W/exchange/DOCKET-2026-09-26.md:1030`).
  - Headroom: 1800 − 1143.2 = 656.8 s, less the entry's 150 s reserve, leaves 506.8 s.
- **Estimate, not a measurement:** the runner's docstring gives about 20 s per container for 88 migrations (`statespec_shards.py:21-27`). 56 × 20 = 1120 s, which is more than 506.8 s. Even the idlest shard gives 507.9 + 1120 = 1627.9 s against 1650 s usable.
  - Fit is not established.
  - Shard placement is decided by the sealed runner's HEAVY list (`:155`).
- **CI:** each job has its own 1800 s cap for one shard (`ai-code-gates.yml:104-108`), but CI cannot run the entry at all (S:349; `linux-wheel-references.json` state `UNREVIEWED_SUPPLIER_REFERENCES_NO_ACQUISITION`).

## F. Unknowns
- Whether libproc gives a monotonic process start on macOS, and CPython 3.12's timer order.
- The contents of the sealed-road proposed files, and how they pass the binding path to the unittest process.
- The native56 elapsed time, and per-module times in shard 6.
- **Custody after a cap kill:** `run_evals` SIGKILLs the runner (`statespec_shards.py:76-82`), while the unittest process and the controller run in their own sessions. The runner's sweep never names the native containers (`:396-399`), and S:594-595 says passive custody may outlast the cap.
- How root or the founder will read Q84 item 6.
- I did not observe the PRECONDITION failure myself; it is from reading the code.

## Disclosures
- **Files not where the brief said:** `HANDOFF.md` and `NORMAL-ENTRY-RECONCILIATION.2026-10-10.json` do not exist in C at `e884b36e9` (`find` returned nothing). I read them at P in W.
- **Proposed files not read:** I did not open the Codex STORE worktree that holds the r2/r3 proposed files.
- **Slips:**
  - One read-only command started with `cd /tmp >/dev/null;` before a `git grep`; that is §8 E-3's class of mistake, though nothing was written.
  - A grep of the Q84 packet printed walled-path strings that the packet lists as held inputs; no walled file was opened.
  - An `ls -t` of `W/exchange` printed the directory name `sealed-lane`.
- **Save:** not attempted. This run has no Write tool, and the harness instruction forbids sub-agent report files. The root should save this text verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/store/INV-H-deadline-producer.md`.
