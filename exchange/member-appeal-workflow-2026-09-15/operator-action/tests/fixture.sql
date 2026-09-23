-- Fictional worker 4337 only; no production authorization or identity trigger.
CREATE ROLE operator_action_candidate LOGIN PASSWORD 'fictional-operator-action'
    NOSUPERUSER NOBYPASSRLS;
ALTER ROLE operator_action_candidate SET statement_timeout = '16s';
ALTER ROLE operator_action_candidate SET lock_timeout = '13s';
GRANT USAGE ON SCHEMA spine TO operator_action_candidate;
GRANT SELECT ON spine.operators, spine.tenants TO operator_action_candidate;
-- PostgreSQL row locking needs UPDATE on at least one column. This fixture
-- permits display metadata changes only, not active/key/password changes.
GRANT UPDATE (display_name) ON spine.operators TO operator_action_candidate;
