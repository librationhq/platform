-- Prospective unnumbered mechanics. No production issuer, grant or signature verdict.
BEGIN;
CREATE TABLE spine.inference_qualification_scopes (
    scope_id uuid PRIMARY KEY, tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
    issuer_role name NOT NULL, kind text NOT NULL DEFAULT 'fictional' CHECK(kind='fictional')
);
CREATE TABLE spine.inference_configurations (
    scope_id uuid NOT NULL REFERENCES spine.inference_qualification_scopes,
    configuration_id uuid NOT NULL, stage text NOT NULL CHECK(stage IN ('u1','u2','u3','u4','u5','u6','u7','u8')),
    routing_id bigint NOT NULL REFERENCES spine.ai_model_routing,
    manifest_bytes bytea NOT NULL CHECK(octet_length(manifest_bytes) BETWEEN 1 AND 65536),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(scope_id,configuration_id)
);
CREATE TABLE spine.inference_qualifications (
    scope_id uuid NOT NULL, qualification_id uuid NOT NULL,
    candidate_generation bigint NOT NULL CHECK(candidate_generation>0),
    configuration_id uuid NOT NULL,
    envelope_bytes bytea NOT NULL CHECK(octet_length(envelope_bytes) BETWEEN 1 AND 65536),
    verifier_name text NOT NULL CHECK(length(verifier_name) BETWEEN 1 AND 256),
    verifier_version text NOT NULL CHECK(length(verifier_version) BETWEEN 1 AND 256),
    verifier_sha256 text NOT NULL CHECK(verifier_sha256 ~ '^[0-9a-f]{64}$'),
    evidence_kind text NOT NULL DEFAULT 'fictional-unverified' CHECK(evidence_kind='fictional-unverified'),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(scope_id,qualification_id,candidate_generation),
    FOREIGN KEY(scope_id,configuration_id) REFERENCES spine.inference_configurations
);
CREATE TABLE spine.inference_qualification_heads (
    scope_id uuid NOT NULL REFERENCES spine.inference_qualification_scopes,
    qualification_id uuid NOT NULL, authorization_epoch bigint NOT NULL DEFAULT 0 CHECK(authorization_epoch>=0),
    candidate_generation bigint, state text NOT NULL DEFAULT 'unavailable'
        CHECK(state IN ('unavailable','active','withdrawn')),
    PRIMARY KEY(scope_id,qualification_id),
    CHECK((authorization_epoch=0)=(candidate_generation IS NULL)),
    CHECK((authorization_epoch=0)=(state='unavailable')),
    FOREIGN KEY(scope_id,qualification_id,candidate_generation) REFERENCES spine.inference_qualifications
);
CREATE TABLE spine.inference_qualification_transitions (
    scope_id uuid NOT NULL, qualification_id uuid NOT NULL,
    authorization_epoch bigint NOT NULL CHECK(authorization_epoch>0),
    candidate_generation bigint NOT NULL, state text NOT NULL CHECK(state IN ('active','withdrawn')),
    reason_name text NOT NULL CHECK(length(reason_name) BETWEEN 1 AND 256),
    reason_version text NOT NULL CHECK(length(reason_version) BETWEEN 1 AND 256),
    reason_sha256 text NOT NULL CHECK(reason_sha256 ~ '^[0-9a-f]{64}$'),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    assembling_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),
    PRIMARY KEY(scope_id,qualification_id,authorization_epoch),
    FOREIGN KEY(scope_id,qualification_id) REFERENCES spine.inference_qualification_heads,
    FOREIGN KEY(scope_id,qualification_id,candidate_generation) REFERENCES spine.inference_qualifications
);
CREATE TABLE spine.inference_configuration_heads (
    scope_id uuid NOT NULL REFERENCES spine.inference_qualification_scopes,
    stage text NOT NULL CHECK(stage IN ('u1','u2','u3','u4','u5','u6','u7','u8')),
    configuration_epoch bigint NOT NULL DEFAULT 0 CHECK(configuration_epoch>=0),
    configuration_id uuid, qualification_id uuid,
    PRIMARY KEY(scope_id,stage),
    CHECK((configuration_epoch=0)=(configuration_id IS NULL)),
    CHECK((configuration_epoch=0)=(qualification_id IS NULL)),
    FOREIGN KEY(scope_id,configuration_id) REFERENCES spine.inference_configurations,
    FOREIGN KEY(scope_id,qualification_id) REFERENCES spine.inference_qualification_heads
);
CREATE TABLE spine.inference_configuration_transitions (
    scope_id uuid NOT NULL, stage text NOT NULL, configuration_epoch bigint NOT NULL CHECK(configuration_epoch>0),
    configuration_id uuid NOT NULL, qualification_id uuid NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    assembling_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),
    PRIMARY KEY(scope_id,stage,configuration_epoch),
    FOREIGN KEY(scope_id,stage) REFERENCES spine.inference_configuration_heads,
    FOREIGN KEY(scope_id,configuration_id) REFERENCES spine.inference_configurations,
    FOREIGN KEY(scope_id,qualification_id) REFERENCES spine.inference_qualification_heads
);
CREATE TABLE spine.inference_routing_revision (
    singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
    revision bigint NOT NULL CHECK(revision>=0)
);
INSERT INTO spine.inference_routing_revision VALUES(true,0);
CREATE TABLE spine.inference_routing_changes (
    revision bigint PRIMARY KEY CHECK(revision>0),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    assembling_xid xid8 NOT NULL DEFAULT pg_current_xact_id()
);

