-- 0133_the_campus_seats_its_roles.sql — REG-1: the fictional campus's
-- registry of roles becomes rows.
--
-- WHOSE, AND UNDER WHAT. The founder's ruling 259 of 2026-10-13, class 5
-- (`exchange/RULINGS_2026-10-13.md:7`) grants the hand a tracked file naming
-- who holds each seat and role of the fictional campus (its shield officer,
-- its backup, the on-call seats, an approver per zone, the fixtures' members),
-- read for later campus-fact forks: `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md`;
-- this migration seeds its section 1, and
-- `packages/spine/tests/test_operator_roles.py` compares the two. The shield
-- seats are seeded under ruling 140 of 2026-09-30: the hand seeds an invented
-- shield officer and an invented named backup for a fictional campus; on a
-- real campus the founder alone creates both seats, and the build will not
-- seed either of them on a campus that is not fictional. The roles'
-- definition is ARCHITECTURE §7.1: every acting human maps to the tenant's
-- registry of named humans, and roles include `approver`, "scoped by
-- zone/building where the graph says so". Written by maker 5103 (Claude Opus
-- 5.5); none of these sentences is the founder's.
--
-- THE NUMBER IS PROVISIONAL (ruling 259, class 7). Main ends at 0128, and
-- other unlanded branches carry their own 0129 (HARDENER-1, AC-10,
-- STAGING-1, and AC-16's `claude/ac16-shield-5007`). Whichever lands later
-- re-keys to the next free number; the corpus stays contiguous from 0001.
-- A landing beside any of them also collides on the anchors this file moves:
-- test_migrations' ALWAYS 106 -> 107 and RLS 64 -> 65; test_tenant_coherence's
-- governed foreign keys 53 -> 54 and internal RI triggers 456 -> 460;
-- test_access_matrix's surfaces 85 -> 86. The later landing re-measures them.
-- AC-16's branch also seeds the two shield operators below, with these same
-- handles: its re-cut, which consumes this table, drops its own seed and its
-- `shield_seat` column, or the second seed meets operators' UNIQUE (tenant_id,
-- handle).
--
-- RE-KEYED 0129 -> 0133 on 2026-10-25 (maker 6406, Claude Opus 5.5) in the
-- re-cut of branch claude/reg1-recut-6406 onto main 7d9185ace: main holds
-- HARDENER-1's 0129, AC-10's 0130, STAGING-1's 0131 and the appeals' 0132,
-- so this file is 0133. Only this note, the name line and the
-- schema_migrations row changed; the paragraph above is as maker 5103 wrote
-- it on 2026-10-13, and the anchors are re-measured in test_migrations.
--
-- THE ROW. One grant: a seat of the directory (0092), a role, a zone or none,
-- and who granted it when. A zone is a node id of the campus graph; NULL is
-- campus-wide and answers for every zone. The reader is
-- `packages/spine/roles.py`; no consumer is wired by this unit.
--
-- THE LAWS. (1) The seat must be in the directory, by a composite edge
-- (tenant_id, handle), so a grant can never name another campus's seat.
-- (2) Four roles and no fifth. (3) The shield seats are campus-wide, and a
-- campus has at most one of each. (4) THE ENCLOSURE (ruling 140): the
-- trigger refuses a shield seat on any tenant that is not `synthetic`. It
-- refuses everyone, the founder included, because his path to a real seat
-- does not exist yet; building it is his act.
--
-- CEILINGS, NAMED. ponytail: the enclosure fires on a write of a grant
-- only; a tenant flipped from synthetic to not after its shield seats exist
-- keeps them (the house pattern: 0127 and AC-16's trigger read the same flag
-- the same way). Upgrade: refuse the flip in spine.tenants' own trigger.
-- ponytail: the officer and the backup may be one seat; a law across two rows
-- needs a trigger, and the registry seats two. Upgrade: a pair check if a
-- real campus ever seats one person twice. ponytail: no revocation column; a
-- grant is withdrawn by deactivating its seat (0092) or by a later migration.
-- Upgrade: `revoked_at`/`revoked_by` when a real campus revokes a single
-- role. ponytail: no separate tenant_id -> tenants edge; the composite edge
-- into spine.operators carries the tenant, and operators' own edge reaches
-- spine.tenants.
--
-- DISCLOSED 2026-10-13 (round 2; doors 5107 and 5108, each their A1): THE
-- APPLICATION ROLE CAN CREATE A SHIELD SEAT ON A NON-SYNTHETIC CAMPUS BY
-- FLIPPING THE FLAG. 0116 grants spine_app UPDATE on every column of
-- spine.tenants, `synthetic` included, and row security lets it reach its
-- own campus's row; so spine_app alone, in its own campus's session, can set
-- `synthetic` to true, seat a shield_officer, and set it back. Both doors
-- measured that end row and `holders` naming the seat. The enclosure fires on
-- a write of a grant only, so the sentence "It refuses everyone, the founder
-- included" in THE LAWS above holds for a grant written while the campus
-- reads non-synthetic, and in no other case. 0127's `eh_synthetic` rests on
-- the same flag. The cure, a trigger on spine.tenants refusing the flip or
-- revoking spine_app's UPDATE on that column (allowing for the two existing
-- tests that set the fixture campus's flag to false), is a precondition for
-- AC-16's consumer and for any real campus; the hand dockets it as
-- FOLD-ROLE-1 with ruling 262's closures. No guard is built here.
--
-- GRANTS: none written. spine_app's SELECT/INSERT/UPDATE reach rides 0116's
-- DEFAULT PRIVILEGES, as 0127's and 0128's tables' does; no DELETE.

