# Candidate01 source finding — 2026-09-15

**P2 — State the savepoint rollback boundary of admission.** Candidate `member_session.py` SHA-256 `92880a8542d8c2beb4bbe7b3e02a3bebe200764bb8dc94b78f6827870d2723ed`, function lines 131–179, says its SHARE locks remain until the owned transaction ends. The captured transaction owner expressly allows ordinary inner savepoints. Rolling back a savepoint releases row locks acquired after it, while the outer tenant owner can remain valid.

Falsifiable consequence: call `member_for_action` inside a savepoint, retain the returned identity, roll back that savepoint, then revoke the session from another connection. Revocation need not wait for the outer transaction. Reusing the earlier return as a continuing admission would therefore overstate the fence.

Recommended correction: document that admission must be reacquired after rollback of its containing savepoint, and that the returned identity is not a durable authorization capability. No new capability registry or general transaction redesign is required. A focused database probe should preserve the distinction between locks retained after successful savepoint release and locks released by savepoint rollback.

The member-before-session order, exact bearer/session/member predicates, fresh expiry check after waits and uniform authentication refusals otherwise appear coherent under the captured READ COMMITTED owner. Database failures propagate, and existing route source is unchanged. Source approval remains pending disposition of this contract finding; no tests were executed by this reviewer.
