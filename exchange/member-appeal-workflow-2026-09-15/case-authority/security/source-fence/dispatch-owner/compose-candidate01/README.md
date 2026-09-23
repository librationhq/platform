# Preserve correction artifacts and source admission together

T0/off-cliff, exchange-only source preparation. This successor resolves an
actual composition mismatch: retained v4 send imports `InvalidApprovalArtifact`
and consumes correction origins, while the previously selected source-fenced
compose contains neither that exception nor the corresponding producer/hash
contract. Neither frozen parent is edited. No target import or runtime ran.

The successor is an exact union of two inspected sources. It retains every
byte of dispatch v3 compose except the two source-admission additions already
present in the selected case-access compose: its import and the entry hook
before `compose_notice` reads or locks. Removing those exact additions restores
the v3 source byte-for-byte. Both parent-relative patches are included.

This preserves the existing correction snapshot/notice card and lineage checks,
captured origin and target anchor in `rendering_artifact`, typed hash-input
refusals, versioned correction commitment, correction-freeze lock and inherited
approval-review mismatch wording. It does not invent a new format, translate an
old signature, change send authority or discard later correction safeguards.
The ordinary thirteen-field return expression is identical to the former
selected `artifact_hash`; the renamed `_legacy_artifact_hash` preserves its
historical NULL, extra-field and JSON encoding behavior. Explicit invalid
prerequisites receive the existing named subtype; arbitrary hash/JSON engine
failures are not newly converted into record-local refusals.

The source-fenced `approval_lock` remains a required selected dependency. The
retained correction-origin helper and freeze-lock helper must also be selected;
canonical files do not supply the complete same interface. The producer needs
the correction-origin snapshot columns from the existing console-composition
schema proposal. The current 132-schema owner-test basis does not establish
that combined schema, grants, callers, trigger order or full runtime closure.
No historical 62-file composite is copied or executed here.

Diagnostic and review-mismatch text is retained from existing preparation.
This does not enact D10 or establish new exact-copy authority. The previous v3
and v4 reviews have their own scoped subjects; their approval is not inherited
as approval of this union. Full dispatch remains subject to its separately
recorded strict wire/event P0 refusal.

Independent source review is owed. A bounded pure-stdlib test of the actual
hash/origin functions can establish encoding and explicit refusal compatibility;
it cannot establish the database producer, freeze concurrency, approval identity,
provider behavior, source-fence participation, proof, landing or real use.
The unavailable application dependency environment is not repaired or retried.
