*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file ("Subagents should return findings as text, not write report files"), and the maker did not route around that. The raw run logs beside this file are the maker's own.*

# MAKER 4653: the invalid-authority cancellation mirror in 0127

**The report file was not written.** The harness refused the Write to `<scratchpad>/4653/REPORT.md` with the message "Subagents should return findings as text, not write report files". This message is the report. The raw run logs are in `<scratchpad>/4653/` (run1 to run9 `.log`, `commit-msg.txt`, `archmap-*.md`).

## Headline
- **Mirror built and committed locally.** Commit `750a522e768d3975ead7ca82f928c08f2182282b`, tree `3b955555fd19a4b820bac1c303b51df378901500`, branch `claude/gh-cancel-mirror-4653`. Nothing was pushed (`@{u}`: "no upstream configured").
- **Witness 2 is green.** `test_public_cancelled_and_reclaimed_rails_preserve_identity_privacy_and_read_purity` went from FAIL to ok.
- **Witness 1 is not green.**
  - `test_cancelled_is_terminal_after_real_revocation_of_unentered_pending` now passes its mirror assertion (line 1111, `cancelled`) and its two `eh_outbox_transition` refusals (lines 1112 to 1114).
  - It still fails at line 1115. The expected refusal was `eh_permit_claim`; the actual one is `eh_entry_authority`.
  - This is a separate defect that was already there and was hidden by the earlier failure. It is in `spine.eh_permit_guard`, which my change does not touch.
- I committed anyway, under your rule "Only a failure your change caused stops you". This is a judgment call against the literal precondition "once your two witnesses are green", and the commit body says so. A separate cure for `eh_permit_guard` is needed; I did not build it (see "Needs dispatch").

## Basis
- The first command, `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD`, printed `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`.
- At the end, W2 printed the same sha and `status --short | wc -l` printed `0`. W2 was never edited.
- WT is `~/Work/.libration-platform-worktrees/gh-cancel-mirror-4653`, created by the brief's exact command.
- Before edits: tree `698de449119a42604fb25a664e1735996ac9e517`, working tree clean.
- Docker `29.8.1`. My container was absent. Volume baseline `7`, taken at 15:21:28 IST.

## Changed files
`git -C "<WT>" diff --numstat fa196756 HEAD`:
```
29	0	db/migrations/0127_governed_emergency_handoff.sql
4	1	packages/spine/tests/test_migrations.py
```

sha256 (first 16 hex), before and after:

| File | Before | After |
|---|---|---|
| `0127_governed_emergency_handoff.sql` | df1eb67edb4c1e2c | fe1721dd28e8b9c1 |
| `test_migrations.py` | a83afab68df37de4 | 32ac0f8fd6748363 |
| `worker.py` | 9a4c1f9fcf5ac11b | 9a4c1f9fcf5ac11b |
| `release.py` | 56bc74e3fd2b54e7 | 56bc74e3fd2b54e7 |
| `paging.py` | 48f60d0db8489b60 | 48f60d0db8489b60 |

`worker.py`, `release.py` and `paging.py` are byte-identical before and after.

## Root cause
- The episode's `manual_required` transition, made by `spine.eh_episode_guard`'s `ELSIF NEW.phase='manual_required'` branch, produces its proof and mirrors nothing onto the outbox.
- Before this change, the only producer of pending-to-cancelled was `spine.eh_existing_fact_mirror`, and it runs on human confirmation only.
- So after a real revoke plus the direct source UPDATE, the unentered row stayed `pending`.
- The contract row satisfied (`governed-handoff-CONTRACT-4650.md` §4, the `pending` row): "human confirmation or invalid authority before any possible call→cancelled".

