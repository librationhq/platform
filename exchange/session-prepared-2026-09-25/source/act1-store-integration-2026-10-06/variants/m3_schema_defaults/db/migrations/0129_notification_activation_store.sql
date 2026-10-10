-- ACT1 fixture-only store. Integration migration 0129.
-- Contract SHA256 84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391.
-- This does not seat real authority, cure a send path, or establish sealed proof.
BEGIN;
CREATE SCHEMA activation;
CREATE ROLE spine_activation_registrar NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE ROLE spine_activation_invalidator NOLOGIN NOSUPERUSER NOBYPASSRLS
    NOCREATEDB NOCREATEROLE NOREPLICATION;
REVOKE ALL ON SCHEMA activation FROM PUBLIC, spine_app,
    spine_activation_registrar, spine_activation_invalidator;
-- CURRENT_USER is the actual creator, not an assumed deployment role name.
ALTER DEFAULT PRIVILEGES IN SCHEMA activation REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC,
    spine_app, spine_activation_registrar, spine_activation_invalidator;
ALTER DEFAULT PRIVILEGES IN SCHEMA activation REVOKE ALL ON TABLES FROM PUBLIC,
    spine_app, spine_activation_registrar, spine_activation_invalidator;
ALTER DEFAULT PRIVILEGES IN SCHEMA activation REVOKE ALL ON SEQUENCES FROM PUBLIC,
    spine_app, spine_activation_registrar, spine_activation_invalidator;
ALTER DEFAULT PRIVILEGES IN SCHEMA activation REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC,
    spine_app, spine_activation_registrar, spine_activation_invalidator;
ALTER TABLE spine.tenants ADD COLUMN activation_lock_guard boolean NOT NULL
    DEFAULT true CHECK (activation_lock_guard);
ALTER TABLE spine.operators ADD CONSTRAINT operators_activation_tenant_operator_unique
    UNIQUE (tenant_id, operator_id);
