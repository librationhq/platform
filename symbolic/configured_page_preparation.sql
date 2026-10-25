-- 6063 PRIVATE, UNNUMBERED, ALL UNRUN. Apply AFTER exact6055 ACK successor.
-- No cohort is inferred or populated. Trusted fenced cutover is separately owed.
BEGIN;
CREATE TABLE spine.paging_preparation_settings (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 revision bigint NOT NULL CHECK(revision>0), enabled boolean NOT NULL,
 backup_ref text NOT NULL CHECK(backup_ref ~ '^[!-~]{1,64}$'),
 policy_ref text NOT NULL CHECK(policy_ref='fictional/paging-delivery/birth-24h/v1'),
 policy_revision integer NOT NULL CHECK(policy_revision=1),
 retention_seconds integer NOT NULL CHECK(retention_seconds=86400),
 registration_sha256 text NOT NULL CHECK(registration_sha256='ed4c1104e778a035449103e78478cf8049c9bfffb2a989061af31212730d5757'),
 installed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(tenant_id,revision)
);
ALTER TABLE spine.paging_preparation_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.paging_preparation_settings FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.paging_preparation_settings
 USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
-- Override0116 defaults explicitly. Guard also rejects inherited runtime DML.
REVOKE ALL ON spine.paging_preparation_settings FROM PUBLIC,spine_app,spine_console_reader,spine_console_owner;
GRANT SELECT ON spine.paging_preparation_settings TO spine_app;
CREATE FUNCTION spine.paging_settings_fence(t uuid,reader boolean,try_only boolean DEFAULT false)
 RETURNS void LANGUAGE plpgsql AS $$
DECLARE k integer; ok boolean;
BEGIN
 IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant()
 OR current_setting('transaction_isolation')<>'read committed' THEN
  PERFORM spine.paging_ack_refuse('paging_ack_context'); END IF;
 k:=hashtext('spine.paging.settings.v1|'||t::text);
 IF try_only THEN
  IF reader THEN ok:=pg_try_advisory_xact_lock_shared(1885431656,k);
  ELSE ok:=pg_try_advisory_xact_lock(1885431656,k); END IF;
  IF NOT ok THEN RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_prepare_busy',MESSAGE='paging settings fence busy'; END IF;
 ELSIF reader THEN PERFORM pg_advisory_xact_lock_shared(1885431656,k);
 ELSE PERFORM pg_advisory_xact_lock(1885431656,k); END IF;
END $$;
CREATE FUNCTION spine.paging_settings_write() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF current_user IS DISTINCT FROM pg_get_userbyid((SELECT relowner FROM pg_class WHERE oid=TG_RELID)) THEN
  RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='settings installer authority required'; END IF;
 IF TG_OP<>'INSERT' THEN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='paging_settings_immutable',MESSAGE='append settings revision; lifecycle cleanup separately governed'; END IF;
 PERFORM spine.paging_settings_fence(NEW.tenant_id,false,false);
 IF EXISTS(SELECT 1 FROM spine.paging_preparation_settings WHERE tenant_id=NEW.tenant_id AND revision>=NEW.revision)
 THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 NEW.installed_at:=clock_timestamp();
 RETURN NEW;
END $$;
CREATE TRIGGER paging_settings_write BEFORE INSERT OR UPDATE OR DELETE ON spine.paging_preparation_settings
 FOR EACH ROW EXECUTE FUNCTION spine.paging_settings_write();
ALTER TABLE spine.paging_preparation_settings ENABLE ALWAYS TRIGGER paging_settings_write;

CREATE TABLE spine.page_ack_contracts (
 tenant_id uuid NOT NULL, page_id uuid NOT NULL,
 contract text NOT NULL CHECK(contract IN ('legacy-v1','joined-v1')),
 birth_origin timestamptz, policy_ref text, policy_revision integer,
 retention_seconds integer, registration_sha256 text, birth_settings_revision bigint,
 backup_ref text, retention_clock_id uuid, backup_settings_revision bigint,
 issued_xid xid8, historical_prepared boolean NOT NULL DEFAULT false,
 last_preparation_visit_at timestamptz, -- shared preparation/delivery visit; never admission/delivery authority
 PRIMARY KEY(tenant_id,page_id),
 FOREIGN KEY(tenant_id,page_id) REFERENCES spine.pages(tenant_id,page_id)
 ON DELETE CASCADE DEFERRABLE INITIALLY DEFERRED,
 CHECK((backup_ref IS NULL)=(retention_clock_id IS NULL)),
 CHECK(historical_prepared OR (backup_ref IS NULL)=(issued_xid IS NULL))
);
ALTER TABLE spine.page_ack_contracts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.page_ack_contracts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.page_ack_contracts
 USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.page_ack_contracts FROM PUBLIC,spine_console_reader,spine_console_owner;
