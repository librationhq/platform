*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

DOOR 4670 — independent review of maker 4664's unit: the 0127 amendments U1–U4 and the U5 investigation (PR-117). Branch `claude/gh-0127-amendments-4664`, tip `0c8a6c3874acf9402d095b574e99a67ea2d499b3`.

**Where this report is.** The harness tells sub-agents not to write report files, and I have no file-writing tool. As the brief allows when the write is refused, the whole report is below. I did not route around the refusal. My scratch logs are in `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4670/`: `base-new7.log`, `head-module.log`, `head-others.log`, `test.diff`, `refuse-*.txt`, `wt-ignored-{before,after}.txt`, and the `base/` scratch tree.

**Who ran this.** I am door 4670, running on Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined, as the brief says to note.

## Pre-flight
- `git -C <WT> rev-parse HEAD` → `0c8a6c3874acf9402d095b574e99a67ea2d499b3`.
- `git -C <WT> status --porcelain` → empty (exit 0).
- `docker info` → server `29.8.1`.
- My container `spine-intake-test-pg-4670` was absent before the first run.
- 7 volumes existed before the first run (`docker volume ls -q | wc -l`).
- Read before writing: THE_HANDOFF §3.17, §3.18, §8 and §8.8, all in WT.

## 1. The maker's disclosures, re-derived

### The reds
All seven new witnesses were run against the **base** migration. The brief named two places to run them: the `integrated-ce911f40` worktree or W2. Both carry the *base* test module, which lacks the new witnesses. So I built a scratch tree instead:
- `git -C <WT> archive d5ddb3f4 packages db | tar -x -C scratchpad/4670/base`;
- then HEAD's test module copied over the base one.
- The scratch 0127 sha256 is `5325bca19fdcd7da…`, equal to `git show d5ddb3f4:…0127… | shasum -a 256`.
- The copied test module's sha256 is `09e9f20229297eff…`, equal to WT's.
- Nothing was written in any worktree.

Run 12:46:51Z–12:48:07Z (`base-new7.log`): `Ran 7 tests in 75.450s` / `FAILED (failures=2, errors=3)`.

- **U1** `…History.test_fake_wall_clock_before_db_entry_still_binds_a_lawful_receipt` → `ERROR`.
  - Error: `psycopg.errors.CheckViolation: eh_observation_binding`, raised at `PL/pgSQL function spine.eh_receipt(...) line 31 at PERFORM` from `spine.eh_attempt_guard() line 113 at assignment`.
  - `eh_receipt` starts at base line 988. Its line 31 is base 0127:1018, the `THEN PERFORM spine.eh_refuse('eh_observation_binding')` of the IF that holds `OR decided<entered`.
  - So the red is at the named refusal.
- **U2**, two positive witnesses → `ERROR`: `CheckViolation: eh_episode_transition` at `spine.eh_episode_guard() line 156 at PERFORM`.
  - The function starts at line 759, so its line 156 is base 0127:914: `ELSIF NEW.manual_reason IS DISTINCT FROM reason THEN PERFORM spine.eh_refuse('eh_episode_transition')`. That is the named refusal.
  - U2's opposite witness → `FAIL`: `AssertionError: Error not raised`. At base the false `artifact_missing` was admitted.
- **U3** → `FAIL`: `AssertionError: 'claimed' != 'reconcile'`, at test line 2287, the first "owed" assertion.
- **U4**, both witnesses → `ok` at base. This matches "witness-only, no product change".

The maker's own logs agree line for line: `u1-red.log`, `u2-red.log` (`Ran 3 tests in 40.755s`), `u3-red.log` (`Ran 1 test in 30.088s` / `FAILED (failures=1)`).

### The hunks
The whole 0127 diff is four areas: `eh_episode_guard`'s manual branch, `eh_receipt`, `eh_invalid_reason`, and `eh_outbox_guard` plus `eh_episode_mirrors` (+35 −8). Details are under items 3–5.

### The greens
All from the whole-module run at HEAD (item 7), each `... ok`.

