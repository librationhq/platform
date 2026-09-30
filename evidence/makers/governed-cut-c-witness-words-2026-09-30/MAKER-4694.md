*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4694's own hand-back call in its transcript, byte for byte (the harness refuses a sub-agent's report file, and the agent did not route around that). Nothing is changed. This is hand-back 1 of 2 in that transcript.*

# MAKER 4694: witness words for the governed handoff (doors 4678 and 4690; PR-127, PR-133)

I am MAKER 4694 (Claude Opus 5.5). My definition pins xhigh effort. The founder asked for high; I ran as defined. I spawned no agents. I did not push, open a pull request or land, and I wrote no report file.

**In short:** I made W1, W2 and W4 in one local commit, `a2a0b71e`. **I stopped on W3.** One clause of the sentence the brief gave for P-W4 is not true, and the true sentence is under "Stopped on" below. W1 is proved: under d1x, P-W1 now goes red as a FAIL at the new assertion, where before it went red as an ERROR.

## Basis
- **W2** at the start: `git -C "<W2>" merge-base --is-ancestor 1be34465… HEAD` exited 0, and W2 HEAD was `1be34465a26686865a02027b66069b2bfc4de706` (the same sha at closure). I never edited W2 and never ran anything from it.
- **WT:** `~/Work/.libration-platform-worktrees/gh-witness-words-4694`, branch `claude/gh-witness-words-4694`, created with the brief's own `worktree add` command.
- **Tip:** `a2a0b71eaad9a3c9377a89634a65502076ac8df5`, tree `84f99864a103afd6771c806abda9e8a1b0ab5b08`, parent `1be34465`. Not pushed.
- **Anchors re-grepped at the base.** All match the brief: E-W7 :1953, E-W7b :1993, P-W1 :2103, P-W3 :2197, P-W4 :2243, `CutCUnsentCommit` :1594, `CutCLiveAckLoss` :2049.
- **Read:**
  - door 4690's report whole;
  - door 4678's recheck: §1, §4, §9, the three questions, A3;
  - PR-119, PR-125's R6, PR-127, PR-133;
  - `TESTING_DOCTRINE.md` whole;
  - THE_HANDOFF §8 and §8.8;
  - `handoff.py` `_unless_idle`, `_record`, `_recover`, `_intent`, `_enter` (read only);
  - 0127's `eh_validate_capture`, the recovery-pending branch and the receipt branch;
  - 0096's `created_at` comment.

## File changed (one)
`packages/spine/tests/test_governed_handoff_races.py`: +26 / −1.
- sha256 at the tip `fe87e0a261d13c70`, 2351 lines.
- At the base `c88026d277a6e07d`, 2326 lines.

## What I made
**W1 — P-W1 fails where it used to error (door 4690 A1).** The hunk, added before the unchanged parse-and-compare assertion:
```
+        self.assertEqual((after['origin_basis'], after['origin_at'] is not None, after['first_due_at'] is not None),
+                         ('callback_stage', True, True), after)
```
Every earlier comparison is kept. The only thing added is the presence check (with `origin_basis`, as the brief asked).

