-- UNALLOCATED: complete protected intake + report-family retention + U4.
-- Source-only, T3; no migration number, installed backend or runtime claim.
-- f05c1bc6be77437b03643cf3e9b7aac83a8eb36b is the sole product basis.
-- Caller GUCs select tenancy, never authorize it. No historical backfill.
BEGIN;
CREATE ROLE spine_retention_owner NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB NOREPLICATION;
CREATE ROLE spine_ov1b_owner NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEROLE NOCREATEDB NOREPLICATION;
CREATE SCHEMA retention_private AUTHORIZATION spine_retention_owner;
REVOKE ALL ON SCHEMA retention_private FROM PUBLIC,spine_app;
GRANT USAGE ON SCHEMA spine TO spine_retention_owner,spine_ov1b_owner;
GRANT USAGE ON SCHEMA retention_private TO spine_ov1b_owner;
-- Installation requires qualified superuser and exact private PLPython backend.
CREATE EXTENSION IF NOT EXISTS plpython3u;
-- pgcrypto primitives must already exist at their declared public schema.
DO $install$ BEGIN
 IF to_regprocedure('public.digest(bytea,text)') IS NULL OR
    to_regprocedure('public.gen_random_bytes(integer)') IS NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_DATABASE_FAILURE';
 END IF;
 IF pg_has_role('spine_app','spine_retention_owner','MEMBER') OR
    pg_has_role('spine_app','spine_ov1b_owner','MEMBER') THEN
  RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='RET_ACT_REFUSED';
 END IF;
END $install$;

CREATE TABLE retention_private.principals (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 login_oid oid NOT NULL, actor_ref text NOT NULL,
 purpose text NOT NULL CHECK(purpose IN ('INGRESS','WORKER','OPERATOR')),
 provision_id uuid NOT NULL DEFAULT gen_random_uuid(),
 provisioned_by name NOT NULL DEFAULT SESSION_USER,
 provisioned_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(tenant_id,login_oid,purpose),UNIQUE(tenant_id,provision_id));
-- Empty at install. A qualified installer explicitly seats actual LOGIN roles.
-- No fictional flag, runtime grant or source annotation seats an operator.
CREATE TABLE retention_private.policies (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 policy_id uuid NOT NULL DEFAULT gen_random_uuid(),policy_ref text NOT NULL,
 policy_version bigint NOT NULL CHECK(policy_version>0),
 artifact_sha256 bytea NOT NULL CHECK(octet_length(artifact_sha256)=32),
 artifact jsonb NOT NULL, scope text NOT NULL CHECK(scope='FICTIONAL_ONLY'),selection_context text NOT NULL CHECK(selection_context IN ('FICTIONAL_CAMPUS','FICTIONAL_EXERCISE')),
 lifetime interval NOT NULL CHECK(lifetime>interval '0'),
 activated_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 installed_by name NOT NULL DEFAULT SESSION_USER,
 PRIMARY KEY(tenant_id,policy_id),UNIQUE(tenant_id,policy_ref,policy_version));
CREATE TABLE retention_private.receipts (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),receipt_id uuid NOT NULL DEFAULT gen_random_uuid(),
 first_received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 capture_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),capture_backend integer NOT NULL DEFAULT pg_backend_pid(),
 capturing_login oid NOT NULL,report_id uuid,overflow_id uuid,
 PRIMARY KEY(tenant_id,receipt_id),UNIQUE(tenant_id,report_id),UNIQUE(tenant_id,overflow_id));
-- Native ordinary receipt/report/stage birth facts; no historical backfill.
-- The received staging ID is a birth reference, not a pruning FK.
CREATE TABLE retention_private.ordinary_births (
 tenant_id uuid NOT NULL,report_id uuid NOT NULL,card_id uuid NOT NULL,
 receipt_id uuid NOT NULL,received_staging_id uuid,
 birth_xid xid8 NOT NULL,birth_backend integer NOT NULL,birth_login oid NOT NULL,
 PRIMARY KEY(tenant_id,report_id),UNIQUE(tenant_id,receipt_id),UNIQUE(tenant_id,received_staging_id),
 FOREIGN KEY(tenant_id,report_id) REFERENCES spine.reports(tenant_id,report_id),
 FOREIGN KEY(tenant_id,receipt_id) REFERENCES retention_private.receipts(tenant_id,receipt_id));
ALTER TABLE retention_private.ordinary_births OWNER TO spine_retention_owner;
ALTER TABLE retention_private.ordinary_births ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.ordinary_births FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.ordinary_births TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.ordinary_births FROM PUBLIC,spine_app,spine_ov1b_owner;
CREATE TABLE retention_private.acts (
 tenant_id uuid NOT NULL,act_id uuid NOT NULL DEFAULT gen_random_uuid(),report_id uuid NOT NULL,
 source_version bigint NOT NULL CHECK(source_version>0),operation text NOT NULL
 CHECK(operation IN ('SCOPE','PAUSE','RESUME','HOLD_PLACE','HOLD_LIFT','ERASE','SOURCE_CORRECTION','POLICY_CORRECTION')),
 actor_login oid NOT NULL,actor_ref text NOT NULL,created_at timestamptz NOT NULL DEFAULT clock_timestamp(),owner_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),owner_backend integer NOT NULL DEFAULT pg_backend_pid(),
 scope_kind text CHECK(scope_kind IN ('SINGLE_SEGMENT','INSEPARABLE','UNKNOWN')),
 scope_person text,cause text CHECK(cause IN ('hold','discovery','restore','exit')),
 second_login oid,second_actor_ref text,approved_at timestamptz,
 PRIMARY KEY(tenant_id,act_id),FOREIGN KEY(tenant_id,report_id) REFERENCES spine.reports(tenant_id,report_id),
 CHECK((second_login IS NULL)=(second_actor_ref IS NULL)),CHECK((second_login IS NULL)=(approved_at IS NULL)),
 CHECK(second_login IS NULL OR second_login<>actor_login));
CREATE TABLE retention_private.resolutions (
 tenant_id uuid NOT NULL,resolution_id uuid NOT NULL DEFAULT gen_random_uuid(),
 report_id uuid NOT NULL,source_version bigint NOT NULL CHECK(source_version>0),revision bigint NOT NULL CHECK(revision>0),
 operation text NOT NULL,act_id uuid,receipt_id uuid NOT NULL,policy_id uuid,
 decided_at timestamptz NOT NULL DEFAULT clock_timestamp(),prior_resolution_id uuid,
 staging_id uuid NOT NULL,actor_ref text NOT NULL,PRIMARY KEY(tenant_id,resolution_id),
 FOREIGN KEY(tenant_id,receipt_id) REFERENCES retention_private.receipts(tenant_id,receipt_id),
 FOREIGN KEY(tenant_id,policy_id) REFERENCES retention_private.policies(tenant_id,policy_id),
 FOREIGN KEY(tenant_id,act_id) REFERENCES retention_private.acts(tenant_id,act_id),
 FOREIGN KEY(tenant_id,prior_resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id));
CREATE TABLE retention_private.sources (
 tenant_id uuid NOT NULL,report_id uuid NOT NULL,source_version bigint NOT NULL DEFAULT 1 CHECK(source_version>0),
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0),receipt_id uuid NOT NULL,source_dek_id uuid,card_id uuid NOT NULL,
 person_ref text,policy_id uuid,clock_id uuid,resolution_id uuid NOT NULL,
 scope_act_id uuid,erasure_resolution_id uuid,projection_at timestamptz,
 projected_deadline timestamptz,projection_paused boolean NOT NULL DEFAULT false,
 authority_state text NOT NULL CHECK(authority_state IN ('QUALIFIED','UNOBSERVABLE')),
 erasure_state text NOT NULL DEFAULT 'LIVE' CHECK(erasure_state IN ('LIVE','LAWFULLY_CLOCK_ERASED','LAWFULLY_OTHER_ERASED')),
 PRIMARY KEY(tenant_id,report_id),
 FOREIGN KEY(tenant_id,report_id) REFERENCES spine.reports(tenant_id,report_id),
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
 FOREIGN KEY(tenant_id,receipt_id) REFERENCES retention_private.receipts(tenant_id,receipt_id),
 FOREIGN KEY(tenant_id,resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id),
 FOREIGN KEY(tenant_id,policy_id) REFERENCES retention_private.policies(tenant_id,policy_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id),
 FOREIGN KEY(tenant_id,scope_act_id) REFERENCES retention_private.acts(tenant_id,act_id),
 FOREIGN KEY(tenant_id,erasure_resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id));
CREATE TABLE retention_private.versions (
 tenant_id uuid NOT NULL,report_id uuid NOT NULL,source_version bigint NOT NULL,
 receipt_id uuid NOT NULL,source_dek_id uuid,scope_act_id uuid,resolution_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,report_id,source_version),
 FOREIGN KEY(tenant_id,report_id) REFERENCES retention_private.sources(tenant_id,report_id),
 FOREIGN KEY(tenant_id,receipt_id) REFERENCES retention_private.receipts(tenant_id,receipt_id),
 FOREIGN KEY(tenant_id,resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id));
CREATE TABLE retention_private.intervals (
 tenant_id uuid NOT NULL,report_id uuid NOT NULL,pause_id uuid NOT NULL,
 act_id uuid NOT NULL,cause text NOT NULL CHECK(cause IN ('hold','discovery','restore','exit')),
 started_at timestamptz NOT NULL,ended_at timestamptz,tolling boolean NOT NULL,
 hold_id uuid,resume_act_id uuid,
 PRIMARY KEY(tenant_id,pause_id),UNIQUE(tenant_id,act_id),
 FOREIGN KEY(tenant_id,report_id) REFERENCES retention_private.sources(tenant_id,report_id),
 FOREIGN KEY(tenant_id,act_id) REFERENCES retention_private.acts(tenant_id,act_id),
 FOREIGN KEY(tenant_id,resume_act_id) REFERENCES retention_private.acts(tenant_id,act_id),
 CHECK(ended_at IS NULL OR ended_at>=started_at));
CREATE TABLE retention_private.attempts (
 tenant_id uuid NOT NULL,attempt_id uuid NOT NULL DEFAULT gen_random_uuid(),act_id uuid NOT NULL,
 report_id uuid NOT NULL,source_version bigint NOT NULL,revision bigint NOT NULL,
 status text NOT NULL CHECK(status IN ('READY','PREPARED','APPLIED')),
 resolution_id uuid,staging_id uuid,prepared_at timestamptz,
 PRIMARY KEY(tenant_id,attempt_id),UNIQUE(tenant_id,act_id),
 FOREIGN KEY(tenant_id,report_id) REFERENCES retention_private.sources(tenant_id,report_id),
 FOREIGN KEY(tenant_id,act_id) REFERENCES retention_private.acts(tenant_id,act_id),
 FOREIGN KEY(tenant_id,resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id),
 CHECK((status='READY' AND resolution_id IS NULL AND staging_id IS NULL AND prepared_at IS NULL)
 OR(status IN ('PREPARED','APPLIED') AND resolution_id IS NOT NULL AND staging_id IS NOT NULL AND prepared_at IS NOT NULL)));
CREATE TABLE spine.report_content_eligibility (
 tenant_id uuid NOT NULL,report_id uuid NOT NULL,source_dek_id uuid,source_receipt_id uuid NOT NULL,
 source_version bigint NOT NULL CHECK(source_version>0),resolution_id uuid NOT NULL,
 policy_ref text,clock_anchor_at timestamptz NOT NULL,effective_deadline timestamptz,
 clock_state text NOT NULL CHECK(clock_state IN ('RUNNING','PAUSED_LAWFULLY','EXPIRED','UNOBSERVABLE')),
 hold_state text NOT NULL CHECK(hold_state IN ('NONE','ACTIVE','UNOBSERVABLE')),
 hold_resolution_id uuid,erasure_state text NOT NULL,erasure_resolution_id uuid,
 revision bigint NOT NULL CHECK(revision>0),clock_id uuid,pause_id uuid,
 PRIMARY KEY(tenant_id,report_id),
 FOREIGN KEY(tenant_id,report_id) REFERENCES retention_private.sources(tenant_id,report_id),
 FOREIGN KEY(tenant_id,source_receipt_id) REFERENCES retention_private.receipts(tenant_id,receipt_id),
 FOREIGN KEY(tenant_id,resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id));
CREATE TABLE spine.overflow_transfers (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),overflow_id uuid NOT NULL,claim_id uuid NOT NULL DEFAULT gen_random_uuid(),
 owner_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),owner_backend_pid integer NOT NULL DEFAULT pg_backend_pid(),
 created_at timestamptz NOT NULL DEFAULT clock_timestamp(),binding_version smallint NOT NULL DEFAULT 2 CHECK(binding_version=2),
 state text NOT NULL CHECK(state IN ('CLAIMED','CARD_READY','ENVELOPE_READY','REPORT_READY','RECEIVED_READY','FINISHED_REPORT','FINISHED_DEAD_LETTER')),
 card_id uuid,dek_id uuid,report_id uuid,received_staging_id uuid,quarantine_id uuid,
 PRIMARY KEY(tenant_id,overflow_id),UNIQUE(claim_id),UNIQUE(tenant_id,claim_id),
 CHECK((state='CLAIMED' AND card_id IS NULL AND dek_id IS NULL AND report_id IS NULL AND received_staging_id IS NULL AND quarantine_id IS NULL)
 OR(state='CARD_READY' AND card_id IS NOT NULL AND dek_id IS NULL AND report_id IS NULL AND received_staging_id IS NULL AND quarantine_id IS NULL)
 OR(state='ENVELOPE_READY' AND card_id IS NOT NULL AND dek_id IS NOT NULL AND report_id IS NULL AND received_staging_id IS NULL AND quarantine_id IS NULL)
 OR(state='REPORT_READY' AND card_id IS NOT NULL AND dek_id IS NOT NULL AND report_id IS NOT NULL AND received_staging_id IS NULL AND quarantine_id IS NULL)
 OR(state IN ('RECEIVED_READY','FINISHED_REPORT') AND card_id IS NOT NULL AND dek_id IS NOT NULL AND report_id IS NOT NULL AND received_staging_id IS NOT NULL AND quarantine_id IS NULL)
 OR(state='FINISHED_DEAD_LETTER' AND card_id IS NULL AND dek_id IS NULL AND report_id IS NULL AND received_staging_id IS NULL AND quarantine_id IS NOT NULL)));
