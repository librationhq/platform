*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4717's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Summary
I am MAKER 4717 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high, and I ran as defined. I built the cure for residual E-27 in two commits on `claude/gh-e27-cure-4717`, in my own worktree `~/Work/.libration-platform-worktrees/gh-e27-cure-4717`, based on `ca85a7df`. Nothing was pushed, no pull request was opened, nothing was landed, and no other tree was edited.

- **Commit 1, `2f44eb37`:** the seven witnesses. On that commit's own tree they gave 7 FAILs, each at its named assertion, and 0 ERRORs.
- **Commit 2, `d1af7320`:** the hunks (a), (a+), (a++), (c) and (d) in M, and (b) in H with `_uncertain`'s signature kept. All seven witnesses are green, and every module the brief names passed whole.
- **All seven σ turned their witness red as a FAIL, with the other six green**, and the tree was restored clean after each one.
- **W1p four-tree record, as the plan predicted:** 0/10, 0/10, 0/10 and 10/10.

Two findings against the plan:
1. **W3's σ bites through the race not being run, not through its stamp.** The plan's σ for W3 ("(c) placed before `eh_current_epoch`") does turn W3 red and leaves W3b green. But the red lands at "the race was not run: the locker did not commit", because the locker gets 55P03 from the lock order that σ inverts. It does not land at the stamp assertion.
2. **No single-hunk σ turns W3's stamp assertion red alone.** An extra σ that moves only (c)'s re-read before the epoch turns W3 red at the stamp, but W3b goes red with it.

I departed from the brief in one place: in (b) the episode read comes after `_pre`, not before it. The reasoning is in the departures section.

## Basis
- **Base:** `ca85a7dfaf1ba5b64058f19e5306095fda300622`, tree `f21a0d83b2666e65820dcb88d9eb52e2fad04ddb` (verified with `git cat-file -p`). W2 was at `ca85a7df` on `codex/governed-handoff-root-r3` with a clean status (0 porcelain lines) at my start, 07:20:03 IST, and at my end. It had not moved.
- **Records checkout C:** pinned at `c4da8df5c1aa8aa3d54f753a710a20b7d4ceac64`. At that pin I read the following through `git show`, and read no product code from C:
  - plan v2, whole;
  - door 4699's `V2-REPORT.md` whole, and its first `REPORT.md` Basis and Findings 1–7;
  - PR-150, PR-155 and PR-156 whole;
  - THE_HANDOFF §8 and §3.16.
- **Branch:** `claude/gh-e27-cure-4717`, created with the brief's exact `worktree add` command (exit 0).
- **Tip:** `d1af73206e78f440c362a1262589f118d2d35dd7`, tree `a62c980eda23dfcccb7873cb08c521b7aac5c070`. Commit 1 is `2f44eb37b4846e23b1adfcdf91f65ebccc5b50a8`, tree `ea00ec1419216454b8b7af586fe99a5d368bd796`.
- **Anchors verified by `grep -n` on the base, all as the plan and the brief state:**
  - **M:**
    - `eh_episode_guard` 759 (DECLARE `moment` 762, head lock 772);
    - `eh_attempt_guard` 1029 (DECLARE `moment` 1033, `initial:=e` 1048);
    - `eh_budget` 1173 (tenant lock 1176);
    - `eh_outbox_guard` 1213 (DECLARE 1216, `initial` 1225, claimed branch 1266);
    - `eh_permit_guard` 1318 (DECLARE 1320, `o:=` 1333, budget 1336).
  - **The attempt's episode is immutable, verified:** M:1040 lists the permitted columns without `episode_id`, and 1042 refuses `eh_attempt_immutable`.
  - **H:** `lock_timeout` 212, `claim_handoff` 743, `_PAGE_OWED` 922, `_pre` 940, `_rows` 947, `_uncertain` 995, `_discover` 1003, `_intent` 1169, `_enter` 1243 (calls at 1308 and 1323), `_dispatch` 1333.
  - **Races:** the cure class 1629, `_session_gone` 1719, `_probe` 1725, E-W7 2179, E-W7b 2225, the rule 2267, P-W2 2394, σ line 2410.
  - **Tenant-row `FOR UPDATE` holders in M:** 495, 600 and 1176.
- **Brief facts I verified:**
  - the worker id gives port 10218;
  - `tools/stranger_sources.json` binds 14 files;
  - `tools/session.py`'s `SEALED` holds 12 paths, all inside the brief's 15, and all 15 exist.
