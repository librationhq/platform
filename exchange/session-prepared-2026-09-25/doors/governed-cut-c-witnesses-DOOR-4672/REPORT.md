*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

# DOOR 4672: independent review of maker 4663's unit C-W (Cut C witnesses, PR-117)

*Door 4672, Claude Opus 5.5. My definition pins xhigh effort and the founder asked for high; I ran as defined. Written 2026-09-29.*

**The report file was not written.** My harness tells sub-agents not to write report `.md` files and to return findings as the final message. I treat that as the harness refusing the write, which is the brief's case "if the harness refuses that write". So this message is the whole report, and I did not route around the refusal with a shell write.

My scratch is under `…/scratchpad/4672/`:
- `module-handoff.log` and `.time`, `module-races.log` and `.time`, `integrity.log`;
- `extract_class.py` plus the four class extracts;
- `new_H.py` and `new_R.py` (the added lines only).

Nothing was written in any worktree. `git -C <WT> status --porcelain | wc -l` printed `0` before and after every run, and HEAD is unchanged.

WT = `~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-4663`. H = `packages/spine/tests/test_governed_handoff.py`. R = `packages/spine/tests/test_governed_handoff_races.py`. Line numbers are at tip `3d821f52`.

## Basis
- `git -C <WT> rev-parse HEAD` printed `3d821f5254df2c6c38a6552b59c11e370010a165`.
- `git -C <WT> status --porcelain` printed nothing (exit 0).
- `git -C <WT> log --format='%H %P' d5ddb3f4..HEAD` shows ten linear commits whose first parent is `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`.
- File states agree with the maker's report:
  - `git show HEAD:<f> | wc -l` gives H 3696 and R 1566.
  - sha256 prefixes are `5f4ee1164f9ee3d7` and `823f3450257081fc`.
  - Commit trees match, for example `3d821f52` has tree `9c99a788…`.

## 1. The maker's disclosures, re-derived

**Drops.** C-W5, 12, 25 and 26 are dropped, with the plan's reasons unchanged (plan v2:716–718). `grep -n -E 'C-W(5|12|25|26)\b' new_H.py new_R.py` printed nothing.

**Moved to `acceptance_`.** Only the plan's two methods are there: `acceptance_C_W15c_…` at H:3600 and `acceptance_C_W22_…` at R:1365. An AST count gives acceptance methods H 1 → 2 and R 0 → 1 from base to HEAD. Nothing else was moved; the maker's reason is that the projection stays under ~1500 s (see item 8).

**Door 4659's A1 (C-W10's pause).** Resolved as the door recommended; the construction does what the door asked. Item 7 has the full sequence.
- The loser still pauses before its first `INSERT INTO spine.emergency_handoffs` (R:773–776).
- It is now released when the test thread observes the winner's committed episode, polled every 50 ms (R:781–785).
- It is never released on the winner's whole beat.
- Backstop: `release.wait(60)`.

**Door 4659's A2 (C-W11's σ).** Resolved as the door recommended.
- The σ is now "trust the nomination, skip the re-read under ROWS(ep)" (R:803–807).
- Both workers are asserted `(failures, held) == ([], {'drift': 0, 'cap': 0})` (R:831–833).
- The pause moved to before the loser's first top-level BEGIN, where it holds no lock (R:816–820).

**Door 4659's A8 (C-W23(e) has no σ).** Resolved. C-W23(e) is folded into C-W2 (H:3250–3254, 3265–3268, 3275–3277). It is disclosed as "with NO σ of its own" in C-W2's docstring (H:3222–3227) and in the Confirmation class docstring (R:1423–1424).

**Door 4659's A10 (C-W18's lock holder).** Resolved as the door asked.
- The release is named: `threading.Timer(1.5, holder.close).start()  # door 4659 A10: the named release` (R:400), and the docstring says so (R:681–683).
- A timing nit is advisory A4.

**C-W22, C-W23a and C-W23c docstrings.** They say exactly what the brief asked:
- C-W22 (R:1384–1385): "First assertion on B: "10 receipts" (0) — setup-shaped: on B the schedule needs the performer, so this RED is not the witness's own".
- C-W23a (R:1447–1450): "its RED is owed once the performer exists … On B it is RED only because the performer is absent".
- C-W23c (R:1532, 1541–1543): "GREEN on B by construction"; "σ (incumbent `release.py`, measured in a scratch copy)"; "no RED on B (disclosed)".
  - The docstring says "scratch copy" and the maker's report says `git archive`.
  - I read the maker's `…/4663/sigma-c.diff` and `run-sigma-c.log`: "FAILED (failures=1)" at the `before` tuple assertion. I did not re-run it.

**C-W14 and C-W29 waits.**
- C-W14's 12-s sleep is inside the child's slow `accept` (R:393). It is apparatus bounded by the parent's `proc.communicate(timeout=60)`, followed by `self.fail('bound reached…')` (R:660–662).
- C-W29's damper wait is not a bare sleep. `_admits_again` polls `window_counts(…)[0] >= ADMISSION['unverified_per_window']` (the damper's own count; `ADMISSION` is 20 at `intake/damper.py:84–85`) under a 90-s deadline ending in `self.fail('bound reached: the intake damper did not admit a 21st report within 90 s')` (H:3640–3646).

## 2. Shape

