-- 0129_the_app_role_cannot_raise_its_own_ceiling.sql — the model-spend
-- ceiling moves by migration, never by the runtime role.
--
-- **THE NUMBER IS PROVISIONAL — THE 0129 COLLISION CLASS.** Other unlanded
-- units also claim 0129 (STORE's, ruling 239 of 2026-10-11, among them);
-- whichever lands second renumbers, and its own witnesses re-pin.
--
-- **THE HOLE, DRIVEN BY DOOR 5001 (its A8, 2026-10-11):** as `spine_app`,
-- `UPDATE spine.send_policy SET value = … usd_month 1e9 … WHERE policy_key =
-- 'ai_spend_ceiling'` returned rowcount 1, and `spend_ceiling_reached` then
-- read False over a month that had crossed $200. `spine_app` holds UPDATE on
-- every `spine` table (0116, "GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN
-- SCHEMA spine TO spine_app"), and `send_policy_bump` (0068) only moves the
-- version. The ceiling is ruling 255's value ("$200 per calendar month",
-- seeded by 0080, ratified by 0082): the runtime that spends against it must
-- not be able to raise it.
--
-- **WHY A ROW GUARD AND NOT A REVOKE, MEASURED.** The ceiling is not a table:
-- it is ONE ROW of `spine.send_policy` (0067), keyed `ai_spend_ceiling`,
-- beside the blast-radius cap, the windows, the clocks and the kill switch.
-- A table-level `REVOKE UPDATE` would take the console's freeze switch with
-- it (`notify/freeze.py` UPDATEs the `global_send_freeze` row of this same
-- table) and would break 0116's ruled reach (`test_access_matrix`'s runtime
-- rule: spine.* is SELECT+INSERT+UPDATE for `spine_app`, both directions).
-- PostgreSQL privileges do not reach rows, so the refusal is a row trigger.
--
-- **WHO MAY MOVE IT:** a member of the table's OWNER role — the migrating
-- identity, which is how 0080 and 0082 set it and how his next number will
-- land; a superuser is a member of every role. Asked of the catalog at
-- statement time (`relowner`), never a role name spelled here.
--
-- DELETE needs nothing new: `spine_app` holds no DELETE anywhere in `spine`
-- (0116), and a missing row reads "no ceiling" by `spend.py`'s own law — a
-- rule for the migrating identity only. A re-key is refused by 0083's
-- `send_policy_a_key_is_its_identity`, which sorts first.
--
-- `ENABLE ALWAYS`, like every guard on this table (0068, 0083): it survives
-- `session_replication_role = replica`.
--
-- **WHAT THIS DOES NOT DO, said here:** the sum the ceiling is compared with
-- is still per tenant (`spend.py`, door 5001's A6) and still the mind's
-- `ai_runs` only — paid reviews are not counted by code (ruling 255; the
-- founder's item 27 is pending).

BEGIN;

CREATE FUNCTION spine.the_spend_ceiling_moves_by_migration()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NOT pg_has_role(current_user,
                       (SELECT relowner FROM pg_class
                        WHERE oid = 'spine.send_policy'::regclass),
                       'MEMBER') THEN
        RAISE EXCEPTION
            'the model-spend ceiling (send_policy ai_spend_ceiling) is ruling '
            '255''s value and moves by migration; % may not change it',
            current_user
            USING ERRCODE = 'insufficient_privilege';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER send_policy_ceiling_moves_by_migration BEFORE UPDATE
    ON spine.send_policy FOR EACH ROW
    WHEN (OLD.policy_key = 'ai_spend_ceiling')
    EXECUTE FUNCTION spine.the_spend_ceiling_moves_by_migration();
ALTER TABLE spine.send_policy
    ENABLE ALWAYS TRIGGER send_policy_ceiling_moves_by_migration;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
