*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

MAKER 4664 REPORT: the 0127 amendment unit (PR-117). E-3, E-2 on both sides, the claimed→reconcile mirror, door 4655's four A6 witnesses. E-8 and E-12 investigated.

**About this report.** The harness refused my write to `…/scratchpad/4664/REPORT.md` ("Subagents should return findings as text, not write report files"). As the brief requires, the whole report is here and I did not work around the refusal. I am maker 4664 (Claude Opus 5.5). My agent definition pins extra-high effort; the founder asked for high. I ran as defined, as the brief says to note.

## Outcome in brief
- **Four local commits** on `claude/gh-0127-amendments-4664`, based on `d5ddb3f4`. Tip `0c8a6c3874acf9402d095b574e99a67ea2d499b3`. Nothing pushed, no pull request.
- **Every witness was red on the untouched migration first, then green after its cure.**
- **Final module run:** 82 tests, 81 ok, 1 FAIL. The one failure is the intended Walking RED.
- **Other checks:** `test_migrations`, `test_tenancy_guard`, `test_suite_integrity` and `archmap --check` are all green.
- **E-8 and E-12:** neither can be given a truthful reason without the frozen fake or a new CHECK reason. Both are written as forks below.
- **One design collision you need to decide:** U2 conflicts with plan v2's A7/SR-2 prediction (finding F1).

## Basis
- `git -C "<W2>" rev-parse HEAD` → `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`. This matched the pin.
- `git -C "<W2>" worktree add "~/Work/.libration-platform-worktrees/gh-0127-amendments-4664" -b claude/gh-0127-amendments-4664 d5ddb3f4…` →
  - `Preparing worktree (new branch 'claude/gh-0127-amendments-4664')`
  - `HEAD is now at d5ddb3f4 test: the replay-format witness's bound leaves a 2.7e-5 false-red tail`
- **W2 moved while I worked.** It is now `f5c4a84d` (the commit is dated 2026-09-29 17:53:21 +0530: "test: the access-matrix total and the closed literal table meet 0127's eight tables and three literals"). I did not move it and never edited W2.
  - That commit touches only `ARCHITECTURE.md` and `test_access_matrix.py`, so it is disjoint from my two files.
  - `git merge-tree --write-tree f5c4a84d 0c8a6c38` → exit 0. This wrote tree objects to the shared object store; no ref changed.
  - `git -C W2 status --short | wc -l` → 0.
- **Environment:** `docker info` → `29.8.1`. Worker 4664, container `spine-intake-test-pg-4664`, port 5501+4664 = **10165**. My container was absent before I started. There were 7 Docker volumes before my first run.

## Files changed (branch `d5ddb3f4..0c8a6c38`)
| file | before (sha256, 16 hex / lines) | after (sha256, 16 hex / lines) | numstat |
|---|---|---|---|
| `db/migrations/0127_governed_emergency_handoff.sql` | `5325bca19fdcd7da` / 1968 | `62cf1dce03550cff` / 1995 | +35 −8 |
| `packages/spine/tests/test_governed_handoff.py` | `a59c043529bd25df` / 3007 | `09e9f20229297eff` / 3207 | +200 −0 |

- **No other file changed.** `git diff --quiet d5ddb3f4 HEAD -- handoff_fake.py worker.py release.py paging.py console_api.py handoff.py` → exit 0.
- **Witness placement.** All new methods sit inside existing classes, never at the file's end. The diff hunks start at old lines 1150 (Store), 1677 (History), 2192 and 2366 (Remaining) and 2815 (FinalCases).
- **Census, 0127 comment-stripped, at `d5ddb3f4` and at HEAD alike:** ALWAYS 37, CREATE TRIGGER 37, CREATE POLICY 7, SECURITY DEFINER 0, GRANT 0.
- A grep of the diff for GRANT, SECURITY DEFINER, DISABLE, REPLICA, BYPASS, SET ROLE, ENABLE ALWAYS, CREATE TRIGGER, DROP or OR REPLACE found nothing (exit 1).

## U1: E-3. Commit `d20d61184506ab0b41a05d81ad60a64ae053f8d7`, tree `ae6b7c8340cbecad5d77b4a37501f071e12526fd`
**The rule.** Contract §6: "All authority/lease/cap decisions use PostgreSQL clock_timestamp(), never worker `now`, a caller timestamp, fake backend wall clock or transaction-start now()". Contract §7: "Fake wall-clock timestamps are labeled as such and never used for authorization or deadline compliance."

