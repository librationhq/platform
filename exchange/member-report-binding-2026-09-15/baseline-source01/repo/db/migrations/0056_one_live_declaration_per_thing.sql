-- 0056_one_live_declaration_per_thing.sql
--
-- `0051` gave the memberships mirror a natural key because *"a
-- duplicate double-counts a recipient — the magnitude-anomaly bands
-- §5.5 sets (>5% / >25 members) are counted against exactly this
-- data."* A door found `spine.declared_dependencies` still keyed only
-- by its surrogate `dep_id`, so **a member who re-places the same
-- standing request becomes two rows and two recipients** — inflating
-- the audience the anomaly guard measures, and doing it on the class
-- §5.5 flags `high_need`.
--
-- **PARTIAL, ON THE LIVE ONES ONLY.** A member may lawfully revoke a
-- declaration and place it again later — that is E10.6 working, and a
-- full unique key would refuse their second act. Only ONE LIVE
-- declaration per (member, target, kind, relation) is admitted; the
-- revoked history stays whole, because `0055` makes it the half an
-- audit needs when someone was not warned.
--
-- **`relation` IS IN THE KEY, AND IT IS FREE TEXT.** That is not an
-- oversight either: two differently-worded declarations on the same
-- target are two different things a member said, and collapsing them
-- would be the system deciding that a person's words mean the same —
-- which is the shape `0054` was already refused for once.

BEGIN;

CREATE UNIQUE INDEX declared_one_live_per_target
    ON spine.declared_dependencies
       (tenant_id, member_ref, target_ref, target_kind, relation)
    WHERE revoked_at IS NULL;

COMMENT ON INDEX spine.declared_one_live_per_target IS
    'One LIVE declaration per member/target/kind/relation. Partial on '
    'purpose: a member may revoke and later re-place, which is E10.6 '
    'working, and the revoked history stays whole. Without this a '
    're-placed request became two recipients and inflated the audience '
    'that §5.5''s >5%/>25 magnitude bands are measured against.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0056', '(computed by the apply harness at apply time)');

COMMIT;