-- No FK to clock/settings: no new lifetime restriction on either source.
ALTER TABLE spine.pages ADD COLUMN paging_birth_xid xid8;
ALTER TABLE spine.retention_clocks ADD COLUMN paging_issued_xid xid8;
ALTER TABLE spine.retention_clocks ADD COLUMN paging_issued_page_id uuid;

CREATE FUNCTION spine.page_ack_contract_kind(t uuid,p uuid) RETURNS text LANGUAGE plpgsql AS $$
DECLARE k text;
BEGIN
 IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant() THEN PERFORM spine.paging_ack_refuse('paging_ack_context'); END IF;
 SELECT contract INTO k FROM spine.page_ack_contracts WHERE tenant_id=t AND page_id=p;
 IF k IS NULL OR k NOT IN ('legacy-v1','joined-v1') THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 RETURN k;
END $$;
CREATE FUNCTION spine.paging_prepare_relations(try_only boolean) RETURNS void LANGUAGE plpgsql AS $$
DECLARE s text:=CASE WHEN try_only THEN ' NOWAIT' ELSE '' END;
BEGIN
 EXECUTE 'LOCK TABLE spine.paging_deliveries,spine.paging_delivery_attempts,spine.paging_manual_fallbacks IN ROW EXCLUSIVE MODE'||s;
 EXECUTE 'LOCK TABLE spine.pages IN ROW SHARE MODE'||s;
 EXECUTE 'LOCK TABLE spine.page_ack_contracts,spine.retention_clocks IN ROW EXCLUSIVE MODE'||s;
 EXECUTE 'LOCK TABLE spine.operators IN ROW SHARE MODE'||s;
 EXECUTE 'LOCK TABLE spine.tenants,spine.send_policy,spine.retention_pauses,spine.paging_preparation_settings IN ACCESS SHARE MODE'||s;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_prepare_busy',MESSAGE='preparation relation busy';
END $$;
CREATE OR REPLACE FUNCTION spine.paging_lock_relations() RETURNS void LANGUAGE plpgsql AS $$
BEGIN PERFORM spine.paging_prepare_relations(false); END $$;
CREATE FUNCTION spine.paging_prepare_rows(t uuid,p uuid,try_only boolean)
 RETURNS spine.page_ack_contracts LANGUAGE plpgsql AS $$
DECLARE c spine.page_ack_contracts; s text:=CASE WHEN try_only THEN ' NOWAIT' ELSE '' END; id uuid;
BEGIN
 PERFORM spine.paging_prepare_relations(try_only);
 PERFORM spine.paging_settings_fence(t,true,try_only);
 EXECUTE 'SELECT page_id FROM spine.pages WHERE tenant_id=$1 AND page_id=$2 FOR UPDATE'||s INTO id USING t,p;
 IF id IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 EXECUTE 'SELECT * FROM spine.page_ack_contracts WHERE tenant_id=$1 AND page_id=$2 FOR UPDATE'||s INTO c USING t,p;
 IF c.page_id IS NULL OR c.contract<>'joined-v1' THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 RETURN c;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_prepare_busy',MESSAGE='preparation row admission busy';
END $$;
CREATE FUNCTION spine.paging_prepare_rule(c spine.page_ack_contracts) RETURNS timestamptz LANGUAGE plpgsql AS $$
BEGIN
 IF c.birth_origin IS NULL OR NOT isfinite(c.birth_origin)
 OR c.policy_ref IS DISTINCT FROM 'fictional/paging-delivery/birth-24h/v1'
 OR c.policy_revision IS DISTINCT FROM 1 OR c.retention_seconds IS DISTINCT FROM 86400
 OR c.registration_sha256 IS DISTINCT FROM 'ed4c1104e778a035449103e78478cf8049c9bfffb2a989061af31212730d5757'
 THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 RETURN c.birth_origin+make_interval(secs=>c.retention_seconds);
