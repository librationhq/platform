*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# REVIEW 4647 — send type-lock PLAN 4648

## Verdict

**READY WITH CONDITIONS for a bounded implementation brief, after the contracts below are incorporated.** The proposed connected cure is engineering under enacted ruling 77 and ruling 100. A persisted case representation of an existing valid immutable approval need not invent a new human approval. No demonstrated source collision requires a founder decision for that mechanical representation. Real-data inventory, upgrade execution and real sends remain explicitly unauthorized by this review.

The plan is not yet precise enough to hand a maker only “notice → token → delivery locks.” It must specify the typed pass identity across phases, per-delivery lifecycle/binding checks, no new post-execution/pre-projection failure hole, durable release for malformed legacy epochs, and serialized historical materialization. These are implementation requirements, not broad AC-2 completion or a product SAFE verdict.

Read the entire 139-line PLAN 4648. Independent source is the unchanged `~/.codex/worktrees/records-part14/Libration AI Platform` at `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, clean `codex/entrance-resolve-road`. Maker used `25dc69f71d4402d7a98899a92683f7039a46b3bd` in another checkout; this review does not claim that checkout's identity or a fetched main. Relevant source here supports the call graph and findings below. T0 off-cliff read-only review; proposed code is T2/T3 sending/authority/proof work. No agents, runtime, database, installs, providers, security probes, held verifier work, branch or source edits. Only this report was written. Previous orientation/pin checks remain applicable to this same unchanged source; their exact outputs are repeated at the end.

## 1. Authority and ordinary approval mint

`RULINGS_2026-09-24.md:601–627` ruling 77 selected amendment-first followed by type-check integration as engineering. Its rejected alternative was the opposite sequence, not a permanent prohibition on a minter. The “interest” sentence says the hand thought a minter unnecessary; it is not the selected promise. `ARCHITECTURE.md:534–565` now names claim_for_send/proceed_to_wire plus load_token. Ruling 100 (`RULINGS_2026-09-25.md:5–6`) assigns data representation, lock strengths and schema checks inside existing promises to the hand.

Production `record_approval` already owns a transaction containing notice lock, card lock, immutable approval insertion, notice state CAS and notice.approved staging (`compose.py:760–889`). Insert the case token after successful CAS, before exit of that same transaction. `issue_token` currently uses its caller's cursor/transaction, so it can participate without committing separately. Token insertion/staging failure or outer C1b rollback must erase the new approval, token, state move and event together. The return remains the approval id, unless a separately justified interface change is needed.

Keep scope honest: the rendering artifact is built before that locking transaction (`compose.py:758–760`); adding token atomicity is not proof that the displayed reviewed artifact, all earlier snapshot reads or all G-A2-a/G-1/D10 concerns are cured. The token must copy the actual immutable approval's snapshot commitment through the existing issuer, not a recomputed caller-provided digest. No new approval event is needed to describe token bookkeeping.

C1b's approved correction can remain unarmed pending C1c. A new token does not authorize worker `_arm_approved` to include harm corrections, manufacture an expiry, create a new outbox entry, or bypass C1c. This distinction needs a witness because the new primitive will make “has a live token” true earlier than “may dispatch” for such a notice.

## 2. Fix the phase and typed-pass contract before code

Use an explicit phase table in the implementation requirements:

| Phase | Required notice state | Case identity | Allowed result |
|---|---|---|---|
| Claim | approved with coherent persisted approval | select and load live case from that approval | pin serializable id/approval/kind/commitment in claimed epoch |
| Compare-and-proceed | approved, same approval and epoch, valid claimant/lease | exactly pinned case, loaded and independently SQL-validated | execute the outbox authorization |
| Initial projection mint | existing approved → dispatching transaction | carry the authority established by that successful pass | mint frozen rows and notice.dispatched, without claiming provider acceptance |
| Per-delivery authorization | dispatching or notice_active, still same notice/approval | same pass's case object/id, re-read under lock | queued → sending plus seal; commit, then provider call |
| Resume/release, fresh pass | dispatching for resume; dispatching/notice_active for release | freshly load current live case, which may be a lawful explicit replacement | drive only remaining due queued rows |
| Outcome/callback | an existing sent/attempted delivery in its lawful state | no renewed send permission required | preserve truthful outcome even after revocation/end |

**Do not load/select a new current token after `proceed_to_wire` has committed executed but before delivery rows exist.** A revocation or rotation at that moment could introduce a new loader failure that leaves executed outbox + approved notice + no queued rows; resume_send only admits dispatching (`send.py:1070–1098`). The plan must carry the typed authority from the successful fence into projection mint and the loop. Revalidation before each actual queued→sending still refuses a newly revoked token; queued rows then exist for the current recovery paths. Do not silently switch to a replacement mid-pass.

A private result containing `(serializable_epoch, typed_authority)` or equivalent can preserve the existing public epoch API if needed. Do not put an ApprovalToken object in JSON, use a process-global cache, or discard the loaded object and reconstruct a DTO. The production send must demonstrably use the loaded typed value; a ceremonial load followed by ID-only independent dispatch is not the promised type integration.

Existing failure windows between executed and projection mint remain G-A10 debt. This unit need not solve every such window, but cannot add a known new type-loader failure there without a concrete recoverable outcome. If implementation cannot carry the authority through, it must specify an idempotent projection-recovery route rather than claim resume_send already handles approved notices.

## 3. Concrete per-delivery transaction and lock order

The proposed short order is sound **if fully stated**: notice → selected case-token row → delivery CAS, with no card lock or provider call acquired downstream. `record_approval` locks notice then card; lifecycle `_end_notice` first updates notice, later cancels queued delivery rows and handles audience/card effects (`lifecycle.py:232–335`). A delivery authorization that locks notice before its delivery row fits those directions. Do not add delivery-first → notice reads under locks, or token-first → notice locking in another entry path. An implementation review must inspect every changed path; this read is not a universal deadlock proof.

For each would-send item:

1. Assert autocommit/IDLE/READ COMMITTED at the externally callable send/drive boundary **before** opening the internal short transaction. Then begin that transaction. Do not call `verify_hold_epoch` or `current_epoch` inside it: both invoke `_assert_connection_contract`, which intentionally rejects INTRANS (`dispatch.py:154–208`). Factor lock-safe local validation separately from that outer guard rather than weakening it.
2. Resolve and lock the persisted notice in the tenant. Require dispatching or notice_active, non-null approval matching this pass, and notice/card lineage matching the delivery subject. Read the authoritative card id for staging instead of trusting a caller's unrelated card id.
3. Lock the **expected token id**, then validate tenant, approval id, kind=case, revoked_at IS NULL and digest equal both to the typed pass and the immutable approval. Use a lock that actually conflicts with updates to revoked_at/digest/bindings, such as FOR NO KEY UPDATE or stronger, not FOR KEY SHARE. Selecting another live token here would hide a rotation and violate the same-pass rule.
4. CAS the delivery by tenant + delivery id + owning notice + state=queued, maintaining due-time/channel/frozen-row invariants and the current statement-local freeze checks. Stage sending in that transaction only if exactly one row moves. A stale subject, revoked token, end-state notice or lost CAS leaves the row unsent and does not stage a sending event.
5. Commit and release locks, then call the declared adapter; record the result in a separate transaction. If revocation wins the token lock first, this item does not authorize. If sending authorization wins first, a later revocation cannot retract that item; it stops later queued items. This is an honest per-item boundary, not DB/provider atomicity.

The notice lock and token lock address the new authority contract. Existing per-pass consent, cap and expiry checks must stay; `_move` currently rechecks freeze at the item statement, while consent is prefetched per loop (`send.py:927–966`) and hold cap/expiry are read at pass entry. Do not quietly describe those as newly fenced per item by a token lock. If the implementation also strengthens expiry/cap/consent timing, make those changes explicit in scope and witnesses. No need to widen this unit into a new AC-2 matrix claim.

Refusal handling must distinguish malformed/missing/mismatched authority from programming errors. A token refusal during initial drive leaves dispatching/queued state; release_deferred already catches EpochStale, writes row detail and stages delivery.release_refused per notice (`send.py:1190–1233`). Resume can raise the typed refusal. Callback and outcome `_move` calls must remain allowed without authority: revocation cannot prevent recording a provider acceptance already observed. Do not make a new mandatory positional token parameter accidentally break all non-send outcomes; use a distinct guarded sending helper or a conditional mandatory argument with tests.

## 4. Epoch comparison, old claims and rotation

Retain the existing all-live-token id-list compare at initial claim/wire (`dispatch.py:852–860`) while adding a required selected-case witness. The selected case must be live, exact kind, exact approval, and immutable digest-bound. A live addition_policy cannot substitute for it. The initial fence's existing policy-token changes may still invalidate the epoch; changing that behavior is not necessary for this cure.

**Old epoch release needs explicit code, not just a new schema check.** `_canonical` currently checks only four top-level keys (`dispatch.py:637–648`). In `proceed_to_wire`, `_canonical(now_epoch) != _canonical(pinned)` is outside the `try/except EpochStale` that releases on current_epoch failure (:781–790). If the new required selected-case parser throws on a legacy pinned epoch at that expression, the claim can remain claimed. Validate old/malformed pinned authority inside a fail-closed path that calls `_release` durably and re-raises. Do not mutate the old epoch into a guessed new one.

`_release` must keep tenant, claimant and state=claimed guards (:1037–1061); stale claimants must never release another claimant or rewind executed. The requirement applies only to a caller that actually owns the claim. Test old epoch missing case, malformed selected authority, normal old-shape empty-list epoch, and executed-row refusal without relying on lease reaping, which remains unbuilt.

Rotation semantics are already stated in 0064 and current hold code: revoke a token, retain history, explicitly issue replacement against the same approval; a new pass can adopt the replacement. Running pass refuses changed identity. Materializer and worker must never turn “revoked and no live case” into automatic reissuance. Ended/withdrawn notice remains ended even if some token is live; token validity alone is insufficient notice authority.

## 5. Historical materialization: acceptable, with a closed eligibility contract

The mechanical-equivalence argument is sound for an existing coherent approval: copy its immutable exact-set commitment; leave actor, reason, time, artifact, signature, recipients, words and expiry untouched; do not stage a new human approval, arm a notice or resend accepted rows. Preserve old invalid-artifact refusals. It should be a separately invoked, explicit maintenance operation, never a send/heartbeat fallback.

Required additions to PLAN §6:

- Scope it to an explicit pre-enforcement legacy inventory/cutoff or explicit approval ids. “No token now” cannot by itself prove a record is historical rather than a new broken production invariant. Table rows are mutable, and absence is not proof no row was ever removed; do not claim universal reconstruction of lost revocation history. This is bounded representation of known legacy rows, not token restoration.
- Per approval, lock/revalidate its persisted notice binding and immutable signed snapshot/body/commitment, then inspect **all case history** and mint at most once in the same transaction. A dry-run inventory is not authority for an unlocked later insert. Quiescing dispatch and legacy approval writers alone does not serialize token revocation/rotation or notice invalidation; include those writers in the maintenance exclusion, or use a common approval-level serialization rule that every relevant writer obeys. Preserve 0064 as the final uniqueness guard; classify concurrent winner by reread, not generic success or swallowed error.
- A valid existing live case is reused only after exact binding/digest validation. Revoked case with no live case is refused. Live explicit replacement plus revoked predecessors remains lawful; do not refuse all rows merely because history exists. Invalid live token is not repaired by overwriting it. No history is the only implicit initial-issuance case.
- For approved notices, recheck the existing approval-to-current signed-snapshot/lineage rules that make it currently dispatchable. For already dispatching/notice_active notices, verify the **frozen approved** snapshot and content, not today's newest ordinary graph assessment. The source explicitly preserves frozen held cohorts after dispatch (`verify_hold_epoch`, :492–498). The materializer must not replace their snapshot or demand a re-render under a newer template.
- Classify ended, invalidated, expired or otherwise ineligible notices separately. Token issuance does not restart expiry, unwithdraw a notice, bypass a freeze, discharge an audience or make a C1b orphan armed. Preserve each existing refusal. A valid frozen but temporarily held cohort may gain representation without being sent; actual dispatch remains governed.
- Keep categorized results with approval/notice ids and reason categories, no raw contacts, bodies or token secrets. State which authorization/maintenance boundary was used and which rows remained unrepresented. No population size was measured in this review.

No migration is necessarily required for the bounded one-time maintenance design if its writer-exclusion and transaction conditions are real. A reusable concurrent repair service would need stronger durable provenance/serialization and is outside the smallest unit. No real-data execution is authorized here.

### Policy-only legacy concern resolved against exact source

The parent asked whether a historical approval with revoked addition-policy history but no case token already triggers the hold refusal. **It does not at assigned HEAD.** Both EXISTS clauses in `dispatch.py:581–586` explicitly filter `kind='case'`. The plan's statement that policy alone need not prevent case materialization therefore does not revive that specific existing hold refusal. Initial claim/wire still observes all-live-token list changes, and that is separately preserved. A future implementation must not conflate these two source semantics.

Exact inspected excerpt:

```text
581 "SELECT EXISTS(SELECT 1 FROM spine.approval_tokens WHERE "
582 "  tenant_id = %s AND approval_id = %s AND kind = 'case' "
583 "  AND revoked_at IS NOT NULL), "
584 "EXISTS(SELECT 1 FROM spine.approval_tokens WHERE "
585 "  tenant_id = %s AND approval_id = %s AND kind = 'case' "
586 "  AND revoked_at IS NULL)"
588 any_revoked, any_live = cur.fetchone()
589 if any_revoked and not any_live:
```

## 6. Fixture changes are larger than removing duplicate calls

Confirmed the plan's manual production-fixture issuers at test_console_approve:375, test_confession:434, test_notify_dispatch:91, test_walk_join:290 and test_walking_skeleton:192. After record_approval mints, those fixtures should SELECT/load its actual case token and assert the single live row, keeping existing negative assertions. `test_console_approve:378–381` also tests a nonexistent approval id; retain that independent issuer refusal, not delete the whole token test block.

More specifically, `test_epoch_hold.py:169–175` inserts a dummy `b"q33-witness-digest"` case token after production approval. With real issuance it duplicates; with strict load_token it is also invalid. Replace that setup with the real minted token/digest, then perform the witness's actual revocation action on it. Do not loosen load_token so this legacy fixture keeps working. The policy-token witness at :588 deliberately constructs a policy row to show it cannot mask a revoked case; requiring a CASE typed load must preserve that assertion, without pretending this fixture exercises a valid production signed policy ceremony. Similar raw-case fixture inserts exist in test_q34_q35:113 and other test_epoch_hold locations listed by the plan.

Low-level token tests with raw approvals remain the place for duplicate issuance, malformed commitment and explicit replacement behavior. A historical no-token witness must start with an explicit old-shape raw persisted approval/fixture, not call the new production writer and delete its token to simulate ordinary history. Keep public approval→beat evidence separate from storage-level legacy witnesses. This distinction preserves meaningful existing behavior instead of making every test convenient for new code.

Required red-first cases beyond the plan's broad list: authority captured before executed and passed unchanged; revocation immediately after executed produces recoverable queued refusal rather than a new approved/no-rows orphan; old pinned shape releases durably; notice ended concurrently with item authorization; wrong owning notice/card cannot stage a valid sending event; materializer loses a race to revocation/history insertion and refuses; valid explicit rotation succeeds on a new pass but not midway through one. These are acceptance requirements only; no such tests were run here.

## 7. Smallest source scope and retained limits

The core four modules are the right bounded source scope:

- `notify/compose.py`: transactional case issuance after successful approval CAS.
- `notify/token.py`: persisted case selection/loading, exact binding checks and maintenance-safe primitive as needed; retain tagged union and low-level explicit replacement semantics.
- `notify/dispatch.py`: selected case epoch witness, live SQL predicate, typed result propagation, durable legacy-epoch refusal and hold loader.
- `notify/send.py`: mandatory typed pass into common drive; short notice/token/delivery authorization transaction; phase-specific connection guard and truthful refusal/recovery behavior.

Add a narrow opt-in maintenance helper/tool and focused fixture/witness changes. No worker/API authority parameter should be necessary because normal callers converge here, but inspect actual call sites after signature changes. No speculative verification-ask subject enum or delivery-table generalization belongs in this G-A2-b unit. Keep that later unit's own subject binding separate from this notice-specific one. No sealed file, old migration, new event vocabulary, source-wide cleanup, new policy authority or live operational upgrade is required by this review.

Keep G-A2-a/G-1/D10 reviewed-artifact binding, G-A2-c full matrices, G-A2-d policy floors, addition-policy production integration, expired-claim reaping, dead-letter/retry/paging, and worker ambiguity/crash scheduling named as owed. This review does not bless those gaps or let them excuse the new type path. It also does not convert local fictional/fake-wire checks into real-use approval.

Suggested record: “Under enacted ruling 77 and ruling 100, persist and require a case representation of the existing immutable exact-set approval, with the same selected authority checked at each delivery authorization. Legacy representation is an explicitly scoped maintenance act, never implicit send-path minting and never recreation of revoked authority. Initial claim/wire and post-dispatch frozen-cohort semantics are preserved. This closes only the witnessed type integration claim; other AC-2 and recovery debts remain separately recorded.”

## 8. Commands and evidence boundaries

Actual plan read: `cat '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/send-type-lock-PLAN-4648.md'`; actual `wc -l` returned `139` for that path. Entire output was read.

Actual source identity commands:

```sh
git -C '~/.codex/worktrees/records-part14/Libration AI Platform' rev-parse HEAD
git -C '~/.codex/worktrees/records-part14/Libration AI Platform' status --short
```

Output:

```text
ac26388c7d8173a6d0942dbbfb351a58ace913b3
```

Status printed nothing. The earlier review's actual pin outputs on this unchanged checkout were:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/records-part14/Libration AI Platform/1_Vision.md
```

