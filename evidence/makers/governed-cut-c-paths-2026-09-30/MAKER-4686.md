*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness's standing instruction to sub-agents refuses a report file, and the maker did not route around that. The harness indents every line of a hand-back by two spaces; that indentation is removed here and nothing else is changed. The scratch files beside this file are the maker's own.*

# MAKER 4686: committed witnesses for five paths of the Cut C performer (door 4678 A4; PR-125 (3))

I am Maker 4686 (Claude Opus 5.5). My definition pins xhigh effort and the founder asked for high; I ran as defined. I spawned no agents. The harness refuses a sub-agent's report file, so no file was written and this message is the whole report.

**The result in short.** All five witnesses are committed locally in one commit, `1be34465`, and nothing was pushed. Each is `ok` on the base, as expected by construction. Each one's σ, a one-hunk sabotage of `handoff.py`, turns an assertion of that witness red (FAIL, never ERROR), while journey 1 and the living loop stay green. No product file changed and no finding needs a cure.

**Interrupted and resumed.** A network failure stopped me at about 01:02 IST, and I resumed at 01:05 on the coordinator's message.
- **State on resuming.** The scratch tree's `handoff.py` was clean (`git diff --quiet` rc 0; the loop had already restored the last σ, "restored w5: diff_quiet_rc=0"). WT was at `276fde73`, with my witnesses uncommitted (`301 0`). There was no container and no process of mine.
- **No run was in flight at the interruption.** The σ loop had finished at 01:00:11, and all 18 σ logs carry their `Ran`/`OK`/`FAILED` line.
- **One run was void, and I re-ran it.** `w5_living_loop.log` ended `FAILED (errors=2)`. Both errors were `socket.gaierror: [Errno 8] nodename nor servname provided`: two living-loop tests call `astray.call(…)`, and name resolution runs before the test's guarded `connect`.
  - This is environmental, in code σ5 does not touch.
  - It is consistent with the network outage, but not established as the same one.
  - DNS resolved again at 01:06, and I re-ran σ5's whole set (the witness, journey 1 and the living loop). The void logs are kept as `sigma/VOID_w5_*.log`.
  - No other run was re-run.

## Basis
- **Tip check (first command).** `git -C ".../gh-cut-c-performer-cure-4680" rev-parse HEAD` printed `276fde735d2e0a0aef960a2f956c703a3ca380c2`. It printed the same at closure. I never edited that worktree.
- **WT:** `~/Work/.libration-platform-worktrees/gh-cut-c-paths-4686`
- **Branch:** `claude/gh-cut-c-paths-4686`, created off `276fde73`.
- **Final tip:** `1be34465a26686865a02027b66069b2bfc4de706`, local only.
  - `ls-remote --heads origin claude/gh-cut-c-paths-4686` returned 0 lines. There is no pull request.
- **Worker and scratch:** worker 4686, container `spine-intake-test-pg-4686`, port 5501+4686 = 10187. Scratch is only under `…/scratchpad/4686/`.
- **Read first:**
  - door 4678's report (its disclosures and A4), its drive and `drive.log`;
  - the cure's hand-back (4680);
  - `handoff.py` (`_record`, `_recover`, `_restore`, `_intent`, `_enter`, `_uncertain`, `_unless_idle`, `_isolated`, `sweep` and its R7 docstring);
  - `worker.py`'s `_handoff` and `beat`;
  - the `cutc_*` fixtures, `handoff_isolated_store_fixture`, `handoff_ratify`, `handoff_fold`, and B's Origin test;
  - the races module's apparatus and the cure's class;
  - `TESTING_DOCTRINE.md`; THE_HANDOFF §3.14–§3.20, §8 and §8.8;
  - contract 4650 §4–§6; TC rows U1, S1, S3 and S5a; PR-119 and PR-125.

## Files changed (`276fde73` → `1be34465`)
| path | numstat | lines at HEAD | sha256 (16 hex) |
|---|---|---|---|
| packages/spine/tests/test_governed_handoff_races.py | 301 0 | 2326 | c88026d277a6e07d |

- **What was added:** one apparatus class, `CutCLiveAckLoss`, and one test class, `GovernedHandoffCutCDrivenPaths`, with five methods, after the cure's class.
- **Additions only, all after the old last line:**
  - The `-U0` hunk is `@@ -2025,0 +2026,301 @@`; with default context it is `@@ -2023,3 +2023,304 @@`.
  - `grep -c '^-[^-]'` over the diff printed 0.
  - The base file had 2025 lines. `head -n 2025` of HEAD's blob hashes to `a80c06197bfccb37`, the base file's own sha.
