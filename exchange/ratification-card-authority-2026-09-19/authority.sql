-- Unnumbered prospective authority storage; no issuer, role grant or seed.
-- Requires operators' tenant-composite key, graph storage and source-fence SQL.
BEGIN;

CREATE TABLE spine.ratification_authority_heads (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants,
    revision bigint NOT NULL DEFAULT 0 CHECK (revision >= 0)
);
CREATE TABLE spine.ratification_authority_revisions (
    tenant_id uuid NOT NULL REFERENCES spine.ratification_authority_heads,
    revision bigint NOT NULL CHECK (revision > 0),
    graph_release_id text NOT NULL,
    valid_from timestamptz NOT NULL CHECK (isfinite(valid_from)),
    valid_until timestamptz CHECK (isfinite(valid_until)),
    issuer_ref text NOT NULL CHECK (issuer_ref ~ '^[!-~]{1,200}$'),
    evidence_ref text NOT NULL CHECK (evidence_ref ~ '^[!-~]{1,200}$'),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    assembling_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),
    PRIMARY KEY (tenant_id, revision),
    UNIQUE (tenant_id, revision, graph_release_id),
    FOREIGN KEY (tenant_id, graph_release_id)
        REFERENCES spine.graph_releases(tenant_id, release_id),
    CHECK (valid_until IS NULL OR valid_until > valid_from)
);
CREATE TABLE spine.ratification_authority_seats (
    tenant_id uuid NOT NULL,
    revision bigint NOT NULL,
    assignment_id integer NOT NULL CHECK (assignment_id > 0),
    graph_release_id text NOT NULL,
    operator_id uuid NOT NULL,
    action text NOT NULL CHECK (action = 'operator_ratify'),
    seat_node_id text NOT NULL,
    scope_kind text NOT NULL CHECK (scope_kind IN ('node', 'campus_wide')),
    scope_node_id text,
    capacity text NOT NULL CHECK (capacity IN ('ordinary', 'shield_officer', 'shield_backup')),
    backup_for_operator_id uuid,
    PRIMARY KEY (tenant_id, revision, assignment_id),
    UNIQUE NULLS NOT DISTINCT (tenant_id, revision, operator_id, seat_node_id,
                              scope_kind, scope_node_id, capacity),
    FOREIGN KEY (tenant_id, revision, graph_release_id)
        REFERENCES spine.ratification_authority_revisions(tenant_id, revision, graph_release_id),
    FOREIGN KEY (tenant_id, operator_id) REFERENCES spine.operators(tenant_id, operator_id),
    FOREIGN KEY (tenant_id, backup_for_operator_id) REFERENCES spine.operators(tenant_id, operator_id),
    FOREIGN KEY (tenant_id, graph_release_id, seat_node_id)
        REFERENCES spine.graph_nodes(tenant_id, release_id, node_id),
    FOREIGN KEY (tenant_id, graph_release_id, scope_node_id)
        REFERENCES spine.graph_nodes(tenant_id, release_id, node_id),
    CHECK ((scope_kind = 'node') = (scope_node_id IS NOT NULL)),
    CHECK ((capacity = 'shield_backup') = (backup_for_operator_id IS NOT NULL)),
    CHECK (backup_for_operator_id IS DISTINCT FROM operator_id)
);

CREATE FUNCTION spine.keep_ratification_authority() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    RAISE EXCEPTION 'Ratification authority history is immutable' USING ERRCODE='23514';
END $$;

CREATE FUNCTION spine.prepare_ratification_authority_revision() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE h bigint;
BEGIN
    SELECT revision INTO h FROM spine.ratification_authority_heads
        WHERE tenant_id=NEW.tenant_id FOR UPDATE;
    IF h IS NULL OR h=9223372036854775807 OR NEW.revision<>h+1 THEN
        RAISE EXCEPTION 'Prepare the next authority revision' USING ERRCODE='23514';
    END IF;
    NEW.assembling_xid:=pg_current_xact_id();
    NEW.recorded_at:=clock_timestamp();
    RETURN NEW;
END $$;

CREATE FUNCTION spine.prepare_ratification_authority_seat() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE h bigint;
BEGIN
    SELECT revision INTO h FROM spine.ratification_authority_heads
        WHERE tenant_id=NEW.tenant_id FOR UPDATE;
    IF h IS NULL OR h=9223372036854775807 OR NEW.revision<>h+1
       OR NOT EXISTS (SELECT 1 FROM spine.ratification_authority_revisions r
          WHERE r.tenant_id=NEW.tenant_id AND r.revision=NEW.revision
            AND r.assembling_xid=pg_current_xact_id()) THEN
        RAISE EXCEPTION 'Assemble seats only with their unpublished revision' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;

