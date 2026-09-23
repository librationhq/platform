-- 0068 — the Q-22 door's P0/P2 cures at the SCHEMA (the right layer):
--
-- P0-1: a malformed kill-switch value read as UNFROZEN (`{"forzen":true}` —
-- one typo at 3am — defaulted open while the operator believed sends
-- stopped). The CHECK makes the bad write IMPOSSIBLE at the source, before
-- any writer exists to make it; the reader's typed refusal is 0068's
-- sibling cure in dispatch.py.
--
-- P2-1: the epoch's version pin was WRITER DISCIPLINE, not a property — a
-- writer flipping `frozen` without bumping `version` made a whole freeze
-- episode invisible to the claim→wire canonical compare (probed: thrown
-- and lifted between claim and wire → executed). The BEFORE UPDATE
-- triggers make the bump a schema invariant, and stamp updated_at so the
-- kill switch's audit field stops recording only its creation.

BEGIN;

-- NULL-PROOF ON PURPOSE (the cure witness caught the first form): a CHECK
-- that evaluates to NULL ADMITS the row, and `jsonb_typeof(value->'frozen')`
-- is NULL when the key is absent — so `{"forzen": true}` slipped it. The
-- `?` key-presence test is two-valued; the typo row now refuses.
ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK (
    (policy_key = 'global_send_freeze'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'frozen'
        AND jsonb_typeof(value->'frozen') = 'boolean')
    OR (policy_key = 'blast_radius_cap'
        AND jsonb_typeof(value) = 'object'
        AND value ? 'cap'
        AND jsonb_typeof(value->'cap') = 'number')
);

CREATE FUNCTION spine.send_policy_bump() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    -- the bump is the SCHEMA'S, not the writer's memory: any change to the
    -- row moves the version the epoch pins, so a freeze episode can never
    -- be invisible to the claim→wire compare.
    NEW.version := OLD.version + 1;
    NEW.updated_at := now();
    RETURN NEW;
END $$;

CREATE TRIGGER send_policy_bump BEFORE UPDATE ON spine.send_policy
    FOR EACH ROW EXECUTE FUNCTION spine.send_policy_bump();
ALTER TABLE spine.send_policy ENABLE ALWAYS TRIGGER send_policy_bump;

CREATE TRIGGER tenant_send_freeze_bump BEFORE UPDATE ON spine.tenant_send_freeze
    FOR EACH ROW EXECUTE FUNCTION spine.send_policy_bump();
ALTER TABLE spine.tenant_send_freeze ENABLE ALWAYS TRIGGER tenant_send_freeze_bump;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0068', '(computed by the apply harness at apply time)');

COMMIT;