END $$;
CREATE FUNCTION spine.paging_prepare_latest(t uuid) RETURNS spine.paging_preparation_settings LANGUAGE plpgsql AS $$
DECLARE r spine.paging_preparation_settings;
BEGIN
 PERFORM spine.paging_settings_fence(t,true,false);
 SELECT * INTO r FROM spine.paging_preparation_settings WHERE tenant_id=t ORDER BY revision DESC LIMIT 1;
 IF r.tenant_id IS NULL OR NOT r.enabled THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 RETURN r;
END $$;

CREATE FUNCTION spine.paging_clock_issue_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE p uuid;c spine.page_ack_contracts; e timestamptz;
BEGIN
 IF TG_OP='UPDATE' THEN
  IF ROW(NEW.paging_issued_xid,NEW.paging_issued_page_id) IS DISTINCT FROM ROW(OLD.paging_issued_xid,OLD.paging_issued_page_id)
  THEN PERFORM spine.paging_ack_refuse('paging_prepare_issuance'); END IF;
  IF OLD.paging_issued_xid IS NOT NULL AND
   (ROW(NEW.tenant_id,NEW.clock_id,NEW.subject_ref,NEW.data_class,NEW.policy_ref) IS DISTINCT FROM
    ROW(OLD.tenant_id,OLD.clock_id,OLD.subject_ref,OLD.data_class,OLD.policy_ref) OR NEW.expires_at>OLD.expires_at)
  THEN PERFORM spine.paging_ack_refuse('paging_prepare_issuance'); END IF;
  RETURN NEW;
 END IF;
 -- Caller-supplied markers never survive any INSERT.
 NEW.paging_issued_xid:=NULL;NEW.paging_issued_page_id:=NULL;
 IF NEW.data_class='delivery_notice' AND NEW.subject_ref ~ '^page:[0-9a-f-]{36}$' THEN
  p:=substring(NEW.subject_ref FROM 6)::uuid;
  c:=spine.paging_prepare_rows(NEW.tenant_id,p,true);
  IF c.retention_clock_id IS NOT NULL THEN PERFORM spine.paging_ack_refuse('paging_prepare_issuance'); END IF;
  e:=spine.paging_prepare_rule(c);
  IF NEW.policy_ref IS DISTINCT FROM c.policy_ref OR NEW.state<>'running'
   OR NEW.expires_at IS DISTINCT FROM e THEN PERFORM spine.paging_ack_refuse('paging_prepare_issuance'); END IF;
  NEW.paging_issued_xid:=pg_current_xact_id();NEW.paging_issued_page_id:=p;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER paging_clock_issue_guard BEFORE INSERT OR UPDATE ON spine.retention_clocks
 FOR EACH ROW EXECUTE FUNCTION spine.paging_clock_issue_guard();
ALTER TABLE spine.retention_clocks ENABLE ALWAYS TRIGGER paging_clock_issue_guard;

CREATE FUNCTION spine.paging_prepare_pair(t uuid,p uuid,b text,id uuid,rev bigint,try_only boolean)
 RETURNS void LANGUAGE plpgsql AS $$
DECLARE c spine.page_ack_contracts; r spine.paging_preparation_settings; k spine.retention_clocks;
 root spine.pages; primary_active boolean; e timestamptz; at_time timestamptz; a integer; s text:=CASE WHEN try_only THEN ' NOWAIT' ELSE '' END;
