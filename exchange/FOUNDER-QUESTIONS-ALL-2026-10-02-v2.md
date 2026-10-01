# All outstanding founder questions — 2026-10-02

Prepared at 2026-10-01T22:53:27.258054+00:00. Eight questions are ready: Q21, Q23, Q24, Q25, Q26, Q27, Q29 and Q30. Q28 was answered and recorded as ruling221. This consolidation preserves previous choices; it does not infer consent or reopen closed decisions. The founder requested all questions in one place, superseding the earlier four-at-a-time presentation preference for this consolidation.

Q21 retains reserved ruling218. Other answers receive the next unused ruling number, beginning222. Both recommendations, person costs and supporting evidence appear below.

Outstanding Q21 — ruling 218 is reserved for your answer. A person writes that she is thinking of hurting herself, or that she was assaulted last night. Your answers of 14 September give her protected handling and, for a past assault, a distinct confidential route. Her own screen today shows only “call 911 or campus safety”. What does her screen show?

Evidence: BATCH 26 in exchange/QUESTIONS-SETTLEMENT-2026-10-01.md; reserved A-3; SETTLE-4835 D1–D2. This changes what the person is promised, so it requires your decision. My first recommendation gives her an immediately relevant resource; my second favors privacy from anyone watching her screen.

### Choice 1

The resource for what she said (Recommended) — Beside 911, the page names the resource that fits: a crisis line for self-harm, a confidential resource for a past assault. Built now on draft sentences with empty slots; each campus fills the slots at seating. The ambitious road. Cost: the page then shows what kind of thing she wrote, to anyone looking at her screen; the sealed record still carries no class word.

### Choice 2

Both resources, to everyone — Second choice. Every person on the emergency page sees 911, a crisis line and a confidential resource. Nothing on her screen reveals what she wrote. Cost: a longer page at the worst moment; a person in a fire reads past two lines that are not for her.

### Choice 3

As today — Cost: a survivor who is safe now is told to call 911 and is given no one to talk to.

### Q23 — one simulated contact must not become two when its receipt store is substituted

**Question:** Our emergency-handoff rehearsal remembers a contact in a local receipt file. Today a second fresh file can be initialized with the same store identity, so that file can record a second simulated contact for the same attempt. The current contract deliberately promises durability inside one file and freezes that fake. Should Phase 1 also prove that substituting the file cannot restart the same attempt?

**Evidence:** contract §7 lines 118–126 and its model limit at line 185; `handoff_fake.py::initialize_fake_store` lines 162–208 accepts a supplied UUID and makes per-file keys; `HANDOFF-2026-09-29-cut-c-performer.md` FF5; sweep block 06. Root checked current declarations. No new duplicate-contact experiment ran in this continuation.

Exact proposed wording: [reviewed contract package](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md).

### Choice 1

**Bind the store and prove refusal (Recommended).** First recommendation and ambitious road: within each declared fixture, enroll one durable store identity before work starts and detect distinct-file substitution before a worker opens it. The proposed guarantee covers a second file, copied replacement or fresh replacement whose file identity can be distinguished, with enrollment retained independently. It excludes in-place content rollback, indistinguishable file-identity reuse, enrollment rollback and substitution racing an open transaction. Preserve uncertain attempts and their original identities across restart. Exact proposed amendment A below. Person cost: a mismatch stops automatic progress and leaves a visible task for reconciliation, so human help must continue while the store is repaired. Phase 1 waits for the new witnesses. This strengthens the rehearsal's evidence; it does not prove a real provider's behavior or security against a hostile host.

### Choice 2

**Keep the one-file promise (Second recommendation).** Keep the current fake and state its boundary everywhere the evidence is used. Never claim substitution resistance. Person cost: we enter later real-provider work with this particular duplicate-contact failure untested; the fake cannot support a broader once-only claim. This is truthful but leaves the gap.

### Choice 3

**Add full storage-disaster recovery now.** Require recovery through loss, restore and rollback of the receipt storage, with an independently justified protocol, before Phase 1. Person cost: a longer wait for a platform whose emergency path is still unqualified; the work cannot be sized honestly until investigated. This is the broader ambitious road, beyond the bounded local substitution guarantee I recommend. Selecting it commissions an independently checked protocol and exact contract proposal; it enacts neither amendment A nor an unspecified recovery mechanism. It still authorizes no provider or paid run.

### Q24 — tell the operator what is wrong with a receipt without pretending a contact succeeded

