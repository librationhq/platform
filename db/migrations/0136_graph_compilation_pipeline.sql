-- 0136_graph_compilation_pipeline.sql (provisional after accepted hardener0135; no slot reserved).
-- Fictional typed-document compilation software. No ratifier, publication
-- permit, real credential or canonical graph release is seated here.
BEGIN;

CREATE ROLE spine_graph_publisher NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE SCHEMA graph_build;
GRANT USAGE ON SCHEMA spine, graph, graph_build TO spine_graph_publisher;
GRANT SELECT ON spine.tenants, spine.operators, spine.ontology_types,
    spine.derivation_rules, spine.taxonomy_leaves, spine.cards,
    spine.impact_snapshots, spine.send_policy TO spine_graph_publisher;
GRANT UPDATE (card_id) ON spine.cards TO spine_graph_publisher;
GRANT SELECT, INSERT ON spine.releases, spine.graph_releases,
    spine.graph_nodes, spine.graph_edges TO spine_graph_publisher;
GRANT SELECT ON graph.releases TO spine_graph_publisher;

CREATE TABLE spine.graph_sources (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    source_id uuid NOT NULL DEFAULT gen_random_uuid(),
    document_key text NOT NULL,
    revision text NOT NULL,
    document_kind text NOT NULL,
    body jsonb NOT NULL,
    digest text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, source_id)
);
CREATE TABLE spine.graph_candidates (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    candidate_id uuid NOT NULL DEFAULT gen_random_uuid(),
    ontology_release text NOT NULL REFERENCES spine.releases (release_id),
    base_release text NOT NULL,
    predecessor uuid,
    run_id uuid NOT NULL,
    compiled jsonb NOT NULL,
    digest text NOT NULL,
    run_ms integer NOT NULL CHECK (run_ms >= 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, candidate_id),
    FOREIGN KEY (tenant_id, base_release) REFERENCES spine.graph_releases (tenant_id, release_id),
    FOREIGN KEY (tenant_id, predecessor) REFERENCES spine.graph_candidates (tenant_id, candidate_id)
);
CREATE TABLE spine.graph_authorities (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    authority_id uuid NOT NULL DEFAULT gen_random_uuid(),
    operator_id uuid NOT NULL,
    principal text NOT NULL,
    purpose text NOT NULL DEFAULT 'section_review' CHECK (purpose IN ('section_review','owned_task')),
    side text,
    CHECK ((purpose='section_review' AND side IS NOT NULL AND side IN ('campus','libration')) OR (purpose='owned_task' AND side IS NULL AND sections='[]'::jsonb)),
    sections jsonb NOT NULL CHECK (jsonb_typeof(sections) = 'array'),
    authority_ref text NOT NULL CHECK (length(btrim(authority_ref)) > 0),
    valid_until timestamptz NOT NULL CHECK (isfinite(valid_until)),
    PRIMARY KEY (tenant_id, authority_id),
    FOREIGN KEY (tenant_id, operator_id) REFERENCES spine.operators (tenant_id, operator_id)
);
CREATE TABLE spine.graph_authority_revocations (
    tenant_id uuid NOT NULL,
    authority_id uuid NOT NULL,
    reason text NOT NULL CHECK (length(btrim(reason)) > 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, authority_id),
    FOREIGN KEY (tenant_id, authority_id) REFERENCES spine.graph_authorities (tenant_id, authority_id)
);
CREATE TABLE spine.graph_ratifications (
    tenant_id uuid NOT NULL,
    candidate_id uuid NOT NULL,
    section_id text NOT NULL,
    section_digest text NOT NULL,
    candidate_digest text NOT NULL,
    authority_id uuid NOT NULL,
    reason text NOT NULL CHECK (length(btrim(reason)) BETWEEN 1 AND 2000),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, candidate_id, section_id, authority_id),
    FOREIGN KEY (tenant_id, candidate_id) REFERENCES spine.graph_candidates (tenant_id, candidate_id),
    FOREIGN KEY (tenant_id, authority_id) REFERENCES spine.graph_authorities (tenant_id, authority_id)
);
CREATE TABLE spine.graph_publication_permits (
    tenant_id uuid NOT NULL,
    permit_id uuid NOT NULL DEFAULT gen_random_uuid(),
    candidate_id uuid NOT NULL,
    candidate_digest text NOT NULL,
    authority_ref text NOT NULL CHECK (length(btrim(authority_ref)) > 0),
    control_digest text NOT NULL CHECK (control_digest ~ '^[a-f0-9]{64}$'),
    valid_until timestamptz NOT NULL CHECK (isfinite(valid_until)),
    PRIMARY KEY (tenant_id, permit_id),
    FOREIGN KEY (tenant_id, candidate_id) REFERENCES spine.graph_candidates (tenant_id, candidate_id)
);
CREATE TABLE spine.graph_publications (
    tenant_id uuid NOT NULL,
    candidate_id uuid NOT NULL,
    release_id text NOT NULL,
    ordinal bigint NOT NULL CHECK (ordinal > 0),
    permit_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, candidate_id),
    UNIQUE (tenant_id, ordinal),
    UNIQUE (tenant_id, release_id),
    UNIQUE (tenant_id, permit_id),
    FOREIGN KEY (tenant_id, candidate_id) REFERENCES spine.graph_candidates (tenant_id, candidate_id),
    FOREIGN KEY (tenant_id, release_id) REFERENCES spine.graph_releases (tenant_id, release_id),
    FOREIGN KEY (tenant_id, permit_id) REFERENCES spine.graph_publication_permits (tenant_id, permit_id)
);
CREATE TABLE spine.graph_ratification_heads (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants (tenant_id),
    ordinal bigint NOT NULL DEFAULT 0 CHECK (ordinal >= 0)
);
CREATE TABLE spine.graph_coverage_policies (
    tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    policy_id uuid NOT NULL DEFAULT gen_random_uuid(),
    version integer NOT NULL DEFAULT 1 CHECK (version>0),
    owner_operator uuid NOT NULL,
    next_operator uuid NOT NULL,
    repair_existing boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, policy_id),
    UNIQUE (tenant_id, version),
    CHECK (owner_operator <> next_operator),
    FOREIGN KEY (tenant_id, owner_operator) REFERENCES spine.operators (tenant_id, operator_id),
    FOREIGN KEY (tenant_id, next_operator) REFERENCES spine.operators (tenant_id, operator_id)
);
-- A receipt is issued by an actual restricted task connection, never by a
-- caller's claimed principal. It records readiness for one attempted release.
CREATE TABLE spine.graph_task_preflights (
 tenant_id uuid NOT NULL REFERENCES spine.tenants (tenant_id),
 receipt_id uuid NOT NULL DEFAULT gen_random_uuid(),
 policy_id uuid NOT NULL,
 candidate_id uuid NOT NULL,
 candidate_digest text NOT NULL CHECK (candidate_digest ~ '^[a-f0-9]{64}$'),
 permit_id uuid NOT NULL,
 authority_id uuid NOT NULL,
 principal text NOT NULL,
 principal_oid oid NOT NULL,
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 valid_until timestamptz NOT NULL CHECK (isfinite(valid_until)),
 PRIMARY KEY (tenant_id,receipt_id),
 FOREIGN KEY (tenant_id,policy_id) REFERENCES spine.graph_coverage_policies (tenant_id,policy_id),
 FOREIGN KEY (tenant_id,candidate_id) REFERENCES spine.graph_candidates (tenant_id,candidate_id),
 FOREIGN KEY (tenant_id,permit_id) REFERENCES spine.graph_publication_permits (tenant_id,permit_id),
 FOREIGN KEY (tenant_id,authority_id) REFERENCES spine.graph_authorities (tenant_id,authority_id)
);
CREATE TABLE spine.graph_coverage_tasks (
    tenant_id uuid NOT NULL,
    task_id uuid NOT NULL DEFAULT gen_random_uuid(),
    card_id uuid NOT NULL,
    kind text NOT NULL DEFAULT 'proposed_new_coverage' CHECK (kind IN ('proposed_new_coverage','expired_source')),
    episode_at timestamptz NOT NULL CHECK (isfinite(episode_at)),
    supersedes_task_id uuid,
    old_release text NOT NULL,
    new_release text NOT NULL,
    owner_operator uuid NOT NULL,
    next_operator uuid NOT NULL,
    deadline timestamptz NOT NULL,
    policy_id uuid NOT NULL,
    changes jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (tenant_id, task_id),
    UNIQUE (tenant_id, card_id, new_release, kind, episode_at, policy_id),
    UNIQUE (tenant_id, supersedes_task_id),
    FOREIGN KEY (tenant_id, supersedes_task_id) REFERENCES spine.graph_coverage_tasks (tenant_id, task_id),
    FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards (tenant_id, card_id),
    FOREIGN KEY (tenant_id, old_release) REFERENCES spine.graph_releases (tenant_id, release_id),
    FOREIGN KEY (tenant_id, new_release) REFERENCES spine.graph_releases (tenant_id, release_id),
    FOREIGN KEY (tenant_id, owner_operator) REFERENCES spine.operators (tenant_id, operator_id),
    FOREIGN KEY (tenant_id, next_operator) REFERENCES spine.operators (tenant_id, operator_id),
    FOREIGN KEY (tenant_id, policy_id) REFERENCES spine.graph_coverage_policies (tenant_id, policy_id)
);
CREATE TABLE spine.graph_task_actions (
    tenant_id uuid NOT NULL,
    task_id uuid NOT NULL,
    successor_task_id uuid,
    action text NOT NULL CHECK (action IN ('reviewed','escalated','transferred')),
    operator_id uuid NOT NULL,
    reason text NOT NULL CHECK (length(btrim(reason)) BETWEEN 1 AND 2000),
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK ((action='transferred') = (successor_task_id IS NOT NULL)),
    PRIMARY KEY (tenant_id, task_id, action),
    FOREIGN KEY (tenant_id, successor_task_id) REFERENCES spine.graph_coverage_tasks (tenant_id, task_id),
    FOREIGN KEY (tenant_id, task_id) REFERENCES spine.graph_coverage_tasks (tenant_id, task_id),
    FOREIGN KEY (tenant_id, operator_id) REFERENCES spine.operators (tenant_id, operator_id)
);

-- Administrative assignment and permission inputs are append-only and never
-- issued by the application. An administrator is the explicit trust root.
CREATE FUNCTION graph_build.write_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog AS $$
BEGIN
    -- Revocation/permit/policy changes and publication share a tenant lock.
    -- An application-set GUC is neither an identity nor a lock exemption.
    PERFORM pg_advisory_xact_lock(hashtextextended(NEW.tenant_id::text,9006));
    IF (SELECT rolsuper FROM pg_roles WHERE rolname = current_user) THEN
        RETURN NEW;
    END IF;
    IF current_user <> 'spine_graph_publisher'
       OR TG_TABLE_NAME IN ('graph_authorities','graph_authority_revocations',
                            'graph_publication_permits','graph_coverage_policies','derivation_rules') THEN
        RAISE EXCEPTION 'graph_write_not_authorized' USING ERRCODE='42501';
    END IF;
    RETURN NEW;
