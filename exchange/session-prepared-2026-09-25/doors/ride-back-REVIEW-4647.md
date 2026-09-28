*Landed copy: 12 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# REVIEW 4647 — reporter ride-back / active repair retry

## Verdict and scope

**REVISE, narrowly; the connected engineering direction is supported.** §13 of PLAN 4644 correctly withdraws §9's automatic founder-fork recommendation. Minting the already-ratified negative vocabulary and adding an explicitly modeled active repair action are engineering inside existing promises under ruling 100. Neither requires widening the post-terminal correction state. However, the plan must correct its blanket prohibition on later unverified closure, its acknowledged-assignment transfer suggestion, and its description of INTERNAL actions with `rides=`. A production approval-token path is a prerequisite of this new governed send, not something existing dispatch already supplies.

This is a read-only T0, off-cliff planning review. Proposed implementation crosses T2/T3 graph, proof, capability and person-facing boundaries. This report is **not SAFE, not product GREEN, not an oracle result, not real-use permission**. No tests, runtime, database, provider, new adversarial or mutation probes were run. No agents were spawned. No source/canon edits or external operations occurred. The assigned 224-line plan was read, including its appended §13. No restricted vault, sheets, founder-lane, sealed-lane, DOSSIER or ANSWERS source was opened. The public merger alone carries the relevant D-058 authority.

