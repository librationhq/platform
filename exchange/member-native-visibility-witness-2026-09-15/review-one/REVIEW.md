# Independent visibility-witness source review

Reviewer: `/root/member_binding_review_one`, nonauthor. T0/off-cliff, rehearsal-only source review. No runtime, browser, API, database, event synthesis or implementation edit was performed.

No actionable source finding. The listener accepts only trusted `visibilitychange` events and reads the document's current hidden/visible state synchronously. Functional state updates retain increments across batched events. Each effect installation removes its exact listener on cleanup; StrictMode effect replay therefore does not leave duplicate listeners. State lives within the witness, so its updates do not themselves update the sibling report/session owner. The hidden output requests no layout or tab stop in the intended rehearsal surface, and the component has no focus, selection, storage, identity or network operation. Its small React update has ordinary observer overhead; this is an instrumented rehearsal, not a claim of zero timing perturbation.

The README's evidence boundary is appropriate. A measured rise in both counters, with the same mounted document/witness retained, supports that both native visibility states were observed. It does not establish their sequence, identity continuity, a particular context request's cause, focus or selection restoration. A before/after counter comparison, actual context-response evidence after return, and direct observation of the returned field/range can jointly support those separately stated parts of a bounded native check. They must not be collapsed into a claim that the counters alone prove the whole recovery flow. Remount/reload, absent counter rises and insufficient correlation remain unestablished as documented. No synthetic events are needed or authorized.

Exact inputs:

- `VisibilityWitness.tsx` and README hashes are recorded in `INPUTS.json` alongside the source-only scope.
- Both files were read in full. No peer report or broader source was read.

Approval is for this small measuring aid in the specified rehearsal position beside the outlet. Root must still review and bind its complete new composition before runtime. This grants no harness execution, product landing, cookie-policy, assistive-technology or full-platform qualification.

APPROVED FOR BOUNDED PREPARATION
