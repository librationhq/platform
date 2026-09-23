-- Fictional isolated test data. Only this runner's disposable database.
INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES
('00000000-0000-4000-8000-0000000000aa','tenant-unit-a','Fictional campus A',true),
('00000000-0000-4000-8000-0000000000bb','tenant-unit-b','Fictional campus B',true);
CREATE SCHEMA tenant_fixture;
CREATE TABLE tenant_fixture.notes (
  tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
  label text NOT NULL,
  PRIMARY KEY(tenant_id,label)
);
ALTER TABLE tenant_fixture.notes ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenant_fixture.notes FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON tenant_fixture.notes
USING (tenant_id=spine.current_tenant());
CREATE FUNCTION tenant_fixture.check_tenant_at_commit() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF spine.current_tenant() IS DISTINCT FROM NEW.tenant_id THEN
    RAISE EXCEPTION 'Fictional deferred constraint lost its tenant context';
  END IF;
  IF NEW.label LIKE '%:reject-at-commit' THEN
    RAISE EXCEPTION 'Fictional deferred constraint rejects this test row'
      USING ERRCODE = '23514';
  END IF;
  RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER tenant_context_at_commit
AFTER INSERT ON tenant_fixture.notes DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION tenant_fixture.check_tenant_at_commit();
CREATE ROLE tenant_tx_probe LOGIN PASSWORD 'test' NOSUPERUSER NOBYPASSRLS
NOCREATEDB NOCREATEROLE NOREPLICATION;
GRANT USAGE ON SCHEMA spine,tenant_fixture TO tenant_tx_probe;
GRANT SELECT ON spine.tenants TO tenant_tx_probe;
GRANT SELECT,INSERT ON tenant_fixture.notes TO tenant_tx_probe;