**The change.** In `spine.eh_receipt` I removed ` OR decided<entered`. Two comment lines above the IF say why. These checks all stay:
- `entered<p.reserved_at` and `entered>=p.enter_before`;
- both `eh_time` round-trips;
- both RFC3339 regexes;
- `decided_at_fake` equal to `entry.backend_decided_at`.

The numstat is +3 −1.

**Witness:** `GovernedHandoffCutBHistory.test_fake_wall_clock_before_db_entry_still_binds_a_lawful_receipt`.
- It takes `_receipt_model(... 'accepted')`, moves `decided_at_fake`, `accepted_at_fake` and `backend_decided_at` to `entry_at_db` minus 1 second, and recomputes the hash.
- `_known` as `spine_app` must then leave the attempt `observed`/`accepted`, the outbox `observed`, and one governed contact fact.

**Red.** `... ERROR`, `psycopg.errors.CheckViolation: eh_observation_binding` / `PL/pgSQL function spine.eh_receipt(...) line 31 at PERFORM` / `PL/pgSQL function spine.eh_attempt_guard() line 113 at assignment` / `Ran 1 test in 16.279s` / `FAILED (errors=1)`. The red is an ERROR, not a FAIL: the refusal raises at the `_known` statement itself.

**Green.** Run on the whole History class plus the other receipt witnesses (`SourceEdges…lawful_model_positive`, `Remaining…after_real_revoke_or_manual_confirmation`, `FinalCases…claimed_task_owner…`): `Ran 7 tests in 67.108s` / `OK`.

## U2: E-2 on both sides. Commit `780067e3c3d51272afc9509fb02051426e2e52a8`, tree `dbd24b131710f90624fa89ac48cf5d8c04544bc3`
**The change.** In `spine.eh_invalid_reason`, the single line `IF a.artifact_id IS NULL THEN RETURN 'artifact_missing'; END IF;` becomes a block (+15 −1). For a null artifact it now works out what the discovery INSERT would compute, in the INSERT's order:
1. **Source first.** Take the status from `spine.eh_predecessor`. `awaiting_fold` returns NULL. Any other status that is not `eligible` is returned as the reason.
2. **Then the head artifact**, via the INSERT's heads join:
   - no head → `artifact_missing`;
   - revoked → `artifact_revoked`;
   - expired → `artifact_expired`;
   - `eh_authority_actors(a,a.owner_operator_id)` false → `owner_unavailable`;
   - `human_relay` → `shadow_relay`;
   - otherwise NULL.

Every branch for a non-null artifact is byte-identical.

**Witnesses:**
- `GovernedHandoffCutBFinalCases.test_waiting_proof_stage_quarantined_after_discovery_is_manualized_with_its_true_reason`. The episode is discovered as `waiting_proof` with a null artifact. The module's quarantine-marker recipe is then applied to its stage. The UPDATE to `quarantined_predecessor` must be admitted, with one `manual_required` proof and no attempt or outbox row.
- `GovernedHandoffCutBRemaining.test_waiting_proof_whose_source_seals_under_a_revoked_head_is_manualized_as_revoked`. The episode is `waiting_proof`, the head is revoked through the route, then the fold runs. The UPDATE to `artifact_revoked` must be admitted, with one proof and no attempt.
- `GovernedHandoffCutBRemaining.test_waiting_proof_under_a_valid_sealed_head_is_never_manualized_as_artifact_missing`. This is the opposite case, and I added it beyond the brief's list: a false `artifact_missing` must refuse `eh_episode_transition`.
- The first two share a new helper method in Remaining, `_waiting_proof_episode`.

**Red** (`Ran 3 tests in 40.755s` / `FAILED (failures=1, errors=2)`):
- the two true-reason updates: `psycopg.errors.CheckViolation: eh_episode_transition` at `spine.eh_episode_guard() line 156`, which is the `ELSIF NEW.manual_reason IS DISTINCT FROM reason` refusal;
- the opposite: `AssertionError: Error not raised`, because the false reason was admitted.

**Green.** Whole FinalCases and Remaining classes: `Ran 16 tests in 59.606s` / `OK`.

