-- 6081 PRIVATE SYMBOLIC UNINSTALLED, ALL UNRUN. After exact composition3/R302.
-- Existing deployment owner installs; runtime is existing spine_app only.
-- No parent/clock FK: proof retirement/restore remain separately governed.
BEGIN;
CREATE TABLE spine.fictional_paging_receipts (
 tenant_id uuid NOT NULL, attempt_id uuid NOT NULL, page_id uuid NOT NULL,
 recipient_ref text NOT NULL CHECK(recipient_ref ~ '^[!-~]{1,64}$'),
 slot text NOT NULL CHECK(slot IN ('primary','backup')),
 payload_sha256 text NOT NULL CHECK(payload_sha256 ~ '^[0-9a-f]{64}$'),
 receipt_id text NOT NULL CHECK(receipt_id ~ '^[ -~]{1,128}$'),
 accepted_at timestamptz NOT NULL CHECK(isfinite(accepted_at)),
 retention_clock_id uuid NOT NULL, policy_ref text NOT NULL,
 frozen_expires_at timestamptz NOT NULL CHECK(isfinite(frozen_expires_at)),
 birth_origin timestamptz NOT NULL CHECK(isfinite(birth_origin)),
 PRIMARY KEY(tenant_id,attempt_id),
 CHECK(accepted_at<frozen_expires_at),
 CHECK(payload_sha256=spine.eh_sha(jsonb_build_object('boundary','fictional_paging_v1',
  'tenant_id',tenant_id::text,'page_id',page_id::text,'attempt_id',attempt_id::text,
  'recipient_ref',recipient_ref,'slot',slot)))
);
ALTER TABLE spine.fictional_paging_receipts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.fictional_paging_receipts FORCE ROW LEVEL SECURITY;
-- Neutralize0116 and PUBLIC/default grants explicitly for this new object.
REVOKE ALL ON spine.fictional_paging_receipts FROM PUBLIC,spine_app,spine_console_reader,spine_console_owner;
GRANT SELECT,INSERT ON spine.fictional_paging_receipts TO spine_app;