Actual read commands used `sed -n` over source ranges: send155–254,522–586,624–805,803–1122,1138–1238; compose572–618,650–898,292–316; dispatch148–210,456–650,704–801,834–871,1037–1065; token243–333,391–468; lifecycle216–335; ruling77 601–630; architecture530–573; ruling100 1–9; 0106 1–180 and175–225; 0006 45–74,181–205; test_console_approve353–390; test_notify_dispatch74–99; test_epoch_hold159–191,573–606. `cat` read 0064; `nl -ba .../dispatch.py | sed -n '578,598p'` produced the exact CASE-filtered query above. Targeted `rg -n` located token calls, fixtures, artifact fields and lock sites; `rg --files` found migration filenames. No recursive exchange/evidence search was used.

Two guessed migration filenames (`0064_token_unique.sql`, `0006_constraints.sql`) did not exist. Their read/search commands returned path errors and stopped dependent chains; correct names were then found with `rg --files` and read. These were ordinary missing-file errors, not sandbox denials or automatic approval rejection. One combined migration/lifecycle output exceeded display capacity; only its visible source and separately read relevant ranges support this review. No claim of a complete migration-file audit is made.

No Python/runtime commands were run; no bytecode, test data or database resources were created. Costs unavailable; none invented. **Explicit stop: report handback only, no implementation or operational upgrade started or armed.**