- `git -C <WT> diff --numstat d5ddb3f4 HEAD` printed `689 0 …/test_governed_handoff.py` and `1314 0 …/test_governed_handoff_races.py` (exit 0).
- `git diff -U0 d5ddb3f4 HEAD | grep '^@@'` printed `@@ -3007,0 +3008,689 @@` and `@@ -252,0 +253,1314 @@`.
- `git show d5ddb3f4:<f> | wc -l` printed `3007` and `252`, so both hunks are pure appends after the last line.
- `git diff d5ddb3f4 HEAD -- <f> | grep -c '^-[^-]'` printed `0` for both files.
- `GovernedHandoffCutBWalking` (95 lines) and `GovernedFakeReceiptTest` (227 lines) are byte-identical: extracted by AST at base and HEAD, `cmp Walking exit=0` and `cmp FakeReceipt exit=0`.
- Byte-identity with `git diff --quiet d5ddb3f4 HEAD -- …`:
  - `db/ packages/spine/triage packages/spine/worker.py packages/spine/paging.py packages/spine/tests/test_living_loop.py`: `exit=0`.
  - The sealed set from `tools/session.py` SEALED (lines 108–121), plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md` and `CLAUDE.md`, in one command: `exit=0`.
  - `console_api.py`, `release.py`, `handoff.py` and `handoff_fake.py`: `exit=0`.
  - `git diff --name-only` names only the two test files.
- `env -C <WT> python3 -B tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", `exit=0`.

## 3. RED discipline, re-run with worker 4672

**H module.** `env -C <WT> SPINE_TEST_WORKER=4672 python3 -B -m unittest --durations 0 -v packages.spine.tests.test_governed_handoff` printed "Ran 84 tests in 481.796s" and "FAILED (failures=15)". Wall time was 483 s (epoch 1790686174 → 1790686657).
- `grep -c -E '(\.\.\. ok|^ok)$'` counts 74 ok. Base has 75 test methods (AST count), so every pre-existing test passes except the Walking RED.
- The Walking RED is at H:769: "AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt".
- There are 0 ERROR lines.

**R module.** The same command for `…test_governed_handoff_races` printed "Ran 32 tests in 113.343s" and "FAILED (failures=20)". Wall time was 114 s (1790686701 → 1790686815).
- There are 12 ok: the 11 `GovernedFakeReceiptTest` tests (11 at base) and C-W23c.
- `grep -c '^ERROR'` printed `0`.
- The only `Traceback` lines are the 20 unittest FAIL tracebacks.
- The children's stderr, embedded in the messages, holds only the StarletteDeprecationWarning. So every child ran its B beat without an exception.

**Result.** Every new witness FAILs at the first assertion its docstring names (table in item 4). None ERRORs. The only new witness that is `ok` on B is C-W23c, which is labelled and disclosed.

## 4. The set against the plan, one line per witness

Format: witness (class): failure modes · σ → surface · FAIL line and message in my run.

**H — `GovernedHandoffCutCDiscoveryAndLadder`**
- **C-W2**: bounded ladder, family 1 pair; C-W23(e) folded, no σ · skip the advance branch → STATE · H:3238 `AssertionError: 0 != 1 : {…}`
- **C-W3**: F1, family 11, shadow, engaged, restart · seam-gate the organ → STATE · H:3303 `Lists differ: [] != [('37e4df42-…',)]`
- **C-W4**: fold boundary, family 4 (a no-σ assertion disclosed) · performer calls `fold_staging` → STATE · H:3345 `None != 'waiting_proof'`
- **C-W24**: R15 · skip the advance after a refusal → STATE · H:3375 `Lists differ: [] != [('observed', 'refused')]`

**H — `GovernedHandoffCutCOrganBoundaries`**
- **C-W13**: R18, A5, A6 · drop `_connection` (i–iii) or the `isolation_level` check (iv) → ERRORS · H:3452 in all six subtests:
  - `None != 'HandoffRefused: This act requires an idle autocommit connection.'` for intrans and autocommit_off;
  - `None != 'HandoffRefused: This act requires READ COMMITTED.'` for the other four.
- **C-W28**: §1 seam recognition · `isinstance` or `.wire` → STATE · H:3489 `{'armed': 0, 'dispatched': [], 'refused': [], 'released': []} != {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}`
- **C-W30**: family 6, injected `now` · use `now` for due → STATE (and FAILURES) · H:3521 `0 != 1`

**H — `GovernedHandoffCutCPagingAndStarvation`**
- **C-W15**: F9, contract §4 · page pass behind `window_at` → STATE · H:3583 `0 != 1`
- **C-W29**: R20 · drop pass 4's phase filter → STATE · H:3679 `Lists differ: [] != [None]`
- **acceptance C-W15c**: not run (the brief forbids it).

**R — `GovernedHandoffCutCProcessDeath`**
- **C-W6**: F4/U8, A16 · enter a claimed row whose claimant is mine → STATE · R:502 `Lists differ: [] != [('claimed', 1)]`
- **C-W7**: F5, F6; F2/F3 folded, no σ · drop pass 3's expired-claim arm → STATE · R:532, same message
- **C-W8**: F7, family 10 · D calls accept → STATE · R:576 `0 != 1`
- **C-W9**: F8 · retry accept after an uncertain outcome COMMIT → STATE · R:616 `0 != 1`
- **C-W14**: R4 · fence commits before the call → STATE · R:664 `0 != 1`
- **C-W18**: R10 · accept again after an outcome-write error → STATE · R:691 `0 != 1`