**"Pending-row mirror unchanged."** I read this as: U2 does not modify `eh_episode_mirrors`, and the witnessed episodes have no outbox rows. That interpretation is mine.

## U3: the claimed→reconcile mirror. Commit `7c622f8ccaab327bd62b056757333431104df827`, tree `b2619892ee44d2419a28a0bf536e00b87c33c52e`
**The rule.** Contract §4, cancelled row: "Never calls; if an earlier possible entry exists it must be reconcile instead."

**The change** (+17 −6):
- **(a) `eh_episode_mirrors`** gains `ELSIF box.state='claimed' THEN … SET state='reconcile'`. Its ponytail ceiling comment is replaced, because this unit removes that ceiling.
- **(b) `eh_outbox_guard`'s claimed→reconcile admission** changes:
  - Before: `e.phase='human_confirmed' AND e.recovery_pending AND EXISTS(proof op='human_confirmed')`.
  - After: `e.recovery_pending AND (e.phase='human_confirmed' OR e.phase='manual_required' AND e.manual_reason NOT IN ('adapter_missing','backend_unavailable')) AND EXISTS(proof x->>'operation'=e.phase)`.
  - For `human_confirmed` this is logically identical to before.
- **(c) `eh_episode_guard`'s `manual_required` branch** now sets `NEW.recovery_pending:=EXISTS(claimed/reconcile row)`, exactly as the `human_confirmed` branch does. `recovery_pending` is added to that branch's permitted columns.

No new trigger. The ALWAYS anchor stays at 104.

**Witness:** `GovernedHandoffCutBRemaining.test_claimed_row_under_newly_absorbing_manualization_owes_reconcile_then_settles_cancelled`.
- `_prepared_claim`, a real revocation through the route, then the direct `artifact_revoked` manualization.
- Expected at that point: the row is `reconcile`; `recovery_pending` is true; there is exactly one `manual_required` proof; the claimant and generation are kept; no new permit or contact.
- Then, after lease expiry, a locked `not_seen` and `state='cancelled'`.
- Expected finally: `cancelled`; the delta is exactly `['recovery_completed']` with `{'outcome':'not_seen'}`; `recovery_pending` is false; and a later claim refuses `eh_outbox_transition`.
- This follows the proof order in TRANSITION-CORRECTION U6/S4c: `manual_required` first, then `recovery_completed`.

**Red.** `AssertionError: 'claimed' != 'reconcile'` / `Ran 1 test in 30.088s` / `FAILED (failures=1)`.

**Green.** `Ran 1 test in 32.670s` / `OK`.

**Each part is necessary.** I ran scratch sabotages and restored the file each time; the restored sha256 was `62cf1dce03550cff…` both times.
- Admission limited to confirmation only → `CheckViolation: eh_outbox_transition` / `FAILED (errors=1)`.
- No `recovery_pending` assignment → `CheckViolation: eh_outbox_transition` / `FAILED (errors=1)`.

**Confirmation path, byte-identical in behaviour.** My scratch probe `probe4664.py` claims a row, then POSTs `/handoff-confirmed`. Before U3 (the committed U2 file) and after U3, it printed the same line: `PROBE4664_P_CONFIRM {"status": 200, "outbox_state": "reconcile", "claimant_kept": true, "episode": ["human_confirmed", null, true], "delta_ops": ["human_confirmed"]}`.

**Module mid-run** after U3: `Ran 80 tests in 358.534s` / `FAILED (failures=1)`. The one failure is the Walking RED.

## U4: door 4655's A6 witnesses. Commit `0c8a6c3874acf9402d095b574e99a67ea2d499b3`, tree `c6686cff6e7e755a407c7693f5f2d0228f22e916`
This commit is witness-only (+53 −0 in the test module).

- **`GovernedHandoffCutBStore.test_recoverable_manual_keeps_pending_and_a_later_absorbing_reason_cancels_it_proof_free`** covers three of door 4655's items:
  - (i) a pending row stays `pending` under a direct `adapter_missing` manualization, with one proof;
  - (ii) after a real revocation, changing the reason to `artifact_revoked` cancels the row, with exactly one proof, `('manual_required','artifact_revoked')`;
  - (iv) the cancelled row's capture has `proofs == []`, and its before and after revisions both equal that proof's revision.