CREATE FUNCTION spine.guard_inference_scope() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP<>'INSERT' OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic)
       OR NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname=NEW.issuer_role AND NOT rolsuper AND NOT rolbypassrls) THEN
        RAISE EXCEPTION 'Only immutable fictional qualification scopes are prepared';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER inference_scope_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_qualification_scopes
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_scope();
CREATE TRIGGER inference_scope_no_truncate BEFORE TRUNCATE ON spine.inference_qualification_scopes
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();

CREATE FUNCTION spine.assert_fictional_qualification_scope(s uuid, issuing boolean DEFAULT false) RETURNS void
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE actor name;
BEGIN
    SELECT q.issuer_role INTO actor FROM spine.inference_qualification_scopes q
        JOIN spine.tenants t ON t.tenant_id=q.tenant_id
        WHERE q.scope_id=s AND q.tenant_id=spine.current_tenant() AND q.kind='fictional' AND t.synthetic;
    IF NOT FOUND OR spine.case_source_fence_mode(spine.current_tenant()) IS DISTINCT FROM 'admission' THEN
        RAISE EXCEPTION 'Fictional qualification scope unavailable' USING ERRCODE='42501';
    END IF;
    IF issuing AND actor IS DISTINCT FROM current_user THEN
        RAISE EXCEPTION 'This role cannot publish in the fictional scope' USING ERRCODE='42501';
    END IF;
END $$;

CREATE FUNCTION spine.guard_inference_registry() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE e bigint; g bigint; st text;
BEGIN
    IF TG_OP IN ('DELETE','TRUNCATE') OR (TG_OP='UPDATE' AND TG_TABLE_NAME NOT IN
        ('inference_qualification_heads','inference_configuration_heads')) THEN
        RAISE EXCEPTION 'Qualification registry history is immutable';
    END IF;
    PERFORM spine.assert_fictional_qualification_scope(NEW.scope_id,true);
    IF TG_OP='UPDATE' AND NEW.scope_id IS DISTINCT FROM OLD.scope_id THEN
        RAISE EXCEPTION 'Qualification scope cannot change';
    END IF;
    IF TG_TABLE_NAME='inference_qualification_heads' THEN
        IF TG_OP='INSERT' THEN
            IF NEW.authorization_epoch<>0 OR NEW.candidate_generation IS NOT NULL OR NEW.state<>'unavailable' THEN
                RAISE EXCEPTION 'Qualification head starts empty';
            END IF;
        ELSIF NEW.qualification_id IS DISTINCT FROM OLD.qualification_id
           OR NEW.authorization_epoch<>OLD.authorization_epoch+1 OR NOT EXISTS(
              SELECT 1 FROM spine.inference_qualification_transitions x
              WHERE x.scope_id=NEW.scope_id AND x.qualification_id=NEW.qualification_id
                AND x.authorization_epoch=NEW.authorization_epoch AND x.candidate_generation=NEW.candidate_generation
                AND x.state=NEW.state AND x.assembling_xid=pg_current_xact_id()) THEN
            RAISE EXCEPTION 'Qualification head must advance to its new transition';
        END IF;
    ELSIF TG_TABLE_NAME='inference_configuration_heads' THEN
        IF TG_OP='INSERT' THEN
            IF NEW.configuration_epoch<>0 OR NEW.configuration_id IS NOT NULL OR NEW.qualification_id IS NOT NULL THEN
                RAISE EXCEPTION 'Configuration head starts empty';
            END IF;
        ELSIF NEW.stage IS DISTINCT FROM OLD.stage OR NEW.configuration_epoch<>OLD.configuration_epoch+1
           OR NOT EXISTS(SELECT 1 FROM spine.inference_configuration_transitions x
               WHERE x.scope_id=NEW.scope_id AND x.stage=NEW.stage AND x.configuration_epoch=NEW.configuration_epoch
                 AND x.configuration_id=NEW.configuration_id AND x.qualification_id=NEW.qualification_id
                 AND x.assembling_xid=pg_current_xact_id()) THEN
            RAISE EXCEPTION 'Configuration head must advance to its new transition';
        END IF;
    ELSIF TG_TABLE_NAME='inference_qualification_transitions' THEN
        SELECT authorization_epoch,candidate_generation,state INTO e,g,st
            FROM spine.inference_qualification_heads
            WHERE scope_id=NEW.scope_id AND qualification_id=NEW.qualification_id FOR UPDATE;
        IF NOT FOUND OR NEW.authorization_epoch<>e+1 OR NEW.assembling_xid<>pg_current_xact_id()
           OR (NEW.state='withdrawn' AND (st<>'active' OR NEW.candidate_generation IS DISTINCT FROM g)) THEN
            RAISE EXCEPTION 'Qualification transition must follow the locked current head';
        END IF;
    ELSIF TG_TABLE_NAME='inference_configuration_transitions' THEN
        SELECT configuration_epoch INTO e FROM spine.inference_configuration_heads
            WHERE scope_id=NEW.scope_id AND stage=NEW.stage FOR UPDATE;
        IF NOT FOUND OR NEW.configuration_epoch<>e+1 OR NEW.assembling_xid<>pg_current_xact_id()
           OR NOT EXISTS(SELECT 1 FROM spine.inference_configurations c
               JOIN spine.inference_qualification_heads h ON h.scope_id=c.scope_id
               JOIN spine.inference_qualifications q ON q.scope_id=h.scope_id
                 AND q.qualification_id=h.qualification_id AND q.candidate_generation=h.candidate_generation
               WHERE c.scope_id=NEW.scope_id AND c.configuration_id=NEW.configuration_id AND c.stage=NEW.stage
                 AND h.qualification_id=NEW.qualification_id AND h.state='active'
                 AND q.configuration_id=c.configuration_id) THEN
            RAISE EXCEPTION 'Configuration transition lacks its coherent active qualification';
        END IF;
    END IF;
    RETURN NEW;