- **One file only:** `git diff --numstat 276fde73 HEAD` names this file alone. `git diff --quiet 276fde73 HEAD -- packages/spine/triage packages/spine/worker.py packages/spine/paging.py db ARCHITECTURE_MAP.md exchange` returned 0.
- **Imports added in the appended section:** `dataclasses`, `datetime`/`timedelta` and `UUID`. The module already carries imports in the middle of the file.
- **Reused, not redefined:** `CutCCursor`, `gh.cutc_*`, and the cure class's `_world` (bound in as `_world = GovernedHandoffCutCPerformerCure._world`, the pattern of `_second_tenant = gh.….\_second_tenant`).

## The five witnesses
Run alone on the untouched base, the class printed `Ran 5 tests in 48.618s` / `OK` (rc 0).

**How σ was run.**
- A detached scratch worktree `…/4686/wt` at `276fde73`, with my witness file copied in; the sha256 `c88026d277a6e07d` matched WT's.
- Each σ is one exact replacement in `handoff.py`, applied by `sigma.py`, and `-U0` shows 1 hunk for each (diffs in `sigma/sigma_*.diff`).
- Each σ run was: the witness, then journey 1 and the living loop (E\*, measured on those two modules only), then `git checkout` and `git diff --quiet` → 0.

"R:n" is line n of the committed races module.

**P-W1 — TC S1, the once-only origin correction, through the beat** (`_record`, pass 2b). `ok` on the base.
- **Construction:** B's Origin construction with two beats and no seam.
- **Asserts:**
  - organ `origin_corrected` == 1 (R7: "S1 origin corrections written");
  - `origin_basis` is `callback_stage`, `origin_at` equals `early`, and `first_due_at` equals `early` + 60 s;
  - exactly one `origin_corrected` operation;
  - the second beat has `origin_corrected` 0 and `failures` [], with the count still 1.
- **σ:** `-        if basis == "discovery_only" and earlier is not None and earlier < origin:` / `+        if basis == "discovery_only" and earlier is not None and earlier > origin:` (`@@ -1056 +1056 @@`).
- **RED** at R:2145, `self.assertEqual(organ.get('origin_corrected'), 1, …)`: `AssertionError: 0 != 1 : ({}, {… 'origin_corrected': 0, … 'pages': {'sent': 0, 'unconfigured': 1, 'stale': 0}})`. Witness run: `Ran 1 test in 16.333s` / `FAILED (failures=1)`.
- **E\*:** journey 1 `Ran 1 test in 19.766s` / `OK`; living loop `Ran 20 tests in 33.632s` / `OK`.

**P-W2 — TC U1, "callback throws" before any receipt** (the `_enter` `_CallbackError` handler). `ok` on the base.
- **Asserts:**
  - one call to the patched `accept`;
  - organ `failures == [{'episode_id': …, 'error': 'RuntimeError'}]` (R7: "and one per `callback_error`"), and nothing under `errors['emergency_handoff']`;
  - the attempt is `(0,'prepared',None,'callback_error',None,'reconcile',1,1)`, `recovery_pending` is True, and the store is `([], {})`;
  - after the lease: one receipt with `entry.lease_generation` 2, calls `{'accepted': 1}`, and the patched call count still 1.
- **σ:** `-        _uncertain(conn, t, attempt, "callback_error")` (`@@ -1291 +1290,0 @@`).
- **RED** at R:2188, the attempt assertion: `AssertionError: Lists differ: [(0, 'prepared', None, None, None, 'claimed', 1, 1)] != [(0, 'prepared', None, 'callback_error', None, 'reconcile', 1, 1)]`. Witness run: `Ran 1 test in 16.266s` / `FAILED (failures=1)`.
- **E\*:** journey 1 `Ran 1 test in 20.586s` / `OK`; living loop `Ran 20 tests in 32.848s` / `OK`.

