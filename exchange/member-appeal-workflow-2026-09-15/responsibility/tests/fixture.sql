-- Fictional worker 4336 only. These are test privileges, not production grants.
-- Broad ledger mutation grants deliberately let the immutable guards be tested.
CREATE ROLE responsibility_candidate LOGIN PASSWORD 'fictional-responsibility'
    NOSUPERUSER NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO responsibility_candidate;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE
    ON spine.appeal_responsibility_revisions TO responsibility_candidate;
GRANT SELECT ON spine.appeal_responsibility_latest, spine.appeals,
    spine.operators, spine.event_staging TO responsibility_candidate;
GRANT UPDATE (appeal_id) ON spine.appeals TO responsibility_candidate;
GRANT UPDATE (staging_id) ON spine.event_staging TO responsibility_candidate;