BEGIN
 c:=spine.paging_prepare_rows(t,p,try_only);
 e:=spine.paging_prepare_rule(c);
 SELECT * INTO root FROM spine.pages WHERE tenant_id=t AND page_id=p;
 r:=spine.paging_prepare_latest(t);
 IF r.revision IS DISTINCT FROM rev OR r.backup_ref IS DISTINCT FROM b OR b IS NOT DISTINCT FROM root.contact_ref
 THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 EXECUTE 'SELECT * FROM spine.retention_clocks WHERE tenant_id=$1 AND clock_id=$2 FOR UPDATE'||s INTO k USING t,id;
 IF k.clock_id IS NULL OR k.paging_issued_xid IS DISTINCT FROM pg_current_xact_id()
 OR k.paging_issued_page_id IS DISTINCT FROM p OR k.subject_ref IS DISTINCT FROM 'page:'||p::text
 OR k.data_class IS DISTINCT FROM 'delivery_notice' OR k.policy_ref IS DISTINCT FROM c.policy_ref
 OR k.expires_at IS DISTINCT FROM e OR k.state<>'running'
 THEN PERFORM spine.paging_ack_refuse('paging_prepare_issuance'); END IF;
 EXECUTE 'SELECT 1 FROM spine.operators WHERE tenant_id=$1 AND handle=ANY($2) ORDER BY handle COLLATE "C" FOR SHARE'||s USING t,ARRAY[root.contact_ref,b];
 IF NOT EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=t AND handle=b AND active)
 THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 SELECT (value->>'minutes')::integer*60 INTO a FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1;
 at_time:=clock_timestamp();
 IF a IS NULL OR a<=0 OR e<=greatest(at_time,root.ack_deadline)+make_interval(secs=>a)
 THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_prepare_busy',MESSAGE='preparation pair busy';
END $$;

CREATE FUNCTION spine.paging_contract_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE root spine.pages; r spine.paging_preparation_settings; owner_name text;
BEGIN
 IF TG_OP='DELETE' THEN
  IF EXISTS(SELECT 1 FROM spine.pages WHERE tenant_id=OLD.tenant_id AND page_id=OLD.page_id)
  THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
  RETURN OLD;
 END IF;
 IF TG_OP='INSERT' THEN
  -- Any producer/cutover INSERT begins unvisited, including historical early returns.
  NEW.last_preparation_visit_at:=NULL;
  SELECT * INTO root FROM spine.pages WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
  owner_name:=pg_get_userbyid((SELECT relowner FROM pg_class WHERE oid=TG_RELID));
  IF current_user=owner_name THEN
   -- Trusted cutover ONLY. Force the page fence BEFORE the qualifying reread.
   -- New successful births already carry this transaction's protected marker.
   IF root.paging_birth_xid IS DISTINCT FROM pg_current_xact_id() THEN
    LOCK TABLE spine.pages IN ACCESS EXCLUSIVE MODE;
    SELECT * INTO root FROM spine.pages WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
   END IF;
   -- No automatic cohort inference or row backfill. Owner's selected exact IDs
   -- require independent evidence; this function supplies no such evidence.
   IF NEW.contract='legacy-v1' AND EXISTS(SELECT 1 FROM spine.paging_deliveries WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id)
   THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
   IF NEW.contract='joined-v1' AND root.paging_birth_xid IS DISTINCT FROM pg_current_xact_id()
    AND NOT EXISTS(SELECT 1 FROM spine.paging_deliveries f WHERE f.tenant_id=NEW.tenant_id AND f.page_id=NEW.page_id
      AND ROW(f.backup_ref,f.retention_clock_id) IS NOT DISTINCT FROM ROW(NEW.backup_ref,NEW.retention_clock_id))
   THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
   IF root.paging_birth_xid IS DISTINCT FROM pg_current_xact_id() THEN
    NEW.historical_prepared:=(NEW.contract='joined-v1');RETURN NEW; END IF;
  ELSIF NEW.contract<>'joined-v1' OR root.paging_birth_xid IS DISTINCT FROM pg_current_xact_id() THEN
   PERFORM spine.paging_ack_refuse('paging_prepare_binding');
  END IF;
  PERFORM spine.paging_settings_fence(NEW.tenant_id,true,false);
  NEW.contract:='joined-v1';NEW.historical_prepared:=false;NEW.birth_origin:=clock_timestamp();
  NEW.policy_ref:=NULL;NEW.policy_revision:=NULL;NEW.retention_seconds:=NULL;
  NEW.registration_sha256:=NULL;NEW.birth_settings_revision:=NULL;
  NEW.backup_ref:=NULL;NEW.retention_clock_id:=NULL;NEW.backup_settings_revision:=NULL;NEW.issued_xid:=NULL;
  SELECT * INTO r FROM spine.paging_preparation_settings WHERE tenant_id=NEW.tenant_id ORDER BY revision DESC LIMIT 1;
  IF r.enabled AND EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id AND synthetic) THEN
   NEW.policy_ref:=r.policy_ref;NEW.policy_revision:=r.policy_revision;NEW.retention_seconds:=r.retention_seconds;
   NEW.registration_sha256:=r.registration_sha256;NEW.birth_settings_revision:=r.revision;
  END IF;
  RETURN NEW;
 END IF;
 -- Metadata-only visit never asks for root/config/admission resources. Every
 -- other current column must match; future authoritative columns are covered
 -- automatically by the whole-row comparison. Caller time is never trusted.
 IF (to_jsonb(NEW)-'last_preparation_visit_at') IS NOT DISTINCT FROM
    (to_jsonb(OLD)-'last_preparation_visit_at') THEN
  NEW.last_preparation_visit_at:=clock_timestamp();
  RETURN NEW;
 END IF;
 -- Normal first-pair writes must preserve metadata; the comparison below
 -- still includes it. Deferred completeness remains unchanged on ALL updates.
 -- Direct UPDATE already owns companion: ALL earlier missing resources try.
 PERFORM spine.paging_prepare_rows(OLD.tenant_id,OLD.page_id,true);
 IF (to_jsonb(NEW)-ARRAY['backup_ref','retention_clock_id','backup_settings_revision','issued_xid']) IS DISTINCT FROM
    (to_jsonb(OLD)-ARRAY['backup_ref','retention_clock_id','backup_settings_revision','issued_xid'])
 OR OLD.backup_ref IS NOT NULL THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 PERFORM spine.paging_prepare_pair(NEW.tenant_id,NEW.page_id,NEW.backup_ref,NEW.retention_clock_id,NEW.backup_settings_revision,true);
 NEW.issued_xid:=pg_current_xact_id();RETURN NEW;
