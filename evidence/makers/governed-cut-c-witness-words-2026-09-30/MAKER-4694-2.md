*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4694's own hand-back call in its transcript, byte for byte (the harness refuses a sub-agent's report file, and the agent did not route around that). Nothing is changed. This is hand-back 2 of 2 in that transcript.*

# MAKER 4694, second commit: P-W4 says its state is constructed and names the witness of the real case (door 4690 A5)

I am MAKER 4694 (Claude Opus 5.5), acting on the coordinator's message after my first hand-back. As before: one file changed, no push, no pull request, no report file, no agents, W2 never touched, and only container `spine-intake-test-pg-4694` used.

**In short:** W3 is made as a second local commit, `0425c9f9`, on top of `a2a0b71e`. I re-read C-W9 and the watch before writing, and every clause of the sentence is true. P-W4, C-W9, suite integrity and the map check are all green.

## Tip
- **New tip:** `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`, tree `0d02499a5070649507042c486ed2c5c3cb32dbc3`, parent `a2a0b71eaad9a3c9377a89634a65502076ac8df5`.
- **Branch:** `claude/gh-witness-words-4694` in WT `~/Work/.libration-platform-worktrees/gh-witness-words-4694`. Not pushed.
- **File:** `packages/spine/tests/test_governed_handoff_races.py`, sha256 `44146c859f6a3617`, 2357 lines.

## The sentence as written
It is added to P-W4's docstring after the Surface lines, before the σ line:
> Its state — COMMIT read, then an error with no sqlstate on a connection that is open and IDLE — is the ruled case (PR-119 A5) built by the apparatus; a real lost acknowledgment reaches the client as a closed connection (door 4690 A5, by its reading of psycopg 3.3.4), which is C-W9's case (`CutCWatch`'s 'lose_ack' closes the socket) and the world path's.

