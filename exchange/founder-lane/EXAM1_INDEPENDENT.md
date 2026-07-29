# EXAM1 — Independent Examination

**Scope.** Independent re-examination of `GROUNDWORK.md` §0–§10, `ARCHITECTURE.md`, `DECISIONS.md` D-001–D-052, `FORKS.md`, `RESEARCH.md`, the pinned covenant and engineering constitution, and the sister implementations as behavioral references. The examination treated prior verdict labels as non-authoritative and reconstructed executable traces from the committed mechanics. Restricted vault material informed orientation only; none is reproduced here.

**Method.** A claim survives only if its implementation can be made unambiguous, its adverse path can be exercised with fictional data, and its pass condition cannot be met while the intended protection fails. Findings below state the smallest falsifiable consequence I could derive. Items beneath that bar were discarded as noise.

## Findings

### X-1 — P0 — A rejected or withdrawn protect-track notice can silently complete the card

**Claim.** The committed protect-track state machine permits a card with known impacted audiences to resolve after every notice draft is rejected or withdrawn, without requiring either delivery or an explicit determination that no notice is owed. That is a legal silent-suffering path.

**Evidence.** `ARCHITECTURE.md` §5.5 defines `rejected` and `withdrawn` as notice terminal states. Section 5.9 defines `protect_complete` as every required notice being terminal, and then permits card resolution when both tracks are complete. D-027 introduced independent resolve/protect completion specifically to prevent a resolved defect from erasing the duty to protect people, but the terminal predicate equates “the notice was disposed of” with “the duty was discharged.” AC-1 exercises a positive two-track path; it does not pin the negative path in which an impacted audience exists but no notice is dispatched.

**Falsifiable consequence.** Create a fictional card for `example.edu` with one required audience, verify the resolve track, create its notice, reject or withdraw that notice, and run the completion transition. If the card reaches `resolved` with zero dispatch records and without a separately approved `no_impact_beyond_repair` determination, the claim is proven.

**Closure evidence.** A protect obligation needs its own disposition predicate. Rejection or withdrawal may terminate a draft, but must not discharge the obligation unless a separately accountable decision records why notification is no longer owed. A negative AC must prove that draft disposal alone cannot complete the protect track.

### X-2 — P1 — Emergency handoff is an external send with no defined approval authority

**Claim.** The universal approval invariant and the instant emergency-handoff mechanic cannot both be implemented as written.

**Evidence.** `ARCHITECTURE.md` §5.4 says every send, without exception, is approved; §5.6 says a named human approves every send until a later ratified rung changes that rule. Yet §5.1 makes the model-free emergency tripwire automatic, and §5.8 says the emergency handoff projection engages a channel. No per-case approval step, ratified standing authorization, or bounded pre-approved envelope is defined for that dispatch. AC-2 says dispatch without approval must be impossible at all three locks.

**Falsifiable consequence.** Execute an affirmative fictional emergency control from a fresh report. An implementation that waits for case approval violates the promised immediate handoff; one that sends immediately either fails AC-2 or embeds an undocumented exception to the universal invariant.

**Closure evidence.** The build needs one explicit authority model for emergency handoff and an AC that proves both latency and authorization. A standing authorization can satisfy the invariant only if its scope, recipient, content boundary, expiry, revocation, and audit representation are pinned.

### X-3 — P1 — The canonical card state machine mixes mutually orthogonal state dimensions

**Claim.** The canonical transition list cannot be represented faithfully as the single state machine it describes.

**Evidence.** `ARCHITECTURE.md` §5.9 calls transition into `stale_escalated` a “self-loop,” although a transition to a different status is not a self-loop. The same section allows transition from any state to `redirected_emergency` as an “overlay” while the ordinary tracks continue. A scalar canonical status cannot simultaneously preserve the card’s base phase, represent an emergency overlay, and record repeated escalation events. The section also assigns completion guards to the two tracks, showing that these dimensions already have independent lifecycles.

**Falsifiable consequence.** Implement the specification with one `status` field. After a card in `routed` is emergency-redirected and then ages past a waiting-task deadline, either the base phase is lost, the emergency marker is lost, the stale event becomes illegal, or a combinatorial undeclared status is required.