**R — `GovernedHandoffCutCConcurrency`**
- **C-W10**: R1 · drop ON CONFLICT → FAILURES · R:790 `0 != 1`
- **C-W11**: R2 · trust the nomination → FAILURES and HELD · R:829 `0 != 1`
- **C-W17**: R8 · 55P03 fatal → ERRORS · R:863 `None != 1`

**R — `GovernedHandoffCutCAuthorityChange`**
- **C-W16a**: R5a · settle pending regardless → FAILURES and STATE · R:967 `Lists differ: [] != [('claimed', 1)]` (see B1)
- **C-W16b**: R5b · skip `eh_validate_entry` → STATE · R:1018, same message
- **C-W16c**: R6 · the maker's own σ (disclosed at R:1054–1057): fence commits before the call → STATE · R:1082 `0 != 1`
- **C-W27**: contract §4 pending rail · manualize without `eh_invalid_reason` → FAILURES and STATE · R:1113 `Lists differ: [] != [('claimed', 1)]`

**R — `GovernedHandoffCutCSqliteBoundary`**
- **C-W19**: R11/U4 · re-claim without lookup → STATE · R:1186 `Lists differ: [] != ['reconcile']`
- **C-W20**: R12; R14 folded, no σ · map unavailable to not_seen → STATE · R:1223 `None is not True`

**R — `GovernedHandoffCutCCap`**
- **C-W21a**: R13, oldest-first · savepoint-commit on `eh_budget` → STATE · R:1297 `0 != 10`
- **C-W21b**: R13, the "9" · same σ → STATE · R:1316 `0 != 9`
- **C-W21c**: R13, concurrent workers · same σ → STATE · R:1343 `0 != 9`
- **acceptance C-W22**: not run.

**R — `GovernedHandoffCutCConfirmation`**
- **C-W23a**: R7 fence-first; a B/incumbent schedule whose performer σ is owed → STATE · R:1483 `0 != 1`, setup-shaped and disclosed
- **C-W23b(+d)**: R7 between B and C; (d) D · σ(d) "D skips human_confirmed", with (b)'s 0127 σ owed → STATE · R:1517 `Lists differ: [] != ['reconcile']`
- **C-W23c**: nested rollback (incumbent) · σ: `confirm_handoff` on its own connection → STATE · `ok` on B, disclosed

**The set is exactly §8.2's 25 numbers.** C-W15, 16, 21, 22 and 23 are split into lettered methods or `acceptance_` methods, and C-W23(e) is folded into C-W2. Nothing is missing and nothing is extra. That is 9 automatic methods in H plus 21 in R, and 2 `acceptance_` methods.

## 5. B-present names only

`git -C <WT> grep -n -E 'handoff\.sweep|sweep\(|page_emergency_handoffs|emergency_handoff_worker' -- <H> <R>` (exit 0) prints four lines:
- H:639, H:2631 and H:2664 are pre-existing B lines, below the append at 3008, where `emergency_handoff_worker` appears as an actor string.
- H:3018 is the new banner comment: "never `handoff.sweep` or any other".
- There is no hit in R.

**The incumbent signature.** `worker.py:1625–1629` reads:

```python
def beat(conn, *, tenant_id: str, adapter=None, email_adapter=None,
         understanding: Understanding | None = None, sign=None,
         window_at=None,
         now: datetime | None = None, claimant: str | None = None,
         trusted_ca_pem: bytes | None = None) -> dict:
```

Beside it, the driven call at H:3186 is `return beat(case.conn, tenant_id=db_util.TENANT, adapter=adapter, claimant=claimant, **kwargs)`; the only kwarg is `now=` in C-W30. The other direct calls use the same keywords: R:415/419, R:729, R:860/867, R:1353 and H:3448/3451.

## 6. The doctrine's constraints

**Skips.** `grep -n -E 'skipTest|@skip|expectedFailure|unittest\.skip|skipIf|skipUnless' new_H.py new_R.py` printed nothing (exit 1).

**Clock and triggers.** `grep -n -i -E 'SET LOCAL [^;]*clock|clock_override|DISABLE TRIGGER|session_replication_role|faketime|freeze_time|time_machine'` printed nothing (exit 1).

**Bounded loops and their exits.**
- These end in `self.fail` on the bound: `cutc_until` (H:3152 → 3156), `_admits_again` (H:3643 → 3645), `_until` (R:738 → 740) and `_beat_until_receipt` (R:1156 → 1160).
- These have a fixed count and are not waits: H:3629 `range(20)` (twenty reports) and R:1227 `range(3)` (three beats).
- These fall through on their bound to an assertion that must then fail, so they are never green but have no immediate `self.fail` (advisory A3):
  - the C-W14 marker loop (R:652);
  - the C-W10 release loop (R:782, then `assertFalse(alive, 'bound reached…')` at 789);
  - the C-W16c `pg_locks` poll (R:1072, then `seen.get('waited')` asserted at 1083);
  - the C-W23a `pg_stat_activity` poll (R:1472, then asserted at 1484).

