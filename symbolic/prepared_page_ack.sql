-- 6047 atomic prepared ACK/v1. PRIVATE STATIC / ALL UNRUN / UNNUMBERED.
-- Additive AFTER exact public0001-0132 + selected0133-0138 + command amendment,
-- selected6019 R302 and6047 capture successor. No migration record invented.
-- Existing v1 root-only API/worker/creation paths are NOT installed as prepared
-- routes by this source. No role, grant, provider, period or policy is added.
BEGIN;

CREATE FUNCTION spine.paging_ack_refuse(n text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT=n,MESSAGE=n; END $$;

-- Match the existing Python binding's UTC datetime.isoformat(), including its
-- automatic microsecond omission at exactly zero. Not the event timestamp.
CREATE FUNCTION spine.paging_ack_binding_time(t timestamptz) RETURNS text
 LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT to_char(t AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS')
  ||CASE WHEN to_char(t AT TIME ZONE 'UTC','US')='000000' THEN ''
          ELSE '.'||to_char(t AT TIME ZONE 'UTC','US') END||'+00:00'
$$;
CREATE FUNCTION spine.paging_ack_binding(p spine.pages) RETURNS text
 LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT spine.eh_sha(jsonb_build_object('page_id',p.page_id,'subject_kind',p.subject_kind,
  'subject_id',p.subject_id,'card_id',p.card_id,'contact_ref',p.contact_ref,'channel',p.channel,
  'sent_at',spine.paging_ack_binding_time(p.sent_at),'ack_deadline',spine.paging_ack_binding_time(p.ack_deadline)))
$$;
CREATE FUNCTION spine.paging_ack_payload(p spine.pages) RETURNS jsonb
 LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT jsonb_build_object('page_id',p.page_id,'subject_kind',p.subject_kind,'subject_id',p.subject_id,
  '_actor',jsonb_build_object('type','human','ref',p.acked_by))
  ||CASE WHEN p.card_id IS NULL THEN jsonb_build_object('scope','system') ELSE '{}'::jsonb END
$$;

CREATE FUNCTION spine.paging_ack_lock_relations(k text,p_nowait boolean) RETURNS void
 LANGUAGE plpgsql AS $$
DECLARE suffix text:=CASE WHEN p_nowait THEN ' NOWAIT' ELSE '' END;
BEGIN
 -- The EH performer takes these authority relation locks before card/head/
 -- episode. Direct UPDATE already owns a page: every missing lock is NOWAIT.
 IF k='emergency_handoff' THEN
  EXECUTE 'LOCK TABLE spine.emergency_handoff_settings,spine.send_policy,'
    ||'spine.tenant_send_freeze,spine.releases,spine.graph_releases,'
    ||'spine.operators,spine.tenants IN SHARE MODE'||suffix;
  EXECUTE 'LOCK TABLE spine.emergency_handoff_heads,spine.emergency_handoff_revocations '
    ||'IN SHARE MODE'||suffix;
  EXECUTE 'LOCK TABLE spine.emergency_handoffs IN ROW EXCLUSIVE MODE'||suffix;
  EXECUTE 'LOCK TABLE spine.emergency_handoff_attempts,spine.emergency_handoff_outbox,'
    ||'spine.emergency_handoff_permits IN ROW SHARE MODE'||suffix;
  EXECUTE 'LOCK TABLE spine.emergency_handoff_artifacts,spine.page_source_emergency_dependencies '
    ||'IN ACCESS SHARE MODE'||suffix;
 END IF;
 -- Every ordinary write relation (including deferred capture/origin writes)
 -- has its sufficient mode BEFORE the selected decision. No later upgrade.
 EXECUTE 'LOCK TABLE spine.pages,spine.paging_deliveries,spine.paging_delivery_attempts,'
   ||'spine.paging_manual_fallbacks,spine.event_staging,spine.page_source_heads,'
   ||'spine.page_source_captures,spine.page_source_fact_origins,spine.page_ack_contracts IN ROW EXCLUSIVE MODE'||suffix;
 EXECUTE 'LOCK TABLE spine.retention_clocks,spine.operators,spine.tenants,'
   ||'spine.cards,spine.event_literals IN ROW SHARE MODE'||suffix;
 EXECUTE 'LOCK TABLE spine.send_policy,spine.retention_pauses,spine.notices,'
   ||'spine.oncall_contacts IN ACCESS SHARE MODE'||suffix;
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_ack_busy',MESSAGE='ACK relation admission busy';
END $$;

CREATE FUNCTION spine.paging_ack_enclose(t uuid,p uuid,actor text,p_nowait boolean DEFAULT true)
 RETURNS void LANGUAGE plpgsql AS $$
DECLARE nomination spine.pages; root spine.pages; flow spine.paging_deliveries;
 clock_row spine.retention_clocks; suffix text:=CASE WHEN p_nowait THEN ' NOWAIT' ELSE '' END;
 attempt_count integer; literal_count integer; locked_key integer;
BEGIN
 IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant()
 OR current_setting('transaction_isolation')<>'read committed' THEN
  PERFORM spine.paging_ack_refuse('paging_ack_context');
 END IF;
 -- Nomination grants nothing. Read immutable keys, then recheck once under
 -- their canonical enclosure. No alternate subject or unbounded retry.
 SELECT * INTO nomination FROM spine.pages WHERE tenant_id=t AND page_id=p;
 IF nomination.page_id IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
 PERFORM spine.paging_ack_lock_relations(nomination.subject_kind,p_nowait);
 PERFORM spine.paging_settings_fence(t,true,p_nowait);
 IF nomination.subject_kind='emergency_handoff' THEN
  EXECUTE 'SELECT 1 FROM spine.cards WHERE tenant_id=$1 AND card_id=$2 FOR UPDATE'||suffix
    INTO locked_key USING t,nomination.card_id;
  IF locked_key IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
  EXECUTE 'SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=$1 FOR UPDATE'||suffix USING t;
  -- SHARE relation admission protects an absent authority head as well.
  EXECUTE 'SELECT 1 FROM spine.emergency_handoffs WHERE tenant_id=$1 AND episode_id=$2 '
    ||'AND card_id=$3 FOR UPDATE'||suffix INTO locked_key USING t,nomination.subject_id,nomination.card_id;
  IF locked_key IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
  EXECUTE 'SELECT 1 FROM spine.emergency_handoff_outbox o JOIN spine.emergency_handoff_attempts a '
    ||'ON (a.tenant_id,a.attempt_id)=(o.tenant_id,o.attempt_id) WHERE a.tenant_id=$1 '
    ||'AND a.episode_id=$2 ORDER BY o.attempt_id FOR UPDATE OF o,a'||suffix
    USING t,nomination.subject_id;
  EXECUTE 'SELECT 1 FROM spine.emergency_handoff_permits q JOIN spine.emergency_handoff_attempts a '
    ||'ON (a.tenant_id,a.attempt_id)=(q.tenant_id,q.attempt_id) WHERE a.tenant_id=$1 '
    ||'AND a.episode_id=$2 ORDER BY q.permit_id FOR SHARE OF q'||suffix
    USING t,nomination.subject_id;
 ELSIF nomination.card_id IS NOT NULL THEN
  EXECUTE 'SELECT 1 FROM spine.cards WHERE tenant_id=$1 AND card_id=$2 FOR KEY SHARE'||suffix
    INTO locked_key USING t,nomination.card_id;
  IF locked_key IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
 END IF;
 EXECUTE 'SELECT * FROM spine.pages WHERE tenant_id=$1 AND page_id=$2 FOR UPDATE'||suffix
   INTO root USING t,p;
 IF root.page_id IS NULL OR ROW(root.subject_kind,root.subject_id,root.card_id,root.contact_ref,
  root.channel,root.sent_at,root.ack_deadline) IS DISTINCT FROM ROW(nomination.subject_kind,
  nomination.subject_id,nomination.card_id,nomination.contact_ref,nomination.channel,
  nomination.sent_at,nomination.ack_deadline) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_binding');
 END IF;
 EXECUTE 'SELECT 1 FROM spine.page_ack_contracts WHERE tenant_id=$1 AND page_id=$2 FOR SHARE'||suffix USING t,p;
 IF spine.page_ack_contract_kind(t,p)<>'joined-v1' THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 EXECUTE 'SELECT * FROM spine.paging_deliveries WHERE tenant_id=$1 AND page_id=$2 FOR UPDATE'||suffix
   INTO flow USING t,p;
 IF flow.page_id IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 IF flow.root_binding_sha256 IS DISTINCT FROM spine.paging_ack_binding(root)
 OR flow.primary_ref IS DISTINCT FROM CASE WHEN root.contact_ref ~ '^[!-~]{1,64}$' THEN root.contact_ref ELSE NULL END
 OR flow.original_deadline IS DISTINCT FROM root.ack_deadline THEN
  PERFORM spine.paging_ack_refuse('paging_ack_binding');
 END IF;
 EXECUTE 'SELECT * FROM spine.retention_clocks WHERE tenant_id=$1 AND clock_id=$2 FOR UPDATE'||suffix
   INTO clock_row USING t,flow.retention_clock_id;
 IF clock_row.clock_id IS NULL OR clock_row.expires_at IS NULL OR NOT isfinite(clock_row.expires_at) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_unconfigured');
 END IF;
 IF clock_row.subject_ref IS DISTINCT FROM 'page:'||p::text
 OR clock_row.data_class IS DISTINCT FROM 'delivery_notice'
 OR clock_row.policy_ref IS DISTINCT FROM flow.retention_policy_ref THEN
  PERFORM spine.paging_ack_refuse('paging_ack_binding');
 END IF;
 EXECUTE 'SELECT 1 FROM spine.paging_delivery_attempts WHERE tenant_id=$1 AND page_id=$2 '
   ||'ORDER BY slot FOR UPDATE'||suffix USING t,p;
 SELECT count(*) INTO attempt_count FROM spine.paging_delivery_attempts WHERE tenant_id=t AND page_id=p;
 IF attempt_count<>CASE WHEN flow.active_slot='primary' THEN 1 ELSE 2 END OR EXISTS(
  SELECT 1 FROM spine.paging_delivery_attempts a WHERE a.tenant_id=t AND a.page_id=p AND
   (a.recipient_ref IS DISTINCT FROM CASE a.slot WHEN 'primary' THEN flow.primary_ref ELSE flow.backup_ref END
    OR a.created_at IS DISTINCT FROM CASE a.slot WHEN 'primary' THEN flow.prepared_at ELSE flow.escalated_at END
    OR (flow.active_slot='primary' AND a.slot<>'primary'))) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_binding');
 END IF;
 EXECUTE 'SELECT 1 FROM spine.operators WHERE tenant_id=$1 AND handle=ANY($2) '
   ||'ORDER BY handle COLLATE "C" FOR SHARE'||suffix
   USING t,ARRAY[flow.primary_ref,flow.backup_ref,actor];
 -- Literal/tenant/card foreign-key checks cannot add a successful ordinary
 -- row wait after the final timestamp. Card-free pages invent no card lock.
 EXECUTE 'SELECT 1 FROM spine.tenants WHERE tenant_id=$1 FOR SHARE'||suffix INTO locked_key USING t;
 IF locked_key IS NULL THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
 EXECUTE 'SELECT 1 FROM spine.event_literals WHERE literal=ANY($1) ORDER BY literal '
   ||'FOR KEY SHARE'||suffix USING ARRAY['page.acknowledged','page_source.captured'];
 SELECT count(*) INTO literal_count FROM spine.event_literals
   WHERE literal IN ('page.acknowledged','page_source.captured');
 IF literal_count<>2 THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
 -- Includes EH's page-only, pc_state-equivalent source mirror, and absent head.
 PERFORM spine.pc_admit_subject(t,root.subject_kind,root.subject_id,p_nowait);
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_ack_busy',MESSAGE='ACK enclosure admission busy';
END $$;

CREATE FUNCTION spine.paging_ack_decision(t uuid,p uuid,actor text,replay boolean)
 RETURNS timestamptz LANGUAGE plpgsql AS $$
DECLARE f spine.paging_deliveries; c spine.retention_clocks; witness text;
 decision_at timestamptz; fictional boolean; actor_active boolean;
BEGIN
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=t AND page_id=p;
 SELECT * INTO c FROM spine.retention_clocks WHERE tenant_id=t AND clock_id=f.retention_clock_id;
 IF spine.paging_is_birth_policy(t,p)
 AND clock_timestamp()>=least(f.retention_expires_at,c.expires_at) THEN PERFORM spine.paging_ack_refuse('paging_ack_live'); END IF;
 witness:=coalesce(current_setting('spine.paging_ack_witness_at',true),'');
 IF witness='' THEN decision_at:=clock_timestamp();
 ELSE
  SELECT synthetic INTO fictional FROM spine.tenants WHERE tenant_id=t;
  IF fictional IS DISTINCT FROM true OR length(witness)>40 OR witness !~
   '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]{1,6})?(Z|[+-][0-9]{2}:[0-9]{2})$' THEN
   PERFORM spine.paging_ack_refuse('paging_ack_clock');
  END IF;
  BEGIN decision_at:=witness::timestamptz;
  EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN
   PERFORM spine.paging_ack_refuse('paging_ack_clock');
  END;
 END IF;
 IF decision_at IS NULL OR NOT isfinite(decision_at) THEN PERFORM spine.paging_ack_refuse('paging_ack_clock'); END IF;
 -- Preserve Expired -> inactive -> same-actor replay/conflict precedence.
 -- New registered birth-policy cohort also has the independent actual-wall veto above; older cohorts preserve their clock contract.
 IF f.phase='expired' OR decision_at>=LEAST(f.retention_expires_at,c.expires_at) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_live');
 END IF;
 IF decision_at<f.last_observed_at THEN PERFORM spine.paging_ack_refuse('paging_ack_clock'); END IF;
 SELECT active INTO actor_active FROM spine.operators WHERE tenant_id=t AND handle=actor;
 IF actor IS NULL OR actor !~ '^[!-~]{1,64}$' OR actor_active IS DISTINCT FROM true THEN
  PERFORM spine.paging_ack_refuse('paging_ack_actor');
 END IF;
 IF replay THEN
  IF f.acked_by IS DISTINCT FROM actor THEN PERFORM spine.paging_ack_refuse('paging_ack_replay'); END IF;
 ELSE
  IF actor IS DISTINCT FROM CASE f.active_slot WHEN 'primary' THEN f.primary_ref ELSE f.backup_ref END THEN
   PERFORM spine.paging_ack_refuse('paging_ack_actor');
  END IF;
 END IF;
 RETURN decision_at;
END $$;

CREATE FUNCTION spine.paging_ack_admit() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE f spine.paging_deliveries; next_revision bigint; decision_at timestamptz; k text;
BEGIN
 BEGIN
  LOCK TABLE spine.paging_deliveries IN ACCESS SHARE MODE NOWAIT;
 EXCEPTION WHEN lock_not_available THEN
  RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_ack_busy',MESSAGE='ACK preparation relation busy';
 END;
 BEGIN
  LOCK TABLE spine.page_ack_contracts IN ROW SHARE MODE NOWAIT;
  PERFORM 1 FROM spine.page_ack_contracts WHERE tenant_id=OLD.tenant_id AND page_id=OLD.page_id FOR SHARE NOWAIT;
 EXCEPTION WHEN lock_not_available THEN
  RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='paging_ack_busy',MESSAGE='contract admission busy'; END;
 k:=spine.page_ack_contract_kind(OLD.tenant_id,OLD.page_id);
 IF k='legacy-v1' THEN
  IF EXISTS(SELECT 1 FROM spine.paging_deliveries WHERE tenant_id=OLD.tenant_id AND page_id=OLD.page_id)
  THEN PERFORM spine.paging_ack_refuse('paging_ack_binding'); END IF;
  RETURN NEW;
 END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.paging_deliveries WHERE tenant_id=OLD.tenant_id AND page_id=OLD.page_id)
 THEN PERFORM spine.paging_ack_refuse('paging_ack_unconfigured'); END IF;
 IF ROW(NEW.acked_at,NEW.acked_by) IS NOT DISTINCT FROM ROW(OLD.acked_at,OLD.acked_by) THEN RETURN NEW; END IF;
 IF OLD.acked_at IS NOT NULL OR OLD.acked_by IS NOT NULL OR NEW.acked_at IS NULL OR NEW.acked_by IS NULL
 OR ROW(NEW.tenant_id,NEW.page_id,NEW.subject_kind,NEW.subject_id,NEW.card_id,NEW.contact_ref,
        NEW.channel,NEW.sent_at,NEW.ack_deadline,NEW.stale_sealed_at) IS DISTINCT FROM
    ROW(OLD.tenant_id,OLD.page_id,OLD.subject_kind,OLD.subject_id,OLD.card_id,OLD.contact_ref,
        OLD.channel,OLD.sent_at,OLD.ack_deadline,OLD.stale_sealed_at) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_pair');
 END IF;
 -- A bare UPDATE owns its page already. Never block in reverse EH order.
 PERFORM spine.paging_ack_enclose(OLD.tenant_id,OLD.page_id,NEW.acked_by,true);
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=OLD.tenant_id AND page_id=OLD.page_id;
 IF f.acked_at IS NOT NULL OR f.phase NOT IN ('primary','backup','manual_required') THEN
  PERFORM spine.paging_ack_refuse('paging_ack_pair');
 END IF;
 SELECT coalesce(max(h.revision),0)+1 INTO next_revision FROM spine.page_source_heads h
  WHERE tenant_id=OLD.tenant_id AND subject_kind=OLD.subject_kind AND subject_id=OLD.subject_id;
 PERFORM spine.pc_try_staging_ids(ARRAY[spine.paging_ack_uuid(OLD.tenant_id,OLD.page_id),
  spine.pc_capture_uuid(OLD.tenant_id,OLD.subject_kind,OLD.subject_id,next_revision)]);
 -- FIRST authoritative timestamp follows every ordinary row/relation/identity
 -- admission. The caller's requested timestamp is not the stored decision.
 decision_at:=spine.paging_ack_decision(OLD.tenant_id,OLD.page_id,NEW.acked_by,false);
 NEW.acked_at:=decision_at;
 RETURN NEW;
END $$;
CREATE TRIGGER a_paging_ack_admit BEFORE UPDATE OF acked_at,acked_by ON spine.pages
 FOR EACH ROW EXECUTE FUNCTION spine.paging_ack_admit();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER a_paging_ack_admit;

CREATE FUNCTION spine.paging_ack_mirror() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF OLD.acked_at IS NOT NULL OR NEW.acked_at IS NULL OR NEW.acked_by IS NULL
 OR NOT EXISTS(SELECT 1 FROM spine.paging_deliveries WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id)
 THEN RETURN NEW; END IF;
 UPDATE spine.paging_deliveries SET phase='acknowledged',acked_at=NEW.acked_at,
  acked_by=NEW.acked_by,last_observed_at=NEW.acked_at WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
 UPDATE spine.paging_delivery_attempts SET state='cancelled'
  WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id AND state='ready';
 INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
 VALUES(spine.paging_ack_uuid(NEW.tenant_id,NEW.page_id),NEW.tenant_id,NEW.card_id,
        'page.acknowledged',spine.paging_ack_payload(NEW));
 -- The existing EH event mirror owns ONLY page_id/page_status. No confirmation,
 -- task resolution, EH cancellation, fabricated episode capture or port act.
 RETURN NEW;
END $$;
CREATE TRIGGER b_paging_ack_mirror AFTER UPDATE ON spine.pages FOR EACH ROW
 WHEN(OLD.acked_at IS NULL AND NEW.acked_at IS NOT NULL AND NEW.acked_by IS NOT NULL)
 EXECUTE FUNCTION spine.paging_ack_mirror();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER b_paging_ack_mirror;

CREATE FUNCTION spine.paging_ack_event_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE p spine.pages; f spine.paging_deliveries;
BEGIN
 IF NEW.literal<>'page.acknowledged' THEN RETURN NEW; END IF;
 BEGIN
  SELECT * INTO p FROM spine.pages WHERE tenant_id=NEW.tenant_id AND page_id=(NEW.payload->>'page_id')::uuid;
 EXCEPTION WHEN invalid_text_representation THEN PERFORM spine.paging_ack_refuse('paging_ack_event');
 END;
 IF p.page_id IS NULL OR NOT EXISTS(SELECT 1 FROM spine.paging_deliveries
  WHERE tenant_id=p.tenant_id AND page_id=p.page_id) THEN RETURN NEW; END IF;
 PERFORM spine.paging_ack_enclose(p.tenant_id,p.page_id,p.acked_by,true);
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=p.tenant_id AND page_id=p.page_id;
 IF NEW.staging_id IS DISTINCT FROM spine.paging_ack_uuid(p.tenant_id,p.page_id)
 OR NEW.card_id IS DISTINCT FROM p.card_id OR NEW.payload IS DISTINCT FROM spine.paging_ack_payload(p)
 OR p.acked_at IS NULL OR f.phase<>'acknowledged'
 OR ROW(f.acked_at,f.acked_by) IS DISTINCT FROM ROW(p.acked_at,p.acked_by) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_event');
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER paging_ack_event_guard BEFORE INSERT ON spine.event_staging
 FOR EACH ROW EXECUTE FUNCTION spine.paging_ack_event_guard();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER paging_ack_event_guard;

-- Pure fact/pair/no-ready check: usable by the flow's EARLIER deferred event.
-- It must not depend on the page's later deferred y_pc_capture event.
CREATE FUNCTION spine.paging_ack_check_pair(t uuid,id uuid) RETURNS void LANGUAGE plpgsql AS $$
DECLARE p spine.pages; f spine.paging_deliveries; n integer; sid uuid;
BEGIN
 SELECT * INTO p FROM spine.pages WHERE tenant_id=t AND page_id=id;
 SELECT * INTO f FROM spine.paging_deliveries WHERE tenant_id=t AND page_id=id;
 IF p.acked_at IS NULL OR f.phase NOT IN ('acknowledged','expired')
 OR ROW(f.acked_at,f.acked_by) IS DISTINCT FROM ROW(p.acked_at,p.acked_by)
 OR EXISTS(SELECT 1 FROM spine.paging_delivery_attempts WHERE tenant_id=t AND page_id=id AND state='ready') THEN
  PERFORM spine.paging_ack_refuse('paging_ack_complete');
 END IF;
 sid:=spine.paging_ack_uuid(t,id);
 SELECT count(*) INTO n FROM spine.event_staging s WHERE s.tenant_id=t
  AND s.literal='page.acknowledged' AND s.payload->>'page_id'=id::text;
 IF n<>1 OR NOT EXISTS(SELECT 1 FROM spine.event_staging s JOIN spine.page_source_fact_origins o
  ON (o.tenant_id,o.staging_id)=(s.tenant_id,s.staging_id)
  WHERE s.tenant_id=t AND s.staging_id=sid AND s.card_id IS NOT DISTINCT FROM p.card_id
   AND s.literal='page.acknowledged' AND s.payload=spine.paging_ack_payload(p)
   AND o.binding->>'sha256'=spine.pc_stage_sha(s.tenant_id,s.card_id,s.literal,s.payload)
   AND o.binding->'actor'=s.payload->'_actor'
   AND o.binding->'association'=jsonb_build_object('subject_kind',p.subject_kind,'subject_id',p.subject_id,
      'source_table','pages','source_id',p.page_id,'operation','page_acknowledged')) THEN
  PERFORM spine.paging_ack_refuse('paging_ack_complete');
 END IF;
END $$;
CREATE FUNCTION spine.paging_ack_flow_complete() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 PERFORM spine.paging_ack_check_pair(NEW.tenant_id,NEW.page_id);
 RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER paging_ack_flow_complete AFTER UPDATE ON spine.paging_deliveries
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
 WHEN(OLD.acked_at IS NULL AND NEW.acked_at IS NOT NULL)
 EXECUTE FUNCTION spine.paging_ack_flow_complete();
ALTER TABLE spine.paging_deliveries ENABLE ALWAYS TRIGGER paging_ack_flow_complete;

CREATE FUNCTION spine.paging_ack_page_complete() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE n integer; sid uuid:=spine.paging_ack_uuid(NEW.tenant_id,NEW.page_id);
BEGIN
 IF NOT EXISTS(SELECT 1 FROM spine.paging_deliveries WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id)
 THEN RETURN NULL; END IF;
 PERFORM spine.paging_ack_check_pair(NEW.tenant_id,NEW.page_id);
 -- This page-specific queue event sorts after y_pc_capture/z_pc_require on
 -- THIS page. Nested flow events intentionally own no capture dependency.
 SELECT count(*) INTO n FROM spine.page_source_captures c
  JOIN spine.page_source_heads h USING(tenant_id,subject_kind,subject_id)
  JOIN spine.event_staging s ON s.staging_id=c.staging_id
  WHERE c.tenant_id=NEW.tenant_id AND c.subject_kind=NEW.subject_kind AND c.subject_id=NEW.subject_id
   AND c.source_table='pages' AND c.source_id=NEW.page_id AND c.page_id=NEW.page_id
   AND c.operation='page_acknowledged' AND c.card_id IS NOT DISTINCT FROM NEW.card_id
   AND c.before_state IS NOT DISTINCT FROM spine.pc_state('pages',to_jsonb(OLD))
   AND c.after_state=spine.pc_state('pages',to_jsonb(NEW)) AND c.write_xid=pg_current_xact_id()
   AND c.revision<=h.revision
   AND c.staging_id=spine.pc_capture_uuid(c.tenant_id,c.subject_kind,c.subject_id,c.revision)
   AND c.dependencies->'source_fact'->>'staging_id'=sid::text
   AND c.dependencies->'source_fact'->>'sha256'=spine.pc_stage_sha(NEW.tenant_id,NEW.card_id,'page.acknowledged',spine.paging_ack_payload(NEW))
   AND s.tenant_id=c.tenant_id AND s.card_id IS NOT DISTINCT FROM c.card_id
   AND s.literal='page_source.captured' AND s.payload=c.payload AND spine.pc_payload_exact(c);
 IF n<>1 THEN PERFORM spine.paging_ack_refuse('paging_ack_capture'); END IF;
 RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER zz_paging_ack_page_complete AFTER UPDATE ON spine.pages
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
 WHEN(OLD.acked_at IS NULL AND NEW.acked_at IS NOT NULL)
 EXECUTE FUNCTION spine.paging_ack_page_complete();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER zz_paging_ack_page_complete;

CREATE FUNCTION spine.paging_ack_replay(t uuid,p uuid,actor text) RETURNS timestamptz
 LANGUAGE plpgsql AS $$
DECLARE root spine.pages; n integer; decision_at timestamptz;
BEGIN
 PERFORM spine.paging_ack_enclose(t,p,actor,true);
 decision_at:=spine.paging_ack_decision(t,p,actor,true);
 PERFORM spine.paging_ack_check_pair(t,p);
 SELECT * INTO root FROM spine.pages WHERE tenant_id=t AND page_id=p;
 -- Replay validates EXISTING immutable evidence. It never derives head+1,
 -- seeks that future identity, or rejects its own committed original ACK ID.
 SELECT count(*) INTO n FROM spine.page_source_captures c
  JOIN spine.page_source_heads h USING(tenant_id,subject_kind,subject_id)
  JOIN spine.event_staging s ON s.staging_id=c.staging_id
  WHERE c.tenant_id=t AND c.subject_kind=root.subject_kind AND c.subject_id=root.subject_id
   AND c.source_table='pages' AND c.source_id=p AND c.page_id=p AND c.operation='page_acknowledged'
   AND c.before_state=spine.pc_state('pages',to_jsonb(root)||jsonb_build_object('acked_at',NULL,'acked_by',NULL))
   AND c.after_state=spine.pc_state('pages',to_jsonb(root)) AND c.card_id IS NOT DISTINCT FROM root.card_id
   AND c.revision<=h.revision AND spine.pc_payload_exact(c)
   AND c.staging_id=spine.pc_capture_uuid(t,c.subject_kind,c.subject_id,c.revision)
   AND c.dependencies->'source_fact'->>'staging_id'=spine.paging_ack_uuid(t,p)::text
   AND c.dependencies->'source_fact'->>'sha256'=spine.pc_stage_sha(t,root.card_id,'page.acknowledged',spine.paging_ack_payload(root))
   AND s.tenant_id=t AND s.card_id IS NOT DISTINCT FROM c.card_id
   AND s.literal='page_source.captured' AND s.payload=c.payload;
 IF n<>1 THEN PERFORM spine.paging_ack_refuse('paging_ack_replay'); END IF;
 UPDATE spine.paging_deliveries SET last_observed_at=decision_at WHERE tenant_id=t AND page_id=p;
 RETURN decision_at;
END $$;

-- Exact0127 function replacement with ONLY the prepared ACK timestamp arm.
CREATE OR REPLACE FUNCTION spine.eh_page_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; contact spine.oncall_contacts; policy jsonb;
BEGIN
 IF TG_OP='UPDATE' AND OLD.subject_kind='emergency_handoff' AND
  (NEW.subject_kind IS DISTINCT FROM OLD.subject_kind OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
   OR NEW.page_id IS DISTINCT FROM OLD.page_id OR NEW.subject_id IS DISTINCT FROM OLD.subject_id OR NEW.card_id IS DISTINCT FROM OLD.card_id
   OR NEW.contact_ref IS DISTINCT FROM OLD.contact_ref OR NEW.channel IS DISTINCT FROM OLD.channel
   OR NEW.ack_deadline IS DISTINCT FROM OLD.ack_deadline OR NEW.sent_at IS DISTINCT FROM OLD.sent_at
   OR (NEW.acked_at IS NULL AND NEW.acked_by IS DISTINCT FROM OLD.acked_by)
   OR (OLD.stale_sealed_at IS NOT NULL AND NEW.stale_sealed_at IS DISTINCT FROM OLD.stale_sealed_at)
   OR (OLD.acked_at IS NOT NULL AND (NEW.acked_at IS DISTINCT FROM OLD.acked_at OR NEW.acked_by IS DISTINCT FROM OLD.acked_by))) THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 IF NEW.subject_kind<>'emergency_handoff' THEN RETURN NEW; END IF;
 IF TG_OP='UPDATE' AND OLD.subject_kind<>'emergency_handoff' THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 PERFORM spine.eh_context(NEW.tenant_id);
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.subject_id);
 IF e.episode_id IS NULL OR NEW.card_id IS DISTINCT FROM e.card_id THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 IF TG_OP='UPDATE' AND NEW.acked_at IS DISTINCT FROM OLD.acked_at THEN
  IF OLD.acked_at IS NOT NULL OR spine.is_visible_text(NEW.acked_by) IS DISTINCT FROM true THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  IF EXISTS(SELECT 1 FROM spine.paging_deliveries WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id) THEN
   -- a_paging_ack_admit already completed all admission and chose this finite
   -- prepared ACK time. Preserve it; only unprepared v1 keeps old tx time.
   IF NEW.acked_at IS NULL OR NOT isfinite(NEW.acked_at)
    OR NEW.acked_by !~ '^[!-~]{1,64}$' THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  ELSE
   NEW.acked_at:=transaction_timestamp();
  END IF;
 END IF;
 IF TG_OP='UPDATE' AND NEW.stale_sealed_at IS DISTINCT FROM OLD.stale_sealed_at THEN
  IF OLD.stale_sealed_at IS NOT NULL OR OLD.acked_at IS NOT NULL OR OLD.ack_deadline>=transaction_timestamp()
   OR NEW.acked_at IS DISTINCT FROM OLD.acked_at THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  NEW.stale_sealed_at:=transaction_timestamp();
 END IF;
 IF TG_OP='INSERT' THEN
  NEW.sent_at:=transaction_timestamp();
  policy:=(SELECT value FROM spine.send_policy WHERE policy_key='oncall_page_ack' ORDER BY version DESC LIMIT 1);
  IF NOT coalesce(jsonb_typeof(policy->'minutes')='number' AND policy->>'minutes'~'^[1-9][0-9]*$',false)
   THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  IF NEW.ack_deadline IS DISTINCT FROM NEW.sent_at+make_interval(mins=>(policy->>'minutes')::integer)
    OR NEW.stale_sealed_at IS NOT NULL THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
  contact:=(SELECT x FROM spine.oncall_contacts x WHERE x.tenant_id=NEW.tenant_id);
  IF contact.tenant_id IS NULL OR NEW.contact_ref IS DISTINCT FROM contact.contact_ref OR NEW.channel IS DISTINCT FROM contact.channel
   OR NOT (e.phase='manual_required' OR e.first_due_at<clock_timestamp())
   OR NEW.acked_at IS NOT NULL OR NEW.acked_by IS NOT NULL THEN PERFORM spine.eh_refuse('eh_page_binding'); END IF;
 END IF;
 RETURN NEW;