CREATE FUNCTION spine.publish_ratification_authority_head() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        IF NEW.revision<>0 THEN
            RAISE EXCEPTION 'Authority starts empty' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR OLD.revision=9223372036854775807
       OR NEW.revision<>OLD.revision+1 OR NOT EXISTS (
          SELECT 1 FROM spine.ratification_authority_revisions r
          WHERE r.tenant_id=NEW.tenant_id AND r.revision=NEW.revision
            AND r.assembling_xid=pg_current_xact_id()) THEN
        RAISE EXCEPTION 'Publish the exact newly assembled authority revision' USING ERRCODE='23514';
    END IF;
    -- Both directions matter: a backup names an officer, and an officer has
    -- a named backup. This is an explicit assignment, not a graph-derived grant.
    IF EXISTS (
        SELECT 1 FROM spine.ratification_authority_seats s
        WHERE s.tenant_id=NEW.tenant_id AND s.revision=NEW.revision
          AND s.capacity IN ('shield_officer','shield_backup')
          AND NOT EXISTS (
            SELECT 1 FROM spine.ratification_authority_seats counterpart
            WHERE counterpart.tenant_id=s.tenant_id AND counterpart.revision=s.revision
              AND counterpart.scope_kind=s.scope_kind
              AND counterpart.scope_node_id IS NOT DISTINCT FROM s.scope_node_id
              AND ((s.capacity='shield_backup' AND counterpart.capacity='shield_officer'
                    AND counterpart.operator_id=s.backup_for_operator_id)
                OR (s.capacity='shield_officer' AND counterpart.capacity='shield_backup'
                    AND counterpart.backup_for_operator_id=s.operator_id)))) THEN
        RAISE EXCEPTION 'Shield appointments need their named counterpart in the same scope' USING ERRCODE='23514';
    END IF;
    RETURN NEW;
END $$;

-- An unfinished draft cannot commit and then acquire children from another
-- transaction. Publication is part of the same atomic configuration act.
CREATE FUNCTION spine.require_ratification_authority_publication() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM spine.ratification_authority_heads h
                   WHERE h.tenant_id=NEW.tenant_id AND h.revision>=NEW.revision) THEN
        RAISE EXCEPTION 'Authority revision must publish in its assembling transaction' USING ERRCODE='23514';
    END IF;
    RETURN NULL;
END $$;

CREATE TRIGGER ratification_authority_revision_prepared
    BEFORE INSERT ON spine.ratification_authority_revisions
    FOR EACH ROW EXECUTE FUNCTION spine.prepare_ratification_authority_revision();
CREATE TRIGGER ratification_authority_seat_prepared
    BEFORE INSERT ON spine.ratification_authority_seats
    FOR EACH ROW EXECUTE FUNCTION spine.prepare_ratification_authority_seat();
CREATE TRIGGER ratification_authority_head_published
    BEFORE INSERT OR UPDATE ON spine.ratification_authority_heads
    FOR EACH ROW EXECUTE FUNCTION spine.publish_ratification_authority_head();
CREATE CONSTRAINT TRIGGER ratification_authority_revision_published
    AFTER INSERT ON spine.ratification_authority_revisions
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
    EXECUTE FUNCTION spine.require_ratification_authority_publication();
ALTER TABLE spine.ratification_authority_revisions ENABLE ALWAYS TRIGGER ratification_authority_revision_prepared;
ALTER TABLE spine.ratification_authority_seats ENABLE ALWAYS TRIGGER ratification_authority_seat_prepared;
ALTER TABLE spine.ratification_authority_heads ENABLE ALWAYS TRIGGER ratification_authority_head_published;
ALTER TABLE spine.ratification_authority_revisions ENABLE ALWAYS TRIGGER ratification_authority_revision_published;

DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['ratification_authority_heads','ratification_authority_revisions',
                             'ratification_authority_seats'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY tenant_isolation ON spine.%I '
            'USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant())',n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
        -- Same actual fence as source/graph writers, before tuple locks.
        EXECUTE format('CREATE TRIGGER aa_authority_source_fence BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
            'FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_statement_fence()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_authority_source_fence',n);
        EXECUTE format('CREATE TRIGGER aa_authority_tenant BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
            'FOR EACH ROW EXECUTE FUNCTION spine.source_write_tenant_coherence()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_authority_tenant',n);
        EXECUTE format('CREATE TRIGGER authority_history_kept BEFORE %s ON spine.%I '
            'FOR EACH STATEMENT EXECUTE FUNCTION spine.keep_ratification_authority()',
            CASE WHEN n='ratification_authority_heads' THEN 'DELETE OR TRUNCATE' ELSE 'UPDATE OR DELETE OR TRUNCATE' END,n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER authority_history_kept',n);
    END LOOP;
END $$;

REVOKE ALL ON FUNCTION spine.keep_ratification_authority(),
    spine.prepare_ratification_authority_revision(),spine.prepare_ratification_authority_seat(),
    spine.publish_ratification_authority_head(),spine.require_ratification_authority_publication()
    FROM PUBLIC,spine_app;
COMMIT;