**Closure evidence.** Generate the transition table after separating at least card phase, resolve-track phase, protect-track phase, emergency handoff state, and escalation events/tasks. State-machine tests should prove commutation where overlays do not halt the base flow.

### X-4 — P1 — External side effects are checked before dispatch but not fenced against concurrent change

**Claim.** The action plane has preflight checks, but no atomic claim or version fence prevents authorization from changing between the final check and the provider call. The same missing concurrency primitive can duplicate foreign-system creation.

**Evidence.** `ARCHITECTURE.md` §5.6 requires workers to recheck approval, render hash, policy caps, and kill switch before any provider call. It does not define a transactional send claim, lease, authorization epoch, compare-and-swap condition, or post-call reconciliation state that binds those facts across the non-transactional provider boundary. Section 5.3 describes CMMS search-then-create within one poll cycle, but two workers can both search before either creates. Section 8.2 names an outbox without specifying claim, expiry, retry, idempotency, or crash-recovery mechanics. D-048 records this class of missing Postgres orchestration semantics, but the mechanics remain absent from the build specification.

**Falsifiable consequence.** In one test, pause a worker immediately after its final approval check, revoke approval or engage send-freeze, then resume it; an unfenced worker still calls the provider. In another, run two CMMS reconciliation workers against the same absent correlation key; both may create a foreign object.

**Closure evidence.** Pin a claim/lease and authorization-version protocol for every external effect, including expiry, renewal, provider idempotency keys, ambiguous-result recovery, dead-letter behavior, and a reconciliation proof. Concurrent and crash-injection ACs must fail any stale claimant or duplicate creator.

### X-5 — P1 — Semantic embeddings are an undeclared derived-person-data class

**Claim.** Phase 1 depends on vectorized episodic memory, but the package does not specify how embeddings are produced, governed, erased, held, or rebuilt.

**Evidence.** `ARCHITECTURE.md` §6.5 places pgvector embeddings over episodic memory, and U5 depends on semantic retrieval. Section 6.7 registers lifecycle clocks for report content, identity classes, AI runs, memberships, and proofing artifacts, but not embedding rows. Section 5.0 defines shielding rules for model outputs and merges but not for embedding generation. No embedding model, execution locality, provider flow, version pin, or rebuild contract appears in the pinned stack decisions.

**Falsifiable consequence.** Shred a fictional source memory and then query its former neighborhood. If its vector remains retrievable, person-derived meaning survives the declared clock. Conversely, a clean implementation of U5 cannot begin without silently selecting a new model/provider and data flow not authorized by the package.

**Closure evidence.** Register embeddings as derived governed data with lineage to source rows, a deletion/hold rule, tenant and shield boundary, model/version metadata, rebuild semantics, and an explicit execution/provider decision. An AC should prove source erasure makes the derived vector unavailable on the same clock.

### X-6 — P1 — Audience narrowing and stale-recipient suppression are conflated

**Claim.** The rule that removals from an active audience never auto-apply protects against quiet coverage loss, but it can also keep an invalid or reassigned delivery handle active until an operator ratifies removal.

**Evidence.** `ARCHITECTURE.md` §5.5 and D-026 apply the never-auto-remove rule to active audience membership without distinguishing a proposed reduction in coverage from revocation of a particular reach handle. The package separately recognizes membership changes, identity lifecycle, and delivery honesty, but defines no immediate suppression path for opt-out, account closure, confirmed departure, or handle reassignment while preserving the obligation to reach the underlying audience another way.

**Falsifiable consequence.** Start a multi-week fictional notice sequence for `example.edu`, then mark one recipient handle as reassigned. If the system continues sending protected updates to that handle pending ratification, it discloses information to the wrong recipient; if it removes the audience obligation entirely, it silently narrows protection.

**Closure evidence.** Distinguish the audience obligation from its current reach endpoints. Endpoint invalidation should suppress the stale endpoint immediately and audibly while opening a waiting task to restore valid reach; only narrowing the obligation itself should require the existing ratification path.

