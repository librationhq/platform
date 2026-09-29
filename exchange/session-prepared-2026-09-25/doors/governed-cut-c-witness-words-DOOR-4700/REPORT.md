*Saved by the orchestrator from door 4700's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4700: maker 4694's unit, the words of four witnesses and the form of one assertion (doors 4678 and 4690; PR-127, PR-133)

I am DOOR 4700 (Claude Opus 5.5). My definition pins xhigh effort; the founder asked for high, and I ran as defined. I built none of this, spawned no agents and wrote no report file. I never edited the maker's worktree or W2.

**Verdict in short:**
- Every sentence the unit adds or rewords is true of the bytes.
- Under d1x, P-W1 used to go red as an ERROR. It now goes red as a FAIL at its new assertion.
- P-W1 still goes red where it did before under m1 and under my own σ.
- The new assertion weakens nothing.
- I found no blocking finding.

## Basis
- **First command.** `git -C ".../gh-witness-words-4694" rev-parse HEAD` printed `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`. `status --porcelain` printed nothing (exit 0).
- **Scratch worktree.** `S/4700/wt`, detached at `0425c9f9`, made with the brief's own `worktree add --detach` from W2. It is removed (see Closure).
- **Commits.** Parents are `HEAD^` = `a2a0b71e…` and `HEAD^^` = `1be34465…`. In the scratch tree, `handoff.py` is blob `69909c17`, and `git diff --quiet 1be34465 0425c9f9 -- packages/spine/triage db` exited 0.
- **Worker.** Worker 4700, container `spine-intake-test-pg-4700`, port 10201. `docker info` answered (29.8.1) before any run.
- **What I read:**
  - the maker's brief and both hand-backs;
  - door 4690's report whole and the §4 and Q2/A3 parts of door 4678's recheck that bear on this unit;
  - PR-119's A5, PR-125's R6, PR-127 and PR-133 (`PRESUMED_RULINGS.md`);
  - TC's rows U1, U7, S1, S3, S5a and S5b;
  - in the scratch tree, the five tests, `CutCUnsentCommit`, `CutCLiveAckLoss`, `CutCWatch`, `cutc_child_main`, C-W9, `handoff.py`'s `_unless_idle`, `_record`, `_recover`, `_intent` and `_enter`, and 0127's `eh_refuse`, `eh_episode_guard`, `eh_attempt_guard`, `eh_staging_guard`, `eh_validate_capture` and its triggers;
  - THE_HANDOFF §8 and §8.8.

  I did not re-read `TESTING_DOCTRINE.md` in this run; I applied its σ definition as my agent definition states it.
- **Line numbers.** "R:n" is line n of the races module at the tip. `handoff.py` and 0127 lines are the same at the base and the tip.

## 1. Shape
- **One path changed.** `git diff --numstat 1be34465 0425c9f9` → `32	1	packages/spine/tests/test_governed_handoff_races.py`, and nothing else (exit 0).
- **The whole `-U0` diff, five hunks:**
```
@@ -1969,0 +1970,6 @@  (E-W7)   +"Apparatus, not observation: the state `CutCUnsentCommit` constructs … (its §4, A3)."
@@ -2006,0 +2013,6 @@  (E-W7b)  + the same six lines
@@ -2145,0 +2158,2 @@  (P-W1)
+        self.assertEqual((after['origin_basis'], after['origin_at'] is not None, after['first_due_at'] is not None),
+                         ('callback_stage', True, True), after)
@@ -2213 +2227,12 @@   (P-W3)
-        σ: `_recover`'s S5a branch without its `UPDATE … SET
+        What "one commit" rests on: … (11 lines) … by timing only.
+        σ: `_recover`'s close (TC's S3 pair) without its `UPDATE … SET
@@ -2258,0 +2284,6 @@  (P-W4)   +"Its state — COMMIT read, then an error with no sqlstate … and the world path's."
```
- **Every changed line is inside one of the five named tests.** I checked this with an AST script (`S/4700/enclose.py`):
  - tip-added lines 1970–1975 are in E-W7, 2013–2018 in E-W7b, 2158–2159 in P-W1, 2227–2238 in P-W3 and 2284–2289 in P-W4;
  - base-removed line 2213 is in P-W3.
  - The docstring spans at the tip are E-W7 1954–1978, E-W7b 2000–2021, P-W3 2212–2241 and P-W4 2269–2293. So every hunk except P-W1's is docstring text, and P-W1's two lines are code after its docstring (which ends at 2135).