**Question:** The contract says a receipt missing its original entry evidence becomes manual `backend_conflict`. The frozen fake currently reports only generic `conflict`, so the store truthfully records `outcome_unknown`. Both stop new contacts and keep recovery owed. Should we amend the fake's closed observation protocol so the operator can distinguish damaged receipt evidence from an otherwise unknown outcome?

**Evidence:** contract additive precision line 195 requires `backend_conflict/manual`; lines 122/126 define and freeze the protocol. `handoff_fake.py::_existing` returns bare conflict for several defects; migration `0127_governed_emergency_handoff.sql` lines 1131–1141 maps conflict to `outcome_unknown`. PR-121 records both roads. Root checked these exact paths and clauses. This is a diagnosis/contract question, not permission to resend.

Exact proposed wording: [reviewed contract package](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md).

### Choice 1

**Distinguish the evidence failure (Recommended).** First recommendation and ambitious road: introduce a narrowly defined observation for invalid or missing receipt-entry evidence, with the matching manual reason `backend_conflict`. Ambiguous observations remain `outcome_unknown`; neither becomes successful delivery or deadline compliance. Exact proposed amendment B below. Person cost: an operator receives a more specific diagnosis but still has to reconcile it; Phase 1 gains new fake/store/recovery witnesses and migration work. No extra automatic retry is permitted.

### Choice 2

**Keep unknown and qualify the contract (Second recommendation).** Preserve the current absorbing `outcome_unknown` behavior and amend the contract's description to say that the frozen fake cannot distinguish this case; `backend_conflict` remains unreachable here. Person cost: the operator must investigate a broad unknown result instead of receiving a precise failure reason. Safety still refuses new contact; diagnosis is slower and the evidence gap remains explicit.

### Q25 — a refused authority proof should have an explicit manual task reason

**Question:** A handoff episode can wait on the proof authorizing it. If that proof is refused, the current path makes no contact and exposes `proof_status=refused`, but the contract has no matching closed manual reason. The episode can remain waiting and be paged when its applicable deadline is overdue. Should it instead become an explicit manual task saying the authority proof was refused?

**Evidence:** contract §4 line 67 and additive precision line 203 define closed state/reason vocabulary. Current migration CHECK lacks `artifact_proof_refused`; `handoff.py` recognizes refused proof but its manualization follows the store's finite invalid reason. PR-121 E12 and PR-123 A4 preserve the limitation. Root checked the declarations. A replacement head can bind only an episode originally discovered awaiting the fold with null artifact; it is not a general exit for a pinned refused head.

Exact proposed wording: [reviewed contract package](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md).

### Choice 1

**Name the refusal in the task (Recommended).** First recommendation and ambitious road: add `artifact_proof_refused` to the contract's finite reasons for eligible unconfirmed episodes; preserve human-confirmed episodes and existing absorbing manual reasons, and derive the diagnosis consistently in the store, progress proof and operator read. Show the person responsible what requires attention without suggesting a contact occurred. Exact proposed amendment C below. Person cost: a named operator must resolve a visibly blocked handoff; even a later replacement authority cannot automatically revive an episode already manualized for this refusal. Help therefore depends on human action until the incumbent confirmation route completes it. The amendment and red-first journey add work before the claim. Existing human confirmation remains available; pinned authority cannot be silently replaced.

### Choice 2

**Keep the visible waiting state (Second recommendation).** Keep `proof_status=refused`, non-dispatchability and the applicable overdue page, with the limitation stated plainly. Person cost: an operator must combine the waiting state and proof detail to understand why help is blocked; the episode has no dedicated manual reason. No automatic contact is allowed in this road either.

Q26 — A campus has authoritatively ended the specific role that lawfully approved a notice. Should the approval continue for still-unentered recipients within its unchanged original scope and explicit validity, or require current approval first?

Conditions for both Q26 and Q27, regardless of your selections:

The choice concerns an authenticated institutional end of a specific approving-role grant, with verified recorder authority, affected family scope, effective/recorded times and append-only conflict/correction handling. Absence, off-shift status and a stale directory are not termination. Arrival order cannot settle conflicting institutional records; retraction cannot automatically revive authority or replay sends.

Before signing, a new approval eligible for inherited use must present and commit the exact notice/audience/content scope, approving grant and explicit absolute validity end. This is the notice's lawful validity, not an invented second lifetime. Fictional values remain properly registered; real campus seating retains its existing authority. No seven-day universal real limit is selected.

Legacy approvals are never rebound retroactively. Tokenless approvals retain R163's fresh-review requirement. A historical approval lacking the verifiable validity bound requires current bounded review of the genuinely unentered remainder before inherited use. Already-entered and uncertain operations retain their original identities, outcomes and reconciliation. The new remaining-scope review cannot resend completed recipients.