ALTER TABLE spine.intake_overflow ADD COLUMN completed_claim_id uuid,ADD COLUMN binding_version smallint,ADD COLUMN source_receipt_id uuid,ADD COLUMN report_id uuid; -- ponytail: column only; OV-1's 0129:90-97 (985fec626) adds it with the FK to spine.reports and the CHECK; reconcile with OV-1 if either lands on main
ALTER TABLE spine.cards ADD COLUMN overflow_claim_id uuid,ADD COLUMN overflow_binding_version smallint,ADD CONSTRAINT cards_ov_pair CHECK((overflow_claim_id IS NULL AND overflow_binding_version IS NULL) OR(overflow_claim_id IS NOT NULL AND overflow_binding_version=2)),ADD CONSTRAINT cards_ov_claim_fk FOREIGN KEY(tenant_id,overflow_claim_id) REFERENCES spine.overflow_transfers(tenant_id,claim_id);
ALTER TABLE spine.dek_registry ADD COLUMN overflow_claim_id uuid,ADD COLUMN overflow_binding_version smallint,ADD CONSTRAINT dek_registry_ov_pair CHECK((overflow_claim_id IS NULL AND overflow_binding_version IS NULL) OR(overflow_claim_id IS NOT NULL AND overflow_binding_version=2)),ADD CONSTRAINT dek_registry_ov_claim_fk FOREIGN KEY(tenant_id,overflow_claim_id) REFERENCES spine.overflow_transfers(tenant_id,claim_id);
ALTER TABLE spine.reports ADD COLUMN overflow_claim_id uuid,ADD COLUMN overflow_binding_version smallint,ADD CONSTRAINT reports_ov_pair CHECK((overflow_claim_id IS NULL AND overflow_binding_version IS NULL) OR(overflow_claim_id IS NOT NULL AND overflow_binding_version=2)),ADD CONSTRAINT reports_ov_claim_fk FOREIGN KEY(tenant_id,overflow_claim_id) REFERENCES spine.overflow_transfers(tenant_id,claim_id);
ALTER TABLE spine.event_staging ADD COLUMN overflow_claim_id uuid,ADD COLUMN overflow_binding_version smallint,ADD CONSTRAINT event_staging_ov_pair CHECK((overflow_claim_id IS NULL AND overflow_binding_version IS NULL) OR(overflow_claim_id IS NOT NULL AND overflow_binding_version=2)),ADD CONSTRAINT event_staging_ov_claim_fk FOREIGN KEY(tenant_id,overflow_claim_id) REFERENCES spine.overflow_transfers(tenant_id,claim_id);
ALTER TABLE spine.staging_quarantine ADD COLUMN overflow_claim_id uuid,ADD COLUMN overflow_binding_version smallint,ADD CONSTRAINT staging_quarantine_ov_pair CHECK((overflow_claim_id IS NULL AND overflow_binding_version IS NULL) OR(overflow_claim_id IS NOT NULL AND overflow_binding_version=2)),ADD CONSTRAINT staging_quarantine_ov_claim_fk FOREIGN KEY(tenant_id,overflow_claim_id) REFERENCES spine.overflow_transfers(tenant_id,claim_id);
ALTER TABLE spine.ai_prose ADD COLUMN overflow_claim_id uuid,ADD COLUMN overflow_binding_version smallint,ADD CONSTRAINT ai_prose_ov_pair CHECK((overflow_claim_id IS NULL AND overflow_binding_version IS NULL) OR(overflow_claim_id IS NOT NULL AND overflow_binding_version=2)),ADD CONSTRAINT ai_prose_ov_claim_fk FOREIGN KEY(tenant_id,overflow_claim_id) REFERENCES spine.overflow_transfers(tenant_id,claim_id);
ALTER TABLE retention_private.principals OWNER TO spine_retention_owner;
ALTER TABLE retention_private.principals ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.principals FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.principals TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.principals FROM PUBLIC,spine_app;
ALTER TABLE retention_private.policies OWNER TO spine_retention_owner;
ALTER TABLE retention_private.policies ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.policies FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.policies TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.policies FROM PUBLIC,spine_app;
ALTER TABLE retention_private.receipts OWNER TO spine_retention_owner;
ALTER TABLE retention_private.receipts ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.receipts FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.receipts TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.receipts FROM PUBLIC,spine_app;
ALTER TABLE retention_private.acts OWNER TO spine_retention_owner;
ALTER TABLE retention_private.acts ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.acts FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.acts TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.acts FROM PUBLIC,spine_app;
ALTER TABLE retention_private.resolutions OWNER TO spine_retention_owner;
ALTER TABLE retention_private.resolutions ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.resolutions FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.resolutions TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.resolutions FROM PUBLIC,spine_app;
ALTER TABLE retention_private.sources OWNER TO spine_retention_owner;
ALTER TABLE retention_private.sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.sources FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.sources TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.sources FROM PUBLIC,spine_app;
ALTER TABLE retention_private.versions OWNER TO spine_retention_owner;
ALTER TABLE retention_private.versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.versions FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.versions TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.versions FROM PUBLIC,spine_app;
ALTER TABLE retention_private.intervals OWNER TO spine_retention_owner;
ALTER TABLE retention_private.intervals ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.intervals FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.intervals TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.intervals FROM PUBLIC,spine_app;
ALTER TABLE retention_private.attempts OWNER TO spine_retention_owner;
ALTER TABLE retention_private.attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.attempts TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.attempts FROM PUBLIC,spine_app;
ALTER TABLE spine.overflow_transfers OWNER TO spine_ov1b_owner;
ALTER TABLE spine.overflow_transfers ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.overflow_transfers FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.overflow_transfers USING(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.overflow_transfers FROM PUBLIC,spine_app;
ALTER TABLE spine.report_content_eligibility OWNER TO spine_retention_owner;
ALTER TABLE spine.report_content_eligibility ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.report_content_eligibility FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.report_content_eligibility USING(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.report_content_eligibility FROM PUBLIC,spine_app;

GRANT SELECT,INSERT,UPDATE ON spine.report_content_eligibility TO spine_retention_owner;
GRANT SELECT ON spine.tenants,spine.cards,spine.reports,spine.dek_registry,spine.retention_clocks,spine.retention_pauses,spine.legal_holds,spine.event_staging,spine.ai_prose,spine.ai_runs,spine.intake_overflow,spine.overflow_transfers TO spine_retention_owner;
GRANT INSERT,UPDATE ON spine.retention_clocks,spine.retention_pauses,spine.legal_holds TO spine_retention_owner;
GRANT INSERT ON spine.event_staging TO spine_retention_owner;
GRANT UPDATE(content_text) ON spine.reports TO spine_retention_owner;
GRANT UPDATE(prose) ON spine.ai_prose TO spine_retention_owner;
GRANT UPDATE(wrapped_dek,shredded_at) ON spine.dek_registry TO spine_retention_owner;
GRANT SELECT,INSERT,UPDATE ON spine.overflow_transfers TO spine_ov1b_owner;
GRANT SELECT ON spine.tenants,spine.intake_overflow,spine.cards,spine.reports,spine.dek_registry,spine.event_staging,spine.staging_quarantine,spine.ai_runs,spine.ai_prose TO spine_ov1b_owner;
GRANT INSERT ON spine.cards,spine.reports,spine.dek_registry,spine.event_staging,spine.staging_quarantine,spine.ai_runs,spine.ai_prose TO spine_ov1b_owner;
GRANT UPDATE(payload,drained_at,report_id,completed_claim_id,binding_version,source_receipt_id,enqueued_at) ON spine.intake_overflow TO spine_ov1b_owner;
GRANT UPDATE(content_text) ON spine.reports TO spine_ov1b_owner;
GRANT UPDATE(prose) ON spine.ai_prose TO spine_ov1b_owner;
GRANT UPDATE(wrapped_dek,shredded_at) ON spine.dek_registry TO spine_ov1b_owner;
GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA spine TO spine_retention_owner,spine_ov1b_owner;

CREATE FUNCTION retention_private.auth(p_tenant uuid,p_purpose text) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; r record;v_actor text;
BEGIN
 SELECT * INTO r FROM pg_catalog.pg_roles WHERE rolname=SESSION_USER;
 IF r.oid IS NULL OR NOT r.rolcanlogin OR r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb OR
 pg_has_role(r.oid,'spine_retention_owner','MEMBER') OR pg_has_role(r.oid,'spine_ov1b_owner','MEMBER') OR
 p_tenant IS DISTINCT FROM spine.current_tenant() THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_TENANT_REFUSED';END IF;
 SELECT actor_ref INTO v_actor FROM retention_private.principals
 WHERE tenant_id=p_tenant AND login_oid=r.oid AND purpose=p_purpose;
 IF v_actor IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 RETURN v_actor;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.provision_retention_principal(p_tenant uuid,p_login name,p_actor text,p_purpose text) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; r record;v_id uuid;
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname=SESSION_USER AND rolsuper) THEN
 RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='RET_ACT_REFUSED';END IF;
 SELECT * INTO r FROM pg_roles WHERE rolname=p_login;
 IF NOT FOUND OR NOT r.rolcanlogin OR r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb
 OR pg_has_role(r.oid,'spine_retention_owner','MEMBER') OR pg_has_role(r.oid,'spine_ov1b_owner','MEMBER')
 OR p_actor IS NULL OR btrim(p_actor)='' OR p_purpose NOT IN ('INGRESS','WORKER','OPERATOR') THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 INSERT INTO retention_private.principals(tenant_id,login_oid,actor_ref,purpose)
 VALUES(p_tenant,r.oid,p_actor,p_purpose) RETURNING provision_id INTO v_id;RETURN v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.capture_report_receipt(p_tenant uuid) RETURNS TABLE(receipt_id uuid,first_received_at timestamptz)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 PERFORM retention_private.auth(p_tenant,'INGRESS');
 RETURN QUERY INSERT INTO retention_private.receipts(tenant_id,capturing_login)
 VALUES(p_tenant,(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER)) RETURNING receipts.receipt_id,receipts.first_received_at;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.lock_source(p_tenant uuid,p_report uuid) RETURNS retention_private.sources
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;c uuid;cl uuid;
BEGIN
 SELECT r.card_id,r.overflow_claim_id INTO c,cl FROM spine.reports r WHERE r.tenant_id=p_tenant AND r.report_id=p_report;
 IF c IS NULL THEN RETURN NULL;END IF;
 IF cl IS NOT NULL THEN PERFORM 1 FROM spine.overflow_transfers WHERE tenant_id=p_tenant AND claim_id=cl FOR UPDATE;END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=p_tenant AND card_id=c FOR UPDATE;
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=p_tenant AND report_id=p_report FOR UPDATE;
 RETURN s;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.immutable() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;

-- Fixed backend pure input correspondence, using the same Python predicates
-- as the admitted producer. Backend/stdlib pairing remains U5 qualification.
CREATE FUNCTION retention_private.input_defect(p_text text) RETURNS text
LANGUAGE plpython3u IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $py$
import json
from datetime import datetime
p=json.loads(p_text)
if not isinstance(p,dict): return 'OV_INPUT_PAYLOAD_OBJECT'
for k in ('source_channel','verification_tier','content_text','provenance'):
    if k not in p:return 'OV_INPUT_REQUIRED_FIELD'
v=p['source_channel']
if isinstance(v,(dict,list)):return 'OV_INPUT_SOURCE_CHANNEL_UNHASHABLE'
if v not in {'member_web','operator_console','coordinator_relay','campus_email','outage_page','perception_self_report','member_sms'}:return 'OV_INPUT_SOURCE_CHANNEL'
v=p['verification_tier']
if isinstance(v,(dict,list)):return 'OV_INPUT_VERIFICATION_TIER_UNHASHABLE'
if v not in {'authenticated_member','operator','coordinator_relay','email_domain_verified','unverified'}:return 'OV_INPUT_VERIFICATION_TIER'
v=p['content_text']
if not isinstance(v,str) or not any(c.isprintable() and not c.isspace() for c in v):return 'OV_INPUT_CONTENT'
v=p['provenance']
if not isinstance(v,dict):return 'OV_INPUT_PROVENANCE_OBJECT'
if 'source' not in v:return 'OV_INPUT_PROVENANCE_SOURCE'
if 'chain' not in v:return 'OV_INPUT_PROVENANCE_CHAIN'
v=p.get('occurred_at')
if v is not None:
    if not isinstance(v,str):return 'OV_INPUT_OCCURRED_TYPE'
    try:datetime.fromisoformat(v)
    except ValueError:return 'OV_INPUT_OCCURRED_ISO'
return None
$py$;
CREATE FUNCTION retention_private.reporter(p_text text) RETURNS text
LANGUAGE plpython3u IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $py$
import json
p=json.loads(p_text)
v=p.get('reporter_ref') or ''
if not isinstance(v,str):plpy.error('OV_BINDING_REFUSED',sqlstate='23514')
v=v.strip()
return v if any(c.isprintable() and not c.isspace() for c in v) else None
$py$;
CREATE FUNCTION retention_private.ingress_auth(p_tenant uuid) RETURNS text
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; r record;a text;
BEGIN
 SELECT * INTO r FROM pg_roles WHERE rolname=SESSION_USER;
 IF r.oid IS NULL OR NOT r.rolcanlogin OR r.rolsuper OR r.rolbypassrls OR r.rolcreaterole OR r.rolcreatedb OR
 pg_has_role(r.oid,'spine_retention_owner','MEMBER') OR pg_has_role(r.oid,'spine_ov1b_owner','MEMBER') OR
 p_tenant IS DISTINCT FROM spine.current_tenant() THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_TENANT_REFUSED';END IF;
 SELECT actor_ref INTO a FROM retention_private.principals WHERE tenant_id=p_tenant AND login_oid=r.oid
 AND purpose IN ('INGRESS','WORKER') ORDER BY purpose LIMIT 1;
 IF a IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_TENANT_REFUSED';END IF;RETURN a;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.owned_claim(p_claim uuid,p_state text) RETURNS spine.overflow_transfers
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; tr spine.overflow_transfers;q spine.intake_overflow;
BEGIN
 SELECT * INTO tr FROM spine.overflow_transfers WHERE claim_id=p_claim AND tenant_id=spine.current_tenant();
 IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 PERFORM retention_private.ingress_auth(tr.tenant_id);
 SELECT * INTO STRICT q FROM spine.intake_overflow WHERE tenant_id=tr.tenant_id AND overflow_id=tr.overflow_id FOR UPDATE;
 SELECT * INTO STRICT tr FROM spine.overflow_transfers WHERE tenant_id=tr.tenant_id AND claim_id=p_claim FOR UPDATE;
 IF tr.owner_xid<>pg_current_xact_id() OR tr.owner_backend_pid<>pg_backend_pid() OR tr.state<>p_state OR
 q.drained_at IS NOT NULL OR q.report_id IS NOT NULL OR q.completed_claim_id IS NOT NULL OR q.binding_version<>2 THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_STATE_INVALID';END IF;RETURN tr;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.queue_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; r retention_private.receipts;tr spine.overflow_transfers;
BEGIN
 IF TG_OP IN ('TRUNCATE','DELETE') THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF TG_OP='INSERT' THEN
  PERFORM retention_private.ingress_auth(NEW.tenant_id);
  SELECT * INTO r FROM retention_private.receipts WHERE tenant_id=NEW.tenant_id AND receipt_id=NEW.source_receipt_id FOR UPDATE;
  IF r.receipt_id IS NULL OR r.capture_xid<>pg_current_xact_id() OR r.capture_backend<>pg_backend_pid() OR
   r.capturing_login<>(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) OR r.report_id IS NOT NULL OR r.overflow_id IS NOT NULL
   OR NEW.drained_at IS NOT NULL OR NEW.report_id IS NOT NULL OR NEW.completed_claim_id IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  NEW.enqueued_at:=r.first_received_at;NEW.binding_version:=2;
  UPDATE retention_private.receipts SET overflow_id=NEW.overflow_id WHERE tenant_id=NEW.tenant_id AND receipt_id=r.receipt_id;
  RETURN NEW;
 END IF;
 IF OLD.drained_at IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 -- source_channel is GENERATED from payload; PostgreSQL computes it after
 -- BEFORE triggers. Compare the bound payload, not NEW's not-yet-derived cell.
 IF NEW.drained_at IS NOT NULL THEN
  SELECT * INTO tr FROM spine.overflow_transfers WHERE tenant_id=OLD.tenant_id AND overflow_id=OLD.overflow_id;
  IF tr.claim_id IS NULL OR tr.owner_xid<>pg_current_xact_id() OR tr.owner_backend_pid<>pg_backend_pid() OR
   tr.state NOT IN ('FINISHED_REPORT','FINISHED_DEAD_LETTER') OR NEW.completed_claim_id IS DISTINCT FROM tr.claim_id OR
   NEW.report_id IS DISTINCT FROM tr.report_id OR NEW.payload IS DISTINCT FROM '{}'::jsonb OR NEW.binding_version IS DISTINCT FROM 2::smallint OR
   (to_jsonb(NEW)-ARRAY['payload','drained_at','report_id','completed_claim_id','source_channel']) IS DISTINCT FROM
   (to_jsonb(OLD)-ARRAY['payload','drained_at','report_id','completed_claim_id','source_channel']) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 ELSE
  IF (to_jsonb(NEW)-ARRAY['render_ack_at','render_ack_by','not_before','source_channel']) IS DISTINCT FROM
     (to_jsonb(OLD)-ARRAY['render_ack_at','render_ack_by','not_before','source_channel']) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  -- Incumbent EM2 deferral only postpones an ACTIVE row. It cannot rewrite
  -- claimed input: owned_claim's same-tx queue lock excludes this update.
  IF NEW.not_before IS DISTINCT FROM OLD.not_before THEN
   PERFORM retention_private.auth(OLD.tenant_id,'WORKER');
   IF NEW.not_before IS NULL OR NEW.not_before<clock_timestamp() OR (OLD.not_before IS NOT NULL AND NEW.not_before<OLD.not_before)
   OR EXISTS(SELECT 1 FROM spine.overflow_transfers WHERE tenant_id=OLD.tenant_id AND overflow_id=OLD.overflow_id) THEN
    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  END IF;
 END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ov_queue_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.intake_overflow FOR EACH ROW EXECUTE FUNCTION retention_private.queue_guard();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER ov_queue_guard;
CREATE TRIGGER ov_queue_truncate BEFORE TRUNCATE ON spine.intake_overflow FOR EACH STATEMENT EXECUTE FUNCTION retention_private.queue_guard();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER ov_queue_truncate;

CREATE FUNCTION retention_private.origin_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; o jsonb;n jsonb;cl uuid;
BEGIN
 IF TG_OP='INSERT' THEN
  IF NEW.overflow_claim_id IS NOT NULL AND current_user<>'spine_ov1b_owner' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  IF TG_TABLE_NAME IN ('dek_registry','reports','ai_prose') AND current_user<>'spine_ov1b_owner' AND EXISTS(
   SELECT 1 FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND overflow_claim_id IS NOT NULL) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  RETURN NEW;
 END IF;
 IF TG_OP='DELETE' THEN
  IF OLD.overflow_claim_id IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='FINAL';END IF;RETURN OLD;
 END IF;
 IF NEW.overflow_claim_id IS DISTINCT FROM OLD.overflow_claim_id OR NEW.overflow_binding_version IS DISTINCT FROM OLD.overflow_binding_version THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 IF OLD.overflow_claim_id IS NOT NULL THEN
  o:=to_jsonb(OLD);n:=to_jsonb(NEW);
  IF TG_TABLE_NAME='cards' THEN
   IF (n-ARRAY['base','resolve','protect','overlay','prior_terminal','stale_pending','updated_at','card_landed_at','living_delta_digest','living_delta_parked']) IS DISTINCT FROM
      (o-ARRAY['base','resolve','protect','overlay','prior_terminal','stale_pending','updated_at','card_landed_at','living_delta_digest','living_delta_parked']) THEN
    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  ELSIF TG_TABLE_NAME='event_staging' THEN
   IF (n-'folded') IS DISTINCT FROM (o-'folded') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  ELSIF TG_TABLE_NAME='staging_quarantine' THEN
   IF (n-ARRAY['paged_at','reconciled_at','reconciled_by','reconciled_reason']) IS DISTINCT FROM
      (o-ARRAY['paged_at','reconciled_at','reconciled_by','reconciled_reason']) THEN
    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  ELSIF TG_TABLE_NAME='reports' THEN
   IF (n-ARRAY['shield_level','content_text']) IS DISTINCT FROM (o-ARRAY['shield_level','content_text']) OR
     (NEW.content_text IS DISTINCT FROM OLD.content_text AND current_user NOT IN ('spine_retention_owner','spine_ov1b_owner')) THEN
    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  ELSIF current_user NOT IN ('spine_retention_owner','spine_ov1b_owner') THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';
  ELSIF TG_TABLE_NAME='dek_registry' AND (n-ARRAY['wrapped_dek','shredded_at']) IS DISTINCT FROM (o-ARRAY['wrapped_dek','shredded_at']) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';
  ELSIF TG_TABLE_NAME='ai_prose' AND (n-'prose') IS DISTINCT FROM (o-'prose') THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';
  END IF;
 END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER cards_ov_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.cards FOR EACH ROW EXECUTE FUNCTION retention_private.origin_guard();
ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER cards_ov_guard;
CREATE TRIGGER dek_registry_ov_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.dek_registry FOR EACH ROW EXECUTE FUNCTION retention_private.origin_guard();
ALTER TABLE spine.dek_registry ENABLE ALWAYS TRIGGER dek_registry_ov_guard;
CREATE TRIGGER reports_ov_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.reports FOR EACH ROW EXECUTE FUNCTION retention_private.origin_guard();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER reports_ov_guard;
CREATE TRIGGER event_staging_ov_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION retention_private.origin_guard();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER event_staging_ov_guard;
CREATE TRIGGER staging_quarantine_ov_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.staging_quarantine FOR EACH ROW EXECUTE FUNCTION retention_private.origin_guard();
ALTER TABLE spine.staging_quarantine ENABLE ALWAYS TRIGGER staging_quarantine_ov_guard;
CREATE TRIGGER ai_prose_ov_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.ai_prose FOR EACH ROW EXECUTE FUNCTION retention_private.origin_guard();
ALTER TABLE spine.ai_prose ENABLE ALWAYS TRIGGER ai_prose_ov_guard;

CREATE FUNCTION retention_private.transfer_commit() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; tr spine.overflow_transfers;q spine.intake_overflow;r spine.reports;k spine.dek_registry;e spine.event_staging;z spine.staging_quarantine;
BEGIN
 SELECT * INTO tr FROM spine.overflow_transfers WHERE tenant_id=NEW.tenant_id AND claim_id=NEW.claim_id;
 IF tr.state NOT IN ('FINISHED_REPORT','FINISHED_DEAD_LETTER') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_STATE_INVALID';END IF;
 SELECT * INTO q FROM spine.intake_overflow WHERE tenant_id=tr.tenant_id AND overflow_id=tr.overflow_id;
 IF q.overflow_id IS NULL OR q.completed_claim_id IS DISTINCT FROM tr.claim_id OR q.binding_version<>2 OR q.drained_at IS NULL OR q.payload<>'{}'::jsonb OR
 q.report_id IS DISTINCT FROM tr.report_id OR tr.owner_xid<>pg_current_xact_id() OR tr.owner_backend_pid<>pg_backend_pid() THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 IF tr.state='FINISHED_REPORT' THEN
  SELECT * INTO r FROM spine.reports WHERE tenant_id=tr.tenant_id AND report_id=tr.report_id;
  SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=tr.tenant_id AND dek_id=tr.dek_id;
  SELECT * INTO e FROM spine.event_staging WHERE tenant_id=tr.tenant_id AND staging_id=tr.received_staging_id;
  IF NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=tr.tenant_id AND card_id=tr.card_id AND overflow_claim_id=tr.claim_id AND overflow_binding_version=2) OR
  r.report_id IS NULL OR r.card_id<>tr.card_id OR r.overflow_claim_id IS DISTINCT FROM tr.claim_id OR r.overflow_binding_version<>2 OR
  k.dek_id IS NULL OR k.card_id<>tr.card_id OR k.data_class<>'report_content' OR k.person_ref<>coalesce(r.reporter_ref,'anonymous') OR k.overflow_claim_id IS DISTINCT FROM tr.claim_id OR k.overflow_binding_version<>2 OR k.shredded_at IS NOT NULL OR octet_length(k.wrapped_dek)<>32 OR k.salt_commitment IS DISTINCT FROM public.digest(k.wrapped_dek,'sha256') OR
  e.staging_id IS NULL OR e.literal<>'report.received' OR e.card_id<>tr.card_id OR e.overflow_claim_id IS DISTINCT FROM tr.claim_id OR e.overflow_binding_version<>2 OR
  e.payload->'content_commitment' IS DISTINCT FROM jsonb_build_object('alg','sha256-salted-v1','hex',encode(public.digest(k.wrapped_dek||convert_to(r.content_text,'UTF8'),'sha256'),'hex'),'dek_ref',k.dek_id) OR
  NOT EXISTS(SELECT 1 FROM retention_private.sources WHERE tenant_id=tr.tenant_id AND report_id=tr.report_id AND source_dek_id=tr.dek_id AND receipt_id=q.source_receipt_id)
  THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 ELSE
  SELECT * INTO z FROM spine.staging_quarantine WHERE tenant_id=tr.tenant_id AND quarantine_id=tr.quarantine_id;
  IF z.quarantine_id IS NULL OR z.overflow_claim_id IS DISTINCT FROM tr.claim_id OR z.overflow_binding_version<>2 OR
  z.staging_row->>'overflow_id' IS DISTINCT FROM tr.overflow_id::text THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 END IF;RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE CONSTRAINT TRIGGER ov_transfer_commit AFTER INSERT OR UPDATE ON spine.overflow_transfers
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.transfer_commit();
ALTER TABLE spine.overflow_transfers ENABLE ALWAYS TRIGGER ov_transfer_commit;
CREATE FUNCTION spine.claim_overflow(p_tenant uuid,p_channel text) RETURNS TABLE(status text, claim_id uuid, tenant_id uuid, overflow_id uuid, payload jsonb, priority text, enqueued_at timestamptz, not_before timestamptz, source_channel text, outcome_tenant_id uuid, outcome_overflow_id uuid, outcome_claim_id uuid, outcome_binding_version smallint, outcome_kind text, outcome_card_id uuid, outcome_dek_id uuid, outcome_report_id uuid, outcome_received_staging_id uuid, outcome_quarantine_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_q spine.intake_overflow;v_tr spine.overflow_transfers;
BEGIN
 PERFORM retention_private.ingress_auth(p_tenant);
 SELECT * INTO v_q FROM spine.intake_overflow q WHERE q.tenant_id=p_tenant AND q.drained_at IS NULL AND q.binding_version=2 AND q.source_channel=p_channel AND (q.not_before IS NULL OR q.not_before<=now())
 ORDER BY array_position(ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[],q.priority),q.enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED;
 IF NOT FOUND THEN RETURN QUERY SELECT 'NO_ELIGIBLE'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END IF;
 IF v_q.payload IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 INSERT INTO spine.overflow_transfers(tenant_id,overflow_id,state) VALUES(p_tenant,v_q.overflow_id,'CLAIMED') RETURNING * INTO v_tr;
 RETURN QUERY SELECT 'CLAIMED'::text,v_tr.claim_id,v_q.tenant_id,v_q.overflow_id,v_q.payload,v_q.priority,v_q.enqueued_at,v_q.not_before,v_q.source_channel,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.claim_unchanneled_overflow(p_tenant uuid) RETURNS TABLE(status text, claim_id uuid, tenant_id uuid, overflow_id uuid, payload jsonb, priority text, enqueued_at timestamptz, not_before timestamptz, source_channel text, outcome_tenant_id uuid, outcome_overflow_id uuid, outcome_claim_id uuid, outcome_binding_version smallint, outcome_kind text, outcome_card_id uuid, outcome_dek_id uuid, outcome_report_id uuid, outcome_received_staging_id uuid, outcome_quarantine_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_q spine.intake_overflow;v_tr spine.overflow_transfers;
BEGIN
 PERFORM retention_private.ingress_auth(p_tenant);
 SELECT * INTO v_q FROM spine.intake_overflow q WHERE q.tenant_id=p_tenant AND q.drained_at IS NULL AND q.binding_version=2 AND q.source_channel IS NULL
 ORDER BY q.enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED;
 IF NOT FOUND THEN RETURN QUERY SELECT 'NO_ELIGIBLE'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END IF;
 IF v_q.payload IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 INSERT INTO spine.overflow_transfers(tenant_id,overflow_id,state) VALUES(p_tenant,v_q.overflow_id,'CLAIMED') RETURNING * INTO v_tr;
 RETURN QUERY SELECT 'CLAIMED'::text,v_tr.claim_id,v_q.tenant_id,v_q.overflow_id,v_q.payload,v_q.priority,v_q.enqueued_at,v_q.not_before,v_q.source_channel,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.reclaim_overflow_for_dead_letter(p_tenant uuid,p_overflow uuid,p_payload jsonb,p_priority text,p_enqueued timestamptz,p_not_before timestamptz)
RETURNS TABLE(status text, claim_id uuid, tenant_id uuid, overflow_id uuid, payload jsonb, priority text, enqueued_at timestamptz, not_before timestamptz, source_channel text, outcome_tenant_id uuid, outcome_overflow_id uuid, outcome_claim_id uuid, outcome_binding_version smallint, outcome_kind text, outcome_card_id uuid, outcome_dek_id uuid, outcome_report_id uuid, outcome_received_staging_id uuid, outcome_quarantine_id uuid) LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_q spine.intake_overflow;v_tr spine.overflow_transfers;v_out record;
BEGIN
 PERFORM retention_private.ingress_auth(p_tenant);
 IF p_payload IS NULL OR p_priority IS NULL OR p_enqueued IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 SELECT * INTO v_tr FROM spine.overflow_transfers WHERE overflow_transfers.tenant_id=p_tenant AND overflow_transfers.overflow_id=p_overflow;
 IF FOUND THEN
  SELECT * INTO v_out FROM spine.overflow_outcome(p_tenant,p_overflow);
  IF v_out.status IN ('COMPLETED_REPORT','COMPLETED_DEAD_LETTER') THEN
   RETURN QUERY SELECT 'ALREADY_FINISHED'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,
   v_out.tenant_id,v_out.overflow_id,v_out.claim_id,v_out.binding_version,v_out.kind,v_out.card_id,v_out.dek_id,v_out.report_id,v_out.received_staging_id,v_out.quarantine_id;RETURN;
  END IF; RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN;
 END IF;
 BEGIN
  SELECT * INTO v_q FROM spine.intake_overflow q WHERE q.tenant_id=p_tenant AND q.overflow_id=p_overflow FOR UPDATE NOWAIT;
 EXCEPTION WHEN lock_not_available THEN RETURN QUERY SELECT 'BUSY'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END;
 IF NOT FOUND THEN RETURN QUERY SELECT 'NOT_FOUND'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END IF;
 IF v_q.binding_version IS DISTINCT FROM 2 THEN RETURN QUERY SELECT 'LEGACY_UNVERIFIED'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END IF;
 IF v_q.drained_at IS NOT NULL THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END IF;
 IF v_q.payload IS DISTINCT FROM p_payload OR v_q.priority IS DISTINCT FROM p_priority OR v_q.enqueued_at IS DISTINCT FROM p_enqueued OR v_q.not_before IS DISTINCT FROM p_not_before THEN RETURN QUERY SELECT 'INPUT_CHANGED'::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::jsonb,NULL::text,NULL::timestamptz,NULL::timestamptz,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid; RETURN; END IF;
 IF v_q.payload IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 INSERT INTO spine.overflow_transfers(tenant_id,overflow_id,state) VALUES(p_tenant,p_overflow,'CLAIMED') RETURNING * INTO v_tr;
 RETURN QUERY SELECT 'CLAIMED'::text,v_tr.claim_id,v_q.tenant_id,v_q.overflow_id,v_q.payload,v_q.priority,v_q.enqueued_at,v_q.not_before,v_q.source_channel,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;

CREATE FUNCTION spine.overflow_create_card(p_claim uuid,p_overlay text) RETURNS TABLE(status text,claim_id uuid,artifact_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;v_id uuid;
BEGIN
 v_tr:=retention_private.owned_claim(p_claim,'CLAIMED');
 IF p_overlay NOT IN ('engaged','none') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 INSERT INTO spine.cards(tenant_id,overlay,overflow_claim_id,overflow_binding_version)
 VALUES(v_tr.tenant_id,p_overlay,p_claim,2) RETURNING card_id INTO v_id;
 UPDATE spine.overflow_transfers SET state='CARD_READY',card_id=v_id WHERE tenant_id=v_tr.tenant_id AND overflow_transfers.claim_id=p_claim;
 RETURN QUERY SELECT 'CARD_READY'::text,p_claim,v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.overflow_create_envelope(p_claim uuid) RETURNS TABLE(status text,claim_id uuid,card_id uuid,artifact_id uuid,salt bytea)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;v_id uuid;v_salt bytea;v_q spine.intake_overflow;v_person text;
BEGIN
 v_tr:=retention_private.owned_claim(p_claim,'CARD_READY');
 SELECT * INTO STRICT v_q FROM spine.intake_overflow WHERE tenant_id=v_tr.tenant_id AND overflow_id=v_tr.overflow_id;
 IF retention_private.input_defect(v_q.payload::text) IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=v_tr.tenant_id AND spine.cards.card_id=v_tr.card_id FOR UPDATE;
 v_person:=coalesce(retention_private.reporter(v_q.payload::text),'anonymous');v_salt:=public.gen_random_bytes(32);
 INSERT INTO spine.dek_registry(tenant_id,person_ref,data_class,card_id,wrapped_dek,salt_commitment,overflow_claim_id,overflow_binding_version)
 VALUES(v_tr.tenant_id,v_person,'report_content',v_tr.card_id,v_salt,public.digest(v_salt,'sha256'),p_claim,2) RETURNING dek_id INTO v_id;
 UPDATE spine.overflow_transfers SET state='ENVELOPE_READY',dek_id=v_id WHERE tenant_id=v_tr.tenant_id AND overflow_transfers.claim_id=p_claim;
 RETURN QUERY SELECT 'ENVELOPE_READY'::text,p_claim,v_tr.card_id,v_id,v_salt;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.overflow_record_report(p_claim uuid,p_reporter text,p_provenance jsonb,p_occurred timestamptz,p_priority text)
RETURNS TABLE(status text,claim_id uuid,artifact_id uuid) LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;v_q spine.intake_overflow;v_id uuid;v_expected jsonb;v_at timestamptz;v_overlay text;
BEGIN
 v_tr:=retention_private.owned_claim(p_claim,'ENVELOPE_READY');
 SELECT * INTO STRICT v_q FROM spine.intake_overflow WHERE tenant_id=v_tr.tenant_id AND overflow_id=v_tr.overflow_id;
 IF retention_private.input_defect(v_q.payload::text) IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 v_expected:=v_q.payload->'provenance';
 IF NOT(v_expected?'time') THEN v_expected:=v_expected||jsonb_build_object('time',v_q.enqueued_at);END IF;
 v_at:=NULLIF(v_q.payload->>'occurred_at','')::timestamptz;
 SELECT overlay INTO v_overlay FROM spine.cards WHERE tenant_id=v_tr.tenant_id AND card_id=v_tr.card_id;
 IF p_reporter IS DISTINCT FROM retention_private.reporter(v_q.payload::text) OR p_provenance IS NULL OR
   jsonb_typeof(p_provenance)<>'object' OR (p_provenance-'time') IS DISTINCT FROM ((v_q.payload->'provenance')-'time') OR
   ((v_q.payload->'provenance')?'time' AND p_provenance->'time' IS DISTINCT FROM v_q.payload->'provenance'->'time') OR
   (NOT((v_q.payload->'provenance')?'time') AND (p_provenance->>'time')::timestamptz IS DISTINCT FROM v_q.enqueued_at) OR
   p_occurred IS DISTINCT FROM v_at OR p_priority NOT IN ('tripwire_lexicon','lep_low_confidence','normal') OR
   array_position(ARRAY['tripwire_lexicon','lep_low_confidence','normal'],p_priority)>
   array_position(ARRAY['tripwire_lexicon','lep_low_confidence','normal'],v_q.priority) OR
   (v_overlay='engaged' AND p_priority<>'tripwire_lexicon') THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 INSERT INTO spine.reports(tenant_id,card_id,source_channel,reporter_ref,verification_tier,content_text,occurred_at,provenance,intake_priority,overflow_claim_id,overflow_binding_version)
 VALUES(v_tr.tenant_id,v_tr.card_id,v_q.payload->>'source_channel',p_reporter,v_q.payload->>'verification_tier',v_q.payload->>'content_text',p_occurred,p_provenance,p_priority,p_claim,2)
 RETURNING report_id INTO v_id;
 UPDATE spine.overflow_transfers SET state='REPORT_READY',report_id=v_id WHERE tenant_id=v_tr.tenant_id AND overflow_transfers.claim_id=p_claim;
 RETURN QUERY SELECT 'REPORT_READY'::text,p_claim,v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.overflow_record_received(p_claim uuid,p_payload jsonb) RETURNS TABLE(status text,claim_id uuid,artifact_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;v_q spine.intake_overflow;v_r spine.reports;v_d spine.dek_registry;v_id uuid;v_overlay text;v_hash text;
BEGIN
 v_tr:=retention_private.owned_claim(p_claim,'REPORT_READY');
 SELECT * INTO STRICT v_q FROM spine.intake_overflow WHERE tenant_id=v_tr.tenant_id AND overflow_id=v_tr.overflow_id;
 SELECT * INTO STRICT v_r FROM spine.reports WHERE tenant_id=v_tr.tenant_id AND report_id=v_tr.report_id;
 SELECT * INTO STRICT v_d FROM spine.dek_registry WHERE tenant_id=v_tr.tenant_id AND dek_id=v_tr.dek_id;
 SELECT overlay INTO v_overlay FROM spine.cards WHERE tenant_id=v_tr.tenant_id AND card_id=v_tr.card_id;
 v_hash:=encode(public.digest(v_d.wrapped_dek||convert_to(v_r.content_text,'UTF8'),'sha256'),'hex');
 IF p_payload IS NULL OR jsonb_typeof(p_payload)<>'object' OR
 p_payload->>'channel' IS DISTINCT FROM v_r.source_channel OR p_payload->>'tier' IS DISTINCT FROM v_r.verification_tier OR
 p_payload->'provenance' IS DISTINCT FROM v_r.provenance OR
 p_payload->'_actor' IS DISTINCT FROM jsonb_build_object('type','human','ref',coalesce(v_r.reporter_ref,'anonymous')) OR
 p_payload->'content_commitment' IS DISTINCT FROM jsonb_build_object('alg','sha256-salted-v1','hex',v_hash,'dek_ref',v_d.dek_id) OR
 jsonb_typeof(p_payload->'tripwire'->'hit') IS DISTINCT FROM 'boolean' OR
 jsonb_typeof(p_payload->'tripwire'->'version') IS DISTINCT FROM 'string' OR
 ((p_payload->'tripwire'->>'hit')::boolean IS DISTINCT FROM (v_overlay='engaged')) OR
 (SELECT count(*) FROM jsonb_object_keys(p_payload))<>6 THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload,overflow_claim_id,overflow_binding_version)
 VALUES(v_tr.tenant_id,v_tr.card_id,'report.received',p_payload,p_claim,2) RETURNING staging_id INTO v_id;
 UPDATE spine.overflow_transfers SET state='RECEIVED_READY',received_staging_id=v_id WHERE tenant_id=v_tr.tenant_id AND overflow_transfers.claim_id=p_claim;
 RETURN QUERY SELECT 'RECEIVED_READY'::text,p_claim,v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.finish_overflow_report(p_claim uuid) RETURNS TABLE(status text,claim_id uuid,artifact_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;
BEGIN
 v_tr:=retention_private.owned_claim(p_claim,'RECEIVED_READY');
 UPDATE spine.overflow_transfers SET state='FINISHED_REPORT' WHERE tenant_id=v_tr.tenant_id AND overflow_transfers.claim_id=p_claim;
 UPDATE spine.intake_overflow SET payload='{}'::jsonb,drained_at=clock_timestamp(),report_id=v_tr.report_id,completed_claim_id=p_claim
 WHERE tenant_id=v_tr.tenant_id AND overflow_id=v_tr.overflow_id;
 RETURN QUERY SELECT 'FINISHED_REPORT'::text,p_claim,v_tr.report_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.finish_overflow_dead_letter(p_claim uuid,p_code text) RETURNS TABLE(status text,claim_id uuid,artifact_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;v_q spine.intake_overflow;v_defect text;v_reason text;v_id uuid;
BEGIN
 v_tr:=retention_private.owned_claim(p_claim,'CLAIMED');
 SELECT * INTO STRICT v_q FROM spine.intake_overflow WHERE tenant_id=v_tr.tenant_id AND overflow_id=v_tr.overflow_id;
 IF v_q.source_channel IS NULL THEN v_defect:='OV_UNCHANNELED';ELSE v_defect:=retention_private.input_defect(v_q.payload::text);END IF;
 IF v_defect IS NULL OR p_code IS DISTINCT FROM v_defect THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 v_reason:=CASE WHEN p_code='OV_UNCHANNELED' THEN 'queue row names no usable source_channel'
 WHEN p_code IN ('OV_INPUT_PAYLOAD_OBJECT','OV_INPUT_SOURCE_CHANNEL_UNHASHABLE','OV_INPUT_VERIFICATION_TIER_UNHASHABLE') THEN 'undrainable intake_overflow row: TypeError'
 WHEN p_code='OV_INPUT_REQUIRED_FIELD' THEN 'undrainable intake_overflow row: KeyError'
 ELSE 'undrainable intake_overflow row: ValueError' END;
 INSERT INTO spine.staging_quarantine(tenant_id,staging_row,reason,overflow_claim_id,overflow_binding_version)
 VALUES(v_tr.tenant_id,jsonb_build_object('source','spine.intake_overflow','overflow_id',v_q.overflow_id,'payload',v_q.payload),v_reason,p_claim,2) RETURNING quarantine_id INTO v_id;
 UPDATE spine.overflow_transfers SET state='FINISHED_DEAD_LETTER',quarantine_id=v_id WHERE tenant_id=v_tr.tenant_id AND overflow_transfers.claim_id=p_claim;
 UPDATE spine.intake_overflow SET payload='{}'::jsonb,drained_at=clock_timestamp(),completed_claim_id=p_claim
 WHERE tenant_id=v_tr.tenant_id AND overflow_id=v_tr.overflow_id;
 RETURN QUERY SELECT 'FINISHED_DEAD_LETTER'::text,p_claim,v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.overflow_outcome(p_tenant uuid,p_overflow uuid)
RETURNS TABLE(status text,tenant_id uuid,overflow_id uuid,claim_id uuid,binding_version smallint,kind text,card_id uuid,dek_id uuid,report_id uuid,received_staging_id uuid,quarantine_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_tr spine.overflow_transfers;v_q spine.intake_overflow;v_status text;
BEGIN
 PERFORM retention_private.ingress_auth(p_tenant);
 SELECT * INTO v_tr FROM spine.overflow_transfers t WHERE t.tenant_id=p_tenant AND t.overflow_id=p_overflow;
 SELECT * INTO v_q FROM spine.intake_overflow q WHERE q.tenant_id=p_tenant AND q.overflow_id=p_overflow;
 IF v_tr.claim_id IS NOT NULL THEN
  IF v_tr.state NOT IN ('FINISHED_REPORT','FINISHED_DEAD_LETTER') THEN v_status:='UNOBSERVABLE';
  ELSIF v_q.overflow_id IS NOT NULL AND (v_q.completed_claim_id IS DISTINCT FROM v_tr.claim_id OR v_q.report_id IS DISTINCT FROM v_tr.report_id OR v_q.drained_at IS NULL OR v_q.payload<>'{}'::jsonb) THEN v_status:='UNOBSERVABLE';
  ELSE
   RETURN QUERY SELECT CASE WHEN v_tr.state='FINISHED_REPORT' THEN 'COMPLETED_REPORT' ELSE 'COMPLETED_DEAD_LETTER' END,
   v_tr.tenant_id,v_tr.overflow_id,v_tr.claim_id,v_tr.binding_version,
   CASE WHEN v_tr.state='FINISHED_REPORT' THEN 'REPORT' ELSE 'DEAD_LETTER' END,
   v_tr.card_id,v_tr.dek_id,v_tr.report_id,v_tr.received_staging_id,v_tr.quarantine_id;RETURN;
  END IF;
 ELSIF v_q.overflow_id IS NULL THEN v_status:='NOT_FOUND';
 ELSIF v_q.binding_version IS DISTINCT FROM 2 THEN v_status:='LEGACY_UNVERIFIED';
 ELSIF v_q.drained_at IS NULL AND v_q.completed_claim_id IS NULL AND v_q.report_id IS NULL THEN v_status:='ACTIVE';
 ELSE v_status:='UNOBSERVABLE';END IF;
 RETURN QUERY SELECT v_status,NULL::uuid,NULL::uuid,NULL::uuid,NULL::smallint,NULL::text,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid,NULL::uuid;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;

CREATE FUNCTION spine.install_report_policy(p_tenant uuid,p_artifact text,p_scope text) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_doc jsonb;v_row jsonb;v_id uuid;
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname=SESSION_USER AND rolsuper) OR
 NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=p_tenant AND synthetic) OR
 encode(public.digest(convert_to(p_artifact,'UTF8'),'sha256'),'hex')<>'a358116ce60703b29f80e5e4b914daf5b303edd4ba449179b44b454ea58b61d8' OR
 p_scope NOT IN ('FICTIONAL_CAMPUS','FICTIONAL_EXERCISE') THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 v_doc:=p_artifact::jsonb;
 IF EXISTS(SELECT 1 FROM retention_private.policies WHERE tenant_id=p_tenant) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 SELECT x INTO STRICT v_row FROM jsonb_array_elements(v_doc->'classes') x WHERE x->>'data_class'='report_content';
 INSERT INTO retention_private.policies(tenant_id,policy_ref,policy_version,artifact_sha256,artifact,scope,selection_context,lifetime)
 VALUES(p_tenant,CASE WHEN p_scope='FICTIONAL_EXERCISE' THEN v_doc->'exercise'->>'policy_ref' ELSE v_doc->>'policy_ref' END,
 CASE WHEN p_scope='FICTIONAL_EXERCISE' THEN (v_doc->'exercise'->>'policy_version')::bigint ELSE (v_doc->>'policy_version')::bigint END,
 public.digest(convert_to(p_artifact,'UTF8'),'sha256'),v_doc,v_doc->>'scope',p_scope,
 make_interval(secs=>CASE WHEN p_scope='FICTIONAL_EXERCISE' THEN (v_doc->'exercise'->>'duration_seconds')::double precision ELSE (v_row->>'duration_seconds')::double precision END))
 RETURNING policy_id INTO v_id;RETURN v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.evaluate(p_tenant uuid,p_report uuid,p_at timestamptz)
RETURNS TABLE(clock_state text,deadline timestamptz,paused boolean,keep_active boolean)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;p retention_private.policies;r retention_private.receipts;c spine.retention_clocks;
 v_union interval;v_prior interval;v_scope retention_private.acts;v_paused boolean;v_keep boolean;
BEGIN
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=p_tenant AND report_id=p_report;
 SELECT * INTO p FROM retention_private.policies WHERE tenant_id=p_tenant AND policy_id=s.policy_id;
 SELECT * INTO r FROM retention_private.receipts WHERE tenant_id=p_tenant AND receipt_id=s.receipt_id;
 SELECT * INTO c FROM spine.retention_clocks WHERE tenant_id=p_tenant AND clock_id=s.clock_id;
 SELECT * INTO v_scope FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=s.scope_act_id;
 IF s.report_id IS NULL OR p.policy_id IS NULL OR r.receipt_id IS NULL OR c.clock_id IS NULL OR s.projection_at IS NULL OR
 p_at<r.first_received_at OR s.projection_at>p_at OR c.subject_ref<>'report:'||p_report::text OR c.data_class<>'report_content' OR c.policy_ref<>p.policy_ref OR s.authority_state<>'QUALIFIED' OR
 v_scope.act_id IS NULL OR v_scope.operation NOT IN ('SCOPE','SOURCE_CORRECTION','POLICY_CORRECTION') OR v_scope.scope_kind<>'SINGLE_SEGMENT' OR NOT ((v_scope.operation='SCOPE' AND v_scope.source_version=s.source_version) OR(v_scope.source_version=s.source_version-1 AND EXISTS(SELECT 1 FROM retention_private.versions v JOIN retention_private.resolutions z ON z.tenant_id=v.tenant_id AND z.resolution_id=v.resolution_id WHERE v.tenant_id=p_tenant AND v.report_id=p_report AND v.source_version=s.source_version AND v.scope_act_id=v_scope.act_id AND z.operation IN ('SOURCE_CORRECTION','POLICY_CORRECTION')))) OR
 v_scope.scope_person IS DISTINCT FROM s.person_ref THEN
 RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::timestamptz,false,true;RETURN;END IF;
 IF EXISTS(SELECT 1 FROM retention_private.intervals i LEFT JOIN retention_private.acts a ON a.tenant_id=i.tenant_id AND a.act_id=i.act_id
 LEFT JOIN spine.retention_pauses z ON z.tenant_id=i.tenant_id AND z.pause_id=i.pause_id
 WHERE i.tenant_id=p_tenant AND i.report_id=p_report AND (i.started_at<r.first_received_at OR i.started_at>p_at OR i.ended_at>p_at OR a.act_id IS NULL OR a.report_id<>p_report OR
 (i.tolling AND (z.pause_id IS NULL OR z.clock_id<>s.clock_id OR z.paused_at<>i.started_at OR z.resumed_at IS DISTINCT FROM i.ended_at)) OR
 (i.cause='hold' AND (a.second_login IS NULL OR a.second_login=a.actor_login OR a.second_actor_ref=a.actor_ref OR NOT EXISTS(SELECT 1 FROM spine.legal_holds h WHERE h.tenant_id=i.tenant_id AND h.hold_id=i.hold_id AND h.placed_at=i.started_at AND h.lifted_at IS NOT DISTINCT FROM i.ended_at AND h.placed_by=a.actor_ref))))) THEN
 RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::timestamptz,false,true;RETURN;END IF;
 IF EXISTS(SELECT 1 FROM spine.retention_pauses z WHERE z.tenant_id=p_tenant AND z.clock_id=s.clock_id AND NOT EXISTS(SELECT 1 FROM retention_private.intervals i WHERE i.tenant_id=z.tenant_id AND i.pause_id=z.pause_id AND i.tolling)) THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::timestamptz,false,true;RETURN;END IF;
 SELECT coalesce(sum(upper(u)-lower(u)),interval '0') INTO v_union FROM unnest((
 SELECT range_agg(tstzrange(greatest(i.started_at,r.first_received_at),least(coalesce(i.ended_at,p_at),p_at),'[)'))
 FROM retention_private.intervals i WHERE i.tenant_id=p_tenant AND i.report_id=p_report AND i.tolling AND i.started_at<p_at)) u;
 SELECT coalesce(sum(upper(u)-lower(u)),interval '0') INTO v_prior FROM unnest((
 SELECT range_agg(tstzrange(greatest(i.started_at,r.first_received_at),least(coalesce(i.ended_at,s.projection_at),s.projection_at),'[)'))
 FROM retention_private.intervals i WHERE i.tenant_id=p_tenant AND i.report_id=p_report AND i.tolling AND i.started_at<s.projection_at)) u;
 IF s.projected_deadline IS DISTINCT FROM r.first_received_at+p.lifetime+v_prior OR c.expires_at IS DISTINCT FROM s.projected_deadline OR
 c.state IS DISTINCT FROM (CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END) THEN
 RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::timestamptz,false,true;RETURN;END IF;
 SELECT EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND tolling AND ended_at IS NULL) INTO v_paused;
 SELECT EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND ended_at IS NULL) INTO v_keep;
 RETURN QUERY SELECT CASE WHEN p_at-r.first_received_at-v_union>=p.lifetime THEN 'EXPIRED' WHEN v_paused THEN 'PAUSED_LAWFULLY' ELSE 'RUNNING' END,
 r.first_received_at+p.lifetime+v_union,v_paused,v_keep;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.project(p_tenant uuid,p_report uuid,p_at timestamptz) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;r retention_private.receipts;p retention_private.policies;v_union interval;v_open boolean;
BEGIN
 SELECT * INTO STRICT s FROM retention_private.sources WHERE tenant_id=p_tenant AND report_id=p_report;
 IF s.clock_id IS NULL THEN RETURN;END IF;
 SELECT * INTO STRICT r FROM retention_private.receipts WHERE tenant_id=p_tenant AND receipt_id=s.receipt_id;
 SELECT * INTO STRICT p FROM retention_private.policies WHERE tenant_id=p_tenant AND policy_id=s.policy_id;
 SELECT coalesce(sum(upper(u)-lower(u)),interval '0') INTO v_union FROM unnest((
 SELECT range_agg(tstzrange(greatest(started_at,r.first_received_at),least(coalesce(ended_at,p_at),p_at),'[)'))
 FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND tolling AND started_at<p_at)) u;
 SELECT EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND tolling AND ended_at IS NULL) INTO v_open;
 UPDATE retention_private.sources SET projection_at=p_at,projected_deadline=r.first_received_at+p.lifetime+v_union,projection_paused=v_open WHERE tenant_id=p_tenant AND report_id=p_report;
 UPDATE spine.retention_clocks SET expires_at=r.first_received_at+p.lifetime+v_union,state=CASE WHEN v_open THEN 'paused' ELSE 'running' END WHERE tenant_id=p_tenant AND clock_id=s.clock_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.apply_report_content_eligibility(p_tenant uuid,p_report uuid,p_resolution uuid) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;r retention_private.receipts;p retention_private.policies;e record;
BEGIN
 s:=retention_private.lock_source(p_tenant,p_report);
 IF s.resolution_id IS DISTINCT FROM p_resolution THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 SELECT * INTO STRICT r FROM retention_private.receipts WHERE tenant_id=p_tenant AND receipt_id=s.receipt_id;
 SELECT * INTO p FROM retention_private.policies WHERE tenant_id=p_tenant AND policy_id=s.policy_id;
 SELECT * INTO e FROM retention_private.evaluate(p_tenant,p_report,clock_timestamp());
 INSERT INTO spine.report_content_eligibility(tenant_id,report_id,source_dek_id,source_receipt_id,source_version,resolution_id,policy_ref,clock_anchor_at,effective_deadline,clock_state,hold_state,hold_resolution_id,erasure_state,erasure_resolution_id,revision,clock_id,pause_id)
 VALUES(p_tenant,p_report,s.source_dek_id,s.receipt_id,s.source_version,s.resolution_id,p.policy_ref,r.first_received_at,s.projected_deadline,e.clock_state,
 CASE WHEN e.clock_state='UNOBSERVABLE' THEN 'UNOBSERVABLE' WHEN EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND cause='hold' AND ended_at IS NULL) THEN 'ACTIVE' ELSE 'NONE' END,
 CASE WHEN e.clock_state<>'UNOBSERVABLE' AND EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND cause='hold' AND ended_at IS NULL) THEN s.resolution_id ELSE NULL END,
 s.erasure_state,s.erasure_resolution_id,s.revision,s.clock_id,
 (SELECT pause_id FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND tolling AND ended_at IS NULL ORDER BY pause_id LIMIT 1))
 ON CONFLICT(tenant_id,report_id) DO UPDATE SET source_dek_id=EXCLUDED.source_dek_id,source_receipt_id=EXCLUDED.source_receipt_id,
 source_version=EXCLUDED.source_version,resolution_id=EXCLUDED.resolution_id,policy_ref=EXCLUDED.policy_ref,effective_deadline=EXCLUDED.effective_deadline,
 clock_state=EXCLUDED.clock_state,hold_state=EXCLUDED.hold_state,hold_resolution_id=EXCLUDED.hold_resolution_id,
 erasure_state=EXCLUDED.erasure_state,erasure_resolution_id=EXCLUDED.erasure_resolution_id,revision=EXCLUDED.revision,clock_id=EXCLUDED.clock_id,pause_id=EXCLUDED.pause_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