- **What I found wrong or different:**
  - the plan's W3 σ prediction, in the two points above;
  - the plan's "commit 2 changes three paths" is superseded by modification 1: commit 2 changes two;
  - the plan's W1p summary form `k/10` is replaced by the brief's form.

## The files changed
**Commit 1 `2f44eb37`** (numstat equals its work manifest):
```
458	1	packages/spine/tests/test_governed_handoff_races.py
```
The one deletion is the class docstring's closing line: one dated sentence is appended after the amendment's.

**Commit 2 `d1af7320`** (numstat equals its work manifest):
```
16	1	db/migrations/0127_governed_emergency_handoff.sql
5	0	packages/spine/triage/handoff.py
```
The only removed line is (a++)'s split one: `  epoch:=…;PERFORM spine.eh_budget(NEW.tenant_id,moment);`. `git diff --check` exited 0, and `git diff -w --numstat` was identical, so there are no whitespace-only bytes.

**`git diff --numstat ca85a7df HEAD`** gives exactly the three paths: M 16/1, races 458/1, H 5/0.

| file | base lines, sha256 (first 16 hex) | tip lines, sha256 (first 16 hex) |
|---|---|---|
| M `db/migrations/0127_governed_emergency_handoff.sql` | 1996, `9b265e0c921990c6` | 2011, `1820b88539a73468` |
| H `packages/spine/triage/handoff.py` | 1548, `1ad828c3babb2839` | 1553, `892399c1790a16d1` |
| races `packages/spine/tests/test_governed_handoff_races.py` | 2585, `19fd5e4b55ea4521` | 3042, `da0069e60f67f53a` |

**Hunk (b) as built:**
```python
        _pre(cur, tenant_id)
        # E-27: the siblings' order — ROWS(ep), the card before the attempt row, never after;
        # an attempt's episode never changes (eh_attempt_immutable), so it is read unlocked.
        ep = cur.execute("SELECT episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=%s"
                         " AND attempt_id=%s", (tenant_id, attempt_id)).fetchone()[0]
        _rows(cur, tenant_id, ep)
```

**The M hunks** carry the plan's text, comments included. Every DECLARE initializer is kept, and nothing reads `moment` before its re-read. A grep of the added lines for `ENABLE|ALWAYS|eh_refuse|TRIGGER|POLICY|ROW LEVEL|DROP|GRANT|ALTER|session_replication_role|CHECK (` found 0 (grep exit 1).

## The witnesses
**Placement:** in `GovernedHandoffCutCPerformerCure`, after E-W7b and before the PR-125 (3) rule, under one sub-heading.

**Command:** `env -C <WT> SPINE_TEST_WORKER=4717 python3 -B -m unittest -v <the seven ids>`.

**Commit 1** (`c1_witnesses.log`): `Ran 7 tests in 18.349s`, `FAILED (failures=7)`, no `ERROR:`.

**Commit 2** (`c2_witnesses.log`): `Ran 7 tests in 17.801s`, `OK`.

