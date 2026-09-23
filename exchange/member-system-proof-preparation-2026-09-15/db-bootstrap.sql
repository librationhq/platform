-- Disposable fictional test privilege, never a platform migration.
CREATE ROLE proof_candidate LOGIN PASSWORD 'test' NOSUPERUSER NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO proof_candidate;
GRANT SELECT ON spine.tenants,spine.events,spine.chain_state,spine.cards,
    spine.card_merkle,spine.checkpoints TO proof_candidate;
-- Mutation privileges are deliberate so refusal tests exercise the trigger.
GRANT SELECT,INSERT,UPDATE,DELETE,TRUNCATE ON spine.tenant_checkpoints TO proof_candidate;