END $$;
CREATE TRIGGER paging_contract_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.page_ack_contracts
 FOR EACH ROW EXECUTE FUNCTION spine.paging_contract_guard();
ALTER TABLE spine.page_ack_contracts ENABLE ALWAYS TRIGGER paging_contract_guard;

CREATE FUNCTION spine.paging_prepare_complete(t uuid,p uuid) RETURNS void LANGUAGE plpgsql AS $$
DECLARE c spine.page_ack_contracts;f spine.paging_deliveries;k spine.retention_clocks;
BEGIN
 SELECT * INTO c FROM spine.page_ack_contracts WHERE tenant_id=t AND page_id=p;
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=t AND page_id=p;
 IF c.backup_ref IS NULL AND f.page_id IS NULL THEN RETURN; END IF;
 IF c.contract='legacy-v1' AND f.page_id IS NULL THEN RETURN; END IF;
 IF c.contract IS DISTINCT FROM 'joined-v1' OR f.page_id IS NULL
 OR ROW(c.backup_ref,c.retention_clock_id) IS DISTINCT FROM ROW(f.backup_ref,f.retention_clock_id)
 THEN PERFORM spine.paging_ack_refuse('paging_prepare_complete'); END IF;
 IF c.historical_prepared THEN RETURN; END IF;
 SELECT * INTO k FROM spine.retention_clocks WHERE tenant_id=t AND clock_id=c.retention_clock_id;
 IF c.issued_xid=pg_current_xact_id() AND least(f.retention_expires_at,k.expires_at)
  <=greatest(clock_timestamp(),f.original_deadline)+make_interval(secs=>f.ack_seconds)
 THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 IF k.paging_issued_xid IS DISTINCT FROM c.issued_xid OR k.paging_issued_page_id IS DISTINCT FROM p
 OR NOT EXISTS(SELECT 1 FROM spine.paging_delivery_attempts WHERE tenant_id=t AND page_id=p AND slot='primary')
 OR (f.active_slot='backup' AND NOT EXISTS(SELECT 1 FROM spine.paging_delivery_attempts WHERE tenant_id=t AND page_id=p AND slot='backup'))
 THEN PERFORM spine.paging_ack_refuse('paging_prepare_complete'); END IF;