- **`GovernedHandoffCutBStore.test_outbox_cancellation_while_queued_carries_the_one_manual_required_proof`** covers (iii): after a real revocation, the outbox's own cancellation while the episode is `queued` gives `cancelled` / `manual_required` / `artifact_revoked`. There is exactly one new fact, and it equals the outbox capture's proofs.

**Green on this branch.** `Ran 2 tests in 17.046s` / `OK`.

**Sabotages** (scratch, each restored; restored sha256 `62cf1dce03550cff…`):
| sabotage | test that reds | result |
|---|---|---|
| u4a: `adapter_missing` dropped from the mirror's recoverable list | (i) | ERROR `CheckViolation: eh_outbox_transition` (the guard itself refuses) |
| u4b: reason-change clause dropped | (ii) | FAIL `'pending' != 'cancelled'` |
| u4c: outbox guard re-proves an already-manual episode | (ii)/(iv) | FAIL, two `manual_required` proofs |
| u4d: outbox guard never manualizes | (iii) | FAIL `('cancelled', 'queued', None) != ('cancelled', 'manual_required', 'artifact_revoked')` |

**Whole module under a sabotage.** Only the new witness refused each one (the Walking RED fails regardless):
- u4b: `Ran 82 tests in 306.456s` / `FAILED (failures=2)`.
- u4a: `Ran 82 tests in 309.211s` / `FAILED (failures=1, errors=1)`.

I ran this for the governed module only, not for other modules or the end-to-end tests.

## Final runs (all from WT, `SPINE_TEST_WORKER=4664`)
- **Whole governed module**, default discovery, 12:16:13Z–12:21:23Z: `Ran 82 tests in 309.042s` / `FAILED (failures=1)`. The one failure is `GovernedHandoffCutBWalking.test_cut_b_ready_folded_authority_requires_first_fake_receipt` with `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`, the intended RED. 81 ok. The count is 75 at base plus 7 new.
- **`packages.spine.tests.test_migrations`:** `Ran 10 tests in 0.389s` / `OK`. The anchor of 104 holds.
- **`test_tenancy_guard` + `test_suite_integrity`:** `Ran 17 tests in 46.977s` / `OK`.
- **`python3 tools/archmap.py --check`:** exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. The map did not move; I added no CREATE TRIGGER, POLICY or CHECK.

## U5: investigation only, no code

### E-8: can `backend_conflict` become truthfully reachable without changing the frozen fake?
**Answer: no.**

The evidence:
1. **The fake returns no distinguishing signal.** `handoff_fake.py:Lookup` (line 42) carries only `status`, `receipt` and `replay`. `GovernedHandoffFake._existing` (lines 249–286) returns a bare `Lookup("conflict")` with no receipt for every inconsistency:
   - a different request hash (257);
   - non-canonical request bytes (260);
   - a wrong receipt key set (264);
   - a hash, store, request or identity mismatch (275);
   - an `accepted_at_fake` mismatch (279);
   - a `backend_decided_at` mismatch (282);
   - and the E-8 case itself: stored entry metadata that fails `canonical_entry` (283, caught at 285–286).
   `lookup` (288) also returns bare `conflict` on bad arguments (294). `accept` (305) does the same on the caller's own invalid payload (310) and on a canonical-byte mismatch (325). So a receipt missing its first-entry evidence looks identical to a payload conflict or a corrupted history.
2. **The fake never hands the performer a receipt without that evidence.** Any receipt it returns has passed `canonical_entry`, so the SQL side never sees an "accepted receipt missing this evidence" from this fake.
3. **The SQL side has no field to carry the distinction.** `spine.eh_observation` (0127:980) takes a closed key set, and `kind` is one of accepted/refused/not_seen/unavailable/conflict, with a null receipt for conflict. `eh_attempt_guard` maps every `conflict`, from lookup or accept, to `outcome_unknown` (0127:1132–1133). That matches TRANSITION-CORRECTION U3 and its priority (3): "new actual backend conflict sets manual_required/outcome_unknown".
4. **Today no path in 0127 reaches `backend_conflict`.** A caller who sets it falls to `eh_episode_guard`'s `NEW.manual_reason IS DISTINCT FROM reason` refusal, and `eh_invalid_reason` never returns it.
5. **The performer should not read the SQLite file itself.** That would bypass the backend interface, and contract §7 gives file inspection to the witnesses.