### U5, E-8: "backend_conflict is unreachable without changing the fake" follows from the bytes
- `handoff_fake.py:42` `Lookup` carries only `status`, `receipt` and `replay`.
- `_existing` returns a bare `Lookup("conflict")` at lines 257, 260, 264, 275, 279 and 282.
- An entry that fails `canonical_entry` raises inside `_existing` (`canonical_entry` :138 raises `ValueError`; `entry.pop("backend_decided_at")` at :281 raises `KeyError`). Both are caught at :285–286 and become `conflict`.
- `lookup` returns `conflict` at :294; `accept` at :310, :318–320 and :325.
- 0127:982–988 admits `conflict` only with a `null` receipt.
- 0127:1132–1133 maps `conflict` to `outcome_unknown`. The mapping is skipped only when a confirmed or absorbing phase already has priority (0127:1129–1131, TRANSITION-CORRECTION's precedence).
- `grep -n backend_conflict 0127` → only the CHECK (:178) and `eh_progress_shape` (:1568). No derivation returns it.

### U5, E-12: "no existing reason is truthful" follows from the bytes
- The INSERT sends an unsealed proof to `waiting_proof` with a NULL reason (0127:794–796).
- Binding refuses when the proof is not `sealed` (0127:880); so does `eh_current_epoch` (0127:460).
- The loader composes `"artifact_proof_" + "refused"` at `handoff.py:500`, inside `load_authority` (:417).
- The "lawful exits" need one qualification; see A4.

### The forks
Both are real forks, not decisions. Each has options, a first and a second recommendation, and the reasoning set out; E-8 also names a rejected option. PR-121 has since decided both.

### "What I did not do" and "could not verify"
Both sections are present in the maker's report and honest. Every figure I re-derived matches:
- 0127 has 1968 lines at base and 1995 at HEAD (`wc -l`).
- Combined trigger census: 37 at both, counted with `grep -cE 'CREATE (CONSTRAINT )?TRIGGER'` over comment-stripped text.
- The module has 82 tests: 75 at base plus 7 new.

## 2. Shape
- `git diff --numstat d5ddb3f4 HEAD` → `35	8	db/migrations/0127_governed_emergency_handoff.sql` and `200	0	packages/spine/tests/test_governed_handoff.py`. Nothing else.
- `git diff --quiet d5ddb3f4 HEAD -- ARCHITECTURE_MAP.md` → exit 0, so the map did not move. `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Hunk positions against class boundaries.**
  - The hunks are `@@ -1150,6 +1150,59 @@ class GovernedHandoffCutBStore`, `@@ -1677,6 +1730,30 @@ class GovernedHandoffCutBHistory`, `@@ -2192,6 +2269,49 @@ class GovernedHandoffCutBRemaining`, `@@ -2366,6 +2486,53 @@ class GovernedHandoffCutBRemaining` and `@@ -2815,6 +2982,39 @@ class GovernedHandoffCutBFinalCases`.
  - Base class starts: Store 832, ProofShapes 1247, History 1565, Origin 1681, Remaining 2066, ExportTransport 2580, FinalCases 2709. FinalCases is the last class; the file has 3007 lines.
  - At HEAD, History spans 1618–1757 and the new method sits at 1733, before `class GovernedHandoffCutBOrigin` at 1758.
  - The new FinalCases method sits at 2985 and is followed by `test_initial_discovery_retains_active_owner…` at 3018, so it is mid-class.
  - No hunk touches the file's end.
- **No existing test line changed.** `grep -c '^-[^-]'` on the test diff → `0`.
- **No ENABLE ALWAYS added.** `git diff d5ddb3f4 HEAD -- db/ | grep -c 'ENABLE ALWAYS'` → `0`.
- **No new trigger.** Comment-stripped (`sed 's/--.*$//'`), both base and HEAD count ENABLE ALWAYS TRIGGER 37, CREATE TRIGGER 30, CREATE CONSTRAINT TRIGGER 7, CREATE POLICY 7, SECURITY DEFINER 0, GRANT 0, CREATE FUNCTION 51. Every trigger line is identical (`diff` exit 0).
- **The untouched paths are byte-identical.**
  - `git diff --quiet d5ddb3f4 HEAD -- packages/spine/triage packages/spine/worker.py packages/spine/paging.py packages/spine/tests/test_governed_handoff_races.py packages/spine/tests/test_migrations.py` → exit 0.
  - The sealed set (the twelve `tools/session.py` SEALED paths) plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `tools/session.py` and `pyproject.toml` → exit 0.

## 3. U1 (E-3) against the contract
The whole diff of `eh_receipt` is:
```
+ -- E-3 (contract §6/§7): decided_at_fake is the fake's labelled host wall
+ -- clock. It is shape- and round-trip-checked, never compared with DB time.
-  OR entered<p.reserved_at OR entered>=p.enter_before OR decided<entered
+  OR entered<p.reserved_at OR entered>=p.enter_before
```
- Everything else in the function is unchanged: `entered<p.reserved_at`, `entered>=p.enter_before`, both `eh_time` round-trips (0127:1023–1024), both RFC3339 regexes (0127:1008–1009), and `decided_at_fake = entry.backend_decided_at` (0127:1004).
- `grep -n decided` shows no other comparison of the fake's clock with DB time in 0127.
- **Red at base:** item 1.
- **Green at HEAD:** `test_fake_wall_clock_before_db_entry_still_binds_a_lawful_receipt ... ok`.
- **The incumbent receipt witnesses are all `... ok` at HEAD.** I found them with an awk over `_receipt_model(|_known(|receipt_snapshot=|decided_at_fake`:
  - `…History.test_known_history_and_recovery_are_distinct_ordered_atomic_facts`
  - `…History.test_incomplete_recovery_closure_refuses_outer_commit_and_rolls_back_outcome`
  - `…History.test_historical_known_result_after_revocation_preserves_receipt_and_no_new_permit`
  - `…SourceEdges.test_known_receipt_requires_nonnull_provenance_with_lawful_model_positive`
  - `…Remaining.test_accept_unknown_then_known_history_after_real_revoke_or_manual_confirmation`
  - `…FinalCases.test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history`
  - `…ExportTransport.test_folded_source_bound_variants_survive_real_file_transport`

## 4. U2 (E-2) against the INSERT branch
Side by side:
```
INSERT (0127:773,780–790)                                  eh_invalid_reason null-artifact branch (0127:1189–1198)
src:=spine.eh_predecessor(NEW.tenant_id,NEW.card_id);      source:=spine.eh_predecessor(e.tenant_id,e.card_id);
NEW.manual_reason:=src->>'status';                         IF source->>'status' IS DISTINCT FROM 'eligible' THEN
IF NEW.manual_reason='awaiting_fold' THEN ...NULL          RETURN CASE WHEN source->>'status'='awaiting_fold' THEN NULL ELSE source->>'status' END;
IF src->>'status'='eligible' THEN a:=(… heads join …)      a:=(… same heads join …)
CASE WHEN a.artifact_id IS NULL THEN 'artifact_missing'    CASE WHEN a.artifact_id IS NULL THEN 'artifact_missing'
 WHEN EXISTS(revocations…) THEN 'artifact_revoked'          WHEN EXISTS(revocations…) THEN 'artifact_revoked'
 WHEN a.expires_at<=moment THEN 'artifact_expired'          WHEN a.expires_at<=clock_timestamp() THEN 'artifact_expired'
 WHEN NOT eh_authority_actors(a,a.owner_operator_id) …      WHEN NOT eh_authority_actors(a,a.owner_operator_id) …
 WHEN a.mode='human_relay' THEN 'shadow_relay' ELSE NULL    WHEN a.mode='human_relay' THEN 'shadow_relay' END
```
- **Same order and the same predicates.** The only differences are the clock and the omitted `ELSE NULL`:
  - the INSERT reads `moment`, which is `clock_timestamp()` taken at trigger start; the branch reads `clock_timestamp()` directly. Both are the DB clock;
  - the branch has no `ELSE NULL`, but a CASE with no ELSE yields NULL anyway.
- **`eh_predecessor` pins the same way.** Its `pinned` is `e.predecessor`, which is NULL for an unbound episode, just as it is NULL at INSERT time.
- **The non-null path is byte-identical.** No other hunk touches `eh_invalid_reason`.
- **Callers.** `git grep eh_invalid_reason` finds three: 0127:897, :901 and :1273. Only :901, the manual branch, can reach the null branch, because attempts and outbox rows exist only for bound episodes (`eh_current_epoch` needs an artifact).
- **Green at HEAD:** all three U2 witnesses `... ok`.
- **Attack: an awaiting-fold `waiting_proof` episode is still not manualizable.**
  - The null branch returns NULL, so `ELSIF NEW.manual_reason IS DISTINCT FROM reason` (0127:914) refuses every reason except these:
    - the recoverable pair (unchanged base behaviour);
    - `clock_uncertain`, only under a real regression;
    - `ladder_exhausted`, which needs `awaiting_human`.
  - This holds by reading. No committed witness pins it: the three new U2 witnesses either fold before manualizing or only assert the pre-fold state.

## 5. U3 (the claimed→reconcile mirror) against contract §4
**(a) The mirror.**
- 0127:1517–1519: `IF box.state='pending' THEN … 'cancelled'; ELSIF box.state='claimed' THEN UPDATE … SET state='reconcile' …`.
- It is still `CREATE TRIGGER zz_eh_episode_mirrors AFTER UPDATE ON spine.emergency_handoffs FOR EACH ROW` (0127:1919).
- It is gated on the change (0127:1513–1514): `NEW.phase='manual_required' AND NEW.manual_reason NOT IN (recoverable) AND (OLD.phase IS DISTINCT FROM 'manual_required' OR OLD.manual_reason IS DISTINCT FROM NEW.manual_reason)`.
- **It cannot recurse:**
  - The outbox UPDATE fires only `eh_outbox_guard`, the outbox's `z_eh_stage_capture` and the deferred check, never an episode trigger.
  - The reconcile admission returns with `transition_snapshot` unchanged (0127:1255), so the outbox's `z_eh_stage_capture` returns at 0127:737 and writes no episode.
  - On the pending→cancelled arm, the stage capture's same-values episode UPDATE either returns at 0127:806 (`NEW IS NOT DISTINCT FROM OLD`) or leaves phase and reason unchanged, so the mirror's gate is false.

**(b) The admission.**
Before:
```
IF NEW.state='reconcile' AND OLD.state='claimed' AND e.phase='human_confirmed' AND e.recovery_pending
  AND EXISTS(… proofs … x->>'operation'='human_confirmed') THEN
```
After (0127:1252–1254):
```
IF NEW.state='reconcile' AND OLD.state='claimed' AND e.recovery_pending
  AND (e.phase='human_confirmed' OR e.phase='manual_required' AND e.manual_reason NOT IN ('adapter_missing','backend_unavailable'))
  AND EXISTS(… proofs … x->>'operation'=e.phase) THEN
```
- `AND` binds tighter than `OR`, so the `human_confirmed` half is logically identical to before.
- The admission keys on three guard-generated values: `recovery_pending`, which the episode guard derives; the phase and reason; and the episode's own staged proof. No free flag, no new column.

**(c) The manual branch.** 0127:915–919 adds `NEW.recovery_pending:=EXISTS(… oo.state IN ('claimed','reconcile'))` and `permitted_columns:=permitted_columns||ARRAY['recovery_pending']`. This is the same shape as the `human_confirmed` branch at 0127:949–951.

**(d) The invariant holds at COMMIT.** `recovery_pending ⇔ reconcile row` (0127:1730–1732) is checked by `zz_eh_exact_transition`, which is `DEFERRABLE INITIALLY DEFERRED`. The U3 witness commits its manualization inside `with self.conn.transaction()`, and the witness passing is the proof that the invariant held at commit.

**(e) Proof order.**
- The witness asserts `(new[0], new.count('manual_required')) == ('manual_required', 1)` at the manualization.
- Then the settlement delta is exactly `['recovery_completed']` with data `{'outcome':'not_seen'}`.
- That is TRANSITION-CORRECTION U6/S4c: manual_required first, then recovery_completed.

**Runs.**
- U3 witness: red at base (item 1), `... ok` at HEAD.
- Confirmation-path witnesses at HEAD, all `... ok`:
  - `test_pending_never_claimed_conflict_resolves_only_to_terminal_cancellation`;
  - all 4 `GovernedHandoffCutBHistory` tests;
  - `test_settlement_keeps_generation_then_reclaim_emits_historical_name`, `test_free_settlement_tuple_and_wrong_observation_refuse`, `test_settled_pending_backend_loss_does_not_reopen_uncertainty`, `test_old_claimant_and_old_permit_cannot_enter_settled_or_reclaimed_work`;
  - `test_accept_unknown_then_known_history_after_real_revoke_or_manual_confirmation`.

## 6. U4 (door 4655's A6 witnesses)
All four parts are covered by the two new Store methods, both `... ok` at HEAD (and at base). Each assertion counts what it claims:
- **(i)** `state == 'pending'`, and the delta is the full list `['manual_required']`.
- **(ii)** `state == 'cancelled'`, and the delta is exactly `[('manual_required','artifact_revoked')]`.
- **(iv)** `capture['proofs'] == []`, and before and after revisions both equal `new[0]['revision']`.
- **(iii)** `(cancelled, manual_required, artifact_revoked)`; the delta is exactly `['manual_required']`; and the box capture's proofs equal those staged facts.

The deltas are list equalities over `_facts`, which reads `redirect.handoff_progress` for that episode in `staging_seq` order (test :856–859). The proof counts are counted, not assumed.

## 7. Regression at HEAD
**Whole governed module**, `SPINE_TEST_WORKER=4670`, default discovery, 12:50:42Z–12:56:36Z:
- `Ran 82 tests in 352.828s` / `FAILED (failures=1)`.
- 81 ok, counted with `grep -cE '(^| )ok$'`.
- The only failure is `GovernedHandoffCutBWalking.test_cut_b_ready_folded_authority_requires_first_fake_receipt` with `AssertionError: 0 != 1 : Ready governed work needs its first durable fake receipt`. That is the intended Walking RED; no amendment could cause it.

**The other named checks:**
- `test_migrations`: `Ran 10 tests in 0.488s` / `OK`. The ALWAYS-anchor test is `TestMigrationCorpus.test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` (it asserts `104` at test_migrations.py:1714–1716). Its line: `**THE FOUNDER'S C5-10 RULING, HALF ONE:** *"`ENABLE REPLICA ... ok`.
- `test_tenancy_guard` + `test_suite_integrity`: `Ran 17 tests in 55.203s` / `OK`.
- archmap check → exit 0 (item 2).

## 8. The bypass question
- **Refusal census unchanged.** `grep -o "eh_refuse('[a-z_]*')" 0127 | sort | uniq -c` gives 26 codes with identical counts at base and HEAD (`diff` exit 0). Examples: `17 eh_episode_transition`, `13 eh_observation_binding`, `12 eh_outbox_transition`, `8 eh_recovery_consistency`, `3 eh_clock_uncertain`. No count moved:
  - U1 drops a disjunct inside an existing IF;
  - U2 replaces a RETURN;
  - U3 adds an assignment, a mirror arm and an admission condition, none of them a refusal.
- **No trigger was disabled or downgraded** (item 2).
- `git diff d5ddb3f4 HEAD -- db/ | grep -iE 'GRANT|SECURITY DEFINER'` → no output (exit 1).
- **Is U1's dropped comparison the only weakening?** In the refusal set, yes: exactly `OR decided<entered` is gone. Beyond it:
  - U3 widens one admission (claimed→reconcile), as specified and with the confirmation's evidentiary shape;
  - U2 narrows one admission (a false `artifact_missing` is refused) and widens others (true source and artifact reasons are admitted), as specified;
  - U3(c) turns one refusal into a normalization; see A2.

## 9. The commits
`git log --format='%H %s' d5ddb3f4..HEAD`:
```
0c8a6c3874acf9402d095b574e99a67ea2d499b3 test: witness the pending-row mirror's recoverable exclusion, its reason-change clause and the proof-free cancellation capture
7c622f8ccaab327bd62b056757333431104df827 fix: a claimed row under a newly absorbing manualization owes reconcile, never a silent live claim
780067e3c3d51272afc9509fb02051426e2e52a8 fix: an unbound handoff episode is manualized with the reason discovery would compute, source first then the head artifact
d20d61184506ab0b41a05d81ad60a64ae053f8d7 fix: the fake's labelled wall clock no longer refuses a lawful receipt against the DB entry time
```
- One commit per unit, in a linear parent chain from d5ddb3f4.
- Trees match the maker's report: `ae6b7c83…`, `dbd24b13…`, `b2619892…`, `c6686cff…`.
- `git interpret-trailers --parse` gives exactly three trailers on each commit:
  - `Landing-Basis: founder 2026-09-29 · PR117 0127 amendment unit under live continuation`
  - `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
  - `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`
- Each `Work manifest:` equals its commit's numstat: 3/1+24/0, 15/1+80/0, 17/6+43/0, 53/0. They sum to +35 −8 and +200 −0.

## 10. Resource closure
- `docker ps -a | grep 4670` → exit 1: my container is absent.
- Worker 4670 was the only id I used. I touched no other container.
- Volumes now: 8, each mapped to its container read-only:
  - `892c55f819e6` → 1019 (Exited);
  - `d8b0b02e6ac8` → 732 (Exited);
  - `c2decd8f9495` → 4672 (Up);
  - `d53569c12629` → 4673 (Up);
  - `7e6cf19d90f2`, `9cd26430b601`, `b68ff35d9c18` and `d79c49f514f0` have no container. All four predate my runs: the maker's closure lists them as ownerless before I started (one under a slipped id; see A5).
- **Worktree untouched.** `git status --porcelain --ignored` is identical before and after (`diff` exit 0). There are 0 new `.pyc` files: I ran with `-B` and `PYTHONDONTWRITEBYTECODE=1`. HEAD is unchanged.

## The maker's F1–F6
- **F1 confirmed.** 0127:780–781 maps `awaiting_fold` → `waiting_proof` with a NULL reason *before* the eligible block. The head is never consulted, so U2's NULL is exactly what discovery computes.
- **F2 confirmed, with one nuance.** Binding uses `coalesce(OLD.owner_operator_id,a.owner_operator_id)` (0127:883), while U2's null branch uses `a.owner_operator_id` (0127:1197). No existing witness covers it: the two disabled-owner tests use bound, `queued` episodes (`_new_episode` asserts `queued` at :872; the task-owner test asserts `queued` at :3087). The nuance is in A6.
- **F3 confirmed.** The manual branch permits only `phase`, `manual_reason` and now `recovery_pending`. Both U2 positive witnesses assert `artifact_id` is None after manualization.
- **F4 holds by reading. I could not construct a counter-sequence, so I ran none.**
  - A claim needs `OLD.state='pending'` (0127:1261) and `eh_current_epoch` (phase `queued`, not `recovery_pending`, current authority; 0127:452–463). It locks the card and episode rows first (0127:1222–1223).
  - A manualization holds the episode row lock from before its BEFORE trigger runs.
  - Every truthful absorbing reason either makes the claim refuse, or needs an authority write that conflicts with the claim's SHARE table locks. Expiry is the exception, and it serializes on the episode row lock.
  - So either the claim commits first (then the manualization's EXISTS sees `claimed` and sets P) or the claim refuses afterwards.
  - The admission is therefore usable only inside the manualizing statement. The mirror itself can meet an unadmitted claimed row, though; see A1.
- **F5: confirmed by reading.** The mirror's `FOR UPDATE OF o` already locked every outbox row at base. What is new is that a claimed row's UPDATE now enters `eh_outbox_guard`, which locks the card (0127:1222) after the episode. The worst case is a 40P01 refusal. No behaviour change otherwise.
- **F6: confirmed by reading.** On the `adapter_missing` path, 0127:905–907 refuses when a claimed or reconcile row exists or OLD is `recovery_pending`, so the new EXISTS evaluates false and the value is unchanged.

## BLOCKING
**None.**

## Advisory
- **A1. U3's mirror also fires on a projection-driven manualization, and there it is refused. By reading only; not measured.**
  - The attempt guard's clock-regression branch (0127:1154–1157) manualizes `clock_uncertain` inside the attempt's capture. `eh_stage_capture` then applies it with a real episode UPDATE (0127:747–754). That UPDATE fires `zz_eh_episode_mirrors`, but it passes through the captured-projection return (0127:821–822), so U3(c) never runs.
  - The one case with a box still `claimed`: a `not_seen` append on an expired claim (0127:1096–1097, new_state NULL). The mirror's `SET state='reconcile'` (0127:1518) meets neither admission:
    - 0127:1237–1241 fails because `outbox_state` is NULL;
    - 0127:1252–1254 fails because `e.recovery_pending` is false and the episode's own capture carries no manual_required proof.
    - It falls to `ELSE PERFORM spine.eh_refuse('eh_outbox_transition')` (0127:1306), and the whole statement aborts.
  - At base the same statement committed `clock_uncertain` and left the row `claimed` (door 4655's A5 gap).
  - Impact is limited:
    - it fails closed and no call is possible;
    - a lawful route remains: a direct episode `clock_uncertain` manualization goes through the manual branch, sets P, and is admitted;
    - it is reachable only under a DB clock regression after an episode transition later than the lease expiry (e.g. `deadline_missed`);
    - the refusal name `eh_outbox_transition` is misleading there.
  - Options for the orchestrator:
    - key the mirror's claimed arm on `NEW.recovery_pending`;
    - or route a claimed box to `reconcile` with P in the attempt guard's clock branch, as its uncertainty paths already do.
    - Either way, the C-P brief should tell the performer to manualize `clock_uncertain` on the episode before appending a `not_seen` under regression.
- **A2. U3(c) turns a refusal into a normalization.**
  - Before U3, a caller's `SET phase='manual_required', …, recovery_pending=<x>` was refused when `x` differed from OLD: the permitted-column check at 0127:962 compared only `phase` and `manual_reason`.
  - Now the caller's value is silently replaced by the derived EXISTS (0127:917–919).
  - The stored value is always derived, so this is not a free flag or a bypass. It is the `human_confirmed` branch's existing shape (0127:949–951). It is the one non-U1 place where a refusal became something else. By reading.
- **A3. The rewritten admission's `human_confirmed` half (0127:1252–1254) has no committed witness.**
  - No module test drives the confirmation route over a `claimed` row. Grepping `confirm` finds the episode-less ProofShapes test and Remaining's accept-unknown test, which reaches `reconcile` before confirming.
  - Logical identity is established by reading. The maker's scratch probe (`PROBE4664_P_CONFIRM`, same line before and after) measured it; I did not re-run it.
  - Whether a witness is owed is ruling 99's call. The module's own comment (:1466) places confirmation schedules in C.
- **A4. E-12's recorded exit is lawful for one case but rests on pre-existing behaviour for the other. Pre-existing at d5ddb3f4, outside this diff; reading only, not measured.**
  - PR-121 records that a replacement ratification "lets a `waiting_proof` episode bind to the new head". That is lawful for an episode discovered while awaiting the fold, whose `artifact_id` is NULL.
  - An episode discovered with an eligible source under the refused-proof head has that head pinned by the INSERT (0127:791–796: `artifact_id`, sha and owner). For that episode the binding branch still re-pins:
    - the immutability check (0127:813) compares only the caller's NEW;
    - `artifact_id` is in the branch's permitted columns (0127:876);
    - the branch then reassigns `NEW.artifact_id`/`artifact_sha256` from the current head (0127:886) and keeps the OLD artifact's owner (0127:887).
  - That contradicts GUARD-DESIGN:22 ("once filled, predecessor and artifact identity never change") and contract §4 ("existing episodes remain bound to the old artifact and become manual if it loses validity").
  - For the pinned case, the truthful exit is `artifact_revoked` through the non-null path (0127:1200–1201) once the replacement revokes the old head.
  - Suggest docketing the re-pin and qualifying PR-121's sentence.
- **A5. Records.**
  - Every commit's co-author trailer names `Claude Fable 5.1`, as the maker's brief dictated. The bodies name "Maker 4664, Claude Opus 5.5", and there is no harness Opus attribution line. This is the same class as door 4655's A7.
  - The maker's census "CREATE TRIGGER 37" is true only as `CREATE (CONSTRAINT )?TRIGGER` (30+7); its definition is unstated (law 2).
  - The maker's closure volume id `79c49f51…` matches no volume. The ownerless volume is `d79c49f514f0`: a truncation slip (§3.18).
- **A6. F2's residual is milder than recorded.**
  - PR-121 records a claimed-then-disabled owner as "neither binds nor manualizes".
  - By reading, another active operator can still claim the episode: the owner branch admits a claim when the current owner is inactive (0127:855). Binding then uses the new claimant (0127:883, :887).
  - So a human exit exists. Not measured.

## Could not verify
- A1's refusal at runtime: it needs a DB clock regression, and there is no lawful way to make one without a clock override. It rests on reading.
- A4's re-pin at runtime, and A6's re-claim exit at runtime: reading only.
- F4 under two live connections: I could not construct a counter-sequence, so none was run. F5's lock edge was not run concurrently.
- E-8 and E-12 behaviour at runtime: reading only, as the maker's was.
- The second half of the doctrine's signal test for the U4 and U2-opposite witnesses: that no end-to-end test already refuses the same sabotage. Neither the maker nor I ran end-to-end tests. I did not re-run the maker's sabotages, which the brief did not name.
- The maker's statement that W2 moved to `f5c4a84d`: I did not open W2.
- The maker's confirmation probe: not re-run (A3).

SAFE