CREATE FUNCTION spine.fictional_paging_refuse(kind text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT=kind,MESSAGE='fictional paging admission refused';
END $$;

CREATE FUNCTION spine.fictional_paging_relations() RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 -- FIRST: no weaker lock on pauses precedes this absence fence. All conflicts
 -- refuse NOWAIT, including cross-tenant pause DML; no latency promise.
 LOCK TABLE spine.retention_pauses IN SHARE MODE NOWAIT;
 PERFORM spine.paging_prepare_relations(true);
 LOCK TABLE spine.tenants IN ROW SHARE MODE NOWAIT;
 LOCK TABLE spine.fictional_paging_receipts IN ROW EXCLUSIVE MODE NOWAIT;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='fictional_paging_busy',MESSAGE='fictional paging admission busy';
END $$;

CREATE FUNCTION spine.fictional_paging_check(t uuid) RETURNS void LANGUAGE plpgsql AS $$
DECLARE ok boolean; signature text; required_function regprocedure;
BEGIN
 -- Deliberate bounded invoker graph of this endpoint and its known helpers.
 -- Resolve bodies that configuration does not execute; do not submit, prepare
 -- a page, create an intent or fall back to installer/owner authority here.
 -- This is readiness of known signatures/EXECUTE, not generic schema attestation.
 FOREACH signature IN ARRAY ARRAY[
  'spine.current_tenant()',
  'spine.fictional_paging_refuse(text)',
  'spine.fictional_paging_relations()',
  'spine.fictional_paging_admit(uuid,uuid,uuid,text,text,boolean)',
  'spine.fictional_paging_visible(uuid,uuid,uuid,text,text,uuid,text,timestamp with time zone,timestamp with time zone)',
  'spine.fictional_paging_act(uuid,uuid,uuid,text,text,boolean)',
  'spine.paging_prepare_relations(boolean)',
  'spine.paging_prepare_rows(uuid,uuid,boolean)',
  'spine.paging_prepare_rule(spine.page_ack_contracts)',
  'spine.paging_settings_fence(uuid,boolean,boolean)',
  'spine.paging_is_birth_policy(uuid,uuid)',
  'spine.paging_ack_binding(spine.pages)',
  'spine.paging_ack_binding_time(timestamp with time zone)',
  'spine.paging_ack_refuse(text)',
  'spine.eh_sha(jsonb)',
  'spine.eh_canonical(jsonb)',
  'spine.eh_json_string(text)',
  'public.digest(bytea,text)'
 ] LOOP
  required_function:=to_regprocedure(signature);
  IF required_function IS NULL OR NOT coalesce(
   has_function_privilege(current_user,required_function,'EXECUTE'),false) THEN
   -- Do not depend on an unavailable refusal helper to report this failure.
   RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='fictional_paging_configuration',
    MESSAGE='fictional paging configuration unavailable';
  END IF;
 END LOOP;
 IF current_user<>'spine_app' OR NOT EXISTS(SELECT 1 FROM pg_catalog.pg_roles
  WHERE rolname=current_user AND NOT rolsuper AND NOT rolbypassrls)
 OR EXISTS(SELECT 1 FROM pg_catalog.pg_class WHERE oid=ANY(ARRAY[
  'spine.fictional_paging_receipts'::regclass,'spine.pages'::regclass,'spine.page_ack_contracts'::regclass,
  'spine.paging_deliveries'::regclass,'spine.paging_delivery_attempts'::regclass,
  'spine.retention_clocks'::regclass,'spine.retention_pauses'::regclass,
  'spine.tenants'::regclass,'spine.operators'::regclass,'spine.paging_preparation_settings'::regclass])
  AND (relowner=(SELECT oid FROM pg_catalog.pg_roles WHERE rolname=current_user)
   OR NOT relrowsecurity OR NOT relforcerowsecurity))
 OR t IS NULL OR t IS DISTINCT FROM spine.current_tenant() THEN
  PERFORM spine.fictional_paging_refuse('fictional_paging_configuration'); END IF;
 PERFORM spine.fictional_paging_relations();
 SELECT synthetic INTO ok FROM spine.tenants WHERE tenant_id=t FOR SHARE NOWAIT;
 IF ok IS DISTINCT FROM true THEN PERFORM spine.fictional_paging_refuse('fictional_paging_configuration'); END IF;
 PERFORM tenant_id,page_id,attempt_id,recipient_ref,slot,payload_sha256,receipt_id,
  accepted_at,retention_clock_id,policy_ref,frozen_expires_at,birth_origin
  FROM spine.fictional_paging_receipts WHERE false;
 IF NOT has_table_privilege(current_user,'spine.fictional_paging_receipts','SELECT')
 OR NOT has_table_privilege(current_user,'spine.fictional_paging_receipts','INSERT')
 OR has_table_privilege(current_user,'spine.fictional_paging_receipts','UPDATE')
 OR has_table_privilege(current_user,'spine.fictional_paging_receipts','DELETE')
 OR has_table_privilege(current_user,'spine.fictional_paging_receipts','TRUNCATE')
 OR NOT EXISTS(SELECT 1 FROM pg_catalog.pg_policy WHERE polrelid='spine.fictional_paging_receipts'::regclass
  AND polname='fictional_paging_operational' AND polcmd='*')
 OR NOT EXISTS(SELECT 1 FROM pg_catalog.pg_trigger WHERE tgrelid='spine.fictional_paging_receipts'::regclass
  AND tgname='fictional_paging_write' AND tgenabled='A')
 OR NOT EXISTS(SELECT 1 FROM pg_catalog.pg_trigger WHERE tgrelid='spine.fictional_paging_receipts'::regclass
  AND tgname='fictional_paging_no_truncate' AND tgenabled='A')
 OR to_regprocedure('spine.fictional_paging_act(uuid,uuid,uuid,text,text,boolean)') IS NULL
 OR to_regprocedure('spine.paging_is_birth_policy(uuid,uuid)') IS NULL THEN
  PERFORM spine.fictional_paging_refuse('fictional_paging_configuration'); END IF;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='fictional_paging_busy',MESSAGE='fictional paging admission busy';
END $$;

CREATE FUNCTION spine.fictional_paging_admit(t uuid,p uuid,id uuid,r text,s text,new_acceptance boolean)
 RETURNS jsonb LANGUAGE plpgsql AS $$
DECLARE c spine.page_ack_contracts;f spine.paging_deliveries;k spine.retention_clocks;
 a spine.paging_delivery_attempts;root spine.pages;wall_at timestamptz;synthetic boolean;key integer;
BEGIN
 -- No caller/GUC clock is read. Every relation/settings/row/key acquisition
 -- is try-only/NOWAIT, even under unordered multirow RLS or ordinary INSERT.
 PERFORM spine.fictional_paging_check(t);
 IF p IS NULL OR id IS NULL OR r IS NULL OR r !~ '^[!-~]{1,64}$' OR s IS NULL OR s NOT IN ('primary','backup')
 THEN PERFORM spine.fictional_paging_refuse('fictional_paging_binding'); END IF;
 c:=spine.paging_prepare_rows(t,p,true);
 SELECT * INTO root FROM spine.pages WHERE tenant_id=t AND page_id=p;
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=t AND page_id=p FOR UPDATE NOWAIT;
 IF f.page_id IS NULL THEN PERFORM spine.fictional_paging_refuse('fictional_paging_binding'); END IF;
 SELECT * INTO k FROM spine.retention_clocks WHERE tenant_id=t AND clock_id=f.retention_clock_id FOR UPDATE NOWAIT;
 PERFORM 1 FROM spine.paging_delivery_attempts WHERE tenant_id=t AND page_id=p ORDER BY slot FOR SHARE NOWAIT;
 SELECT * INTO a FROM spine.paging_delivery_attempts WHERE tenant_id=t AND attempt_id=id AND page_id=p;
 PERFORM 1 FROM spine.operators WHERE tenant_id=t AND handle=ANY(ARRAY[f.primary_ref,f.backup_ref])
  ORDER BY handle COLLATE "C" FOR SHARE NOWAIT;
 key:=hashtext('spine.fictional.paging.receipt.v1|'||t::text||'|'||id::text);
 IF NOT pg_try_advisory_xact_lock(1885431657,key) THEN
  RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='fictional_paging_busy',MESSAGE='fictional paging identity busy'; END IF;
 -- All ordinary admission resources precede the decisive actual sample.
 wall_at:=clock_timestamp();
 IF NOT spine.paging_is_birth_policy(t,p) OR c.historical_prepared OR root.paging_birth_xid IS NULL
 OR ROW(c.backup_ref,c.retention_clock_id) IS DISTINCT FROM ROW(f.backup_ref,f.retention_clock_id)
 OR f.root_binding_sha256 IS DISTINCT FROM spine.paging_ack_binding(root)
 OR f.original_deadline IS DISTINCT FROM root.ack_deadline OR f.primary_ref IS DISTINCT FROM root.contact_ref
 OR f.retention_policy_ref IS DISTINCT FROM c.policy_ref
 OR f.retention_expires_at IS DISTINCT FROM spine.paging_prepare_rule(c)
 OR k.clock_id IS NULL OR k.paging_issued_xid IS DISTINCT FROM c.issued_xid
 OR k.paging_issued_page_id IS DISTINCT FROM p OR k.subject_ref IS DISTINCT FROM 'page:'||p::text
 OR k.data_class IS DISTINCT FROM 'delivery_notice' OR k.policy_ref IS DISTINCT FROM f.retention_policy_ref
 OR NOT isfinite(k.expires_at) OR a.attempt_id IS NULL
 OR ROW(a.slot,a.recipient_ref) IS DISTINCT FROM ROW(s,r)
 OR a.recipient_ref IS DISTINCT FROM CASE s WHEN 'primary' THEN f.primary_ref ELSE f.backup_ref END
 OR a.created_at IS DISTINCT FROM CASE s WHEN 'primary' THEN f.prepared_at ELSE f.escalated_at END
 OR a.submitted_at IS NULL THEN PERFORM spine.fictional_paging_refuse('fictional_paging_binding'); END IF;
 IF f.phase='expired' OR f.last_observed_at>=least(f.retention_expires_at,k.expires_at)
 OR wall_at>=least(f.retention_expires_at,k.expires_at) THEN
  PERFORM spine.fictional_paging_refuse('fictional_paging_expired'); END IF;
 -- paused alone is NOT a refusal; hold/discovery/exit do not renew the cutoff.
 IF EXISTS(SELECT 1 FROM spine.retention_pauses WHERE tenant_id=t AND clock_id=k.clock_id
  AND cause='restore' AND resumed_at IS NULL) THEN
  PERFORM spine.fictional_paging_refuse('fictional_paging_restore'); END IF;
 IF new_acceptance AND (a.state<>'submitting' OR a.lease_kind<>'submit'
 OR a.lease_until IS NULL OR wall_at>=a.lease_until OR wall_at>=f.next_due_at
 OR f.active_slot<>s OR f.phase NOT IN ('primary','backup') OR root.acked_at IS NOT NULL OR f.acked_at IS NOT NULL
 OR NOT EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=t AND handle=r AND active)) THEN
  PERFORM spine.fictional_paging_refuse('fictional_paging_intent'); END IF;
 RETURN jsonb_build_object('clock',k.clock_id,'policy',f.retention_policy_ref,
  'frozen',f.retention_expires_at,'birth',c.birth_origin,'accepted_at',wall_at);
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='fictional_paging_busy',MESSAGE='fictional paging admission busy';
END $$;

