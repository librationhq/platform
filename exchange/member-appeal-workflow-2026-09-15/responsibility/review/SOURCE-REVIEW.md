# Responsibility storage source review

T0/off-cliff, independent source reasoning only. I built none of the candidate or schema and executed neither. Full reads: `candidate02/responsibility.py` and `schema/appeal_responsibility.v3.prospective.sql`. The exact v2-to-v3 schema delta is the required 32-byte source digest column.

**One P2 finding requires correction before source approval.** In `_source`'s opening branch, `payload.get("concerns") != parent["concerns"]` uses Python container equality. A retained concern containing a nested JSON number `1` and a staged concern containing Boolean `true` in the same position compare equal. This permits distinct concern structures to pass the function's asserted parent/source agreement. The responsibility-metadata comparison already avoids this problem through type-sensitive JSON encoding. Apply equivalent structural comparison to concerns, without retaining or hashing the protected content. This finding does not ask this storage layer to replace the missing protected-reference validator. Its falsifiable consequence is acceptance of the mismatched opening pair; the corrected version must reject it without inserting a revision.

The remainder is coherent within its explicit storage boundary:

- The owned transaction is asserted before a nested transaction/savepoint; the parent row lock serializes appeal revisions. Both answer and required correction inserts share that savepoint. Its documentation correctly warns that caller decision/staging writes preceding the function require an outer-unit abort on failure.
- Expected predecessor revisions implement compare-and-swap. Replay checks source digest, exact duty set and resulting revisions and returns the prior rows, including after later ledger changes. The digest binds selected structural source identity, metadata and staging time; it does not claim protected-content integrity or external sealing.
- Opening starts answer waiting at the retained appeal's creation time. Routing preserves waiting origins and recorded-action identity. The schema forbids removing or postponing an established deadline; absence of policy/deadline remains explicitly unconfigured. Recorded policy references are not ratification.
- A `should_have_been` answer creates its separate correction duty atomically. Answer phase becomes `action_recorded`, while correction starts `awaiting_action`. The reader marks every row outstanding and proof not evaluated. No completion, contact, send or escalation-task operation exists.
- Composite tenant foreign keys, forced RLS, a security-invoker latest view, parent-locking insertion trigger and ALWAYS mutation-denial triggers support the append-only storage model. The trigger checks contiguous revisions and immutable origins/action identities. Registry references establish structural existence only; current actor/case authority, owner eligibility and protected-reference validation remain upstream requirements. The SQL does not itself authenticate staging correlation or enforce every Python transition invariant; its permitted writer/grant composition still matters.

No further source issue is established by these finite reads. Actual SQL execution, concurrency, replay and all-or-nothing failure evidence remain pending; this is not full appeal or landing approval.

| Source | SHA-256 |
| --- | --- |
| `candidate02/responsibility.py` | `61462a9a3965ab7d23dd32d137d0347d98e5f0c2f719bf41ff88b0ccdf4c1ecf` |
| Schema v2 | `b3eb64c4ea58b4defb08b70b331e61201b64b70f0aa2f6b896884b853ca45e4c` |
| Schema v3 | `2d7541ee191a55e254ee2df55b0ccc5fd46d604e60cfd5445647d4a7a8594da7` |