- **One removed line.** `grep -c '^-[^-]'` on the `-U0` diff → 1: the old σ line of P-W3.
- **47 test methods at base and tip.** `grep -c "    def test_"` gives 47 at `1be34465`, 47 at `a2a0b71e` and 47 at `0425c9f9`. A diff of the `def test_…` name lists between base and tip exited 0.
- **No forbidden construct.** Over the added lines I grepped for `skip|SkipTest|expectedFailure|DISABLE|session_replication_role|ALTER TABLE|faketime|freeze|clock|acceptance_|sleep|trigger`. The one hit is prose: "trigger `zz_eh_exact_transition`, refuses …".
- **Trailers and manifests.** For both commits, `interpret-trailers --parse` prints four lines:
  - `Landing-Basis: founder 2026-09-30 · PR133 witness words under live continuation`
  - `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
  - `Co-Authored-By: Claude Fable 5.1`
  - `Co-Authored-By: Claude Opus 5.5` (the disclosed fourth)

  The `Work manifest:` lines are `26	1	…` and `6	0	…`, equal to `git show --numstat` of each commit. 26+6 = 32 and 1+0 = 1.
- **None of the fourteen files bound by `tools/stranger_sources.json` is touched.** Its `files` key lists 14 paths. `git diff --name-only 1be34465 0425c9f9 -- tools/stranger_sources.json <the 14>` printed nothing.

## 2. P-W1 fails where it used to error
- **Method.** Each σ was one hunk (`git diff -U0 | grep -c '^@@'` → 1).
- **Blobs.** Door 4690's σ blobs reproduced exactly: d1x `8cd369ee`, m1 `a480eae2`, d3 `069eb0a4`, m3 `ff2fc74e`, each equal to the index line of its diff.
- **Restores.** After every σ I ran `git checkout -- <file>`: `diff --quiet` → 0 and porcelain → 0 lines each time.
- **Test file at the base.** For the base run I wrote the base's test file into the tree with `git show 1be34465:<file>`. Its blob is `79f7ec27`, equal to `rev-parse 1be34465:<file>`.

```
d1x, BASE test file  rc=1 wall=18s | Ran 1 test in 16.975s | FAILED (errors=1)
    ERROR at base line 2147 `datetime.fromisoformat(after['first_due_at'])),` — TypeError: fromisoformat: argument must be str
d1x, TIP test file   rc=1 wall=18s | Ran 1 test in 16.517s | FAILED (failures=1)
    FAIL at R:2158 (the new assertion) — AssertionError: Tuples differ: ('discovery_only', True, False) != ('callback_stage', True, True)
m1, tip              rc=1 wall=18s | Ran 1 test in 16.686s | FAILED (failures=1)
    FAIL at R:2157 "origin_corrected 1" — AssertionError: 0 != 1 (origin_corrected 0). This is base R:2145, the assertion named before the unit (+12 lines from the E-W7/E-W7b insertions).
e1 (mine), tip       rc=1 wall=17s | Ran 1 test in 16.554s | FAILED (failures=1)
    FAIL at R:2157 — AssertionError: 0 != 1, organ failures [{…, 'error': 'CheckViolation'}]
