-- 0133_a_subject_is_bound_to_a_member.sql — MEMBER IDENTITY FACTS (unit
-- MD-1, stream C): the row that binds a sign-on subject to a member.
--
-- WHOSE, AND UNDER WHAT. Investigator 6330's design (W/6330/FINAL.md §2.4,
-- the callback bullet; UNITS.json unit MD-1), built by maker 6600 (Claude
-- Opus 5.5); none of these sentences is the founder's. The number is
-- provisional: the landing engine re-keys it at landing.
--
-- THE ROW. One row per binding of an identity provider's (issuer,
-- subject) to a `member_ref` on one campus. `unbound_at` NULL means the
-- binding is live; an ended binding keeps its row.
--
-- THE ONE FENCE. The partial unique index admits ONE live binding of a
-- (tenant, issuer, subject). An ended binding sits outside its WHERE, so
-- a subject bound again later carries its history beside its live row,
-- and the same issuer and subject may be live on two campuses.
--
-- NO WRITER. This migration seeds nothing. The binding provisions nothing
-- (the 0099 / `_resolve_by_subject` law): at this unit no production code
-- writes the table and none reads it — only test fixtures write it, and
-- unit MD-1's static witness scans `packages/`, `db/`, `tools/` and
-- `scripts/` (outside `packages/spine/tests/`) for an insert, not for an
-- UPDATE or COPY. Its first reader is a later unit's sign-on callback.
--
-- TENANCY. RLS is enabled and forced under the one `tenant_isolation`
-- policy, 0069's form. The application role's reach rides 0116's default
-- privileges, as 0128's table's does; this file writes no privilege
-- statement.

BEGIN;

CREATE TABLE spine.member_subjects (
    binding_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id   uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    member_ref  text NOT NULL,
    issuer      text NOT NULL,
    subject     text NOT NULL,
    bound_at    timestamptz NOT NULL,
    unbound_at  timestamptz,
    CONSTRAINT member_subjects_unbound_after_bound
        CHECK (unbound_at IS NULL OR unbound_at >= bound_at)
);

CREATE UNIQUE INDEX member_subjects_one_live_binding
    ON spine.member_subjects (tenant_id, issuer, subject)
    WHERE unbound_at IS NULL;

ALTER TABLE spine.member_subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.member_subjects FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.member_subjects
    USING (tenant_id = spine.current_tenant());

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0133', '(computed by the apply harness at apply time)');

COMMIT;
