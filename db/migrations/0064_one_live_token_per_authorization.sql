-- 0064_one_live_token_per_authorization.sql
--
-- **REVOKING THE TOKEN YOU CAN SEE DID NOT REVOKE THE AUTHORIZATION.**
-- A door issued TWO `addition_policy` tokens against one approval and
-- loaded both; `spine.approval_tokens` has no uniqueness at all, and
-- `revoked_at` is per-TOKEN. An operator who revokes the token in front
-- of them leaves an earlier duplicate live — and an addition-policy
-- token is the object §5.6 says *"every living-audience ADDITION
-- validates against"*, so the duplicate is standing authority to keep
-- adding people to a notice.
--
-- This is a CONSTRAINT, not a comment: one LIVE token per
-- (tenant, approval, kind). Both kinds may coexist on one approval —
-- §5.6 says the named human signs a `CaseApprovalToken` AND an
-- `AdditionPolicyToken` at the same approval, *"two authorization
-- semantics, two objects"* — so `kind` is in the key. Revoked rows are
-- excluded, because revocation must leave room to issue a replacement,
-- and the history of what was revoked is exactly what an audit needs.
--
-- **PARTIAL, so it constrains the LIVE set and nothing else.** A
-- unique constraint over all rows would make revocation a one-way door:
-- revoke once and that authorization could never be re-issued.

BEGIN;

CREATE UNIQUE INDEX approval_tokens_one_live_per_kind
    ON spine.approval_tokens (tenant_id, approval_id, kind)
    WHERE revoked_at IS NULL;

COMMENT ON INDEX spine.approval_tokens_one_live_per_kind IS
    'One LIVE token per (tenant, approval, kind). Revoking the token an '
    'operator can see must revoke the authorization: without this, a '
    'duplicate addition_policy token stayed live and standing authority '
    'to keep adding people survived the revocation. Partial on '
    'revoked_at IS NULL so revocation is not a one-way door — a '
    'replacement can be issued, and the revoked rows are the audit '
    'trail. Both KINDS may coexist on one approval: §5.6 has the named '
    'human sign a CaseApprovalToken and an AdditionPolicyToken at the '
    'same approval — "two authorization semantics, two objects".';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0064', '(computed by the apply harness at apply time)');

COMMIT;
