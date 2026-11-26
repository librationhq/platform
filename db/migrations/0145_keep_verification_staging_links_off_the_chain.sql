-- The fold resolves a routing staging ID to a signed sequence and consumes
-- the dependent confirmation's staging ID before hashing either event.
-- A prior fold copies those fields through. Refuse the INSERT inside its
-- per-row savepoint so it quarantines the row and can seal the next one.
-- Apply this guard to new writes without scanning or changing sealed history.
BEGIN;

ALTER TABLE spine.events ADD CONSTRAINT verification_staging_links_stay_off_chain
    CHECK (CASE literal
        WHEN 'verification.class_selected' THEN
            NOT (payload ? '_leaf_source_staging_id')
            AND (
                NOT (payload ? 'leaf_proof_version')
                OR (jsonb_typeof(payload->'leaf_seq') = 'number'
                    AND payload->>'leaf_seq' ~ '^[1-9][0-9]*$') IS TRUE
            )
        WHEN 'verification.confirmed' THEN
            NOT (payload ? '_class_selection_staging_id')
        ELSE true
    END) NOT VALID;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0145', '(computed by the apply harness at apply time)');

COMMIT;
