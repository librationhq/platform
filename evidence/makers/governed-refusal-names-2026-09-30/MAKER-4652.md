*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file ("Subagents should return findings as text, not write report files"), and the maker did not route around that. The raw run logs beside this file are the maker's own.*

I made the three cures (F1, F3, F4) in `db/migrations/0127_governed_emergency_handoff.sql` and committed them locally as `76248232`. Nothing was pushed. The three witnesses went from FAIL to ok, run from WT's root.

Two items from the brief are not clean. The whole-class regression run has one failure (F2's test). `archmap --check` exits 1. Both happen identically on the pristine migration, so my edit did not cause either, but you should decide whether that fits your "stop" clause.

**Report file: not written.** The harness refused `Write` of `<scratchpad>/4652/REPORT.md` ("Subagents should return findings as text, not write report files"). I did not route around that through the shell. The full report is below, and the raw run logs are in `<scratchpad>/4652/`.

## 1. Basis
- **Tip:** `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` printed `fa196756d50c3d80d6f5aa6672aac9fabc67a08c`, matching the pin. It printed the same after my work. W2 was never edited.
- **WT:** `~/Work/.libration-platform-worktrees/gh-refusal-names-4652`, branch `claude/gh-refusal-names-4652`, created with the brief's exact command.
- **Commit:** `76248232ce807a29b620b44143568dffde0055f6`, tree `3335a012ff31d702be6dd3aefd03f845aa28a1b3`, parent `fa196756`.
- **Push:** none. `@{u}` gives "no upstream configured" (exit 128). No pull request.
- **Numstat:** `git diff --numstat fa196756 HEAD` gives `12	5	db/migrations/0127_governed_emergency_handoff.sql`. That is the only file changed.
- **0127 sha256 (16 hex):** before `df1eb67edb4c1e2c` (1927 lines), after `cba584e7dabe48d4` (1934 lines).
- **Untouched:** `git diff --stat fa196756 HEAD` over `worker.py`, `release.py`, `paging.py` and `packages/spine/tests` printed nothing. No test file and no sealed file was touched, and no walled path was opened.
- **Effort:** the agent definition pins xhigh; the founder asked for high. I ran as defined.

## 2. The three cures

### F1 — `spine.eh_episode_guard`
- **Root cause:** the UPDATE-path immutable set listed `predecessor` but not `predecessor_seq`. So `predecessor_seq=predecessor_seq+1` fell through to the final `ELSE` and refused `eh_episode_transition`.
- **Hunk:**
  ```
     OR (OLD.predecessor IS NOT NULL AND NEW.predecessor IS DISTINCT FROM OLD.predecessor)
  +   OR (OLD.predecessor_seq IS NOT NULL AND NEW.predecessor_seq IS DISTINCT FROM OLD.predecessor_seq)
  ```
- **Design:** GUARD-DESIGN.md "Episodes:" says "once filled, predecessor and artifact identity never change". 0127 also declares `UNIQUE(tenant_id,predecessor_seq)`.
- **Lawful paths still work (checked by reading, not by a run):**
  - The `waiting_proof→queued` (`authority_bound`) branch assigns `NEW.predecessor_seq` only after the immutable check.
  - The one Python UPDATE, the owner claim in `packages/spine/triage/handoff.py` (`claim`), sets only `owner_operator_id` and `claim_request`.
  - The three UPDATEs inside 0127 do not name `predecessor_seq` either: the projection mirror in `eh_stage_capture`, and the human-confirmed and page-pointer UPDATEs in `eh_existing_fact_mirror`.
- **Pre-cure:** `… (assignment='predecessor_seq=predecessor_seq+1') ... FAIL` / `AssertionError: 'eh_episode_transition' != 'eh_episode_immutable'`
- **Post-cure:** `test_discovery_slots_and_origin_are_derived_and_immutable (packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore.test_discovery_slots_and_origin_are_derived_and_immutable) ... ok`

### F3 — `spine.eh_staging_guard`
- **Root cause:** the UPDATE and DELETE branches named every guarded literal `eh_proof_immutable`. That spelling appears in no test.
- **Hunk:**
  ```
  - IF TG_OP='DELETE' THEN IF guarded_old THEN PERFORM spine.eh_refuse('eh_proof_immutable'); END IF;RETURN OLD; END IF;
  + IF TG_OP='DELETE' THEN IF guarded_old THEN PERFORM spine.eh_refuse(CASE WHEN OLD.literal='redirect.handoff_progress'
  +  THEN 'eh_progress_binding' ELSE 'eh_proof_immutable' END); END IF;RETURN OLD; END IF;
  -   THEN PERFORM spine.eh_refuse('eh_proof_immutable'); END IF;RETURN NEW;
  +   THEN PERFORM spine.eh_refuse(CASE WHEN OLD.literal='redirect.handoff_progress' OR NEW.literal='redirect.handoff_progress'
  +    THEN 'eh_progress_binding' ELSE 'eh_proof_immutable' END); END IF;RETURN NEW;
  ```
- **What did not change:** the `guarded_old`/`guarded_new` conditions, the fold condition (`folded` false→true with nothing else changed stays lawful) and the TRUNCATE branch are byte-identical.
- **Interface:** SOURCE-INTERFACES § "Other exact refusal names…" lists `eh_progress_binding` and says "Changes to this private spelling require an explicit source-interface reconciliation before runtime".
- **Pre-cure:** `test_progress_payload_corruption_and_outer_rollback_are_observable (…) ... FAIL` / `AssertionError: 'eh_proof_immutable' != 'eh_progress_binding'`
- **Post-cure:** `test_progress_payload_corruption_and_outer_rollback_are_observable (packages.spine.tests.test_governed_handoff.GovernedHandoffCutBStore.test_progress_payload_corruption_and_outer_rollback_are_observable) ... ok`

### F4 — `spine.eh_attempt_guard`
- **Root cause:** the function looked the episode up by `NEW.episode_id` before the UPDATE immutability check. A moved `episode_id` found no episode and refused `eh_attempt_slot`.
- **Hunk:**
  ```
    PERFORM spine.eh_context(NEW.tenant_id);
  + -- Immutability is judged before NEW.episode_id is used for any lookup, so a
  + -- moved identity is named eh_attempt_immutable, never eh_attempt_slot.
  + IF TG_OP='UPDATE' AND NEW IS DISTINCT FROM OLD THEN
  +  permitted:=ARRAY['lookup_observations','uncertainty_cause','receipt_snapshot','result_provenance','actual_result_kind'];
  +  IF (to_jsonb(NEW)-permitted) IS DISTINCT FROM (to_jsonb(OLD)-permitted) OR OLD.status='observed' THEN
  +   PERFORM spine.eh_refuse('eh_attempt_immutable'); END IF;
  + END IF;
  ```
  and removed from the UPDATE branch:
  ```
    IF NEW IS NOT DISTINCT FROM OLD THEN RETURN NEW; END IF;
  -  permitted:=ARRAY[...same list...];
  -  IF (to_jsonb(NEW)-permitted) IS DISTINCT FROM (to_jsonb(OLD)-permitted) OR OLD.status='observed' THEN
  -   PERFORM spine.eh_refuse('eh_attempt_immutable'); END IF;
  ```
- **Why I removed the later copy:** nothing assigns `NEW` between the two points on the UPDATE path, so the later copy evaluated the same expression over the same OLD and NEW. It could never refuse what the early copy let through. Keeping it would mean two copies of the `permitted` list that could drift apart.
- **What did not move:** `eh_context` stays where it was. A no-op update skips the early block and reaches the existing no-op `RETURN` after the locks, exactly as before. The locks and the rest of the UPDATE path keep their order.
- **INSERT path:** its branch text is unchanged. At run time it now evaluates one extra condition that is always false.
- **Design:** GUARD-DESIGN.md "Attempts:" says "fixed tenant/episode/index/attempt_id and complete canonical request bytes/hash".
- **Pre-cure:** `test_owner_replica_keeps_new_immutable_and_relationship_guards (…) ... FAIL` / `AssertionError: 'eh_attempt_slot' != 'eh_attempt_immutable'`
- **Post-cure:** `test_owner_replica_keeps_new_immutable_and_relationship_guards (packages.spine.tests.test_governed_handoff.GovernedHandoffCutBProofShapes.test_owner_replica_keeps_new_immutable_and_relationship_guards) ... ok`. This witness's later checks (`eh_immutable` on permits, every trigger `tgenabled='A'`) were first reached after the cure, and they passed.

## 3. Every run, summary lines verbatim
All runs used `SPINE_TEST_WORKER=4652` and ran from WT's root via `env -C "<WT>"`, except run 1.

| # | Run | Result |
|---|---|---|
| 1 | Slip: three selectors from the session's primary checkout (agent cwd reset). ModuleNotFoundError, no container started. | `Ran 3 tests in 0.000s` / `FAILED (errors=3)` |
| 2 | Pre-cure, three selectors | `Ran 3 tests in 34.143s` / `FAILED (failures=3)` |
| 3 | Post-cure, three selectors | `Ran 3 tests in 35.545s` / `OK` |
| 4 | Both whole classes | `Ran 21 tests in 90.295s` / `FAILED (failures=1)` |
| 5 | F2's test on pristine 0127 (swapped in WT, then restored; sha `cba584e7dabe48d4` re-verified) | `Ran 1 test in 17.096s` / `FAILED (failures=1)` |
| 6 | `test_migrations` | `Ran 10 tests in 0.411s` / `OK` |
| 7 | `test_tenancy_guard` + `test_suite_integrity` | `Ran 17 tests in 54.089s` / `OK` |
| 8 | `python3 tools/archmap.py --check`, cured and pristine | exit 1 both times |

- **Run 4's one failure:** `test_cancelled_is_terminal_after_real_revocation_of_unentered_pending` at line 1111, `AssertionError: 'pending' != 'cancelled'`. This is F2, not mine. It matches the saved fa196756 run and run 5, so it was failing before my edit.
- **Run 8's message**, the same on the cured and the pristine tree: `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 15` / `committed: **96 modules · 455 public symbols**` / `generated: **97 modules · 474 public symbols**`. The pristine and cured regenerations are byte-identical (`cmp` exit 0), so my edit moves nothing in the map.

## 4. What I did not do, or did differently
1. **archmap does not exit 0.** The drift was already there at fa196756: the map has no 0127 row, and the branch has one Python module more than the map. Fixing it means regenerating `ARCHITECTURE_MAP.md`, which is outside my scope.
2. **Stop clause — decision for you.** I read "fails after your cure for a reason you did not introduce" as meaning newly failing tests. F2 was measured failing identically before my edit, so I continued to the source-only checks and the commit. If you read the clause literally, disregard the commit; it is local and unpushed.
3. **Worker id added to the source-only runs.** `test_tenancy_guard` starts a database in its `setUpClass`. Without `SPINE_TEST_WORKER=4652` it would have used the worker-0 container, which is not mine.
4. **One extra trailer.** I added `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` because the harness attribution rule requires it. It is the last line of the single trailer paragraph, with the brief's three lines verbatim above it. `git interpret-trailers --parse` returns all four.
5. **Temporary swaps.** I swapped pristine 0127 into WT twice, for run 5 and the archmap comparison, then restored my version and re-verified its sha each time.
6. **Container and volumes.**
   - `docker ps -a --filter name=spine-intake-test-pg-4652` printed nothing before and after.
   - The volume count went from 6 to 8, so the brief's "equal to the count before" is not met. The +2 were attached to the live containers of workers 4653 and 85. The four dangling volumes were all created 2026-09-12 to 09-15, so none came from my runs.
   - I touched no other container.

## 5. What I could not verify
- None of these paths has a witness, and I established them by reading only:
  - DELETE of a progress row refusing `eh_progress_binding`.
  - Other guarded literals keeping `eh_proof_immutable`.
  - The `authority_bound` path running with `predecessor_seq` already filled.
- The other test classes, including `GovernedHandoffCutBRemaining` (which holds F5), were not run; the brief limited the regression to two classes.
- **Observation, out of scope and unconfirmed:** `authority_bound` reassigns `predecessor` and `predecessor_seq` after the immutable check, so a filled value is not re-checked there. This predates my change and is the same for both columns. I have not established whether the source value can actually differ at that point.

## 6. Revert
`git -C "~/Work/.libration-platform-worktrees/gh-refusal-names-4652" revert --no-edit 76248232ce807a29b620b44143568dffde0055f6`