CREATE FUNCTION spine.fictional_paging_visible(t uuid,p uuid,id uuid,r text,s text,
 clock_id uuid,policy text,frozen timestamptz,birth timestamptz) RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE b jsonb;
BEGIN
 b:=spine.fictional_paging_admit(t,p,id,r,s,false);
 RETURN ROW(clock_id,policy,frozen,birth) IS NOT DISTINCT FROM
  ROW((b->>'clock')::uuid,b->>'policy',(b->>'frozen')::timestamptz,(b->>'birth')::timestamptz);
END $$;
CREATE POLICY fictional_paging_operational ON spine.fictional_paging_receipts
 USING(CASE WHEN tenant_id=spine.current_tenant() THEN spine.fictional_paging_visible(
  tenant_id,page_id,attempt_id,recipient_ref,slot,retention_clock_id,policy_ref,frozen_expires_at,birth_origin) ELSE false END)
 WITH CHECK(CASE WHEN tenant_id=spine.current_tenant() THEN spine.fictional_paging_visible(
  tenant_id,page_id,attempt_id,recipient_ref,slot,retention_clock_id,policy_ref,frozen_expires_at,birth_origin) ELSE false END);

CREATE FUNCTION spine.fictional_paging_write() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE b jsonb;
BEGIN
 IF TG_OP<>'INSERT' THEN PERFORM spine.fictional_paging_refuse('fictional_paging_immutable'); END IF;
 b:=spine.fictional_paging_admit(NEW.tenant_id,NEW.page_id,NEW.attempt_id,NEW.recipient_ref,NEW.slot,true);
 NEW.payload_sha256:=spine.eh_sha(jsonb_build_object('boundary','fictional_paging_v1',
  'tenant_id',NEW.tenant_id::text,'page_id',NEW.page_id::text,'attempt_id',NEW.attempt_id::text,
  'recipient_ref',NEW.recipient_ref,'slot',NEW.slot));
 NEW.receipt_id:='fp1:'||NEW.tenant_id::text||':'||NEW.attempt_id::text;
 NEW.accepted_at:=(b->>'accepted_at')::timestamptz;
 NEW.retention_clock_id:=(b->>'clock')::uuid;NEW.policy_ref:=b->>'policy';
 NEW.frozen_expires_at:=(b->>'frozen')::timestamptz;NEW.birth_origin:=(b->>'birth')::timestamptz;
 RETURN NEW;
