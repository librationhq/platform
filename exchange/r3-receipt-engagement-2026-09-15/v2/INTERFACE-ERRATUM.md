# V2 interface precision

The public-in-Python consumer seam remains `FoldBinding` plus `resolve_fold_receipt`, with the caller authorization, actual nullable subject and unavailable/no-blind-retry obligations in the prior INTERFACE-AND-NEXT.md. The fold return remains its existing sealed/quarantined counts.

Only the actual event/quarantine INSERT trigger now creates an association. There is no `record_outcome` Python API and no second-write fallback. The producer retains its actual staging INSERT RETURNING ID with its operation; it does not insert an outcome. The separately owned correction producer may expose that ID through an opt-in receipt while preserving its default boolean result. This packet adds no HTTP route or durable operator-operation store.

A source-origin insertion, its exact association and folded marker commit together. The deferred completion condition remains active. An outcome read on the caller's own uncommitted connection is provisional until that caller commits. The internal receipt proves a database association to the source observed at folding, not a cryptographically exported proof, unchanged earlier prepared payload, human acceptance or contact.

The next R3 receipt/ground-revision/engagement/clock unit remains separate, and its actual web/SMS/overflow and late-signal consumers are still owed. No additional migration number or duplicate association mechanism is needed for the correction producer.