## Hunks
**0127, after `eh_existing_fact_mirror`:** a 10-line comment, which ends with the `ponytail:` line naming the limit, then:
```sql
CREATE FUNCTION spine.eh_episode_mirrors() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE box spine.emergency_handoff_outbox;
BEGIN
 IF NEW.phase='manual_required' AND NEW.manual_reason NOT IN ('adapter_missing','backend_unavailable')
  AND (OLD.phase IS DISTINCT FROM 'manual_required' OR OLD.manual_reason IS DISTINCT FROM NEW.manual_reason) THEN
  FOR box IN SELECT o.* FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a USING(tenant_id,attempt_id)
    WHERE a.tenant_id=NEW.tenant_id AND a.episode_id=NEW.episode_id ORDER BY o.attempt_id FOR UPDATE OF o LOOP
   IF box.state='pending' THEN UPDATE spine.emergency_handoff_outbox SET state='cancelled' WHERE tenant_id=box.tenant_id AND attempt_id=box.attempt_id; END IF;
  END LOOP;
 END IF;
 RETURN NULL;
END $$;
```

**0127, after the `zz_eh_exact_transition` declaration on `emergency_handoffs`:** a 3-line comment on name order, then:
```sql
CREATE TRIGGER zz_eh_episode_mirrors AFTER UPDATE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_mirrors();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER zz_eh_episode_mirrors;
```

**`test_migrations.py`:** the anchor integer `103` becomes `104`, with a 3-line dated comment beside it:
```
# Re-measured 2026-09-29 (maker 4653 / 0127 cancel mirror): 104 =
# the docstring's PR83 103 (now history) plus one ALWAYS for
# zz_eh_episode_mirrors. ENABLE RLS stays 63.
```
Nothing else in any test changed. The docstring and `_WEAKENING`'s prose still say 103; the brief forbade editing them.

**Why this trigger order is right:**
- `zz_eh_episode_mirrors` sorts after `z_eh_stage_capture` in byte order (`_` is 0x5F, `z` is 0x7A).
- So the source's `manual_required` proof is staged before its mirror runs. Staging order then matches revision order, as in the confirmation mirror.
- It sorts before `zz_eh_exact_transition`, which is deferred and so checks both rows at commit anyway.

## BEFORE vs AFTER: your reading is confirmed by experiment
- I temporarily put the same loop inside `eh_episode_guard`'s `manual_required` branch and ran witness 1 alone (`run2-before-experiment.log`). The result:
  - `ERROR`
  - `psycopg.errors.TriggeredDataChangeViolation: tuple to be updated was already modified by an operation triggered by the current command`
  - `HINT:  Consider using an AFTER trigger instead of a BEFORE trigger to propagate changes to other rows.`
  - `Ran 1 test in 17.804s` / `FAILED (errors=1)`
- I reverted with `git checkout -- <file>`, and the sha returned to df1eb67edb4c1e2c before the real cure was made.

## Runs
Every run was from WT's root, using worker 4653. Summary lines are verbatim.

**How the tests were launched.**
- The command shape is `SPINE_TEST_WORKER=4653 python3 -B <scratch>/4653/inwt.py "<WT>" unittest -v …`.
- The Bash tool resets the working directory between calls, and a `cd` is barred inside a chain. So a 16-line helper (`inwt.py`) does `os.chdir(WT)` and then runs the module, as `python3 -B -m unittest` would from WT's root.
- It prints `cwd=<WT>` first, and a failed chdir raises before anything runs.
- This is the one deviation in command shape.

| Run | What | Result |
|---|---|---|
| run1 | Both witnesses, untouched tree (pre-cure) | Both FAIL; `Ran 2 tests in 33.797s` / `FAILED (failures=2)` |
| run3 | `test_migrations` after the cure, before the anchor update | `Ran 10 tests in 0.434s` / `FAILED (failures=1)` |
| run4 | `test_migrations` after the anchor update | `Ran 10 tests in 0.424s` / `OK` |
| run5 | Both witnesses, post-cure | witness 1 FAIL at line 1115, witness 2 ok; `Ran 2 tests in 44.957s` / `FAILED (failures=1)` |
| run6 | Whole module | `Ran 74 tests in 322.445s` / `FAILED (failures=5)` |
| run7 | `test_migrations` on final bytes | `Ran 10 tests in 0.418s` / `OK` |
| run8 | Whole module on final bytes | `Ran 74 tests in 305.804s` / `FAILED (failures=5)`; 64 `... ok` lines |
| run9 | `test_tenancy_guard` + `test_suite_integrity` | `Ran 17 tests in 48.100s` / `OK` |