END $$;
-- Column UPDATE is needed by locking SELECT, never by graph card mutation.
CREATE FUNCTION graph_build.publisher_card_update_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $$
BEGIN
 IF current_user='spine_graph_publisher' THEN
  RAISE EXCEPTION 'graph_publisher_card_update_forbidden' USING ERRCODE='42501';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER graph_publisher_card_update BEFORE UPDATE ON spine.cards
FOR EACH ROW EXECUTE FUNCTION graph_build.publisher_card_update_guard();
ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER graph_publisher_card_update;

CREATE FUNCTION graph_build.live_insert_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog AS $$
BEGIN
    IF TG_TABLE_NAME = 'releases' THEN
        IF NEW.kind <> 'graph' THEN RETURN NEW; END IF;
    END IF;
    IF current_user <> 'spine_graph_publisher'
       AND NOT (SELECT rolsuper FROM pg_roles WHERE rolname=current_user) THEN
        RAISE EXCEPTION 'graph_publication_requires_publisher' USING ERRCODE='42501';
    END IF;
    RETURN NEW;
END $$;
-- Operator activation participates in the same serialization boundary.
-- This changes no operator permission or allowed transition. A concurrent
-- deactivation commits either before the post-lock actor check or after the
-- publication; it cannot slip between the check and the release act.
CREATE FUNCTION graph_build.operator_graph_lock() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(NEW.tenant_id::text,9006));
 RETURN NEW;
END $$;
CREATE TRIGGER graph_operator_state_lock BEFORE UPDATE OF active ON spine.operators
FOR EACH ROW EXECUTE FUNCTION graph_build.operator_graph_lock();
ALTER TABLE spine.operators ENABLE ALWAYS TRIGGER graph_operator_state_lock;

CREATE TRIGGER graph_derivation_authority BEFORE INSERT ON spine.derivation_rules
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.derivation_rules ENABLE ALWAYS TRIGGER graph_derivation_authority;
CREATE TRIGGER graph_release_authority BEFORE INSERT ON spine.releases
FOR EACH ROW EXECUTE FUNCTION graph_build.live_insert_guard();
ALTER TABLE spine.releases ENABLE ALWAYS TRIGGER graph_release_authority;
CREATE TRIGGER graph_content_authority BEFORE INSERT ON spine.graph_releases
FOR EACH ROW EXECUTE FUNCTION graph_build.live_insert_guard();
ALTER TABLE spine.graph_releases ENABLE ALWAYS TRIGGER graph_content_authority;
CREATE TRIGGER graph_node_authority BEFORE INSERT ON spine.graph_nodes
FOR EACH ROW EXECUTE FUNCTION graph_build.live_insert_guard();
ALTER TABLE spine.graph_nodes ENABLE ALWAYS TRIGGER graph_node_authority;
CREATE TRIGGER graph_edge_authority BEFORE INSERT ON spine.graph_edges
FOR EACH ROW EXECUTE FUNCTION graph_build.live_insert_guard();
ALTER TABLE spine.graph_edges ENABLE ALWAYS TRIGGER graph_edge_authority;

-- All table names are explicit. RLS and authority remain different controls.
ALTER TABLE spine.graph_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_sources FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_sources USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_sources
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_sources ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_sources
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_sources ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_candidates ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_candidates FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_candidates USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_candidates
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_candidates ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_candidates
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_candidates ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_authorities ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_authorities FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_authorities USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_authorities
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_authorities ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_authorities
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_authorities ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_authority_revocations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_authority_revocations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_authority_revocations USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_authority_revocations
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_authority_revocations ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_authority_revocations
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_authority_revocations ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_ratifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_ratifications FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_ratifications USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_ratifications
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_ratifications ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_ratifications
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_ratifications ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_publication_permits ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_publication_permits FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_publication_permits USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_publication_permits
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_publication_permits ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_publication_permits
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_publication_permits ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_publications ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_publications FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_publications USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_publications
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_publications ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_publications
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_publications ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_ratification_heads ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_ratification_heads FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_ratification_heads USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_ratification_heads
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_ratification_heads ENABLE ALWAYS TRIGGER graph_authority;
ALTER TABLE spine.graph_coverage_policies ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_coverage_policies FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_coverage_policies USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_coverage_policies
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_coverage_policies ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_coverage_policies
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_coverage_policies ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_coverage_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_coverage_tasks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_coverage_tasks USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_coverage_tasks
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_coverage_tasks ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_coverage_tasks
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_coverage_tasks ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_task_actions ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_task_actions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_task_actions USING (tenant_id = spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_task_actions
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_task_actions ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_task_actions
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_task_actions ENABLE ALWAYS TRIGGER graph_immutable;
ALTER TABLE spine.graph_task_preflights ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.graph_task_preflights FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.graph_task_preflights USING (tenant_id=spine.current_tenant());
CREATE TRIGGER graph_authority BEFORE INSERT OR UPDATE OR DELETE ON spine.graph_task_preflights
FOR EACH ROW EXECUTE FUNCTION graph_build.write_guard();
ALTER TABLE spine.graph_task_preflights ENABLE ALWAYS TRIGGER graph_authority;
CREATE TRIGGER graph_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.graph_task_preflights
FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.graph_task_preflights ENABLE ALWAYS TRIGGER graph_immutable;
GRANT SELECT, INSERT ON spine.graph_task_preflights TO spine_graph_publisher;
GRANT SELECT, INSERT ON spine.graph_sources, spine.graph_candidates,
    spine.graph_ratifications, spine.graph_publications,
    spine.graph_coverage_tasks, spine.graph_task_actions TO spine_graph_publisher;
GRANT UPDATE (task_id) ON spine.graph_coverage_tasks TO spine_graph_publisher;
GRANT SELECT, INSERT, UPDATE ON spine.graph_ratification_heads TO spine_graph_publisher;
GRANT SELECT ON spine.graph_authorities, spine.graph_authority_revocations,
    spine.graph_publication_permits, spine.graph_coverage_policies TO spine_graph_publisher;
GRANT SELECT ON spine.graph_publications TO spine_graph_owner;

CREATE OR REPLACE VIEW graph.releases AS
SELECT gr.tenant_id, gr.release_id, gr.ontology_release, gr.compiled_from,
       r.ratified_at, p.ordinal AS ratification_ordinal
FROM spine.graph_releases gr
JOIN spine.releases r ON r.release_id=gr.release_id
LEFT JOIN spine.graph_publications p ON p.tenant_id=gr.tenant_id AND p.release_id=gr.release_id
WHERE gr.tenant_id=spine.current_tenant();
ALTER VIEW graph.releases OWNER TO spine_graph_owner;
ALTER VIEW graph.releases SET (security_invoker=false);
ALTER VIEW graph.releases SET (security_barrier=true);

CREATE FUNCTION graph_build.hash(value jsonb) RETURNS text
LANGUAGE sql IMMUTABLE SET search_path=pg_catalog AS $$
 SELECT encode(sha256(convert_to(value::text,'UTF8')),'hex')
$$;
CREATE FUNCTION graph_build.keys(value jsonb, allowed text[], required text[]) RETURNS void
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF value IS NULL OR jsonb_typeof(value) <> 'object' OR EXISTS
   (SELECT 1 FROM jsonb_object_keys(value) k WHERE NOT k=ANY(allowed))
   OR NOT value ?& required THEN
   RAISE EXCEPTION 'unsupported_document_fields';
 END IF;
END $$;
CREATE FUNCTION graph_build.actor(t uuid, op uuid) RETURNS uuid
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE a uuid;
BEGIN
 IF t IS DISTINCT FROM spine.current_tenant() OR EXISTS
   (SELECT 1 FROM pg_roles WHERE rolname=session_user AND
    (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb OR rolreplication))
   OR EXISTS (SELECT 1 FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname=session_user))
   OR EXISTS (SELECT 1 FROM pg_database WHERE datname=current_database() AND datdba=(SELECT oid FROM pg_roles WHERE rolname=session_user)) THEN
   RAISE EXCEPTION 'restricted_graph_principal_required' USING ERRCODE='42501';
 END IF;
 a=(SELECT g.authority_id FROM spine.graph_authorities g
 JOIN spine.operators o ON o.tenant_id=g.tenant_id AND o.operator_id=g.operator_id
 WHERE g.tenant_id=t AND g.operator_id=op AND g.principal=session_user AND g.purpose='section_review'
   AND g.valid_until>clock_timestamp() AND o.active
   AND NOT EXISTS (SELECT 1 FROM spine.graph_authority_revocations r
      WHERE r.tenant_id=t AND r.authority_id=g.authority_id)
 ORDER BY g.valid_until DESC LIMIT 1);
 IF a IS NULL THEN RAISE EXCEPTION 'graph_seat_not_authorized' USING ERRCODE='42501'; END IF;
 RETURN a;
END $$;
-- Readiness means this exact role can execute the whole bounded duty,
-- including Python's tenant-context read before entering a definer function.
-- This predicate grants nothing and accepts no caller safety flag.
CREATE FUNCTION graph_build.task_capable(principal oid) RETURNS boolean
LANGUAGE sql SET search_path=pg_catalog AS $$
 SELECT coalesce(has_schema_privilege(principal,'spine','USAGE')
 AND has_schema_privilege(principal,'graph_build','USAGE')
 AND has_function_privilege(principal,'spine.current_tenant()','EXECUTE')
 AND has_function_privilege(principal,'graph_build.task_preflight(uuid,uuid,uuid,uuid,text,uuid)','EXECUTE')
 AND has_function_privilege(principal,'graph_build.coverage_tasks(uuid,uuid)','EXECUTE')
 AND has_function_privilege(principal,'graph_build.task_context(uuid,uuid,uuid)','EXECUTE')
 AND has_function_privilege(principal,'graph_build.disposition(uuid,uuid,uuid,text)','EXECUTE'),false)