| witness | hunk | first red as run on commit 1 (`c1_witnesses.log` line) | σ applied on commit 2 → its red line (`sigma_<W>.log`) |
|---|---|---|---|
| E27-W1 `…writes_no_false_clock_uncertain` | (a) | :32 `AssertionError: Tuples differ: ('manual_required', 'clock_uncertain', True) != ('queued', None, True)` | (a) reverted → the same `Tuples differ … ('manual_required', 'clock_uncertain', True) != ('queued', None, True)`; `Ran 7 tests in 18.193s` `FAILED (failures=1)` |
| E27-W2 `…is_not_refused_as_a_clock_regression` | (a+) | :51 `AssertionError: ('23514', 'eh_clock_uncertain', 'CheckViolation', 'eh_clock_uncertain') is not None : a lawful cancellation that waited behind a committed claim was refused` | (a+) reverted → the same line; W6 green; 18.423 s, failures=1 |
| E27-W3 `…stamped_after_their_stamp` (permit) | (c) | :63 `reserved_at` 2.989 ms before the locker's stamp: `… 0, 233509 … not greater than or equal to … 0, 236498 … : the permit is stamped reserved_at before the stamp of the transaction it waited behind` | (c)'s pair placed before `eh_current_epoch` → `AssertionError: ('55P03', None, 'LockNotAvailable', 'canceling statement due to lock timeout') is not None : the race was not run: the locker did not commit`; W3b green; 18.258 s, failures=1. **Finding:** a FAIL, but at the race-not-run assertion, not the stamp. |
| E27-W3b `…stamped_after_its_commit` (permit) | (c) | :75 10.086 ms before the holder's commit: `… 539785 … not greater than or equal to … 549871 … in eh_budget` | (c)'s tenant lock deleted → 0.578 ms, `… 520340 … not greater than or equal to … 520918 … in eh_budget`; W3 green; 17.844 s, failures=1 |
| E27-W4 discovery | (d) | :87 1.937 ms: `… 846356 … not greater than or equal to … 848293 … : discovery is stamped before the stamp of the transaction it waited behind` | (d) reverted → 2.238 ms, same message; 18.046 s, failures=1 |
| E27-W5 lock cycle | (b) | :103 `AssertionError: the uncertain write and a sibling holding ROWS met in a lock cycle: the write held the attempt row while it waited for the card, the sibling's ROWS waited on that row, and the write got 55P03` | (b)'s `_rows` line deleted → the same line; 18.514 s, failures=1 |
| E27-W6 the organ's claim | (a++) | :115 4.603 ms: `… 1, 689709 … not greater than or equal to … 1, 694312 … : the organ's claim is stamped before the commit it waited behind in eh_budget` | (a++) reverted → 4.039 ms, same message; W2 green; 18.054 s, failures=1 |

- **An extra σ, not in the plan** (`sigma_W3r`): only (c)'s re-read moved before `eh_current_epoch`. W3 went red at the stamp (3.544 ms) and W3b went red too (9.111 ms): `Ran 7 tests in 17.924s`, `FAILED (failures=2)`.
- **Restoration:** every σ log ends `restored: porcelain lines 0; git diff --quiet exit 0`, done with `git checkout -- M H`. Each σ's diff is in `sigma_<W>.diff`.

## The W1p record
The script is `S/4717/e27_w1p_evidence.py` (76 lines, sha256 first 16 hex `51383edf84f41f42`). It runs 10 fresh-campus trials, driving the organ's real `_uncertain(conn, t, attempt, 'callback_error')` through W1's committed apparatus, and writes one JSON line per trial. Each tree was reverted uncommitted and restored clean afterwards (`restored: porcelain lines 0; git diff --quiet exit 0`).
```
W1p cured: false clock_uncertain 0 of 10 run, 0 not run
W1p rev_a: false clock_uncertain 0 of 10 run, 0 not run
W1p rev_b: false clock_uncertain 0 of 10 run, 0 not run
W1p rev_ab: false clock_uncertain 10 of 10 run, 0 not run
```
- **Logs:** `S/4717/w1p_{cured,rev_a,rev_b,rev_ab}.{log,jsonl,diff}`. The diffs are 0, 14, 16 and 30 lines.
- **All 40 trials ran:** 10 of 10 recorded on every tree, with 0 unittest errors.
- **End states:** the three predicted-green trees ended `queued / None / recovery_pending true`, cause `callback_error`, facts `owner_claimed, outcome_observed`, with the second stamp 18.9–25.5 ms after the first. `rev_ab` ended `manual_required / clock_uncertain` in 10 of 10, stamped 2.5–2.9 ms before the claim.
- **Disclosed slip:** my first `rev_ab` attempt applied no revert. zsh passed `rev_a rev_b` as one argument, `patch.py` raised KeyError and wrote nothing. That run was the cured tree and printed `0 of 10`. It is kept, labelled and annotated, as `w1p_rev_ab_INVALID-revert-not-applied.{log,jsonl}`. The valid `rev_ab` above was re-run with both reverts applied: its numstat shows M 0/3 and H 0/5.

## Module summaries
All at commit 2 `d1af7320`, clean tree, run as `env -C <WT> SPINE_TEST_WORKER=4717 /usr/bin/time -p python3 -B -m unittest packages.spine.tests.<m>`, one module at a time:

| module | result | wall (`real`) |
|---|---|---|
| `test_suite_integrity` | `Ran 6 tests in 33.351s` `OK` | 33.55 s |
| `test_archmap` | `Ran 13 tests in 5.176s` `OK` | 5.27 s |
| `test_tenancy_guard` (not in the brief's list; run because the inherited wall requires it for a SQL change) | `Ran 11 tests in 16.627s` `OK` | 16.81 s |
| `test_migrations` | `Ran 10 tests in 0.384s` `OK` | 0.45 s |
| `test_overlay_release` | `Ran 11 tests in 32.527s` `OK` | 33.17 s |
| `test_governed_handoff` | `Ran 91 tests in 598.525s` `OK` | 599.02 s |
| `test_governed_handoff_races` at the tip | `Ran 57 tests in 383.678s` `OK` | 384.22 s |
| `test_governed_handoff_races` at the base `ca85a7df`, clean | `Ran 50 tests in 383.225s` `OK` | 383.76 s |

- `python3 -B tools/archmap.py --check`: `archmap --check exit=0`.
- **Bound files:** `git diff --quiet ca85a7df HEAD --` over the 14 files `tools/stranger_sources.json` binds exited 0. Those files are `packages/spine/tests/{__init__,db_util,local_tsa,stranger_capture,test_capability_ledger,test_journey_1_member_reports,test_journey_2_operator_accepts,test_journey_3_recipient_guided,test_journey_4_maintainer_recovers,test_journey_5_verifier_establishes,test_living_loop,test_third_party_verifier}.py`, `tools/stranger.py` and `verifier/verify_libration_export.py`.
- **Sealed files:** the same check over the brief's 15 sealed paths exited 0.

## Runtime and shard
- **Races module:** 50 → 57 tests; wall 383.225 → 383.678 s (+0.45 s). That difference is inside run-to-run noise on a loaded machine.
- **The seven's own time** (`--durations 7` at the tip, `c2_witness_durations.log`): 0.409, 0.371, 0.347, 0.307, 0.307, 0.257 and 0.255 s, summing to 2.253 s.
- **Partition:** `partition(discover(), 6)`, imported read-only from `evals/statespec_shards.py`, is identical at base and tip: 153 modules, races in shard 1 and `test_governed_handoff` in shard 6. The base was a `git archive` of `packages/spine/tests` read through `SPINE_TESTS_ROOT`, since removed. The races module is not in `HEAVY`, so its size does not move the partition.
- **Shard 1's likely growth** is about 2.3 s on this machine. I did not measure shard 1's whole wall.

## The landing paragraph, drafted
This unit cures residual E-27 in 0127's governed emergency handoff (investigator 4703's plan v2, door 4699 SAFE, PR-156). Four store guards read `clock_timestamp()` before the row locks they wait on. So a stamp, or a "not after now" check, could use a reading older than what the lock's holder committed. The organ's own `_uncertain` hit this: behind a named human's claim, the attempt guard wrote a false, absorbing `manual_required/clock_uncertain`.

**The cure:**
- The attempt, outbox and permit guards, and the episode guard's INSERT branch, each read the clock again after their locks.
- The outbox guard's claimed branch and the permit guard lock the campus's tenant row before that re-read and before the budget. The lock order is unchanged.
- `_uncertain`, signature kept, reads its attempt's immutable episode under PRE(t) and takes ROWS(ep) before its write, as its siblings do.

**The witnesses.** Seven new witnesses were red on the base's product bytes, each at its named assertion with no ERROR:
- the false reason (W1);
- the false refusal `eh_clock_uncertain` (W2);
- stamps 1.9–10.1 ms before the commits they waited behind (W3, W3b, W4, W6);
- the lock cycle in which `_uncertain` got 55P03 (W5).

All seven are green on the cure. Each hunk's sabotage turns exactly its own witness red. W3's sabotage (the tenant lock and the re-read placed before the epoch's locks) turns it red through a lock-order inversion, where the locker gets 55P03, not through its stamp.

**The organ's own race is evidence, not a test** (10 trials per tree, "k false of n run, m not run"):
- 0 of 10 on the cure;
- 0 of 10 with (a) reverted;
- 0 of 10 with (b) reverted;
- 10 of 10 with both reverted.

**What (b) costs.** The uncertainty write now waits behind any other ROWS holder on the campus. A 55P03 after its 250 ms loses the `callback_error` mark, which D recovers by lookup after the 10 s lease, as for every sibling.

**What remains, all fixture-only and each a stale stamp:**
- the waits after each re-read that the plan lists;
- the false refusal at the budget's cap edge, claimed by reading (about 70 s of real wait needed);
- five misplacements no witness bites, for the door to check by reading.

E-32, the human claim's after-trigger stamp, is its own residual and not this unit's.

## What I did not do, and where I departed from the plan or this brief
1. **Hunk (b)'s read order.** The brief says `_uncertain` "first reads the attempt's episode … and then takes `_pre` and `_rows`". I placed the read after `_pre` and before `_rows`. That way `assert_session_tenant` and the timeouts come before the tenant-scoped read: the tenancy module's docstring asks that of every set-computing read, and every sibling takes `_pre` first. The SELECT takes no row lock, so the lock order is the same either way. W5, P-W2 and all modules are green. If the literal order is wanted, it is a two-line move.
2. **Apparatus beyond the plan's list.**
   - Added: `_watching` (a connection plus cleanup), `_claim_race` (W1/W2's shared schedule), `_stamp_race` (W3/W4's), `_at`, `_refusal`, `_permit_on`, and the constants `_E27_CLAIM_WRITE` and `_E27_HEADS`.
   - Borrowed fixtures as class attributes: `_row`, `_prepare`, `_claim`, `_permit`, `_app`, `_discover`, `_distinct_owner_artifact`.
   - H is imported locally inside methods, as the module already does elsewhere.
3. **W1's waiter** is the fixture's own literal statement, the one `_execution_uncertain` runs (`… SET uncertainty_cause='callback_error' …`). The investigator's core used the parameterized form. W1's docstring carries the plan's A2 sentence exactly.
4. **The σ for W1, W2, W4 and W6** restore each hunk's base text whole, comments included, rather than deleting only the statements. The behaviour is the same.
5. **Extra work not asked for:** `sigma_W3r`, and the `test_tenancy_guard` run.
6. **Pre-runs not kept:** before committing I ran the seven once uncommitted on commit 1's content (7 FAILs) and once on commit 2's (7 ok). I deleted those two logs as working files. The kept logs are the runs on the committed trees.
7. **Not-run trials:** for a not-run trial, `false_clock_uncertain` would be `null`. None occurred.
8. **Not done:** no push, no pull request, no landing. I did not run the races module whole at commit 1, which was not asked. P5/E-32 is untouched, and nothing went into `eh_budget`.

## What I could not verify
- CI's Python 3.12. I ran locally on Python 3.14.3 with psycopg 3.3.4.
- The false refusal at the cap's edge (by reading only), and the five unbitten misplacements (the door's to check).
- Reach in the product for W3, W4 and W5.
- The "40 of 40" in W1's docstring is the investigator's figure, carried exactly as A2 requires. I did not re-measure it.
- Shard 1's whole wall time.
- **A volume that disappeared:** `4b1df2342…` was present before my runs and is absent after. `spine-intake-test-pg-4696`, which was running at my start, is also gone. My commands named only `spine-intake-test-pg-4717` (through `db_util`'s `docker rm -f -v`), so I believe the other agent removed it with its own container. I cannot establish that.

## Revert
- `git revert --no-edit d1af7320` alone leaves commit 1's tree: the seven witnesses red exactly as in `c1_witnesses.log`, and nothing else red. The last point is by reading: every other module was green on those product bytes at the base.
- `git revert --no-edit 2f44eb37` alone removes the witnesses and leaves the cure unwitnessed. Nothing goes red (by reading; not run).
- `git revert --no-edit d1af7320 2f44eb37` restores `ca85a7df`'s bytes.

## Closure
- **Container absent:** `docker ps -a --filter name=spine-intake-test-pg-4717` printed nothing.
- **Volumes by id:** `volumes-new.txt` is empty. The one that disappeared is covered under "What I could not verify".
- **No process or port left:** `pgrep` exit 1; `lsof -iTCP:10218` exit 1.
- **Worktree:** clean at `d1af7320` (0 porcelain lines), branch `claude/gh-e27-cure-4717`, not pushed. W2 is untouched at `ca85a7df`, clean.
- **What remains under `S/4717/`:**
  - the scripts: `e27_w1p_evidence.py`, `patch.py`, `shards.py`;
  - `seven.txt`;
  - `c1_witnesses.log`, `c2_witnesses.log`, `c2_witness_durations.log`;
  - `sigma_{W1,W2,W3,W3b,W3r,W4,W5,W6}.{diff,log}`;
  - `w1p_*` (four valid trees plus the labelled invalid run);
  - `base_races.log`, `c2_module_*.log`, `c2_archmap_check.log`;
  - `shards_{base,tip}.json`;
  - `volumes-{before,after,new}.txt`.
- **Last clock read:** 08:01:59 IST.