Every actual entry checks the selected rule together with current validity, revocation, scope/content, consent, freeze and all applicable gates. The complete LK/IF/AR plan must inventory mutations and concrete call sites and supply its compatible lock/order contract. A preliminary claim is not that final gate; no physical remote-recall promise follows. A current operational owner accepts responsibility but gains no approval authority merely by owning a task.

Expiry leaves unresolved duties visible. Renewal or extension requires applicable current approval; it cannot enlarge old authority silently. A replacement addition policy carries its own current reviewer, grant, artifact, commitment and supersession link. It preserves the original case approval's identity. Existing governed-handoff active-actor requirements remain unchanged.

Both roads include the common prospective and legacy contract above. Neither can fabricate a historical expiry or replay completed/uncertain delivery.

Evidence: the current reviewed case artifact and token have no committed validity end; a seven-day seed is introduced only at dispatch, and in-flight re-signing is refused. The policy has a separate commitment and approving grant. These options require the new bounded producers and independent witnesses described in the reviewed plan; neither is current behavior.

### Choice 1

First recommendation (Recommended) — bounded institutional continuity (ambitious). Continue under an accepted current operational owner until the original bound, revocation or an invalidating change. Show the authority change. This preserves timely delivery to people already lawfully approved and treats an institutional decision as a bounded act, rather than tying its life to staff tenure. Person cost: recipients may receive effects based on a former seat's judgment; present accountability, withdrawal and immutable limits must work. The substantial producer, review, race and recovery work is part of this road.

### Choice 2

Second recommendation — current authorized review of the remainder. Hold genuinely unentered recipients until a current authorized reviewer signs the exact remaining scope. Person benefit: current judgment precedes those effects. Person cost: a correct notice can be delayed by turnover, especially when no replacement reviewer is available. Named backup and visible overdue duties remain necessary; a task alone does not deliver the notice.

Q27 — Should a lawfully signed addition policy continue for unchanged within-envelope additions after its approving role ends, or require current policy approval first?

All common prospective and legacy conditions shown in Q26 apply regardless of your selections. The two choices are independent.

These are separate axes. Case continuity with current policy review is a substantive mixed road: original approved recipients continue while further additions wait. It is available explicitly, not treated as an implementation inconvenience. Fresh review of both remains available by selecting the second option twice. Notice extension never renews either authority automatically.

Evidence: the current reviewed case artifact and token have no committed validity end; a seven-day seed is introduced only at dispatch, and in-flight re-signing is refused. The policy has a separate commitment and approving grant. These options require the new bounded producers and independent witnesses described in the reviewed plan; neither is current behavior.

### Choice 1

First recommendation (Recommended) — bounded institutional continuity (ambitious; broader road). Continue under an accepted current operational owner within the intersection of signed policy validity and notice lifetime, until revocation or invalidating change. This protects timely lawful additions, including people with declared dependence. Person cost: new recipients can be reached under a former seat's judgment, so envelope enforcement, withdrawal, current accountability and exact admission are essential.

### Choice 2

Second recommendation — current policy review. Hold further unentered additions until a current authorized reviewer signs the same or a narrower envelope under a distinct new approval identity. Person benefit: current judgment precedes additional reach. Person cost: additions may wait during a staffing transition, including people needing timely protection. The old signer cannot be copied into the new approval, and task ownership cannot substitute for signing authority.

Q29 — Dependency-register home

Should §18 incorporate a maintained ordinary dependency register, or keep the maintained entries and authored review states inside the constitution?

The register is already required to be live from Phase1. The reviewed candidate contains199 present-source entries and explicitly remains incomplete: owners, justifications, scans and verified provenance are still owed. This choice approves no dependency and does not make that candidate current.

Both roads preserve E5.7’s pinned, scanned and justified T2+ standard, each new dependency’s flagged plan reason and Registry entry, independent review, dated correction history and fail-closed currentness.

This is a prospective home amendment only. Neither constitutional edit is ready to seat: the current document has2300 lines against E4.4’s1500-line limit; the pointer keeps2300 and the in-document alternative produces2508. A separately reviewed law-preserving loadability proposal and one exact composed constitution, including the separate R165 proposal, must precede your sealed act. Ordinary inventory and justification work continue meanwhile.

### Choice 1

First recommendation — maintained ordinary files with a §18 pointer (Recommended)

