-- Prospective, unnumbered schema. Reserved review/enactment is still required.
-- No replacement of card checkpoints or migration-number allocation.
BEGIN;
CREATE TABLE spine.tenant_checkpoints (
    checkpoint_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    version integer NOT NULL DEFAULT 1 CHECK (version = 1),
    head_seq bigint NOT NULL CHECK (head_seq > 0),
    head_hash bytea NOT NULL CHECK (octet_length(head_hash) = 32),
    tsa1_ref text NOT NULL CHECK (length(tsa1_ref) > 0),
    issued_at timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, head_seq) REFERENCES spine.events (tenant_id, seq)
);
ALTER TABLE spine.tenant_checkpoints ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.tenant_checkpoints FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.tenant_checkpoints
    USING (tenant_id = spine.current_tenant());
CREATE TRIGGER tenant_checkpoints_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.tenant_checkpoints
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.tenant_checkpoints ENABLE ALWAYS TRIGGER tenant_checkpoints_insert_only;
CREATE INDEX tenant_checkpoints_head ON spine.tenant_checkpoints (tenant_id, head_seq);
COMMIT;
