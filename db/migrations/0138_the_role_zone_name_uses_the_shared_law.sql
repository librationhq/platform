-- Forward correction of REG-1's planned 0137 zone CHECK (original source b9cb095, local 0135).
-- The live workorder catalog-parity witness exposed DEL admitted by \S
-- while the shared Python name law refuses it. Preserve 0137 and its rows.
-- [!-~] follows the shared law; admitted-environment catalog parity and
-- actual INSERT probes remain required, not a claim about every collation.
-- Planned provisional 0138 after incoming F2; derive/re-key at actual integration.
BEGIN;

ALTER TABLE spine.operator_roles
    DROP CONSTRAINT operator_roles_zone_is_a_name;
ALTER TABLE spine.operator_roles
    ADD CONSTRAINT operator_roles_zone_is_a_name
        CHECK (zone IS NULL OR zone ~ '^[!-~]{1,64}$');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0138', '(computed by the apply harness at apply time)');

COMMIT;