END $$;
CREATE FUNCTION spine.paging_prepare_deferred() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_TABLE_NAME='retention_clocks' THEN
  IF NEW.paging_issued_page_id IS NOT NULL THEN
   PERFORM spine.paging_prepare_complete(NEW.tenant_id,NEW.paging_issued_page_id);
   IF NOT EXISTS(SELECT 1 FROM spine.page_ack_contracts WHERE tenant_id=NEW.tenant_id AND page_id=NEW.paging_issued_page_id
    AND retention_clock_id=NEW.clock_id AND issued_xid=NEW.paging_issued_xid)
   THEN PERFORM spine.paging_ack_refuse('paging_prepare_complete'); END IF;
  END IF;
 ELSE PERFORM spine.paging_prepare_complete(NEW.tenant_id,NEW.page_id); END IF;
 RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER paging_pair_complete AFTER INSERT OR UPDATE ON spine.page_ack_contracts
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.paging_prepare_deferred();
CREATE CONSTRAINT TRIGGER paging_flow_preparation_complete AFTER INSERT OR UPDATE ON spine.paging_deliveries
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.paging_prepare_deferred();
CREATE CONSTRAINT TRIGGER paging_clock_preparation_complete AFTER INSERT ON spine.retention_clocks
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.paging_prepare_deferred();
ALTER TABLE spine.page_ack_contracts ENABLE ALWAYS TRIGGER paging_pair_complete;
ALTER TABLE spine.paging_deliveries ENABLE ALWAYS TRIGGER paging_flow_preparation_complete;
ALTER TABLE spine.retention_clocks ENABLE ALWAYS TRIGGER paging_clock_preparation_complete;

CREATE FUNCTION spine.paging_first_flow_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE c spine.page_ack_contracts; root spine.pages; pol record;
BEGIN
 c:=spine.paging_prepare_rows(NEW.tenant_id,NEW.page_id,true);
 IF c.backup_ref IS DISTINCT FROM NEW.backup_ref OR c.retention_clock_id IS DISTINCT FROM NEW.retention_clock_id
 OR c.issued_xid IS DISTINCT FROM pg_current_xact_id() THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 SELECT * INTO root FROM spine.pages WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
 SELECT value,version INTO pol FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1;
 IF NEW.root_binding_sha256 IS DISTINCT FROM spine.paging_ack_binding(root)
 OR NEW.retention_policy_ref IS DISTINCT FROM c.policy_ref
 OR NEW.retention_expires_at IS DISTINCT FROM spine.paging_prepare_rule(c)
 OR NEW.ack_policy_version IS DISTINCT FROM pol.version
 OR NEW.ack_seconds IS DISTINCT FROM (pol.value->>'minutes')::integer*60
 THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 PERFORM spine.paging_prepare_pair(NEW.tenant_id,NEW.page_id,NEW.backup_ref,NEW.retention_clock_id,c.backup_settings_revision,true);
 IF EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id AND handle=root.contact_ref AND active) THEN
  IF NEW.phase<>'primary' OR NEW.active_slot<>'primary' THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 ELSE
  IF NEW.phase<>'backup' OR NEW.active_slot<>'backup' THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER a0_paging_first_flow_guard BEFORE INSERT ON spine.paging_deliveries
 FOR EACH ROW EXECUTE FUNCTION spine.paging_first_flow_guard();
ALTER TABLE spine.paging_deliveries ENABLE ALWAYS TRIGGER a0_paging_first_flow_guard;

-- Successful-insert-only birth; normal ON CONFLICT DO NOTHING never orphans C.
CREATE FUNCTION spine.paging_birth_mark() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='UPDATE' THEN
  IF NEW.paging_birth_xid IS DISTINCT FROM OLD.paging_birth_xid THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
  RETURN NEW;
 END IF;
 IF NEW.acked_at IS NOT NULL OR NEW.acked_by IS NOT NULL THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN PERFORM spine.paging_ack_refuse('paging_ack_context'); END IF;
 -- ACCESS SHARE is authorized by SELECT; advisory fence handles absent/latest.
 LOCK TABLE spine.paging_preparation_settings IN ACCESS SHARE MODE;
 PERFORM spine.paging_settings_fence(NEW.tenant_id,true,false);
 PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR SHARE;
 IF NOT FOUND THEN PERFORM spine.paging_ack_refuse('paging_ack_context'); END IF;
 NEW.paging_birth_xid:=pg_current_xact_id();RETURN NEW;