END $$;
CREATE TRIGGER fictional_paging_write BEFORE INSERT OR UPDATE OR DELETE ON spine.fictional_paging_receipts
 FOR EACH ROW EXECUTE FUNCTION spine.fictional_paging_write();
ALTER TABLE spine.fictional_paging_receipts ENABLE ALWAYS TRIGGER fictional_paging_write;
CREATE TRIGGER fictional_paging_no_truncate BEFORE TRUNCATE ON spine.fictional_paging_receipts
 FOR EACH STATEMENT EXECUTE FUNCTION spine.fictional_paging_write();
ALTER TABLE spine.fictional_paging_receipts ENABLE ALWAYS TRIGGER fictional_paging_no_truncate;

CREATE FUNCTION spine.fictional_paging_act(t uuid,p uuid,id uuid,r text,s text,submitting boolean)
 RETURNS jsonb LANGUAGE plpgsql AS $$
DECLARE stored spine.fictional_paging_receipts;message jsonb;kind text;
BEGIN
 PERFORM spine.fictional_paging_admit(t,p,id,r,s,false);
 message:=jsonb_build_object('boundary','fictional_paging_v1','tenant_id',t::text,
  'page_id',p::text,'attempt_id',id::text,'recipient_ref',r,'slot',s);
 SELECT * INTO stored FROM spine.fictional_paging_receipts WHERE tenant_id=t AND attempt_id=id;
 IF stored.attempt_id IS NOT NULL THEN
  IF ROW(stored.page_id,stored.recipient_ref,stored.slot,stored.payload_sha256) IS DISTINCT FROM
   ROW(p,r,s,spine.eh_sha(message)) THEN PERFORM spine.fictional_paging_refuse('fictional_paging_binding'); END IF;
 ELSIF submitting THEN
  INSERT INTO spine.fictional_paging_receipts(tenant_id,page_id,attempt_id,recipient_ref,slot)
   VALUES(t,p,id,r,s) RETURNING * INTO stored;
 END IF;
 kind:=CASE WHEN stored.attempt_id IS NULL THEN 'absent' ELSE 'accepted' END;
 RETURN message||jsonb_build_object('outcome',kind,'payload_sha256',spine.eh_sha(message),
  'receipt_id',stored.receipt_id);