Assigned source: `~/.codex/worktrees/records-part14/Libration AI Platform`, clean branch `codex/entrance-resolve-road`, HEAD `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. All source references below are at that HEAD. The task remains report-only. THE LAWS, maker ≠ checker, append-only history and fictional-data restriction bind.

## 1. Authority reconciliation: active retry is not a terminal correction

The exact delegation is `exchange/RULINGS_2026-09-25.md:5–9`: ruling 100 reserves changes to promises/refusals, real people/data/money, governance, the sealed set and never-line to the founder; engineering inside existing promises is the hand's, recorded the same day in `exchange/PRESUMED_RULINGS.md` and reversible. Ruling 101 governs actual engineering collisions; it does not convert every missing implementation into a collision.

The promised behavior predates this implementation:

- `exchange/MERGED_DRAFTS_PROPOSAL.md:3–7` is explicitly ratified, not a pending draft. `DECISIONS.md:3024–3032` makes its verification map the contract of record.
- Merger Part III, :246–280, makes work close insufficient for verification, forbids convenience attestation and waiting out a person-facing window into a weaker class, mandates promotion when people beyond the reporter are affected, and names response/negative events descending into `verification.*` at build.
- `FORKS.md:428–456`, chosen option A, promises an opaque ask token and a YES or NO sealing confirmed or negative against its card. The option's negative repair/correction obligation is real authority, not a name invented by this plan.
- Ruling 90 (`exchange/RULINGS_2026-09-24.md:1038–1064`) seats YES = fix held, NO = did not, and cannot-tell sealing nothing.

Conversely, `ARCHITECTURE.md:1442` confines `reopened_for_correction` to post-terminal harm/error and a correction-only state; :1443 reterminalizes to the previous terminal. `statespec/model.py:321–345` implements that boundary. Moving an active/work_done card through that action would be wrong even if done with an otherwise valid negative event.

The proposed `verification_rework` should instead be a new named refinement of the existing negative promise, guarded on active/work_done and its current completed attempt, changing resolve only to in_progress. H-5 (`ARCHITECTURE.md:1567–1570`) requires the one machine-checkable model and transaction/event refinement; it is not a prohibition on evolving that model. The authoritative generated enumeration and canonical resolve projection at :1470–1485 mean the new edge must be explicit in model, generated table, review and work manifest. A raw SQL correction beside the model is not equivalent.

**No demonstrated founder collision requires blocking this active retry.** A real collision would be changing the person's NO into confirmation/silence, widening terminal-only correction, taking away an accepted assignment, changing the nonresponse ending, or manufacturing authority to send. These are materially different from adding the missing internal repair edge.

## 2. Required correction: distinguish current NO from a later silent retry

PLAN §13's sentence that nonresponse to a later repair must prevent unverified termination is overbroad. The existing sources explicitly promise nonresponse within the 72-hour window → `closed_unverified`: merger :250–251; `ARCHITECTURE.md:372–375,1446`; F-009 :406–407. The zero-unresolved-negative clause at merger :264–270 is a **sample completion floor**, and plainly prevents a negative from averaging into successful verification. It is not an explicit ban on an honest unverified terminal following a distinct, genuinely completed repair attempt.

Recommended source-faithful behavior:

1. **Current NO:** consume that current ask once, persist response and negative once, disprove its completion claim, invalidate sibling approvals/tokens for that attempt, and enter active repair. Its expired timer cannot call it silence or trigger `unobtainable`. The failed attempt is never verified.
2. **Replacement completion:** create and complete a genuinely new work order linked to the failed completion and affected scope, using the existing work path. Preserve the original NO and old close. A new ask needs a new completion reference, token, exact approval and response clock. Merely issuing another token or re-closing history cannot qualify.
3. **New YES:** when it verifies that linked remediation scope, atomically record which negative obligation(s) it addresses and their precise predecessor/repair/confirmation references. Only then may those negatives be treated as remedied for verified completion. Unrelated unresolved scope still blocks verification. Never use latest timestamp wins.
4. **New NO:** repeat the repair cycle with another immutable link. Preserve original age and all prior failed work; no reset of continuity/stale obligations, no cumulative reputation or disciplinary judgment about the assignee.
5. **New silence:** after that distinct completed repair's fresh lawful ask actually starts and its unchanged 72-hour window expires, the explicit nonresponse rule supports `closed_unverified`, subject to all existing protect, overlay, stale and proof-finalization gates. Preserve the original negative and later repair assertion plus absence-of-confirmation provenance. **Do not mark the negative confirmed-remedied, seal confirmed, or present the repair as successful.** This is unverified closure of the later attempt, not deletion or successful resolution of the older evidence.

This interpretation changes no seated wording or person-facing choice; it preserves the ruled unverified ending and evidence ceiling. If the hand instead wants every historically negative card to remain active until affirmative confirmation, that is an additional promise/refusal policy, not silently authorized by this plan. The minimal question would be that one later-silence outcome, not whether ride-back or negative repair is permitted.

The new persistence model should distinguish at least historical negative evidence, its linked remediation attempt, and confirmed remediation. One overloaded `unresolved_negative` Boolean cannot simultaneously describe historical evidence, live failed-work obligation, and permission for an honest unverified ending. No global `has_ever_received_no` terminal ban; no global `new_done_clears_all_no` either.

## 3. Assignment, leases and repeated repair

The central replacement-work mechanism is source-supported. `worker.py:1127–1132` selects active cards at owner_assigned/acknowledged/in_progress with no nonclosed order. `workorder/store.py:169–205` acquires the schema lease through the partial unique index and derives a new idempotency generation from closed orders. `close_work_order`, :679–790, closes only linked/status_synced orders; `cause=done` then invokes `_walk_to_work_done`, :282–298. From active/in_progress this can lawfully reach work_done again. Old rows are not resurrected.

But §13's phrase **“unless a human uses the existing reassign route”** is false for the preserved acknowledged assignment. `assign/store.py:523–530` explicitly says an acknowledged assignment is someone working and taking it off that person needs a different decision; the update at :558–563 only admits assigned with acknowledgment absent, and :573–578 explicitly refuses acknowledged work. Retain the current accepted assignment. Do not advertise a transfer fallback this route cannot perform. A disabled/unavailable accepted assignee must be surfaced honestly; it is not permission to fabricate fresh acceptance or reset the work clock. An expansion to transfer accepted work would require reconciliation of that specific boundary.

A replacement order must carry explicit predecessor/completion/remediation-scope linkage. The closed-order count is an idempotency generation, **not proof of remediation ancestry**: releases/cancellations also close orders. A failed draft's manual abandonment does not satisfy repair. Preserve the lease's existing refusal and visible stranded/push-failed paths. Repair entry and replacement drafting must serialize with card/ask/order state; do not let two negatives create two repair cycles or let a stale close advance a newer cycle.

The plan's human console completion is a sound witness choice, not a new universal “only humans can close” law. Ruling 115 (`RULINGS_2026-09-25.md`) expressly retains named `system_job` done with proof that no human asserted it; `workorder/store.py:735–768` implements that ceiling. Ask eligibility must key to a valid completion provenance, not silently repeal machine-done authority. The scoped initial story can remain a console-human story without claiming other existing completion sources forbidden.

## 4. Scope, protect and correction

Preserving protect across the internal rework edge is correct. It does not establish that old guidance is still correct, and it must not claim discharge of anyone newly owed help.

There **is** a current modeled correction path from active/protect_complete. `statespec/model.py:539–551` adds an owed audience and moves protect to guiding on active + guiding/protect_complete. `notify/confession.py:470–503` calls `commit_action(..., "audience_added", None, rides="impact.assessed")` under the card lock; its refusal at :1645–1667 sends off-live-span correction through the terminal reopen route. Thus the plan's conditional missing-edge concern can be narrowed to a connected implementation witness, not a founder question about reopening protect. Fresh correction approval and the harm/ordinary lineage, confession ordering, consent and recipient laws still apply. A NO does not itself assert guidance harm or authorize confession.

Partial population is a distinct obligation: localized reporter default must promote when actual affected population is wider (merger :251–257,284–305). A reporter-only YES cannot certify a wider card; a scope split cannot simply remove the dissenter. Each transferred obligation needs explicit parent/successor and scope identity, with unaffected and failed scopes accounted for. Do not use `merged` to discard the failed scope: ARCHITECTURE G-2 :1454 preserves and transfers obligations and oldest age.

The current model itself discloses at :476–480 that the full impact-delta machinery is outside that model slice. A complete general-purpose split is therefore not demonstrated by this proposal. Recommended initial implementation handles the entire supported localized scope, promotes/refuses visibly when it is wider, and never claims affected-sample or generalized split support. This can satisfy a bounded reporter capability, but not all verification classes or all negative recovery situations. Samples and shield seats remain explicit unavailable branches; no guessed seat or courtesy attestation fills them.

## 5. Commands, actors, refinement and guards

Choose one precise event/action pattern before code. Preferred: `verification_rework` maps through REFINEMENT to `verification.negative_received`; the accepted reply stages `verification.response_received`, and `commit_action` stages the single negative seal in the same outer transaction. Alternatively, map the non-INTERNAL action to that literal, stage it in the caller, and use `rides=`. **An INTERNAL action with `rides=` is refused**, not supported: `route/apply.py:348–366` explicitly rejects INTERNAL + literal or rides. Also `rides=` checks mapping membership and suppresses staging; it does not itself query whether the surrounding event was actually staged. Atomic caller evidence and a failure-first rollback witness remain required.

Add already-authorized literals with a new migration and synchronized CLOSED_LITERALS/model/fold classification; do not edit migration 0002 or use confirmed/unobtainable as negative substitutes. Both negative events describe capability-possession response evidence, not authenticated campus identity or a judgment against a maintainer. Use a nonsecret durable actor reference that cannot expose the bearer capability, reporter contact or private endpoint. Name automatic job actors separately. `store/fold.py:158–175` classifies class_selected and confirmed as human-only today; choose an actual persisted human approval/response producer or explicitly reseat mixed attribution with its evidence. No `_actor` omission fallback.

The pure model currently admits resolve_verified from base/resolve alone (`model.py:447–466`), and close_unverified checks tuple/protect/terminal guards (`:309–320`), not ask readiness. Therefore adding just a reply route guard is insufficient. Shared eligibility must cover attestation, worker nonresponse, reply acceptance and all actual terminal entry paths under the card lock. The model/refinement contract must expose or explicitly abstract the persisted current-completion, ask-window and repair-scope facts, and the transaction layer must prove that strengthening; do not claim the existing tuple-only model already proves negative/ask invariants.

Terminal proof-finalization remains mandatory for unverified as well as resolved endings (`ARCHITECTURE.md:1520–1527`). No raw update, generic helper shortcut, or waived protect/overlay/stale check completes the story.

## 6. Approval-token and epoch dependency confirmed

Independent source search over non-test Python under packages found **only the definitions** of `issue_token(` and `load_token(` in `notify/token.py:243,333`; no production callers were returned. `issue_token` reads the persisted approval before issuing a case token. `load_token` joins token to approval, checks copy/sealed digest equality and revocation, then constructs ApprovalToken. An epoch's empty `live_tokens` set can equal another empty set without any token being loaded; that comparison cannot implement the type lock.

This new subject therefore needs a real production path: immutable ask artifact approved by named human → persisted case-token issuance → stored exact token association → actual `load_token` on the governed send path → typed boundary plus live authorization fence immediately before provider call. Missing/revoked/mismatched token must refuse, including an empty token set. A loop over whatever tokens happen to exist is not that path. The underlying approval row and ask schema must also enforce their own approval-before-send conditions. Existing notice debt cannot justify allowing the new class through without them.

The existing notice epoch resolver is notice/impact-lineage specific (`dispatch.py:244–451`, `_notice_of` at :650). Reporter ask approval must commit its own immutable exact recipient, question/slots, work completion, authoritative claim, map/template/graph release and channel provenance. Do not manufacture an ordinary impact snapshot, and do not assume a globally current graph name equals the specific approved evidence. Reassessments under the same graph release can still change scope; compare the committed artifact/references as well as release. At approval, claim, drive and reply, stale or superseded work/claim/scope/shield/authorization must refuse or require fresh approval. Old tokens cannot revive a failed repair when the tuple comes around to work_done again.

## 7. Clock and routine-follow-up interpretations

**Routine with no inherited emergency exemption is strongly grounded.** The seated carrying text calls this “Campus follow-up” and explicitly offers STOP for routine texts (`SEATED_SENTENCES_2026-09-24.md:11–14`). ARCHITECTURE :677–684 separates routine quiet-hours from urgent/safety guidance and separately treats actual harm corrections. `send.py:374–385` currently uses original urgency/safety-adjacent flags for the emergency override; passing those from the incident unchanged would silently make a verification request an emergency. Give the closed ask subject explicit routine/no-emergency-override semantics, while any separate genuine correction uses its own governed path. Ruling 116 retains per-channel opt-out; do not infer an all-channel ban or freely switch the reporter's return channel.

The **72-hour duration is data-backed and ruled**, but source inspected does not uniquely fix attempt versus acceptance origin. Strongest nearby clock principle: ARCHITECTURE :680 says unreached timing runs from actual dispatch so quiet-held routine notice is not counted early. Treat this as supporting analogy, not the verification clock's exact ratification.

Recommended bounded engineering choice: start from the first durable actual governed provider acceptance for that immutable ask; an explicit pre-send refusal, quiet defer, draft, approval or freeze does not start it. Acceptance is not delivery/read. Retries never move that origin. Persist first attempt identity/time too; if acceptance is ambiguous, preserve ambiguity and recovery responsibility rather than inventing an accepted ask or resetting time on later success. Recovery must deterministically establish the earliest proven acceptance/origin or leave the ask honestly unavailable. Document this choice as a ruling-100 engineering interpretation. The plan's current phrase “attempt/accept” is not one implementable clock contract and must be replaced before writing the expiry code.

There is no need for a new numeric window or new courtesy prose. A permanent ambiguity cannot be advertised as successful delivery or completed crash recovery. Shared expired-claim/dead-letter debt must be solved for a complete reliable ask or left visibly held and incomplete; no invented retry ceiling or pager identity.

## 8. Concrete scope, completion gates and recommended record

The connected flow is reviewable, but its shared delivery/epoch changes merit staged internal units with an explicit enablement boundary:

1. Record the authority reconciliation and precise clock, event/refinement, later-silence, assignment and scope decisions; write failure-first acceptance stories. This is required before implementation, not a new founder permission request for already-authorized engineering.
2. Build additive ask/template/response and repair-lineage storage, model/literal/refinement change, current-completion eligibility, and real case-token issuance/loading plus closed typed send subject. Keep the feature unavailable to ordinary use while disconnected. Schema-only work is not a completed ride-back.
3. Connect real work-close → worker draft → human approval → beat/actual fake-adapter boundary → token page/reply → repeated linked repair or lawful terminal. Preserve refusal branches, privacy/RLS and all locks. Existing attestation must consume the same availability/negative rules.
4. Independently witness initial YES, current NO, two consecutive NO repairs, fresh repaired YES, fresh repaired silence, unchanged old token replay, wider-scope promotion, protect-complete confession, accepted assignment preservation, live lease conflicts, cannot-tell, real nonresponse with deferred protect, actor sealing, nonempty production token flow and epoch invalidation. Witness refusal/unchanged state, not a claim made by a helper. No new probes were run in this review.
5. Only after connected evidence and checks may the bounded reporter capability be claimed. G-LS-2, E* admission, AC-1 scenario/repetition floors, full AC-2 matrices, AC-7, platform reproduction, real providers and real-use authorization remain separate gates.

**Blocks implementation of the affected part:** unresolved scope/clock/refinement choice, design implying transfer of acknowledged work, no proper completion lineage, or no production type-lock path. These have concrete engineering resolutions above. They do not block all preparatory source/test work once the parent records scope.

**Blocks eventual GREEN/full use:** missing joined behavioral evidence, oracle/independent checker failure, unresolved shared send/recovery prerequisites, mandatory sample branch unavailable, elevated/shield branch unavailable, or an unfulfilled platform/floor requirement. Existing main debt remains debt. A qualified local fictional reporter rehearsal does not erase it.

Suggested same-day record language:

> Under ruling 100, implement D-058/F-009's already-promised negative answer and repair as a modeled active/work_done → active/in_progress action, preserving terminal-only correction and every other axis. Each failed completion, response, replacement order and fresh ask remains linked and immutable; accepted assignment is preserved. Current NO cannot become nonresponse. A distinct completed repair followed by a fresh 72-hour silent ask may end closed_unverified under existing terminal guards, retaining all negative and repair provenance without claiming confirmed remediation. Confirmation requires positive current-scope evidence and cannot average away another unresolved negative. This is a bounded localized reporter capability; sample promotion and unavailable shield seats remain visible refusals, and real sends are not authorized by this record.

## 9. Commands, output and limitations

Actual identity/pin command (absolute path; no checkout switch):

```sh
rg CARD_SHA256 '~/.codex/worktrees/records-part14/Libration AI Platform/3_Engineering.md' && shasum -a 256 '~/.codex/worktrees/records-part14/Libration AI Platform/1_Vision.md' && git -C '~/.codex/worktrees/records-part14/Libration AI Platform' status --short && git -C '~/.codex/worktrees/records-part14/Libration AI Platform' rev-parse HEAD && git -C '~/.codex/worktrees/records-part14/Libration AI Platform' branch --show-current
```

Relevant output, pasted (the rg also printed references/commentary containing CARD_SHA256):

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/records-part14/Libration AI Platform/1_Vision.md
ac26388c7d8173a6d0942dbbfb351a58ace913b3
codex/entrance-resolve-road
```

`git status --short` printed nothing, both here and at end of source review. These are the instructed pin checks; no full oracle or extra hash-extraction program ran.

Actual plan count:

```sh
wc -l '/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/ride-back-PLAN-4644.md'
```

```text
224 /private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/ride-back-PLAN-4644.md
```

Actual production caller search:

```sh
rg -n 'load_token\(|issue_token\(' '~/.codex/worktrees/records-part14/Libration AI Platform/packages' --glob '*.py' --glob '!test*.py'
```

```text
~/.codex/worktrees/records-part14/Libration AI Platform/packages/spine/notify/token.py:243:def issue_token(conn, *, tenant_id: str, approval_id: str, kind: str,
~/.codex/worktrees/records-part14/Libration AI Platform/packages/spine/notify/token.py:333:def load_token(conn, *, tenant_id: str, token_id: str) -> ApprovalToken:
```

Source reads were `cat`, `sed -n` and `rg -n` only. Relevant inspected ranges: Card 1–160; plan 1–100 and 100–224 plus full cat; public merger 1–14 and 240–310; F-009 400–463; D-058 3020–3036; ruling100/115/116 1–65; ruling90 1038–1067; seated register 1–125; architecture 340–384,672–686,1420–1505,1509–1533,1552–1585; model 285–355,435–550 plus refinement searches; verification 1–250; worker1095–1195; workorder169–205,270–302,735–795 plus function/lease search; assignment510–590 plus acknowledgment search; confession470–538,1640–1670 plus state/action search; fold139–185; route/apply224–247,320–373; token1–46,243–283,333–391; dispatch325–353,405–452 plus epoch searches; send consent/urgency search. START_HERE and Codex adapter were read. Relevant handoff laws were read in focused ranges after a full-file output exceeded tool display capacity; no whole-handoff-read claim is made.

One search mistakenly included `<assigned-root>/api`, which does not exist; rg returned exit 2 with that path error and the two definitions from packages. It was rerun against the actual packages tree, returning exit 0 and the exact output above. This was not a sandbox refusal or automatic approval rejection. Some initial combined read outputs were tool-truncated; plan ranges and relevant authority/code were reread in smaller outputs. First START_HERE read used the initial cwd before the brief assigned the checkout; the assigned checkout's START_HERE was then read. No state instrument, recursive exchange/evidence search or forbidden source followed from those instructions.

Costs unavailable from this harness; none estimated. No runtime or production conclusion can be inferred from these reads. This report is the only authored artifact. **Explicit stop: plan handback; no implementation started or armed by this reviewer.**