**Kill points.** Each `os._exit` is reachable only in the `python -c` child:
- `cutc_child_main` patches `GovernedHandoffFake.lookup`/`.accept` to `os._exit(32)`, `os._exit(33)` and `os._exit(23)` (R:381–389).
- `CutCWatch`'s `'exit'` verdict calls `os._exit(31)` (R:319–320). It is set only through `at_commit`, which only the child passes (R:405).
- This psycopg-wrapper kill point is plan-sanctioned (plan v2 §8.2 "Common rules").

**Children are reaped.**
- `subprocess.run(…, timeout=120)` (R:434–435) reaps and kills on timeout, then calls `case.fail`.
- The C-W14 `Popen` has `self.addCleanup(cutc_reap, proc)` (R:650): kill if alive, then `wait(timeout=30)`, plus `communicate(timeout=60)`.
- There is no multiprocessing and no fork.

**Roles.**
- `cutc_app` builds `cutc_watch(make_conninfo(db_util.DSN, options='-c role=spine_app'), tenant, **hooks)` at R:340.
- It is used by C-W10 and C-W11 (`loser, winner, results = self._app(…), self._app(), {}` at R:777 and R:820) and by C-W17 (`app = self._app()` at R:853).
- Everything else uses the owner DSN and says so.

**Fictional data.**
- `grep -n '@'` finds only decorators.
- The phone-shape grep finds only `555-0142` and `555-0143` (H:3027–3028).
- There are no e-mail addresses.
- One class of credential: C-W23a's login (R:1459) carries the seed's fictional sandbox password, the same fixture value B uses at H:44 and H:151. It is not person-data; the value is not printed here.

## 7. Door 4659's A1: the sequence under a plan-conforming performer

1. **The loser pauses holding shared locks.** The loser runs A: `_start` (`handoff.py:189–197`: `SET LOCAL lock_timeout='250ms'`, then SHARE on settings, send_policy, tenant_send_freeze, releases, graph_releases, operators and tenants), then SHARE on heads and revocations. It pauses before its INSERT, idle in its transaction.
2. **The winner's discovery does not wait on the loser.**
   - Its PRE(t) SHARE locks are compatible with the loser's.
   - Its INSERT's BEFORE trigger (0127:767–772) takes `eh_lock_authority` SHARE, a `cards` row `FOR UPDATE` (ROW SHARE at table level, compatible with SHARE, and the row is free) and a heads row (none: the campus has no artifact).
   - Its writes go to `emergency_handoffs` and `event_staging`, which the loser does not lock.
   - So it COMMITs without waiting on the loser.
3. **The loser is released.** The test's 50-ms poll of `count(*)` sees 1 and sets `release`. The loser's INSERT … ON CONFLICT DO NOTHING is a no-op against the committed row, then it COMMITs and drops its SHARE locks.
4. **The winner's `_mark_beat` finishes.** Its `UPDATE spine.tenants` (`worker.py:1620`, ROW EXCLUSIVE, no timeout: `grep lock_timeout worker.py fold.py` exits 1) runs only after the winner's other ten organs, by which time the loser has committed. At most it waits the residue of the loser's A.

**No cycle can form.** The loser holds only SHARE locks. The winner, at `_mark_beat`, holds nothing else.

**Unobserved paths** (advisory A2):
- If the winner's discovery could not commit, the loser's `release.wait(60)` self-releases after 60 s and the loser does the discovery. The witness passes, but R1 was not exercised.
- If the winner holds the card row for more than 250 ms when the loser resumes, the loser's BEFORE trigger gets 55P03, which is counted as contention and not asserted. Under the σ, that run shows contention instead of the UniqueViolation failure.

## 8. Runtime budget (arithmetic, not a measurement)

**My H module run** was 481.796 s against the maker's 409.553 s.
- The new methods' bodies sum to 64.826 s (`--durations` sum over the 9 CutC lines). C-W29 alone is 62.602 s.
- There are 3 new `start_db()` classes; `grep -c 'db_util.start_db()'` gives 13 → 16.
- The module's 16 class setups cost about (481.8 − 161.0) / 16 ≈ 20 s each on this machine.
- So the added cost on B is about 125 s.

**Shard 6.** Membership was recomputed with `partition()`'s own logic: H is on shard 6 and R on shard 1.
- 745 s is the brief's figure; I did not re-derive it.
- Plus ~125 s on B, plus the performer's plan-v2 minima (C-W2 ≥120 s, C-W24 ≥60 s), gives about 1050 s, plus per-beat performer cost.
- Maker 4664's +200 lines in the same module also add time.
- That leaves about 750 s under the sealed 1800 s and below the ~1500 s move trigger. No further moves to `acceptance_` look needed.

**The maker's per-witness B-times** agree with mine in magnitude: C-W29 61.399 vs 62.602 s; the rest 0.10–0.76 vs 0.13–0.97 s.

**Shard 1.**
- R is new DB cost: 113.343 s total, of which new bodies are 9.852 s and 6 setups ≈ 17 s each.
- The performer adds roughly 11 lease waits of 10–12 s.
- The shard's current duration is not known to me.

## 9. Regression

`env -C <WT> SPINE_TEST_WORKER=4672 python3 -B -m unittest packages.spine.tests.test_suite_integrity` printed "Ran 6 tests in 34.572s" and "OK" (`exit=0`).

## 10. Commits

