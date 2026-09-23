# Independent member-action source review — 2026-09-16

**Disposition: APPROVED for the bounded candidate02 source contract, subject to the separate database qualification.** I authored none of the implementation. This T0/off-cliff exchange review is not a landing or completed appeal claim.

Candidate02 `member_session.py` SHA-256 is `ece07409c151c2d9d20947f2682872469455f5e6fd03cc675ab5da6c818a0850`. The full candidate01 and original session sources, both patches, and complete captured tenancy owner/API wrapper were read. Exact diff reconstruction and AST comparison confirm that only `member_for_action` was added to the original; candidate02 changes only that new function's docstring.

The earlier P2 in `CANDIDATE01-FINDING.md` is **resolved in candidate02's contract**: it expressly limits lock lifetime by containing-savepoint rollback, requires discarded admission and a fresh call after rollback, and preserves the admission-time expiry limit. This is a correction of the stated guarantee, not a runtime change that prevents savepoint rollback. Candidate01 and its finding remain preserved.

The implementation's order is coherent under the captured owner's mandatory READ COMMITTED transaction: locate immutable session/member identifiers without authorizing; lock the member `FOR SHARE`; lock the exact tenant/member/session/digest row `FOR SHARE`; then issue a fresh statement checking revocation and wall-clock expiry. The member's active value and display name remain protected by its retained share lock while waiting for the session. Earlier committed disable/revoke changes are observed; conflicting later updates wait for lock release. No caller-supplied member name, operator role or object permission is accepted.

The captured `assert_tenant_transaction` checks registered connection/thread ownership, active transaction, tenant, local nonce and isolation. A matching GUC alone does not pass. Missing, malformed, unknown, inactive, revoked and expired credentials reach the same 401 text. Database/ownership failures are not caught and relabeled as authentication failure. Existing login/read/logout code is unchanged, and this helper owns no commit, response, cookie or external call.

The disposable role's additional member-column UPDATE privilege enables row locking; source review grants no corresponding production privilege. Its actual lock behavior, immutable-key protection, both revoke/disable race orders, expiry during waits, rollback and savepoint schedules still require the separate real-database evidence. Successful savepoint release and rollback must be distinguished. No runtime, test, service or SQL was executed here.

No remaining material source defect was found in this narrow addition. Full appeal authorization, protected storage, institutional identity and production integration remain outside this approval. Stopped.
