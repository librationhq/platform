-- Disposable fictional qualification only. No production role or privilege.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-card-authority';
CREATE ROLE authority_fixture_writer LOGIN PASSWORD 'fictional-authority-writer'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
CREATE ROLE authority_fixture_source LOGIN PASSWORD 'fictional-authority-source'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine,graph TO authority_fixture_writer,authority_fixture_source;
GRANT SELECT ON graph.nodes,graph.edges,graph.releases TO authority_fixture_writer;
GRANT SELECT ON spine.tenants,spine.operators TO authority_fixture_writer,authority_fixture_source;
-- UPDATE of one column permits the real FOR SHARE identity lock. It is not
-- exercised as an identity mutation by the publisher.
GRANT UPDATE(operator_id) ON spine.operators TO authority_fixture_writer;
GRANT UPDATE(active) ON spine.operators TO authority_fixture_source;
GRANT INSERT ON spine.releases,spine.graph_releases,spine.graph_nodes,spine.graph_edges
    TO authority_fixture_source;
-- Extra mutation privileges are test-only: negative tests must reach the actual
-- immutable-history guards, rather than pass because permission was absent.
GRANT SELECT,INSERT,UPDATE,DELETE,TRUNCATE ON spine.ratification_authority_heads,
    spine.ratification_authority_revisions,spine.ratification_authority_seats
    TO authority_fixture_writer;
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences
    TO spine_app,authority_fixture_writer,authority_fixture_source;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.source_write_statement_fence(),spine.source_write_tenant_coherence()
    TO spine_app,authority_fixture_writer,authority_fixture_source;
GRANT EXECUTE ON FUNCTION spine.keep_ratification_authority(),
    spine.prepare_ratification_authority_revision(),spine.prepare_ratification_authority_seat(),
    spine.publish_ratification_authority_head(),spine.require_ratification_authority_publication()
    TO authority_fixture_writer;

CREATE FUNCTION spine.authority_fixture_partial_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_user='authority_fixture_writer'
       AND current_setting('application_name')='authority-fixture-partial-refusal'
       AND NEW.assignment_id=2
       AND EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                    AND synthetic AND slug LIKE 'card-authority-%') THEN
        IF spine.case_source_fence_mode(NEW.tenant_id)<>'admission'
           OR NOT EXISTS (SELECT 1 FROM spine.ratification_authority_revisions
                           WHERE tenant_id=NEW.tenant_id AND revision=NEW.revision)
           OR (SELECT count(*) FROM spine.ratification_authority_seats
                WHERE tenant_id=NEW.tenant_id AND revision=NEW.revision)<>1 THEN
            RAISE EXCEPTION 'Fictional partial-publication prerequisites absent';
        END IF;
        RAISE EXCEPTION 'Fictional partial authority insert refusal' USING ERRCODE='PX966';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_authority_fixture_partial_fault
    BEFORE INSERT ON spine.ratification_authority_seats
    FOR EACH ROW EXECUTE FUNCTION spine.authority_fixture_partial_fault();

CREATE FUNCTION spine.authority_fixture_commit_fault() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_user='authority_fixture_writer'
       AND current_setting('application_name')='authority-fixture-commit-refusal'
       AND NEW.revision>0
       AND EXISTS (SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id
                    AND synthetic AND slug LIKE 'card-authority-%') THEN
        IF spine.case_source_fence_mode(NEW.tenant_id)<>'admission'
           OR NOT EXISTS (SELECT 1 FROM spine.ratification_authority_revisions
                WHERE tenant_id=NEW.tenant_id AND revision=NEW.revision)
           OR NOT EXISTS (SELECT 1 FROM spine.ratification_authority_seats
                WHERE tenant_id=NEW.tenant_id AND revision=NEW.revision) THEN
            RAISE EXCEPTION 'Fictional commit prerequisites absent';
        END IF;
        RAISE EXCEPTION 'Fictional outer authority commit refusal' USING ERRCODE='PX967';
    END IF;
    RETURN NEW;
END $$;
CREATE CONSTRAINT TRIGGER zz_authority_fixture_commit_fault
    AFTER UPDATE ON spine.ratification_authority_heads DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.authority_fixture_commit_fault();
COMMIT;