`git -C <WT> log --format='%H %s' d5ddb3f4..HEAD` (exit 0):
```
3d821f52… test: name the Cut C apparatus's three ceilings (ponytail comments only)
7cafd31f… test: Cut C witnesses — the human's confirmation racing dispatch (C-W23a, C-W23b with d, C-W23c)
ee227713… test: Cut C witnesses — the start cap, its boundary and its racing workers (C-W21a, C-W21b, C-W21c, C-W22)
da352f70… test: Cut C witnesses — the fake's store busy, missing or foreign (C-W19, C-W20)
28dc4032… test: Cut C witnesses — authority moving between intent and fence (C-W16a, C-W16b, C-W16c, C-W27)
090eab72… test: Cut C witnesses — window-blind emergency pages and no starvation (C-W15, C-W29)
3b5ba4a6… test: Cut C witnesses — the connection, the seam and the clock the organ accepts (C-W13, C-W28, C-W30)
771e715f… test: Cut C witnesses — two workers on one campus, as spine_app (C-W10, C-W11, C-W17)
46e8c544… test: Cut C witnesses — process death at every kill point (C-W6, C-W7, C-W8, C-W9, C-W14, C-W18)
0477629f… test: Cut C witnesses — discovery, fore boundary and the ladder (C-W2, C-W3, C-W4, C-W24)
```
(The last subject reads "fold boundary" in git; the full shas are in the maker's report §8 and match.)

**Trailers.** For every commit, `git interpret-trailers --parse` prints exactly three lines:
- `Landing-Basis: founder 2026-09-29 · PR117 Cut C witnesses under live continuation`
- `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
- `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`

**Manifests.** Every `Work manifest:` line equals `git show --numstat`:
- H: 377 + 145 + 167 = 689.
- R: 436 + 169 + 255 + 117 + 174 + 152 + 11 = 1314.
- `3d821f52`'s diff adds 11 comment lines only.

## 11. Closure

- `docker ps -a --filter name=spine-intake-test-pg-4672` printed nothing (exit 0), before and after my runs.
- `ps -axo pid,command | grep -E "cutc_child_main|SPINE_TEST_WORKER=4672|gh-cut-c-witnesses-4663" | grep -v grep` found no match (exit 1).
- Volumes by id before my runs were 7e6cf19d, 9cd26430, b68ff35d and d79c49f5 (no owner), 892c55f8 (-1019) and d8b0b02e (-732). After, the same six plus 7d78cdba, owned by `spine-intake-test-pg-4674`, which is another worker's and not mine. None is mine.

## The maker's other disclosures

**The apparatus.** None of it touches product behaviour: all of it is test-side and changes no SQL.
- `CutCWatch` (R:294–325) only intercepts BEGIN/COMMIT bytes. psycopg 3.3.4 sends them as bytes through `Transaction._enter_gen`/`_commit_gen` → `self._conn._exec_command(command)`, read at `psycopg/transaction.py:100–140`.
- `cutc_barrier` is a TEST-process patch that runs an act, then calls the real `load_authority` with the same arguments. It is lawful apparatus under the brief: it is a barrier, not a kill; the brief restricted kill points to the child. It cannot leak across tests: `with patch.object(handoff, 'load_authority', load_authority): yield fired` (R:361) restores on exit, including on an exception, and unittest runs tests serially. The act's own nested `load_authority` calls go to the real function, because `fired` is set before `act()`.
- The permit-INSERT regex (R:368) is case-insensitive and whitespace-tolerant.
- A mismatch in the child witnesses (C-W6, C-W7(i), C-W9) is loud, because the child finishes its fence and the expected claimed row or exit code is absent. It is not loud for C-W10 and C-W11 (advisory A1).

**The assumptions the witnesses make of the performer.**
- **C-W6's attempt-id log line** is plan-fixed (v2:342, A16).
- **C-W2's advance and dispatch in one beat** is plan-fixed by C-W2's row (v2:689). C-W24 shares it, although its own row (v2:709) says only "contact_advanced" (advisory A7).
- **C-W11's loser's first BEGIN is B's** follows from plan §1 (the organ runs first, v2:113), §3.1 (every selection is a plain SELECT, v2:218; PR-119 A3's three pass-3 arms are also SELECTs) and the fixture (the episode is pre-discovered, so passes 1–3 nominate nothing).
- **`load_authority` by the handoff-module global**: the module and the call are plan-fixed (§7 row 2, v2:601; §3.5 C.1, v2:352). The global-name binding is the witness's own mild addition, and a mismatch fails loudly.
- **No witness assumption forces the performer to violate the contract or PR-119.** The one collision is with the SQL decided by PR-117 (4); see B1.

**Merge risk with maker 4664.** This was read-only in 4664's worktree.
- `git -C …/gh-0127-amendments-4664 diff -U0 d5ddb3f4 HEAD -- <H> | grep '^@@'` printed `-1152,0`, `-1679,0`, `-2194,0`, `-2368,0` and `-2817,0`. The brief's 1150…2815 are off by two; 4664's tip is `0c8a6c38`.
- All are pure insertions before old line 3007. Old lines 2818–3007, which include the tail context 2990–3007, are unchanged by 4664.
- 4664 does not touch R (`--numstat`: `35 8 db/migrations/0127…`, `200 0 <H>`).
- **So the two can be cherry-picked in either order without a textual conflict.** The maker's end-of-file worry does not materialise.
- The semantic collision is B1.

## BLOCKING

**B1. C-W16a pins the claimed-row state that PR-117 (4) decided must become `reconcile`, so no correct system on the decided SQL can turn it green.** R:967–969 asserts, after the same beat, both `self._states(x.card) == [('claimed', 1)]` and `(phase, manual_reason) == ('manual_required', reason)`, for the absorbing reasons artifact_revoked (twice), release_changed and owner_unavailable. The docstring gives the premise: "the claimed row left for D (`zz_eh_episode_mirrors` cancels pending rows only)" (R:937–938). That faithfully encodes plan v2 §0.1 and R5a (v2:83, v2:486).

PR-117 overrides it. PR-117 is the ruling that commissioned this unit: record checkout `191c9e69`, `exchange/PRESUMED_RULINGS.md:1341–1347`, item (4). It orders the 0127 amendment unit to build "the claimed→reconcile mirror under a newly absorbing manualization (contract §4: "if an earlier possible entry exists it must be reconcile instead"; … with `recovery_pending` set as the `human_confirmed` branch sets it)". Maker 4664's `7c622f8c` implements that. Its message, read only, not run: "eh_episode_mirrors also moves claimed to reconcile on the same newly absorbing manual transition", and its witness asserts "reconcile, recovery_pending true".

On that SQL, a plan-conforming performer that manualizes at C.1 (v2:354) produces `[('reconcile', 1)]`. So R:967 can never go green. Leaving the row `claimed` would require not manualizing, and then R:969 fails. PR-119 A6 expects C-P's base to carry 4664's unit.

On the unamended SQL, the witness passes only by certifying the state PR-117 calls a contract-§4 breach. The maker followed its specification. The defect is plan v2's superseded R5a line, carried into a checker.

**The cure is for the orchestrator to dispatch.** In C-W16a, expect `[('reconcile', 1)]` with `recovery_pending` true after the first beat, and correct the docstring sentence. This does not change the RED on B, which is still `[] != …` at the same line. The post-lease `[('cancelled', 1)]` and `failures == []` (R:976–977) stay valid, because reconcile → lookup `not_seen` → `cancelled`. By reading, no other witness depends on the old mirror:
- C-W8(a) asserts only the end state;
- C-W27's row is pending;
- C-W23b is already reconcile;
- C-W16b is drift, with no manualization.

## Advisory

- **A1. C-W10 and C-W11 never assert that their pause fired, so a missed pause makes the race silently disappear.**
  - C-W11's pause rides psycopg's private `_exec_command`. C-W10's matches the literal substring `'INSERT INTO spine.emergency_handoffs'`, which is case- and whitespace-sensitive (R:774).
  - If either does not fire, `_until(paused or not alive)` lets the loser finish before the winner starts. The two beats run one after the other, and both witnesses pass under their own σ: green by accident.
  - `3d821f52`'s comment "the witness fails loudly" holds for the child witnesses, not for C-W11.
  - Cure: one `self.assertTrue(paused.is_set(), …)` after the joins in each, placed after the named first assertion so the REDs on B do not move.
- **A2. C-W10 has paths it does not observe** (item 7):
  - the loser's 60-s self-release;
  - 55P03 contention instead of the σ's UniqueViolation if the winner holds the card row for more than 250 ms.
  - Both are improbable and neither is asserted against.
- **A3. Four polling loops rely on a later assertion instead of `self.fail` on their bound.**
  - They are R:652, R:782, R:1072 and R:1472.
  - Each is guaranteed red, never green, if the bound is the exit.
  - That meets the doctrine's intent; it meets the brief's "ends in `self.fail`" only indirectly.
- **A4. C-W18's release timer is keyed to the lock, not to the fence's refusal.**
  - The Timer (R:400) starts before the real accept.
  - If the accept takes more than ~1.25 s under load, the lock lifts before the outcome write. The fence then commits and R:693 fails: a false red, never a false green.
  - "never blocked by its own apparatus" (R:682–683) is approximate: the child's fold may wait up to about 1.5 s.
- **A5. C-W21(c) shares C-W21(a)/(b)'s single σ.** Whether its Barrier produces two concurrent `eh_budget` evaluations depends on timing: the second worker usually meets 55P03 on the first new episode and then a committed tenth permit. What it adds is not a separate σ bite.
- **A6. Plan v2 itself is stale on this point for C-P's brief:** §0.1 (v2:83) and R5a (v2:486) versus PR-117 (4). PR-121's F1 already corrected v2:293 and SR-2. v2:83 and v2:486 are the remaining superseded lines.
- **A7. C-W24 assumes advance and dispatch happen in one beat.** It asserts contact 1 `accepted` in the same beat as `contact_advanced` (H:3381–3384). Only C-W2's row fixes that (v2:689); C-W24's row (v2:709) does not.
- **A8. The E\* "refused by an end-to-end test?" column (plan §8.1, A12) is unmeasured by the maker and by me.** It is owed with C-P's σ runs.
- **A9. The runtime projection is arithmetic.**
  - The shard-6 figure of 745 s is the brief's.
  - Shard 1's present duration is unknown.
  - 4664's added H methods also land on shard 6.
  - My H run was about 18% slower than the maker's.

## Could not verify

- **Every σ bite.** The σs need the performer. Every "→ RED under σ" above is by reading. C-W23c's σ run is the maker's log, which I read but did not re-run.
- **Everything after each witness's first assertion on B.** This includes C-W28's subclass/look-alike half, which never executed on B, and every GREEN path and its timing.
- **The two `acceptance_` methods.** The brief forbids running them, so the maker's C-W15c (l.3614) and C-W22 (l.1382) REDs are unverified.
- **4664's SQL.** I did not read it. B1's impossibility rests on PR-117 (4)'s text and 4664's commit message.
- **Outside the brief's one named command in 4664's worktree,** I also ran `rev-parse`, `log --oneline`, `diff --numstat` and `show --stat --format=%B 7c622f8c`, all read-only. I read PR-117, PR-119 and PR-121 in the record checkout.
- **Measurements not taken by me:** the 745 s shard figure; shard 1's duration; whether a later psycopg keeps `_exec_command`.
- **Not traced:** C-W14's parent-side organs (the fold and `_mark_beat` wait on the child's live fence) beyond their lock modes.
- **Not re-run:** the maker's apparatus self-checks (`explore*.py`). I read their logs only.
- **Effort.** I ran at my defined xhigh effort; the founder asked for high.

REFUSED

---

*Appended by the orchestrator, verbatim from the door's second hand-back (the re-check of the cure commit 203309dc, requested by PR-124); the harness refused the door's report file again, and the door did not route around it. The scratch files `recheck-races.log` and `recheck-races.time` beside this file are the door's own.*

# DOOR 4672 re-check: maker 4676's cure of B1 and A1 (PR-124), commit `203309dc`

*Door 4672, Claude Opus 5.5. My definition pins xhigh effort and the founder asked for high; I ran as defined. This judges the one cure commit only, on the same footing as my first review.*

**This message is the whole report.** My harness refuses report files, so none was written, and I did not route around that. My only writes are scratch files under `…/scratchpad/4672/`: `recheck-races.log` and `recheck-races.time`. I wrote nothing in any worktree.

WT is `~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-cure-4676`. R is `packages/spine/tests/test_governed_handoff_races.py`. Line numbers are at HEAD.

## 1. Shape
- `git -C <WT> rev-parse HEAD` printed `203309dc76658bc8eaf5243d5a261ba9ccfa4a4a`. `git log --format='%H %P %s' -2` shows its parent is `3d821f5254df2c6c38a6552b59c11e370010a165`.
- `status --porcelain` printed nothing, both before and after my run.
- `git diff --numstat 3d821f52 HEAD` printed exactly `15	5	packages/spine/tests/test_governed_handoff_races.py`. `--name-only` names only that file.
- The five removed lines, verbatim from `git diff 3d821f52 HEAD`:
  - `-        release_changed, owner_unavailable); the claimed row left for D`
  - ``-        (`zz_eh_episode_mirrors` cancels pending rows only); after the lease,``
  - ``-        D's lookup `not_seen` settles it `cancelled`, failures == [].``
  - `-        First RED on B: "a claimed row exists after B" (none), revocation case.`
  - `-                self.assertEqual(self._states(x.card), [('claimed', 1)], out)`
- Byte identity:
  - `git diff --quiet 3d821f52 HEAD -- packages/spine/tests/test_governed_handoff.py db/ packages/spine/triage packages/spine/worker.py packages/spine/paging.py` gave `exit=0`.
  - The same check over the sealed set, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md`, `packages/spine/api` and `packages/spine/store` gave `exit=0`.