-- Authenticate native capture -> ordinary report INSERT -> exact received
-- INSERT -> registration within one owning transaction. Existing row/stage
-- presence and current login alone can never establish original receipt A.
CREATE FUNCTION retention_private.ordinary_birth_binding(p_tenant uuid,p_report uuid,p_stage uuid,p_receipt uuid) RETURNS boolean
LANGUAGE sql VOLATILE SECURITY INVOKER SET search_path=pg_catalog AS $f$
 SELECT EXISTS(
  SELECT 1 FROM retention_private.ordinary_births b
  JOIN retention_private.receipts rc ON rc.tenant_id=b.tenant_id AND rc.receipt_id=b.receipt_id
  JOIN spine.reports r ON r.tenant_id=b.tenant_id AND r.report_id=b.report_id
  JOIN spine.event_staging e ON e.tenant_id=b.tenant_id AND e.staging_id=b.received_staging_id
  LEFT JOIN spine.dek_registry k ON k.tenant_id=r.tenant_id AND k.card_id=r.card_id
      AND k.person_ref=coalesce(r.reporter_ref,'anonymous') AND k.data_class='report_content'
  WHERE p_tenant=spine.current_tenant() AND b.tenant_id=p_tenant AND b.report_id=p_report
    AND b.receipt_id=p_receipt AND b.received_staging_id=p_stage AND b.card_id=r.card_id
    AND b.birth_xid=pg_current_xact_id() AND b.birth_backend=pg_backend_pid()
    AND b.birth_login=(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER)
    AND rc.capture_xid=b.birth_xid AND rc.capture_backend=b.birth_backend AND rc.capturing_login=b.birth_login
    AND rc.overflow_id IS NULL AND (rc.report_id IS NULL OR rc.report_id=p_report)
    AND r.overflow_claim_id IS NULL AND e.overflow_claim_id IS NULL
    AND e.card_id=r.card_id AND e.literal='report.received'
    AND e.payload->>'channel' IS NOT DISTINCT FROM r.source_channel
    AND e.payload->>'tier' IS NOT DISTINCT FROM r.verification_tier
    AND e.payload->'provenance' IS NOT DISTINCT FROM r.provenance
    AND e.payload->'_actor'=jsonb_build_object('type','human','ref',coalesce(r.reporter_ref,'anonymous'))
    AND ((coalesce(r.content_text,'')='' AND NOT(e.payload ? 'content_commitment')) OR
         (coalesce(r.content_text,'')<>'' AND k.dek_id IS NOT NULL AND k.shredded_at IS NULL
          AND octet_length(k.wrapped_dek)=32 AND k.salt_commitment=public.digest(k.wrapped_dek,'sha256')
          AND e.payload->'content_commitment'=jsonb_build_object('alg','sha256-salted-v1',
              'hex',encode(public.digest(k.wrapped_dek||convert_to(r.content_text,'UTF8'),'sha256'),'hex'),'dek_ref',k.dek_id))))