Maintain the facts at `evidence/dependencies/facts.v1.json`, the authored justifications and review states at `evidence/dependencies/justifications.v1.json`, and their schema, reproduction, verification and update rules at `evidence/dependencies/README.md`, incorporated as §18’s dependency register by your exact reviewed pointer.

Ordinary maintainers update those records with compatible source/version evidence, accountable reasons and the applicable T2+ plan/Registry/review links. Missing, stale, unmatched, unreviewed or security-unknown input cannot produce a current complete claim. Constitutional standards and other sealed changes remain yours.

Person cost: maintainers and independent reviewers must prevent drift and reconcile every dependency change; generated facts cannot do that judgment for them. Your burden is the complete home/pointer sitting and later reserved standard changes, rather than repeated sealed edits for ordinary entry maintenance.

**Most ambitious road:** a continuously reproducible and meaningfully reviewed register, with founder attention retained for the actual standards and reserved acts.

### Choice 2

Second recommendation — maintained entries inside the sealed Registry

Maintain the dependency entries and authored justification/review states in §18’s Dependency entries table. Generate source-bound candidate changes, complete the same reasons, scan/provenance and T2+ review work, and have you execute every qualifying constitutional update through its exact reviewed sealed ceremony.

Person cost: you and the reviewers carry recurring constitution diffs, pin/seal checks and amendment work for dependency/version/reason corrections. Corrections may wait for your sitting, increasing stale-entry risk and constitutional load. The same dependency-review depth remains necessary.

This retains the present constitutional location; generated proposals cannot amend it or approve dependencies.

Q30 — Should the six seeded audience-notice topics become the following prospective, versioned purpose-review policy, or remain an explicitly unratified descriptive vocabulary while its consumer and evidence are completed?

Evidence: the six exact main migration0085 seeds still say SEED AWAITING RATIFICATION. The independent topic/copy door (38517bytes, SHA25678950c4e026a0feb03c49bb240c8a14a3d3f132cde5e53bddd80736963ce9c13), section4, found this prospective policy choice ready. Current numbers and fictional-word permissions do not ratify symbolic policy. No current consumer was established in the four inspected source seams; that is a bounded finding.

Readiness limit: these options are ready for a prospective policy choice. Neither is an implementation acceptance or a blanket delegation of further policy changes.

Your selection would decide this exact prospective semantic contract. Operative source, independent evidence, outward-word seating and real activation remain separately owed.

### Choice 1

First recommendation (Recommended) — adopt the purpose-review policy prospectively.

Adopt these six symbols and subject meanings:

- `emergency_alert`: imminent danger to life or safety; the seeded description “the class that overrides holds” operates only through the actual qualifying facts and existing governing emergency authority.
- `safety_notice`: a safety condition needing awareness, not evacuation.
- `service_disruption`: utilities, facilities and transit; continuity of daily service.
- `health_advisory`: public-health guidance to a defined campus audience.
- `administrative_required`: action a member must take with an institutional deadline.
- `community_notice`: the routine voice of events, closures and the ordinary campus day.

Adopt the following complete semantic contract:

1. Topic describes subject and purpose. It remains separate from lifecycle, urgency, approver authority, recipient scope, consent, cap, freeze, shadow and recovery state.
2. A topic assignment is an assertion. A model may propose it; the existing artifact review checks its supported facts, applicable purpose profile and visible meaning. It creates no separate unbounded approval queue.
3. Emergency review names supported imminent-danger facts, their epistemic basis and the applicable lawful emergency authority. Safety review distinguishes awareness from evacuation. Service review identifies the changed service, alternatives, owner and update while preserving dependency/high-need facts. Health review identifies supported public-health authority, guidance and defined audience without inferring a recipient’s condition. Administrative review substantiates the institution’s actual requirement, applicable people, deadline and blocked-person route. Community review substantiates the ordinary condition and useful action without treating it as a risk default.
4. A label alone grants no new sending, consent, audience, freeze, cap, privacy or approval power. Actual facts and existing law retain every selected emergency, life-safety, harm, high-need, quiet-hour, STOP, correction, shield and human-relay duty. Topic classification cannot downgrade those duties.
5. Unknown or mixed assignment is explicit. It is neither a seventh topic nor a default to community or emergency. A supported multi-topic set retains each material subject and review profile, with coherent action and lawful audience. It accumulates no override privileges. The exact representation remains engineering work.
6. Initial notices, updates and corrections may use the reviewed purpose profile within their own authority. Clarify, reporter ride-back and affected-sample asks may retain internal subject context but receive no audience-notice authority from it. Emergency handoff retains its separate standing artifact and recovery contract.
7. Missing topic metadata cannot delay an existing lawful immediate safety action or create a universal delivery veto. It does not excuse any existing token, epoch, expiry, consent or other refusal. A fallback uses an already lawful route and artifact, without substituting unapproved words.
8. The operative policy is versioned and append-only. Artifact approvals bind their actual reviewed meaning and release where material. Later policy cannot silently reinterpret old approval. Historical absence remains absence; any retrospective classification is separately attributed.
9. Historical meaning is preserved while current ancestor privacy and protected-existence rules govern every read, derived view and export. An unresolvable release cannot be called ratified or conforming.
10. This selection adopts the prospective semantic contract. Before operative use or capability completion, root must provide the exact source/API consumer, compatibility and artifact bindings, independent positive/negative evidence and applicable unit doors. All outward labels retain their separate R201 seating/rendering conditions; real/provider activation and pending reserved questions remain separate.