## 2. B1 is cured as specified
**The first-beat assertions.**
- R:976 is now `self.assertEqual(self._states(x.card), [('reconcile', 1)], out)`.
- R:979 is `self.assertTrue(episode['recovery_pending'], out)`.
- `gh.cutc_episode` is `SELECT to_jsonb(h) FROM spine.emergency_handoffs h …` (H:3104–3106, unchanged), and `recovery_pending` is a column of that row. So the key is present.
- The post-lease `([('cancelled', 1)], [])` at R:986–987 is unchanged.

**The docstring (R:936–952) now states the decided behaviour.** It names:
- PR-117 (4);
- contract §4's `cancelled` row, quoted: "if an earlier possible entry exists it must be reconcile instead";
- 0127's `zz_eh_episode_mirrors` claimed arm;
- TC U6/S4c's proof order, marked "(not asserted here)".

Its "First RED on B" names the same assertion.

**The new expectation matches the integrated SQL.** I checked this read-only in W2:
- `git show c045ce8e:db/migrations/0127_governed_emergency_handoff.sql` has `ELSIF box.state='claimed' THEN UPDATE spine.emergency_handoff_outbox SET state='reconcile'` inside `spine.eh_episode_mirrors`.
- Its guard is `NEW.phase='manual_required' AND NEW.manual_reason NOT IN ('adapter_missing','backend_unavailable')` and newly entered.
- All four C-W16a reasons qualify: artifact_revoked (twice), release_changed and owner_unavailable.
- `git merge-base --is-ancestor c045ce8e HEAD` in W2 (HEAD `215793c8`) gave `exit=0`.