END $$;

CREATE FUNCTION spine.require_inference_transition_head() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_TABLE_NAME='inference_qualification_transitions' THEN
        IF NOT EXISTS(SELECT 1 FROM spine.inference_qualification_heads h
            WHERE h.scope_id=NEW.scope_id AND h.qualification_id=NEW.qualification_id
              AND h.authorization_epoch>=NEW.authorization_epoch) THEN
            RAISE EXCEPTION 'Qualification transition was not made current';
        END IF;
    ELSE
        IF NOT EXISTS(SELECT 1 FROM spine.inference_configuration_heads h
            WHERE h.scope_id=NEW.scope_id AND h.stage=NEW.stage
              AND h.configuration_epoch>=NEW.configuration_epoch) THEN
            RAISE EXCEPTION 'Configuration transition was not made current';
        END IF;
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER inference_qualification_transition_complete
    AFTER INSERT ON spine.inference_qualification_transitions DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.require_inference_transition_head();
CREATE CONSTRAINT TRIGGER inference_configuration_transition_complete
    AFTER INSERT ON spine.inference_configuration_transitions DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW EXECUTE FUNCTION spine.require_inference_transition_head();

CREATE FUNCTION spine.advance_inference_routing_revision() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE next_revision bigint;
BEGIN
    IF TG_RELID<>'spine.ai_model_routing'::regclass OR TG_LEVEL<>'STATEMENT'
       OR TG_WHEN<>'BEFORE' OR TG_OP<>'INSERT' THEN
        RAISE EXCEPTION 'Unbound routing revision trigger';
    END IF;
    UPDATE spine.inference_routing_revision SET revision=revision+1
        WHERE singleton RETURNING revision INTO next_revision;
    IF NOT FOUND THEN RAISE EXCEPTION 'Routing revision unavailable'; END IF;
    INSERT INTO spine.inference_routing_changes(revision) VALUES(next_revision);
    RETURN NULL;