**Person costs:** the full consumer requires profile/version work and reviewer attention. A poor implementation could delay urgent communication or create false confidence from a label; the explicit safety and authority boundaries forbid those failures. Operators gain clearer subject review, and people are less exposed to unsupported emergency, health or institutional claims. Founder word seating and real activation still require their own acts.

This is the most ambitious prepared road because it completes the semantic policy rather than leaving the seed permanently descriptive.

### Choice 2

Second recommendation — keep the descriptive vocabulary bounded.

Keep all six historical rows and their awaiting-ratification status. Permit a separately authorized internal descriptive consumer to record supported classification notes and policy preparation, subject to role and current privacy scope. It must explicitly identify the vocabulary as seeded and awaiting ratification.

The descriptive consumer grants no topic-derived urgency, consent, audience, cap, freeze, shadow or approval power. It creates no new obligation or sensitive inference, does not default unresolved risk to a topic, does not suppress existing safety duties and does not reinterpret historic approvals. Every selected substantive protection remains in force. Any outward words retain R201’s conditions.

Root continues the full policy and consumer preparation. Before claiming operative topic-policy conformance, using topic to affect a send decision, or claiming the topic capability complete, root must supply the complete versioned policy, exact consumer and independent evidence and obtain the retained symbolic-policy act. Do not delete the rows, restore “at the pilot,” or report this interim choice as permanent fulfillment.

**Person costs:** the interim is weaker. Reviewers and recipients have less reliable subject context, and the system cannot claim topic-specific conformance. That limitation must remain visible in the capability record. It avoids premature authority claims while preparation continues, but does not reduce the promised completion obligation.

## Visible remaining preparation — no decision requested yet

- Q22, paid-run monthly cap: actual complete workload cost, enforceable exposure and current allocation evidence are still owed. No invented total or time estimate is offered.
- Constitutional loading structure: the investigator has prepared two concrete roads (bounded root plus sealed executable companion; bounded single file with layer and byte limits). A different checker has not yet reviewed the report. Both change reserved constitutional policy.
- Judge charter: the proposed narrow charter and early capability trigger require independent review of the complete prospective grant and redress duties. Current missing implementation or real appointments must not be mistaken for a reason to defer preparing the policy choice.

These are tasks for the hand and its independent checkers. They do not make the founder the blocker. Already selected sealed-file sittings, word seating and real acts remain separately tracked; they are not unanswered policy votes.


## All eight consolidated questions answered — 2026-10-01T23:00:11.644669+00:00

The founder selected the first recommendation on every item in call_WXomU5GYRI6mtq9OnLHxUOwp. Root compared each exact question and answer to the saved v2 payload; all eight matched. Full answers are preserved in RULINGS_2026-09-30.md.

| Question | Founder ruling | Selected road |
|---|---:|---|
| Q21 | 218 | Relevant crisis/confidential resource on the person’s screen |
| Q23 | 222 | Bound receipt store and refuse distinguishable substitution |
| Q24 | 223 | Specific invalid-entry-evidence diagnosis |
| Q25 | 224 | Explicit refused-authority manual task |
| Q26 | 225 | Bounded case approval continuity |
| Q27 | 226 | Bounded addition-policy continuity |
| Q29 | 227 | Ordinary dependency files incorporated by §18 pointer |
| Q30 | 228 | Complete prospective versioned topic policy |

Q28 was already answered as221. No presented question remains unanswered. Q22 remains evidence-gated; constitutional loadability and Judge-charter preparation are under independent review. These preparation duties belong to the hand. Actual sealed sittings, word seating and real acts remain distinct.