## What makes each clause true (re-read at `a2a0b71e`)
1. **"COMMIT read, then an error with no sqlstate on a connection that is open and IDLE" (P-W4's apparatus, `CutCLiveAckLoss`).**
   - `CutCLiveAckLoss._exec_command` forwards the COMMIT through `super()._exec_command` (sent, result read). It then raises a Python-constructed `psycopg.OperationalError`, which has no sqlstate.
   - P-W4 asserts `(conn.fired, conn.closed) == (True, False)`: the connection is open.
   - The connection is IDLE because `_unless_idle` (`handoff.py`) closes any connection that is open and not IDLE. P-W4's green run with `closed False` therefore shows it was IDLE there.
2. **"the ruled case (PR-119 A5) built by the apparatus".** PR-119 A5 rules exactly this: the fence leaves by an exception with `body_done` True, no server sqlstate and `conn` not closed, and "a refusal `eh_attempt_immutable` proves the fence committed". The apparatus is `CutCLiveAckLoss`.
3. **"a real lost acknowledgment reaches the client as a closed connection (door 4690 A5, by its reading of psycopg 3.3.4)".**
   - Door 4690 §6: "A transport failure marks the pgconn BAD, and `closed` is `pgconn.status == BAD` … So a real lost acknowledgment arrives closed." Its A5 says the same.
   - I confirmed the installed version and the property myself: `psycopg.__version__` → `3.3.4`, and `BaseConnection.closed` returns `self.pgconn.status == BAD`.
   - The lost-acknowledgment behaviour itself is still established by reading only.
4. **"which is C-W9's case (`CutCWatch`'s 'lose_ack' closes the socket) and the world path's".**
   - `test_C_W9_a_lost_outcome_acknowledgment_calls_nothing_more` (:599) calls `self._campus(db_util.TENANT, 'ack_lost_outcome')`, and `_campus` runs `cutc_child(self, path, fake, mode)`.
   - In `cutc_child_main`, the mode `ack_lost_outcome` (:407–409) builds `cutc_watch(… at_commit=lambda seen: 'lose_ack' if any('eh_validate_entry' in s for s in seen) else None)`.
   - In `CutCWatch._exec_command`, `'lose_ack'` (:321–324) does `yield from super()._exec_command(command, result_format)`, then `self.pgconn.finish()`, then raises.
   - C-W9 asserts the child's beats as `[('world' in b) …] == [True, False]`: the first beat left by the world path.

## Runs
Run from WT's root, sequentially, worker 4694.
```
P-W4 alone        rc=0 wall=18s | Ran 1 test in 17.360s | OK
C-W9 alone        rc=0 wall=18s | Ran 1 test in 18.048s | OK
suite_integrity   rc=0 wall=35s | Ran 6 tests in 34.634s | OK
archmap --check   rc=0 wall=1s  | archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```
- The whole races module was last run at `a2a0b71e`: `Ran 47 tests in 379.306s`, OK, rc=0, wall 380 s. It was not re-run for this docstring sentence.
- **Person-data:** `pii.non_fictional_pii` over the 6 added lines → `[]`, and over them joined → `[]`.

## Commit
- **Subject:** `test: P-W4 says its state is constructed, and names the witness of the real case (door 4690 A5)`.
- **Body:** what changed and why; the first brief's E-W7 clause named as the orchestrator's error; me as maker.
- **Work manifest:** `6	0	packages/spine/tests/test_governed_handoff_races.py`, equal to the commit's numstat (`grep -Fx` rc=0).
- **Trailers:** `interpret-trailers --parse` prints Landing-Basis (founder 2026-09-30 · PR133 witness words under live continuation), Claude-Session `1aea38f1-…`, Co-Authored-By Claude Fable 5.1, and Co-Authored-By Claude Opus 5.5 (the disclosed fourth).

## The check that cannot be vacuous
- `git diff --numstat 1be34465a26686865a02027b66069b2bfc4de706 HEAD` → `32	1	packages/spine/tests/test_governed_handoff_races.py`, and nothing else.
- `grep -c "    def test_"` → 47 (base 47).

The new hunk (`git diff -U0 a2a0b71e HEAD`):
```
@@ -2283,0 +2284,6 @@ class GovernedHandoffCutCDrivenPaths(unittest.TestCase):
+        Its state — COMMIT read, then an error with no sqlstate on a
+        connection that is open and IDLE — is the ruled case (PR-119 A5)
+        built by the apparatus; a real lost acknowledgment reaches the client
+        as a closed connection (door 4690 A5, by its reading of psycopg
+        3.3.4), which is C-W9's case (`CutCWatch`'s 'lose_ack' closes the
+        socket) and the world path's.
```
Base line 2283 is P-W4's Surface line ("attempt; the organ's `failures`; the fake's instance calls and store."), so the hunk is inside P-W4's docstring. No assertion changed.

## What I did not do
- Re-run the whole races module (not required for one docstring sentence).
- Run any σ, `check_landing.py` or the full oracle.
- Push.
- Touch any other file.

## Revert
The second commit alone: `git -C ~/Work/.libration-platform-worktrees/gh-witness-words-4694 revert 0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`.

Both commits, newest first: add `revert a2a0b71eaad9a3c9377a89634a65502076ac8df5` after it. Both reverts are additive.

## Closure (02:49:02 IST, re-checked at 02:49:27 IST, from `date`)
- `docker ps -a --filter name=spine-intake-test-pg-4694 -q` → 0 lines.
- `pgrep` for my runs → rc 1 (none alive).
- WT has 0 porcelain lines at `0425c9f9`; W2 is unchanged at `1be34465`.
- **Volumes, by id, against a fresh pre-state taken before these runs:**
  - one pre-state id is gone (`441c92de…`), not mine;
  - at 02:49:02 there was one post-only id, `9fc5a333…`. I could not identify its owner: no container referenced it, and by 02:49:27 it no longer existed (`no such volume`).
  - That it was not mine rests on timing: my container was absent and all my runs had ended before that listing. Its owner is not established.
  - At 02:49:27 there were no post-only ids.
- Scratch evidence is in `…/scratchpad/4694/`: `pw4.log`, `cw9.log`, `integrity2.log`, `archmap_check2.log`, `tip2.diff`, `commit_msg2.txt`, and the volume lists.
