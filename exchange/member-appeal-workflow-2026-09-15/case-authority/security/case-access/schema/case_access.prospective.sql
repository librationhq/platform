-- Unnumbered PRIVATE synthetic mechanism. No real issuer/content authority.
-- Requires frozen source-fence, opening, responsibility and explicit-grant SQL.
BEGIN;

CREATE TABLE spine.case_security_config_heads (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants,
    revision bigint NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE spine.case_security_configs (
    tenant_id uuid NOT NULL REFERENCES spine.case_security_config_heads,
    revision bigint NOT NULL CHECK(revision>0),
    graph_release_id text NOT NULL,
    valid_from timestamptz NOT NULL CHECK(isfinite(valid_from)),
    valid_until timestamptz NOT NULL CHECK(isfinite(valid_until)),
    route_policy_ref text NOT NULL CHECK(route_policy_ref~'^[!-~]{1,200}$'),
    qualification text NOT NULL DEFAULT 'synthetic_fixture_only'
        CHECK(qualification='synthetic_fixture_only'),
    PRIMARY KEY(tenant_id,revision),
    UNIQUE(tenant_id,revision,graph_release_id),
    FOREIGN KEY(tenant_id,graph_release_id) REFERENCES spine.graph_releases(tenant_id,release_id),
    CHECK(valid_until>valid_from)
);
CREATE TABLE spine.case_security_seats (
    tenant_id uuid NOT NULL,
    config_revision bigint NOT NULL,
    graph_release_id text NOT NULL,
    operator_id uuid NOT NULL,
    seat_node_id text NOT NULL,
    scope_node_id text NOT NULL,
    capacity text NOT NULL CHECK(capacity IN ('ordinary','shield_officer','shield_backup')),
    backup_for_operator_id uuid,
    PRIMARY KEY(tenant_id,config_revision,operator_id,seat_node_id,scope_node_id,capacity),
    FOREIGN KEY(tenant_id,config_revision,graph_release_id)
        REFERENCES spine.case_security_configs(tenant_id,revision,graph_release_id),
    FOREIGN KEY(tenant_id,operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    FOREIGN KEY(tenant_id,backup_for_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    FOREIGN KEY(tenant_id,graph_release_id,seat_node_id) REFERENCES spine.graph_nodes(tenant_id,release_id,node_id),
    FOREIGN KEY(tenant_id,graph_release_id,scope_node_id) REFERENCES spine.graph_nodes(tenant_id,release_id,node_id),
    CHECK((capacity='shield_backup')=(backup_for_operator_id IS NOT NULL)),
    CHECK(backup_for_operator_id IS DISTINCT FROM operator_id)
);
CREATE TABLE spine.case_security_jurisdictions (
    tenant_id uuid NOT NULL,
    config_revision bigint NOT NULL,
    graph_release_id text NOT NULL,
    appeal_id uuid NOT NULL,
    scope_node_id text NOT NULL,
    PRIMARY KEY(tenant_id,config_revision,appeal_id,scope_node_id),
    FOREIGN KEY(tenant_id,config_revision,graph_release_id)
        REFERENCES spine.case_security_configs(tenant_id,revision,graph_release_id),
    FOREIGN KEY(tenant_id,appeal_id) REFERENCES spine.member_appeal_openings(tenant_id,appeal_id),
    FOREIGN KEY(tenant_id,graph_release_id,scope_node_id) REFERENCES spine.graph_nodes(tenant_id,release_id,node_id)
);

-- Retained identities survive deletion/recreation. Protected data is never
-- stored here: OLD/NEW SQL comparison only decides whether to advance.
CREATE TABLE spine.case_security_source_versions (
    tenant_id uuid NOT NULL REFERENCES spine.tenants,
    source_kind text NOT NULL CHECK(source_kind IN ('report','receipt','card','dek','ai_run','notice')),
    source_id uuid NOT NULL,
    revision bigint NOT NULL CHECK(revision>0),
    live boolean NOT NULL,
    PRIMARY KEY(tenant_id,source_kind,source_id)
);
CREATE TABLE spine.case_security_assessments (
    tenant_id uuid NOT NULL,
    appeal_id uuid NOT NULL,
    revision bigint NOT NULL CHECK(revision>0),
    config_revision bigint NOT NULL,
    concern_status text NOT NULL CHECK(concern_status IN ('unknown','ordinary','elevated')),
    source_status text NOT NULL CHECK(source_status IN ('unknown','ordinary','elevated')),
    valid_from timestamptz NOT NULL CHECK(isfinite(valid_from)),
    valid_until timestamptz NOT NULL CHECK(isfinite(valid_until)),
    qualification text NOT NULL DEFAULT 'synthetic_fixture_only'
        CHECK(qualification='synthetic_fixture_only'),
    PRIMARY KEY(tenant_id,appeal_id,revision),
    FOREIGN KEY(tenant_id,appeal_id) REFERENCES spine.member_appeal_openings(tenant_id,appeal_id),
    FOREIGN KEY(tenant_id,config_revision) REFERENCES spine.case_security_configs(tenant_id,revision),
    CHECK(valid_until>valid_from)
);
CREATE TABLE spine.case_security_assessment_sources (
    tenant_id uuid NOT NULL,
    appeal_id uuid NOT NULL,
    assessment_revision bigint NOT NULL,
    source_kind text NOT NULL,
    source_id uuid NOT NULL,
    source_revision bigint NOT NULL CHECK(source_revision>0),
    PRIMARY KEY(tenant_id,appeal_id,assessment_revision,source_kind,source_id),
    FOREIGN KEY(tenant_id,appeal_id,assessment_revision)
        REFERENCES spine.case_security_assessments(tenant_id,appeal_id,revision),
    FOREIGN KEY(tenant_id,source_kind,source_id)
        REFERENCES spine.case_security_source_versions(tenant_id,source_kind,source_id)
);
CREATE TABLE spine.case_security_assessment_implicated_seats (
    tenant_id uuid NOT NULL,
    appeal_id uuid NOT NULL,
    assessment_revision bigint NOT NULL,
    graph_release_id text NOT NULL,
    seat_node_id text NOT NULL,
    PRIMARY KEY(tenant_id,appeal_id,assessment_revision,seat_node_id),
    FOREIGN KEY(tenant_id,appeal_id,assessment_revision)
        REFERENCES spine.case_security_assessments(tenant_id,appeal_id,revision),
    FOREIGN KEY(tenant_id,graph_release_id,seat_node_id) REFERENCES spine.graph_nodes(tenant_id,release_id,node_id)
);

CREATE FUNCTION spine.case_access_fixture_row() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Case fixture tenant mismatch';
    END IF;
    PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic FOR SHARE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Only an actual synthetic tenant can carry this private fixture configuration'; END IF;
    RETURN NEW;
END $$;
CREATE FUNCTION spine.case_access_keep_history() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN RAISE EXCEPTION 'Case configuration and assessment history are immutable'; END $$;

-- A config revision is assembled before publication. Nothing can be appended
-- beneath a published revision and thereby change it without a head change.
CREATE FUNCTION spine.case_access_unpublished_config() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE r bigint; h bigint;
BEGIN
    IF TG_TABLE_NAME='case_security_configs' THEN r:=NEW.revision;
    ELSE r:=NEW.config_revision; END IF;
    SELECT revision INTO h FROM spine.case_security_config_heads WHERE tenant_id=NEW.tenant_id FOR UPDATE;
    IF h IS NULL OR r<>h+1 THEN RAISE EXCEPTION 'Assemble only the next unpublished case configuration'; END IF;
    RETURN NEW;
END $$;
CREATE FUNCTION spine.case_access_config_head() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        IF NEW.revision<>0 THEN RAISE EXCEPTION 'Case configuration starts empty'; END IF;
    ELSIF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.revision<>OLD.revision+1
       OR NOT EXISTS(SELECT 1 FROM spine.case_security_configs WHERE tenant_id=NEW.tenant_id AND revision=NEW.revision) THEN
        RAISE EXCEPTION 'Publish the exact next case configuration';
    END IF;
    IF TG_OP='UPDATE' AND EXISTS (
        SELECT 1 FROM spine.case_security_seats b WHERE b.tenant_id=NEW.tenant_id
          AND b.config_revision=NEW.revision AND b.capacity='shield_backup'
          AND NOT EXISTS(SELECT 1 FROM spine.case_security_seats o
              WHERE o.tenant_id=b.tenant_id AND o.config_revision=b.config_revision
                AND o.scope_node_id=b.scope_node_id AND o.capacity='shield_officer'
                AND o.operator_id=b.backup_for_operator_id)) THEN
        RAISE EXCEPTION 'A shield backup must name an officer configured in the same revision and scope';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER case_access_config_head BEFORE INSERT OR UPDATE ON spine.case_security_config_heads
    FOR EACH ROW EXECUTE FUNCTION spine.case_access_config_head();
ALTER TABLE spine.case_security_config_heads ENABLE ALWAYS TRIGGER case_access_config_head;

-- Assessment child membership must be immutable too. The assessment's INSERT
-- transaction is the only assembling transaction; later child additions refuse.
ALTER TABLE spine.case_security_assessments ADD COLUMN assembling_xid xid8 NOT NULL DEFAULT pg_current_xact_id();
CREATE FUNCTION spine.case_access_assessment_insert() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE last_revision bigint;
BEGIN
    PERFORM 1 FROM spine.appeals WHERE tenant_id=NEW.tenant_id AND appeal_id=NEW.appeal_id FOR UPDATE;
    SELECT max(revision) INTO last_revision FROM spine.case_security_assessments
        WHERE tenant_id=NEW.tenant_id AND appeal_id=NEW.appeal_id;
    IF NEW.revision<>coalesce(last_revision,0)+1 THEN RAISE EXCEPTION 'Append the next assessment revision'; END IF;
    NEW.assembling_xid:=pg_current_xact_id();
    RETURN NEW;
END $$;
CREATE TRIGGER case_access_assessment_insert BEFORE INSERT ON spine.case_security_assessments
    FOR EACH ROW EXECUTE FUNCTION spine.case_access_assessment_insert();
ALTER TABLE spine.case_security_assessments ENABLE ALWAYS TRIGGER case_access_assessment_insert;
CREATE FUNCTION spine.case_access_assessment_child() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM spine.case_security_assessments WHERE tenant_id=NEW.tenant_id
        AND appeal_id=NEW.appeal_id AND revision=NEW.assessment_revision AND assembling_xid=pg_current_xact_id()) THEN
        RAISE EXCEPTION 'Assessment source sets are sealed with their original transaction';
    END IF;
    IF TG_TABLE_NAME='case_security_assessment_implicated_seats' THEN
      IF NOT EXISTS (
        SELECT 1 FROM spine.case_security_assessments a
        JOIN spine.case_security_configs c ON c.tenant_id=a.tenant_id AND c.revision=a.config_revision
        WHERE a.tenant_id=NEW.tenant_id AND a.appeal_id=NEW.appeal_id
          AND a.revision=NEW.assessment_revision AND c.graph_release_id=NEW.graph_release_id) THEN
        RAISE EXCEPTION 'Implicated seat must belong to the assessment configuration release';
      END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE FUNCTION spine.case_access_source_version() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE t uuid; i uuid; before_value jsonb; after_value jsonb; expected_kind text; expected_key text;
BEGIN
    -- This trigger-only capability is bound to the actual six relation OIDs.
    -- Depth is not authority: real receipt transfer invokes nested triggers.
    SELECT k,id_key INTO expected_kind,expected_key FROM (VALUES
        ('spine.reports'::regclass,'report','report_id'),
        ('spine.intake_receipts'::regclass,'receipt','receipt_id'),
        ('spine.cards'::regclass,'card','card_id'),
        ('spine.dek_registry'::regclass,'dek','dek_id'),
        ('spine.ai_runs'::regclass,'ai_run','run_id'),
        ('spine.notices'::regclass,'notice','notice_id')) AS allowed(rel,k,id_key)
        WHERE rel=TG_RELID;
    IF expected_kind IS NULL OR TG_WHEN<>'AFTER' OR TG_LEVEL<>'ROW'
       OR TG_OP NOT IN ('INSERT','UPDATE','DELETE') OR TG_NARGS<>2
       OR TG_ARGV[0] IS DISTINCT FROM expected_kind OR TG_ARGV[1] IS DISTINCT FROM expected_key THEN
        RAISE EXCEPTION 'Unbound source witness trigger';
    END IF;
    -- Compare in SQL only; never retain or hash these potentially protected values.
    IF TG_OP='UPDATE' THEN
        before_value:=to_jsonb(OLD); after_value:=to_jsonb(NEW);
        IF TG_TABLE_NAME='notices' THEN
            before_value:=jsonb_build_array(OLD.tenant_id,OLD.notice_id,OLD.card_id,OLD.approval_id,
                OLD.correction_event_id,OLD.template_release,OLD.template_id,OLD.template_slots,OLD.instruction,OLD.harm_correction);
            after_value:=jsonb_build_array(NEW.tenant_id,NEW.notice_id,NEW.card_id,NEW.approval_id,
                NEW.correction_event_id,NEW.template_release,NEW.template_id,NEW.template_slots,NEW.instruction,NEW.harm_correction);
        END IF;
        IF before_value IS NOT DISTINCT FROM after_value THEN RETURN NULL; END IF;
        IF OLD.tenant_id IS DISTINCT FROM NEW.tenant_id
           OR to_jsonb(OLD)->>TG_ARGV[1] IS DISTINCT FROM to_jsonb(NEW)->>TG_ARGV[1] THEN
            RAISE EXCEPTION 'A witnessed source identity cannot be moved';
        END IF;
    END IF;
    IF TG_OP='DELETE' THEN t:=OLD.tenant_id; i:=(to_jsonb(OLD)->>TG_ARGV[1])::uuid;
    ELSE t:=NEW.tenant_id; i:=(to_jsonb(NEW)->>TG_ARGV[1])::uuid; END IF;
    IF t IS DISTINCT FROM spine.current_tenant() THEN RAISE EXCEPTION 'Source witness tenant mismatch'; END IF;
    INSERT INTO spine.case_security_source_versions(tenant_id,source_kind,source_id,revision,live)
        VALUES(t,TG_ARGV[0],i,1,TG_OP<>'DELETE')
        ON CONFLICT(tenant_id,source_kind,source_id) DO UPDATE
        SET revision=spine.case_security_source_versions.revision+1,live=EXCLUDED.live;
    RETURN NULL;
END $$;
CREATE FUNCTION spine.case_access_guard_version() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER AS $$
BEGIN
    -- Shape guard only. Minting authority is the isolated trigger role's table privilege.
    IF TG_OP='INSERT' THEN
        IF NEW.revision<>1 THEN RAISE EXCEPTION 'Invalid initial source witness'; END IF;
    ELSIF ROW(NEW.tenant_id,NEW.source_kind,NEW.source_id) IS DISTINCT FROM ROW(OLD.tenant_id,OLD.source_kind,OLD.source_id)
       OR NEW.revision<>OLD.revision+1 THEN RAISE EXCEPTION 'Invalid source witness advancement'; END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER case_access_guard_version BEFORE INSERT OR UPDATE ON spine.case_security_source_versions
    FOR EACH ROW EXECUTE FUNCTION spine.case_access_guard_version();
ALTER TABLE spine.case_security_source_versions ENABLE ALWAYS TRIGGER case_access_guard_version;

DO $$ DECLARE item text[]; relation_name text; BEGIN
    FOREACH item SLICE 1 IN ARRAY ARRAY[
        ['reports','report','report_id'],['intake_receipts','receipt','receipt_id'],
        ['cards','card','card_id'],['dek_registry','dek','dek_id'],
        ['ai_runs','ai_run','run_id'],['notices','notice','notice_id']] LOOP
        EXECUTE format('CREATE TRIGGER zz_case_source_version AFTER INSERT OR UPDATE OR DELETE ON spine.%I '
            'FOR EACH ROW EXECUTE FUNCTION spine.case_access_source_version(%L,%L)',item[1],item[2],item[3]);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER zz_case_source_version',item[1]);
    END LOOP;
    -- These are the only additions to the frozen source fence's relation set.
    -- Notice send state/expiry do not feed case security and do not seek this fence.
    CREATE TRIGGER aa_case_notice_insert_delete BEFORE INSERT OR DELETE ON spine.notices
        FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_statement_fence();
    CREATE TRIGGER aa_case_notice_context BEFORE UPDATE OF tenant_id,notice_id,card_id,approval_id,
        correction_event_id,template_release,template_id,template_slots,instruction,harm_correction ON spine.notices
        FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_statement_fence();
    FOREACH relation_name IN ARRAY ARRAY['ai_runs','notices'] LOOP
        IF relation_name='ai_runs' THEN
            EXECUTE format('CREATE TRIGGER aa_source_write_fence BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                'FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_statement_fence()',relation_name);
            EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_source_write_fence',relation_name);
        END IF;
        EXECUTE format('CREATE TRIGGER aa_case_source_tenant BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
            'FOR EACH ROW EXECUTE FUNCTION spine.source_write_tenant_coherence()',relation_name);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_case_source_tenant',relation_name);
        EXECUTE format('CREATE TRIGGER aa_case_source_no_truncate BEFORE TRUNCATE ON spine.%I '
            'FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_no_truncate()',relation_name);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_case_source_no_truncate',relation_name);
    END LOOP;
END $$;
ALTER TABLE spine.notices ENABLE ALWAYS TRIGGER aa_case_notice_insert_delete;
ALTER TABLE spine.notices ENABLE ALWAYS TRIGGER aa_case_notice_context;

DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['case_security_config_heads','case_security_configs','case_security_seats',
        'case_security_jurisdictions','case_security_source_versions','case_security_assessments',
        'case_security_assessment_sources','case_security_assessment_implicated_seats'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY tenant_isolation ON spine.%I USING(tenant_id=spine.current_tenant()) '
            'WITH CHECK(tenant_id=spine.current_tenant())',n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
        IF n='case_security_source_versions' THEN
            EXECUTE format('CREATE TRIGGER case_history_kept BEFORE DELETE OR TRUNCATE ON spine.%I '
                'FOR EACH STATEMENT EXECUTE FUNCTION spine.case_access_keep_history()',n);
        ELSE
            EXECUTE format('CREATE TRIGGER aa_case_writer BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                'FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_statement_fence()',n);
            EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_case_writer',n);
            EXECUTE format('CREATE TRIGGER case_fixture_tenant BEFORE INSERT OR UPDATE ON spine.%I '
                'FOR EACH ROW EXECUTE FUNCTION spine.case_access_fixture_row()',n);
            EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER case_fixture_tenant',n);
            EXECUTE format('CREATE TRIGGER case_history_kept BEFORE %s ON spine.%I '
                'FOR EACH STATEMENT EXECUTE FUNCTION spine.case_access_keep_history()',
                CASE WHEN n='case_security_config_heads' THEN 'DELETE OR TRUNCATE' ELSE 'UPDATE OR DELETE OR TRUNCATE' END,n);
        END IF;
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER case_history_kept',n);
    END LOOP;
    FOREACH n IN ARRAY ARRAY['case_security_configs','case_security_seats','case_security_jurisdictions'] LOOP
        EXECUTE format('CREATE TRIGGER case_unpublished BEFORE INSERT ON spine.%I '
            'FOR EACH ROW EXECUTE FUNCTION spine.case_access_unpublished_config()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER case_unpublished',n);
    END LOOP;
    FOREACH n IN ARRAY ARRAY['case_security_assessment_sources','case_security_assessment_implicated_seats'] LOOP
        EXECUTE format('CREATE TRIGGER case_assessment_child BEFORE INSERT ON spine.%I '
            'FOR EACH ROW EXECUTE FUNCTION spine.case_access_assessment_child()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER case_assessment_child',n);
    END LOOP;
END $$;
-- Narrow projection: a caller never gains events.payload or arbitrary JSON
-- values. Invalid/optional links have distinct booleans; malformed IDs become
-- NULL without a cast exception echo. No hash below is a proof verification.
CREATE ROLE case_event_metadata_reader NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO case_event_metadata_reader;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.try_uuid(text) TO case_event_metadata_reader;
GRANT SELECT(tenant_id,event_id,card_id,literal,seq,row_hash,actor_type,payload)
    ON spine.events TO case_event_metadata_reader;
CREATE VIEW spine.case_security_event_links WITH (security_barrier=true,security_invoker=false) AS
SELECT tenant_id,event_id,card_id,literal,seq,row_hash,
       (actor_type='human') AS human_actor,
       CASE WHEN literal='report.dispositioned' THEN payload->>'disposition'='not_campus'
            ELSE false END AS not_campus,
       CASE WHEN literal='correction.issued' THEN spine.try_uuid(payload->>'corrects_event_id') END AS corrects_event_id,
       CASE WHEN literal='correction.issued' THEN spine.try_uuid(payload->>'corrects_notice_id') END AS corrects_notice_id,
       CASE WHEN literal='correction.issued' THEN payload ? 'corrects_notice_id' ELSE false END AS notice_link_present,
       CASE WHEN literal='correction.issued' THEN
           jsonb_typeof(payload->'corrects_event_id')='string'
           AND spine.try_uuid(payload->>'corrects_event_id') IS NOT NULL
           AND (NOT (payload ? 'corrects_notice_id') OR
                (jsonb_typeof(payload->'corrects_notice_id')='string'
                 AND spine.try_uuid(payload->>'corrects_notice_id') IS NOT NULL))
           ELSE false END AS links_valid
FROM spine.events WHERE tenant_id=spine.current_tenant();
ALTER VIEW spine.case_security_event_links OWNER TO case_event_metadata_reader;
REVOKE ALL ON spine.case_security_event_links FROM PUBLIC,spine_app;

-- No role is adopted or granted to an application/fixture role. A name collision
-- refuses migration; deployment of this private prospective capability is separate.
CREATE ROLE case_source_witness_writer NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
GRANT USAGE ON SCHEMA spine TO case_source_witness_writer;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO case_source_witness_writer;
GRANT SELECT,INSERT,UPDATE ON spine.case_security_source_versions TO case_source_witness_writer;
ALTER FUNCTION spine.case_access_source_version() OWNER TO case_source_witness_writer;
REVOKE ALL ON FUNCTION spine.case_access_fixture_row(),spine.case_access_keep_history(),
    spine.case_access_unpublished_config(),spine.case_access_config_head(),spine.case_access_assessment_insert(),
    spine.case_access_assessment_child(),spine.case_access_source_version(),spine.case_access_guard_version()
    FROM PUBLIC,spine_app;
COMMIT;