BEGIN;

CREATE TABLE spine.operator_roles (
    tenant_id   uuid NOT NULL,
    handle      text NOT NULL,
    role        text NOT NULL,
    zone        text,
    granted_at  timestamptz NOT NULL DEFAULT now(),
    granted_by  text NOT NULL,
    CONSTRAINT operator_roles_seat_is_in_the_directory
        FOREIGN KEY (tenant_id, handle)
        REFERENCES spine.operators (tenant_id, handle),
    CONSTRAINT operator_roles_role_is_known
        CHECK (role IN ('approver', 'shield_officer', 'shield_backup',
                        'on_call')),
    CONSTRAINT operator_roles_shield_is_campus_wide
        CHECK (zone IS NULL OR role IN ('approver', 'on_call')),
    CONSTRAINT operator_roles_zone_is_a_name
        CHECK (zone IS NULL OR zone ~ '^\S{1,64}$'),
    CONSTRAINT operator_roles_granted_by_is_a_name
        CHECK (granted_by ~ '^[!-~]{1,64}$'),
    CONSTRAINT operator_roles_one_grant_each
        UNIQUE NULLS NOT DISTINCT (tenant_id, handle, role, zone)
);

CREATE UNIQUE INDEX operator_roles_one_shield_seat_each
    ON spine.operator_roles (tenant_id, role)
    WHERE role IN ('shield_officer', 'shield_backup');

ALTER TABLE spine.operator_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.operator_roles FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.operator_roles
    USING (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.operator_roles_shield_enclosure()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.role IN ('shield_officer', 'shield_backup') AND (
            SELECT t.synthetic FROM spine.tenants t
            WHERE t.tenant_id = NEW.tenant_id) IS NOT TRUE THEN
        RAISE EXCEPTION USING
            ERRCODE = 'check_violation',
            MESSAGE = 'a shield seat outside the fictional enclosure is the '
                      'founder''s to create (ruling 140); the build refuses '
                      'to seat one';
    END IF;
    RETURN NEW;
END
$$;

CREATE TRIGGER operator_roles_shield_enclosure
    BEFORE INSERT OR UPDATE ON spine.operator_roles
    FOR EACH ROW EXECUTE FUNCTION spine.operator_roles_shield_enclosure();
ALTER TABLE spine.operator_roles ENABLE ALWAYS TRIGGER operator_roles_shield_enclosure;

-- ── the fictional seats and their grants (D-019: fictional data only) ──────
-- The two shield seats are seats of their own, outside the dispatch and
-- approval chain. The sandbox sign-in password is 0092's, documented there;
-- each row carries its own bcrypt salt. The grants are the registry's
-- section 1, row for row; `granted_by` names the act.
SET LOCAL app.tenant_id = '00000000-0000-4000-8000-000000000001';
INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash)
VALUES
    ('00000000-0000-4000-8000-000000000001', 'shield-officer',
     'Shield Officer (fictional seat)',
     crypt('meridian-sandbox', gen_salt('bf'))),
    ('00000000-0000-4000-8000-000000000001', 'shield-backup',
     'Shield Officer Backup (fictional seat)',
     crypt('meridian-sandbox', gen_salt('bf')));

INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by)
VALUES
    ('00000000-0000-4000-8000-000000000001', 'dean-rivera', 'approver', NULL,
     'hand:ruling-259-class-5'),
    ('00000000-0000-4000-8000-000000000001', 'ops-lead', 'approver',
     'zone-north', 'hand:ruling-259-class-5'),
    ('00000000-0000-4000-8000-000000000001', 'ops-lead', 'approver',
     'bldg-aspen', 'hand:ruling-259-class-5'),
    ('00000000-0000-4000-8000-000000000001', 'ops-lead', 'approver',
     'bldg-cedar', 'hand:ruling-259-class-5'),
    ('00000000-0000-4000-8000-000000000001', 'ops-lead', 'approver',
     'floor-aspen-2', 'hand:ruling-259-class-5'),
    ('00000000-0000-4000-8000-000000000001', 'r-okafor', 'on_call', NULL,
     'hand:ruling-259-class-5'),
    ('00000000-0000-4000-8000-000000000001', 'shield-officer',
     'shield_officer', NULL, 'hand:ruling-140'),
    ('00000000-0000-4000-8000-000000000001', 'shield-backup',
     'shield_backup', NULL, 'hand:ruling-140');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0133', '(computed by the apply harness at apply time)');

COMMIT;