CREATE TABLE activation.global_source_epoch (
    singleton smallint PRIMARY KEY CHECK (singleton = 1),
    epoch bigint NOT NULL CHECK (epoch >= 0),
    activation_lock_guard boolean NOT NULL DEFAULT true CHECK (activation_lock_guard)
);
INSERT INTO activation.global_source_epoch(singleton,epoch) VALUES (1,0);
CREATE TABLE activation.campus_control (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id),
    source_epoch bigint NOT NULL CHECK (source_epoch >= 0),
    authority_revision bigint NOT NULL CHECK (authority_revision >= 0),
    last_act_id uuid,
    last_act_digest bytea CHECK (octet_length(last_act_digest) = 32),
    activation_lock_guard boolean NOT NULL DEFAULT true CHECK (activation_lock_guard),
    CHECK ((authority_revision = 0 AND last_act_id IS NULL AND last_act_digest IS NULL)
        OR (authority_revision > 0 AND last_act_id IS NOT NULL AND last_act_digest IS NOT NULL))
);
CREATE TABLE activation.notice_bundles (
    tenant_id uuid NOT NULL,
    bundle_id uuid NOT NULL,
    encoding_version smallint NOT NULL DEFAULT 1 CHECK (encoding_version = 1),
    capability text NOT NULL DEFAULT 'notification.delivery' CHECK (capability = 'notification.delivery'),
    purpose text NOT NULL DEFAULT 'wire_entry' CHECK (purpose = 'wire_entry'),
    scope_kind text NOT NULL DEFAULT 'notice' CHECK (scope_kind = 'notice'),
    provenance_class text NOT NULL DEFAULT 'fixture_declared' CHECK (provenance_class = 'fixture_declared'),
    required_members smallint NOT NULL DEFAULT 63 CHECK (required_members = 63),
    notice_id uuid NOT NULL,
    approval_id uuid NOT NULL,
    actor_operator_id uuid NOT NULL,
    source_epoch bigint NOT NULL CHECK (source_epoch >= 0),
    global_source_epoch bigint NOT NULL CHECK (global_source_epoch >= 0),
    tenant_digest bytea NOT NULL CHECK (octet_length(tenant_digest) = 32),
    actor_digest bytea NOT NULL CHECK (octet_length(actor_digest) = 32),
    notice_digest bytea NOT NULL CHECK (octet_length(notice_digest) = 32),
    approval_digest bytea NOT NULL CHECK (octet_length(approval_digest) = 32),
    policy_digest bytea NOT NULL CHECK (octet_length(policy_digest) = 32),
    case_tokens_digest bytea NOT NULL CHECK (octet_length(case_tokens_digest) = 32),
    bundle_digest bytea NOT NULL CHECK (octet_length(bundle_digest) = 32),
    supersedes_bundle_id uuid DEFAULT NULL,
    recorded_at timestamptz NOT NULL,
    PRIMARY KEY(tenant_id,bundle_id),
    FOREIGN KEY(tenant_id,notice_id) REFERENCES spine.notices(tenant_id,notice_id),
    FOREIGN KEY(tenant_id,approval_id) REFERENCES spine.approvals(tenant_id,approval_id),
    FOREIGN KEY(tenant_id,actor_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    FOREIGN KEY(tenant_id,supersedes_bundle_id) REFERENCES activation.notice_bundles(tenant_id,bundle_id),
    CHECK (supersedes_bundle_id IS DISTINCT FROM bundle_id)
);
CREATE TABLE activation.notice_acts (
    tenant_id uuid NOT NULL,
    act_id uuid NOT NULL,
    request_id uuid NOT NULL,
    bundle_id uuid NOT NULL,
    act_kind text NOT NULL CHECK (act_kind IN ('ratify','authorize','revoke')),
    actor_operator_id uuid NOT NULL,
    provenance_class text NOT NULL DEFAULT 'fixture_declared' CHECK (provenance_class = 'fixture_declared'),
    prior_act_id uuid DEFAULT NULL,
    expected_revision bigint NOT NULL CHECK (expected_revision >= 0),
    revision bigint NOT NULL CHECK (revision > 0),
    request_digest bytea NOT NULL CHECK (octet_length(request_digest) = 32),
    previous_digest bytea NOT NULL CHECK (octet_length(previous_digest) = 32),
    act_digest bytea NOT NULL CHECK (octet_length(act_digest) = 32),
    recorded_at timestamptz NOT NULL,
    PRIMARY KEY(tenant_id,act_id),
    UNIQUE(tenant_id,request_id), UNIQUE(tenant_id,revision),
    FOREIGN KEY(tenant_id,bundle_id) REFERENCES activation.notice_bundles(tenant_id,bundle_id),
    FOREIGN KEY(tenant_id,prior_act_id) REFERENCES activation.notice_acts(tenant_id,act_id),
    FOREIGN KEY(tenant_id,actor_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
    CHECK ((act_kind = 'ratify') = (prior_act_id IS NULL)),
    CHECK ((revision = 1) = (previous_digest = decode(repeat('00',32),'hex')))
);
CREATE UNIQUE INDEX notice_acts_one_authorize_per_ratify ON activation.notice_acts(tenant_id,prior_act_id)
    WHERE act_kind = 'authorize';
CREATE UNIQUE INDEX notice_acts_one_revoke_per_authorize ON activation.notice_acts(tenant_id,prior_act_id)
    WHERE act_kind = 'revoke';
ALTER TABLE activation.campus_control ADD CONSTRAINT campus_control_last_act_fkey
    FOREIGN KEY(tenant_id,last_act_id) REFERENCES activation.notice_acts(tenant_id,act_id)
    DEFERRABLE INITIALLY DEFERRED;
ALTER TABLE activation.campus_control ENABLE ROW LEVEL SECURITY;
ALTER TABLE activation.campus_control FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON activation.campus_control
    USING (tenant_id = spine.current_tenant()) WITH CHECK (tenant_id = spine.current_tenant());
ALTER TABLE activation.notice_bundles ENABLE ROW LEVEL SECURITY;
ALTER TABLE activation.notice_bundles FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON activation.notice_bundles
    USING (tenant_id = spine.current_tenant()) WITH CHECK (tenant_id = spine.current_tenant());
ALTER TABLE activation.notice_acts ENABLE ROW LEVEL SECURITY;
ALTER TABLE activation.notice_acts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON activation.notice_acts
    USING (tenant_id = spine.current_tenant()) WITH CHECK (tenant_id = spine.current_tenant());

-- Each byte encoder has no user-function dependency. UUIDs/integers are binary;
-- unprefixed header, then a u32 byte length for every field, in fixed order.
CREATE FUNCTION activation.bundle_bytes_v1(p activation.notice_bundles) RETURNS bytea
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
 SELECT convert_to(E'ACT1/bundle/v1\n','UTF8') ||
    string_agg(int4send(octet_length(v)) || v, ''::bytea ORDER BY i)
 FROM unnest(ARRAY[uuid_send(p.tenant_id),uuid_send(p.bundle_id),int8send(p.encoding_version::bigint),
    convert_to(p.capability,'UTF8'),convert_to(p.purpose,'UTF8'),convert_to(p.scope_kind,'UTF8'),
    convert_to(p.provenance_class,'UTF8'),int8send(p.required_members::bigint),uuid_send(p.notice_id),
    uuid_send(p.approval_id),uuid_send(p.actor_operator_id),int8send(p.source_epoch),int8send(p.global_source_epoch),
    p.tenant_digest,p.actor_digest,p.notice_digest,p.approval_digest,p.policy_digest,p.case_tokens_digest,
    CASE WHEN p.supersedes_bundle_id IS NULL THEN decode('00','hex')
      ELSE decode('01','hex') || uuid_send(p.supersedes_bundle_id) END]) WITH ORDINALITY AS fields(v,i)
$$;
CREATE FUNCTION activation.request_bytes_v1(p activation.notice_acts) RETURNS bytea
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
 SELECT convert_to(E'ACT1/request/v1\n','UTF8') ||
    string_agg(int4send(octet_length(v)) || v, ''::bytea ORDER BY i)
 FROM unnest(ARRAY[uuid_send(p.tenant_id),uuid_send(p.request_id),uuid_send(p.act_id),uuid_send(p.bundle_id),
    convert_to(p.act_kind,'UTF8'),uuid_send(p.actor_operator_id),
    CASE WHEN p.prior_act_id IS NULL THEN decode('00','hex') ELSE decode('01','hex') || uuid_send(p.prior_act_id) END,
    int8send(p.expected_revision)]) WITH ORDINALITY AS fields(v,i)
$$;
CREATE FUNCTION activation.act_bytes_v1(p activation.notice_acts) RETURNS bytea
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
 SELECT convert_to(E'ACT1/act/v1\n','UTF8') ||
    string_agg(int4send(octet_length(v)) || v, ''::bytea ORDER BY i)
 FROM unnest(ARRAY[p.request_digest,int8send(p.revision),p.previous_digest,
    int8send((extract(epoch FROM p.recorded_at)*1000000)::bigint)]) WITH ORDINALITY AS fields(v,i)
$$;

CREATE FUNCTION activation.source_commitments_v1(p_tenant_id uuid,p_notice_id uuid,
    p_approval_id uuid,p_actor_operator_id uuid)
RETURNS TABLE(tenant_digest bytea,actor_digest bytea,notice_digest bytea,approval_digest bytea,
    policy_digest bytea,case_tokens_digest bytea,source_epoch bigint,global_source_epoch bigint)
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, pg_temp AS $$
DECLARE t record; o record; n record; a record; g record; c record; tf record;
    v_tenant uuid; v_source bigint; v_global bigint; tokens jsonb; v_tenant_freeze jsonb;
BEGIN
    BEGIN v_tenant := spine.current_tenant();
    EXCEPTION WHEN invalid_text_representation THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
    IF v_tenant IS NULL OR v_tenant IS DISTINCT FROM p_tenant_id THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
    IF current_setting('transaction_isolation') <> 'read committed' THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
    SELECT x.tenant_id,x.synthetic,x.timezone INTO t FROM spine.tenants x WHERE x.tenant_id=p_tenant_id;
    IF NOT FOUND OR t.synthetic IS DISTINCT FROM true THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
    SELECT x.source_epoch INTO v_source FROM activation.campus_control x WHERE x.tenant_id=p_tenant_id;
    IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
    SELECT x.epoch INTO v_global FROM activation.global_source_epoch x WHERE x.singleton=1;
    IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
    IF t.timezone IS NULL OR NOT EXISTS(SELECT 1 FROM pg_catalog.pg_timezone_names z WHERE z.name=t.timezone) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    SELECT x.tenant_id,x.operator_id,x.active,x.display_name INTO o FROM spine.operators x
      WHERE x.tenant_id=p_tenant_id AND x.operator_id=p_actor_operator_id;
    IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    IF o.active IS DISTINCT FROM true OR o.display_name IS NULL OR btrim(o.display_name)='' THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    SELECT x.tenant_id,x.notice_id,x.card_id,x.approval_id,x.template_release,x.template_id,x.template_slots,
      x.instruction,x.urgency,x.safety_adjacent,x.harm_correction,x.expiry INTO n FROM spine.notices x
      WHERE x.tenant_id=p_tenant_id AND x.notice_id=p_notice_id;
    IF NOT FOUND OR n.approval_id IS DISTINCT FROM p_approval_id THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    SELECT x.tenant_id,x.approval_id,x.card_id,x.rendering_hash,x.artifact INTO a FROM spine.approvals x
      WHERE x.tenant_id=p_tenant_id AND x.approval_id=p_approval_id;
    IF NOT FOUND OR a.card_id IS DISTINCT FROM n.card_id THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    IF octet_length(a.rendering_hash) IS DISTINCT FROM 32 OR jsonb_typeof(a.artifact) IS DISTINCT FROM 'object'
      OR NOT (a.artifact ?& ARRAY['snapshot_id','recipient_count','criteria_version','criteria_trace','sample',
          'sample_suppressed','k_threshold','template_release','template_id','template_slots','instruction','rendered_body','link_rule'])
      OR jsonb_typeof(a.artifact->'snapshot_id') IS DISTINCT FROM 'string'
      OR (a.artifact->>'snapshot_id') !~ '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
      OR jsonb_typeof(a.artifact->'rendered_body') IS DISTINCT FROM 'string'
      OR jsonb_typeof(a.artifact->'link_rule') IS DISTINCT FROM 'string'
      OR jsonb_typeof(a.artifact->'template_slots') IS DISTINCT FROM 'object'
      OR a.artifact->'template_release' IS DISTINCT FROM to_jsonb(n.template_release)
      OR a.artifact->'template_id' IS DISTINCT FROM to_jsonb(n.template_id)
      OR a.artifact->'template_slots' IS DISTINCT FROM n.template_slots
      OR a.artifact->'instruction' IS DISTINCT FROM coalesce(to_jsonb(n.instruction),'null'::jsonb) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    SELECT x.policy_key,x.value,x.version INTO g FROM spine.send_policy x WHERE x.policy_key='global_send_freeze';
    IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    SELECT x.policy_key,x.value,x.version INTO c FROM spine.send_policy x WHERE x.policy_key='blast_radius_cap';
    IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    IF jsonb_typeof(g.value) IS DISTINCT FROM 'object' OR jsonb_typeof(g.value->'frozen') IS DISTINCT FROM 'boolean'
      OR g.version IS NULL OR c.version IS NULL OR jsonb_typeof(c.value) IS DISTINCT FROM 'object'
      OR jsonb_typeof(c.value->'cap') IS DISTINCT FROM 'number' OR (c.value->>'cap') !~ '^-?[0-9]+$' THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    SELECT x.tenant_id,x.frozen,x.version INTO tf FROM spine.tenant_send_freeze x WHERE x.tenant_id=p_tenant_id;
    IF FOUND THEN
      IF tf.frozen IS NULL OR tf.version IS NULL THEN
        RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
      v_tenant_freeze:=jsonb_build_array(tf.tenant_id,tf.frozen,tf.version);
    ELSE v_tenant_freeze:=jsonb_build_array('absent'::text); END IF;
    IF EXISTS(SELECT 1 FROM spine.approval_tokens k WHERE k.tenant_id=p_tenant_id
      AND k.approval_id=p_approval_id AND k.kind='case' AND octet_length(k.digest) IS DISTINCT FROM 32) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MALFORMED_SOURCE'; END IF;
    SELECT coalesce(jsonb_agg(jsonb_build_array(k.token_id,encode(k.digest,'hex'),k.revoked_at IS NOT NULL)
      ORDER BY k.token_id),'[]'::jsonb) INTO tokens FROM spine.approval_tokens k
      WHERE k.tenant_id=p_tenant_id AND k.approval_id=p_approval_id AND k.kind='case';
    RETURN QUERY SELECT
      sha256(convert_to(E'ACT1/source/v1/tenant_clock\n','UTF8') || convert_to(jsonb_build_array(t.tenant_id,t.synthetic,t.timezone)::text,'UTF8')),
      sha256(convert_to(E'ACT1/source/v1/actor_seat\n','UTF8') || convert_to(jsonb_build_array(o.tenant_id,o.operator_id,o.active,o.display_name)::text,'UTF8')),
      sha256(convert_to(E'ACT1/source/v1/notice_words\n','UTF8') || convert_to(jsonb_build_array(n.tenant_id,n.notice_id,n.card_id,n.approval_id,n.template_release,n.template_id,n.template_slots,n.instruction,n.urgency,n.safety_adjacent,n.harm_correction,(extract(epoch FROM n.expiry)*1000000)::bigint::text)::text,'UTF8')),
      sha256(convert_to(E'ACT1/source/v1/signed_approval\n','UTF8') || convert_to(jsonb_build_array(a.tenant_id,a.approval_id,a.card_id,encode(a.rendering_hash,'hex'),a.artifact)::text,'UTF8')),
      sha256(convert_to(E'ACT1/source/v1/send_policy\n','UTF8') || convert_to(jsonb_build_array(jsonb_build_array(g.policy_key,g.value,g.version),jsonb_build_array(c.policy_key,c.value,c.version),v_tenant_freeze)::text,'UTF8')),
      sha256(convert_to(E'ACT1/source/v1/case_token_set\n','UTF8') || convert_to(tokens::text,'UTF8')),v_source,v_global;
END $$;

CREATE FUNCTION activation.refuse_mutation() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ BEGIN
 RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END $$;
CREATE FUNCTION activation.control_before_insert() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ BEGIN
 IF current_user::regrole::oid IS DISTINCT FROM (SELECT n.nspowner FROM pg_catalog.pg_namespace n WHERE n.nspname='activation')
   OR NEW.source_epoch IS DISTINCT FROM 0 OR NEW.authority_revision IS DISTINCT FROM 0
   OR NEW.last_act_id IS NOT NULL OR NEW.last_act_digest IS NOT NULL OR NEW.activation_lock_guard IS DISTINCT FROM true THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 RETURN NEW; END $$;
CREATE FUNCTION activation.global_epoch_before_update() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ BEGIN
 IF current_user <> 'spine_activation_invalidator' OR NEW.singleton IS DISTINCT FROM OLD.singleton
   OR NEW.activation_lock_guard IS DISTINCT FROM OLD.activation_lock_guard OR NEW.epoch IS DISTINCT FROM OLD.epoch+1 THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 RETURN NEW; END $$;
CREATE FUNCTION activation.control_before_update() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ DECLARE a activation.notice_acts;
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM OLD.tenant_id OR NEW.activation_lock_guard IS DISTINCT FROM OLD.activation_lock_guard THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 IF current_user='spine_activation_invalidator' THEN
   IF NEW.source_epoch IS DISTINCT FROM OLD.source_epoch+1 OR NEW.authority_revision IS DISTINCT FROM OLD.authority_revision
     OR NEW.last_act_id IS DISTINCT FROM OLD.last_act_id OR NEW.last_act_digest IS DISTINCT FROM OLD.last_act_digest THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 ELSE
   IF current_user <> 'spine_activation_registrar' OR NEW.source_epoch IS DISTINCT FROM OLD.source_epoch
     OR NEW.authority_revision IS DISTINCT FROM OLD.authority_revision+1 THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
   SELECT x.* INTO a FROM activation.notice_acts x WHERE x.tenant_id=OLD.tenant_id AND x.act_id=NEW.last_act_id;
   IF NOT FOUND OR a.expected_revision IS DISTINCT FROM OLD.authority_revision OR a.revision IS DISTINCT FROM NEW.authority_revision
     OR a.act_digest IS DISTINCT FROM NEW.last_act_digest
     OR a.previous_digest IS DISTINCT FROM coalesce(OLD.last_act_digest,decode(repeat('00',32),'hex')) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 END IF;
 RETURN NEW;
END $$;

CREATE FUNCTION activation.bundle_before_insert() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ DECLARE s record; v_tenant uuid; n record; v_digest bytea;
BEGIN
 BEGIN v_tenant:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN
  RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
 IF current_user <> 'spine_activation_registrar' OR v_tenant IS NULL OR v_tenant IS DISTINCT FROM NEW.tenant_id
   OR current_setting('transaction_isolation') <> 'read committed' THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
 IF NEW.encoding_version IS DISTINCT FROM 1 OR NEW.capability IS DISTINCT FROM 'notification.delivery'
   OR NEW.purpose IS DISTINCT FROM 'wire_entry' OR NEW.scope_kind IS DISTINCT FROM 'notice'
   OR NEW.provenance_class IS DISTINCT FROM 'fixture_declared' OR NEW.required_members IS DISTINCT FROM 63 THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 IF NEW.recorded_at IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 PERFORM x.epoch FROM activation.global_source_epoch x WHERE x.singleton=1 FOR SHARE;
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
 PERFORM x.tenant_id FROM spine.tenants x WHERE x.tenant_id=NEW.tenant_id FOR UPDATE;
 PERFORM x.tenant_id FROM activation.campus_control x WHERE x.tenant_id=NEW.tenant_id FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
 SELECT x.expiry,x.state INTO n FROM spine.notices x WHERE x.tenant_id=NEW.tenant_id AND x.notice_id=NEW.notice_id;
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 IF n.expiry IS NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='EXPIRY_REQUIRED'; END IF;
 IF n.expiry<=clock_timestamp() THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='EXPIRED'; END IF;
 IF n.state NOT IN ('approved','dispatching','notice_active') THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 SELECT * INTO s FROM activation.source_commitments_v1(NEW.tenant_id,NEW.notice_id,NEW.approval_id,NEW.actor_operator_id);
 IF EXISTS(SELECT 1 FROM spine.send_policy x WHERE x.policy_key='global_send_freeze' AND x.value->'frozen'='true'::jsonb)
   OR EXISTS(SELECT 1 FROM spine.tenant_send_freeze x WHERE x.tenant_id=NEW.tenant_id AND x.frozen) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='FROZEN'; END IF;
 IF EXISTS(SELECT 1 FROM spine.approval_tokens x WHERE x.tenant_id=NEW.tenant_id AND x.approval_id=NEW.approval_id AND x.kind='case')
   AND NOT EXISTS(SELECT 1 FROM spine.approval_tokens x WHERE x.tenant_id=NEW.tenant_id AND x.approval_id=NEW.approval_id AND x.kind='case' AND x.revoked_at IS NULL) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='REVOKED'; END IF;
 IF (NEW.source_epoch IS NOT NULL AND NEW.source_epoch IS DISTINCT FROM s.source_epoch)
   OR (NEW.global_source_epoch IS NOT NULL AND NEW.global_source_epoch IS DISTINCT FROM s.global_source_epoch)
   OR (NEW.tenant_digest IS NOT NULL AND NEW.tenant_digest IS DISTINCT FROM s.tenant_digest)
   OR (NEW.actor_digest IS NOT NULL AND NEW.actor_digest IS DISTINCT FROM s.actor_digest)
   OR (NEW.notice_digest IS NOT NULL AND NEW.notice_digest IS DISTINCT FROM s.notice_digest)
   OR (NEW.approval_digest IS NOT NULL AND NEW.approval_digest IS DISTINCT FROM s.approval_digest)
   OR (NEW.policy_digest IS NOT NULL AND NEW.policy_digest IS DISTINCT FROM s.policy_digest)
   OR (NEW.case_tokens_digest IS NOT NULL AND NEW.case_tokens_digest IS DISTINCT FROM s.case_tokens_digest) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
 NEW.source_epoch:=s.source_epoch; NEW.global_source_epoch:=s.global_source_epoch;
 NEW.tenant_digest:=s.tenant_digest; NEW.actor_digest:=s.actor_digest; NEW.notice_digest:=s.notice_digest;
 NEW.approval_digest:=s.approval_digest; NEW.policy_digest:=s.policy_digest; NEW.case_tokens_digest:=s.case_tokens_digest;
 IF NEW.supersedes_bundle_id=NEW.bundle_id OR (NEW.supersedes_bundle_id IS NOT NULL AND NOT EXISTS(
   SELECT 1 FROM activation.notice_bundles b WHERE b.tenant_id=NEW.tenant_id AND b.bundle_id=NEW.supersedes_bundle_id)) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 v_digest:=sha256(activation.bundle_bytes_v1(NEW));
 IF NEW.bundle_digest IS NOT NULL AND NEW.bundle_digest IS DISTINCT FROM v_digest THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
 NEW.bundle_digest:=v_digest; NEW.recorded_at:=clock_timestamp(); RETURN NEW;
END $$;

CREATE FUNCTION activation.act_before_insert() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_tenant uuid; b activation.notice_bundles; c activation.campus_control; p activation.notice_acts;
 s record; n record; v_request bytea; v_previous bytea; v_time timestamptz; v_digest bytea;
BEGIN
 BEGIN v_tenant:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
 IF current_user <> 'spine_activation_registrar' OR v_tenant IS NULL OR v_tenant IS DISTINCT FROM NEW.tenant_id
   OR current_setting('transaction_isolation') <> 'read committed' THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
 IF NEW.act_kind IS NULL OR NEW.act_kind NOT IN ('ratify','authorize','revoke')
   OR NEW.provenance_class IS DISTINCT FROM 'fixture_declared' THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 -- Revoke never acquires a global policy guard or consults current readiness.
 IF NEW.act_kind <> 'revoke' THEN
   PERFORM x.epoch FROM activation.global_source_epoch x WHERE x.singleton=1 FOR SHARE;
   IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
 END IF;
 PERFORM x.tenant_id FROM spine.tenants x WHERE x.tenant_id=NEW.tenant_id FOR UPDATE;
 SELECT x.* INTO c FROM activation.campus_control x WHERE x.tenant_id=NEW.tenant_id FOR UPDATE;
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
 -- Direct duplicate INSERT stays a native unique violation, even after revision advances.
 IF EXISTS(SELECT 1 FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id AND (x.request_id=NEW.request_id OR x.act_id=NEW.act_id)) THEN
   RAISE unique_violation USING MESSAGE='duplicate ACT1 request or act'; END IF;
 IF NEW.expected_revision IS NULL OR NEW.expected_revision<>c.authority_revision THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_REVISION'; END IF;
 SELECT x.* INTO b FROM activation.notice_bundles x WHERE x.tenant_id=NEW.tenant_id AND x.bundle_id=NEW.bundle_id;
 IF NOT FOUND OR b.provenance_class IS DISTINCT FROM 'fixture_declared' OR b.actor_operator_id IS DISTINCT FROM NEW.actor_operator_id THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 IF NEW.act_kind='revoke' THEN
   SELECT x.* INTO p FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id AND x.act_id=NEW.prior_act_id;
   IF NOT FOUND OR p.act_kind<>'authorize' OR p.bundle_id IS DISTINCT FROM NEW.bundle_id
     OR p.actor_operator_id IS DISTINCT FROM NEW.actor_operator_id OR p.provenance_class IS DISTINCT FROM 'fixture_declared'
     OR EXISTS(SELECT 1 FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id AND x.act_kind='revoke' AND x.prior_act_id=p.act_id) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 ELSE
   -- A revoked bundle is history. Replacement must use a fresh bundle.
   IF EXISTS(SELECT 1 FROM activation.notice_acts h WHERE h.tenant_id=NEW.tenant_id
     AND h.bundle_id=NEW.bundle_id AND h.act_kind='authorize' AND EXISTS(SELECT 1 FROM activation.notice_acts z
       WHERE z.tenant_id=h.tenant_id AND z.act_kind='revoke' AND z.prior_act_id=h.act_id)) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='REVOKED'; END IF;
   SELECT x.expiry,x.state INTO n FROM spine.notices x WHERE x.tenant_id=NEW.tenant_id AND x.notice_id=b.notice_id;
   IF n.expiry IS NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='EXPIRY_REQUIRED'; END IF;
   IF n.expiry<=clock_timestamp() THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='EXPIRED'; END IF;
   IF n.state NOT IN ('approved','dispatching','notice_active') THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
   SELECT * INTO s FROM activation.source_commitments_v1(NEW.tenant_id,b.notice_id,b.approval_id,NEW.actor_operator_id);
   IF (b.source_epoch,b.global_source_epoch,b.tenant_digest,b.actor_digest,b.notice_digest,b.approval_digest,b.policy_digest,b.case_tokens_digest)
     IS DISTINCT FROM (s.source_epoch,s.global_source_epoch,s.tenant_digest,s.actor_digest,s.notice_digest,s.approval_digest,s.policy_digest,s.case_tokens_digest) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
   IF EXISTS(SELECT 1 FROM spine.send_policy x WHERE x.policy_key='global_send_freeze' AND x.value->'frozen'='true'::jsonb)
     OR EXISTS(SELECT 1 FROM spine.tenant_send_freeze x WHERE x.tenant_id=NEW.tenant_id AND x.frozen) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='FROZEN'; END IF;
   IF EXISTS(SELECT 1 FROM spine.approval_tokens x WHERE x.tenant_id=NEW.tenant_id AND x.approval_id=b.approval_id AND x.kind='case')
     AND NOT EXISTS(SELECT 1 FROM spine.approval_tokens x WHERE x.tenant_id=NEW.tenant_id AND x.approval_id=b.approval_id AND x.kind='case' AND x.revoked_at IS NULL) THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='REVOKED'; END IF;
   IF NEW.act_kind='ratify' THEN
     IF NEW.prior_act_id IS NOT NULL THEN
       RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
   ELSE
     SELECT x.* INTO p FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id AND x.act_id=NEW.prior_act_id;
     IF NOT FOUND OR p.act_kind<>'ratify' OR p.bundle_id IS DISTINCT FROM NEW.bundle_id
       OR p.actor_operator_id IS DISTINCT FROM NEW.actor_operator_id OR p.provenance_class IS DISTINCT FROM 'fixture_declared'
       OR EXISTS(SELECT 1 FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id AND x.act_kind='authorize' AND x.prior_act_id=p.act_id) THEN
       RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
     IF EXISTS(SELECT 1 FROM activation.notice_acts x JOIN activation.notice_bundles y ON (y.tenant_id,y.bundle_id)=(x.tenant_id,x.bundle_id)
       WHERE x.tenant_id=NEW.tenant_id AND x.act_kind='authorize' AND y.notice_id=b.notice_id AND y.approval_id=b.approval_id
       AND y.capability=b.capability AND y.purpose=b.purpose AND NOT EXISTS(SELECT 1 FROM activation.notice_acts z
         WHERE z.tenant_id=x.tenant_id AND z.act_kind='revoke' AND z.prior_act_id=x.act_id)) THEN
       RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
   END IF;
 END IF;
 IF NEW.recorded_at IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 v_request:=sha256(activation.request_bytes_v1(NEW));
 v_previous:=coalesce(c.last_act_digest,decode(repeat('00',32),'hex'));
 IF (NEW.request_digest IS NOT NULL AND NEW.request_digest IS DISTINCT FROM v_request)
   OR (NEW.revision IS NOT NULL AND NEW.revision IS DISTINCT FROM c.authority_revision+1)
   OR (NEW.previous_digest IS NOT NULL AND NEW.previous_digest IS DISTINCT FROM v_previous) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 NEW.request_digest:=v_request; NEW.revision:=c.authority_revision+1; NEW.previous_digest:=v_previous;
 v_time:=clock_timestamp(); NEW.recorded_at:=v_time; v_digest:=sha256(activation.act_bytes_v1(NEW));
 IF NEW.act_digest IS NOT NULL AND NEW.act_digest IS DISTINCT FROM v_digest THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
 NEW.act_digest:=v_digest; RETURN NEW;
END $$;
CREATE FUNCTION activation.act_after_insert() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ BEGIN
 UPDATE activation.campus_control SET authority_revision=NEW.revision,last_act_id=NEW.act_id,last_act_digest=NEW.act_digest
   WHERE tenant_id=NEW.tenant_id;
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
 RETURN NEW; END $$;
CREATE FUNCTION activation.check_deferred_chain() RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER
SET search_path=pg_catalog,pg_temp AS $$ DECLARE c activation.campus_control; a activation.notice_acts; v_count bigint;
BEGIN
 SELECT x.* INTO c FROM activation.campus_control x WHERE x.tenant_id=NEW.tenant_id;
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
 SELECT count(*) INTO v_count FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id;
 SELECT x.* INTO a FROM activation.notice_acts x WHERE x.tenant_id=NEW.tenant_id AND x.revision=c.authority_revision;
 IF NOT FOUND OR v_count<>c.authority_revision OR a.act_id IS DISTINCT FROM c.last_act_id OR a.act_digest IS DISTINCT FROM c.last_act_digest
   OR EXISTS(SELECT 1 FROM activation.notice_acts x LEFT JOIN activation.notice_acts p
     ON p.tenant_id=x.tenant_id AND p.revision=x.revision-1 WHERE x.tenant_id=NEW.tenant_id AND
     (x.expected_revision<>x.revision-1 OR x.previous_digest IS DISTINCT FROM CASE WHEN x.revision=1 THEN decode(repeat('00',32),'hex') ELSE p.act_digest END)) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 RETURN NEW;
END $$;

CREATE FUNCTION activation.read_notice_authority_v1(p_tenant_id uuid,p_notice_id uuid,p_approval_id uuid)
RETURNS TABLE(ok boolean,reason text,tenant_id uuid,notice_id uuid,approval_id uuid,bundle_id uuid,
    authorize_act_id uuid,authority_revision bigint,source_epoch bigint,global_source_epoch bigint,
    bundle_digest bytea,provenance_class text,observed_at timestamptz)
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_tenant uuid; v_observed_at timestamptz; v_reason text;
    c activation.campus_control; b activation.notice_bundles; a activation.notice_acts; s record; n record;
BEGIN
  BEGIN
    BEGIN v_tenant:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
    IF v_tenant IS NULL OR v_tenant IS DISTINCT FROM p_tenant_id
      OR current_setting('transaction_isolation') <> 'read committed' THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
    PERFORM x.epoch FROM activation.global_source_epoch x WHERE x.singleton=1 FOR SHARE;
    IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
    PERFORM x.tenant_id FROM spine.tenants x WHERE x.tenant_id=p_tenant_id FOR SHARE;
    SELECT x.* INTO c FROM activation.campus_control x WHERE x.tenant_id=p_tenant_id FOR SHARE;
    IF NOT FOUND OR NOT EXISTS(SELECT 1 FROM spine.tenants x WHERE x.tenant_id=p_tenant_id AND x.synthetic IS TRUE) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
    -- Observe once after guard waits, not at transaction start or before a wait.
    v_observed_at:=clock_timestamp();
    SELECT x.state,x.expiry,x.approval_id INTO n FROM spine.notices x
      WHERE x.tenant_id=p_tenant_id AND x.notice_id=p_notice_id;
    IF NOT FOUND OR n.approval_id IS DISTINCT FROM p_approval_id THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    IF n.expiry IS NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='EXPIRY_REQUIRED'; END IF;
    IF n.expiry<=v_observed_at THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='EXPIRED'; END IF;
    IF n.state NOT IN ('approved','dispatching','notice_active') THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
    SELECT x.* INTO a FROM activation.notice_acts x JOIN activation.notice_bundles y
      ON (y.tenant_id,y.bundle_id)=(x.tenant_id,x.bundle_id)
      WHERE x.tenant_id=p_tenant_id AND x.act_kind='authorize' AND y.notice_id=p_notice_id
      AND y.approval_id=p_approval_id AND y.capability='notification.delivery' AND y.purpose='wire_entry'
      AND y.scope_kind='notice' AND NOT EXISTS(SELECT 1 FROM activation.notice_acts z
        WHERE z.tenant_id=x.tenant_id AND z.act_kind='revoke' AND z.prior_act_id=x.act_id)
      ORDER BY x.revision DESC LIMIT 1;
    IF NOT FOUND THEN
      IF EXISTS(SELECT 1 FROM activation.notice_acts x JOIN activation.notice_bundles y
        ON (y.tenant_id,y.bundle_id)=(x.tenant_id,x.bundle_id) JOIN activation.notice_acts z
        ON z.tenant_id=x.tenant_id AND z.prior_act_id=x.act_id AND z.act_kind='revoke'
        WHERE x.tenant_id=p_tenant_id AND x.act_kind='authorize' AND y.notice_id=p_notice_id AND y.approval_id=p_approval_id) THEN
        RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='REVOKED'; END IF;
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED';
    END IF;
    SELECT x.* INTO b FROM activation.notice_bundles x WHERE x.tenant_id=p_tenant_id AND x.bundle_id=a.bundle_id;
    IF b.provenance_class IS DISTINCT FROM 'fixture_declared' OR a.provenance_class IS DISTINCT FROM 'fixture_declared'
      OR a.actor_operator_id IS DISTINCT FROM b.actor_operator_id OR NOT EXISTS(SELECT 1 FROM activation.notice_acts r
        WHERE r.tenant_id=p_tenant_id AND r.act_id=a.prior_act_id AND r.act_kind='ratify'
        AND r.bundle_id=b.bundle_id AND r.actor_operator_id=b.actor_operator_id AND r.provenance_class='fixture_declared') THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    SELECT * INTO s FROM activation.source_commitments_v1(p_tenant_id,p_notice_id,p_approval_id,b.actor_operator_id);
    IF (b.source_epoch,b.global_source_epoch,b.tenant_digest,b.actor_digest,b.notice_digest,b.approval_digest,b.policy_digest,b.case_tokens_digest)
      IS DISTINCT FROM (s.source_epoch,s.global_source_epoch,s.tenant_digest,s.actor_digest,s.notice_digest,s.approval_digest,s.policy_digest,s.case_tokens_digest) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
    IF EXISTS(SELECT 1 FROM spine.send_policy x WHERE x.policy_key='global_send_freeze' AND x.value->'frozen'='true'::jsonb)
      OR EXISTS(SELECT 1 FROM spine.tenant_send_freeze x WHERE x.tenant_id=p_tenant_id AND x.frozen) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='FROZEN'; END IF;
    IF EXISTS(SELECT 1 FROM spine.approval_tokens x WHERE x.tenant_id=p_tenant_id AND x.approval_id=p_approval_id AND x.kind='case')
      AND NOT EXISTS(SELECT 1 FROM spine.approval_tokens x WHERE x.tenant_id=p_tenant_id AND x.approval_id=p_approval_id AND x.kind='case' AND x.revoked_at IS NULL) THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='REVOKED'; END IF;
    RETURN QUERY SELECT true,NULL::text,p_tenant_id,p_notice_id,p_approval_id,b.bundle_id,a.act_id,
      c.authority_revision,s.source_epoch,s.global_source_epoch,b.bundle_digest,'fixture_declared'::text,v_observed_at;
  EXCEPTION WHEN SQLSTATE 'P0001' THEN
    GET STACKED DIAGNOSTICS v_reason=PG_EXCEPTION_DETAIL;
    IF SQLERRM <> 'ACT1 refusal' OR v_reason IS NULL OR v_reason NOT IN
      ('MISSING_BINDING','UNAUTHORIZED','STALE_SOURCE','SCOPE_MISMATCH','REVOKED','FROZEN','CONTEXT_INVALID',
       'MALFORMED_SOURCE','REPLAY_MISMATCH','STALE_REVISION','EXPIRY_REQUIRED','EXPIRED') THEN RAISE; END IF;
    IF v_observed_at IS NULL THEN v_observed_at:=clock_timestamp(); END IF;
    RETURN QUERY SELECT false,v_reason,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,
      NULL::bigint,NULL::bigint,NULL::bigint,NULL::bytea,NULL::text,v_observed_at;
  END;
END $$;

-- The only definer entry. Role/context/relation/operation checks precede its
-- epoch-only writes. 'role' is PostgreSQL's protected SET ROLE state, not an
-- app.actor GUC. The actual creator is the activation schema owner at apply.
CREATE FUNCTION activation.invalidate_owned_source() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER
SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_effective oid; v_tenant uuid; v_row_tenant uuid; v_global boolean:=false;
    v_changed boolean:=false; v_role text; v_old jsonb; v_new jsonb;
BEGIN
 IF TG_LEVEL<>'ROW' OR TG_WHEN<>'AFTER' OR TG_OP NOT IN ('INSERT','UPDATE','DELETE')
   OR TG_RELID NOT IN ('spine.tenants'::regclass,'spine.operators'::regclass,'spine.notices'::regclass,
     'spine.approval_tokens'::regclass,'spine.tenant_send_freeze'::regclass,'spine.send_policy'::regclass) THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 v_role:=current_setting('role');
 v_effective:=CASE WHEN v_role='none' THEN session_user::regrole::oid ELSE v_role::regrole::oid END;
 IF v_effective <> 'spine_app'::regrole::oid AND v_effective IS DISTINCT FROM
    (SELECT n.nspowner FROM pg_catalog.pg_namespace n WHERE n.nspname='activation') THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
 BEGIN v_tenant:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
 IF v_tenant IS NULL THEN
   RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
 IF TG_OP<>'INSERT' THEN v_old:=to_jsonb(OLD); END IF;
 IF TG_OP<>'DELETE' THEN v_new:=to_jsonb(NEW); END IF;
 IF TG_RELID='spine.send_policy'::regclass THEN
   v_global:=true;
   IF TG_OP='UPDATE' THEN
     IF (v_old->>'policy_key') NOT IN ('global_send_freeze','blast_radius_cap')
       AND (v_new->>'policy_key') NOT IN ('global_send_freeze','blast_radius_cap') THEN RETURN NEW; END IF;
     IF v_old->'policy_key' IS DISTINCT FROM v_new->'policy_key' THEN
       RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
     v_changed:=(v_old->'value',v_old->'version') IS DISTINCT FROM (v_new->'value',v_new->'version');
   ELSE
     v_changed:=coalesce(v_new->>'policy_key',v_old->>'policy_key') IN ('global_send_freeze','blast_radius_cap');
   END IF;
 ELSE
   v_row_tenant:=coalesce((v_new->>'tenant_id')::uuid,(v_old->>'tenant_id')::uuid);
   IF v_row_tenant IS DISTINCT FROM v_tenant OR (TG_OP='UPDATE' AND v_old->'tenant_id' IS DISTINCT FROM v_new->'tenant_id') THEN
     RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
   IF TG_RELID='spine.tenants'::regclass THEN
     IF TG_OP<>'UPDATE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
     v_changed:=(v_old->'synthetic',v_old->'timezone') IS DISTINCT FROM (v_new->'synthetic',v_new->'timezone');
   ELSIF TG_RELID='spine.operators'::regclass THEN
     v_changed:=TG_OP<>'UPDATE' OR (v_old->'tenant_id',v_old->'operator_id',v_old->'active',v_old->'display_name')
       IS DISTINCT FROM (v_new->'tenant_id',v_new->'operator_id',v_new->'active',v_new->'display_name');
   ELSIF TG_RELID='spine.notices'::regclass THEN
     IF TG_OP<>'UPDATE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='UNAUTHORIZED'; END IF;
     v_changed:=(v_old->'approval_id',v_old->'card_id',v_old->'template_release',v_old->'template_id',v_old->'template_slots',
       v_old->'instruction',v_old->'urgency',v_old->'safety_adjacent',v_old->'harm_correction',v_old->'expiry') IS DISTINCT FROM
       (v_new->'approval_id',v_new->'card_id',v_new->'template_release',v_new->'template_id',v_new->'template_slots',
        v_new->'instruction',v_new->'urgency',v_new->'safety_adjacent',v_new->'harm_correction',v_new->'expiry');
     IF v_old->'state' IS DISTINCT FROM v_new->'state'
       AND (v_old->>'state',v_new->>'state') NOT IN (('approved','dispatching'),('dispatching','notice_active'))
       AND EXISTS(SELECT 1 FROM activation.campus_control x WHERE x.tenant_id=v_tenant) THEN
       -- Conservative source fence for every other state change; never revive.
       v_changed:=true;
     END IF;
   ELSIF TG_RELID='spine.approval_tokens'::regclass THEN
     IF coalesce(v_old->>'kind','')='case' OR coalesce(v_new->>'kind','')='case' THEN
       v_changed:=TG_OP<>'UPDATE' OR (v_old->'tenant_id',v_old->'token_id',v_old->'approval_id',v_old->'kind',v_old->'digest',v_old->'revoked_at')
         IS DISTINCT FROM (v_new->'tenant_id',v_new->'token_id',v_new->'approval_id',v_new->'kind',v_new->'digest',v_new->'revoked_at');
     END IF;
   ELSIF TG_RELID='spine.tenant_send_freeze'::regclass THEN
     v_changed:=TG_OP<>'UPDATE' OR (v_old->'tenant_id',v_old->'frozen',v_old->'version')
       IS DISTINCT FROM (v_new->'tenant_id',v_new->'frozen',v_new->'version');
   END IF;
 END IF;
 IF v_changed THEN
   IF v_global THEN
     UPDATE activation.global_source_epoch SET epoch=epoch+1 WHERE singleton=1;
     IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
   ELSE
     -- Absent control is deliberately not auto-provisioned. Fixture sources may
     -- be prepared before the owner provisions their zero-authority control.
     UPDATE activation.campus_control SET source_epoch=source_epoch+1 WHERE tenant_id=v_tenant;
   END IF;
 END IF;
 IF TG_OP='DELETE' THEN RETURN OLD; END IF; RETURN NEW;
END $$;

CREATE TRIGGER activation_lock_guard_no_update BEFORE UPDATE OF activation_lock_guard ON spine.tenants
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE spine.tenants ENABLE ALWAYS TRIGGER activation_lock_guard_no_update;
CREATE TRIGGER activation_lock_guard_no_update BEFORE UPDATE OF activation_lock_guard ON activation.global_source_epoch
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE activation.global_source_epoch ENABLE ALWAYS TRIGGER activation_lock_guard_no_update;
CREATE TRIGGER activation_lock_guard_no_update BEFORE UPDATE OF activation_lock_guard ON activation.campus_control
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE activation.campus_control ENABLE ALWAYS TRIGGER activation_lock_guard_no_update;
CREATE TRIGGER global_epoch_no_reprovision BEFORE INSERT OR DELETE OR TRUNCATE ON activation.global_source_epoch
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE activation.global_source_epoch ENABLE ALWAYS TRIGGER global_epoch_no_reprovision;
CREATE TRIGGER global_epoch_before_update BEFORE UPDATE ON activation.global_source_epoch
 FOR EACH ROW EXECUTE FUNCTION activation.global_epoch_before_update();
ALTER TABLE activation.global_source_epoch ENABLE ALWAYS TRIGGER global_epoch_before_update;
CREATE TRIGGER control_before_insert BEFORE INSERT ON activation.campus_control
 FOR EACH ROW EXECUTE FUNCTION activation.control_before_insert();
ALTER TABLE activation.campus_control ENABLE ALWAYS TRIGGER control_before_insert;
CREATE TRIGGER control_no_delete BEFORE DELETE OR TRUNCATE ON activation.campus_control
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE activation.campus_control ENABLE ALWAYS TRIGGER control_no_delete;
CREATE TRIGGER control_before_update BEFORE UPDATE ON activation.campus_control
 FOR EACH ROW EXECUTE FUNCTION activation.control_before_update();
ALTER TABLE activation.campus_control ENABLE ALWAYS TRIGGER control_before_update;
CREATE TRIGGER bundles_insert_only BEFORE UPDATE OR DELETE OR TRUNCATE ON activation.notice_bundles
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE activation.notice_bundles ENABLE ALWAYS TRIGGER bundles_insert_only;
CREATE TRIGGER bundle_before_insert BEFORE INSERT ON activation.notice_bundles
 FOR EACH ROW EXECUTE FUNCTION activation.bundle_before_insert();
ALTER TABLE activation.notice_bundles ENABLE ALWAYS TRIGGER bundle_before_insert;
CREATE TRIGGER acts_insert_only BEFORE UPDATE OR DELETE OR TRUNCATE ON activation.notice_acts
 FOR EACH STATEMENT EXECUTE FUNCTION activation.refuse_mutation();
ALTER TABLE activation.notice_acts ENABLE ALWAYS TRIGGER acts_insert_only;
CREATE TRIGGER act_before_insert BEFORE INSERT ON activation.notice_acts
 FOR EACH ROW EXECUTE FUNCTION activation.act_before_insert();
ALTER TABLE activation.notice_acts ENABLE ALWAYS TRIGGER act_before_insert;
CREATE TRIGGER act_after_insert AFTER INSERT ON activation.notice_acts
 FOR EACH ROW EXECUTE FUNCTION activation.act_after_insert();
ALTER TABLE activation.notice_acts ENABLE ALWAYS TRIGGER act_after_insert;
CREATE CONSTRAINT TRIGGER acts_deferred_chain AFTER INSERT ON activation.notice_acts
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION activation.check_deferred_chain();
ALTER TABLE activation.notice_acts ENABLE ALWAYS TRIGGER acts_deferred_chain;
CREATE TRIGGER activation_tenant_source AFTER UPDATE OF synthetic,timezone ON spine.tenants
 FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source();
ALTER TABLE spine.tenants ENABLE ALWAYS TRIGGER activation_tenant_source;
CREATE TRIGGER activation_operator_source AFTER INSERT OR DELETE OR UPDATE OF tenant_id,operator_id,active,display_name ON spine.operators
 FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source();
ALTER TABLE spine.operators ENABLE ALWAYS TRIGGER activation_operator_source;
CREATE TRIGGER activation_notice_source AFTER UPDATE OF approval_id,card_id,template_release,template_id,template_slots,instruction,
 urgency,safety_adjacent,harm_correction,expiry,state ON spine.notices
 FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source();
ALTER TABLE spine.notices ENABLE ALWAYS TRIGGER activation_notice_source;
CREATE TRIGGER activation_case_source AFTER INSERT OR DELETE OR UPDATE OF tenant_id,token_id,approval_id,kind,digest,revoked_at ON spine.approval_tokens
 FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source();
ALTER TABLE spine.approval_tokens ENABLE ALWAYS TRIGGER activation_case_source;
CREATE TRIGGER activation_freeze_source AFTER INSERT OR DELETE OR UPDATE OF tenant_id,frozen,version ON spine.tenant_send_freeze
 FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source();
ALTER TABLE spine.tenant_send_freeze ENABLE ALWAYS TRIGGER activation_freeze_source;
CREATE TRIGGER activation_policy_source AFTER INSERT OR DELETE OR UPDATE OF policy_key,value,version ON spine.send_policy
 FOR EACH ROW EXECUTE FUNCTION activation.invalidate_owned_source();
ALTER TABLE spine.send_policy ENABLE ALWAYS TRIGGER activation_policy_source;

-- Explicit existing-object revokes precede all finite grants. No wildcard grant
-- can accidentally expose a trigger helper or a future object.
REVOKE ALL ON ALL TABLES IN SCHEMA activation FROM PUBLIC,spine_app,spine_activation_registrar,spine_activation_invalidator;
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA activation FROM PUBLIC,spine_app,spine_activation_registrar,spine_activation_invalidator;
GRANT USAGE ON SCHEMA activation,spine TO spine_app,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO spine_app,spine_activation_registrar,spine_activation_invalidator;
GRANT SELECT ON activation.global_source_epoch,activation.campus_control,activation.notice_bundles,activation.notice_acts TO spine_app,spine_activation_registrar;
GRANT SELECT(singleton,epoch) ON activation.global_source_epoch TO spine_activation_invalidator;
GRANT SELECT(tenant_id,source_epoch) ON activation.campus_control TO spine_activation_invalidator;
GRANT UPDATE(activation_lock_guard) ON activation.global_source_epoch TO spine_app,spine_activation_registrar;
GRANT UPDATE(activation_lock_guard) ON activation.campus_control TO spine_app;
GRANT UPDATE(activation_lock_guard,authority_revision,last_act_id,last_act_digest) ON activation.campus_control TO spine_activation_registrar;
GRANT UPDATE(activation_lock_guard) ON spine.tenants TO spine_activation_registrar;
GRANT UPDATE(epoch) ON activation.global_source_epoch TO spine_activation_invalidator;
GRANT UPDATE(source_epoch) ON activation.campus_control TO spine_activation_invalidator;
GRANT INSERT(tenant_id,bundle_id,notice_id,approval_id,actor_operator_id,supersedes_bundle_id) ON activation.notice_bundles TO spine_activation_registrar;
GRANT INSERT(tenant_id,request_id,act_id,bundle_id,act_kind,actor_operator_id,expected_revision,prior_act_id) ON activation.notice_acts TO spine_activation_registrar;
GRANT SELECT(tenant_id,synthetic,timezone) ON spine.tenants TO spine_activation_registrar;
GRANT SELECT(tenant_id,operator_id,active,display_name) ON spine.operators TO spine_activation_registrar;
GRANT SELECT(tenant_id,notice_id,card_id,approval_id,template_release,template_id,template_slots,instruction,urgency,safety_adjacent,harm_correction,expiry,state) ON spine.notices TO spine_activation_registrar;
GRANT SELECT(tenant_id,approval_id,card_id,rendering_hash,artifact) ON spine.approvals TO spine_activation_registrar;
GRANT SELECT(policy_key,value,version) ON spine.send_policy TO spine_activation_registrar;
GRANT SELECT(tenant_id,frozen,version) ON spine.tenant_send_freeze TO spine_activation_registrar;
GRANT SELECT(tenant_id,approval_id,token_id,kind,digest,revoked_at) ON spine.approval_tokens TO spine_activation_registrar;
GRANT EXECUTE ON FUNCTION activation.source_commitments_v1(uuid,uuid,uuid,uuid),activation.read_notice_authority_v1(uuid,uuid,uuid) TO spine_app,spine_activation_registrar;
GRANT EXECUTE ON FUNCTION activation.bundle_bytes_v1(activation.notice_bundles),activation.request_bytes_v1(activation.notice_acts),activation.act_bytes_v1(activation.notice_acts),
 activation.bundle_before_insert(),activation.act_before_insert(),activation.act_after_insert(),activation.control_before_update(),activation.check_deferred_chain(),activation.refuse_mutation() TO spine_activation_registrar;
GRANT EXECUTE ON FUNCTION activation.control_before_update(),activation.global_epoch_before_update(),activation.refuse_mutation() TO spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.refuse_mutation() TO spine_app;
-- Owning the epoch-only hook temporarily needs CREATE and creator membership.
-- They are removed in this transaction; neither runtime principal gains it.
GRANT spine_activation_invalidator TO CURRENT_USER;
GRANT CREATE ON SCHEMA activation TO spine_activation_invalidator;
ALTER FUNCTION activation.invalidate_owned_source() OWNER TO spine_activation_invalidator;
REVOKE CREATE ON SCHEMA activation FROM spine_activation_invalidator;
REVOKE spine_activation_invalidator FROM CURRENT_USER;
REVOKE EXECUTE ON FUNCTION activation.invalidate_owned_source() FROM PUBLIC,spine_app,spine_activation_registrar;
-- Integration slot 0129; the apply harness supplies the actual file hash.
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
