# HON offline F1/F2 cure — root independent static review

T0, off cliff. Root is the different checker of B's proposed protocol; root has authored neither that protocol nor source/witness implementation. This is a static contract review. No product or candidate execution, import, OS trial, provider call or account/private/held-source read occurred. Review clock: 2026-10-02; collection follows the 00:22:35 UTC root checkpoint. No guard refusal occurred.

## Decision

The original missing header bytes and typed-record widths are repaired. The expiry contract correctly preserves prior durable liability, forbids another decoder budget and requires successful owned-child reap before normal unlock. Retain those changes.

**The contract still needs a short literal clarification before implementation dispatch:** define per-type semantic keys and complete tie ordering, settle ENCODE request ordering, and cover expiry when no child is currently owned. Conditional numeric-field presence should be made explicit in that same table. These are ordinary engineering corrections; they require no founder choice and do not reduce the witness obligations.

No runtime, monetary bound, measured expectation, Q22 readiness or full F1–F3 acceptance follows.

## Inputs and read coverage

- Complete candidate: `investigations/CODEX-HON-OFFLINE-F1-F2-EXACT-CURE-REPORT-2026-10-02.md`, 19743 bytes, SHA256 `e4c6c4c2decaeca2e623cd28ec38d454ada2db84f0537107eeefcb3eb085dd56`, lines1–282. A combined tool response truncated unrelated preceding material; candidate was reread separately in full with line numbers.
- Complete previous independent recheck: `doors/CODEX-HON-OFFLINE-C1-C5-INDEPENDENT-RECHECK-2026-10-01.md`, 22837 bytes, SHA256 `5cad41d0dec308a815a30f3fca5982d8d9713eef78dc053390a3d21c98caa26e`, lines1–320.
- Retained governing contract: `investigations/CODEX-HON-OFFLINE-C1-C5-CORRECTION-2026-10-01.md`, 61972 bytes, SHA256 `7e36d71b56406a3be2b92be217ece75de15be47b4004b9705277ebc327938e33`. Read the complete supervision and accounting clauses1–372, relevant file/interface declarations374–403, runtime allotment545–603, and restart/cost/closure842–951. Other clauses are not newly certified by this review.
- Actual PR235:2247–2257 and the pertinent PS52–62 rows, including output-only PS57 and complete-campaign versus exercise scope issue in PS61.

## Confirmed repairs

1. Header offsets cover exactly64 bytes: `4+1+1+1+1+4+4+8+32+8`. Magic and version are literal. Every payload is bounded before acceptance; sequence, zero fields, frame digest, START/END reconciliation and EOF/reaped-exit requirements are explicit.
2. Record offsets cover exactly512 bytes: `1+1+2+2+2+4+4+128+4*65+2*32+44`. Numeric absence cannot become zero. Digits are validated before conversion; overflow refuses without clipping liability.
3. `8388608 + 1024*512 + 4096*64 + 262144 = 9437184` bytes. Simultaneous frame/count/stream limits are compatible; separately maximal terms need not all be attainable. PS57 governs framed output. Giving ENCODE input its own bounded counters does not itself weaken that output limit; total duplex bytes are not thereby9MiB.
4. Eight fixed operations and12 record types are enumerated. Canonical output remains opaque in the parent and requires the held-descriptor supervised validation before publication.
5. Cumulative partial liability is retained. No maximum-single-receipt shortcut, unknown-as-zero, automatic refund on timeout, reminted attempt or historical acknowledgement is admitted.
6. The expired branch relies on already durable intent/period/reservation anchors. It permits no new post-deadline encoder/validator or unsupervised substitute. Failed or ambiguous termination/reap remains operational error and cannot count as successful timeout evidence. Later recovery acknowledges only its own newly established durable act.

## F1-A — complete record keys and tie order (P1, implementation contract)

Candidate199 orders facts by type, slot and index, then rejects duplicate semantic keys. It does not define those keys. VALIDATION186 leaves slot/index unused; operation8:210 requires a VALIDATION for each admitted generation/marker FD. Two different valid held descriptors therefore both have sort tuple `(11,0,0)`, while their IDs and digests differ. Their required receipt order and duplicate test are unspecified.

A parser choosing `(type,slot,index)` as identity could reject a legitimate multi-FD validation. One choosing `(type,ID)` could accept records in different byte orders while each encoder claims to follow the listed ordering. This is a falsifiable contract divergence, not an observed implementation failure.