END $$;
CREATE TRIGGER a0_paging_birth_mark BEFORE INSERT OR UPDATE ON spine.pages
 FOR EACH ROW EXECUTE FUNCTION spine.paging_birth_mark();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER a0_paging_birth_mark;
CREATE FUNCTION spine.paging_birth_contract() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 INSERT INTO spine.page_ack_contracts(tenant_id,page_id,contract) VALUES(NEW.tenant_id,NEW.page_id,'joined-v1');
 RETURN NULL;
END $$;
CREATE TRIGGER a0_paging_birth_contract AFTER INSERT ON spine.pages
 FOR EACH ROW EXECUTE FUNCTION spine.paging_birth_contract();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER a0_paging_birth_contract;

CREATE FUNCTION spine.paging_is_birth_policy(t uuid,p uuid) RETURNS boolean LANGUAGE sql AS $$
 SELECT EXISTS(SELECT 1 FROM spine.page_ack_contracts c WHERE c.tenant_id=t AND c.page_id=p
 AND c.contract='joined-v1' AND NOT c.historical_prepared AND c.birth_origin IS NOT NULL
 AND c.policy_ref='fictional/paging-delivery/birth-24h/v1' AND c.policy_revision=1
 AND c.retention_seconds=86400
 AND c.registration_sha256='ed4c1104e778a035449103e78478cf8049c9bfffb2a989061af31212730d5757')
$$;

CREATE FUNCTION spine.paging_operational_dml() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE t uuid;p uuid;f spine.paging_deliveries;k spine.retention_clocks;c spine.page_ack_contracts; expired boolean; wall_at timestamptz;
BEGIN
 t:=NEW.tenant_id;
 IF TG_TABLE_NAME='paging_delivery_attempts' THEN p:=NEW.page_id; ELSE p:=NEW.page_id; END IF;
 c:=spine.paging_prepare_rows(t,p,true);
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=t AND page_id=p FOR UPDATE NOWAIT;
 IF f.page_id IS NULL THEN RETURN NEW; END IF; -- first flow has stricter pair guard
 IF NOT spine.paging_is_birth_policy(t,p) THEN RETURN NEW; END IF;
 SELECT * INTO k FROM spine.retention_clocks WHERE tenant_id=t AND clock_id=f.retention_clock_id FOR UPDATE NOWAIT;
 IF k.clock_id IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 IF TG_TABLE_NAME='paging_delivery_attempts' AND TG_OP='INSERT' THEN
  -- Same actual-resource identity arbitration as the later base guard, BEFORE wall time.
  PERFORM spine.paging_lock_attempt_id(t,NEW.attempt_id);
 END IF;
 wall_at:=clock_timestamp();
 expired:=wall_at>=least(f.retention_expires_at,k.expires_at);
 IF TG_TABLE_NAME='paging_delivery_attempts' AND TG_OP='INSERT' THEN
 IF NOT expired AND NEW.slot='backup' AND NEW.state='ready'
 AND wall_at+make_interval(secs=>f.ack_seconds)>=least(f.retention_expires_at,k.expires_at) THEN
  -- This is a first backup creation decision, not a renewed interval on a
  -- later claim. The original tuple/UUID stay; only honest local state changes.
  NEW.state:='refused';
 END IF;
 END IF;
 IF NOT expired THEN RETURN NEW; END IF;
 IF TG_TABLE_NAME='paging_deliveries' THEN
  -- Completing an already stored unsent backup refusal is bookkeeping, not
  -- fresh operational authority. Existing flow shape guard still applies.
  IF TG_OP='UPDATE' AND OLD.phase='backup' AND NEW.phase='manual_required'
   AND NEW.manual_required_at IS NOT DISTINCT FROM OLD.last_observed_at
   AND ROW(NEW.active_slot,NEW.next_due_at,NEW.escalated_at,NEW.acked_at,NEW.acked_by,NEW.last_observed_at)
    IS NOT DISTINCT FROM ROW(OLD.active_slot,OLD.next_due_at,OLD.escalated_at,OLD.acked_at,OLD.acked_by,OLD.last_observed_at)
   AND EXISTS(SELECT 1 FROM spine.paging_delivery_attempts a WHERE a.tenant_id=t AND a.page_id=p
    AND a.slot='backup' AND a.state='refused' AND a.submitted_at IS NULL AND a.receipt IS NULL)
  THEN RETURN NEW; END IF;
  -- Observation/expiry stays possible. No fresh transfer, ACK or manual act.
  IF TG_OP='UPDATE' AND NEW.phase IN (OLD.phase,'expired')
   AND ROW(NEW.active_slot,NEW.next_due_at,NEW.escalated_at,NEW.acked_at,NEW.acked_by,NEW.manual_required_at)
    IS NOT DISTINCT FROM ROW(OLD.active_slot,OLD.next_due_at,OLD.escalated_at,OLD.acked_at,OLD.acked_by,OLD.manual_required_at)
  THEN RETURN NEW; END IF;
 ELSIF TG_OP='UPDATE' THEN
  -- Preserve token-fenced evidence settlement and honest local cancellation.
  IF OLD.state='submitting' AND NEW.state IN ('accepted','refused','unknown') AND NEW.lease_token IS NULL THEN RETURN NEW; END IF;
  IF OLD.state='ready' AND NEW.state IN ('cancelled','refused') AND NEW.submitted_at IS NULL THEN RETURN NEW; END IF;
 END IF;
 PERFORM spine.paging_ack_refuse('paging_ack_live');RETURN NULL;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_prepare_busy',MESSAGE='operational admission busy';
