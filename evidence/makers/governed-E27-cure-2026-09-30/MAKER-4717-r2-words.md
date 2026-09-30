*Saved by the orchestrator from maker 4717 (the words-only commit)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Summary
The words-only commit is made, and the seven witnesses are green on it.

- **New tip:** `e07a3e9b81acc8e178f1fb1473628ac00dc64145`, tree `4d60104b16d798b66a5542757f1a260e0d9a46e4`, on `claude/gh-e27-cure-4717`, directly on `d1af7320`. Nothing pushed, no pull request.
- **`git diff --numstat d1af7320 HEAD`:** `11	3	packages/spine/tests/test_governed_handoff_races.py`. That is one path, and it equals the commit's work manifest. The file is now 3050 lines, sha256 `2d19be188b81fd3d` (first 16 hex).
- **Door 4719's report is not committed in C.** It is uncommitted on disk in the records checkout (`?? exchange/…/governed-E27-cure-DOOR-4719/` at C's HEAD `cf592aba`), so I read the on-disk file (360 lines, sha256 `0fc193c84929ee25`): Findings 4, 5 and 9, and Advisory A1–A6.

## The three changes
**1. A1 — E27-W3's σ line (tip :2534).** The line is kept, and dated words are added after it (new :2535–2542):
```
        σ: hunk (c) placed before `eh_current_epoch` → RED; E27-W3b green.
+       Where that red lands (door 4719 A1, 2026-09-30): at the locker
+       assertion, not the stamp. The σ inverts the lock order — the
+       waiter's permit guard holds the tenant row while it waits for the
+       head row the locker holds in ROWS; the locker's attempt INSERT then
+       needs KEY SHARE on that tenant row; the locker's 250 ms lock_timeout
+       fires first (55P03). The stamp assertion is reddened only together
+       with E27-W3b, by (c)'s re-read alone moved before `eh_current_epoch`
+       (maker 4717's σ_W3r).
```

**2. A1 — the locker message (old :2547, new :2555).**
```
-        self.assertIsNone(self._refusal(locker.get('error')), 'the race was not run: the locker did not commit')
+        self.assertIsNone(self._refusal(locker.get('error')), 'the locker did not commit after the waiter was observed')
```

**3. A4 — the class docstring's dated sentence (:1642–1643).**
```
-    clock after the locks it waits behind, and that `_uncertain` takes
-    ROWS(ep) before its write."""
+    clock after the waits these witnesses construct, and that
+    `_uncertain` takes ROWS(ep) before its write."""
```

**What else changed:** nothing. `git diff --check` exited 0.

**One changed line contains an `assert` call.** It is change 2, as you directed. To show only its message string changed, I compared the syntax trees of `HEAD~1` and `HEAD`:
- with docstrings neutralized only, the trees differ (`False`), and that difference is the message string;
- with docstrings and the assert-message string constants both neutralized, the trees are identical (`True`).

So no assertion call or tested expression changed, and no apparatus or product byte changed.

## The landing paragraph, corrected
This unit cures residual E-27 in 0127's governed emergency handoff (investigator 4703's plan v2, door 4699 SAFE on the plan, PR-156; door 4719 SAFE on the build).

**The defect.** Four store guards read `clock_timestamp()` in their DECLARE, before the row locks they wait on. So a stamp, or a "not after now" check, could use a reading older than what the lock's holder committed. The organ's own `_uncertain` hit this: waiting on the card behind a named human's claim, the attempt guard wrote a false, absorbing `manual_required/clock_uncertain`.

**The cure:**
- The attempt, outbox and permit guards, and the episode guard's INSERT branch, each read the clock again after their locks.
- The outbox guard's claimed branch and the permit guard lock the campus's tenant row before that re-read and before the budget. The lock order is unchanged.
- `_uncertain` keeps its signature. Under PRE(t) it reads its attempt's immutable episode, then takes ROWS(ep) before its write, as its siblings do.

**The witnesses.** Seven new witnesses were red on the base's product bytes, each at its named assertion with no ERROR:
- W1: the false reason.
- W2: the false refusal `eh_clock_uncertain` of a lawful cancellation.
- W3 and W4: a permit and a discovery stamped 3.0 and 1.9 ms before the stamp (`attempt_prepared`) of the transaction they waited behind.
- W3b and W6: a permit and the organ's own claim stamped 10.1 and 4.6 ms before the commit of the campus write they waited behind.
- W5: the lock cycle in which `_uncertain` got 55P03.

All seven are green on the cure.

**The sabotages.** Each hunk's recorded sabotage turns exactly its own witness red, with one qualification. W3's planned sabotage (the tenant lock and re-read placed before the epoch's locks) turns W3 alone red, but through a lock-order inversion that its locker reports as 55P03, not through W3's stamp. That stamp goes red only together with W3b's, when the re-read alone is moved before the epoch.

**The organ's own race is evidence, not a test.** Ten fresh-campus trials per tree:
- the cure: 0 of 10 run, 0 not run;
- (a) reverted: 0 of 10 run, 0 not run;
- (b) reverted: 0 of 10 run, 0 not run;
- both reverted: 10 of 10 run, 0 not run.

**What (b) costs.** The uncertainty write now waits behind any other ROWS holder on the campus, and behind a claim or confirmation holding the card. A 55P03 after its 250 ms loses the `callback_error` mark, which D recovers by lookup after the 10 s lease, as for every sibling.

**What remains:**
- **The cap-edge refusal.** The false refusal at the budget's cap edge is closed by the cure, by reading. It has no witness, because that needs about 70 s of real wait.
- **The misplacements.** The five misplacements no witness would bite are absent from these bytes, and door 4719 checked each by reading.
- **The waits after each re-read.** These are fixture-only, and each gives a stale stamp. The exception is (a)'s UPDATE-branch outbox wait, which gives a stale stamp or a false refusal, fixture only.

E-32, the human claim's after-trigger stamp, is its own residual and not this unit's.

## Run
- **Command:** `env -C <WT> SPINE_TEST_WORKER=4717 python3 -B -m unittest -v <the seven ids>` on `e07a3e9b` with a clean tree.
- **Result:** all seven `ok`; `Ran 7 tests in 17.960s`; `OK`; `exit=0`.
- **Log:** `S/4717/c3_witnesses.log`, sha256 `5e71c62719953082` (first 16 hex).

## Closure
- **My container is absent:** `docker ps -a --filter name=spine-intake-test-pg-4717` printed nothing.
- **Other agents' containers were left alone:** `spine-intake-test-pg-4718` was running before my run and still is. No 4719 container existed at either check.
- **Volumes:** none new and none gone across this run, by id.
- **Nothing of mine left running:** `pgrep` exit 1; `lsof -iTCP:10218` exit 1.
- **Worktree:** clean at `e07a3e9b` (0 porcelain lines).
- **Files:** the only new file on disk is `S/4717/c3_witnesses.log`, plus two volume listings beside it. The commit message draft and the temporary copy used for the syntax-tree comparison were removed.
- **Clock:** 08:48:23 IST.