**Required cure:** define each type's exact semantic key, mapping to the external issued slot/ID table, and a total ordering including a deterministic tie rule. Define duplicate versus conflicting duplicate behavior. A generation and its marker must both remain separately bound to their held descriptors, expected identities and predecessor coverage. Do not reduce operation8 to one receipt to avoid the ambiguity.

## F1-B — request ordering and conditional presence (P2, same clarification)

Candidate109 says ENCODE input uses the same grammar. Candidate199 assigns increasing-type ordering to successful replies. Candidate212 then says the parent request contains START, TRANSACTION and its complete typed plan, then TERMINAL. The latter could be a contents list rather than a mandatory order; the document does not say which. TRANSACTION type9 sorts after plan types6–8.

**Required cure:** give one literal ENCODE request sequence and explicitly state whether the fact ordering is the reply order or an operation-specific exception. Neither interpretation is accepted merely because it is convenient for the implementer.

Candidate150/172 requires listed fields and zeroes unused fields; TRANSACTION184 and VALIDATION186 make N2 conditionally unused. The specific conditional statement can reasonably override the general rule, so this alone is not evidence of a broken protocol. Still supply exact per-action/per-operation presence masks: absent N2 means cleared bit and65 zero bytes; a present numeric zero has the presence bit set and canonical `0`. Apply the same clarity to conditional RECOVERY digest and unknown AMOUNT operands. This closes an avoidable encoder/checker disagreement in the same finite table.

## F2-A — expiry between child phases (P1, implementation contract)

The retained lifecycle uses sequential children sharing one deadline (retained contract108–119,195–197). After a child has been successfully reaped, time can reach D before the next phase is admitted. Candidate233–241 always transitions through terminating and reaping the exact owned child. Candidate248–257 supplies no explicit no-current-child branch.

**Required cure:** distinguish no child admitted/already reaped, a currently owned unreaped child, and ambiguous ownership. With no current child, do not signal a remembered PID or manufacture a reap; close only actually owned transport handles, retain conservative evidence/liability and perform the already specified checked release. With an owned unreaped child, retain exact-identity termination/reap. With ambiguous ownership, retain the specified operational error and prohibit unsafe normal unlock. All branches retain the original deadline and start no new parser, child, persistence transaction or budget.

This does not require a hard kernel-time guarantee. Actual ownership, signal/reap and filesystem behavior remain witness prerequisites.

## Independence and next dispatch

PR235:2251 and the previous door:306 call for a distinct witness planner. Root initially sent the F3 draft to the contract maker B, then withdrew that assignment after checking those clauses. B reports no new F3 files. That aborted assignment supplies no independent schedule and must not be counted as the required handoff. A different planner must own F3; a later different checker must assess it. Root's delegation correction is an ordinary routing correction, not a weakening of PR235.

B may provide one appended F1/F2 erratum addressing only the findings above, with exact changed protocol clauses and table. Preserve previous artifacts; do not rewrite their history. Root will check it independently. No new infrastructure, lower coverage target or founder question is needed to settle these points.

## Append-only recheck — literal erratum independently accepted at specification level

2026-10-02. Root read the entire128-line erratum,12459 bytes,SHA256d4419465caf9b713a7f4a17c21d473a546c63e83100c4052c5262465aa269f32. Root independently checked all16 masks against the stated bit assignments and per-type fields; values match. The twelve semantic keys and separate total ordering preserve distinct held generation/marker receipts and reject duplicate/conflicting identities. ENCODE has one explicit6→7→8→9 fact sequence. Required numeric zero and absence are distinct. NONE/REAPED,OWNED_UNREAPED andAMBIGUOUS branches cover expiry without a current child and preserve the original deadline, ownership and liabilities. No remembered PID is used.

**F1-A,F1-B andF2-A are cured as literal specification.** Together with the retained19743-byte cure, this closes the prior F1/F2 specification gaps under PR235. It does not accept implementation or prove runtime behavior. F3's distinct-planner schedule, full independent plan acceptance, actual runtime/process/filesystem support and meaningful behavioral evidence remain required before the applicable implementation/witness dispatch. Monetary bound, measured expectation and Q22 remain unavailable.

The earlier finding text remains unchanged above. Maker B and checker root differ; no source implementation or acceptance witness was authored or executed by root. D now owns the separate F3 schedule under the new5393-byte distinct-planner brief; B's withdrawn assignment created no output. No relaxation of PR235's independence requirement occurs.