### X-7 — P1 — The five-second degraded path is not guaranteed at the onset of an outage

**Claim.** The breaker design can meet the degraded latency floor only after it has detected an outage; the first reports after a healthy-to-blackhole transition may wait for the much longer model-call deadline.

**Evidence.** `ARCHITECTURE.md` §5.1 allows a 10-second p95 and 30-second hard model-call timeout. The breaker opens from a rolling failure window and then selects raw triage. Section 8.1 and AC-5 require degraded raw triage in at most five seconds. A test that begins with the breaker already open does not exercise the onset interval.

**Falsifiable consequence.** Begin with a healthy closed breaker, then blackhole the next provider call. If the first fictional report waits beyond five seconds before receiving raw triage, the degraded promise and AC-5’s intended protection are false at the moment users most need them.

**Closure evidence.** The latency contract needs an onset mechanism—such as a sub-five-second fallback deadline or an independently maintained health state—and an AC that transitions from healthy to blackholed during the report rather than pre-opening the breaker.

### X-8 — P1 — The human-capacity build gate remains unfilled while the record declares only the vault sitting outstanding

**Claim.** The package’s own pre-build requirement for a founder-authored human-capacity model is not complete, yet the latest readiness record narrows remaining work to the physical ratification sitting.

**Evidence.** D-046 makes the human-capacity model a before-Phase-1 requirement. `GROUNDWORK.md` §7e still contains unfilled operator coverage, Phase 1 target, load equation, and witness fields. D-048 and D-049 characterize the remaining gate as the physical vault sitting, omitting this quantitative capacity closure. This is a contradiction in the record’s claim about its own build readiness, not a request for more speculative planning.

**Falsifiable consequence.** Complete the physical sitting and evaluate the written build gate. Under the latest readiness claim, implementation can open even though no equation demonstrates that expected reports, approvals, notices, escalations, and exceptions fit available named-human capacity.

**Closure evidence.** Keep the build gate closed until the existing §7e fields are populated and the result is tested against the Phase 1 slice, including peak and absence coverage. The readiness ledger should name both remaining acts until both are complete.

### X-9 — P1 — AC-7 can certify an inaccessible critical workflow

**Claim.** The accessibility acceptance criterion measures static conformance and readability, not whether a person using assistive technology can complete the critical reporting and approval workflows.

**Evidence.** D-008 explicitly notes that only a minority of accessibility success criteria are fully automatable and calls for manual assistive-technology passes. `GROUNDWORK.md` AC-7 requires axe, readability, and degraded-profile render checks, but pins no keyboard-only or screen-reader task completion, focus order and recovery, live-status announcement, zoom/reflow, or manual assistive-technology exit bar. It nevertheless labels the accessibility floor green.

**Falsifiable consequence.** Build a page with valid labels and no axe violations whose route transition drops focus and whose async approval result is never announced. AC-7 can pass while a screen-reader user cannot complete the protected task.

**Closure evidence.** Add named critical-task scripts with keyboard-only and at least one manual screen-reader pass, explicit focus and announcement assertions, and zoom/reflow checks. Automated tooling remains a useful necessary layer, not the sufficient gate.

### X-10 — P1 — The SAML bundle lacks a required non-reassignable subject identifier

**Claim.** The default identity bundle can bind durable proof and membership history to an identifier that an institution may reassign.

