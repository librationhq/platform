Saved verbatim from independent reviewer5216 round2; 2026-10-16 21:41:34 IST.

Independent reviewer 5216, round two — T2, off-cliff, static-only.

**F1, F2 and F4 are corrected for the previously reported examples. F3 is partially corrected but remains open. Two P2 defects remain in the new ownership contract.** I do not clear the common core yet. NOT_READY remains unconditional; no acceptance escape was established.

The registered round-two brief matched:

```text
fcd4024ac6930ed082c539212c8b53054ea5c2ba34af5c2fe23e9f84dad64590
```

Report, manifest, focused patch, source, tests and unchanged fixture matched every supplied pin. The saved prior review matched `e470ece6…138f72f6`. Rechecked round-one source/test/manifest/report pins remain unchanged. The round-two fixture compares byte-identical to round one.

**Prior finding dispositions**

- **F1 — corrected statically.** `grade_run260` now rejects the entire observed inversion map, including inversions keyed to setup peers. O060/O065 negative witnesses assert the specific reason and pair attribution; a separate correct-order control remains possible.
- **F2 — corrected for the reported mutations.** Onset health now joins the routed provider and precedes B conservatively. Probe restamp/competitor evidence joins the routed provider and winning failure. Explicit stamp uncertainty, nonnegative age and interval-extreme checks reject the former future-stamp example. The nonzero-uncertainty positive control has sufficiently separated bounds.
- **F3 — partial.** Snapshot IDs now share the evidence namespace; event ownership tuples and cross-report call identity receive explicit checks. The former wrong-tuple orphan typed-result example is rejected. The two defects below prevent closing this family.
- **F4 — corrected statically.** Actual downstream admissions/calls now contradict a false visitation hint and require the structural U5 seal. The new witness asserts both detector reasons. An actually U1-gated control can retain zero U5 rows.

All source anchors below refer to round-two `candidate/evals/ac5_campaign.py`.

**R2-1 — P2: unused metadata can still adopt an unconsumed event.**

`EVIDENCE_REFS` at lines 727–733 and `_referenced_events` at 736–744 apply one global reference-name whitelist to every record. Roots at 810–816 exclude only counted-row `evidence_ids`; traversal at 819–823 follows every whitelisted field on every reached event.

This is reachability, not proof that a producer-specific consumer used the record.

Falsifiable source witness:

1. Start with the positive synthetic run.
2. Clone O001’s valid health snapshot under a fresh ID, retaining its correct owner tuple and clock.
3. Append it to `evidence`.
4. Put its ID in an extra O001 row `state_id`, which `_row260` never consumes.

The record becomes “accounted.” Its kind and owner pass, and health snapshots are absent from the whole-report enumeration checks. An extra `evidence_ids` on the existing receipt supplies another adoption path.

The new test at test-file lines 742–748 exercises an **unknown kind through excluded row `evidence_ids`**. It does not exercise a known event through an allowed-but-inapplicable field.

Use reference slots constrained by producer kind/owner role and actual consumption. Add known-kind witnesses for both wrong-slot paths.

**R2-2 — P2: setup-peer state is neither tied to observation time nor able to represent lawful transitions.**

Setup state/cause checks at lines 791–807 verify ownership and selected fields. Snapshot checks at 874–879 require every observation of that owner to equal its single registry `state_id`. Neither section establishes state/cause chronology relative to the operator snapshot.

Falsifiable source witness: take the correct-order peer positive control and move the peer state—and native-refusal cause where applicable—to time 100 while Q remains 4.5. Their clocks remain valid and their field equality remains intact; no check rejects the future source facts.

The converse is overrejection: one immutable registry state must match every snapshot. A lawful ordinary-to-native-refusal transition, or a changing degradation signal during tails/conclusion, cannot retain both accurate observations for the same peer. Registering another owner for the same report/card is expressly prohibited.

Keep immutable report ownership separate from observation-specific source state. Bind each snapshot to its applicable independently observed state/cause, with conservative temporal bounds. Add a future-state negative control and a lawful before/after transition positive control. This concerns the newly claimed common ownership/state contract, not unfinished case-specific bindings.

**Tests and qualified red/green plan**

I read the complete focused patch, complete touched functions, changed synthetic helper and all fourteen new tests. Text comparison confirmed the inherited test region and all sixteen round-one pure test bodies remain byte-identical. The helper changed, so preserved test bodies do not establish preserved execution behavior.

The new negative tests generally assert their intended detector reasons, which is preferable to asserting RED alone. Add the two residual finding families before qualification.

For 5211’s failure-first run, distinguish:

- Specific detector assertions that fail against old source and pass against corrected source.
- Positive controls demonstrating lawful ownership, multiple events per actual call, nonzero uncertainty, peer ordering and U1 gating.
- Old-source failures caused by the new separate-report competitor envelope. Those are compatibility failures, not independent proof of detector sensitivity.

The revised helper gives competitors independent receipts/report/card identities. The old grader rejects that lawful envelope, so its unrelated errors must not be presented as causal reds for another detector.

**Scope and remaining limits**

I read the new report/manifest whole, full focused patch, complete touched functions/tests, and compared the unchanged fixture and preserved test regions. I performed no fresh whole-population semantic review or wider product audit.

All 260 semantic bindings, real protocol/admission/health/completion producers, operator Q/action/refresh/paging evidence, calibrated clocks, whole-app resources/network/cadence, recovery controls and three counted runs remain unfinished and unproved. Synthetic common-core controls provide no acceptance or timing evidence.

**Dated scope correction, 2026-10-16:** 5211 is the sole current qualified-runtime owner. The maker report’s repeated references to 5215 are stale historical statements; I preserved that report unchanged.

No runtime, imports, project helpers, tests, Docker, network, installations, edits, commits, publication or subagents were used. Every proposed execution remains UNRUN.

Recorded stop: round-two static recheck complete. Close R2-1/R2-2 through reviewed corrections and 5211’s qualified checks. **No acceptance signature.**