**W2 — P-W3's docstring (door 4690 A3, A4).** The σ line now says "`_recover`'s close (TC's S3 pair)" instead of "S5a branch". Added text: *What "one commit" rests on: the store's deferred check. Migration 0127's `eh_validate_capture`, run at COMMIT by the deferred constraint trigger `zz_eh_exact_transition`, refuses `eh_recovery_consistency` whenever `recovery_pending` disagrees with the existence of a reconcile row, so with this episode's one attempt the observed outcome and the close of its recovery cannot commit apart. So no sabotage of the organ alone can redden the timestamp assertion; a split goes red earlier (door 4690's d3 split the pair into two commits: the first COMMIT was refused and the witness went red at the first assertion after the lease; its A3). The equal `created_at` values corroborate one transaction by timing only.*

What makes it true:
- `eh_validate_capture` refuses `eh_recovery_consistency` when `e.recovery_pending IS DISTINCT FROM EXISTS(… oo.state='reconcile')`.
- `zz_eh_exact_transition` is `DEFERRABLE INITIALLY DEFERRED … EXECUTE FUNCTION spine.eh_validate_capture()` on the four handoff tables.
- The same function refuses `a.status='observed' AND o.state NOT IN ('observed','cancelled')`, so an observed attempt has left reconcile.
- The receipt branch sets `new_state:='observed'` and stages `outcome_observed` without clearing P.
- The P true→false branch stages `recovery_completed`, and refuses `eh_recovery_consistency` while a claimed or reconcile row exists.
- P-W3 asserts exactly one attempt.
- 0096: `created_at` defaults to `now()`, the transaction's timestamp.
- The run evidence is door 4690's d3; I did not re-run d3.

**W4 — E-W7's and E-W7b's docstrings (PR-127; door 4678 A3).** The same sentence was added to each, after its Surface line: *Apparatus, not observation: the state `CutCUnsentCommit` constructs (a COMMIT never sent, a no-sqlstate error raised in its place, the connection open and INTRANS) is the input PR-125's R6 rules for this branch, not a state this campaign has observed a real driver produce; its reachability with real psycopg 3.3.4 is not established, and door 4678, by its reading, finds it practically unreachable (its §4, A3).*

What makes it true:
- `CutCUnsentCommit._exec_command` raises `OperationalError` instead of forwarding COMMIT, and its own docstring says "(libpq INTRANS)".
- R6: "a connection that is neither closed nor IDLE is closed and leaves by the world path".
- Door 4678 §4: "Not established; by my reading, practically not." Its A3 says "By my reading this is not reachable".

## Stopped on: W3 (P-W4), not made
The brief's clause "a real lost acknowledgment reaches the client as a closed connection, **which is E-W7's** and the world path's case" is not true:
- E-W7's state is a COMMIT that was never sent, on an open INTRANS connection, and the server rolls the fence back. E-W7's own docstring says "no `uncertainty_cause` written (the server rolled the fence back…)".
- It is not a lost acknowledgment, and its input is not a closed connection. It reaches the world path only after `_unless_idle` closes it.
- The committed-then-closed case is **C-W9's** (`test_C_W9_a_lost_outcome_acknowledgment_calls_nothing_more`). Its child mode is `ack_lost_outcome`, which is `CutCWatch`'s `'lose_ack'`: the COMMIT is sent and its result read, then `self.pgconn.finish()`.

The true sentence, ready to apply to P-W4's docstring if the orchestrator wants it: *Its state — COMMIT read, then an error with no sqlstate on a connection that is open and IDLE — is the ruled case (PR-119 A5) built by the apparatus; a real lost acknowledgment reaches the client as a closed connection (door 4690 A5, by its reading of psycopg 3.3.4), which is C-W9's case (`CutCWatch`'s 'lose_ack' closes the socket) and the world path's.*

## The two sabotage runs, and one extra red-first run
I ran these on my own detached scratch worktree, `S/4694/wt`. Each σ was applied with `git apply --unidiff-zero` from door 4690's own diff, and `-U0` showed one hunk each time. The d1x result blob was `8cd369ee` and the m1 result blob `a480eae2`, both as the door had them.
```
d1x @ base 1be34465 (red first, not required by the brief) rc=1 wall=17s | Ran 1 test in 16.596s | FAILED (errors=1) | ERROR at line 2147: TypeError: fromisoformat: argument must be str
d1x @ tip  a2a0b71e rc=1 wall=17s | Ran 1 test in 16.665s | FAILED (failures=1) | line 2158 (the new assertion): AssertionError: Tuples differ: ('discovery_only', True, False) != ('callback_stage', True, True)
m1  @ tip  a2a0b71e rc=1 wall=18s | Ran 1 test in 16.858s | FAILED (failures=1) | line 2157 (the "origin_corrected 1" assertion named before): AssertionError: 0 != 1 : ({}, {… 'origin_corrected': 0 …})
```
After restoring: `git diff --quiet` rc=0, 0 porcelain lines, `worktree remove --force` rc=0, the path is gone, and `worktree list` shows 0 matches.

## The module runs
Run sequentially from WT's root on worker 4694.
```
races (whole)     rc=0 wall=380s | Ran 47 tests in 379.306s | OK   (0 FAIL/ERROR lines; 47 ok, one on its own line after E-W7b's logged warning)
suite_integrity   rc=0 wall=34s  | Ran 6 tests in 33.689s | OK
archmap           rc=0 wall=5s   | Ran 13 tests in 4.913s | OK
archmap --check   rc=0 wall=1s   | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```
- **No flake:** each module ran once and was green.
- **No network failure,** and nothing was re-run.
- **Person-data:** `pii.non_fictional_pii` over the 26 added lines → `[]`, and over them joined → `[]`.

## The check that cannot be vacuous
- `git diff --numstat 1be34465… HEAD` names one path: `26	1	packages/spine/tests/test_governed_handoff_races.py`.
- Test count: `grep -c "    def test_"` gives 47 at the base and 47 at the tip.
- Every hunk is inside a named docstring or P-W1's assertion block. At the base, lines 1969, 2006 and 2213 are docstring lines, and 2145 is P-W1's count assertion.

The whole diff:
```
@@ -1969,0 +1970,6 @@ (E-W7 docstring)   +6 lines: the W4 sentence
@@ -2006,0 +2013,6 @@ (E-W7b docstring)  +6 lines: the same sentence
@@ -2145,0 +2158,2 @@ (P-W1)             +2 lines: the W1 hunk above
@@ -2213 +2227,12 @@ (P-W3 docstring)    -1 "σ: `_recover`'s S5a branch without its `UPDATE … SET"
                                          +11 lines: the W2 paragraph
                                          +1 "σ: `_recover`'s close (TC's S3 pair) without its `UPDATE … SET"
```
The added text is exactly the sentences quoted under W1, W2 and W4.

**Commit:** the brief's subject line.
- The body names PR-133, PR-127 and PR-125 R6, each change, the stop on W3, and me.
- The `Work manifest:` line matches the commit's numstat byte for byte (`grep -Fx` rc=0).
- `interpret-trailers --parse` prints four lines: Landing-Basis (founder 2026-09-30 · PR133 witness words under live continuation), Claude-Session, Co-Authored-By Fable 5.1, and Co-Authored-By Opus 5.5 (the disclosed fourth).

## What I did not do
- **W3:** stopped, for the reason above.
- **PR-133 (3)'s other option,** reading the commit through `CutCWatch`, is not done: the brief narrowed W2 to the docstring only.
- **Not run:** d3 or any other σ, the E\* set under d1x, the full oracle, `check_landing.py`, any `acceptance_` method.
- **Not touched:** P-W1's docstring (not asked), any product file, and any sealed or PR-132-bound file.

## What I could not verify
- **"No sabotage of the organ alone can redden the timestamp assertion"** rests on my reading of 0127 plus door 4690's d3 run. It is not an exhaustive σ search.
- **The constraint name behind d3's refusal** is `eh_recovery_consistency` by reading only. The door recorded only the type.
- **Whether real psycopg ever reaches E-W7's or P-W4's state:** by the doors' reading, not by any run.
- **The S3/S5a label** rests on door 4690's reading of TC and plan v2. I did not open TC.

## Revert
`git -C ~/Work/.libration-platform-worktrees/gh-witness-words-4694 revert a2a0b71eaad9a3c9377a89634a65502076ac8df5`. It is additive; nothing was pushed.

## Closure (2026-09-30 02:44:21 IST, from `date`)
- `docker ps -a --filter name=spine-intake-test-pg-4694 -q` → 0 lines.
- `pgrep` for my runs → rc 1 (none alive).
- WT has 0 porcelain lines at `a2a0b71e`; the scratch worktree is removed; W2 is unchanged at `1be34465`.
- **Volumes, by id:**
  - four pre-state ids are gone (`600b7d8e…`, `68cf3f9e…`, `ca34392a…`, `f57996f6…`), not mine;
  - one new id, `2500d5a3…`, belongs to `spine-intake-test-pg-4691`, another worker's container (Up, created 02:44:15 IST), which I did not touch;
  - no volume of mine remains.
- Scratch evidence is in `…/scratchpad/4694/`: `races.log`, `integrity.log`, `archmap.log`, `d1x_base.log`, `d1x_tip.log`, `m1_tip.log`, `tip.diff`, `commit_msg.txt`, and the volume lists.