**Fork (yours or the root's; the contract appendix and PR-115 name `backend_conflict`):**
- **First recommendation: record the reading, change nothing.** Under the frozen fake, a stored receipt that lacks entry evidence can only be observed as `conflict`, and 0127 records it as the absorbing `outcome_unknown`: reconcile, recovery owed, no new call, same-ID recovery only. `backend_conflict` stays in the CHECK vocabulary but is unreachable in this unit, and that is disclosed.
  - Reasoning: the two reasons have identical safety consequences. Both are absorbing manual states with no call. `outcome_unknown` guesses no compliance result, which is the appendix's stated intent.
  - Cost: it amends PR-115's adoption. That is why it is not my call.
- **Second recommendation: a narrow change to the frozen fake.** Add a distinct status or detail for "stored receipt fails its own entry evidence". Add a matching closed observation kind or `result_kind` in 0127 that maps it to `backend_conflict`.
  - This unfreezes contract §7's frozen module. It also widens GUARD-DESIGN's closed observation vocabulary, and the fake's race tests would need updating.
- **Rejected: the performer inspecting the fake's storage.**

### E-12: a `waiting_proof` episode with an eligible source whose head artifact proof is `refused`. Is any existing reason truthful?
**Answer: no.**

1. **Discovery itself gives no reason.** The INSERT sends an unsealed head proof to `waiting_proof` with a NULL reason (0127:795). After U2, `eh_invalid_reason` gives NULL for this case too, which is consistent. For a queued episode, the non-null branch has no proof check.
2. **Binding and entry refuse.** Binding refuses on `eh_artifact_proof(a)<>'sealed'` (0127:880), and `eh_current_epoch` refuses entry the same way (0127:460).
3. **Each candidate reason asserts something false:**
   - `artifact_missing` asserts there is no head (INSERT; contract §4, "Missing artifact means nullable owner and status unassigned"), but a head exists. Using it would be the same class of false reason U2 just cured.
   - `artifact_revoked` asserts a named human revocation (`eh_revocation_prepare`) that never happened.
   - `artifact_expired`, `owner_unavailable`, `shadow_relay` and `release_changed` each assert a different specific fact.
   - `backend_conflict` involves no backend at all.
4. **The product already names this case separately:** `triage/handoff.py:load_authority` fails with `artifact_proof_refused` (line 500), distinct from `artifact_head_changed` and `artifact_already_revoked`.
5. **Lawful human exits exist, by reading:**
   - A named replacement ratification works: `eh_artifact_prepare` only requires `replaces_artifact_id` to equal the head, and `eh_artifact_record` revokes the old head in the same transaction.
   - A `waiting_proof` episode then binds to the new head once its proof seals, because the binding branch reads the current head.
   - A queued episode still bound to the old artifact then truthfully reads `artifact_revoked`.
   - The incumbent `handoff-confirmed` route also works.

**Fork:**
- **First recommendation: accept the finite behaviour.** The episode is not nominated, is visible in the read with `proof_status=refused`, and is paged once `first_due_at` passes. Record the two exits above. Plan v2's §3.4 `held.drift` label stays approximate for the queued case.
- **Second recommendation: a contract amendment adding a closed reason**, for example `artifact_proof_refused` to match the loader's existing code. It would go in the CHECK list, `eh_progress_shape`'s reason list, and both derivations. That needs your or the root's word, because the CHECK list is the contract's vocabulary.

## Findings for the orchestrator (not built by me)
- **F1: U2 against plan v2's A7/SR-2 (a design collision).** The brief's explicit rule "`awaiting_fold` yields NULL" means that after U2, a `waiting_proof` episode whose stage still awaits the fold cannot be manualized even when the tenant has no head. Plan v2 §3.3/A7 and SR-2 predict that pass 2a manualizes exactly this case as `artifact_missing` in the same beat (journey 1's fire card at BEAT 4).
  - Under U2 that card instead stays `waiting_proof` until the fold. It becomes `artifact_missing` only on a later beat, or it is confirmed straight from `waiting_proof`.
  - C-W3(a) and C-W29 are unaffected when the fold precedes discovery, because the INSERT then computes `artifact_missing` itself.
  - Options: keep U2 and correct A7/SR-2, or add one CASE arm returning `artifact_missing` for `awaiting_fold` with no head. The second departs from "what discovery computes". Neither is my call.
- **F2: the owner in U2's exact INSERT derivation.** Take a `waiting_proof` episode that a human claimed (the claim route admits unassigned episodes), whose claimant is later disabled. The binding branch refuses it (task owner inactive), but `eh_invalid_reason` returns NULL because it checks the artifact's owner, as the INSERT does. The episode can neither bind nor be manualized.
  - The one-token alternative uses the binding branch's own derivation: `eh_authority_actors(a,coalesce(e.owner_operator_id,a.owner_operator_id))`.
  - Not built, because the brief said "exactly as the INSERT". There is no witness.
- **F3: residual in U2.** A manualized unbound episode keeps `artifact_id` NULL even when its reason names the head, such as `artifact_revoked`. The manual branch permits only phase and reason.
- **F4: the scope of U3's admission.** Like the confirmation admission, it keys on the episode's latest episode-source capture carrying a proof named for the phase. By my reading of the guards, a claimed row with `recovery_pending` true under an absorbing manual state exists only inside the manualizing statement: claiming requires `queued`, and the mirror runs in the same statement. That rests on reading; no adversarial measurement was made.
- **F5: door 4655's A4 lock edge now also covers claimed rows.** A bare manual UPDATE locks the card after the episode row. I did not run this concurrently.
- **F6: door 4655's A8 / PR-110.** The explicit acceptance path's `adapter_missing` UPDATE now also passes through the new `recovery_pending` assignment. It evaluates false there (no attempt), so by reading the behaviour is unchanged. I did not run the acceptance (brief).

## What the brief asked that I did not do, and why
- **Did not write REPORT.md.** The harness refused the write (above).
- **No push and no pull request**, as the brief says.
- **No end-to-end or full-oracle sabotage measurement.** Signal was measured inside the governed module only.
- **U2 has no expired, owner-unavailable or shadow-relay witnesses.** They were not asked for, and expiry cannot be built without a clock override.
- **Where I went beyond the brief:** I added the U2 opposite witness and the U3 confirmation probe.

## Could not verify
- Anything outside the governed module under sabotage.
- Concurrency: the A4 edge and U3 under two live connections.
- Any E-8 or E-12 behaviour at runtime. Both answers rest on reading the code.
- The brief's other makers' branches, which I did not read.

## Revert
`git -C "~/Work/.libration-platform-worktrees/gh-0127-amendments-4664" revert --no-edit 0c8a6c38 7c622f8c 780067e3 d20d6118`

The branch is local only. Removing the worktree or branch is the orchestrator's decision.

## Branch
- `claude/gh-0127-amendments-4664` at `0c8a6c3874acf9402d095b574e99a67ea2d499b3`. Not pushed: `@{u}` → `fatal: no upstream configured for branch 'claude/gh-0127-amendments-4664'`.
- Every commit's parsed trailers are exactly:
  - `Landing-Basis: founder 2026-09-29 · PR117 0127 amendment unit under live continuation`
  - `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
  - `Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>`

## Closure
- **My container:** `spine-intake-test-pg-4664` is absent after every run.
- **Docker volumes:** 7 before, 8 now. I listed their owners read-only and touched none:
  - `7a07b659…` belongs to `spine-intake-test-pg-4663` (Up);
  - `d1d3b18c…` belongs to `spine-intake-test-pg-4667` (Up);
  - `892c55f8…` belongs to `spine-intake-test-pg-1019` (Exited, 2 weeks);
  - `d8b0b02e…` belongs to `spine-intake-test-pg-732` (Exited, 2 weeks);
  - `7e6cf19d…`, `9cd26430…`, `b68ff35d…` and `79c49f51…` have no container.
  - The extra volume belongs to another worker, not me.
- **WT state:** `git status --short` is empty.
- **Walls:** I opened no walled path. I read the contract, TRANSITION-CORRECTION, GUARD-DESIGN, PRESUMED_RULINGS PR-109/112/113/115/117, door 4655's report and C-PLAN-v2 as briefed.

Files are in /private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4664/:
- u1-red.log, u1-green.log
- u2-red.log, u2-green.log
- u3-red.log, u3-green-witness.log, u3-module.log, u3-probe-confirm-before.log, u3-probe-confirm-after.log
- sab-*.log, sabmod-*.log
- final-module.log, final-migrations.log, final-tenancy-integrity.log, final-archmap.log
- probe4664.py, sabotage.py
- msg-u1.txt … msg-u4.txt