- **run1, pre-cure red.** The two FAIL lines:
  - `FAIL: test_cancelled_is_terminal_after_real_revocation_of_unentered_pending` with `AssertionError: 'pending' != 'cancelled'` (line 1111)
  - `FAIL: test_public_cancelled_and_reclaimed_rails_preserve_identity_privacy_and_read_purity`, where the tuple differs at element 2, `'pending'` against `'cancelled'`
- **Anchor re-measurement.** run3's own assertion printed `AssertionError: 104 != 103 : the ENABLE ALWAYS TRIGGER anchor moved.` The re-measured anchor is 104.
- **run5.** Witness 1 failed with `AssertionError: 'eh_entry_authority' != 'eh_permit_claim'`. Witness 2 printed `... ok`.
- **Why run8 exists.** After run6, I made a comment-only rewording in 0127. I then re-ran the whole module (run8) so that the final committed bytes are the ones tested.
- **The five run8 failures:**
  - Maker 4652's three: discovery-slots subTest `predecessor_seq=predecessor_seq+1`, progress-payload corruption, and owner-replica. Their assertion texts and refusal sites are identical to the saved `stderr.txt` (`eh_episode_guard() line 196`, `eh_staging_guard() line 19`, `eh_attempt_guard() line 10`).
  - My witness 1 at line 1115: `eh_permit_guard() line 9 at assignment` calls `eh_current_epoch … line 35`.
  - `GovernedHandoffCutBWalking.test_cut_b_ready_folded_authority_requires_first_fake_receipt` failed with `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt` (line 733). Its printed worker result shows `receipt_count: 0`. This is the intended Cut-B red.
  - `GovernedHandoffCutBExportTransport.test_folded_source_bound_variants_survive_real_file_transport` printed `... ok`.
- **Whether my change could have caused them.**
  - The three 4652 failures are byte-identical to the run that predates my change, and they fail inside functions I did not touch.
  - The Walking failure is a missing Cut C performer: zero receipts, and no handoff dispatch in the worker result.
  - The line-1115 failure is decided before any read of the outbox row. `eh_permit_guard` computes the epoch (line 9) before it reads or locks the outbox (lines 10 and 11). Pending or cancelled, the refusal would be the same.
- **`python3 tools/archmap.py --check` exits 1. This was already so at the tip and is not established as mine to cure.**
  - I ran it on a `git archive` extract of fa196756 in scratch. It fails with the same first difference: `committed: **96 modules · 455 public symbols**` against `generated: **97 modules · 474 public symbols**`.
  - The committed map has 126 migrations; 0127 is absent entirely.
  - Contrary to the brief, the map is also generated from migrations. The only difference between the tip's regeneration and mine is the 0127 row's `CREATE TRIGGER` count going from 29 to 30, and the Total going from 89 to 90.
  - `ARCHITECTURE_MAP.md` itself is unchanged.

## Interactions
- **Recursion.** The trigger is keyed on the OLD-to-NEW change. `z_eh_stage_capture`'s same-values episode UPDATE fires it with OLD = NEW, so it does nothing. Both witnesses complete, and there is no stack-depth error.
- **A manual transition caused elsewhere.**
  - Through the attempt path, the module does exercise it. In `test_pending_never_claimed_conflict_resolves_only_to_terminal_cancellation`, the conflict observation makes the episode `manual_required`/`outcome_unknown`. `a_eh_attempt_mirrors` has already set the row to `reconcile` before `z_eh_stage_capture` updates the episode, so my loop finds no pending row. The later explicit cancel changes only `recovery_pending`, so the condition is false. The test is ok.
  - A transition caused by an outbox cancellation is **not exercised by any module test**. All three explicit cancellations run while the episode is already manual. It is established by reasoning only: the nested episode UPDATE fires after the outbox row has been written as `cancelled`.