END $$;

-- Exact R302 guard replacement with only root-ACK join checks added.
CREATE OR REPLACE FUNCTION spine.paging_delivery_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE page_row spine.pages%ROWTYPE; expected_primary text;
BEGIN
 IF TG_OP='DELETE' THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging proof projection missing; root deletion refused';
 END IF;
 IF TG_OP='INSERT' THEN
  SELECT * INTO page_row FROM spine.pages
   WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id FOR KEY SHARE;
  IF NOT FOUND THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='existing root page required';
  END IF;
  IF page_row.acked_at IS NOT NULL THEN
   PERFORM spine.paging_ack_refuse('paging_ack_pair');
  END IF;
  expected_primary:=CASE WHEN page_row.contact_ref ~ '^[!-~]{1,64}$'
                         THEN page_row.contact_ref ELSE NULL END;
  IF NEW.primary_ref IS DISTINCT FROM expected_primary
     OR NEW.original_deadline IS DISTINCT FROM page_row.ack_deadline THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='primary responsibility must match original page';
  END IF;
  IF NEW.phase NOT IN ('primary','backup') OR NEW.last_observed_at<>NEW.prepared_at
     OR NEW.acked_at IS NOT NULL OR NEW.acked_by IS NOT NULL
     OR NEW.manual_required_at IS NOT NULL
     OR (NEW.active_slot='backup' AND NEW.escalated_at IS DISTINCT FROM NEW.prepared_at) THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='invalid initial paging responsibility';
  END IF;
  RETURN NEW;
 END IF;
 IF ROW(NEW.tenant_id,NEW.page_id,NEW.root_binding_sha256,NEW.ack_seconds,
        NEW.ack_policy_version,NEW.original_deadline,NEW.retention_clock_id,
        NEW.retention_policy_ref,NEW.retention_expires_at,NEW.prepared_at)
    IS DISTINCT FROM
    ROW(OLD.tenant_id,OLD.page_id,OLD.root_binding_sha256,OLD.ack_seconds,
        OLD.ack_policy_version,OLD.original_deadline,OLD.retention_clock_id,
        OLD.retention_policy_ref,OLD.retention_expires_at,OLD.prepared_at)
    OR NEW.last_observed_at<OLD.last_observed_at OR OLD.purged_at IS NOT NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging binding is immutable';
 END IF;
 IF ROW(NEW.primary_ref,NEW.backup_ref) IS DISTINCT FROM ROW(OLD.primary_ref,OLD.backup_ref) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging recipients are immutable';
 END IF;
 IF NEW.phase<>OLD.phase AND NOT (
    (OLD.phase='primary' AND NEW.phase IN ('backup','acknowledged','expired')) OR
    (OLD.phase='backup' AND NEW.phase IN ('manual_required','acknowledged','expired')) OR
    (OLD.phase='manual_required' AND NEW.phase IN ('acknowledged','expired')) OR
    (OLD.phase='acknowledged' AND NEW.phase='expired')) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='invalid paging phase transition';
 END IF;
 -- The responsibility tuple changes only in the one primary->backup transfer.
 -- Terminal observations preserve it; an ACK cannot silently rebind its actor.
 IF ROW(NEW.active_slot,NEW.next_due_at,NEW.escalated_at) IS DISTINCT FROM
    ROW(OLD.active_slot,OLD.next_due_at,OLD.escalated_at) AND NOT (
     OLD.phase='primary' AND NEW.phase='backup'
     AND OLD.active_slot='primary' AND NEW.active_slot='backup'
     AND OLD.escalated_at IS NULL AND NEW.escalated_at IS NOT NULL
     AND NEW.escalated_at=NEW.last_observed_at
     AND NEW.next_due_at=NEW.escalated_at+make_interval(secs=>NEW.ack_seconds)) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging responsibility tuple cannot be rewritten';
 END IF;
 IF NEW.manual_required_at IS DISTINCT FROM OLD.manual_required_at AND NOT (
     OLD.manual_required_at IS NULL AND NEW.manual_required_at IS NOT NULL
     AND OLD.phase='backup' AND NEW.phase='manual_required'
     AND NEW.manual_required_at=NEW.last_observed_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging manual transition is immutable';
 END IF;
 IF ROW(NEW.acked_at,NEW.acked_by) IS DISTINCT FROM ROW(OLD.acked_at,OLD.acked_by) AND NOT (
     OLD.acked_at IS NULL AND OLD.acked_by IS NULL
     AND NEW.acked_at IS NOT NULL AND NEW.acked_by IS NOT NULL
     AND OLD.phase IN ('primary','backup','manual_required') AND NEW.phase='acknowledged'
     AND NEW.acked_at=NEW.last_observed_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging acknowledgement is immutable';
 END IF;
 -- Root is the sole ACK edge. A direct flow-only ACK cannot manufacture it.
 IF NEW.acked_at IS NOT NULL THEN
  SELECT * INTO page_row FROM spine.pages WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
  IF ROW(NEW.acked_at,NEW.acked_by) IS DISTINCT FROM ROW(page_row.acked_at,page_row.acked_by) THEN
   PERFORM spine.paging_ack_refuse('paging_ack_pair');
  END IF;
 END IF;
 RETURN NEW;
END $$;
COMMIT;
