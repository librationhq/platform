# Independent review of the ratification-recovery decision

2026-09-19 · `/root/runtime_preflight_review` · T0/off-cliff advisory policy-direction review. I authored none of the candidate. Only this review was written; no product/source changes, imports, SQL, Docker, Git, private/parked reads or execution occurred. This is not ratification, enactment or implementation approval.

## Initial text reviewed

`RATIFICATION-RECOVERY-DECISION.md`, SHA-256 `e53cbdc403a60f9f8f1bb8c50ae76387f97013cbe88868b39f7831ea6805e716`, read in full. Source reasoning is additionally bound by the existing retention review and supplement; I rechecked candidate02's claim selection and selected 0128's source/publication constraints.

**One consequential scope correction is required before presenting this version for adoption.** The seven clauses otherwise describe an appropriately bounded present-day human replacement: current case authority, exact reviewed sources, explicit reason and missing evidence, actual publication plus a distinct durable disposition, preservation of the old outcome, no retrospective attribution, and no automatic release of other safety/access/approval constraints. They correctly separate discharge of named sources from qualification of unknown population history and keep exact vocabulary/contracts, reviews, landing and real-use activation outstanding.

## P1 — Do not discharge a source that can later regain claim authority

Initial clauses 2–4 apply to an identified unresolved source without limiting its publication state. The motivating immutable-outcome argument establishes nonpublication for a **terminal quarantined identity**, not every pending identity. Selected `0128:36–58` permits exact publication of a current pending source; its immutable one-outcome rule only fixes that result once an outcome exists. Candidate02 `worker.py:917–921` still selects greatest folded `seq`.

Consequently, the initial text could permit a current replacement/disposition while an original pending source remains capable of later publication. That old source could then become the selected newest folded claim, undoing the intended operational replacement. Transaction-start/stage/fold ordering is explicitly not a chronological guarantee under 0123; the decision must not depend on it. “No unnamed source is discharged” does not close this named-source race.

The root accepted the finding and proposed this correction during review:

- Eligible originals are terminal quarantined sources, or raw-erased sources demonstrably unable to publish or be recreated under enforced identity/publication guards. A missing row alone proves neither property.
- A source still capable of publication is excluded; this direction does not cancel a live pending publication.
- If original publication or eligibility changes during review, confirmation invalidates and the case follows the current published-ratification rules.
- No discharge may leave an original source able to regain current routing authority; greatest-folded-sequence semantics stay unchanged.

**That correction is sufficient at the policy-direction level**, provided the nonpublication/nonrecreation condition is a current enforced property, not an operator assertion. Exact review binding and the disposition boundary must cover eligibility and its races. How the existing owner/guards enforce that condition is ordinary implementation work; it need not become an additional founder policy fork. It covers genuinely erased pending sources without retroactively cancelling still-publishable ones. The revised document itself remains to be read and hash-bound before a final presentation-readiness finding.

## Decision clarity and residual costs

The preferred course fairly delegates current judgment to an operator who already has authority for this case; it does not claim that ordinary ratification authority already authorized historical discharge. The separate disposition is the new substantive authority being requested. Applicable plural-human/freeze requirements, current access and original immutable outcomes remain. A presently authorized operator is not thereby authorized to reconstruct inaccessible old content or another person's identity.

The remaining loss should be explicit: missing historical content may have contained material safety facts. Current assessment cannot reconstruct or prove the absence of those facts. The founder is choosing a bounded current judgment when adequate grounds exist, with truthful uncertainty; insufficient grounds still leave the obligation unresolved. Existing safety constraints help, but their continued presence is not proof that erased, unpublished information had already reached them. This is a risk disclosure within the proposed choice, not a demand for another mechanism or question.

The founder-by-founder alternative is credible as a temporary retained-control choice, and its availability/scale cost is stated honestly. Clarify that each such disposition still needs appropriate enacted authority, exact source binding and the same privacy, safety, evidence and race constraints. It is not permission to manually clear a flag or reuse `reconciled_at`; until a lawful disposition exists, deferral remains. That is wording precision, not a third policy option.

No new storage design, general cancellation authority, retrospective attribution power, recipient permission or retention duration is needed to present this direction. Capture, coverage, producer honesty and metadata visibility can progress independently. Neither option restores unknown population coverage or completes the operator recovery journey before the exact governed contracts and behavior are implemented and qualified.

## Review state

Initial candidate: **revise before presenting for adoption**, for the source-eligibility/late-publication gap above. Root's proposed correction: **adequate in direction**, pending exact revised text. The independent review is advisory; the founder retains the substantive decision.

## Follow-up: corrected exact proposal

I subsequently read the complete 132-line candidate at SHA-256 `26b290b6db9fdf80446cd1c6e2343960aecd2c730f9358cdd204b3bc43823cde`. Its appended “Required scope qualification after independent challenge” explicitly narrows clauses 1–4; it is part of the proposal rather than optional implementation advice.

Lines 114–122 supply the required restriction: terminal quarantine or enforced nonpublication/nonrecreation, no reliance on mere absence or a human finality assertion, exact eligibility binding, atomic recheck and invalidation on concurrent publication or material change. Still-publishable sources remain unresolved, and published originals retain their existing semantics. This cures the initial P1 policy-scope finding without authorizing cancellation of a live pending act or changing claim ordering. The actual guards and race tests remain implementation/qualification obligations, not claimed achievements.

Lines 124–132 also disclose irrecoverable safety information and explicitly retain the same source-bound evidence/privacy/safety and enactment bars for individual founder dispositions. Both requested wording refinements are satisfied.

**Final finding: ready to present this exact corrected proposal for the founder's decision; no remaining material policy-direction gap identified in this review.** The first recommendation is clearly preferred for bounded operational autonomy, and the second fairly preserves direct control at the cost of founder availability and an incomplete general operator journey. Choosing the direction is not ratifying an as-yet unwritten vocabulary/contract, restoring unknown historical coverage, implementing a recovery act, lifting a parked-package hold or authorizing real use. This advisory review supplies none of those acts.