- **Other absorbing reasons.**
  - `outcome_unknown`: the row is `reconcile`, so it is a no-op.
  - `ladder_exhausted`: it requires the last contact to be observed, so no pending row can coexist.
  - `clock_uncertain`: not in the module at all, so not exercised. By reading, the attempt clock path would cancel a pending row, and `eh_validate_capture`'s not_seen rule accepts a cancelled row at the current revision.
- **No test expects a pending row to survive an absorbing transition.** Every direct absorbing UPDATE in the module (lines 1109, 1840, 2097, 2178, 2361, 2500, 2517, 2865) is ok in run8, or is an expected-refusal context. The only test asserting that a row stays pending uses `backend_unavailable`, which is excluded, and it is ok.
- **One changed behaviour.** In `test_disabled_ratifier_preserves_distinct_active_owner_and_allows_safe_manual_cancellation`, the explicit `SET state='cancelled'` after the episode UPDATE is now a no-op: the outbox guard returns early because NEW is not distinct from OLD. Its facts still read `['manual_required']` and the test is ok.
- **Privileges.** Witness 2 runs the episode UPDATE under `spine_app`, and its `_app` asserts the current user. It passes. No GRANT and no SECURITY DEFINER were added.
- **Deferred `zz_eh_exact_transition`.** Both witnesses' transactions committed through validation for the episode row and the outbox row. Witness 2 then read the rows back through the public wire unchanged.

## Named limits and what I did not do
- **Not mirrored:** a `claimed` row under invalid authority. The contract says it must become reconcile. Reconcile rows are left untouched. This is out of scope per the brief, marked with `ponytail:` in the SQL, and needs a source-first witness.
- **Not cured:** `eh_permit_guard`'s check order (see "Needs dispatch").
- **Not changed:** the `test_migrations` docstring and `_WEAKENING`'s prose, which still say 103.
- **Not regenerated:** `ARCHITECTURE_MAP.md`.
- **Tenancy and integrity run:** I ran them with `SPINE_TEST_WORKER=4653`. The brief's command had no worker id, which would have used and `rm -f -v`'d the unowned container `spine-intake-test-pg`.
- **Commit trailers:** exactly as the brief gives them. The harness's attribution reminder asked for a `Co-Authored-By: Claude Opus 5.5` line; I left it out to keep the trailer paragraph exact, and the commit body names "Maker 4653, Claude Opus 5.5".

## Needs dispatch (not mine)
- `spine.eh_permit_guard` evaluates `eh_current_epoch` (authority) before the outbox claim state. So a permit on a cancelled row under revoked authority refuses `eh_entry_authority` instead of `eh_permit_claim`.
- A candidate cure: refuse `eh_permit_claim` when an unlocked pre-read of the outbox state is not `claimed`, before the epoch. It can only add refusals, and it leaves lock order unchanged.
- Its witness is witness 1, line 1115.

## Closure and revert
- `docker ps -a --filter name=spine-intake-test-pg-4653` printed nothing. `docker volume ls -q | wc -l` printed `7`, equal to the baseline.
- None of the 7 volumes is mine:
  - four are dangling and were created between 2026-09-12 and 2026-09-15;
  - the others belong to pg-85, created 09:53:34Z today by another worker, pg-1019 and pg-732.
- To revert: `git -C "~/Work/.libration-platform-worktrees/gh-cancel-mirror-4653" revert --no-edit 750a522e768d3975ead7ca82f928c08f2182282b`