$f$;
CREATE FUNCTION retention_private.ordinary_report_birth() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;v_login oid;v_count bigint;v_receipt uuid;
BEGIN
 IF NEW.overflow_claim_id IS NOT NULL THEN RETURN NULL;END IF;
 PERFORM retention_private.ingress_auth(NEW.tenant_id);
 SELECT oid INTO v_login FROM pg_roles WHERE rolname=SESSION_USER;
 SELECT count(*),min(rc.receipt_id::text)::uuid INTO v_count,v_receipt
 FROM retention_private.receipts rc
 WHERE rc.tenant_id=NEW.tenant_id AND rc.report_id IS NULL AND rc.overflow_id IS NULL
   AND rc.capture_xid=pg_current_xact_id() AND rc.capture_backend=pg_backend_pid()
   AND rc.capturing_login=v_login AND NOT EXISTS(
    SELECT 1 FROM retention_private.ordinary_births b WHERE b.tenant_id=rc.tenant_id AND b.receipt_id=rc.receipt_id);
 IF v_count<>1 THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 INSERT INTO retention_private.ordinary_births(tenant_id,report_id,card_id,receipt_id,birth_xid,birth_backend,birth_login)
 VALUES(NEW.tenant_id,NEW.report_id,NEW.card_id,v_receipt,pg_current_xact_id(),pg_backend_pid(),v_login);
 RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.ordinary_received_birth() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;v_login oid;v_count bigint;b retention_private.ordinary_births;