END $$;
CREATE FUNCTION spine.guard_inference_routing_revision() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF pg_trigger_depth()<2 OR TG_OP IN ('DELETE','TRUNCATE') THEN
        RAISE EXCEPTION 'Routing revision is owned by actual route insertion';
    END IF;
    IF TG_TABLE_NAME='inference_routing_revision' THEN
        IF TG_OP<>'UPDATE' OR NEW.singleton IS DISTINCT FROM OLD.singleton OR NEW.revision<>OLD.revision+1 THEN
            RAISE EXCEPTION 'Routing revision cannot reset';
        END IF;
    ELSE
        IF TG_OP<>'INSERT' OR NEW.assembling_xid<>pg_current_xact_id()
           OR NOT EXISTS(SELECT 1 FROM spine.inference_routing_revision WHERE singleton AND revision=NEW.revision) THEN
            RAISE EXCEPTION 'Routing history requires its actual statement revision';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER inference_routing_revision_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_routing_revision
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_routing_revision();
CREATE TRIGGER inference_routing_changes_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_routing_changes
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_routing_revision();
CREATE TRIGGER inference_routing_revision_no_truncate BEFORE TRUNCATE ON spine.inference_routing_revision
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
CREATE TRIGGER inference_routing_changes_no_truncate BEFORE TRUNCATE ON spine.inference_routing_changes
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
CREATE TRIGGER aa_inference_routing_revision BEFORE INSERT ON spine.ai_model_routing
    FOR EACH STATEMENT EXECUTE FUNCTION spine.advance_inference_routing_revision();
ALTER TABLE spine.ai_model_routing ENABLE ALWAYS TRIGGER aa_inference_routing_revision;

-- Definer rights provide only exact row locks; no caller receives UPDATE rights
-- on routing revision/heads from permission to perform a current read.
CREATE FUNCTION spine.lock_fictional_inference_routing(s uuid) RETURNS bigint
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE r bigint;
BEGIN
    PERFORM spine.assert_fictional_qualification_scope(s,false);
    SELECT revision INTO r FROM spine.inference_routing_revision WHERE singleton FOR SHARE NOWAIT;
    IF NOT FOUND THEN RAISE EXCEPTION 'Routing revision unavailable'; END IF;
    RETURN r;
END $$;
CREATE FUNCTION spine.lock_fictional_inference_current(s uuid, stages text[]) RETURNS bigint
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE r bigint; v text; q uuid;
BEGIN
    IF stages IS NULL OR cardinality(stages) NOT BETWEEN 1 AND 8
       OR EXISTS(SELECT 1 FROM unnest(stages) a WHERE a IS NULL OR a NOT IN ('u1','u2','u3','u4','u5','u6','u7','u8'))
       OR cardinality(stages)<>(SELECT count(DISTINCT a) FROM unnest(stages) a) THEN
        RAISE EXCEPTION 'Finite inference stages required';
    END IF;
    r:=spine.lock_fictional_inference_routing(s);
    FOR v IN SELECT a FROM unnest(stages) a ORDER BY a LOOP
        PERFORM configuration_epoch FROM spine.inference_configuration_heads
            WHERE scope_id=s AND stage=v FOR SHARE NOWAIT;
    END LOOP;
    FOR q IN SELECT DISTINCT qualification_id FROM spine.inference_configuration_heads
        WHERE scope_id=s AND stage=ANY(stages) AND qualification_id IS NOT NULL ORDER BY qualification_id LOOP
        PERFORM authorization_epoch FROM spine.inference_qualification_heads
            WHERE scope_id=s AND qualification_id=q FOR SHARE NOWAIT;
    END LOOP;
    RETURN r;
END $$;

DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['inference_configurations','inference_qualifications',
        'inference_qualification_heads','inference_qualification_transitions',
        'inference_configuration_heads','inference_configuration_transitions'] LOOP
        EXECUTE format('CREATE TRIGGER inference_registry_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
            'FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_registry()',n);
        EXECUTE format('CREATE TRIGGER inference_registry_no_truncate BEFORE TRUNCATE ON spine.%I '
            'FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_registry_guard',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY inference_scope_tenant ON spine.%I USING '
            '(EXISTS(SELECT 1 FROM spine.inference_qualification_scopes s WHERE s.scope_id=%I.scope_id '
            'AND s.tenant_id=spine.current_tenant())) WITH CHECK '
            '(EXISTS(SELECT 1 FROM spine.inference_qualification_scopes s WHERE s.scope_id=%I.scope_id '
            'AND s.tenant_id=spine.current_tenant()))',n,n,n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
    END LOOP;
END $$;
ALTER TABLE spine.inference_qualification_scopes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.inference_qualification_scopes FORCE ROW LEVEL SECURITY;
CREATE POLICY inference_scope_owner ON spine.inference_qualification_scopes
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.inference_qualification_scopes,spine.inference_routing_revision,
    spine.inference_routing_changes FROM PUBLIC,spine_app;
REVOKE ALL ON FUNCTION spine.guard_inference_scope(),spine.assert_fictional_qualification_scope(uuid,boolean),
    spine.guard_inference_registry(),spine.require_inference_transition_head(),
    spine.advance_inference_routing_revision(),spine.guard_inference_routing_revision(),
    spine.lock_fictional_inference_routing(uuid),spine.lock_fictional_inference_current(uuid,text[])
    FROM PUBLIC,spine_app;
COMMIT;