Cost: 9 test invocations (two whole-module runs of about 5 minutes each), one reverted experiment, no agents spawned.

---

*Second hand-back, saved verbatim by the orchestrator from the maker's message (the harness again refused the maker's file write).*

# MAKER 4653, second hand-back: F2b, the permit guard names the missing claim first

The report is this message; the harness refuses report files. Raw logs for this part are `run10` to `run14` in `<scratchpad>/4653/`.

## Result
- **F2b is cured.** It is a second local commit, `3789d0353e2d87ae3c5dc2641313a05f3d35c2e2`, tree `8a26a0d04103b06009f46851bb8249d535000073`, whose parent is `750a522e768d3975ead7ca82f928c08f2182282b`.
- It is on branch `claude/gh-cancel-mirror-4653` in WT `~/Work/.libration-platform-worktrees/gh-cancel-mirror-4653`.
- Nothing was pushed: `@{u}` printed "no upstream configured".
- W2 is still at `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`.
- **Witness 1 is now ok**, and so are the other two `eh_permit_claim` witnesses.
- **The whole module has the four expected failures:** maker 4652's three and the intended Walking red.

## Pre-cure red, on HEAD 750a522e (run10)
- `test_cancelled_is_terminal_after_real_revocation_of_unentered_pending (…) ... FAIL`
- The failing line is line 1115, with `AssertionError: 'eh_entry_authority' != 'eh_permit_claim'`.
- `Ran 1 test in 16.563s` / `FAILED (failures=1)`

## The hunk
In `spine.eh_permit_guard` only. `git diff --numstat 750a522e HEAD` is `5	0	db/migrations/0127_governed_emergency_handoff.sql`.
```sql
  IF a.attempt_id IS NULL THEN PERFORM spine.eh_refuse('eh_permit_claim'); END IF;
+ -- Claim before authority (GUARD-DESIGN Permits). Unlocked pre-read: it can only
+ -- ADD a refusal; the lock order (authority tables before rows) is unchanged and
+ -- the locked check below stays authoritative. A missing row refuses too.
+ IF (SELECT state FROM spine.emergency_handoff_outbox WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id)
+   IS DISTINCT FROM 'claimed' THEN PERFORM spine.eh_refuse('eh_permit_claim'); END IF;
  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);
```
- There is no new trigger, and no test was edited.
- Before touching anything, I checked every other refusal expectation in the module on a `_permit` call. None expects `eh_entry_authority` from a row that is not claimed. Every positive permit path claims first.

## Runs after the cure
All were run from WT's root with worker 4653, through the same `inwt.py` chdir runner as before. Summary lines are verbatim.

| Run | What | Result |
|---|---|---|
| run11 | Witness 1 and the other two `eh_permit_claim` witnesses, one invocation | all three `... ok`; `Ran 3 tests in 33.350s` / `OK` |
| run12 | Whole module | `Ran 74 tests in 303.345s` / `FAILED (failures=4)`; 65 `... ok` lines |
| run13 | `test_migrations` (the 104 anchor holds) | `Ran 10 tests in 0.438s` / `OK` |
| run14 | `test_tenancy_guard` + `test_suite_integrity`, worker 4653 | `Ran 17 tests in 51.970s` / `OK` |

**run11, the three witnesses:**
- `GovernedHandoffCutBStore.test_cancelled_is_terminal_after_real_revocation_of_unentered_pending`
- `GovernedHandoffCutBStore.test_permit_requires_current_claim_and_derives_time_settings_generation`
- `GovernedHandoffCutBRemaining.test_all_seven_tenant_writers_have_reachable_scope_opposites`