**Evidence.** `ARCHITECTURE.md` §7.1 names `eduPersonPrincipalName`, affiliation, mail, and display name, but does not require `subject-id`, `pairwise-id`, or another explicitly non-reassignable persistent identifier. The Shibboleth identity guidance classifies `eduPersonPrincipalName` as potentially reassignable and distinguishes the newer opaque subject identifier formats as non-reassignable. See [Shibboleth: NameIdentifiers](https://shibboleth.atlassian.net/wiki/spaces/CONCEPT/pages/928645231/NameIdentifiers).

**Falsifiable consequence.** Let a fictional institution reassign an old principal name. If the new holder is joined to the former holder’s notice acknowledgements, proof links, or own-record view, the system has created a false identity continuity; refusing the login instead exposes the missing migration and recovery contract.

**Closure evidence.** Require a non-reassignable subject identifier in the launch bundle, define tenant-scoped keying and account-link recovery, and test rename, reassignment, duplicate assertion, and identifier migration cases.

### X-11 — P2 — An earlier acceptance-criterion decision has no successor pointer

**Claim.** The decision record contains a locally stale description of the build contract that can misorient an implementer who reads decisions as the compact index.

**Evidence.** D-016 says the build path consists of AC-1 through AC-12. The current `GROUNDWORK.md` contains AC-1 through AC-16, added by later ratified work, but D-016 has no visible successor note pointing to the expanded set. The authoritative deliverable is internally discoverable, so this does not invalidate the package; it weakens append-only navigability.

**Falsifiable consequence.** Give an implementer only the decision index and ask for the ratified acceptance set. A reasonable extraction returns twelve criteria and omits four committed gates.

**Closure evidence.** An append-only successor note or decision index can state that the current set is AC-1 through AC-16 and point to the records that added the later criteria.

## WITHSTOOD

The following commitments withstood independent attack. “Withstood” means I found no specific counterexample above the challenge bar; it does not turn a design claim into runtime proof.

- **W-1 — The substrate boundary.** The Postgres-first memory substrate, Python spine, TypeScript surface seam, and refusal to place a memory product in the critical path remain coherent and reversible.
- **W-2 — SDK-thin execution truth.** Treating the agent SDK as an integration surface while retaining workflow truth in durable application state is the right fault boundary. X-4 concerns missing descended mechanics, not the boundary itself.
- **W-3 — Layered proof.** Commitments, canonical serialization, external anchoring, an open verifier, explicit restoration, and retention-aware verification compose into a materially stronger proof model than a single application audit log.
- **W-4 — Delivery honesty.** Separating provider acceptance, delivery evidence, acknowledgement, and inferred reach withstands scrutiny; the package does not knowingly call provider acceptance “delivery.”
- **W-5 — Approval set-binding.** Binding approval to the rendered artifact, recipient set, channel, and policy context is structurally sound. X-4 identifies the later concurrency gap at effect time.
- **W-6 — Reporter shielding.** Structural separation of identifying material, inherited shielding across derived artifacts, and prohibition on model authority over emergency routing form a defensible trust boundary.
- **W-7 — Model-free emergency floor.** Keeping affirmative emergency control and deterministic tripwires outside model discretion is necessary and correctly preserved. X-2 concerns the authority for the resulting external dispatch.
- **W-8 — Independent protect and resolve tracks.** The two-track concept is necessary and survives; X-1 is a defect in the protect completion predicate, not a case for recombining the tracks.
- **W-9 — Typed foreign projections.** Treating CMMS, messaging, and similar integrations as projections with correlation and reconciliation rather than as canonical truth remains the correct systems boundary.
- **W-10 — Bitemporal graph releases.** Versioned graph facts, release validation, and historical reconstruction are proportionate to a system that must explain what it believed and when.
- **W-11 — Correction, appeal, and own-record posture.** The separation of append-only correction, accountable appeal, scoped own-record access, and honest expiration markers is internally coherent.
- **W-12 — Phased crossings.** The runged progression from draft-only behavior toward bounded action, with explicit crossing gates and revocation, is a sound way to make increased authority earned rather than assumed.

## Staked verdict

The groundwork remains a credible build constitution and I would not unwind its platform, proof, shielding, graph, or phased-authority verdicts. I would not, however, certify Phase 1 as open. X-1 is a legal path to silence after acknowledged impact and is a person-risk defect. X-2 through X-10 are build-blocking ambiguities or missing mechanics whose failures can be demonstrated without exotic conditions. The package is therefore **architecturally withstood but not yet executable at its own claimed safety floor**. My stake is that closing these findings with generated transition tests, concurrency fault injection, lifecycle proofs, identity reassignment tests, and human-task accessibility evidence will strengthen the existing direction; avoiding them will cause at least one committed invariant to be violated by a conforming implementation.