```

- **My σ e1.** It changes S1's UPDATE so that it writes the origin and basis but sets `first_due_at=NULL`, which is the docstring's own named failure, "no due time" (`@@ -1058,2 +1058,2 @@`, blob `4a415602`, diff kept at `S/4700/sigma_e1.diff`).
- **How P-W1 goes red under e1.** It goes red as a **FAIL at the count assertion (R:2157), not at the new one:**
  - 0127's `eh_episode_guard` refuses the write at statement time (0127:842–848, `NEW.first_due_at IS DISTINCT FROM NEW.origin_at+interval '60 seconds'` → `eh_episode_immutable`; the table CHECK at 0127:177 also forbids it);
  - `out["origin_corrected"] += 1` (handoff.py:1060) comes after the UPDATE, so nothing is counted.
- **Does the new presence assertion weaken anything? No.** It compares three things: `origin_basis == 'callback_stage'`, `origin_at` present, and `first_due_at` present. It is inserted before the old parse-and-compare assertion (R:2160–2162), which is byte-unchanged.
  - When the new assertion passes, execution reaches the old assertion exactly as before, so every state the old assertion caught is still caught.
  - When the new assertion fails, the test is red earlier.
  - The only changes are in where and how a state goes red:
    - a null `origin_at` or `first_due_at` was an ERROR at the parse and is now a FAIL at R:2158;
    - a wrong basis with both timestamps present was a FAIL at R:2160 and is now a FAIL at R:2158.
  - No state that went red before now passes.

## 3. Every sentence, against the bytes
**E-W7 and E-W7b (the same sentence, R:1970–1975 and R:2013–2018):**
- *"the state `CutCUnsentCommit` constructs (a COMMIT never sent, a no-sqlstate error raised in its place, the connection open and INTRANS)"* — **TRUE**.
  - R:1608–1610 raises instead of forwarding the COMMIT.
  - `psycopg.OperationalError('x').sqlstate` → `None` (run under psycopg 3.3.4).
  - INTRANS follows from BEGIN sent and COMMIT not sent, and is the class's own claim (R:1598).
  - E-W7 and E-W7b assert `(fired, closed) == (True, True)` (R:1988, R:2031). `_unless_idle` closes only a connection that is not IDLE (handoff.py:973–974).
- *"is the input PR-125's R6 rules for this branch"* — **TRUE**.
  - R6: "the U8 and Decision-A5 branches establish that the connection is IDLE … a connection that is neither closed nor IDLE is closed and leaves by the world path."
  - Both branches are entered only with `body_done` True and no sqlstate (handoff.py:1211, :1295), and call `_unless_idle` (:1218, :1297).
  - "This branch" resolves to A5 for E-W7 (R:1954) and to U8 for E-W7b (R:2000).
- *"not a state this campaign has observed a real driver produce"* — **TRUE on the record**:
  - door 4678's could-not-verify says "established by reading only, not by any run";
  - a `git grep -i "INTRANS\|withheld COMMIT\|unsent COMMIT"` of the tracked tree, walled paths excluded, found no record of such an observation (its hits concern callers' own open transactions).
- *"its reachability with real psycopg 3.3.4 is not established, and door 4678, by its reading, finds it practically unreachable (its §4, A3)"* — **TRUE, and it is the honest reading, neither stronger nor weaker.**
  - §4 says "Not established; by my reading, practically not". It names the one route it sees: `PQsendQuery` refusing on out-of-memory.
  - Its answer to question 2 says "practically unreachable".
  - Its A3 says "not reachable", pointing to "(item 4)".
  - (See A4.)

**P-W3's paragraph (R:2227–2237) and its reworded σ line (R:2238):**
- *"What 'one commit' rests on: the store's deferred check. Migration 0127's `eh_validate_capture`, run at COMMIT by the deferred constraint trigger `zz_eh_exact_transition`, refuses `eh_recovery_consistency` whenever `recovery_pending` disagrees with the existence of a reconcile row"* — **TRUE**.
  - 0127:1913–1914 (and :1923–1934 on the attempts, outbox and permits tables): `CREATE CONSTRAINT TRIGGER zz_eh_exact_transition … DEFERRABLE INITIALLY DEFERRED … EXECUTE FUNCTION spine.eh_validate_capture()`.
  - 0127:1730–1732: `IF e.recovery_pending IS DISTINCT FROM EXISTS(… oo.state='reconcile') THEN PERFORM spine.eh_refuse('eh_recovery_consistency')`.
  - 0127:253–254: `eh_refuse` raises SQLSTATE 23514 (CheckViolation) with `CONSTRAINT=n`.
  - No later migration redefines these; 0127 is the last migration and the only file that names them.
- *"so with this episode's one attempt the observed outcome and the close of its recovery cannot commit apart"* — **TRUE, in both orders:**
  - **Observation alone.** `eh_attempt_guard`'s receipt branch (0127:1138–1151) marks the attempt observed and the outbox `observed` without clearing P, and 0127:1751 forbids an observed attempt whose outbox is not observed or cancelled. So an observation committed alone leaves P true with no reconcile row, and it is refused at COMMIT.
  - **Close alone, first.** It is refused at statement time by `eh_episode_guard`'s recovery-pending branch (0127:866–870, a claimed or reconcile row still exists). It would also fail the deferred check.
  - P-W3 asserts exactly one attempt (R:2253, R:2260).
- *"So no sabotage of the organ alone can redden the timestamp assertion; a split goes red earlier (door 4690's d3 … the first COMMIT was refused and the witness went red at the first assertion after the lease; its A3)"* — **TRUE** (scope in A2). Runs:
```
d3 (door 4690's), tip  rc=1 wall=29s | Ran 1 test in 28.293s | FAILED (failures=1)
    FAIL at R:2259 (the first assertion after the lease, R:2257–2258) — Tuples differ: ([(0,'prepared',None,'callback_error',None,'reconcile',1,1)], True) != (…'observed','accepted'…, False); failures [CheckViolation]
e3 (mine), tip         rc=1 wall=28s | Ran 1 test in 27.393s | FAILED (failures=1)
    FAIL at R:2259, the same tuple; failures [CheckViolation]
```
  - **Why the refusal was at the first COMMIT under d3.** The attempt stayed `prepared`/`reconcile` although the raw `COMMIT` was executed after `_observe`, so the observation's COMMIT did not land.
  - **My σ e3** is d3's split reversed and aimed at the timestamp assertion alone:
    - the close is written and committed first, in its own transaction, then a fresh transaction with `_pre`/`_rows` observes;
    - `@@ -1094,0 +1095,2 @@`, blob `a7682230`, diff at `S/4700/sigma_e3.diff`.

    It could not reach R:2263 or R:2264. So I could not redden the timestamp assertion alone.
  - **By reading, nothing can while the guard stands.** Progress facts are immutable: `eh_staging_guard` (0127:1669–1672) refuses any UPDATE of a `redirect.handoff_progress` row other than `folded`. And `created_at` is the transaction's `now()` (0096).
- *"The equal `created_at` values corroborate one transaction by timing only."* — **TRUE.** 0096 says `created_at` defaults to `now()`, the transaction start. Equal values are necessary for one transaction, and sufficient only by timing.
- *"σ: `_recover`'s close (TC's S3 pair) without its `UPDATE … SET recovery_pending=false` → RED at the first assertion after the lease"* — **TRUE: it is S3, not S5a.**
  - TC S3 (TC:54) is "r+1 outcome_observed … r+2 recovery_completed … clears recovery_pending … All writes/proofs commit or roll back together".
  - U7 (TC:31) is "a second recovery_completed follows in the same transaction".
  - S5a (TC:58) needs a receipt "already immutable" and requires "No second outcome_observed", but P-W3's closing facts are `['outcome_observed','recovery_completed']` (R:2263).
  - `_recover` reads only rows in `('claimed','reconcile')` (handoff.py:1078), so S5a's source state cannot reach it.
  - I also ran door 4690's m3 once to decide this reworded line: `m3, tip rc=1 wall=28s | Ran 1 test in 27.553s | FAILED (failures=1)`, FAIL at R:2259.

**P-W4 (R:2284–2289):**
- *"Its state — COMMIT read, then an error with no sqlstate on a connection that is open and IDLE —"* — **TRUE**.
  - R:2078–2079 does `yield from super()._exec_command(...)` and then raises a constructed `OperationalError` (sqlstate `None`, measured).
  - It is open: R:2309 asserts `closed` False, and P-W4 is green (§4).
  - It is IDLE because `_unless_idle` would have closed a connection that was not IDLE (handoff.py:973).
- *"is the ruled case (PR-119 A5) built by the apparatus"* — **TRUE.** PR-119 A5: "exception with `body_done` True, no server `sqlstate` and `conn` not closed … a refusal `eh_attempt_immutable` proves the fence committed".
- *"a real lost acknowledgment reaches the client as a closed connection (door 4690 A5, by its reading of psycopg 3.3.4)"* — **TRUE as attributed.**
  - Door 4690's A5 and §6 say it.
  - In 3.3.4, `BaseConnection.closed` is `return self.pgconn.status == BAD` (source printed by `inspect`).
  - The behaviour itself rests on reading.
- *"which is C-W9's case (`CutCWatch`'s 'lose_ack' closes the socket) and the world path's"* — **TRUE.**
  - C-W9 runs mode `ack_lost_outcome` (R:614).
  - That mode is `at_commit … 'lose_ack' if any('eh_validate_entry' in s …)` (R:407–409).
  - `'lose_ack'` forwards the COMMIT and reads it, then `self.pgconn.finish()`, then raises (R:321–324).
  - C-W9 asserts the first child beat left by the world path (`[('world' in b) …] == [True, False]`, R:618). A closed connection re-raises there (handoff.py:1298–1299).
  - C-W9 is green in my races run.

**No sentence is false, and none is left not established.**

## 4. GREEN at the tip, re-run by me
All runs were sequential on one container, from the scratch root, as `SPINE_TEST_WORKER=4700 python3 -B -m unittest -v packages.spine.tests.<m>`.
```
five changed tests   rc=0 wall=56s  | Ran 5 tests in 55.282s  | OK   (5 ok)
races (whole)        rc=0 wall=381s | Ran 47 tests in 380.606s | OK   (47 ok lines; 0 lines matching ^(FAIL|ERROR):)
suite_integrity      rc=0 wall=34s  | Ran 6 tests in 33.558s   | OK
archmap              rc=0 wall=5s   | Ran 13 tests in 5.009s   | OK
archmap --check      rc=0 wall=1s   | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```
- In the races log, one `ok` sits on its own line (log line 70), after E-W7b's logged warning.
- Nothing flaked and nothing was re-run. There was no network failure.

## 5. Runtime and shard
- **Races module at the tip:** 380.606 s on my machine state (other workers' containers were running).
  - The maker measured 379.306 s at `a2a0b71e`.
  - Door 4690 measured 444.822 s at `1be34465`.
  - I did not re-measure the base.
- **Partition unchanged.** I imported `statespec_shards.py` read-only (`S/4700/shards.py`) and ran `partition(discover(), 6)`, once at the tip and once at the base via `git archive 1be34465 packages/spine/tests` with `SPINE_TESTS_ROOT`. Both gave 153 modules, sizes `[26, 26, 26, 25, 25, 25]`, races in shard 1, and "shards equal: True".
- **It is unchanged by construction too.** The partition depends only on module names and the file sizes of the HEAVY modules (statespec_shards.py:268–282), and the unit adds no module.

## BLOCKING
**None.**

## Advisory
- **A1. PR-133 (3) is met in its aim, not in its every word.**
  - For P-W1, the ruling says "compares without parsing". The unit keeps the parse and puts a presence check in front of it, which is the brief's own form. The ruling's stated aim, "its named failure is a FAIL", is met (d1x at R:2158).
  - The ruling's other clause for P-W3 is not done: "reads the commit through the module's own watch if that can be done without editing product code". The maker's brief narrowed W2 to the docstring, and the maker disclosed it.
  - So R:2264 stays a corroboration that no organ σ can redden alone; the docstring now says so truthfully.
  - Whether the watch-read is still owed, or is dropped, is the orchestrator's decision.
- **A2. "No sabotage of the organ alone" is true while the store's guard is in force. Its scope, stated for the next reader:**
  - The class runs `beat` on the owner DSN (its docstring; `cutc_beat` passes `case.conn`). Organ code that issued DDL disabling `zz_eh_exact_transition` could split the pair and redden R:2264 alone. That is a trigger disablement: it is walled, I did not run it, and it is a sabotage of the store, not of the organ alone.
  - The reversed split (my e3) is refused first by the immediate recovery-pending branch (0127:866–870), which the paragraph does not name. The deferred check it does name would refuse the same state at COMMIT, so the sentence stays true.
- **A3. The new presence check is reached only by the "counted but not written" class.** That class is d1x, or R7's COMMIT refused after the statement ran.
  - The literal named failure written directly (my e1, a null due) is refused by the store at statement time: `eh_episode_guard` at 0127:842–848, and the CHECK at 0127:177.
  - Under e1 the witness reddens at the count assertion (R:2157). This is informational: the store double-enforces S1.
- **A4. E-W7/E-W7b cite "(its §4, A3)" for "practically unreachable".**
  - A3's own words are "not reachable". The sentence follows §4 and the answer to question 2, which carry "practically" and name the one route (`PQsendQuery` on out-of-memory).
  - That is the faithful reading. It is noted so that no later hand "corrects" it toward A3's stronger literal.
- **A5. C-W9 is itself a construction of the closed state.**
  - It reads the COMMIT result and then calls `finish()`, whereas a real loss reads no result.
  - The two are the same to the client only by door 4690's reading. P-W4's parenthetical says what `lose_ack` does, so nothing is overstated.

## Could not verify
- **The constraint names behind the three CheckViolations** (d3, e3, e1): by reading only, since the organ records only the type. By reading they are `eh_recovery_consistency` for d3 and e3, and `eh_episode_immutable` or the 0127:177 CHECK for e1.
- **Whether real psycopg or libpq ever reaches E-W7's or P-W4's state:** reading only.
- **"Not observed" across the whole campaign:** bounded by door 4678's record and my grep of the tracked tree at the tip.
- **`pgconn.finish()` → `closed` True:** psycopg's pq implementation here is binary, so I could not print its source. This rests on libpq's `PQfinish` semantics, on `closed == (status == BAD)`, and on C-W9 being green with its world beat asserted.
- **Not run:**
  - any trigger-disabling σ (walled);
  - the E\* set under any σ, the full oracle, `check_landing.py` and any `acceptance_` method;
  - the base races module time;
  - CI or Linux times.

## Closure (03:16:44 IST, from `date`)
- **Container and processes.** `docker ps -a --filter name=spine-intake-test-pg-4700 -q` → 0 lines. `pgrep` for my runs → rc 1.
- **Scratch worktree.** Clean at `0425c9f9` before removal (porcelain 0, `diff --quiet` 0). `worktree remove` → rc 0, the path is gone, and `worktree list` shows 0 matches.
- **Other worktrees.** The maker's WT is at `0425c9f9` with 0 porcelain lines. W2 is at `1be34465` with 0 porcelain lines.
- **Volumes, by id,** against the 7-id pre-state taken at 02:53:55:
  - one pre-state id is gone (`1e5e6c41…`). It is not mine: I had no container at pre-state.
  - one post-only id, `77673b34…`, belongs to `spine-intake-test-pg-4695`, another worker's container (Up, created 03:16:34 IST, after my last run). I did not touch it.
  - no volume of mine remains.
- **Scratch evidence** is under `S/4700/` (`logs/`, `run.sh`, `sigma_e1.*`, `sigma_e3.*`, `enclose.py`, `shards.py`, the partition JSONs, `base_tree/`, the volume lists).

SAFE