$$;
CREATE FUNCTION graph_build.task_actor(t uuid, op uuid) RETURNS uuid
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE a uuid;
BEGIN
 IF t IS DISTINCT FROM spine.current_tenant() OR EXISTS
   (SELECT 1 FROM pg_roles WHERE rolname=session_user AND
    (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb OR rolreplication))
   OR EXISTS (SELECT 1 FROM pg_auth_members WHERE member=(SELECT oid FROM pg_roles WHERE rolname=session_user))
   OR EXISTS (SELECT 1 FROM pg_database WHERE datname=current_database() AND datdba=(SELECT oid FROM pg_roles WHERE rolname=session_user)) THEN
   RAISE EXCEPTION 'restricted_graph_principal_required' USING ERRCODE='42501';
 END IF;
 IF NOT graph_build.task_capable((SELECT oid FROM pg_roles WHERE rolname=session_user)) THEN RAISE EXCEPTION 'graph_task_capability_unavailable' USING ERRCODE='42501'; END IF;
 a=(SELECT g.authority_id FROM spine.graph_authorities g
 JOIN spine.operators o ON o.tenant_id=g.tenant_id AND o.operator_id=g.operator_id
 WHERE g.tenant_id=t AND g.operator_id=op AND g.principal=session_user AND g.purpose='owned_task'
   AND g.valid_until>clock_timestamp() AND o.active
   AND NOT EXISTS (SELECT 1 FROM spine.graph_authority_revocations r
      WHERE r.tenant_id=t AND r.authority_id=g.authority_id)
 ORDER BY g.valid_until DESC LIMIT 1);
 IF a IS NULL THEN RAISE EXCEPTION 'graph_task_seat_not_authorized' USING ERRCODE='42501'; END IF;
 RETURN a;
END $$;
-- This checks a usable registered task identity, not future network liveness.
CREATE FUNCTION graph_build.task_ready(t uuid, op uuid) RETURNS boolean
LANGUAGE sql SET search_path=pg_catalog AS $$
 SELECT EXISTS (SELECT 1 FROM spine.graph_authorities g JOIN spine.operators o USING(tenant_id,operator_id)
 JOIN pg_roles r ON r.rolname=g.principal
 WHERE g.tenant_id=t AND g.operator_id=op AND g.purpose='owned_task' AND o.active
 AND graph_build.task_capable(r.oid) AND g.valid_until>clock_timestamp() AND NOT (r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication)
 AND NOT EXISTS(SELECT 1 FROM pg_auth_members WHERE member=r.oid)
 AND NOT EXISTS(SELECT 1 FROM pg_database WHERE datname=current_database() AND datdba=r.oid)
 AND NOT EXISTS(SELECT 1 FROM spine.graph_authority_revocations v WHERE v.tenant_id=t AND v.authority_id=g.authority_id))
$$;
CREATE FUNCTION graph_build.coverage_readiness(t uuid, op uuid, cid uuid, candidate_hash text, permit uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE p spine.graph_coverage_policies; c spine.graph_candidates; existing spine.graph_publications;
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 c=(SELECT x FROM spine.graph_candidates x WHERE tenant_id=t AND candidate_id=cid);
 IF c.candidate_id IS NULL OR c.digest IS DISTINCT FROM candidate_hash THEN RAISE EXCEPTION 'candidate_digest_mismatch'; END IF;
 existing=(SELECT x FROM spine.graph_publications x WHERE tenant_id=t AND candidate_id=cid);
 IF existing.candidate_id IS NOT NULL THEN
  IF existing.permit_id<>permit THEN RAISE EXCEPTION 'publication_permit_mismatch'; END IF;
  RETURN jsonb_build_object('publication',jsonb_build_object('release_id',existing.release_id,'ordinal',existing.ordinal));
 END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.graph_publication_permits WHERE tenant_id=t AND permit_id=permit AND candidate_id=cid AND candidate_digest=candidate_hash AND valid_until>clock_timestamp()) THEN RAISE EXCEPTION 'publication_authority_required'; END IF;
 p=(SELECT x FROM spine.graph_coverage_policies x WHERE tenant_id=t ORDER BY version DESC LIMIT 1);
 IF p.policy_id IS NULL OR NOT graph_build.task_ready(t,p.owner_operator) OR NOT graph_build.task_ready(t,p.next_operator) THEN RAISE EXCEPTION 'coverage_owner_chain_unavailable'; END IF;
 RETURN jsonb_build_object('policy_id',p.policy_id,'version',p.version,'owner_operator',p.owner_operator,'next_operator',p.next_operator);
END $$;
CREATE FUNCTION graph_build.task_preflight(t uuid, op uuid, policy uuid, cid uuid, candidate_hash text, permit uuid) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE authority uuid; p spine.graph_coverage_policies; result uuid=gen_random_uuid();
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 authority=graph_build.task_actor(t,op);
 p=(SELECT x FROM spine.graph_coverage_policies x WHERE tenant_id=t ORDER BY version DESC LIMIT 1);
 IF p.policy_id IS DISTINCT FROM policy OR op NOT IN(p.owner_operator,p.next_operator) THEN RAISE EXCEPTION 'coverage_policy_changed'; END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.graph_candidates WHERE tenant_id=t AND candidate_id=cid AND digest=candidate_hash)
 OR NOT EXISTS(SELECT 1 FROM spine.graph_publication_permits WHERE tenant_id=t AND permit_id=permit AND candidate_id=cid AND candidate_digest=candidate_hash AND valid_until>clock_timestamp()) THEN RAISE EXCEPTION 'publication_authority_required'; END IF;
 INSERT INTO spine.graph_task_preflights(tenant_id,receipt_id,policy_id,candidate_id,candidate_digest,permit_id,authority_id,principal,principal_oid,valid_until)
 SELECT t,result,policy,cid,candidate_hash,permit,authority,session_user,(SELECT oid FROM pg_roles WHERE rolname=session_user),least(valid_until,clock_timestamp()+interval '60 seconds') FROM spine.graph_authorities WHERE tenant_id=t AND authority_id=authority AND graph_build.task_capable((SELECT oid FROM pg_roles WHERE rolname=session_user));
 IF NOT FOUND THEN RAISE EXCEPTION 'graph_task_capability_unavailable' USING ERRCODE='42501'; END IF;
 RETURN result;
END $$;
CREATE FUNCTION graph_build.preflight_valid(t uuid, receipt uuid, policy uuid, cid uuid, candidate_hash text, permit uuid, op uuid) RETURNS boolean
LANGUAGE sql SET search_path=pg_catalog AS $$
 SELECT EXISTS(SELECT 1 FROM spine.graph_task_preflights p
 JOIN spine.graph_authorities g ON g.tenant_id=p.tenant_id AND g.authority_id=p.authority_id
 JOIN spine.operators o ON o.tenant_id=g.tenant_id AND o.operator_id=g.operator_id
 JOIN pg_roles r ON r.oid=p.principal_oid AND r.rolname=p.principal AND r.rolname=g.principal
 WHERE p.tenant_id=t AND p.receipt_id=receipt AND p.policy_id=policy AND p.candidate_id=cid AND p.candidate_digest=candidate_hash AND p.permit_id=permit
 AND graph_build.task_capable(r.oid) AND g.operator_id=op AND g.purpose='owned_task' AND o.active AND p.valid_until>clock_timestamp() AND g.valid_until>clock_timestamp()
 AND NOT (r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb OR r.rolreplication)
 AND NOT EXISTS(SELECT 1 FROM pg_auth_members WHERE member=r.oid)
 AND NOT EXISTS(SELECT 1 FROM pg_database WHERE datname=current_database() AND datdba=r.oid)
 AND NOT EXISTS(SELECT 1 FROM spine.graph_authority_revocations v WHERE v.tenant_id=t AND v.authority_id=g.authority_id))
$$;

CREATE FUNCTION graph_build.current_release(t uuid) RETURNS text
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE p graph.releases; n integer; result text; legacy jsonb;
BEGIN
 p=(SELECT r FROM graph.releases r WHERE tenant_id=t AND ratification_ordinal IS NOT NULL ORDER BY ratification_ordinal DESC LIMIT 1);
 IF p.release_id IS NOT NULL THEN
   legacy=(SELECT coalesce(jsonb_agg(jsonb_build_array(release_id,ratified_at) ORDER BY release_id),'[]')
   FROM graph.releases WHERE tenant_id=t AND ratification_ordinal IS NULL);
   IF legacy IS DISTINCT FROM p.compiled_from->'legacy_catalog' THEN RAISE EXCEPTION 'unresolved_graph_registration'; END IF;
   RETURN p.release_id;
 END IF;
 n=(SELECT count(*) FROM graph.releases WHERE tenant_id=t AND ratified_at=(SELECT max(ratified_at) FROM graph.releases WHERE tenant_id=t));
 result=(SELECT min(release_id) FROM graph.releases WHERE tenant_id=t AND ratified_at=(SELECT max(ratified_at) FROM graph.releases WHERE tenant_id=t));
 IF n<>1 THEN RAISE EXCEPTION 'unresolved_legacy_ratification_order'; END IF;
 RETURN result;
END $$;