**No other assertion encodes the superseded premise.**
- `git show HEAD:<R> | grep -n -E "left for D|cancels pending rows only|\('claimed'"` prints only lines where no manualization has happened:
  - R:502 (C-W6);
  - R:532 and R:536 (C-W7 ii/iii);
  - R:582 (C-W8, before its revoke or freeze);
  - R:1028 (C-W16b: drift, and freeze or cap is not a reason);
  - R:1123 (C-W27: a campus freeze at C.1, which is drift).
- It also matches R:1286, a SQL state list.
- C-W27's later `('cancelled', 1)` (R:1132) is a pending row, which the mirror cancels in both versions.

## 3. A1 adopted
- **C-W10.** R:791 is `self.assertTrue(paused.is_set(), 'the race did not happen: the loser never paused, …')`. It sits immediately after R:790 `self.assertEqual(gh.cutc_episodes(self), 1, results)`.
- **C-W11.** R:831 is the same assertion, immediately after R:830 `self.assertEqual(len(receipts), 1, results)`.
- Both come after the named first assertion, so the REDs on B do not move (item 4).

## 4. RED discipline, re-run with worker 4672
**The run.** `env -C <WT> SPINE_TEST_WORKER=4672 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff_races` exited 1.
- It printed "Ran 32 tests in 110.826s" and "FAILED (failures=20)". Wall time was 112 s (epoch 1790688871 → 1790688983).
- Counts: ok 12, `^FAIL:` 20, `^ERROR` 0, `^Traceback` 20.
- The 12 ok are the 11 `GovernedFakeReceiptTest` tests and "C-W23(c) … GREEN on B by construction. ... ok".