**run12, the four failures.** Each has the same refusal site and assertion as the saved pre-change output:
- `test_owner_replica_keeps_new_immutable_and_relationship_guards`: `eh_attempt_guard() line 10`, `AssertionError: 'eh_attempt_slot' != 'eh_attempt_immutable'`
- `test_discovery_slots_and_origin_are_derived_and_immutable (assignment='predecessor_seq=predecessor_seq+1')`: `eh_episode_guard() line 196`, `AssertionError: 'eh_episode_transition' != 'eh_episode_immutable'`
- `test_progress_payload_corruption_and_outer_rollback_are_observable`: `eh_staging_guard() line 19`, `AssertionError: 'eh_proof_immutable' != 'eh_progress_binding'`
- `test_cut_b_ready_folded_authority_requires_first_fake_receipt`: `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`

**Also ok in run12:**
- `test_cancelled_is_terminal_after_real_revocation_of_unentered_pending`
- `test_public_cancelled_and_reclaimed_rails_preserve_identity_privacy_and_read_purity`
- `test_folded_source_bound_variants_survive_real_file_transport`

## Hashes, sha256 first 16 hex
| File | Before F2b | After F2b |
|---|---|---|
| `db/migrations/0127_governed_emergency_handoff.sql` | fe1721dd28e8b9c1 | 974c90e4b76e4e9f |
| `packages/spine/tests/test_migrations.py` | 32ac0f8fd6748363 | 32ac0f8fd6748363 (unchanged) |
| `packages/spine/worker.py` | 9a4c1f9fcf5ac11b | 9a4c1f9fcf5ac11b |
| `packages/spine/triage/release.py` | 56bc74e3fd2b54e7 | 56bc74e3fd2b54e7 |
| `packages/spine/paging.py` | 48f60d0db8489b60 | 48f60d0db8489b60 |

`git diff --numstat fa196756 HEAD` for both commits together:
```
34	0	db/migrations/0127_governed_emergency_handoff.sql
4	1	packages/spine/tests/test_migrations.py
```

## Commit
- Subject: `fix: name the missing claim before the authority epoch when a permit is requested`.
- The body names F2b and "Maker 4653, Claude Opus 5.5".
- `Work manifest:` is `5	0	db/migrations/0127_governed_emergency_handoff.sql`.
- It ends with the same three trailer lines, as one paragraph with no blank line inside it.

## What I could not verify
- **The basis citations.** I checked GUARD-DESIGN myself. `governed-handoff-cut-b-4650-r2/GUARD-DESIGN.md`, in its Permits bullet, lists "requires the current claimed outbox generation" before "supported current epoch". I did not open SOURCE-INTERFACES; that ordering is your citation, not my check.
- **The race.** That the unlocked pre-read can only add a refusal is established by reasoning, not by any concurrent run. A row read as `claimed` still goes through the unchanged locked check, and a row read as anything else is refused. No run exercises a concurrent pending-to-claimed flip.
- **`tools/archmap.py --check`.** Not re-run for F2b. It fails at the tip already and that is yours. This change adds no `CREATE TRIGGER`, policy, `CHECK`, RLS or `GRANT` statement, so it does not touch any column of the map's migrations table.

## Revert
To revert this commit only: `git -C "~/Work/.libration-platform-worktrees/gh-cancel-mirror-4653" revert --no-edit 3789d0353e2d87ae3c5dc2641313a05f3d35c2e2`

To revert both commits: revert `3789d0353e2d87ae3c5dc2641313a05f3d35c2e2`, then `750a522e768d3975ead7ca82f928c08f2182282b`.

## Closure
- `docker ps -a --filter name=spine-intake-test-pg-4653 --format '{{.ID}}'` printed nothing.
- The volume count was 9 before run10, while other workers were active, and is 6 at 15:54:15 IST. None of the 6 is mine:
  - four are dangling, created 2026-09-12 to 2026-09-15;
  - two belong to the stopped containers `spine-intake-test-pg-1019` and `spine-intake-test-pg-732`.
- No other container was touched.

## Cost
Five invocations: one pre-cure, one for the three witnesses, the whole module once (about 5 minutes), `test_migrations`, and tenancy plus integrity. No agents were spawned.
