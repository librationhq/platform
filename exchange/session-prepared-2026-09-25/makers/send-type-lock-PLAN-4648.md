*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PLAN 4648 — connect persisted case authority to every existing notice send

Read-only source/design report, 2026-09-28. No product verdict. No implementation, test execution, database access, network, provider call, source mutation or security probe was performed. No agents spawned. Costs unavailable.

## 1. Basis and measured checkout

Assigned checkout: `~/.codex/worktrees/platform-landing/Libration AI Platform`.

Read Card first in that checkout; START_HERE, Codex adapter, relevant handoff walls and laws, exact capability rows, ruling 77 and current ARCHITECTURE §5.6, ruling 98's enactment scope, ruling 100. No vault or never-open content was read. This is a delegated, report-only T0 off-cliff preparation for T2/T3 work on sending, approval authority and proof. Frozen and sealed files remain untouched.

Pin output (paths shortened here only for readability):

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
25dc69f71d4402d7a98899a92683f7039a46b3bd
```

`git -C <assigned-checkout> status --short` printed nothing before and after the inspection. The difference from the supplied current-main base `ac26388c7d8173a6d0942dbbfb351a58ace913b3` is confined to ARCHITECTURE_MAP, restore_reach and its witnesses (the supplied unrelated restore-reach cure). No claim about a newly fetched main is made.

Authority: CAPABILITY_LEDGER AC-2 (line 138), G-A2-a/b/c/d (160–163), R-S7.epoch (280); ruling 77 (RULINGS_2026-09-24:601–627); ARCHITECTURE:532–566, 634–660; ruling 100 (RULINGS_2026-09-25:5–6). Ruling 77 has been enacted: lock 1 names claim_for_send/proceed_to_wire and load_token. It explicitly makes type-check integration engineering after that amendment. Its closing “interest” sentence says a minter is not needed; that is the hand's stated interest, not a selected prohibition on storing the case representation necessary to make this implementation non-vacuous. No canon edit is proposed.

## 2. Finding and smallest connected cure

The type lock is an isolated primitive today. A normal production approval creates no approval_tokens row. Claim/wire compares a possibly empty live-token list. Held/recovery validation expressly permits never-tokenized approvals. Thus iterating load_token over live_tokens can perform zero checks on the ordinary successful send.

Recommend one connected existing-notice unit:

1. Persist one `kind='case'` token in record_approval's existing approval/state/event transaction.
2. Select the case token from the notice's own persisted approval, require it, and obtain the typed value through load_token. Never accept a token/approval/digest supplied in a request or outbox as authority.
3. Bind the selected case token identity and commitment into the claim epoch; independently validate it in the database at the compare-and-proceed transition.
4. Require typed case authority at the shared delivery loop and revalidate/fence it for each queued→sending transition, including resume and deferred release. A head-only check is not enough for a batch or a multi-hour hold.
5. Include an explicit upgrade materialization step for valid historical no-token approvals before enforcement. Never silently mint on send, recreate revoked authority, or strand all legacy approvals by assumption.

Core source scope: notify/compose.py, notify/token.py, notify/dispatch.py, notify/send.py; additive witnesses and a narrowly scoped upgrade tool/helper. Worker and API changes should be unnecessary for authority: their current calls converge on these modules. Update inaccurate comments in the touched scope as disclosures; do not treat old headers as current product verdicts. No new event literal, template, audience class, approval ceremony, dependency, sealed-file edit or historical migration rewrite is needed for this case-only integration.

## 3. Actual source call graph

All paths below are relative to the assigned checkout. Scan scope was production Python in packages/tools/scripts and SQL/Python in db, excluding test files; targeted test reads are separately identified as fixtures.

### Approval and arming

* `api/console_api.py:1701 console_approve_notice` → `require_operator` supplies the witnessed operator; body supplies reason, not approver → `compose.py:572 record_approval` (call at :1768).
* `console_api.py:2592 console_authorize_confession` → `confession.py:712 authorize_confession_send` → `:1168 _authorize_under_the_lease` → `mint_correction_audience` → `:232 compose_and_approve_confession` → `compose.py:572 record_approval` (call at confession.py:588).
* `record_approval` is the production INSERT writer of `spine.approvals` found by this scan (:838). It derives the signed snapshot, constructs artifact, locks notice then card, inserts approval, CAS-moves notice to approved (:847), and stages notice.approved (:878), inside one transaction. Snapshot commitment and artifact hash come from persisted material. Token mint belongs after successful CAS and before this transaction exits; a failure must roll back approval, token, notice state and event together. C1b's enclosing transaction/savepoint must retain its existing rollback behavior.
* Ordinary arming: `worker.py:831 _dispatch` → `:~720 _arm_approved` inserts a notice.dispatch outbox row for an approved ordinary notice on the admitted card span, guarded against duplicates. It explicitly excludes harm_correction.
* Confession arming: `_authorize_under_the_lease` seats the chosen expiry and inserts its outbox row in one later transaction (confession.py:~1370–1430). C1b can already leave an approved but unarmed orphan if that later act fails. Giving that orphan a case token must NOT make it armed: preserve the worker's harm-correction exclusion and C1c's expiry/arming act.

### First send

`worker.py:1625 beat` → `_dispatch` → `_pending_items` → `send.py:522 run_send` → declared seams check → `dispatch.py:704 claim_for_send` → `:244 current_epoch` → outbox claimed → `:738 proceed_to_wire` → current_epoch re-read/canonical comparison → statement-local SQL authorization predicates → outbox executed.

Then run_send reads the approval's signed snapshot, resolves its signed audience through the shield and live consent, atomically moves notice to dispatching/stages notice.dispatched/mints recipient×channel projections, and calls `_drive_queued` (:803). `_drive_queued` verifies stored artifact hash, signed words and notice's frozen content, reads due queued rows, rechecks consent/withdrawal, then `_move` (:164) CASes queued→sending and seals before `seam.send` (:1022 email, :1025 SMS). Outcome recording is a separate move/transaction. `_activate` follows.

These are the actual SMS/email adapter calls in this stack. `proceed_to_wire` itself never calls an adapter.

### Resumption, hold release and callback effects

* `resume_send` (:1070) accepts dispatching only → `verify_hold_epoch` (:456) → `_drive_queued` → `_activate`. Production worker does NOT call resume_send; it remains a callable recovery boundary and must be covered anyway.
* `worker._dispatch` → `release_deferred` (:1119) scans dispatching/notice_active notices with due queued rows, including NULL-clock rows → verify_hold_epoch per notice → same drive. EpochStale is isolated per notice, queued rows receive refusal detail and delivery.release_refused is staged atomically (:~1190–1233). One refusal must not abort another notice's release.
* `api/app.py` provider routes → `record_dlr` (:1536). These record outcomes/suppression; carrier-delivered may cancel queued fallback siblings. They do not call an adapter or authorize a new send. An uncancelled fallback later goes through release_deferred. STOP/page/read paths likewise do not supply an alternative approval/send route.
* `mark_ambiguous` (:1733) records ambiguity; it is not run by the worker and is not a resend path.

### Token writers and loaders

`token.py:243 issue_token` is the production token INSERT function, but no production caller was found. `:333 load_token` has no production caller either. `db/apply_harness.py:949–960` is a verification harness: it writes an approval and deliberately attempts an invalid addition_policy INSERT to assert policy_shape failure. It is not a hidden successful production minter.

0006 supplies tenant-coherent FKs, kind/policy-shape constraints and INSERT-only approvals/snapshots. 0064 supplies one LIVE token per (tenant,approval,kind), allowing revoked history and explicit replacements. Token rows themselves are mutable; load_token detects case digest disagreement with the immutable approval. No production revoked_at writer was found. That absence does not excuse ignoring revocation at the send boundary.

## 4. Required authority object and selection

Keep the existing ApprovalToken tagged union; no parallel request-constructed DTO. Add a small selection helper around load_token (names illustrative):

`load_case_authority(conn, tenant_id, approval_id, expected_token_id=None) -> ApprovalToken`

It selects exactly the LIVE case row for that tenant/approval, fails if absent or ambiguous, calls load_token, and verifies returned tenant, approval, kind and expected identity. It must return the typed token, not discard it after a ceremonial call. The expected approval comes from a persisted subject resolution, never the caller's assertion. Missing/revoked/wrong-kind/wrong-bind/digest failures become a specific authority refusal, mapped to EpochStale at dispatch boundaries. Do not catch all programming or DB errors and mislabel them revocations.

Notice resolution stays in the notice-aware layer: resolve n.approval_id, require correct lifecycle phase, and retain the approval→signed snapshot tenant/card/lineage commitment checks and signed rendering checks. Compare token.digest with the immutable approval.snapshot_digest; initial send continues to require the existing signed/newest snapshot relation. Reassess's new approval is a new token; the old token cannot authorize a notice whose approval pointer was cleared/replaced. 0106's frozen approval/content binding and 0006's schema lock stay in force.

Grain is **one case token per approval**, used for the notice's approved frozen set, across all its recipient×channel rows. Do not issue per recipient, per retry or per channel. A token is not the `/n/{page_token}` recipient capability; those are separate objects with different purposes and lifetimes.

The typed value must be used by the delivery boundary, e.g. `_drive_queued(..., authority: ApprovalToken)`, and checked against the actual persisted notice/approval. `_move(to='sending')` requires the case authority and checks/reloads it; non-sending outcome/callback moves do not. All public paths obtain it through the same persisted loader; there is no optional authority default or missing-token fallback.

**Case versus policy:** only case authorizes existing frozen-set sends. An addition_policy token must never satisfy the required case branch, even if the case is revoked. Do not mint an addition policy from the case artifact: record_approval currently accepts no explicit signed policy terms, and issue_token's policy argument is not proof the human approved those terms. AdditionPolicyToken production integration and within-band audience growth remain separate. Preserve the current all-live-token epoch list if needed for existing revocation semantics, but add a REQUIRED selected case identity/digest witness; do not quietly weaken current treatment of policy-token changes while fixing the absent case.

## 5. Transaction and race boundaries

1. **Approval:** issue_token(kind='case') inside record_approval's existing transaction, after the successful state CAS. Return approval_id remains unchanged. Concurrent losing approvals must leave neither orphan approval nor token nor event. Retain 0064's unique constraint, not a read-before-write uniqueness promise.
2. **Claim:** current_epoch requires a loaded case token and pins its token_id, approval_id and commitment alongside existing epoch components. Empty live_tokens is no longer a valid notice authorization. Missing case refuses before claim mutation.
3. **Wire fence:** proceed_to_wire re-loads the current case token, compares the selected witness with the pin, then its final SQL also re-derives existence, tenant, exact approval, kind=case, unrevoked status and digest equality to the immutable approval/pinned commitment. Checking only the token id is insufficient because token fields are mutable. The existing notice, freeze, signed-snapshot/lineage, release and lease predicates remain. Old claimed epochs lacking required authority refuse back to pending via _release; they do not get guessed into the new shape.
4. **Per-person transition:** `_drive_queued` receives the required typed case authority; each `_move(queued→sending)` validates that same pass's case identity against the current persisted notice and token in the transaction that stages delivery.state_changed. Use a consistent short row-lock order (notice then selected token, followed by delivery CAS; audit it against lifecycle's existing notice/card order). Lock/read the token row before final validation so a concurrent token update cannot change the validated row inside this transaction. A revoked/rebound/missing token leaves that delivery queued, emits no sending event and makes no adapter call. New pass/recovery can accept an explicitly issued replacement for the same immutable approval, matching 0064's existing rotation semantics; the running pass may not silently switch to it mid-loop.
5. **Per-item boundary:** commit queued→sending plus its staging event, release locks, then call the provider, then record outcome separately. Never hold a DB transaction over the provider call or wrap claim/wire in a caller transaction. Preserve dispatch's autocommit/IDLE/READ COMMITTED contract. A revocation that wins before the authorization boundary stops the item; a revocation after the item has been authorized cannot retract bytes already handed off. Do not claim a zero-time DB/provider atomic boundary exists. Independent concurrency review must verify the chosen statement/lock linearization and document it honestly.
6. **Hold:** verify_hold_epoch requires the same live case read, rather than “any_revoked and not any_live.” Resume/release then pass the typed value into the common loop. Frozen held cohorts retain existing semantics: do not newly require newest graph assessment after dispatch, which would strand valid frozen cohorts. Existing state/expiry/cap/freeze checks and wire content checks stay.

Do not change issue_token's documented replacement semantics into “one token ever” as a shortcut. A new schema immutability guard on token identity might be worthwhile, but is not required for the smallest unit if every action boundary re-derives the immutable approval bind and locks/checks the mutable row. If chosen, use a new migration and keep lawful revocation/replacement; never modify 0006/0064 or weaken their tests.

## 6. Historical approvals: explicit compatibility plan

**Do not turn the switch on by broadly refusing all existing approved/dispatching/active rows.** Current production approves without tokens; blanket gating alone changes deliverability of otherwise valid notices. No runtime inventory was authorized here, so the size or emptiness of that population is unknown.

Recommended upgrade mechanism: an explicit, idempotent **case-representation materializer**, outside send/claim/heartbeat, using the same token issuer and the existing artifact/commitment validators. It appends only a case token tied to an already persisted approval; it never edits the approval, its actor/reason/time/artifact, the notice content, the recipients or expiry, and never stages a new human notice.approved event.

Eligibility: notice is in a relevant approved/dispatching/active state with a coherent immutable approval and signed snapshot/content; stored commitment verifies; no case-token history exists for this approval. Existing live case is verified/reused. Any revoked case history prevents implicit issuance even when no live case remains. An addition_policy row alone is not case authority, but need not prevent materialization of a separately valid exact-set approval. Broken/unsigned old artifacts remain refused under their existing reason; missing snapshot/digest is never filled from today's audience. No auto-reapproval.

Operational sequence for the eventual authorized upgrade: quiesce dispatch and legacy approval writers; deploy the new transactional minter; run the scoped materializer with a categorized result for qualifying, already represented, revoked and invalid approvals; verify no valid intended-to-send approval is left unrepresented; enable/resume the strict sender. Alternatively do the same expand/backfill/enforce sequence in separate deployment phases. This plan does not authorize performing that upgrade or accessing real data. Fresh-clone tests have no legacy requirement; upgrade witnesses must build an old-shape persisted approval explicitly.

Why mechanical, subject to review: the case digest is copied exactly from the immutable approval signed for that frozen set, and fresh load still checks the original. No authority terms are chosen by the materializer. It is bookkeeping representation, not a second human decision. The original signature's reviewed-artifact limitations remain G-A2-a/D10; the materializer must not claim to cure them.

Second option if a record cannot satisfy that mechanical proof: keep it visibly unrepresented and obtain a fresh lawful approval/replacement under existing lifecycle. Approved notices cannot simply be signed in place again (record_approval refuses in-flight states); a proposed workflow must name reassess/withdraw/new notice as appropriate, and must never replay already accepted recipient rows. Choosing to require fresh signatures for ALL otherwise valid historical approvals would be a promise/compatibility change for parent adjudication, not a hidden consequence of this type-check patch.

The parent can record the strictly mechanical first option under ruling 100 as engineering. No founder fork is established merely by an absent token. Escalation is warranted only for an actual approval whose intended authority cannot be preserved without changing what a person was promised/refused, or if the independent reader rejects the mechanical-equivalence argument.

## 7. Red-first public-boundary witness and regression scope

No witnesses were run in this preparation. Add and commit red witnesses before implementation; use fictional fixtures and declared fake SMS/email seams, no real provider or new security payloads.

* **Ordinary public approval:** through authenticated console POST, approve a normal drafted notice; then invoke worker beat, not a test-only direct mint. Assert exactly one persisted live case token bound to that approval, typed load used by the governed path, exact signed body delivered, and normal proof export unchanged. Current source fails the persisted-token assertion without relying on an exploit.
* **Load-bearing negative:** start from a valid ordinary approved fixture with the known legacy no-case shape; strict run_send must refuse with zero fake calls and no new delivery rows/notice.dispatched, rather than accept an empty list. Separately materialize that same valid historic authority and show the same notice can proceed with unchanged artifact/body/recipients. Do not “solve” the negative by weakening the approval or disabling unrelated checks.
* **Persisted reader failure:** give the public send route a case row with the already-covered storage-invalid commitment condition from test_notify_token, or use a controlled loader-failure seam strictly to prove call-path reachability. The behavioral witness must show no send; a mock alone is insufficient evidence of persisted binding. No new attack payload or credential probe is needed.
* **Revocation/rotation:** case revoked with a live policy token still present refuses initial send, resume and deferred release. Explicit replacement of the same approval works on a new pass. No automatic replacement by the worker or materializer. Revoking after first recipient's declared fake acceptance prevents the next queued recipient's call; similarly for SMS first/email fallback later.
* **Claim/wire interleavings:** committed revocation, token bind change or selected-token rotation between claim and recompute and between recompute and CAS must produce typed refusal, durable release and zero calls for unissued items. Use two real DB connections/barriers at the existing authorization boundaries. Preserve stale-claimant, expired-lease and executed-row non-rewind witnesses. This targeted work does NOT claim G-A2-c's full matrix/200×2 program.
* **Resume/release:** queued NULL-clock and future-clock rows, expired notice, freeze/cap changes, simultaneous drivers, one refused notice beside one valid notice, callback cancellation of fallback, and mid-loop refusal. Assert recoverable state and refusal staging, not only exceptions. Suppressed/withdrawn recipients remain withheld and counted under existing laws.
* **Mint rollback and upgrade:** approval CAS loser, failed event staging, failed token insert and outer confession rollback leave no partial authorization. Materializer is idempotent, concurrent attempts cannot duplicate, never restores a revoked case, and never upgrades an unsigned/invalid artifact. Old claimed-epoch handling is explicit.

Regression modules: test_notify_token, test_notify_compose, test_console_approve, test_notify_dispatch, test_send_worker, test_send_deferral, test_epoch_hold, test_q34_q35, test_send_policy, test_send_classes, test_confession, test_lifecycle, test_worker_seams/test_drain_worker, walking/journey/export witnesses. Appropriate full existing oracle and CI still belong to implementation/landing, not this report.

**Existing fixture collision is concrete:** test_console_approve:375, test_confession:434, test_notify_dispatch:91, test_walk_join:290 and test_walking_skeleton:192 manually issue case tokens after record_approval; test_epoch_hold and test_q34_q35 insert case rows. Once the production writer mints, those fixtures must read the real token instead of attempting a duplicate. This is fixture repair, not license to weaken any assertions. Keep direct low-level token tests that intentionally exercise duplicate issuance against raw approval fixtures. Have the independent reader inspect these test diffs specifically; a source change that adds implicit mint while leaving duplicate-mint fixtures untouched is not gate-ready.

Independent maker≠checker source review should receive acceptance requirements and final diff without this maker's reasoning as authority. It must trace all adapters and all approval writers, inspect omitted/default arguments and empty-set behavior, verify the policy/case split, legacy handling, callback/recovery route convergence, SQL and Python predicate agreement, and statement/lock timing. A distinct bypass review should examine whether any ordinary production route can reach queued→sending without persisted typed authority. Do not expand this preparation into an unsolicited security exercise.

## 8. Shared seam for G-LS-1 and exclusions

The ask extension should reuse the generic persisted **case authority loader**, its commitment/approval comparison and revocation behavior, the common authorization transition, declared adapter protocols, and the delivery mover. It should resolve its subject through a closed `notice | verification_ask` branch, not an arbitrary callback sender. The ask's immutable recipient/completion/artifact binding is supplied by its own persisted subject resolver. Do not pretend its recipient is a notice impact audience or invent a harm-correction lineage to borrow newest-snapshot logic. Case token grain remains one signed exact-set approval; ask reply/page capability remains separate. No speculative subject enum/storage rework is needed to finish existing-notice G-A2-b first.

Unchanged owed items: G-A2-a/G-1/D10 authenticated reviewed-artifact binding; G-A2-c full matrices/races; G-A2-d policy-floor interpretation/integration; addition-policy/within-band dispatch; expired-claim reaping, failing-item dead-letter/retry ceiling and page connection; worker crash resume/ambiguity scheduling and their bounded clocks. Existing source explicitly names these. New token refusals must be honest and recoverable, but do not relabel the whole AC-2 row complete or this worker crash-complete.

No new person-facing promise is needed for the recommended scope: same human approval, frozen recipients, signed words, expiry, suppression, channel/callback semantics and refusal meaning; stronger representation and checks of that same authority. Parent decisions needed before an implementation brief: record the mechanical legacy-materialization interpretation and exact rollout; settle the per-item linearization/locking shape with independent source review; preserve named debts. No source/running system was changed and no product completion claim is made.

**Recorded stop:** this read-only preparation ends here. Next act belongs to the parent: assess this proposal with the separate ask plan and commission an implementation plus independent verification if accepted.