**Every FAIL**, with the line of its first failing assertion and the start of its message:
- C-W6 :502 `Lists differ: [] != [('claimed', 1)]`
- C-W7 :532 `Lists differ: [] != [('claimed', 1)]`
- C-W8 :576 `0 != 1`
- C-W9 :616 `0 != 1`
- C-W14 :664 `0 != 1`
- C-W18 :691 `0 != 1`
- C-W10 :790 `0 != 1 : {'loser': …`
- C-W11 :830 `0 != 1 : {'winner': …`
- C-W17 :865 `None != 1`
- C-W16a :976 `Lists differ: [] != [('reconcile', 1)]`
- C-W16b :1028 `Lists differ: [] != [('claimed', 1)]`
- C-W16c :1092 `0 != 1`
- C-W27 :1123 `Lists differ: [] != [('claimed', 1)]`
- C-W19 :1196 `Lists differ: [] != ['reconcile']`
- C-W20 :1233 `None is not True`
- C-W21a :1307 `0 != 10`
- C-W21b :1326 `0 != 9`
- C-W21c :1353 `0 != 9`
- C-W23a :1493 `0 != 1`
- C-W23b :1527 `Lists differ: [] != ['reconcile']`

**Against my first review's item 4 table,** every witness fails at the same assertion.
- The only message change is C-W16a's, which is now `('reconcile', 1)`.
- Line numbers move by exactly the lines added above them: +0 up to C-W10, +1 for C-W11, +2 for C-W17, +9 for C-W16a, and +10 for everything after it.
- Nothing ERRORs.

## 5. The commit
**Trailers.** `git log -1 --format=%B HEAD | git interpret-trailers --parse` printed:
```
Landing-Basis: founder 2026-09-29 · PR124 C-W cure under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

**The fourth line is lawful by reading `evals/check_landing.py`.**
- `SINGULAR_TRAILERS = frozenset({BASIS_TRAILER})` (line 190) makes only `Landing-Basis` singular.
- `ATTRIBUTION_TRAILER = "co-authored-by"` (line 248) is checked for presence only (lines 704–705).
- I did not run `check_landing.py`.

**Manifest.** The body's `Work manifest:` line reads `15	5	packages/spine/tests/test_governed_handoff_races.py`, which equals `git show --numstat --format='' HEAD`.

## 6. Closure
- `docker ps -a --filter name=spine-intake-test-pg-4672` printed nothing (exit 0), both before and after the run.
- `ps -axo pid,command | grep -E "cutc_child_main|gh-cut-c-witnesses-cure-4676" | grep -v grep` found no match (exit 1).
- Volumes by id are the same six before and after, and none is mine: 7e6cf19d, 9cd26430, b68ff35d and d79c49f5 have no owner; 892c55f8 belongs to -1019 and d8b0b02e to -732.

## BLOCKING

**None.**

## Advisory

- **A1. C-W16a's new expectation holds only on a tip that carries the claimed arm.**
  - That is W2's `c045ce8e`, 4664's integration of `7c622f8c`. The cure's own base `3d821f52` does not carry it.
  - C-P must therefore be built on a tip that has both C-W and `c045ce8e`, such as W2's line.
  - The docstring cites 4664's branch sha `7c622f8c`. The durable integrated sha is `c045ce8e` (same subject; an ancestor of W2 HEAD `215793c8`). This is a citation nit only.
- **A2. None of the three new assertions (R:791, R:831, R:979) executes on B,** because each follows its witness's first RED. Whether they hold, and whether the pauses fire, is unverified until the performer exists. The maker's report says the same.
- **A3. My first review's other advisories were outside PR-124's scope and stand unchanged:** A2–A9, covering C-W10's unobserved paths, the loop exits, C-W18's timer, C-W21(c), plan v2's stale lines, C-W24's one-beat assumption, the E\* column and the runtime projection.

## Could not verify

- **Every σ bite, and the GREEN paths of C-W16a, C-W10 and C-W11.** All need the performer on a tip with `c045ce8e`.
- **The fourth trailer.** Its lawfulness is by reading `check_landing.py`; I did not run it.
- **W2's 0127.** I read one function by `git show` and ran no test on W2.
- **Effort.** I ran at my defined xhigh effort; the founder asked for high.

SAFE