END $$;
CREATE TRIGGER a1_paging_operational_flow BEFORE UPDATE ON spine.paging_deliveries
 FOR EACH ROW EXECUTE FUNCTION spine.paging_operational_dml();
CREATE TRIGGER a0_paging_operational_attempt BEFORE INSERT OR UPDATE ON spine.paging_delivery_attempts
 FOR EACH ROW EXECUTE FUNCTION spine.paging_operational_dml();
ALTER TABLE spine.paging_deliveries ENABLE ALWAYS TRIGGER a1_paging_operational_flow;
ALTER TABLE spine.paging_delivery_attempts ENABLE ALWAYS TRIGGER a0_paging_operational_attempt;

-- A refused unsent backup cannot leave a ready/active responsibility behind.
-- BEFORE admission already holds the relevant root/flow/clock/fence resources;
-- this AFTER action only derives the established manual bookkeeping outcome.
CREATE FUNCTION spine.paging_backup_refusal() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE f spine.paging_deliveries;
BEGIN
 IF NEW.slot<>'backup' OR NEW.state<>'refused' OR NEW.submitted_at IS NOT NULL
 OR NOT spine.paging_is_birth_policy(NEW.tenant_id,NEW.page_id) THEN RETURN NULL; END IF;
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id FOR UPDATE NOWAIT;
 IF f.phase='backup' THEN
  UPDATE spine.paging_deliveries SET phase='manual_required',manual_required_at=f.last_observed_at
   WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
 END IF;
 RETURN NULL;
END $$;
CREATE TRIGGER a1_paging_backup_refusal AFTER INSERT ON spine.paging_delivery_attempts
 FOR EACH ROW EXECUTE FUNCTION spine.paging_backup_refusal();
ALTER TABLE spine.paging_delivery_attempts ENABLE ALWAYS TRIGGER a1_paging_backup_refusal;

CREATE FUNCTION spine.paging_contract_truncate() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF EXISTS(SELECT 1 FROM spine.pages) THEN PERFORM spine.paging_ack_refuse('paging_prepare_binding'); END IF;
 RETURN NULL;
END $$;
CREATE TRIGGER paging_contract_truncate BEFORE TRUNCATE ON spine.page_ack_contracts
 FOR EACH STATEMENT EXECUTE FUNCTION spine.paging_contract_truncate();
ALTER TABLE spine.page_ack_contracts ENABLE ALWAYS TRIGGER paging_contract_truncate;
CREATE FUNCTION spine.paging_settings_no_truncate() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='paging_settings_immutable',MESSAGE='append-only settings; lifecycle cleanup not selected'; END $$;
CREATE TRIGGER paging_settings_no_truncate BEFORE TRUNCATE ON spine.paging_preparation_settings
 FOR EACH STATEMENT EXECUTE FUNCTION spine.paging_settings_no_truncate();
ALTER TABLE spine.paging_preparation_settings ENABLE ALWAYS TRIGGER paging_settings_no_truncate;
COMMIT;