**P-W3 — `callback_error` after the fake committed, closed by lookup in one commit.** `ok` on the base.
- **Asserts:**
  - first beat: the attempt reads as in P-W2, P is True, and store calls are `{'accepted': 1}`;
  - after the lease: attempt `(0,'observed','accepted','callback_error','lookup_result','observed',1,1)` with `recovery_pending` False, in one tuple;
  - the progress facts staged by that beat are exactly `['outcome_observed','recovery_completed']`, all with one `created_at` (the staging transaction's `now()`, per migration 0096);
  - store calls still `{'accepted': 1}`, and `failures == []`.
- **σ:** `-            cur.execute("UPDATE spine.emergency_handoffs SET recovery_pending=false"` / `-                        " WHERE tenant_id=%s AND episode_id=%s", (t, ep))` / `+            pass` (`@@ -1105,2 +1105 @@`).
- **RED** at R:2234: `AssertionError: Tuples differ: ([(0, 'prepared', None, 'callback_error', None, [21 chars]True) != ([(0, 'observed', 'accepted', 'callback_error', [38 chars]alse)`.
  - The beat's organ shows `'recovered': 1, … 'failures': [{…, 'error': 'CheckViolation'}]`: the guard refused that commit.
  - Witness run: `Ran 1 test in 27.059s` / `FAILED (failures=1)`.
- **E\*:** journey 1 `Ran 1 test in 20.170s` / `OK`; living loop `Ran 20 tests in 35.062s` / `OK`.

**P-W4 — Decision A5, the fence's COMMIT acknowledgment lost on a live connection after the commit.** `ok` on the base.
- **Apparatus:** `CutCLiveAckLoss`, which sends the COMMIT of the transaction that ran `eh_validate_entry`, reads its result, then raises a no-sqlstate `OperationalError` while the connection stays open and idle.
- **Asserts:**
  - a dict, not an exception, left the beat;
  - the handoff logger's output is exactly `['WARNING:packages.spine.triage.handoff:emergency_handoff: outcome ACK uncertain; attempt <attempt_id> already observed']`;
  - `(fired, closed) == (True, False)`;
  - one receipt, `{'accepted': 1}` and one accept;
  - the attempt is `('observed','accepted',None,'accept_result')`, and `failures == []`;
  - a second beat on the same connection leaves counts at `{'lookup': 1, 'accept': 1}`.
- **σ:** `-            if refused.diag.constraint_name != "eh_attempt_immutable":` / `+            if refused.diag.constraint_name == "eh_attempt_immutable":` (`@@ -1308 +1308 @@`).
- **RED** at R:2272, the `assertLogs` block: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.triage.handoff`. Witness run: `Ran 1 test in 16.954s` / `FAILED (failures=1)`.
- **E\*:** journey 1 `Ran 1 test in 19.990s` / `OK`; living loop `Ran 20 tests in 31.948s` / `OK`.
- **A second σ′, run in addition** (R6's hunk over-reaching): `-    if not conn.closed and conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:` / `+    if not conn.closed:` (`@@ -973 +973 @@`).
  - **RED** at R:2274: `AssertionError: OperationalError('the connection closed during the emergency_handoff organ') is not an instance of <class 'dict'> : (True, True, OperationalError(…))`. Witness run: `Ran 1 test in 16.474s` / `FAILED (failures=1)`.
  - **E\*:** journey 1 `Ran 1 test in 19.630s` / `OK`; living loop `Ran 20 tests in 31.755s` / `OK`.
  - It shows P-W4 is what refuses an `_unless_idle` that closes an idle connection; E-W7 and E-W7b expect a close.

**P-W5 — the fence's capability check refuses before any lookup** (Contract §5 step C; `_enter`, C.2). `ok` on the base.
- **Construction:** `handoff.load_authority` patched test-side (as `cutc_barrier` patches it) to return `dataclasses.replace(real, contacts=(('fictional-other-desk','555-0199'),))`.
- **Asserts:**
  - counts `{'lookup': 0, 'accept': 0}`;
  - `failures == [{'episode_id': …, 'error': 'HandoffRefused'}]` (R7: "one per row move that raised any other refusal");
  - the attempt is `(0,'prepared',None,None,None,'claimed',1,1)`;
  - after the lease, with the real `load_authority`: one receipt at `lease_generation` 2 and `{'accepted': 1}`.
- **σ:** `-                _fail("store_refused", "The prepared request does not bind its loaded authority.")` / `+                pass` (`@@ -1255 +1255 @@`).
- **RED** at R:2318: `AssertionError: {'lookup': 1, 'accept': 1} != {'lookup': 0, 'accept': 0}`.
  - The re-run witness gave `Ran 1 test in 17.212s` / `FAILED (failures=1)`. The void first run also failed at R:2318, `Ran 1 test in 16.631s`.
- **E\* (re-run):** journey 1 `Ran 1 test in 19.888s` / `OK`; living loop `Ran 20 tests in 34.034s` / `OK`.
  - The void first run gave journey 1 `Ran 1 test in 19.594s` / `OK` and living loop `Ran 20 tests in 34.931s` / `FAILED (errors=2)`, both errors the DNS `gaierror` above.

**E\* result.** Under all six σ, neither journey 1 nor the living loop reddened, so each witness is the only refuser of its σ among that pair. The full E\* set of 200 was not run.

## Did the cure change any of these paths?
No path changed what the door's drives asserted. The differences:
- **R1:** the entry check runs first in every witness, on a synthetic campus, and passes.
- **P-W1:** R2 moved the pass-5 write that marks this manual episode `unconfigured_contact`. Nothing in the witness reads it. I beat with no seam where D5 passed the fake; S1's path does not read the seam.
- **P-W4:** R6's `_unless_idle` now sits on this path and is a no-op on an idle connection. σ′ witnesses that.
- **P-W3's label:** the brief (and `_recover`'s own comment) name this close S5a. By TC's rows, the pair written — the first known outcome, then `recovery_completed`, in one transaction — is S3's. TC's S5a (a receipt already immutable while P is still open) is not what this path builds. The witness asserts the pair and its single transaction.
- **P-W3 and P-W4 assert more than the drives did:** P-W3 adds the one-transaction check. P-W4 adds the exact log line and runs the beat through `_world`, so an escape reads as FAIL.

## Whole-module runs
All sequential, one container, from WT's root, on the same bytes (`c88026d277a6e07d`), before the commit: `SPINE_TEST_WORKER=4686 python3 -B -m unittest -v packages.spine.tests.<m>`.
```
test_governed_handoff_races rc=0 wall=379s | Ran 47 tests in 378.929s OK
test_governed_handoff rc=0 wall=612s | Ran 91 tests in 611.370s OK
test_living_loop rc=0 wall=33s | Ran 20 tests in 32.769s OK
test_journey_1_member_reports rc=0 wall=21s | Ran 1 test in 19.921s OK
test_suite_integrity rc=0 wall=35s | Ran 6 tests in 35.026s OK
test_archmap rc=0 wall=5s | Ran 13 tests in 5.146s OK
test_tenancy_guard rc=0 wall=17s | Ran 11 tests in 16.862s OK
archmap --check rc=0 wall=2s | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```
- **FAIL/ERROR lines:** `grep -cE '^(FAIL|ERROR):'` printed 0 in every log. In the races log, P-W1 through P-W5 each end `... ok`.
- **The map:** not regenerated, because the check exited 0.
- **`test_tenancy_guard`:** run because the walls require it for any change that adds SQL, and my `_progress` adds one SELECT carrying `tenant_id=%s`. Its scans skip `tests/` (`test_tenancy_guard.py`:566, :618, :698), so it measures nothing about this change.
- **Person-data:** `pii.non_fictional_pii` over my appended lines found 0 hits. That is the function `check_landing.py`'s check 5 calls on added lines. `555-0199` is in the fiction range.

## Runtime and shard
- **Races module:** 339.736 s with 42 tests (the cure's hand-back) → 378.929 s with 47 tests (this run), local.
- **Handoff module:** 630.786 s → 611.370 s. Its content is unchanged; the difference is run-to-run variation.
- **Shards:** `statespec_shards.partition(discover(), 6)`, imported read-only, gives sizes `[26, 26, 26, 25, 25, 25]` out of 153 modules, with `test_governed_handoff_races` in shard 1 and `test_governed_handoff` in shard 6.
  - The partition orders modules in its `HEAVY` list by file size, so I compared the base with WT's tree: base via `git archive 276fde73 packages/spine/tests` and `SPINE_TESTS_ROOT`, against WT.
  - The two partition JSONs `cmp` equal (rc 0). The races module is not in `HEAVY`, and **no module changed shard.**

## The commit
- **sha:** `1be34465a26686865a02027b66069b2bfc4de706`
- **tree:** `e622792027cc3dce3ea1318474bedb5c36386ad7`
- **subject:** `test: the performer's five driven paths get committed witnesses — S1 through the beat, callback_error before and after a real accept, the lost fence acknowledgment on a live connection, the capability refusal (door 4678 A4)`
- **Body:** it names each witness, its contract row, its σ and the σ's RED line, and me as maker 4686 (Claude Opus 5.5).
- **Manifest:** `Work manifest:` / `301	0	packages/spine/tests/test_governed_handoff_races.py`, equal to `git show --numstat --format='' HEAD`.
- **Trailers:** `interpret-trailers --parse` prints four lines:
  - `Landing-Basis: founder 2026-09-29 · PR125 Cut C path witnesses under live continuation`
  - `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
  - `Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>`
  - `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` — the disclosed fourth.
- **Revert:** `git -C "~/Work/.libration-platform-worktrees/gh-cut-c-paths-4686" revert --no-edit 1be34465a26686865a02027b66069b2bfc4de706`

## What the brief asked that I did not do, or did differently
- **One extra σ:** I ran σ′ for P-W4, the `_unless_idle` over-close, in addition to its named σ.
- **Pushing:** I did not push and opened no pull request, per the brief (the maker definition's "push" is narrowed by it).
- **Map regeneration:** not needed; the check passed.
- **One extra module:** I ran `test_tenancy_guard`, for the reason above.
- **Construction differences:** P-W1 beats with no seam where the drive used the fake. P-W3 and P-W4 carry the extra assertions described above.
- **Not run:** any `acceptance_` method, the full E\* set, the full oracle, `land.sh` and `check_landing.py`.

## Could not verify
- **The full E\* set of 200 under any σ:** only journey 1 and the living loop were run.
- **CI/Linux times:** all figures are local.
- **Whether σ5's first living-loop DNS errors come from the same outage as the 01:02 interruption:** consistent with it, not established.
- **P-W4's state as real-world behaviour:** "COMMIT sent and read, then a no-sqlstate error with the connection open" is an apparatus construction. I have not established that libpq reaches it on its own.
- **P-W5's refusal in production:** unreachable by the door's reading; the witness builds it test-side.
- **"One commit" in P-W3:** it rests on equal staging `created_at` values (transaction `now()`). Two transactions sharing a microsecond is not excluded; I did not use xmin, because the fold rewrites staging rows (`fold.py`:466, :492 `UPDATE … SET folded = true`).
- **`check_landing.py` on my commit:** not run.
- **Whose the two missing pre-state volumes were:** see Closure.

## Closure (01:27–01:28 IST, read from `date`)
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4686` → 0 lines. **Processes:** my runners and worker-4686 processes → 0.
- **Scratch worktree:**
  - my copied test file was restored with `git checkout`; `git diff --quiet` → 0, `status --porcelain` → 0 lines, at `276fde73`;
  - `git worktree remove` → rc 0, the path is gone, and `worktree list` shows 0 matches.
- **WT:** clean (`status --porcelain` → 0 lines) at `1be34465`.
- **Volumes: not equal to the pre-state by id.**
  - The pre-state (00:47) had 8 ids. Now there are 7:
    - the same six long-standing ids (`7e6cf19d 9cd26430 892c55f8 b68ff35d d8b0b02e d79c49f5`) are present;
    - one new id, `fb360173`, is attached to `spine-intake-test-pg-4678` (door 4678's live container, "Up 33 seconds");
    - two pre-state ids, `69d7b537` and `cade9702`, are gone.
  - No 4686 container existed at the pre-state, and none exists now. Every volume present now is either in the pre-state or attached to another worker's container, so none of mine is left behind.
  - I did not record the owners of the two gone ids at the pre-state, so whose they were is not established. The churn is consistent with the doors' containers being re-created per test class.
  - I touched no other worker's container.
- **Cure worktree:** its tip still reads `276fde73`, and I never edited it.
- **Scratch evidence in `…/scratchpad/4686/`:**
  - `append.py`, `sigma.py`, `run_green.sh` and `commit_msg.txt`;
  - `class_base.log`;
  - `sigma/`: 6 diffs, 18 logs and 3 `VOID_` logs;
  - `green/`: 8 logs and `summary.txt`;
  - `partition_*.json` and `base_tree/` (the extracted base tests);
  - `volumes_before.txt`, `volumes_after.txt` and `volumes_after2.txt`.

**Branch sha (local, not pushed): `1be34465a26686865a02027b66069b2bfc4de706`.**