END $$;
-- No SECURITY DEFINER, new role, sequence grant, broad function default or
-- runtime UPDATE/DELETE/TRUNCATE/MAINTAIN. Revoke inherited grants individually.
REVOKE ALL ON FUNCTION spine.fictional_paging_refuse(text),spine.fictional_paging_relations(),
 spine.fictional_paging_check(uuid),spine.fictional_paging_admit(uuid,uuid,uuid,text,text,boolean),
 spine.fictional_paging_visible(uuid,uuid,uuid,text,text,uuid,text,timestamptz,timestamptz),
 spine.fictional_paging_write(),spine.fictional_paging_act(uuid,uuid,uuid,text,text,boolean)
 FROM PUBLIC,spine_app,spine_console_reader,spine_console_owner;
GRANT EXECUTE ON FUNCTION spine.fictional_paging_refuse(text),spine.fictional_paging_relations(),
 spine.fictional_paging_check(uuid),spine.fictional_paging_admit(uuid,uuid,uuid,text,text,boolean),
 spine.fictional_paging_visible(uuid,uuid,uuid,text,text,uuid,text,timestamptz,timestamptz),
 spine.fictional_paging_write(),spine.fictional_paging_act(uuid,uuid,uuid,text,text,boolean) TO spine_app;
COMMIT;