BEGIN
 IF NEW.literal<>'report.received' OR NEW.overflow_claim_id IS NOT NULL THEN RETURN NULL;END IF;
 SELECT oid INTO v_login FROM pg_roles WHERE rolname=SESSION_USER;
 SELECT count(*) INTO v_count FROM retention_private.ordinary_births x
 WHERE x.tenant_id=NEW.tenant_id AND x.card_id=NEW.card_id AND x.received_staging_id IS NULL
   AND x.birth_xid=pg_current_xact_id() AND x.birth_backend=pg_backend_pid() AND x.birth_login=v_login;
 -- Historical/replayed stage insertion cannot mint a native report birth.
 IF v_count=0 THEN RETURN NULL;END IF;
 IF v_count<>1 THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 PERFORM retention_private.ingress_auth(NEW.tenant_id);
 SELECT * INTO STRICT b FROM retention_private.ordinary_births x
 WHERE x.tenant_id=NEW.tenant_id AND x.card_id=NEW.card_id AND x.received_staging_id IS NULL
   AND x.birth_xid=pg_current_xact_id() AND x.birth_backend=pg_backend_pid() AND x.birth_login=v_login FOR UPDATE;
 UPDATE retention_private.ordinary_births SET received_staging_id=NEW.staging_id
 WHERE tenant_id=b.tenant_id AND report_id=b.report_id;
 IF NOT retention_private.ordinary_birth_binding(b.tenant_id,b.report_id,NEW.staging_id,b.receipt_id) THEN
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.ordinary_birth_guard() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF TG_OP IN ('DELETE','TRUNCATE') THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF current_user<>'spine_retention_owner' OR OLD.received_staging_id IS NOT NULL OR NEW.received_staging_id IS NULL
   OR (to_jsonb(NEW)-'received_staging_id') IS DISTINCT FROM (to_jsonb(OLD)-'received_staging_id')
   OR OLD.birth_xid<>pg_current_xact_id() OR OLD.birth_backend<>pg_backend_pid()
   OR OLD.birth_login<>(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) THEN
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ret_ordinary_report_birth AFTER INSERT ON spine.reports FOR EACH ROW EXECUTE FUNCTION retention_private.ordinary_report_birth();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER ret_ordinary_report_birth;
CREATE TRIGGER ret_ordinary_received_birth AFTER INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION retention_private.ordinary_received_birth();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER ret_ordinary_received_birth;
CREATE TRIGGER ret_ordinary_birth_guard BEFORE UPDATE OR DELETE ON retention_private.ordinary_births FOR EACH ROW EXECUTE FUNCTION retention_private.ordinary_birth_guard();
ALTER TABLE retention_private.ordinary_births ENABLE ALWAYS TRIGGER ret_ordinary_birth_guard;
CREATE TRIGGER ret_ordinary_birth_truncate BEFORE TRUNCATE ON retention_private.ordinary_births FOR EACH STATEMENT EXECUTE FUNCTION retention_private.ordinary_birth_guard();
ALTER TABLE retention_private.ordinary_births ENABLE ALWAYS TRIGGER ret_ordinary_birth_truncate;
CREATE FUNCTION retention_private.register_source(p_tenant uuid,p_report uuid,p_stage uuid,p_receipt uuid,p_claim uuid)
RETURNS TABLE(status text,receipt_id uuid,report_id uuid,source_version bigint,resolution_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; r spine.reports;rc retention_private.receipts;pol retention_private.policies;d uuid;c uuid;res uuid;v_stage uuid;tr spine.overflow_transfers;v_actor text;
BEGIN
 v_actor:=retention_private.ingress_auth(p_tenant);
 SELECT * INTO STRICT r FROM spine.reports WHERE tenant_id=p_tenant AND reports.report_id=p_report;
 IF p_claim IS NOT NULL THEN
  SELECT * INTO tr FROM spine.overflow_transfers WHERE tenant_id=p_tenant AND claim_id=p_claim FOR UPDATE;
  IF tr.state IS DISTINCT FROM 'FINISHED_REPORT' OR tr.owner_xid<>pg_current_xact_id() OR tr.owner_backend_pid<>pg_backend_pid() OR
    tr.report_id<>p_report OR tr.card_id<>r.card_id OR tr.received_staging_id<>p_stage OR r.overflow_claim_id<>p_claim THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 ELSIF r.overflow_claim_id IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=p_tenant AND card_id=r.card_id FOR UPDATE;
 SELECT * INTO rc FROM retention_private.receipts WHERE tenant_id=p_tenant AND receipts.receipt_id=p_receipt FOR UPDATE;
 IF rc.receipt_id IS NULL OR rc.report_id IS NOT NULL OR
 (p_claim IS NULL AND NOT retention_private.ordinary_birth_binding(p_tenant,p_report,p_stage,p_receipt)) OR
 (p_claim IS NOT NULL AND NOT EXISTS(SELECT 1 FROM spine.intake_overflow WHERE tenant_id=p_tenant AND overflow_id=tr.overflow_id AND source_receipt_id=p_receipt AND enqueued_at=rc.first_received_at)) OR
 NOT EXISTS(SELECT 1 FROM spine.event_staging WHERE tenant_id=p_tenant AND staging_id=p_stage AND card_id=r.card_id AND literal='report.received') THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 SELECT dek_id INTO d FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=r.card_id AND person_ref=coalesce(r.reporter_ref,'anonymous') AND data_class='report_content';
 SELECT * INTO pol FROM retention_private.policies WHERE tenant_id=p_tenant;
 UPDATE retention_private.receipts SET report_id=p_report WHERE tenant_id=p_tenant AND receipts.receipt_id=p_receipt;
 IF pol.policy_id IS NOT NULL THEN
 INSERT INTO spine.retention_clocks(tenant_id,subject_ref,data_class,policy_ref,expires_at) VALUES(p_tenant,'report:'||p_report::text,'report_content',pol.policy_ref,rc.first_received_at+pol.lifetime) RETURNING clock_id INTO c;END IF;
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(p_tenant,r.card_id,'retention.source_registered',jsonb_build_object('report_id',p_report,'source_version',1,'status','UNOBSERVABLE','_actor',jsonb_build_object('type','system_job','ref',v_actor))) RETURNING staging_id INTO v_stage;
 INSERT INTO retention_private.resolutions(tenant_id,report_id,source_version,revision,operation,receipt_id,policy_id,staging_id,actor_ref)
 VALUES(p_tenant,p_report,1,1,'BIRTH_UNOBSERVABLE',p_receipt,pol.policy_id,v_stage,v_actor) RETURNING resolutions.resolution_id INTO res;
 INSERT INTO retention_private.sources(tenant_id,report_id,receipt_id,source_dek_id,card_id,person_ref,policy_id,clock_id,resolution_id,projection_at,projected_deadline,authority_state)
 VALUES(p_tenant,p_report,p_receipt,d,r.card_id,r.reporter_ref,pol.policy_id,c,res,CASE WHEN c IS NOT NULL THEN clock_timestamp() END,CASE WHEN c IS NOT NULL THEN rc.first_received_at+pol.lifetime END,'UNOBSERVABLE');
 INSERT INTO retention_private.versions(tenant_id,report_id,source_version,receipt_id,source_dek_id,resolution_id) VALUES(p_tenant,p_report,1,p_receipt,d,res);
 PERFORM spine.apply_report_content_eligibility(p_tenant,p_report,res);
 RETURN QUERY SELECT 'UNOBSERVABLE'::text,p_receipt,p_report,1::bigint,res;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.register_report_source(p_tenant uuid,p_report uuid,p_stage uuid,p_receipt uuid)
RETURNS TABLE(status text,receipt_id uuid,report_id uuid,source_version bigint,resolution_id uuid)
LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog AS $f$
 SELECT * FROM retention_private.register_source(p_tenant,p_report,p_stage,p_receipt,NULL)
$f$;
CREATE FUNCTION spine.register_completed_overflow_source(p_tenant uuid,p_claim uuid,p_report uuid,p_receipt uuid)
RETURNS TABLE(status text,receipt_id uuid,report_id uuid,source_version bigint,resolution_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_stage uuid;
BEGIN SELECT received_staging_id INTO v_stage FROM spine.overflow_transfers WHERE tenant_id=p_tenant AND claim_id=p_claim;
 RETURN QUERY SELECT * FROM retention_private.register_source(p_tenant,p_report,v_stage,p_receipt,p_claim);EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;

INSERT INTO spine.event_literals(literal,namespace,added_version,note) VALUES
 ('retention.source_registered','retention','RET1','Wordless native receipt and pending responsibility'),
 ('retention.source_corrected','retention','RET1','Append-only source scope resolution'),
 ('retention.clock_paused','retention','RET1','Actual authorized interval'),
 ('retention.clock_resumed','retention','RET1','Actual authorized interval close'),
 ('retention.hold_placed','retention','RET1','Distinct two-person native act'),
 ('retention.hold_lifted','retention','RET1','Distinct two-person native act') ON CONFLICT DO NOTHING;
ALTER TABLE retention_private.attempts ADD COLUMN owner_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),ADD COLUMN owner_backend integer NOT NULL DEFAULT pg_backend_pid();
CREATE FUNCTION spine.propose_report_act(p_tenant uuid,p_report uuid,p_version bigint,p_operation text,p_scope_kind text,p_scope_person text,p_cause text)
RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;v_actor text;v_id uuid;
BEGIN
 v_actor:=retention_private.auth(p_tenant,'OPERATOR');s:=retention_private.lock_source(p_tenant,p_report);
 IF s.report_id IS NULL OR s.source_version<>p_version OR p_operation NOT IN ('SCOPE','PAUSE','RESUME','HOLD_PLACE','HOLD_LIFT','ERASE','SOURCE_CORRECTION','POLICY_CORRECTION') OR
 (p_operation='SCOPE' AND (p_scope_kind NOT IN ('SINGLE_SEGMENT','INSEPARABLE','UNKNOWN') OR p_scope_person IS DISTINCT FROM s.person_ref)) OR
 (p_operation IN ('PAUSE','HOLD_PLACE') AND p_cause NOT IN ('hold','discovery','restore','exit')) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 INSERT INTO retention_private.acts(tenant_id,report_id,source_version,operation,actor_login,actor_ref,scope_kind,scope_person,cause)
 VALUES(p_tenant,p_report,p_version,p_operation,(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER),v_actor,p_scope_kind,p_scope_person,p_cause)
 RETURNING act_id INTO v_id;RETURN v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.approve_report_act(p_tenant uuid,p_act uuid) RETURNS uuid
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; a retention_private.acts;v_actor text;v_login oid;
BEGIN
 v_actor:=retention_private.auth(p_tenant,'OPERATOR');v_login:=(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER);
 SELECT * INTO a FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=p_act;
 PERFORM retention_private.lock_source(p_tenant,a.report_id);
 SELECT * INTO a FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=p_act FOR UPDATE;
 IF a.act_id IS NULL OR a.actor_login=v_login OR a.actor_ref=v_actor OR a.second_login IS NOT NULL OR
 a.operation NOT IN ('HOLD_PLACE','HOLD_LIFT','ERASE','POLICY_CORRECTION') THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 UPDATE retention_private.acts SET second_login=v_login,second_actor_ref=v_actor,approved_at=clock_timestamp() WHERE tenant_id=p_tenant AND act_id=p_act;
 RETURN p_act;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.check_act(p_tenant uuid,p_report uuid,p_version bigint,p_act uuid,p_operation text,p_two boolean)
RETURNS retention_private.acts LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; a retention_private.acts;v_actor text;
BEGIN
 v_actor:=retention_private.auth(p_tenant,'OPERATOR');
 SELECT * INTO a FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=p_act;
 IF a.act_id IS NULL OR a.report_id<>p_report OR a.source_version<>p_version OR a.operation<>p_operation OR
 a.actor_login<>(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) OR a.actor_ref<>v_actor OR
 (p_two AND (a.second_login IS NULL OR a.second_login=a.actor_login OR a.second_actor_ref=a.actor_ref)) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;RETURN a;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION retention_private.record_transition(p_tenant uuid,p_report uuid,p_act uuid,p_op text,p_literal text,p_actor text,p_status text)
RETURNS TABLE(status text,attempt_id uuid,resolution_id uuid,source_version bigint,revision bigint,staging_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;v_stage uuid;v_res uuid;v_attempt uuid;
BEGIN
 SELECT * INTO STRICT s FROM retention_private.sources WHERE tenant_id=p_tenant AND report_id=p_report;
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(p_tenant,s.card_id,p_literal,
 jsonb_build_object('report_id',p_report,'source_version',s.source_version,'revision',s.revision+1,'act_id',p_act,
 '_actor',jsonb_build_object('type','human','ref',p_actor))) RETURNING event_staging.staging_id INTO v_stage;
 INSERT INTO retention_private.resolutions(tenant_id,report_id,source_version,revision,operation,act_id,receipt_id,policy_id,prior_resolution_id,staging_id,actor_ref)
 VALUES(p_tenant,p_report,s.source_version,s.revision+1,p_op,p_act,s.receipt_id,s.policy_id,s.resolution_id,v_stage,p_actor) RETURNING resolutions.resolution_id INTO v_res;
 UPDATE retention_private.sources SET revision=s.revision+1,resolution_id=v_res WHERE tenant_id=p_tenant AND report_id=p_report;
 INSERT INTO retention_private.attempts(tenant_id,act_id,report_id,source_version,revision,status,resolution_id,staging_id,prepared_at)
 VALUES(p_tenant,p_act,p_report,s.source_version,s.revision+1,'APPLIED',v_res,v_stage,clock_timestamp()) RETURNING attempts.attempt_id INTO v_attempt;
 PERFORM retention_private.project(p_tenant,p_report,clock_timestamp());
 IF p_op IN ('SOURCE_CORRECTION','POLICY_CORRECTION') THEN
 INSERT INTO retention_private.versions(tenant_id,report_id,source_version,receipt_id,source_dek_id,scope_act_id,resolution_id)
 SELECT tenant_id,report_id,source_version,receipt_id,source_dek_id,scope_act_id,resolution_id FROM retention_private.sources WHERE tenant_id=p_tenant AND report_id=p_report;END IF;
 PERFORM spine.apply_report_content_eligibility(p_tenant,p_report,v_res);
 RETURN QUERY SELECT p_status,v_attempt,v_res,s.source_version,s.revision+1,v_stage;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.correct_report_source(p_tenant uuid,p_report uuid,p_version bigint,p_scope_act uuid)
RETURNS TABLE(status text,attempt_id uuid,resolution_id uuid,source_version bigint,revision bigint,staging_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;a retention_private.acts;x retention_private.attempts;p retention_private.policies;c uuid;r retention_private.receipts;v_operation text;v_correction boolean;
BEGIN
 s:=retention_private.lock_source(p_tenant,p_report);
 SELECT * INTO a FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=p_scope_act;
 IF a.operation NOT IN ('SCOPE','SOURCE_CORRECTION','POLICY_CORRECTION') OR a.operation IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 a:=retention_private.check_act(p_tenant,p_report,p_version,p_scope_act,a.operation,a.operation='POLICY_CORRECTION');
 SELECT * INTO x FROM retention_private.attempts WHERE tenant_id=p_tenant AND act_id=p_scope_act;
 IF FOUND THEN RETURN QUERY SELECT 'UNCHANGED'::text,x.attempt_id,x.resolution_id,x.source_version,x.revision,x.staging_id;RETURN;END IF;
 IF s.source_version IS DISTINCT FROM p_version THEN RETURN QUERY SELECT 'CONFLICT'::text,NULL::uuid,NULL::uuid,coalesce(s.source_version,0),coalesce(s.revision,0),NULL::uuid;RETURN;END IF;
 IF a.scope_kind IS DISTINCT FROM 'SINGLE_SEGMENT' OR a.scope_person IS DISTINCT FROM s.person_ref OR s.erasure_state<>'LIVE' THEN
 RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
 IF s.policy_id IS NULL THEN
  SELECT * INTO p FROM retention_private.policies WHERE tenant_id=p_tenant;
  IF p.policy_id IS NULL THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
  SELECT * INTO STRICT r FROM retention_private.receipts WHERE tenant_id=p_tenant AND receipt_id=s.receipt_id;
  INSERT INTO spine.retention_clocks(tenant_id,subject_ref,data_class,policy_ref,expires_at) VALUES(p_tenant,'report:'||p_report::text,'report_content',p.policy_ref,r.first_received_at+p.lifetime) RETURNING clock_id INTO c;
  UPDATE retention_private.sources SET policy_id=p.policy_id,clock_id=c,projection_at=clock_timestamp(),projected_deadline=r.first_received_at+p.lifetime WHERE tenant_id=p_tenant AND report_id=p_report;
 END IF;
 v_correction:=a.operation IN ('SOURCE_CORRECTION','POLICY_CORRECTION') OR s.scope_act_id IS NOT NULL;
 v_operation:=CASE WHEN v_correction AND a.operation='SCOPE' THEN 'SOURCE_CORRECTION' ELSE a.operation END;
 IF v_correction THEN
  UPDATE retention_private.sources SET source_version=s.source_version+1 WHERE tenant_id=p_tenant AND report_id=p_report;
 END IF;
 UPDATE retention_private.sources SET scope_act_id=p_scope_act,authority_state='QUALIFIED' WHERE tenant_id=p_tenant AND report_id=p_report;
 RETURN QUERY SELECT * FROM retention_private.record_transition(p_tenant,p_report,p_scope_act,v_operation,'retention.source_corrected',a.actor_ref,'APPLIED');

EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.control_report_source(p_tenant uuid,p_report uuid,p_revision bigint,p_act uuid,p_cause text,p_pause uuid)
RETURNS TABLE(status text,attempt_id uuid,resolution_id uuid,source_version bigint,revision bigint,staging_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;a retention_private.acts;x retention_private.attempts;e record;i retention_private.intervals;v_t timestamptz;v_pause uuid;v_op text;v_literal text;
BEGIN
 s:=retention_private.lock_source(p_tenant,p_report);v_op:=CASE WHEN p_cause='RESUME' THEN 'RESUME' ELSE 'PAUSE' END;
 a:=retention_private.check_act(p_tenant,p_report,s.source_version,p_act,v_op,false);
 SELECT * INTO x FROM retention_private.attempts WHERE tenant_id=p_tenant AND act_id=p_act;
 IF FOUND THEN RETURN QUERY SELECT 'UNCHANGED'::text,x.attempt_id,x.resolution_id,x.source_version,x.revision,x.staging_id;RETURN;END IF;
 IF s.revision IS DISTINCT FROM p_revision THEN RETURN QUERY SELECT 'CONFLICT'::text,NULL::uuid,NULL::uuid,coalesce(s.source_version,0),coalesce(s.revision,0),NULL::uuid;RETURN;END IF;
 v_t:=clock_timestamp();SELECT * INTO e FROM retention_private.evaluate(p_tenant,p_report,v_t);
 IF e.clock_state='UNOBSERVABLE' OR s.erasure_state<>'LIVE' THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
 IF p_cause='RESUME' THEN
  SELECT * INTO i FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND pause_id=p_pause FOR UPDATE;
  IF i.pause_id IS NULL OR i.ended_at IS NOT NULL OR i.cause='hold' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
  UPDATE retention_private.intervals SET ended_at=v_t,resume_act_id=p_act WHERE tenant_id=p_tenant AND pause_id=p_pause;
  IF i.tolling THEN UPDATE spine.retention_pauses SET resumed_at=v_t WHERE tenant_id=p_tenant AND pause_id=p_pause;END IF;
  v_literal:='retention.clock_resumed';
 ELSE
  IF p_cause NOT IN ('discovery','restore','exit') OR a.cause IS DISTINCT FROM p_cause OR p_pause IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
  v_pause:=gen_random_uuid();
  IF e.clock_state<>'EXPIRED' THEN INSERT INTO spine.retention_pauses(pause_id,tenant_id,clock_id,cause,paused_at) VALUES(v_pause,p_tenant,s.clock_id,p_cause,v_t);END IF;
  INSERT INTO retention_private.intervals(tenant_id,report_id,pause_id,act_id,cause,started_at,tolling) VALUES(p_tenant,p_report,v_pause,p_act,p_cause,v_t,e.clock_state<>'EXPIRED');
  v_literal:='retention.clock_paused';
 END IF;
 RETURN QUERY SELECT * FROM retention_private.record_transition(p_tenant,p_report,p_act,v_op,v_literal,a.actor_ref,'APPLIED');
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.hold_report_source(p_tenant uuid,p_report uuid,p_revision bigint,p_scope_act uuid,p_two_act uuid,p_hold uuid)
RETURNS TABLE(status text,attempt_id uuid,resolution_id uuid,source_version bigint,revision bigint,staging_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;a retention_private.acts;scope_a retention_private.acts;x retention_private.attempts;e record;i retention_private.intervals;
 v_t timestamptz;v_id uuid;v_pause uuid;v_op text;v_literal text;
BEGIN
 s:=retention_private.lock_source(p_tenant,p_report);v_op:=CASE WHEN p_hold IS NULL THEN 'HOLD_PLACE' ELSE 'HOLD_LIFT' END;
 a:=retention_private.check_act(p_tenant,p_report,s.source_version,p_two_act,v_op,true);
 SELECT * INTO x FROM retention_private.attempts WHERE tenant_id=p_tenant AND act_id=p_two_act;
 IF FOUND THEN RETURN QUERY SELECT 'UNCHANGED'::text,x.attempt_id,x.resolution_id,x.source_version,x.revision,x.staging_id;RETURN;END IF;
 IF s.revision IS DISTINCT FROM p_revision THEN RETURN QUERY SELECT 'CONFLICT'::text,NULL::uuid,NULL::uuid,coalesce(s.source_version,0),coalesce(s.revision,0),NULL::uuid;RETURN;END IF;
 v_t:=clock_timestamp();SELECT * INTO e FROM retention_private.evaluate(p_tenant,p_report,v_t);
 IF e.clock_state='UNOBSERVABLE' OR s.erasure_state<>'LIVE' THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
 IF p_hold IS NULL THEN
  SELECT * INTO scope_a FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=p_scope_act;
  IF scope_a.act_id IS DISTINCT FROM s.scope_act_id OR scope_a.scope_kind<>'SINGLE_SEGMENT' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
  INSERT INTO spine.legal_holds(tenant_id,scope,placed_by,two_person_review,placed_at)
  VALUES(p_tenant,jsonb_build_object('report_id',p_report,'source_version',s.source_version,'scope_act_id',p_scope_act),a.actor_ref,
  jsonb_build_object('act_id',p_two_act,'second_actor_ref',a.second_actor_ref),v_t) RETURNING hold_id INTO v_id;
  v_pause:=gen_random_uuid();
  IF e.clock_state<>'EXPIRED' THEN INSERT INTO spine.retention_pauses(pause_id,tenant_id,clock_id,cause,paused_at) VALUES(v_pause,p_tenant,s.clock_id,'hold',v_t);END IF;
  INSERT INTO retention_private.intervals(tenant_id,report_id,pause_id,act_id,cause,started_at,tolling,hold_id) VALUES(p_tenant,p_report,v_pause,p_two_act,'hold',v_t,e.clock_state<>'EXPIRED',v_id);
  v_literal:='retention.hold_placed';
 ELSE
  IF p_scope_act IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
  SELECT * INTO i FROM retention_private.intervals WHERE tenant_id=p_tenant AND report_id=p_report AND hold_id=p_hold FOR UPDATE;
  IF i.pause_id IS NULL OR i.ended_at IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
  UPDATE retention_private.intervals SET ended_at=v_t,resume_act_id=p_two_act WHERE tenant_id=p_tenant AND pause_id=i.pause_id;
  IF i.tolling THEN UPDATE spine.retention_pauses SET resumed_at=v_t WHERE tenant_id=p_tenant AND pause_id=i.pause_id;END IF;
  UPDATE spine.legal_holds SET lifted_at=v_t WHERE tenant_id=p_tenant AND hold_id=p_hold;
  v_literal:='retention.hold_lifted';
 END IF;
 RETURN QUERY SELECT * FROM retention_private.record_transition(p_tenant,p_report,p_two_act,v_op,v_literal,a.actor_ref,'APPLIED');
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
-- Work enumeration deliberately includes unresolved heads: failures are duties,
-- not quietly filtered successes. Python owns one transaction per returned row.
CREATE FUNCTION spine.report_retention_work(p_tenant uuid)
RETURNS TABLE(report_id uuid,source_version bigint,revision bigint)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 PERFORM retention_private.auth(p_tenant,'WORKER');
 RETURN QUERY SELECT s.report_id,s.source_version,s.revision FROM retention_private.sources s
 WHERE s.tenant_id=p_tenant AND s.erasure_state='LIVE' ORDER BY s.report_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.prepare_due_report_act(p_tenant uuid,p_report uuid,p_version bigint,p_revision bigint)
RETURNS TABLE(status text,erasure_act_id uuid,attempt_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;e record;a uuid;v_id uuid;v_actor text;v_t timestamptz;
BEGIN
 v_actor:=retention_private.auth(p_tenant,'WORKER');s:=retention_private.lock_source(p_tenant,p_report);v_t:=clock_timestamp();
 IF s.report_id IS NULL OR s.source_version IS DISTINCT FROM p_version OR s.revision IS DISTINCT FROM p_revision THEN
 RETURN QUERY SELECT 'CONFLICT'::text,NULL::uuid,NULL::uuid;RETURN;END IF;
 SELECT * INTO e FROM retention_private.evaluate(p_tenant,p_report,v_t);
 IF e.clock_state='UNOBSERVABLE' THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid;RETURN;END IF;
 IF s.erasure_state<>'LIVE' OR e.clock_state<>'EXPIRED' OR e.keep_active THEN
 RETURN QUERY SELECT 'WAITING'::text,NULL::uuid,NULL::uuid;RETURN;END IF;
 INSERT INTO retention_private.acts(tenant_id,report_id,source_version,operation,actor_login,actor_ref)
 VALUES(p_tenant,p_report,p_version,'ERASE',(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER),v_actor) RETURNING act_id INTO a;
 INSERT INTO retention_private.attempts(tenant_id,act_id,report_id,source_version,revision,status)
 VALUES(p_tenant,a,p_report,p_version,p_revision,'READY') RETURNING attempts.attempt_id INTO v_id;
 RETURN QUERY SELECT 'READY'::text,a,v_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.report_retained_attempt(p_tenant uuid,p_attempt uuid)
RETURNS TABLE(status text,attempt_id uuid,resolution_id uuid,source_version bigint,revision bigint,staging_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; a retention_private.attempts;ac retention_private.acts;
BEGIN
 IF EXISTS(SELECT 1 FROM retention_private.principals WHERE tenant_id=p_tenant AND login_oid=(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) AND purpose='OPERATOR') THEN PERFORM retention_private.auth(p_tenant,'OPERATOR');ELSE PERFORM retention_private.ingress_auth(p_tenant);END IF;
 SELECT * INTO a FROM retention_private.attempts WHERE tenant_id=p_tenant AND attempts.attempt_id=p_attempt;
 IF a.attempt_id IS NULL THEN RETURN QUERY SELECT 'UNKNOWN_COMMIT'::text,NULL::uuid,NULL::uuid,NULL::bigint,NULL::bigint,NULL::uuid;RETURN;END IF;
 SELECT * INTO STRICT ac FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=a.act_id;
 IF ac.actor_login<>(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) OR a.status='READY' THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 RETURN QUERY SELECT a.status,a.attempt_id,a.resolution_id,a.source_version,a.revision,a.staging_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;

-- Same lock order for ordinary and protected report families. All member keys
-- are locked in UUID order before any content is cleared. No guessed class.
CREATE FUNCTION retention_private.scrub_slice(p_tenant uuid,p_card uuid,p_person text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; k spine.dek_registry;v_count bigint;v_reports bigint;v_prose bigint;
BEGIN
 PERFORM 1 FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=p_card AND person_ref=coalesce(p_person,'anonymous') ORDER BY dek_id FOR UPDATE;
 SELECT count(*) INTO v_count FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=p_card AND person_ref=coalesce(p_person,'anonymous');
 IF v_count=0 OR EXISTS(SELECT 1 FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=p_card AND person_ref=coalesce(p_person,'anonymous') AND data_class NOT IN ('report_content','ai_prose')) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 SELECT count(*) INTO v_reports FROM spine.reports WHERE tenant_id=p_tenant AND card_id=p_card AND coalesce(reporter_ref,'anonymous')=coalesce(p_person,'anonymous');
 SELECT count(*) INTO v_prose FROM spine.ai_prose WHERE tenant_id=p_tenant AND card_id=p_card AND coalesce(person_ref,'anonymous')=coalesce(p_person,'anonymous');
 FOR k IN SELECT * FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=p_card AND person_ref=coalesce(p_person,'anonymous') ORDER BY dek_id LOOP
  IF (k.data_class='report_content' AND v_reports=0) OR (k.data_class='ai_prose' AND v_prose=0) THEN
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 END LOOP;
 UPDATE spine.reports SET content_text='' WHERE tenant_id=p_tenant AND card_id=p_card AND coalesce(reporter_ref,'anonymous')=coalesce(p_person,'anonymous');
 UPDATE spine.ai_prose SET prose='{}'::json WHERE tenant_id=p_tenant AND card_id=p_card AND coalesce(person_ref,'anonymous')=coalesce(p_person,'anonymous');
 UPDATE spine.dek_registry SET wrapped_dek=''::bytea,shredded_at=coalesce(shredded_at,clock_timestamp()) WHERE tenant_id=p_tenant AND card_id=p_card AND person_ref=coalesce(p_person,'anonymous');
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.erase_report_slice(p_tenant uuid,p_report uuid,p_version bigint,p_revision bigint,p_act uuid)
RETURNS TABLE(status text,attempt_id uuid,resolution_id uuid,source_version bigint,revision bigint,staging_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;a retention_private.acts;at retention_private.attempts;e record;v_actor text;v_t timestamptz;v_stage uuid;v_res uuid;v_target_res uuid;other retention_private.sources;
BEGIN
 s:=retention_private.lock_source(p_tenant,p_report);
 IF s.report_id IS NULL THEN RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,0::bigint,0::bigint,NULL::uuid;RETURN;END IF;
 SELECT * INTO a FROM retention_private.acts WHERE tenant_id=p_tenant AND act_id=p_act;
 SELECT * INTO at FROM retention_private.attempts WHERE tenant_id=p_tenant AND act_id=p_act FOR UPDATE;
 IF a.act_id IS NULL OR a.report_id<>p_report OR a.source_version<>p_version OR a.operation<>'ERASE' OR a.actor_login<>(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 IF at.status IN ('PREPARED','APPLIED') THEN
 RETURN QUERY SELECT 'UNCHANGED'::text,at.attempt_id,at.resolution_id,at.source_version,at.revision,at.staging_id;RETURN;END IF;
 IF s.source_version<>p_version OR s.revision<>p_revision THEN
 RETURN QUERY SELECT 'CONFLICT'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
 IF at.status='READY' THEN v_actor:=retention_private.auth(p_tenant,'WORKER');
 ELSE v_actor:=retention_private.auth(p_tenant,'OPERATOR');
 IF a.second_login IS NULL OR a.second_login=a.actor_login OR a.second_actor_ref=a.actor_ref THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;END IF;
 v_t:=clock_timestamp();
 -- Every registered source in the physical slice must authorize the same
 -- operation. An unresolved sibling cannot be erased by another head's clock.
 PERFORM 1 FROM retention_private.sources WHERE tenant_id=p_tenant AND card_id=s.card_id AND coalesce(person_ref,'anonymous')=coalesce(s.person_ref,'anonymous') ORDER BY report_id FOR UPDATE;
 FOR other IN SELECT * FROM retention_private.sources WHERE tenant_id=p_tenant AND card_id=s.card_id AND coalesce(person_ref,'anonymous')=coalesce(s.person_ref,'anonymous') ORDER BY report_id LOOP
  SELECT * INTO e FROM retention_private.evaluate(p_tenant,other.report_id,v_t);
  IF e.clock_state='UNOBSERVABLE' OR e.keep_active OR other.erasure_state<>'LIVE' OR (at.status='READY' AND e.clock_state<>'EXPIRED') THEN
  RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
 END LOOP;
 IF EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=p_tenant AND r.card_id=s.card_id AND coalesce(r.reporter_ref,'anonymous')=coalesce(s.person_ref,'anonymous') AND NOT EXISTS(SELECT 1 FROM retention_private.sources x WHERE x.tenant_id=r.tenant_id AND x.report_id=r.report_id)) THEN
 RETURN QUERY SELECT 'UNOBSERVABLE'::text,NULL::uuid,NULL::uuid,s.source_version,s.revision,NULL::uuid;RETURN;END IF;
 PERFORM retention_private.scrub_slice(p_tenant,s.card_id,s.person_ref);
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload) VALUES(p_tenant,s.card_id,'retention.shredded',jsonb_build_object('report_id',p_report,'source_version',s.source_version,'act_id',p_act,'_actor',jsonb_build_object('type',CASE WHEN at.status='READY' THEN 'system_job' ELSE 'human' END,'ref',v_actor))) RETURNING event_staging.staging_id INTO v_stage;
 INSERT INTO retention_private.resolutions(tenant_id,report_id,source_version,revision,operation,act_id,receipt_id,policy_id,prior_resolution_id,staging_id,actor_ref)
 VALUES(p_tenant,p_report,s.source_version,s.revision+1,'ERASE',p_act,s.receipt_id,s.policy_id,s.resolution_id,v_stage,v_actor) RETURNING resolutions.resolution_id INTO v_res;
 v_target_res:=v_res;
 IF at.attempt_id IS NULL THEN
 INSERT INTO retention_private.attempts(tenant_id,act_id,report_id,source_version,revision,status,resolution_id,staging_id,prepared_at)
 VALUES(p_tenant,p_act,p_report,s.source_version,s.revision+1,'PREPARED',v_res,v_stage,v_t) RETURNING * INTO at;
 ELSE UPDATE retention_private.attempts SET status='PREPARED',revision=s.revision+1,resolution_id=v_res,staging_id=v_stage,prepared_at=v_t WHERE tenant_id=p_tenant AND attempts.attempt_id=at.attempt_id RETURNING * INTO at;END IF;
 FOR other IN SELECT * FROM retention_private.sources WHERE tenant_id=p_tenant AND card_id=s.card_id AND coalesce(person_ref,'anonymous')=coalesce(s.person_ref,'anonymous') ORDER BY report_id LOOP
  IF other.report_id=p_report THEN
   v_res:=v_target_res;
   UPDATE retention_private.sources SET revision=revision+1,resolution_id=v_res,erasure_resolution_id=v_res,erasure_state=CASE WHEN a.second_login IS NULL THEN 'LAWFULLY_CLOCK_ERASED' ELSE 'LAWFULLY_OTHER_ERASED' END WHERE tenant_id=p_tenant AND report_id=other.report_id;
  ELSE
   INSERT INTO retention_private.resolutions(tenant_id,report_id,source_version,revision,operation,act_id,receipt_id,policy_id,prior_resolution_id,staging_id,actor_ref)
   VALUES(p_tenant,other.report_id,other.source_version,other.revision+1,'SLICE_ERASE',p_act,other.receipt_id,other.policy_id,other.resolution_id,v_stage,v_actor) RETURNING resolution_id INTO v_res;
   UPDATE retention_private.sources SET revision=revision+1,resolution_id=v_res,erasure_resolution_id=v_res,erasure_state=CASE WHEN a.second_login IS NULL THEN 'LAWFULLY_CLOCK_ERASED' ELSE 'LAWFULLY_OTHER_ERASED' END WHERE tenant_id=p_tenant AND report_id=other.report_id;
  END IF;
  PERFORM spine.apply_report_content_eligibility(p_tenant,other.report_id,v_res);
 END LOOP;
 RETURN QUERY SELECT 'PREPARED'::text,at.attempt_id,at.resolution_id,at.source_version,at.revision,at.staging_id;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.shred_bound_slice(p_tenant uuid,p_dek uuid) RETURNS TABLE(status text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; k spine.dek_registry;s retention_private.sources;a retention_private.attempts;ac retention_private.acts;r record;
BEGIN
 IF EXISTS(SELECT 1 FROM retention_private.principals WHERE tenant_id=p_tenant AND login_oid=(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) AND purpose='OPERATOR') THEN PERFORM retention_private.auth(p_tenant,'OPERATOR');ELSE PERFORM retention_private.ingress_auth(p_tenant);END IF;
 SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=p_tenant AND dek_id=p_dek;
 IF k.dek_id IS NULL OR k.card_id IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=p_tenant AND card_id=k.card_id AND coalesce(person_ref,'anonymous')=k.person_ref ORDER BY report_id LIMIT 1;
 IF s.report_id IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 s:=retention_private.lock_source(p_tenant,s.report_id);
 SELECT x.* INTO a FROM retention_private.attempts x JOIN retention_private.acts y USING(tenant_id,act_id)
 WHERE x.tenant_id=p_tenant AND x.report_id=s.report_id AND x.status='READY' AND x.owner_xid=pg_current_xact_id() AND x.owner_backend=pg_backend_pid()
 AND y.actor_login=(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) ORDER BY x.attempt_id LIMIT 1;
 IF a.attempt_id IS NULL THEN
 SELECT * INTO ac FROM retention_private.acts WHERE tenant_id=p_tenant AND report_id=s.report_id AND source_version=s.source_version AND operation='ERASE' AND actor_login=(SELECT oid FROM pg_roles WHERE rolname=SESSION_USER) AND owner_xid=pg_current_xact_id() AND owner_backend=pg_backend_pid() AND second_login IS NOT NULL ORDER BY act_id LIMIT 1;
 IF ac.act_id IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;
 a.act_id:=ac.act_id;END IF;
 SELECT * INTO r FROM spine.erase_report_slice(p_tenant,s.report_id,s.source_version,s.revision,a.act_id);
 IF r.status<>'PREPARED' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 RETURN QUERY SELECT 'SHREDDED'::text;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
-- A READY preparation is not a committed erasure. Deferred failure rolls back
-- its act/attempt if the caller never completes the slice in this transaction.
CREATE FUNCTION retention_private.attempt_commit() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; a retention_private.attempts;
BEGIN SELECT * INTO a FROM retention_private.attempts WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id;
 IF a.status='READY' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;RETURN NULL;EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE CONSTRAINT TRIGGER report_attempt_commit AFTER INSERT OR UPDATE ON retention_private.attempts DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.attempt_commit();
ALTER TABLE retention_private.attempts ENABLE ALWAYS TRIGGER report_attempt_commit;

-- Native per-run wordless lineage. An old prose row is never retroactively
-- paired to a current head. P/deadline below are the exact retained SOURCE
-- projection used for eligibility, not a new descendant lifetime or clock.
CREATE TABLE retention_private.report_prose_lineage (
 tenant_id uuid NOT NULL,run_id uuid NOT NULL,report_id uuid NOT NULL,
 source_version bigint NOT NULL CHECK(source_version>0),source_revision bigint NOT NULL CHECK(source_revision>0),
 receipt_id uuid NOT NULL,source_dek_id uuid NOT NULL,prose_dek_id uuid NOT NULL,
 policy_id uuid NOT NULL,clock_id uuid NOT NULL,source_resolution_id uuid NOT NULL,
 source_projection_at timestamptz NOT NULL,source_deadline timestamptz NOT NULL,
 evaluated_at timestamptz NOT NULL,deadline_at_evaluation timestamptz NOT NULL,
 clock_state_at_evaluation text NOT NULL CHECK(clock_state_at_evaluation IN ('RUNNING','PAUSED_LAWFULLY')),
 PRIMARY KEY(tenant_id,run_id),UNIQUE(run_id),
 FOREIGN KEY(run_id) REFERENCES spine.ai_runs(run_id),
 FOREIGN KEY(tenant_id,report_id,source_version) REFERENCES retention_private.versions(tenant_id,report_id,source_version),
 FOREIGN KEY(tenant_id,receipt_id) REFERENCES retention_private.receipts(tenant_id,receipt_id),
 FOREIGN KEY(tenant_id,policy_id) REFERENCES retention_private.policies(tenant_id,policy_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id),
 FOREIGN KEY(tenant_id,source_resolution_id) REFERENCES retention_private.resolutions(tenant_id,resolution_id));
ALTER TABLE retention_private.report_prose_lineage OWNER TO spine_retention_owner;
ALTER TABLE retention_private.report_prose_lineage ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.report_prose_lineage FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.report_prose_lineage TO spine_retention_owner USING(true) WITH CHECK(true);
CREATE POLICY native_prose_birth ON retention_private.report_prose_lineage TO spine_ov1b_owner
 USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON retention_private.report_prose_lineage FROM PUBLIC,spine_app;
GRANT SELECT,INSERT ON retention_private.report_prose_lineage TO spine_ov1b_owner;

-- Preserve the sole prose store; old JSONB values gain no reconstructed hash
-- or invented source history. Recreate the existing view with its exact public
-- definition and ACLs below before installation completes.
CREATE TEMP TABLE ret_view_acl ON COMMIT DROP AS SELECT relacl,relowner FROM pg_class WHERE oid='console.card_evidence'::regclass;
DROP VIEW console.card_evidence;
ALTER TABLE spine.ai_prose ALTER COLUMN prose TYPE json USING prose::json;
CREATE FUNCTION retention_private.house_prose_canonical(p_text text) RETURNS text
LANGUAGE plpython3u IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $py$
import json

def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result

def no_constant(_):
    raise ValueError('non-finite JSON constant')
invalid = False
canonical = None
try:
    if not isinstance(p_text, str):
        raise ValueError('missing text')
    value = json.loads(p_text, object_pairs_hook=pairs, parse_int=int,
                       parse_float=float, parse_constant=no_constant)
    if type(value) is not dict or not value:
        raise ValueError('prose root')
    canonical = json.dumps(value, sort_keys=True, ensure_ascii=True,
                           allow_nan=False, separators=(', ', ': '))
    if canonical != p_text:
        raise ValueError('noncanonical representation')
except ValueError:
    invalid = True
if invalid:
    plpy.error('OV_CANONICAL_INVALID', sqlstate='23514')
return canonical
$py$;
CREATE FUNCTION retention_private.run_valid(p_run jsonb) RETURNS boolean
LANGUAGE plpython3u IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $py$
import json
v = json.loads(p_run)
keys = {'step','model_id','model_version','prompt_hash','input_refs','body',
        'confidence','tokens_in','tokens_out','tokens_estimated','latency_ms',
        'source_refs','provider','model_served','abstained','cause'}
prose = {'rationale','detail','category_hint','drafted_question','issue_description',
         'location_or_asset','source_and_timestamp','recommended_first_action',
         'evidence','missing','affected','missing_information','submitted_proof','policy_flags'}
def no_prose(x):
    if isinstance(x, dict):
        return all(k not in prose and k != '_prose_commitment' and no_prose(z) for k,z in x.items())
    if isinstance(x, list):
        return all(no_prose(z) for z in x)
    return True
def refs(x):
    return type(x) is list and bool(x) and all(type(z) is str and bool(z) for z in x)
def nullable_text(x):
    return x is None or type(x) is str
valid = type(v) is dict and set(v) == keys
if valid:
    valid = (v['step'] in ('U1','U2','U3','U4','U5','U6','U7','U8')
       and all(type(v[k]) is str and bool(v[k]) for k in ('model_id','model_version'))
       and type(v['prompt_hash']) is str and len(v['prompt_hash']) == 64
       and all(c in '0123456789abcdef' for c in v['prompt_hash'])
       and refs(v['input_refs']) and refs(v['source_refs'])
       and type(v['body']) is dict and no_prose(v['body'])
       and (v['confidence'] is None or (type(v['confidence']) in (int,float) and 0 <= v['confidence'] <= 1))
       and all(v[k] is None or (type(v[k]) is int and 0 <= v[k] <= 2147483647) for k in ('tokens_in','tokens_out','latency_ms'))
       and type(v['tokens_estimated']) is bool and type(v['abstained']) is bool
       and nullable_text(v['provider']) and nullable_text(v['model_served'])
       and nullable_text(v['cause']) and ((v['cause'] is not None) == v['abstained']))
return valid
$py$;
-- Exact incumbent _prose_slice parsing uses the actual UUID implementation,
-- not PostgreSQL's different UUID grammar. The extra private stdlib imports
-- remain subject to the selected backend's actual import/producer pairing.
CREATE FUNCTION retention_private.report_ancestry_ids(p_refs jsonb) RETURNS uuid[]
LANGUAGE plpython3u IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $py$
import json
import uuid
refs = json.loads(p_refs)
if type(refs) is not list or any(type(ref) is not str for ref in refs):
    plpy.error('OV_BINDING_REFUSED', sqlstate='23514')
ids = set()
for ref in refs:
    if not ref.startswith('report:'):
        continue
    try:
        ids.add(str(uuid.UUID(ref[len('report:'):])))
    except ValueError:
        continue
return sorted(ids)
$py$;
CREATE FUNCTION retention_private.prose_ancestry(p_tenant uuid,p_refs jsonb)
RETURNS TABLE(card_id uuid,person_ref text,report_id uuid)
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $f$
 WITH matches AS (
  SELECT r.report_id,r.card_id,r.reporter_ref FROM spine.reports r
  WHERE p_tenant=spine.current_tenant() AND r.tenant_id=p_tenant
    AND r.report_id=ANY(retention_private.report_ancestry_ids(p_refs))),
 slices AS (
  SELECT r.card_id,r.reporter_ref,count(*) AS report_count,
         min(r.report_id::text)::uuid AS unique_report
  FROM matches r GROUP BY r.card_id,r.reporter_ref)
 SELECT s.card_id,s.reporter_ref,
        CASE WHEN s.report_count=1 THEN s.unique_report ELSE NULL::uuid END
 FROM slices s WHERE (SELECT count(*) FROM slices)=1
$f$;
CREATE FUNCTION retention_private.prose_core(p_tenant uuid,p_card uuid,p_run jsonb,p_canonical text,p_protected boolean)
RETURNS TABLE(status text,run_id uuid,prose_dek_id uuid)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; s retention_private.sources;r spine.reports;c spine.cards;src spine.cards;tr spine.overflow_transfers;k spine.dek_registry;e record;a record;
 v_report uuid;v_body jsonb;v_run uuid;v_dek uuid;v_salt bytea;v_stage uuid;v_store boolean;v_t timestamptz;v_canon text;
BEGIN
 PERFORM retention_private.ingress_auth(p_tenant);
 IF p_run IS NULL OR NOT retention_private.run_valid(p_run) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 -- Validate before mutation even when the source would withhold it. An input
 -- incompatibility is a refusal, never an accepted WITHHELD positive.
 v_canon:=retention_private.house_prose_canonical(p_canonical);
 IF NOT pg_input_is_valid(v_canon,'pg_catalog.jsonb') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_CANONICAL_INVALID';END IF;
 SELECT * INTO a FROM retention_private.prose_ancestry(p_tenant,p_run->'source_refs');
 -- One actual slice need not have one actual report/clock. Ambiguous clock
 -- custody retains structured run/event only, with truthful WITHHELD.
 v_report:=a.report_id;
 IF v_report IS NOT NULL THEN
  SELECT * INTO r FROM spine.reports WHERE tenant_id=p_tenant AND report_id=v_report;
 END IF;
 -- A run can live on another card. Lock both actual parent transfers and
 -- cards in UUID order before the source head/key, avoiding opposite-card
 -- writer cycles while keeping the accepted transfer-before-card order.
 PERFORM 1 FROM spine.overflow_transfers tr0 WHERE tr0.tenant_id=p_tenant AND tr0.card_id IN (p_card,a.card_id) ORDER BY tr0.claim_id FOR UPDATE;
 PERFORM 1 FROM spine.cards c0 WHERE c0.tenant_id=p_tenant AND c0.card_id IN (p_card,a.card_id) ORDER BY c0.card_id FOR UPDATE;
 IF r.report_id IS NOT NULL THEN s:=retention_private.lock_source(p_tenant,v_report);END IF;
 SELECT * INTO c FROM spine.cards WHERE tenant_id=p_tenant AND card_id=p_card;
 IF c.card_id IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 IF a.card_id IS NOT NULL THEN
  SELECT * INTO src FROM spine.cards WHERE tenant_id=p_tenant AND card_id=a.card_id;
  IF src.card_id IS NULL OR p_protected IS DISTINCT FROM (src.overflow_claim_id IS NOT NULL) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  IF p_protected THEN
   SELECT * INTO tr FROM spine.overflow_transfers WHERE tenant_id=p_tenant AND claim_id=src.overflow_claim_id;
   IF tr.state IS DISTINCT FROM 'FINISHED_REPORT' OR tr.card_id IS DISTINCT FROM src.card_id OR
     (r.report_id IS NOT NULL AND (tr.report_id IS DISTINCT FROM r.report_id OR r.overflow_claim_id IS DISTINCT FROM tr.claim_id)) THEN
    RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  ELSIF r.overflow_claim_id IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';
  END IF;
 END IF;
 v_t:=clock_timestamp();v_store:=false;
 IF s.report_id IS NOT NULL AND s.card_id=r.card_id AND s.source_version=1 AND s.authority_state='QUALIFIED' AND s.erasure_state='LIVE' AND s.source_dek_id IS NOT NULL THEN
  SELECT * INTO e FROM retention_private.evaluate(p_tenant,s.report_id,v_t);
  SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=p_tenant AND dek_id=s.source_dek_id FOR UPDATE;
  v_store:=e.clock_state IN ('RUNNING','PAUSED_LAWFULLY') AND k.shredded_at IS NULL AND octet_length(k.wrapped_dek)=32 AND k.salt_commitment=public.digest(k.wrapped_dek,'sha256');
  IF EXISTS(SELECT 1 FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=s.card_id AND person_ref=coalesce(s.person_ref,'anonymous') AND shredded_at IS NOT NULL) THEN v_store:=false;END IF;
 END IF;
 v_body:=p_run->'body';
 IF v_store THEN
  SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=p_tenant AND card_id=s.card_id AND person_ref=coalesce(s.person_ref,'anonymous') AND data_class='ai_prose' FOR UPDATE;
  IF k.dek_id IS NULL THEN
   v_salt:=public.gen_random_bytes(32);
   INSERT INTO spine.dek_registry(tenant_id,card_id,person_ref,data_class,wrapped_dek,salt_commitment,overflow_claim_id,overflow_binding_version)
   VALUES(p_tenant,s.card_id,coalesce(s.person_ref,'anonymous'),'ai_prose',v_salt,public.digest(v_salt,'sha256'),CASE WHEN p_protected THEN tr.claim_id END,CASE WHEN p_protected THEN 2 END) RETURNING dek_id INTO v_dek;
  ELSE v_dek:=k.dek_id;v_salt:=k.wrapped_dek;END IF;
  IF octet_length(v_salt)<>32 THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
  v_body:=v_body||jsonb_build_object('_prose_commitment',jsonb_build_object('hex',encode(public.digest(v_salt||convert_to(v_canon,'UTF8'),'sha256'),'hex'),'alg','sha256-salted-v1','dek_ref',v_dek));
 END IF;
 INSERT INTO spine.ai_runs(tenant_id,card_id,step,model_id,model_version,prompt_hash,input_refs,output,confidence,tokens_in,tokens_out,tokens_estimated,latency_ms,source_refs,provider,model_served)
 VALUES(p_tenant,p_card,p_run->>'step',p_run->>'model_id',p_run->>'model_version',decode(p_run->>'prompt_hash','hex'),p_run->'input_refs',v_body,(p_run->>'confidence')::real,(p_run->>'tokens_in')::integer,(p_run->>'tokens_out')::integer,(p_run->>'tokens_estimated')::boolean,(p_run->>'latency_ms')::integer,p_run->'source_refs',p_run->>'provider',p_run->>'model_served') RETURNING ai_runs.run_id INTO v_run;
 IF v_store THEN
 INSERT INTO spine.ai_prose(run_id,tenant_id,card_id,person_ref,prose,overflow_claim_id,overflow_binding_version)
 VALUES(v_run,p_tenant,s.card_id,s.person_ref,v_canon::json,CASE WHEN p_protected THEN tr.claim_id END,CASE WHEN p_protected THEN 2 END);
  INSERT INTO retention_private.report_prose_lineage(tenant_id,run_id,report_id,source_version,source_revision,receipt_id,source_dek_id,prose_dek_id,policy_id,clock_id,source_resolution_id,source_projection_at,source_deadline,evaluated_at,deadline_at_evaluation,clock_state_at_evaluation)
  VALUES(p_tenant,v_run,s.report_id,s.source_version,s.revision,s.receipt_id,s.source_dek_id,v_dek,s.policy_id,s.clock_id,s.resolution_id,s.projection_at,s.projected_deadline,v_t,e.deadline,e.clock_state);
 END IF;
 INSERT INTO spine.event_staging(tenant_id,card_id,literal,payload)
 VALUES(p_tenant,p_card,CASE WHEN (p_run->>'abstained')::boolean THEN 'understand.abstained' ELSE 'understand.step_completed' END,
 jsonb_build_object('step',p_run->>'step','ai_run_id',v_run,'model',jsonb_build_object('id',p_run->>'model_id','version',p_run->>'model_version'),'model_requested',p_run->>'model_id','model_served',p_run->'model_served','_actor',jsonb_build_object('type','ai_run','ref',v_run))||CASE WHEN (p_run->>'abstained')::boolean THEN jsonb_build_object('cause',p_run->'cause') ELSE '{}'::jsonb END) RETURNING staging_id INTO v_stage;
 RETURN QUERY SELECT CASE WHEN v_store THEN 'STORED' ELSE 'WITHHELD' END,v_run,CASE WHEN v_store THEN v_dek END;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE FUNCTION spine.record_overflow_prose(p_tenant uuid,p_card uuid,p_run jsonb,p_canonical text)
RETURNS TABLE(status text,run_id uuid,prose_dek_id uuid) LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog AS $f$
 SELECT * FROM retention_private.prose_core(p_tenant,p_card,p_run,p_canonical,true)
$f$;
CREATE FUNCTION spine.record_report_prose(p_tenant uuid,p_card uuid,p_run jsonb,p_canonical text)
RETURNS TABLE(status text,run_id uuid,prose_dek_id uuid) LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog AS $f$
 SELECT * FROM retention_private.prose_core(p_tenant,p_card,p_run,p_canonical,false)
$f$;
CREATE VIEW console.card_evidence AS
SELECT a.card_id,a.step,a.model_id,a.model_version,a.confidence,a.latency_ms,a.created_at,
 w.withheld AS evidence_withheld,
 CASE WHEN w.withheld THEN NULL WHEN p.run_id IS NULL THEN a.output ELSE a.output||jsonb_build_object('_prose',p.prose) END AS claim,
 CASE WHEN w.withheld THEN NULL ELSE a.prompt_hash END AS prompt_hash
FROM spine.ai_runs a LEFT JOIN spine.ai_prose p ON p.tenant_id=a.tenant_id AND p.run_id=a.run_id
CROSS JOIN LATERAL (
 SELECT CASE
 WHEN EXISTS(SELECT 1 FROM spine.dek_registry d WHERE d.tenant_id=a.tenant_id AND d.card_id=a.card_id AND d.shredded_at IS NOT NULL) THEN true
 WHEN jsonb_typeof(a.source_refs)<>'array' THEN true
 WHEN jsonb_array_length(a.source_refs)=0 THEN true
 WHEN EXISTS(SELECT 1 FROM jsonb_array_elements_text(a.source_refs) AS r(ref)
  LEFT JOIN spine.reports rp ON rp.tenant_id=a.tenant_id AND rp.report_id=spine.try_uuid(CASE WHEN r.ref LIKE 'report:%' THEN substring(r.ref from 8) END)
  LEFT JOIN spine.dek_registry d2 ON d2.tenant_id=a.tenant_id AND d2.card_id=rp.card_id AND d2.shredded_at IS NOT NULL
  WHERE rp.report_id IS NULL OR rp.shield_level='elevated' OR d2.card_id IS NOT NULL) THEN true ELSE false END AS withheld OFFSET 0
) w WHERE a.tenant_id=spine.current_tenant();
ALTER VIEW console.card_evidence OWNER TO spine_console_owner;
ALTER VIEW console.card_evidence SET(security_invoker=false,security_barrier=true);
GRANT SELECT(run_id,tenant_id,prose) ON spine.ai_prose TO spine_console_owner;
REVOKE ALL ON console.card_evidence FROM PUBLIC,spine_app,spine_console_reader;
-- Restore only the actual prior read ACL, never add a speculative reader.
DO $acl$
DECLARE a record;v_role text;
BEGIN
 FOR a IN SELECT x.* FROM ret_view_acl z CROSS JOIN LATERAL aclexplode(coalesce(z.relacl,acldefault('r',z.relowner))) x LOOP
  IF a.grantee=(SELECT oid FROM pg_roles WHERE rolname='spine_console_owner') THEN CONTINUE;END IF;
  IF a.privilege_type<>'SELECT' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_VIEW_ACL_UNQUALIFIED';END IF;
  v_role:=CASE WHEN a.grantee=0 THEN 'PUBLIC' ELSE (SELECT quote_ident(rolname) FROM pg_roles WHERE oid=a.grantee) END;
  IF v_role IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_VIEW_ACL_UNQUALIFIED';END IF;
  EXECUTE 'GRANT SELECT ON console.card_evidence TO '||v_role||CASE WHEN a.is_grantable THEN ' WITH GRANT OPTION' ELSE '' END;
 END LOOP;
END $acl$;

-- Every committed prose row is paired to exactly its actual source slice/key
-- and immutable run commitment. Folding may later prune the event-staging row;
-- birth-time checks do not install a prune-blocking FK on that ephemeral table.
CREATE FUNCTION retention_private.prose_commit() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; p spine.ai_prose;r spine.ai_runs;k spine.dek_registry;s retention_private.sources;a record;l retention_private.report_prose_lineage;rc retention_private.receipts;pol retention_private.policies;cl spine.retention_clocks;z retention_private.resolutions;e record;e_birth record;v_t timestamptz;
BEGIN
 SELECT * INTO p FROM spine.ai_prose WHERE tenant_id=NEW.tenant_id AND run_id=NEW.run_id;
 SELECT * INTO r FROM spine.ai_runs WHERE tenant_id=NEW.tenant_id AND run_id=NEW.run_id;
 IF p.run_id IS NULL OR r.run_id IS NULL OR jsonb_typeof(r.source_refs)<>'array' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 SELECT * INTO a FROM retention_private.prose_ancestry(p.tenant_id,r.source_refs);
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=p.tenant_id AND report_id=a.report_id;
 SELECT * INTO l FROM retention_private.report_prose_lineage WHERE tenant_id=p.tenant_id AND run_id=p.run_id;
 IF l.run_id IS NULL OR s.report_id IS NULL THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 SELECT * INTO e_birth FROM retention_private.evaluate(p.tenant_id,s.report_id,l.evaluated_at);
 SELECT * INTO rc FROM retention_private.receipts WHERE tenant_id=p.tenant_id AND receipt_id=l.receipt_id;
 SELECT * INTO pol FROM retention_private.policies WHERE tenant_id=p.tenant_id AND policy_id=l.policy_id;
 SELECT * INTO cl FROM spine.retention_clocks WHERE tenant_id=p.tenant_id AND clock_id=l.clock_id;
 SELECT * INTO z FROM retention_private.resolutions WHERE tenant_id=p.tenant_id AND resolution_id=l.source_resolution_id;
 v_t:=clock_timestamp();
 SELECT * INTO e FROM retention_private.evaluate(p.tenant_id,s.report_id,v_t);
 SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=p.tenant_id AND card_id=p.card_id AND person_ref=coalesce(p.person_ref,'anonymous') AND data_class='ai_prose';
 IF a.card_id IS NULL OR a.report_id IS NULL OR a.card_id<>p.card_id OR a.person_ref IS DISTINCT FROM p.person_ref OR s.report_id IS NULL OR s.card_id<>p.card_id
 OR l.run_id IS NULL OR l.report_id IS DISTINCT FROM s.report_id OR l.source_version IS DISTINCT FROM s.source_version
 OR l.source_revision IS DISTINCT FROM s.revision OR l.receipt_id IS DISTINCT FROM s.receipt_id
 OR l.source_dek_id IS DISTINCT FROM s.source_dek_id OR l.policy_id IS DISTINCT FROM s.policy_id
 OR l.clock_id IS DISTINCT FROM s.clock_id OR l.source_resolution_id IS DISTINCT FROM s.resolution_id
 OR l.source_projection_at IS DISTINCT FROM s.projection_at OR l.source_deadline IS DISTINCT FROM s.projected_deadline
 OR rc.receipt_id IS NULL OR rc.report_id IS DISTINCT FROM s.report_id OR pol.policy_id IS NULL OR cl.clock_id IS NULL
 OR cl.subject_ref IS DISTINCT FROM 'report:'||s.report_id::text OR cl.policy_ref IS DISTINCT FROM pol.policy_ref
 OR cl.expires_at IS DISTINCT FROM l.source_deadline OR z.resolution_id IS NULL
 OR z.report_id IS DISTINCT FROM s.report_id OR z.source_version IS DISTINCT FROM l.source_version
 OR z.revision IS DISTINCT FROM l.source_revision OR z.receipt_id IS DISTINCT FROM l.receipt_id OR z.policy_id IS DISTINCT FROM l.policy_id
 OR l.evaluated_at<rc.first_received_at OR l.evaluated_at<l.source_projection_at OR l.evaluated_at>v_t
 OR l.clock_state_at_evaluation NOT IN ('RUNNING','PAUSED_LAWFULLY')
 OR e_birth.deadline IS DISTINCT FROM l.deadline_at_evaluation OR e_birth.clock_state IS DISTINCT FROM l.clock_state_at_evaluation
 OR e.clock_state IS NULL OR e.clock_state NOT IN ('RUNNING','PAUSED_LAWFULLY')
 OR NOT EXISTS(SELECT 1 FROM retention_private.versions v WHERE v.tenant_id=l.tenant_id AND v.report_id=l.report_id AND v.source_version=l.source_version AND v.receipt_id=l.receipt_id AND v.source_dek_id IS NOT DISTINCT FROM l.source_dek_id) OR coalesce(s.person_ref,'anonymous')<>coalesce(p.person_ref,'anonymous') OR s.source_version<>1 OR s.erasure_state<>'LIVE' OR
 k.dek_id IS NULL OR l.prose_dek_id IS DISTINCT FROM k.dek_id OR k.shredded_at IS NOT NULL OR octet_length(k.wrapped_dek)<>32 OR k.salt_commitment IS DISTINCT FROM public.digest(k.wrapped_dek,'sha256') OR
 r.output->'_prose_commitment' IS DISTINCT FROM jsonb_build_object('alg','sha256-salted-v1','hex',encode(public.digest(k.wrapped_dek||convert_to(p.prose::text,'UTF8'),'sha256'),'hex'),'dek_ref',k.dek_id) OR
 NOT EXISTS(SELECT 1 FROM spine.event_staging WHERE tenant_id=r.tenant_id AND card_id=r.card_id AND literal IN ('understand.step_completed','understand.abstained') AND payload->>'ai_run_id'=r.run_id::text) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='OV_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE CONSTRAINT TRIGGER report_prose_commit AFTER INSERT ON spine.ai_prose DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.prose_commit();
ALTER TABLE spine.ai_prose ENABLE ALWAYS TRIGGER report_prose_commit;
CREATE CONSTRAINT TRIGGER report_lineage_commit AFTER INSERT ON retention_private.report_prose_lineage DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.prose_commit();
ALTER TABLE retention_private.report_prose_lineage ENABLE ALWAYS TRIGGER report_lineage_commit;
CREATE TRIGGER report_lineage_immutable BEFORE UPDATE OR DELETE ON retention_private.report_prose_lineage FOR EACH ROW EXECUTE FUNCTION retention_private.immutable();
ALTER TABLE retention_private.report_prose_lineage ENABLE ALWAYS TRIGGER report_lineage_immutable;
CREATE TRIGGER report_lineage_truncate BEFORE TRUNCATE ON retention_private.report_prose_lineage FOR EACH STATEMENT EXECUTE FUNCTION retention_private.immutable();
ALTER TABLE retention_private.report_prose_lineage ENABLE ALWAYS TRIGGER report_lineage_truncate;
CREATE FUNCTION retention_private.commitment_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF NEW.output ? '_prose_commitment' AND current_user<>'spine_ov1b_owner' THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER report_commitment_guard BEFORE INSERT ON spine.ai_runs FOR EACH ROW EXECUTE FUNCTION retention_private.commitment_guard();
ALTER TABLE spine.ai_runs ENABLE ALWAYS TRIGGER report_commitment_guard;

-- Registration and private owner privilege are distinct. Column-minimized
-- bridge reach lets the existing shred caller select the real registered path.
GRANT SELECT(tenant_id,report_id,source_dek_id) ON spine.report_content_eligibility TO spine_app;
CREATE FUNCTION retention_private.registered_mutation_guard() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_registered boolean;v_card uuid;v_tenant uuid;v_person text;
BEGIN
 v_tenant:=CASE WHEN TG_OP='DELETE' THEN OLD.tenant_id ELSE NEW.tenant_id END;
 v_card:=CASE WHEN TG_OP='DELETE' THEN OLD.card_id ELSE NEW.card_id END;
 IF TG_TABLE_NAME='reports' THEN
  v_registered:=EXISTS(SELECT 1 FROM spine.report_content_eligibility WHERE tenant_id=v_tenant AND report_id=CASE WHEN TG_OP='DELETE' THEN OLD.report_id ELSE NEW.report_id END);
 ELSIF TG_TABLE_NAME='dek_registry' THEN
  v_person:=CASE WHEN TG_OP='DELETE' THEN OLD.person_ref ELSE NEW.person_ref END;
  v_registered:=EXISTS(SELECT 1 FROM spine.report_content_eligibility b JOIN spine.reports r ON r.tenant_id=b.tenant_id AND r.report_id=b.report_id WHERE b.tenant_id=v_tenant AND r.card_id=v_card AND coalesce(r.reporter_ref,'anonymous')=v_person);
 ELSE
  v_person:=CASE WHEN TG_OP='DELETE' THEN OLD.person_ref ELSE NEW.person_ref END;
  v_registered:=EXISTS(SELECT 1 FROM spine.report_content_eligibility b JOIN spine.reports r ON r.tenant_id=b.tenant_id AND r.report_id=b.report_id WHERE b.tenant_id=v_tenant AND r.card_id=v_card AND coalesce(r.reporter_ref,'anonymous')=coalesce(v_person,'anonymous'));
 END IF;
 IF NOT v_registered THEN RETURN CASE WHEN TG_OP='DELETE' THEN OLD ELSE NEW END;END IF;
 IF TG_OP='DELETE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF TG_OP='INSERT' THEN
  IF TG_TABLE_NAME IN ('dek_registry','ai_prose') AND current_user<>'spine_ov1b_owner' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 ELSE
  IF TG_TABLE_NAME='reports' THEN
   IF (to_jsonb(NEW)-'shield_level') IS DISTINCT FROM (to_jsonb(OLD)-'shield_level') AND current_user<>'spine_retention_owner' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
  ELSIF current_user<>'spine_retention_owner' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';
 ELSIF TG_TABLE_NAME='dek_registry' AND (to_jsonb(NEW)-ARRAY['wrapped_dek','shredded_at']) IS DISTINCT FROM (to_jsonb(OLD)-ARRAY['wrapped_dek','shredded_at']) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';
 ELSIF TG_TABLE_NAME='ai_prose' AND (to_jsonb(NEW)-'prose') IS DISTINCT FROM (to_jsonb(OLD)-'prose') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
  IF TG_TABLE_NAME='dek_registry' AND OLD.shredded_at IS NOT NULL AND (NEW.shredded_at IS DISTINCT FROM OLD.shredded_at OR NEW.wrapped_dek<>''::bytea) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER report_registered_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.reports FOR EACH ROW EXECUTE FUNCTION retention_private.registered_mutation_guard();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER report_registered_guard;
CREATE TRIGGER dek_registered_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.dek_registry FOR EACH ROW EXECUTE FUNCTION retention_private.registered_mutation_guard();
ALTER TABLE spine.dek_registry ENABLE ALWAYS TRIGGER dek_registered_guard;
CREATE TRIGGER prose_registered_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.ai_prose FOR EACH ROW EXECUTE FUNCTION retention_private.registered_mutation_guard();
ALTER TABLE spine.ai_prose ENABLE ALWAYS TRIGGER prose_registered_guard;
CREATE FUNCTION retention_private.report_birth_commit() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; r spine.reports;s retention_private.sources;rc retention_private.receipts;k spine.dek_registry;
BEGIN
 SELECT * INTO r FROM spine.reports WHERE tenant_id=NEW.tenant_id AND report_id=NEW.report_id;
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=NEW.tenant_id AND report_id=NEW.report_id;
 SELECT * INTO rc FROM retention_private.receipts WHERE tenant_id=s.tenant_id AND receipt_id=s.receipt_id;
 SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=s.tenant_id AND dek_id=s.source_dek_id;
 IF s.report_id IS NULL OR rc.report_id IS DISTINCT FROM r.report_id OR s.card_id<>r.card_id OR
 coalesce(s.person_ref,'anonymous')<>coalesce(r.reporter_ref,'anonymous') OR s.source_version<>1 OR
 (r.overflow_claim_id IS NULL AND NOT retention_private.ordinary_birth_binding(r.tenant_id,r.report_id,(SELECT b.received_staging_id FROM retention_private.ordinary_births b WHERE b.tenant_id=r.tenant_id AND b.report_id=r.report_id),s.receipt_id)) OR
 (r.content_text<>'' AND (k.dek_id IS NULL OR k.card_id<>r.card_id OR k.person_ref<>coalesce(r.reporter_ref,'anonymous') OR k.data_class<>'report_content' OR k.shredded_at IS NOT NULL)) OR
 NOT EXISTS(SELECT 1 FROM spine.event_staging e WHERE e.tenant_id=r.tenant_id AND e.card_id=r.card_id AND e.literal='report.received' AND
 e.payload->>'channel'=r.source_channel AND e.payload->>'tier'=r.verification_tier AND e.payload->'provenance'=r.provenance AND
 e.payload->'_actor'=jsonb_build_object('type','human','ref',coalesce(r.reporter_ref,'anonymous')) AND
 (r.content_text='' OR e.payload->'content_commitment'=jsonb_build_object('alg','sha256-salted-v1','hex',encode(public.digest(k.wrapped_dek||convert_to(r.content_text,'UTF8'),'sha256'),'hex'),'dek_ref',k.dek_id))) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE CONSTRAINT TRIGGER report_birth_commit AFTER INSERT ON spine.reports DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.report_birth_commit();
ALTER TABLE spine.reports ENABLE ALWAYS TRIGGER report_birth_commit;
CREATE FUNCTION retention_private.clock_mutation_guard() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; v_clock uuid;v_tenant uuid;s retention_private.sources;i retention_private.intervals;
BEGIN
 v_tenant:=CASE WHEN TG_OP='DELETE' THEN OLD.tenant_id ELSE NEW.tenant_id END;
 v_clock:=CASE WHEN TG_OP='DELETE' THEN OLD.clock_id ELSE NEW.clock_id END;
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=v_tenant AND clock_id=v_clock;
 IF s.report_id IS NULL THEN RETURN CASE WHEN TG_OP='DELETE' THEN OLD ELSE NEW END;END IF;
 IF TG_OP='DELETE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF TG_TABLE_NAME='retention_clocks' THEN
  IF (to_jsonb(NEW)-ARRAY['expires_at','state']) IS DISTINCT FROM (to_jsonb(OLD)-ARRAY['expires_at','state']) OR
  NEW.expires_at IS DISTINCT FROM s.projected_deadline OR NEW.state IS DISTINCT FROM (CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 ELSE
  IF TG_OP='UPDATE' THEN
   SELECT * INTO i FROM retention_private.intervals WHERE tenant_id=v_tenant AND pause_id=NEW.pause_id;
   IF i.pause_id IS NULL OR (to_jsonb(NEW)-'resumed_at') IS DISTINCT FROM (to_jsonb(OLD)-'resumed_at') OR NEW.resumed_at IS DISTINCT FROM i.ended_at THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
  END IF;
 END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER report_clock_identity_guard BEFORE UPDATE OR DELETE ON spine.retention_clocks FOR EACH ROW EXECUTE FUNCTION retention_private.clock_mutation_guard();
ALTER TABLE spine.retention_clocks ENABLE ALWAYS TRIGGER report_clock_identity_guard;
CREATE TRIGGER report_pause_identity_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.retention_pauses FOR EACH ROW EXECUTE FUNCTION retention_private.clock_mutation_guard();
ALTER TABLE spine.retention_pauses ENABLE ALWAYS TRIGGER report_pause_identity_guard;
CREATE FUNCTION retention_private.pause_commit() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; z spine.retention_pauses;s retention_private.sources;i retention_private.intervals;
BEGIN
 SELECT * INTO z FROM spine.retention_pauses WHERE tenant_id=NEW.tenant_id AND pause_id=NEW.pause_id;
 SELECT * INTO s FROM retention_private.sources WHERE tenant_id=NEW.tenant_id AND clock_id=NEW.clock_id;
 IF s.report_id IS NULL THEN RETURN NULL;END IF;
 SELECT * INTO i FROM retention_private.intervals WHERE tenant_id=NEW.tenant_id AND pause_id=NEW.pause_id;
 IF z.pause_id IS NULL OR i.pause_id IS NULL OR i.report_id<>s.report_id OR NOT i.tolling OR z.cause<>i.cause OR z.paused_at<>i.started_at OR z.resumed_at IS DISTINCT FROM i.ended_at THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE CONSTRAINT TRIGGER report_pause_commit AFTER INSERT OR UPDATE ON spine.retention_pauses DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.pause_commit();
ALTER TABLE spine.retention_pauses ENABLE ALWAYS TRIGGER report_pause_commit;

CREATE FUNCTION retention_private.hold_writer_guard() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF TG_OP='DELETE' AND EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=OLD.tenant_id AND hold_id=OLD.hold_id) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF TG_OP='UPDATE' AND EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=OLD.tenant_id AND hold_id=OLD.hold_id) THEN
  IF (to_jsonb(NEW)-'lifted_at') IS DISTINCT FROM (to_jsonb(OLD)-'lifted_at') OR
   NOT EXISTS(SELECT 1 FROM retention_private.intervals WHERE tenant_id=OLD.tenant_id AND hold_id=OLD.hold_id AND ended_at IS NOT DISTINCT FROM NEW.lifted_at) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;
 END IF;RETURN CASE WHEN TG_OP='DELETE' THEN OLD ELSE NEW END;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER report_hold_guard BEFORE UPDATE OR DELETE ON spine.legal_holds FOR EACH ROW EXECUTE FUNCTION retention_private.hold_writer_guard();
ALTER TABLE spine.legal_holds ENABLE ALWAYS TRIGGER report_hold_guard;

-- Retained history is append-only. Only second-person approval fields on a
-- pending native act can change, and only the private qualified function does.
CREATE TRIGGER ret_principals_immutable BEFORE UPDATE OR DELETE ON retention_private.principals FOR EACH ROW EXECUTE FUNCTION retention_private.immutable();
CREATE TRIGGER ret_policies_immutable BEFORE UPDATE OR DELETE ON retention_private.policies FOR EACH ROW EXECUTE FUNCTION retention_private.immutable();
CREATE TRIGGER ret_versions_immutable BEFORE UPDATE OR DELETE ON retention_private.versions FOR EACH ROW EXECUTE FUNCTION retention_private.immutable();
CREATE TRIGGER ret_resolutions_immutable BEFORE UPDATE OR DELETE ON retention_private.resolutions FOR EACH ROW EXECUTE FUNCTION retention_private.immutable();
ALTER TABLE retention_private.principals ENABLE ALWAYS TRIGGER ret_principals_immutable;
ALTER TABLE retention_private.policies ENABLE ALWAYS TRIGGER ret_policies_immutable;
ALTER TABLE retention_private.versions ENABLE ALWAYS TRIGGER ret_versions_immutable;
ALTER TABLE retention_private.resolutions ENABLE ALWAYS TRIGGER ret_resolutions_immutable;

CREATE FUNCTION retention_private.transfer_mutation_guard() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF TG_OP IN ('DELETE','TRUNCATE') OR (TG_OP='UPDATE' AND OLD.state IN ('FINISHED_REPORT','FINISHED_DEAD_LETTER')) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF current_user<>'spine_ov1b_owner' THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 IF TG_OP='UPDATE' AND (to_jsonb(NEW)-ARRAY['state','card_id','dek_id','report_id','received_staging_id','quarantine_id']) IS DISTINCT FROM (to_jsonb(OLD)-ARRAY['state','card_id','dek_id','report_id','received_staging_id','quarantine_id']) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ov_transfer_mutation BEFORE INSERT OR UPDATE OR DELETE ON spine.overflow_transfers FOR EACH ROW EXECUTE FUNCTION retention_private.transfer_mutation_guard();
ALTER TABLE spine.overflow_transfers ENABLE ALWAYS TRIGGER ov_transfer_mutation;
CREATE TRIGGER ov_transfer_truncate BEFORE TRUNCATE ON spine.overflow_transfers FOR EACH STATEMENT EXECUTE FUNCTION retention_private.transfer_mutation_guard();
ALTER TABLE spine.overflow_transfers ENABLE ALWAYS TRIGGER ov_transfer_truncate;

CREATE FUNCTION retention_private.artifact_commit() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text; k spine.dek_registry;tr spine.overflow_transfers;
BEGIN
 SELECT * INTO k FROM spine.dek_registry WHERE tenant_id=NEW.tenant_id AND dek_id=NEW.dek_id;
 IF k.overflow_claim_id IS NOT NULL THEN
  SELECT * INTO tr FROM spine.overflow_transfers WHERE tenant_id=k.tenant_id AND claim_id=k.overflow_claim_id;
  IF tr.state IS DISTINCT FROM 'FINISHED_REPORT' OR tr.card_id<>k.card_id OR k.overflow_binding_version<>2 OR
  (k.data_class='report_content' AND tr.dek_id<>k.dek_id) OR k.data_class NOT IN ('report_content','ai_prose') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 END IF;
 IF k.data_class='ai_prose' AND EXISTS(SELECT 1 FROM retention_private.sources WHERE tenant_id=k.tenant_id AND card_id=k.card_id AND coalesce(person_ref,'anonymous')=k.person_ref) AND NOT EXISTS(
 SELECT 1 FROM spine.ai_prose p JOIN spine.ai_runs r USING(tenant_id,run_id) WHERE p.tenant_id=k.tenant_id AND p.card_id=k.card_id AND coalesce(p.person_ref,'anonymous')=k.person_ref AND r.output->'_prose_commitment'->>'dek_ref'=k.dek_id::text) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;RETURN NULL;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE CONSTRAINT TRIGGER report_artifact_commit AFTER INSERT ON spine.dek_registry DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION retention_private.artifact_commit();
ALTER TABLE spine.dek_registry ENABLE ALWAYS TRIGGER report_artifact_commit;
-- Native page/stage birth receipt: UUIDs and transaction custody only. It
-- proves the existing three-write pager leg, without saving contact/payload.
CREATE TABLE retention_private.page_births (
 tenant_id uuid NOT NULL,page_id uuid NOT NULL,owner_xid xid8 NOT NULL,
 owner_backend integer NOT NULL,staging_id uuid,
 PRIMARY KEY(tenant_id,page_id));
ALTER TABLE retention_private.page_births OWNER TO spine_retention_owner;
ALTER TABLE retention_private.page_births ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_private.page_births FORCE ROW LEVEL SECURITY;
CREATE POLICY private_owner ON retention_private.page_births TO spine_retention_owner USING(true) WITH CHECK(true);
REVOKE ALL ON retention_private.page_births FROM PUBLIC,spine_app;
CREATE FUNCTION retention_private.page_birth() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF NEW.subject_kind='fold_quarantine' THEN
 INSERT INTO retention_private.page_births(tenant_id,page_id,owner_xid,owner_backend) VALUES(NEW.tenant_id,NEW.page_id,pg_current_xact_id(),pg_backend_pid());END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ov_page_birth AFTER INSERT ON spine.pages FOR EACH ROW EXECUTE FUNCTION retention_private.page_birth();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER ov_page_birth;
CREATE FUNCTION retention_private.page_stage_birth() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF NEW.literal='page.sent' AND NEW.payload->>'subject_kind'='fold_quarantine' THEN
  UPDATE retention_private.page_births SET staging_id=NEW.staging_id WHERE tenant_id=NEW.tenant_id AND page_id=spine.try_uuid(NEW.payload->>'page_id') AND owner_xid=pg_current_xact_id() AND owner_backend=pg_backend_pid() AND staging_id IS NULL;
 END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ov_page_stage_birth AFTER INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION retention_private.page_stage_birth();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER ov_page_stage_birth;
CREATE FUNCTION retention_private.page_mark_guard() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF NEW.overflow_claim_id IS NOT NULL AND NEW.paged_at IS DISTINCT FROM OLD.paged_at THEN
  PERFORM retention_private.auth(NEW.tenant_id,'WORKER');
  IF OLD.paged_at IS NOT NULL OR NEW.paged_at IS DISTINCT FROM transaction_timestamp() OR
   NOT EXISTS(SELECT 1 FROM retention_private.page_births b JOIN spine.pages p USING(tenant_id,page_id)
   JOIN spine.event_staging e ON e.tenant_id=b.tenant_id AND e.staging_id=b.staging_id
   WHERE b.tenant_id=NEW.tenant_id AND b.owner_xid=pg_current_xact_id() AND b.owner_backend=pg_backend_pid()
   AND p.sent_at=transaction_timestamp() AND p.subject_kind='fold_quarantine' AND p.subject_id::text=NEW.quarantine_id::text AND e.literal='page.sent'
   AND e.card_id IS NOT DISTINCT FROM p.card_id AND e.payload->>'page_id'=p.page_id::text
   AND e.payload->>'subject_kind'=p.subject_kind AND e.payload->>'subject_id'=p.subject_id::text
   AND e.payload->>'contact'=p.contact_ref AND e.payload->>'channel'=p.channel
   AND (e.payload->>'ack_deadline')::timestamptz=p.ack_deadline
   AND e.payload->'_actor'=jsonb_build_object('type','system_job','ref','paging.sweep')
   AND (p.card_id IS NOT NULL OR e.payload->>'scope'='system')) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='OV_BINDING_REFUSED';END IF;
 END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ov_page_mark_guard BEFORE UPDATE ON spine.staging_quarantine FOR EACH ROW EXECUTE FUNCTION retention_private.page_mark_guard();
ALTER TABLE spine.staging_quarantine ENABLE ALWAYS TRIGGER ov_page_mark_guard;

CREATE FUNCTION retention_private.act_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='FINAL';END IF;
 IF current_user<>'spine_retention_owner' OR OLD.second_login IS NOT NULL OR NEW.second_login IS NULL OR
 NEW.second_login=OLD.actor_login OR NEW.second_actor_ref=OLD.actor_ref OR
 (to_jsonb(NEW)-ARRAY['second_login','second_actor_ref','approved_at']) IS DISTINCT FROM (to_jsonb(OLD)-ARRAY['second_login','second_actor_ref','approved_at']) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_ACT_REFUSED';END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ret_act_guard BEFORE UPDATE OR DELETE ON retention_private.acts FOR EACH ROW EXECUTE FUNCTION retention_private.act_guard();
ALTER TABLE retention_private.acts ENABLE ALWAYS TRIGGER ret_act_guard;
CREATE FUNCTION retention_private.receipt_guard() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $f$
#variable_conflict use_column
DECLARE v_sqlstate text;v_primary text;
BEGIN
 IF TG_OP='DELETE' OR current_user<>'spine_retention_owner' OR
 (to_jsonb(NEW)-ARRAY['report_id','overflow_id']) IS DISTINCT FROM (to_jsonb(OLD)-ARRAY['report_id','overflow_id']) OR
 (OLD.report_id IS NOT NULL AND NEW.report_id IS DISTINCT FROM OLD.report_id) OR (OLD.overflow_id IS NOT NULL AND NEW.overflow_id IS DISTINCT FROM OLD.overflow_id) THEN
 RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='RET_STATE_INVALID';END IF;RETURN NEW;
EXCEPTION WHEN query_canceled OR assert_failure OR OTHERS THEN
 GET STACKED DIAGNOSTICS v_sqlstate=RETURNED_SQLSTATE,v_primary=MESSAGE_TEXT;
 IF v_primary NOT IN ('FINAL','RET_TENANT_REFUSED','RET_ACT_REFUSED','RET_STATE_INVALID','OV_TENANT_REFUSED','OV_BINDING_REFUSED','OV_STATE_INVALID','OV_CANONICAL_INVALID','OV_VIEW_ACL_UNQUALIFIED') THEN v_primary:='RET_DATABASE_FAILURE';END IF;
 RAISE EXCEPTION USING ERRCODE=v_sqlstate,MESSAGE=v_primary,DETAIL='',HINT='';
END; $f$;
CREATE TRIGGER ret_receipt_guard BEFORE UPDATE OR DELETE ON retention_private.receipts FOR EACH ROW EXECUTE FUNCTION retention_private.receipt_guard();
ALTER TABLE retention_private.receipts ENABLE ALWAYS TRIGGER ret_receipt_guard;

-- Final owner/ACL closure in the same installer transaction. No runtime
-- membership in either private owner is granted. No permissive default EXECUTE.
GRANT SELECT ON spine.staging_quarantine,spine.pages TO spine_retention_owner;
GRANT INSERT ON spine.ai_runs,spine.ai_prose,spine.dek_registry TO spine_retention_owner;
ALTER FUNCTION retention_private.auth(uuid,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.auth(uuid,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.auth(uuid,text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.provision_retention_principal(uuid,name,text,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.provision_retention_principal(uuid,name,text,text) FROM PUBLIC,spine_app;
ALTER FUNCTION spine.capture_report_receipt(uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.capture_report_receipt(uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.capture_report_receipt(uuid) TO spine_app;
ALTER FUNCTION retention_private.lock_source(uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.lock_source(uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.lock_source(uuid,uuid) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.immutable() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.immutable() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.immutable() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.input_defect(text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.input_defect(text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.input_defect(text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.reporter(text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.reporter(text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.reporter(text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.ingress_auth(uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.ingress_auth(uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.ingress_auth(uuid) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.owned_claim(uuid,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.owned_claim(uuid,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.owned_claim(uuid,text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.queue_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.queue_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.queue_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.origin_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.origin_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.origin_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.transfer_commit() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.transfer_commit() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.transfer_commit() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.claim_overflow(uuid,text) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.claim_overflow(uuid,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.claim_overflow(uuid,text) TO spine_app;
ALTER FUNCTION spine.claim_unchanneled_overflow(uuid) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.claim_unchanneled_overflow(uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.claim_unchanneled_overflow(uuid) TO spine_app;
ALTER FUNCTION spine.reclaim_overflow_for_dead_letter(uuid,uuid,jsonb,text,timestamptz,timestamptz) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.reclaim_overflow_for_dead_letter(uuid,uuid,jsonb,text,timestamptz,timestamptz) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.reclaim_overflow_for_dead_letter(uuid,uuid,jsonb,text,timestamptz,timestamptz) TO spine_app;
ALTER FUNCTION spine.overflow_create_card(uuid,text) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.overflow_create_card(uuid,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.overflow_create_card(uuid,text) TO spine_app;
ALTER FUNCTION spine.overflow_create_envelope(uuid) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.overflow_create_envelope(uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.overflow_create_envelope(uuid) TO spine_app;
ALTER FUNCTION spine.overflow_record_report(uuid,text,jsonb,timestamptz,text) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.overflow_record_report(uuid,text,jsonb,timestamptz,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.overflow_record_report(uuid,text,jsonb,timestamptz,text) TO spine_app;
ALTER FUNCTION spine.overflow_record_received(uuid,jsonb) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.overflow_record_received(uuid,jsonb) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.overflow_record_received(uuid,jsonb) TO spine_app;
ALTER FUNCTION spine.finish_overflow_report(uuid) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.finish_overflow_report(uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.finish_overflow_report(uuid) TO spine_app;
ALTER FUNCTION spine.finish_overflow_dead_letter(uuid,text) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.finish_overflow_dead_letter(uuid,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.finish_overflow_dead_letter(uuid,text) TO spine_app;
ALTER FUNCTION spine.overflow_outcome(uuid,uuid) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.overflow_outcome(uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.overflow_outcome(uuid,uuid) TO spine_app;
ALTER FUNCTION spine.install_report_policy(uuid,text,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.install_report_policy(uuid,text,text) FROM PUBLIC,spine_app;
ALTER FUNCTION retention_private.evaluate(uuid,uuid,timestamptz) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.evaluate(uuid,uuid,timestamptz) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.evaluate(uuid,uuid,timestamptz) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.project(uuid,uuid,timestamptz) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.project(uuid,uuid,timestamptz) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.project(uuid,uuid,timestamptz) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.apply_report_content_eligibility(uuid,uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.apply_report_content_eligibility(uuid,uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.apply_report_content_eligibility(uuid,uuid,uuid) TO spine_retention_owner;
ALTER FUNCTION retention_private.ordinary_birth_binding(uuid,uuid,uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.ordinary_birth_binding(uuid,uuid,uuid,uuid) FROM PUBLIC,spine_app,spine_ov1b_owner;
ALTER FUNCTION retention_private.ordinary_report_birth() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.ordinary_report_birth() FROM PUBLIC,spine_app,spine_ov1b_owner;
ALTER FUNCTION retention_private.ordinary_received_birth() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.ordinary_received_birth() FROM PUBLIC,spine_app,spine_ov1b_owner;
ALTER FUNCTION retention_private.ordinary_birth_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.ordinary_birth_guard() FROM PUBLIC,spine_app,spine_ov1b_owner;
ALTER FUNCTION retention_private.register_source(uuid,uuid,uuid,uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.register_source(uuid,uuid,uuid,uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.register_source(uuid,uuid,uuid,uuid,uuid) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.register_report_source(uuid,uuid,uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.register_report_source(uuid,uuid,uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.register_report_source(uuid,uuid,uuid,uuid) TO spine_app;
ALTER FUNCTION spine.register_completed_overflow_source(uuid,uuid,uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.register_completed_overflow_source(uuid,uuid,uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.register_completed_overflow_source(uuid,uuid,uuid,uuid) TO spine_app;
ALTER FUNCTION spine.propose_report_act(uuid,uuid,bigint,text,text,text,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.propose_report_act(uuid,uuid,bigint,text,text,text,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.propose_report_act(uuid,uuid,bigint,text,text,text,text) TO spine_app;
ALTER FUNCTION spine.approve_report_act(uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.approve_report_act(uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.approve_report_act(uuid,uuid) TO spine_app;
ALTER FUNCTION retention_private.check_act(uuid,uuid,bigint,uuid,text,boolean) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.check_act(uuid,uuid,bigint,uuid,text,boolean) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.check_act(uuid,uuid,bigint,uuid,text,boolean) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.record_transition(uuid,uuid,uuid,text,text,text,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.record_transition(uuid,uuid,uuid,text,text,text,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.record_transition(uuid,uuid,uuid,text,text,text,text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.correct_report_source(uuid,uuid,bigint,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.correct_report_source(uuid,uuid,bigint,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.correct_report_source(uuid,uuid,bigint,uuid) TO spine_app;
ALTER FUNCTION spine.control_report_source(uuid,uuid,bigint,uuid,text,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.control_report_source(uuid,uuid,bigint,uuid,text,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.control_report_source(uuid,uuid,bigint,uuid,text,uuid) TO spine_app;
ALTER FUNCTION spine.hold_report_source(uuid,uuid,bigint,uuid,uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.hold_report_source(uuid,uuid,bigint,uuid,uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.hold_report_source(uuid,uuid,bigint,uuid,uuid,uuid) TO spine_app;
ALTER FUNCTION spine.report_retention_work(uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.report_retention_work(uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.report_retention_work(uuid) TO spine_app;
ALTER FUNCTION spine.prepare_due_report_act(uuid,uuid,bigint,bigint) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.prepare_due_report_act(uuid,uuid,bigint,bigint) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.prepare_due_report_act(uuid,uuid,bigint,bigint) TO spine_app;
ALTER FUNCTION spine.report_retained_attempt(uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.report_retained_attempt(uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.report_retained_attempt(uuid,uuid) TO spine_app;
ALTER FUNCTION retention_private.scrub_slice(uuid,uuid,text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.scrub_slice(uuid,uuid,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.scrub_slice(uuid,uuid,text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.erase_report_slice(uuid,uuid,bigint,bigint,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.erase_report_slice(uuid,uuid,bigint,bigint,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.erase_report_slice(uuid,uuid,bigint,bigint,uuid) TO spine_app;
ALTER FUNCTION spine.shred_bound_slice(uuid,uuid) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION spine.shred_bound_slice(uuid,uuid) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.shred_bound_slice(uuid,uuid) TO spine_app;
ALTER FUNCTION retention_private.attempt_commit() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.attempt_commit() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.attempt_commit() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.house_prose_canonical(text) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.house_prose_canonical(text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.house_prose_canonical(text) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.run_valid(jsonb) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.run_valid(jsonb) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.run_valid(jsonb) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.report_ancestry_ids(jsonb) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.report_ancestry_ids(jsonb) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.report_ancestry_ids(jsonb) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.prose_ancestry(uuid,jsonb) OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.prose_ancestry(uuid,jsonb) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.prose_ancestry(uuid,jsonb) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.prose_core(uuid,uuid,jsonb,text,boolean) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION retention_private.prose_core(uuid,uuid,jsonb,text,boolean) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.prose_core(uuid,uuid,jsonb,text,boolean) TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION spine.record_overflow_prose(uuid,uuid,jsonb,text) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.record_overflow_prose(uuid,uuid,jsonb,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.record_overflow_prose(uuid,uuid,jsonb,text) TO spine_app;
ALTER FUNCTION spine.record_report_prose(uuid,uuid,jsonb,text) OWNER TO spine_ov1b_owner;
REVOKE ALL ON FUNCTION spine.record_report_prose(uuid,uuid,jsonb,text) FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION spine.record_report_prose(uuid,uuid,jsonb,text) TO spine_app;
ALTER FUNCTION retention_private.prose_commit() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.prose_commit() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.prose_commit() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.commitment_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.commitment_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.commitment_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.registered_mutation_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.registered_mutation_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.registered_mutation_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.report_birth_commit() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.report_birth_commit() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.report_birth_commit() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.clock_mutation_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.clock_mutation_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.clock_mutation_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.pause_commit() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.pause_commit() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.pause_commit() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.hold_writer_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.hold_writer_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.hold_writer_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.transfer_mutation_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.transfer_mutation_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.transfer_mutation_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.artifact_commit() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.artifact_commit() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.artifact_commit() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.page_birth() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.page_birth() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.page_birth() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.page_stage_birth() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.page_stage_birth() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.page_stage_birth() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.page_mark_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.page_mark_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.page_mark_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.act_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.act_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.act_guard() TO spine_retention_owner,spine_ov1b_owner;
ALTER FUNCTION retention_private.receipt_guard() OWNER TO spine_retention_owner;
REVOKE ALL ON FUNCTION retention_private.receipt_guard() FROM PUBLIC,spine_app;
GRANT EXECUTE ON FUNCTION retention_private.receipt_guard() TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.principals TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.principals TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.policies TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.policies TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.receipts TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.receipts TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.acts TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.acts TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.resolutions TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.resolutions TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.sources TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.sources TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.versions TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.versions TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.intervals TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.intervals TO spine_retention_owner,spine_ov1b_owner;
GRANT SELECT ON retention_private.attempts TO spine_ov1b_owner;
ALTER POLICY private_owner ON retention_private.attempts TO spine_retention_owner,spine_ov1b_owner;
GRANT EXECUTE ON FUNCTION public.digest(bytea,text),public.gen_random_bytes(integer) TO spine_retention_owner,spine_ov1b_owner;
GRANT EXECUTE ON FUNCTION spine.current_tenant(),spine.try_uuid(text) TO spine_retention_owner,spine_ov1b_owner;
REVOKE ALL ON spine.overflow_transfers FROM PUBLIC,spine_app;
REVOKE ALL ON spine.report_content_eligibility FROM PUBLIC,spine_app;
GRANT SELECT(tenant_id,report_id,source_dek_id) ON spine.report_content_eligibility TO spine_app;
-- OV-3's maintenance role/age/prune producer, phase-safe folded-staging
-- deletion, QR1 scrub supplier and held consumers remain separately unbound.
-- This installer neither seats a role for those duties nor claims their proof.
-- PostgreSQL row-lock permission requires UPDATE on at least one column.
-- These private-only grants support existing FOR UPDATE calls; the installed
-- guards still deny unrelated mutations and runtime has no owner membership.
GRANT UPDATE(binding_version) ON spine.intake_overflow TO spine_retention_owner;
GRANT UPDATE(state) ON spine.overflow_transfers TO spine_retention_owner;
COMMIT;