-- Extract claims from document-domain records. No node/edge payload enters.
CREATE FUNCTION graph_build.extract(d jsonb, source uuid, source_hash text, run uuid) RETURNS jsonb
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE s jsonb; r jsonb; section text; kind text; prov jsonb; n jsonb='[]'; e jsonb='[]'; sections jsonb='[]'; id text; typ text; attrs jsonb; refs text[]; edge text; dest text; k text; v jsonb; urgency text;
BEGIN
 PERFORM graph_build.keys(d,ARRAY['key','revision','kind','valid_until','sections'],ARRAY['key','revision','kind','valid_until','sections']);
 kind=d->>'kind';
 IF jsonb_typeof(d->'key')<>'string' OR jsonb_typeof(d->'revision')<>'string' OR jsonb_typeof(d->'kind')<>'string' OR jsonb_typeof(d->'valid_until')<>'string' OR NOT isfinite((d->>'valid_until')::timestamptz) OR (d->>'valid_until')::timestamptz<=clock_timestamp() THEN RAISE EXCEPTION 'invalid_document_identity_or_expiry'; END IF;
 IF kind NOT IN ('org_chart','sla','space_asset_inventory','shop_assignments','ada_transition_plan')
   OR jsonb_typeof(d->'sections')<>'array' OR jsonb_array_length(d->'sections') NOT BETWEEN 1 AND 30
   OR length(d->>'key') NOT BETWEEN 1 AND 100 OR length(d->>'revision') NOT BETWEEN 1 AND 100 THEN
   RAISE EXCEPTION 'unsupported_document_format';
 END IF;
 FOR s IN SELECT value FROM jsonb_array_elements(d->'sections') LOOP
   PERFORM graph_build.keys(s,ARRAY['name','page','rows'],ARRAY['name','page','rows']);
   IF jsonb_typeof(s->'page')<>'number' OR (s->>'page')::numeric<>trunc((s->>'page')::numeric)
      OR (s->>'page')::integer NOT BETWEEN 1 AND 10000 OR jsonb_typeof(s->'rows')<>'array'
      OR jsonb_array_length(s->'rows') NOT BETWEEN 1 AND 500 THEN RAISE EXCEPTION 'invalid_document_section'; END IF;
   section=(d->>'key')||':'||(s->>'name')||':'||(s->>'page');
   IF EXISTS (SELECT 1 FROM jsonb_array_elements(sections) x WHERE x->>'id'=section) THEN RAISE EXCEPTION 'duplicate_document_section'; END IF;
   IF NOT ((kind='org_chart' AND s->>'name' IN ('units','desks')) OR
     (kind='sla' AND s->>'name' IN ('service_levels','duty_schedule')) OR
     (kind='space_asset_inventory' AND s->>'name' IN ('buildings','spaces','assets')) OR
     (kind='shop_assignments' AND s->>'name'='responsibilities') OR
     (kind='ada_transition_plan' AND s->>'name'='accessible_routes')) THEN RAISE EXCEPTION 'unsupported_document_section'; END IF;
   sections=sections||jsonb_build_array(jsonb_build_object('id',section,'digest',graph_build.hash(s),'source_id',source,'page',s->'page'));
   prov=jsonb_build_object('source_id',source,'source_document',d->>'key','source_digest',source_hash,'page',s->'page','run_id',run,'section',section);
   FOR r IN SELECT value FROM jsonb_array_elements(s->'rows') LOOP
     FOR k,v IN SELECT * FROM jsonb_each(r) LOOP
      IF k IN ('id','name','unit_id','building_id','space_id','desk_id','policy_id','window','asset_id','issue_class','backup_desk_id','escalation_desk_id','from_space','to_space')
         AND (jsonb_typeof(v)<>'string' OR length(v#>>'{}') NOT BETWEEN 1 AND 200) THEN
       RAISE EXCEPTION 'typed_document_string_required';
      END IF;
     END LOOP;
     attrs='{}'; refs=ARRAY[]::text[]; typ=NULL; id=NULL;
     CASE s->>'name'
      WHEN 'units' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name'],ARRAY['id','name']); typ='org_unit';
      WHEN 'desks' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name','unit_id'],ARRAY['id','name','unit_id']); typ='duty_seat'; refs=ARRAY['part_of',r->>'unit_id'];
      WHEN 'buildings' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name'],ARRAY['id','name']); typ='building';
      WHEN 'spaces' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name','building_id'],ARRAY['id','name','building_id']); typ='space'; refs=ARRAY['part_of',r->>'building_id'];
      WHEN 'assets' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name','space_id'],ARRAY['id','name','space_id']); typ='asset'; refs=ARRAY['located_in',r->>'space_id'];
      WHEN 'service_levels' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name','ack_minutes','sla_minutes'],ARRAY['id','name','ack_minutes','sla_minutes']); typ='escalation_policy';
       FOREACH k IN ARRAY ARRAY['ack_minutes','sla_minutes'] LOOP
        PERFORM graph_build.keys(r->k,ARRAY['emergency','urgent','normal'],ARRAY['emergency','urgent','normal']);
        FOR urgency,v IN SELECT * FROM jsonb_each(r->k) LOOP
         IF jsonb_typeof(v)<>'number' OR v::text::numeric<>trunc(v::text::numeric) OR v::text::numeric NOT BETWEEN 1 AND 10080 THEN RAISE EXCEPTION 'invalid_bounded_response_clock'; END IF;
        END LOOP;
       END LOOP;
       FOR urgency IN SELECT unnest(ARRAY['emergency','urgent','normal']) LOOP
        IF (r->'sla_minutes'->>urgency)::integer < (r->'ack_minutes'->>urgency)::integer THEN RAISE EXCEPTION 'sla_precedes_ack'; END IF;
       END LOOP;
       attrs=jsonb_build_object('ack_minutes',r->'ack_minutes','sla_minutes',r->'sla_minutes');
      WHEN 'duty_schedule' THEN
       PERFORM graph_build.keys(r,ARRAY['desk_id','policy_id','window'],ARRAY['desk_id','policy_id','window']);
       IF r->>'window' NOT IN ('business_hours','after_hours') THEN RAISE EXCEPTION 'unsupported_calendar_window'; END IF;
       id='calendar-'||(r->>'window');typ='calendar_window';attrs=jsonb_build_object('window',r->>'window');
       e=e||jsonb_build_array(jsonb_build_object('type','scheduled_at','src',r->>'desk_id','dst',id,'attrs','{}'::jsonb,'provenance',prov),jsonb_build_object('type','governed_by','src',r->>'desk_id','dst',r->>'policy_id','attrs','{}'::jsonb,'provenance',prov));
      WHEN 'responsibilities' THEN
       PERFORM graph_build.keys(r,ARRAY['asset_id','desk_id','issue_class','backup_desk_id','escalation_desk_id'],ARRAY['asset_id','desk_id','issue_class','backup_desk_id','escalation_desk_id']);
       e=e||jsonb_build_array(jsonb_build_object('type','route_to','src',r->>'asset_id','dst',r->>'desk_id','attrs',jsonb_build_object('issue_class',r->>'issue_class'),'provenance',prov),jsonb_build_object('type','backup_to','src',r->>'desk_id','dst',r->>'backup_desk_id','attrs','{}'::jsonb,'provenance',prov),jsonb_build_object('type','escalates_to','src',r->>'desk_id','dst',r->>'escalation_desk_id','attrs','{}'::jsonb,'provenance',prov));
      WHEN 'accessible_routes' THEN
       PERFORM graph_build.keys(r,ARRAY['id','name','from_space','to_space'],ARRAY['id','name','from_space','to_space']);typ='route';
       refs=ARRAY['connects_to',r->>'from_space','connects_to',r->>'to_space'];
     END CASE;
     IF typ IS NOT NULL THEN
      id=coalesce(id,r->>'id');
      IF id IS NULL OR id !~ '^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,99}$' THEN RAISE EXCEPTION 'invalid_document_identifier'; END IF;
      IF NOT EXISTS (SELECT 1 FROM jsonb_array_elements(n) x WHERE x->>'id'=id) THEN
       IF typ<>'calendar_window' AND (jsonb_typeof(r->'name')<>'string' OR length(btrim(r->>'name')) NOT BETWEEN 1 AND 200) THEN RAISE EXCEPTION 'invalid_document_label'; END IF;
       n=n||jsonb_build_array(jsonb_build_object('id',id,'type',typ,'label',coalesce(r->>'name',r->>'window'),'attrs',attrs,'provenance',prov));
      ELSIF typ<>'calendar_window' THEN RAISE EXCEPTION 'duplicate_document_identifier'; END IF;
      IF cardinality(refs)>0 THEN
       FOR i IN 1..cardinality(refs) BY 2 LOOP
        e=e||jsonb_build_array(jsonb_build_object('type',refs[i],'src',id,'dst',refs[i+1],'attrs','{}'::jsonb,'provenance',prov));
       END LOOP;
      END IF;
     END IF;
   END LOOP;
 END LOOP;
 n=(SELECT coalesce(jsonb_agg(value||jsonb_build_object('class','asserted_fact','method','typed-document/v1','confidence',1,'expiry',d->>'valid_until')),'[]') FROM jsonb_array_elements(n));
 e=(SELECT coalesce(jsonb_agg(value||jsonb_build_object('class','asserted_fact','method','typed-document/v1','confidence',1,'expiry',d->>'valid_until')),'[]') FROM jsonb_array_elements(e));
 RETURN jsonb_build_object('nodes',n,'edges',e,'sections',sections);
END $$;

CREATE FUNCTION graph_build.diagnostics(t uuid, ontology text, g jsonb) RETURNS jsonb
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE errors jsonb='[]'; x jsonb; dst jsonb; src jsonb; policy jsonb; name text;
BEGIN
 IF jsonb_array_length(g->'nodes')=0 THEN errors=errors||'"empty_graph"'::jsonb; END IF;
 IF EXISTS (SELECT 1 FROM jsonb_array_elements(g->'nodes') AS node_item(value) GROUP BY node_item.value->>'id' HAVING count(*)>1) THEN errors=errors||'"duplicate_node"'::jsonb; END IF;
 FOR x IN SELECT value FROM jsonb_array_elements(g->'nodes') LOOP
  -- Storage naming laws remain authoritative while invalid candidates stay readable.
  IF (x->>'id') IS NULL OR NOT (
   (x->>'id') ~ '^[!-~]{1,64}$'
   AND position('@' in (x->>'id')) = 0
   AND (x->>'id') !~ '(\+\d{1,3}[ .-]?|1[ .-])?(\(\d{3}\)[ .]?|\d{3}[ .-])\d{3}[ .-]\d{4}'
   AND (x->>'id') !~ '[2-9]\d{9}'
   AND (x->>'id') !~ '\+\d{1,3}([ .-]\d{2,4}){2,4}'
   AND (x->>'id') !~ '555[ .-]?01\d{2}'
   AND (x->>'id') !~* '(tel|sms|mailto|callto):'
  ) THEN errors=errors||'"invalid_document_identifier"'::jsonb; END IF;
  IF NOT EXISTS (SELECT 1 FROM spine.ontology_types WHERE ontology_types.release_id=ontology AND ontology_types.kind='entity' AND ontology_types.name=x->>'type') THEN errors=errors||jsonb_build_array('unknown_node_type:'||(x->>'id')); END IF;
  IF x->>'class' IS DISTINCT FROM 'asserted_fact' OR x->>'type'='member_ref' THEN errors=errors||jsonb_build_array('unsupported_epistemic_or_person_class:'||(x->>'id')); END IF;
  IF NOT isfinite((x->>'expiry')::timestamptz) OR (x->>'expiry')::timestamptz<=clock_timestamp() THEN errors=errors||jsonb_build_array('expired_source:'||(x->>'id')); END IF;
  PERFORM graph_build.keys(x,ARRAY['id','type','label','attrs','provenance','class','method','confidence','expiry'],ARRAY['id','type','label','attrs','provenance','class','method','confidence','expiry']);
  IF x->>'method' IS DISTINCT FROM 'typed-document/v1' OR x->'confidence' IS DISTINCT FROM '1'::jsonb THEN errors=errors||'"invalid_extraction_metadata"'::jsonb; END IF;
  IF x->>'type'='escalation_policy' THEN
   PERFORM graph_build.keys(x->'attrs',ARRAY['ack_minutes','sla_minutes'],ARRAY['ack_minutes','sla_minutes']);
   FOR policy IN SELECT value FROM jsonb_each(x->'attrs') LOOP
    PERFORM graph_build.keys(policy,ARRAY['emergency','urgent','normal'],ARRAY['emergency','urgent','normal']);
    IF EXISTS (SELECT 1 FROM jsonb_each(policy) clock WHERE jsonb_typeof(clock.value)<>'number' OR (clock.value::text)::numeric NOT BETWEEN 1 AND 10080) THEN errors=errors||'"invalid_response_clock"'::jsonb; END IF;
   END LOOP;
  ELSIF x->>'type'='calendar_window' THEN
   PERFORM graph_build.keys(x->'attrs',ARRAY['window'],ARRAY['window']);
   IF x->'attrs'->>'window' NOT IN ('business_hours','after_hours') THEN errors=errors||'"unsupported_calendar_window"'::jsonb; END IF;
  END IF;
  IF x->>'type' NOT IN ('escalation_policy','calendar_window') AND x->'attrs'<>'{}'::jsonb THEN errors=errors||jsonb_build_array('unsupported_node_policy:'||(x->>'id')); END IF;
 END LOOP;
 FOR x IN SELECT value FROM jsonb_array_elements(g->'edges') LOOP
  PERFORM graph_build.keys(x,ARRAY['src','type','dst','attrs','provenance','class','method','confidence','expiry'],ARRAY['src','type','dst','attrs','provenance','class','method','confidence','expiry']);
  IF x->>'method' IS DISTINCT FROM 'typed-document/v1' OR x->'confidence' IS DISTINCT FROM '1'::jsonb THEN errors=errors||'"invalid_edge_metadata"'::jsonb; END IF;
  IF NOT isfinite((x->>'expiry')::timestamptz) OR (x->>'expiry')::timestamptz<=clock_timestamp() THEN errors=errors||'"expired_edge_source"'::jsonb; END IF;
  src=(SELECT value FROM jsonb_array_elements(g->'nodes') WHERE value->>'id'=x->>'src');
  dst=(SELECT value FROM jsonb_array_elements(g->'nodes') WHERE value->>'id'=x->>'dst');
  IF src IS NULL OR dst IS NULL THEN errors=errors||jsonb_build_array('missing_endpoint:'||(x->>'src')||':'||(x->>'dst')); END IF;
  IF NOT EXISTS (SELECT 1 FROM spine.ontology_types WHERE ontology_types.release_id=ontology AND ontology_types.kind='edge' AND ontology_types.name=x->>'type' AND meta->>'expands' IN ('fwd','rev','none','terminal','doubt_only','routing_never')) THEN errors=errors||jsonb_build_array('unknown_edge_or_expansion:'||(x->>'type')); END IF;
  IF x->>'class' IS DISTINCT FROM 'asserted_fact' THEN errors=errors||'"unsupported_edge_class"'::jsonb; END IF;
  -- Compiler-v1 document reference types, not a global ontology topology rule.
  IF NOT EXISTS (SELECT 1 FROM (VALUES
    ('part_of','duty_seat','org_unit'),('part_of','space','building'),
    ('located_in','asset','space'),('connects_to','route','space'),
    ('route_to','asset','duty_seat'),('backup_to','duty_seat','duty_seat'),
    ('escalates_to','duty_seat','duty_seat'),('governed_by','duty_seat','escalation_policy'),
    ('scheduled_at','duty_seat','calendar_window')) pair(edge_type,src_type,dst_type)
    WHERE pair.edge_type=x->>'type' AND pair.src_type=src->>'type' AND pair.dst_type=dst->>'type') THEN
   errors=errors||jsonb_build_array('invalid_document_relation_types:'||(x->>'type')||':'||(x->>'src')||':'||(x->>'dst'));
  END IF;
  IF x->>'type'='route_to' THEN
   PERFORM graph_build.keys(x->'attrs',ARRAY['issue_class'],ARRAY['issue_class']);
   IF src->>'type' NOT IN ('asset','entrance','route','space','building') OR dst->>'type'<>'duty_seat' THEN errors=errors||'"invalid_route_types"'::jsonb; END IF;
   IF NOT EXISTS (SELECT 1 FROM spine.taxonomy_leaves WHERE leaf=x->'attrs'->>'issue_class') THEN errors=errors||'"unknown_issue_class"'::jsonb; END IF;
  ELSIF x->>'type' IN ('backup_to','escalates_to') AND (src->>'type'<>'duty_seat' OR dst->>'type'<>'duty_seat') THEN errors=errors||'"invalid_duty_chain"'::jsonb;
  ELSIF x->>'type'='governed_by' AND (src->>'type'<>'duty_seat' OR dst->>'type'<>'escalation_policy') THEN errors=errors||'"invalid_governing_policy"'::jsonb;
  ELSIF x->>'type'='scheduled_at' AND (src->>'type'<>'duty_seat' OR dst->>'type'<>'calendar_window') THEN errors=errors||'"invalid_calendar_types"'::jsonb;
  END IF;
  IF x->>'type'<>'route_to' AND x->'attrs'<>'{}'::jsonb THEN errors=errors||'"unsupported_edge_policy"'::jsonb; END IF;
 END LOOP;
 -- A route cannot hide an unclocked owner or unanswerable next rung. No
 -- arbitrary graph field can change guidance, shield, appeal or approval.
 FOR x IN SELECT value FROM jsonb_array_elements(g->'nodes') WHERE value->>'type'='duty_seat' LOOP
  name=x->>'id';
  IF (SELECT count(*) FROM jsonb_array_elements(g->'edges') e WHERE e->>'src'=name AND e->>'type'='governed_by')<>1
    OR NOT EXISTS (SELECT 1 FROM jsonb_array_elements(g->'edges') e WHERE e->>'src'=name AND e->>'type'='scheduled_at') THEN
   errors=errors||jsonb_build_array('missing_or_ambiguous_desk_policy_calendar:'||name);
  END IF;
 END LOOP;
 RETURN errors;
END $$;

CREATE FUNCTION graph_build.prepare(t uuid, op uuid, documents jsonb, ontology text, previous uuid DEFAULT NULL) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE cid uuid=gen_random_uuid(); run uuid=gen_random_uuid(); sid uuid; d jsonb; digest text; extracted jsonb; g jsonb=jsonb_build_object('nodes','[]'::jsonb,'edges','[]'::jsonb,'sections','[]'::jsonb,'sources','[]'::jsonb); base text; start_at timestamptz=clock_timestamp(); errors jsonb; seen text[]='{}';
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 IF jsonb_typeof(documents)<>'array' OR jsonb_array_length(documents) NOT BETWEEN 1 AND 20 OR octet_length(documents::text)>1000000 THEN RAISE EXCEPTION 'document_bundle_out_of_bounds'; END IF;
 IF (SELECT coalesce(sum(jsonb_array_length(section->'rows')),0) FROM jsonb_array_elements(documents) document CROSS JOIN LATERAL jsonb_array_elements(document->'sections') section)>500 THEN RAISE EXCEPTION 'document_bundle_out_of_bounds'; END IF;
 -- Parser v1 supports the existing immutable reference ontology only. An
 -- ordinary runtime cannot mint a new ontology row and thereby promote a
 -- different set of expansion laws through this publisher.
 IF ontology<>'synthetic-campus-ontology/v0' OR NOT EXISTS (SELECT 1 FROM spine.releases WHERE release_id=ontology AND kind='ontology') THEN RAISE EXCEPTION 'unknown_ontology'; END IF;
 base=graph_build.current_release(t);
 IF previous IS NOT NULL AND NOT EXISTS (SELECT 1 FROM spine.graph_candidates WHERE tenant_id=t AND candidate_id=previous) THEN RAISE EXCEPTION 'unknown_predecessor'; END IF;
 FOR d IN SELECT value FROM jsonb_array_elements(documents) LOOP
  IF d->>'key'=ANY(seen) THEN RAISE EXCEPTION 'duplicate_document_key'; END IF;
  seen=array_append(seen,d->>'key');sid=gen_random_uuid();digest=graph_build.hash(d);
  extracted=graph_build.extract(d,sid,digest,run);
  INSERT INTO spine.graph_sources (tenant_id,source_id,document_key,revision,document_kind,body,digest)
  VALUES(t,sid,d->>'key',d->>'revision',d->>'kind',d,digest);
  g=jsonb_build_object('nodes',(g->'nodes')||(extracted->'nodes'),'edges',(g->'edges')||(extracted->'edges'),'sections',(g->'sections')||(extracted->'sections'),
     'sources',g->'sources'||jsonb_build_array(jsonb_build_object('source_id',sid,'key',d->>'key','revision',d->>'revision','kind',d->>'kind','digest',digest)));
 END LOOP;
 -- Identical calendar/backup facts may be extracted from several records.
 -- Their source statements remain in source bodies; a deterministic first
 -- claim supplies the graph row's locator. Conflicting node facts refuse.
 IF EXISTS (SELECT 1 FROM jsonb_array_elements(g->'nodes') x GROUP BY x->>'id' HAVING count(DISTINCT x - 'provenance')>1) OR EXISTS (SELECT 1 FROM jsonb_array_elements(g->'edges') x GROUP BY x->>'src',x->>'type',x->>'dst' HAVING count(DISTINCT x - 'provenance')>1) THEN RAISE EXCEPTION 'conflicting_document_claims'; END IF;
 g=(SELECT jsonb_set(g,'{nodes}',coalesce(jsonb_agg(x ORDER BY x->>'id'),'[]')) FROM
   (SELECT DISTINCT ON (value->>'id') value AS x FROM jsonb_array_elements(g->'nodes') ORDER BY value->>'id',value::text) q);
 g=(SELECT jsonb_set(g,'{edges}',coalesce(jsonb_agg(x ORDER BY x->>'src',x->>'type',x->>'dst'),'[]')) FROM
   (SELECT DISTINCT ON (value->>'src',value->>'type',value->>'dst') value AS x FROM jsonb_array_elements(g->'edges') ORDER BY value->>'src',value->>'type',value->>'dst',value::text) q);
 errors=graph_build.diagnostics(t,ontology,g);
 g=g||jsonb_build_object('diagnostics',errors,'ontology_release',ontology,'base_release',base,'predecessor',previous,'run_id',run);
 INSERT INTO spine.graph_candidates (tenant_id,candidate_id,ontology_release,base_release,predecessor,run_id,compiled,digest,run_ms)
 VALUES(t,cid,ontology,base,previous,run,g,graph_build.hash(g),greatest(0,ceil(extract(epoch FROM clock_timestamp()-start_at)*1000)::integer));
 RETURN cid;
END $$;

CREATE FUNCTION graph_build.diff(t uuid, baseline text, g jsonb) RETURNS jsonb
LANGUAGE sql SET search_path=pg_catalog AS $$
 WITH old_nodes AS (
   SELECT node_id AS key,jsonb_build_object('id',node_id,'type',node_type,'label',label,'attrs',attrs,'class',epistemic_class) AS body
   FROM spine.graph_nodes WHERE tenant_id=t AND release_id=baseline
 ), new_nodes AS (
   SELECT value->>'id' AS key,value-'provenance'-'method'-'confidence'-'expiry' AS body FROM jsonb_array_elements(g->'nodes')
 ), old_edges AS (
   SELECT jsonb_build_array(src_node,edge_type,dst_node)::text AS key,
     jsonb_build_object('src',src_node,'type',edge_type,'dst',dst_node,'attrs',attrs,'class',epistemic_class) AS body
   FROM spine.graph_edges WHERE tenant_id=t AND release_id=baseline
 ), new_edges AS (
   SELECT jsonb_build_array(value->>'src',value->>'type',value->>'dst')::text AS key,
     value-'provenance'-'method'-'confidence'-'expiry' AS body FROM jsonb_array_elements(g->'edges')
 )
 SELECT jsonb_build_object('coverage','unknown_until_reviewed',
   'evidence',jsonb_build_object('before',(SELECT coalesce(jsonb_agg(jsonb_build_object('key',key,'provenance',provenance,'expiry',expiry) ORDER BY key),'[]') FROM (SELECT node_id AS key,provenance,expiry FROM spine.graph_nodes WHERE tenant_id=t AND release_id=baseline UNION ALL SELECT jsonb_build_array(src_node,edge_type,dst_node)::text,provenance,expiry FROM spine.graph_edges WHERE tenant_id=t AND release_id=baseline) old_assertions),
   'after',(SELECT coalesce(jsonb_agg(jsonb_build_object('key',coalesce(value->>'id',jsonb_build_array(value->>'src',value->>'type',value->>'dst')::text),'provenance',value->'provenance','expiry',value->'expiry')),'[]') FROM (SELECT value FROM jsonb_array_elements(g->'nodes') UNION ALL SELECT value FROM jsonb_array_elements(g->'edges')) new_assertions)),
   'nodes',(SELECT coalesce(jsonb_agg(jsonb_build_object('id',coalesce(a.key,b.key),'before',a.body,'after',b.body) ORDER BY coalesce(a.key,b.key)),'[]') FROM old_nodes a FULL JOIN new_nodes b USING(key) WHERE a.body IS DISTINCT FROM b.body),
   'edges',(SELECT coalesce(jsonb_agg(jsonb_build_object('key',coalesce(a.key,b.key),'before',a.body,'after',b.body) ORDER BY coalesce(a.key,b.key)),'[]') FROM old_edges a FULL JOIN new_edges b USING(key) WHERE a.body IS DISTINCT FROM b.body))
$$;

CREATE FUNCTION graph_build.read_candidate(t uuid, op uuid, cid uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE c spine.graph_candidates; result jsonb; diff jsonb;
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 c=(SELECT x FROM spine.graph_candidates x WHERE tenant_id=t AND candidate_id=cid);
 IF c.candidate_id IS NULL THEN RAISE EXCEPTION 'candidate_not_found'; END IF;
 result=(SELECT coalesce(jsonb_agg(jsonb_build_object('source_id',source_id,'body',body,'digest',digest,'canonical_json',body::text) ORDER BY document_key),'[]')
 FROM spine.graph_sources WHERE tenant_id=t AND source_id IN (SELECT (value->>'source_id')::uuid FROM jsonb_array_elements(c.compiled->'sources')));
 diff=graph_build.diff(t,c.base_release,c.compiled);
 RETURN c.compiled||jsonb_build_object('diagnostics',graph_build.diagnostics(t,c.ontology_release,c.compiled),'candidate_id',cid,'digest',c.digest,'canonical_json',c.compiled::text,'run_id',c.run_id,'run_ms',c.run_ms,'base_release',c.base_release,'ontology_release',c.ontology_release,'predecessor',c.predecessor,'source_documents',result,'diff',diff,
  'ratifications',(SELECT coalesce(jsonb_agg(jsonb_build_object('section_id',r.section_id,'operator_id',a.operator_id,'side',a.side,'candidate_digest',r.candidate_digest,'section_digest',r.section_digest,'reason',r.reason,'authority_id',a.authority_id,'authority_ref',a.authority_ref,'principal',a.principal,'created_at',r.created_at,'scopes',a.sections,'valid_until',a.valid_until,'revoked',EXISTS(SELECT 1 FROM spine.graph_authority_revocations v WHERE v.tenant_id=t AND v.authority_id=a.authority_id),'operator_active',(SELECT active FROM spine.operators o WHERE o.tenant_id=t AND o.operator_id=a.operator_id),'eligible',r.candidate_digest=c.digest AND EXISTS(SELECT 1 FROM jsonb_array_elements(c.compiled->'sections') section WHERE section->>'id'=r.section_id AND section->>'digest'=r.section_digest) AND a.valid_until>clock_timestamp() AND (a.sections ? r.section_id OR a.sections ? '*') AND NOT EXISTS(SELECT 1 FROM spine.graph_authority_revocations v WHERE v.tenant_id=t AND v.authority_id=a.authority_id) AND EXISTS(SELECT 1 FROM spine.operators o WHERE o.tenant_id=t AND o.operator_id=a.operator_id AND o.active))),'[]') FROM spine.graph_ratifications r JOIN spine.graph_authorities a ON a.tenant_id=r.tenant_id AND a.authority_id=r.authority_id WHERE r.tenant_id=t AND r.candidate_id=cid),
  'publication',(SELECT to_jsonb(p)-'tenant_id' FROM spine.graph_publications p WHERE tenant_id=t AND candidate_id=cid));
END $$;

CREATE FUNCTION graph_build.ratify(t uuid, op uuid, cid uuid, section text, candidate_hash text, section_hash text, why text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE a uuid; c spine.graph_candidates;
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 a=(SELECT g.authority_id FROM spine.graph_authorities g
    WHERE g.tenant_id=t AND g.operator_id=op AND g.principal=session_user
    AND g.purpose='section_review' AND g.valid_until>clock_timestamp() AND (g.sections ? section OR g.sections ? '*')
    AND NOT EXISTS (SELECT 1 FROM spine.graph_authority_revocations v WHERE v.tenant_id=t AND v.authority_id=g.authority_id)
    ORDER BY g.valid_until DESC LIMIT 1);
 c=(SELECT x FROM spine.graph_candidates x WHERE tenant_id=t AND candidate_id=cid);
 IF a IS NULL OR c.candidate_id IS NULL OR c.digest IS DISTINCT FROM candidate_hash OR jsonb_array_length(graph_build.diagnostics(t,c.ontology_release,c.compiled))<>0
    OR NOT EXISTS (SELECT 1 FROM jsonb_array_elements(c.compiled->'sections') s WHERE s->>'id'=section AND s->>'digest'=section_hash)
    OR NOT EXISTS (SELECT 1 FROM spine.graph_authorities WHERE tenant_id=t AND authority_id=a AND (sections ? section OR sections ? '*')) THEN
  RAISE EXCEPTION 'section_ratification_not_authorized';
 END IF;
 IF length(btrim(why)) NOT BETWEEN 1 AND 2000 THEN RAISE EXCEPTION 'review_reason_required'; END IF;
 INSERT INTO spine.graph_ratifications (tenant_id,candidate_id,section_id,section_digest,candidate_digest,authority_id,reason)
 VALUES(t,cid,section,section_hash,candidate_hash,a,why) ON CONFLICT DO NOTHING;
END $$;

CREATE FUNCTION graph_build.publish(t uuid, op uuid, cid uuid, candidate_hash text, permit uuid, expected_policy uuid, owner_receipt uuid, next_receipt uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE c spine.graph_candidates; p spine.graph_publication_permits; existing spine.graph_publications; policy spine.graph_coverage_policies; section jsonb; signatures integer; principals integer; review_counts jsonb; legacy jsonb; rid text; ordinal_value bigint; minutes integer; clock_policy spine.send_policy; change jsonb; card record; old text;
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 INSERT INTO spine.graph_ratification_heads (tenant_id) VALUES(t) ON CONFLICT DO NOTHING;
 PERFORM 1 FROM spine.graph_ratification_heads WHERE tenant_id=t FOR UPDATE;
 c=(SELECT x FROM spine.graph_candidates x WHERE tenant_id=t AND candidate_id=cid);
 IF c.candidate_id IS NULL OR c.digest IS DISTINCT FROM candidate_hash OR c.digest<>graph_build.hash(c.compiled) OR c.compiled->>'ontology_release' IS DISTINCT FROM c.ontology_release OR c.compiled->>'base_release' IS DISTINCT FROM c.base_release THEN RAISE EXCEPTION 'candidate_digest_mismatch'; END IF;
 existing=(SELECT x FROM spine.graph_publications x WHERE tenant_id=t AND candidate_id=cid);
 IF existing.candidate_id IS NOT NULL THEN
  IF existing.permit_id<>permit THEN RAISE EXCEPTION 'publication_permit_mismatch'; END IF;
  RETURN jsonb_build_object('release_id',existing.release_id,'ordinal',existing.ordinal);
 END IF;
 p=(SELECT x FROM spine.graph_publication_permits x WHERE tenant_id=t AND permit_id=permit AND candidate_id=cid AND candidate_digest=c.digest AND valid_until>clock_timestamp());
 IF p.permit_id IS NULL THEN RAISE EXCEPTION 'publication_authority_required'; END IF;
 IF c.base_release<>graph_build.current_release(t) THEN RAISE EXCEPTION 'candidate_baseline_stale'; END IF;
 IF jsonb_array_length(graph_build.diagnostics(t,c.ontology_release,c.compiled))<>0 THEN RAISE EXCEPTION 'release_validation_failed'; END IF;
 FOR section IN SELECT value FROM jsonb_array_elements(c.compiled->'sections') LOOP
  review_counts=(SELECT jsonb_build_array(count(DISTINCT a.side),count(DISTINCT a.principal),count(DISTINCT a.operator_id))
  FROM spine.graph_ratifications r JOIN spine.graph_authorities a ON a.tenant_id=r.tenant_id AND a.authority_id=r.authority_id
  JOIN spine.operators o ON o.tenant_id=a.tenant_id AND o.operator_id=a.operator_id
  WHERE r.tenant_id=t AND r.candidate_id=cid AND r.candidate_digest=c.digest AND r.section_id=section->>'id' AND r.section_digest=section->>'digest'
    AND a.purpose='section_review' AND a.valid_until>clock_timestamp() AND o.active AND (a.sections ? r.section_id OR a.sections ? '*')
    AND NOT EXISTS (SELECT 1 FROM spine.graph_authority_revocations v WHERE v.tenant_id=t AND v.authority_id=a.authority_id));
  IF (review_counts->>0)::integer<>2 OR (review_counts->>1)::integer<2 OR (review_counts->>2)::integer<2 THEN RAISE EXCEPTION 'two_scoped_section_reviews_required'; END IF;
 END LOOP;
 policy=(SELECT x FROM spine.graph_coverage_policies x WHERE tenant_id=t ORDER BY version DESC LIMIT 1);
 IF policy.policy_id IS DISTINCT FROM expected_policy THEN RAISE EXCEPTION 'coverage_policy_changed'; END IF;
 IF NOT graph_build.preflight_valid(t,owner_receipt,expected_policy,cid,candidate_hash,permit,policy.owner_operator) OR NOT graph_build.preflight_valid(t,next_receipt,expected_policy,cid,candidate_hash,permit,policy.next_operator) THEN RAISE EXCEPTION 'stale_task_preflight'; END IF;
 IF policy.policy_id IS NULL OR NOT graph_build.task_ready(t,policy.owner_operator) OR NOT graph_build.task_ready(t,policy.next_operator) THEN RAISE EXCEPTION 'coverage_owner_chain_unavailable'; END IF;
 clock_policy=(SELECT send_policy_row FROM spine.send_policy AS send_policy_row WHERE send_policy_row.policy_key='waiting_card_escalation' ORDER BY send_policy_row.version DESC LIMIT 1);
 minutes=(clock_policy.value->>'minutes')::integer;
 IF minutes IS NULL OR minutes<=0 THEN RAISE EXCEPTION 'coverage_escalation_clock_required'; END IF;
 legacy=(SELECT coalesce(jsonb_agg(jsonb_build_array(release_id,ratified_at) ORDER BY release_id),'[]') FROM graph.releases WHERE tenant_id=t AND ratification_ordinal IS NULL);
 UPDATE spine.graph_ratification_heads SET ordinal=ordinal+1 WHERE tenant_id=t RETURNING ordinal INTO ordinal_value;
 IF p.valid_until<=clock_timestamp() THEN RAISE EXCEPTION 'publication_authority_required'; END IF;
 rid='graph/'||encode(uuid_send(t),'base64')||'/'||replace(cid::text,'-','');
 INSERT INTO spine.releases (release_id,kind,ratified_by,ratified_at,note)
 VALUES(rid,'graph','candidate-bound section records; authority permit '||permit::text,current_date,'Fictional typed-document compilation; no real use authorized');
 INSERT INTO spine.graph_releases (tenant_id,release_id,ontology_release,compiled_from)
 VALUES(t,rid,c.ontology_release,jsonb_build_object('candidate_id',cid,'candidate_digest',c.digest,'run_id',c.run_id,'sources',c.compiled->'sources','legacy_catalog',legacy,'watch_clock',jsonb_build_object('policy_key','waiting_card_escalation','version',clock_policy.version,'minutes',minutes),'coverage_policy_id',policy.policy_id));
 INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,node_type,label,epistemic_class,provenance,attrs,method_model,confidence,expiry)
 SELECT t,rid,c.ontology_release,nodes.node->>'id',nodes.node->>'type',nodes.node->>'label',nodes.node->>'class',nodes.node->'provenance'||jsonb_build_object('ratifiers',(SELECT jsonb_agg(jsonb_build_object('authority_id',r.authority_id,'operator_id',a.operator_id,'side',a.side,'section_digest',r.section_digest)) FROM spine.graph_ratifications r JOIN spine.graph_authorities a ON a.tenant_id=r.tenant_id AND a.authority_id=r.authority_id WHERE r.tenant_id=t AND r.candidate_id=cid AND r.section_id=nodes.node->'provenance'->>'section')),nodes.node->'attrs',nodes.node->>'method',1,(nodes.node->>'expiry')::timestamptz
 FROM jsonb_array_elements(c.compiled->'nodes') WITH ORDINALITY AS nodes(node,position)
 ORDER BY nodes.position;
 INSERT INTO spine.graph_edges (tenant_id,release_id,ontology_release,edge_type,src_node,dst_node,epistemic_class,provenance,attrs,method_model,confidence,expiry)
 SELECT t,rid,c.ontology_release,edges.edge->>'type',edges.edge->>'src',edges.edge->>'dst',edges.edge->>'class',edges.edge->'provenance'||jsonb_build_object('ratifiers',(SELECT jsonb_agg(jsonb_build_object('authority_id',r.authority_id,'operator_id',a.operator_id,'side',a.side,'section_digest',r.section_digest)) FROM spine.graph_ratifications r JOIN spine.graph_authorities a ON a.tenant_id=r.tenant_id AND a.authority_id=r.authority_id WHERE r.tenant_id=t AND r.candidate_id=cid AND r.section_id=edges.edge->'provenance'->>'section')),edges.edge->'attrs',edges.edge->>'method',1,(edges.edge->>'expiry')::timestamptz
 FROM jsonb_array_elements(c.compiled->'edges') WITH ORDINALITY AS edges(edge,position)
 ORDER BY edges.position;
 INSERT INTO spine.graph_publications (tenant_id,candidate_id,release_id,ordinal,permit_id) VALUES(t,cid,rid,ordinal_value,permit);
 change=jsonb_build_object('candidate_id',cid,'sections',c.compiled->'sections','coverage','unknown_until_reviewed','kind','proposed_new_coverage','clock',jsonb_build_object('policy_key','waiting_card_escalation','version',clock_policy.version,'minutes',minutes));
 FOR card IN SELECT publication_card.card_id FROM spine.cards AS publication_card WHERE publication_card.tenant_id=t AND publication_card.base NOT IN ('resolved','closed_unverified','closed_not_campus','merged')
    ORDER BY publication_card.card_id FOR NO KEY UPDATE LOOP
  old=(SELECT min(graph_release_ref) FROM spine.impact_snapshots WHERE tenant_id=t AND card_id=card.card_id AND NOT harm_correction);
  signatures=(SELECT count(DISTINCT graph_release_ref) FROM spine.impact_snapshots WHERE tenant_id=t AND card_id=card.card_id AND NOT harm_correction);
  IF signatures=0 THEN CONTINUE; END IF;
  IF signatures<>1 THEN RAISE EXCEPTION 'ambiguous_card_graph_pin'; END IF;
  INSERT INTO spine.graph_coverage_tasks (tenant_id,card_id,episode_at,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes)
  VALUES(t,card.card_id,(SELECT created_at FROM spine.graph_publications WHERE tenant_id=t AND candidate_id=cid),old,rid,policy.owner_operator,policy.next_operator,clock_timestamp()+make_interval(mins=>minutes),policy.policy_id,change);
 END LOOP;
 IF NOT graph_build.preflight_valid(t,owner_receipt,expected_policy,cid,candidate_hash,permit,policy.owner_operator) OR NOT graph_build.preflight_valid(t,next_receipt,expected_policy,cid,candidate_hash,permit,policy.next_operator) THEN RAISE EXCEPTION 'stale_task_preflight'; END IF;
 RETURN jsonb_build_object('release_id',rid,'ordinal',ordinal_value);
END $$;

CREATE FUNCTION graph_build.task_rows(t uuid, op uuid) RETURNS jsonb
LANGUAGE sql SET search_path=pg_catalog AS $$
 SELECT coalesce(jsonb_agg((to_jsonb(task)-'tenant_id')||jsonb_build_object('coverage','unknown_until_reviewed','can_dispose',op IS NOT NULL,
 'owner_available',graph_build.task_ready(t,task.owner_operator),'next_available',graph_build.task_ready(t,task.next_operator),
 'state',CASE WHEN NOT graph_build.task_ready(t,task.owner_operator) AND NOT graph_build.task_ready(t,task.next_operator) THEN 'requires_policy_repair' ELSE 'awaiting_review' END,
 'escalated',EXISTS(SELECT 1 FROM spine.graph_task_actions a WHERE a.tenant_id=t AND a.task_id=task.task_id AND action='escalated')) ORDER BY task.deadline),'[]') FROM spine.graph_coverage_tasks task
 WHERE tenant_id=t AND (op IS NULL OR op IN (task.owner_operator,task.next_operator))
 AND NOT EXISTS (SELECT 1 FROM spine.graph_task_actions a WHERE a.tenant_id=t AND a.task_id=task.task_id AND action IN ('reviewed','transferred'))
$$;
CREATE FUNCTION graph_build.coverage_tasks(t uuid, op uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.task_actor(t,op);
 RETURN graph_build.task_rows(t,op);
END $$;
CREATE FUNCTION graph_build.coverage_oversight(t uuid, op uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 RETURN graph_build.task_rows(t,NULL);
END $$;
CREATE FUNCTION graph_build.task_context(t uuid, op uuid, task uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE q spine.graph_coverage_tasks;
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.task_actor(t,op);
 q=(SELECT x FROM spine.graph_coverage_tasks x WHERE tenant_id=t AND task_id=task AND op IN (owner_operator,next_operator));
 IF q.task_id IS NULL THEN RAISE EXCEPTION 'task_owner_required'; END IF;
 RETURN jsonb_build_object('task',to_jsonb(q)-'tenant_id','old_assertions',
 (SELECT coalesce(jsonb_agg(to_jsonb(n)-'tenant_id'),'[]') FROM spine.graph_nodes n WHERE tenant_id=t AND release_id=q.old_release),
 'new_assertions',(SELECT coalesce(jsonb_agg(to_jsonb(n)-'tenant_id'),'[]') FROM spine.graph_nodes n WHERE tenant_id=t AND release_id=q.new_release),
 'old_edges',(SELECT coalesce(jsonb_agg(to_jsonb(e)-'tenant_id'),'[]') FROM spine.graph_edges e WHERE tenant_id=t AND release_id=q.old_release),
 'new_edges',(SELECT coalesce(jsonb_agg(to_jsonb(e)-'tenant_id'),'[]') FROM spine.graph_edges e WHERE tenant_id=t AND release_id=q.new_release),
 'source_documents',(SELECT coalesce(jsonb_agg(to_jsonb(d)-'tenant_id'),'[]') FROM spine.graph_sources d
 WHERE d.tenant_id=t AND d.source_id IN (SELECT (value->>'source_id')::uuid FROM spine.graph_releases g CROSS JOIN LATERAL jsonb_array_elements(coalesce(g.compiled_from->'sources','[]')) WHERE g.tenant_id=t AND g.release_id IN(q.old_release,q.new_release))));
END $$;
CREATE FUNCTION graph_build.disposition(t uuid, op uuid, task uuid, why text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.task_actor(t,op);
 PERFORM 1 FROM spine.graph_coverage_tasks q WHERE q.tenant_id=t AND q.task_id=task AND op IN (q.owner_operator,q.next_operator)
 AND NOT EXISTS (SELECT 1 FROM spine.graph_task_actions a WHERE a.tenant_id=t AND a.task_id=q.task_id AND action='transferred') FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION 'task_owner_required'; END IF;
 INSERT INTO spine.graph_task_actions (tenant_id,task_id,action,operator_id,reason) VALUES(t,task,'reviewed',op,why) ON CONFLICT DO NOTHING;
END $$;
CREATE FUNCTION graph_build.valid_watch(watch jsonb) RETURNS boolean
LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF watch IS NULL OR jsonb_typeof(watch)<>'object' THEN RETURN false; END IF;
 IF NOT watch ?& ARRAY['policy_key','version','minutes'] OR EXISTS(SELECT 1 FROM jsonb_object_keys(watch) k WHERE k NOT IN('policy_key','version','minutes')) THEN RETURN false; END IF;
 IF watch->>'policy_key' IS DISTINCT FROM 'waiting_card_escalation' OR jsonb_typeof(watch->'version') IS DISTINCT FROM 'number' OR jsonb_typeof(watch->'minutes') IS DISTINCT FROM 'number' THEN RETURN false; END IF;
 IF (watch->>'version')::numeric<>trunc((watch->>'version')::numeric) OR (watch->>'version')::numeric<=0 OR (watch->>'minutes')::numeric<>trunc((watch->>'minutes')::numeric) OR (watch->>'minutes')::numeric NOT BETWEEN 1 AND 2147483647 THEN RETURN false; END IF;
 RETURN EXISTS(SELECT 1 FROM spine.send_policy p WHERE p.policy_key='waiting_card_escalation' AND to_jsonb(p.version)=watch->'version' AND p.value->'minutes'=watch->'minutes');
END $$;
CREATE FUNCTION graph_build.sweep_coverage(t uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE total integer; policy spine.graph_coverage_policies; minutes integer; clock_policy spine.send_policy; card record; episode record; duty spine.graph_coverage_tasks; successor uuid; pin text; watch jsonb; refusal text; created integer=0; deferred jsonb='[]';
BEGIN
 IF t IS DISTINCT FROM spine.current_tenant() THEN RAISE EXCEPTION 'tenant_context_mismatch'; END IF;
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 policy=(SELECT x FROM spine.graph_coverage_policies x WHERE tenant_id=t ORDER BY version DESC LIMIT 1);
 -- A newer administrative repair policy explicitly takes existing duties.
 -- Append a linked successor; never move the original clock or erase history.
 IF policy.repair_existing AND graph_build.task_ready(t,policy.owner_operator) AND graph_build.task_ready(t,policy.next_operator) THEN
  FOR duty IN SELECT q.* FROM spine.graph_coverage_tasks q JOIN spine.graph_coverage_policies p ON p.tenant_id=q.tenant_id AND p.policy_id=q.policy_id
   WHERE q.tenant_id=t AND p.version<policy.version AND NOT EXISTS(SELECT 1 FROM spine.graph_task_actions a WHERE a.tenant_id=t AND a.task_id=q.task_id AND action IN ('reviewed','transferred')) ORDER BY q.task_id LOOP
   successor=gen_random_uuid();
   INSERT INTO spine.graph_coverage_tasks (tenant_id,task_id,card_id,kind,episode_at,supersedes_task_id,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes)
   VALUES(t,successor,duty.card_id,duty.kind,duty.episode_at,duty.task_id,duty.old_release,duty.new_release,policy.owner_operator,policy.next_operator,duty.deadline,policy.policy_id,duty.changes);
   INSERT INTO spine.graph_task_actions (tenant_id,task_id,action,operator_id,reason,successor_task_id)
   VALUES(t,duty.task_id,'transferred',policy.owner_operator,'Explicit administrative repair policy transferred this unresolved duty with its original deadline.',successor);
  END LOOP;
 END IF;
 FOR card IN SELECT c.card_id FROM spine.cards c WHERE c.tenant_id=t
   AND c.base NOT IN ('resolved','closed_unverified','closed_not_campus','merged')
   AND EXISTS (SELECT 1 FROM spine.impact_snapshots s WHERE s.tenant_id=t AND s.card_id=c.card_id AND NOT s.harm_correction)
   ORDER BY c.card_id FOR NO KEY UPDATE LOOP
  IF (SELECT count(DISTINCT graph_release_ref) FROM spine.impact_snapshots WHERE tenant_id=t AND card_id=card.card_id AND NOT harm_correction)<>1 THEN RAISE EXCEPTION 'ambiguous_card_graph_pin'; END IF;
  pin=(SELECT min(graph_release_ref) FROM spine.impact_snapshots WHERE tenant_id=t AND card_id=card.card_id AND NOT harm_correction);
  FOR episode IN SELECT expiry,jsonb_agg(DISTINCT provenance) AS sources FROM (
    SELECT expiry,provenance-'ratifiers' AS provenance FROM spine.graph_nodes WHERE tenant_id=t AND release_id=pin
    UNION ALL SELECT expiry,provenance-'ratifiers' FROM spine.graph_edges WHERE tenant_id=t AND release_id=pin) assertions
    WHERE expiry<=clock_timestamp() GROUP BY expiry ORDER BY expiry LOOP
   IF EXISTS(SELECT 1 FROM spine.graph_coverage_tasks q WHERE q.tenant_id=t AND q.card_id=card.card_id AND q.new_release=pin AND q.kind='expired_source' AND q.episode_at=episode.expiry) THEN CONTINUE; END IF;
   watch=(SELECT compiled_from->'watch_clock' FROM spine.graph_releases WHERE tenant_id=t AND release_id=pin);
   refusal=NULL;
   IF watch IS NULL THEN refusal='missing_legacy_watch_reference';
   ELSIF NOT graph_build.valid_watch(watch) THEN refusal='source_watch_clock_unavailable';
   ELSIF policy.policy_id IS NULL THEN refusal='coverage_policy_missing'; END IF;
   IF refusal IS NOT NULL THEN
    deferred=deferred||jsonb_build_array(jsonb_build_object('card_id',card.card_id,'pinned_release',pin,'episode_at',episode.expiry,'source_refs',episode.sources,'reason',refusal));
    CONTINUE;
   END IF;
   minutes=(watch->>'minutes')::integer;
   -- Recording an expiry fact grants no task authority. A withdrawn chain
   -- remains an explicit blocked duty, repairable with its original clock.
   INSERT INTO spine.graph_coverage_tasks (tenant_id,card_id,kind,episode_at,old_release,new_release,owner_operator,next_operator,deadline,policy_id,changes)
   VALUES(t,card.card_id,'expired_source',episode.expiry,pin,pin,policy.owner_operator,policy.next_operator,episode.expiry+make_interval(mins=>minutes),policy.policy_id,
    jsonb_build_object('coverage','unknown_until_reviewed','reason','source_expired','since',episode.expiry,'source_refs',episode.sources,'clock',jsonb_build_object('policy_key','waiting_card_escalation','version',watch->'version','minutes',minutes))) ON CONFLICT DO NOTHING;
   created=created+1;
  END LOOP;
 END LOOP;
 INSERT INTO spine.graph_task_actions (tenant_id,task_id,action,operator_id,reason)
 SELECT t,q.task_id,'escalated',q.next_operator,CASE WHEN NOT graph_build.task_ready(t,q.owner_operator) THEN 'The original owner is unavailable; the next named task actor owns this duty. The original deadline is unchanged.' ELSE 'Coverage review exceeded the waiting-card policy clock; the next named task actor owns this duty.' END
 FROM spine.graph_coverage_tasks q WHERE q.tenant_id=t AND (q.deadline<clock_timestamp() OR NOT graph_build.task_ready(t,q.owner_operator))
 AND NOT EXISTS (SELECT 1 FROM spine.graph_task_actions a WHERE a.tenant_id=t AND a.task_id=q.task_id AND a.action IN ('reviewed','transferred')) ON CONFLICT DO NOTHING;
 GET DIAGNOSTICS total=ROW_COUNT;
 RETURN jsonb_build_object('escalated',total,'created',created,'deferred_episodes',deferred,'state',CASE WHEN jsonb_array_length(deferred)>0 THEN 'discovery_refused' ELSE 'complete' END);
END $$;

CREATE FUNCTION graph_build.coverage_deferrals(t uuid, op uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 RETURN (WITH pins AS (
  SELECT c.card_id,min(s.graph_release_ref) AS release_id FROM spine.cards c JOIN spine.impact_snapshots s USING(tenant_id,card_id)
  WHERE c.tenant_id=t AND NOT s.harm_correction AND c.base NOT IN('resolved','closed_unverified','closed_not_campus','merged')
  GROUP BY c.card_id HAVING count(DISTINCT s.graph_release_ref)=1
 ), episodes AS (
  SELECT p.card_id,p.release_id,a.expiry,jsonb_agg(DISTINCT a.provenance-'ratifiers') AS source_refs
  FROM pins p CROSS JOIN LATERAL(SELECT expiry,provenance FROM spine.graph_nodes WHERE tenant_id=t AND release_id=p.release_id
    UNION ALL SELECT expiry,provenance FROM spine.graph_edges WHERE tenant_id=t AND release_id=p.release_id) a
  WHERE a.expiry<=clock_timestamp() GROUP BY p.card_id,p.release_id,a.expiry
 ) SELECT coalesce(jsonb_agg(jsonb_build_object('card_id',e.card_id,'pinned_release',e.release_id,'episode_at',e.expiry,'source_refs',e.source_refs,'reason',
 CASE WHEN g.compiled_from->'watch_clock' IS NULL THEN 'missing_legacy_watch_reference'
 WHEN NOT graph_build.valid_watch(g.compiled_from->'watch_clock') THEN 'source_watch_clock_unavailable'
 WHEN NOT EXISTS(SELECT 1 FROM spine.graph_coverage_policies WHERE tenant_id=t) THEN 'coverage_policy_missing' ELSE 'awaiting_source_watch' END) ORDER BY e.expiry),'[]')
 FROM episodes e JOIN spine.graph_releases g ON g.tenant_id=t AND g.release_id=e.release_id
 WHERE NOT EXISTS(SELECT 1 FROM spine.graph_coverage_tasks q WHERE q.tenant_id=t AND q.card_id=e.card_id AND q.new_release=e.release_id AND q.kind='expired_source' AND q.episode_at=e.expiry));
END $$;

CREATE FUNCTION graph_build.candidates(t uuid, op uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
 PERFORM pg_advisory_xact_lock(hashtextextended(t::text,9006));
 PERFORM graph_build.actor(t,op);
 RETURN (SELECT coalesce(jsonb_agg(jsonb_build_object('candidate_id',candidate_id,'digest',digest,'base_release',base_release,'created_at',created_at,'diagnostics',compiled->'diagnostics') ORDER BY created_at DESC),'[]') FROM spine.graph_candidates WHERE tenant_id=t);
END $$;

-- Public execution is withdrawn for every graph routine. Provisioning a
-- signer grants only these entry points; never membership of the publisher.
DO $$ DECLARE f record; BEGIN
 FOR f IN SELECT p.oid::regprocedure AS signature FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='graph_build' AND p.proname NOT IN ('write_guard','live_insert_guard','operator_graph_lock','publisher_card_update_guard') LOOP
  EXECUTE format('ALTER FUNCTION %s OWNER TO spine_graph_publisher',f.signature);
  EXECUTE format('REVOKE ALL ON FUNCTION %s FROM PUBLIC',f.signature);
 END LOOP;
END $$;
REVOKE ALL ON FUNCTION graph_build.write_guard(), graph_build.live_insert_guard(), graph_build.operator_graph_lock(), graph_build.publisher_card_update_guard() FROM PUBLIC;
GRANT USAGE ON SCHEMA graph_build TO spine_app;
GRANT EXECUTE ON FUNCTION graph_build.sweep_coverage(uuid) TO spine_app;

INSERT INTO spine.schema_migrations (version,file_sha256)
VALUES ('0136','(computed by the apply harness at apply time)');
COMMIT;
