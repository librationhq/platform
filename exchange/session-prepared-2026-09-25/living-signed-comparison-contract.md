# Literal contract for the proposed signed comparison

Preparatory schema/phase decisions only. This is not a source or runtime grant.
The complete4650 proposal and4645 design review govern. Implementation remains
dependent on an independently SAFE acquisition consistency cure and reconciliation
to that exact source; fe19e2b5 is currently under that separate recheck.

The proposed public internal entry is acquire_signed_comparison, with exactly the
same explicit input names, types and pre-SQL validation as acquire_candidate. It
acquires its own bound evidence, never accepts a caller-created baseline or
candidate as established facts. Existing acquire_candidate keeps its exact
signature, output schema and B-unprovided semantics. Only fictional engineering
invocation is in scope. Absence of production wiring is not authorization.

The new fixed spec_version is living-signed-comparison-v1. It retains the exact
context, signed_context, consumed_inputs, execution, capture, reached, people,
observed_count and warnings groups and their types. The candidate C is still a
partial certain-edge observation. No signature verification is claimed.

The additional signed_baseline group has exactly:

- approval_id and signed_snapshot_id: canonical UUID strings identical to context.
- stored_recipient_count: exact nonnegative integer from that bound snapshot.
- member_refs: opaque sequence of sorted unique exact identity strings returned
  by the existing historical reference resolver; length equals the stored count.
- status: fixed resolved-stored-reference-identities.

The additional identity_comparison group has exactly:

- common_observed: opaque sorted unique intersection B∩C.
- signed_only_not_observed: opaque sorted unique B−C.
- candidate_only_observed: opaque sorted unique C−B.
- common_count, signed_only_count and candidate_only_count: exact nonnegative
  integer lengths of their corresponding sequences.
- same_observed_identities: boolean B==C, with no implication about reasons,
  criteria, effective obligations or continuing authorization.
- scope: fixed stored-signed-versus-partial-observation.

The three sequences are pairwise disjoint. Common plus signed-only reconstructs
B, common plus candidate-only reconstructs C. No identity normalization,
percentages, magnitude band, removal/permission or rides/retouch decision exists.

The closed limits group preserves every existing candidate limit and fixed value
except B, whose value becomes resolved-stored-reference-identities. It adds
exactly canonical_original_window=unknown. Thus candidate_scope remains
partial-certain-edge-observation; source_generation, source_batch_completeness,
input_ratification_continuity and signed_to_executed_criteria_continuity remain
unknown; live_purpose_audit_custody remains unresolved; P and H remain
unsupported_history; E and W remain unprovided; b2 and b5 remain unevaluated.
Capture.current_at_return remains unknown. The supplied impact window is a known
consumed argument, not reconstructed canonical history. B does not substitute
for P and this result does not invoke the policy diagnostic A.

All added records, sequences, nested slices and views retain the established
confidentiality semantics. Normal repr/str/errors/JSON/pickle do not disclose
identities/counts; explicit scalar/index/iteration/count access is sensitive and
permitted. No new serializer or extraction-proof/memory-erasure claim.

Error phase decisions:

- Invalid input and connection entry refusal retain existing fixed outcomes,
  before SQL or cleanup of inherited work.
- Tenant and notice/card/slot/current-approval/ordinary-snapshot/graph binding
  failures retain tenant-context-unavailable or context-unavailable before B
  resolution. Terminal cards retain the existing context refusal.
- After valid context, the exact bound snapshot count/trace read and historical
  identity resolution belong to the baseline phase. Missing or inconsistent
  baseline evidence maps to signed-baseline-unavailable, field null.
- A real driver/query error remains acquisition-failed; actual disconnection or
  unacknowledged cleanup remains connection-unusable. It must not be hidden as
  a baseline-validation error. Existing cancellation and completion-uncertain
  outcomes remain unchanged, with no sensitive source exception cause/context.
- Candidate computation/refusal retains its existing phase outcomes. No partial
  B or C result escapes any failure or uncertain completion.

One private owned runner may share the lifecycle between two fixed entry points;
no public mode or callback is introduced. Every baseline query uses the exact
already-bound tenant/card/ordinary snapshot ID and the same live cursor/view as
C. The existing historical helper's executable body, signature/alias behavior,
refusal text and predicates must remain unchanged under any extraction. Its
superseded membership/revoked declaration resolution is historical reference
resolution, not a new live-filter rule or complete provenance reconstruction.

Witness precision before product edits: an actual query observer records that
the exact count/trace query and historical reference query execute on the owned
RR/RO connection after the context view barrier and before its COMMIT. The
existing two-connection membership/declaration race also asserts the C view.
Unchanged historical B alone does not prove snapshot placement. No immutable-row
rewrite, shred or fake active-state setup is authorized to manufacture a race.
Known-empty positives remain at the existing lower helper unless lawful real
zero-recipient active-notice production is separately demonstrated. The lawful
old active-reassessor refusal and candidate-only B-unprovided result document a
missing new observation contract, not new incumbent defects or import-based red.

Prospective source remains the five reviewed paths only. Final source scope,
witnesses-before-product history, original-contract evidence, resource release
and independent implementation review remain separate later steps.

## PR-76 final seam reconciliation — 2026-09-28 22:48:09 IST

The preparatory status above is preserved as history. PR74 prerequisite is now independently SAFE on fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56, tree3ba028e1e47e7ee9a82049ae30d3f0d9cbe86cee. Root read the final runner and validators; both _union_conserves and _dedupe_conserves and all23 existing tests remain mandatory, unchanged in meaning. _approved_people remains the unchanged56-line historical resolver in reassess. The closed field/error contract above is adopted exactly. PR76 authorizes only the staged five-path unit and presently only witness source; runtime and product require later explicit release. R14 fulloracle has actually started and owns all DB resources.
