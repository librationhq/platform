-- 6114 source reconciliation: composition4 paging safeguards plus6097 source associations.
-- PRIVATE STATIC / ALL UNRUN / UNNUMBERED. Independent combined-source review owed.
-- Original sources remain immutable; this candidate is not installed or adopted.
-- Narrow claim: source-derived minimal transition observations in the existing
-- sealed chain. Authentication/completeness limits remain explicit in payloads.
-- No historical migration, v1 payload, source performer, role or transaction
-- owner is replaced. Original0127 guards still run BEFORE these constraints.
BEGIN;
INSERT INTO spine.event_literals(literal,namespace,added_version,note) VALUES
 ('page_source.captured','page_source','page-source-observation/v1',
  'R151 cell route; private6024: source-derived minimal observation of a paging root transition. INTERNAL closure remains INTERNAL; this is a new observation, never an old closure literal or proof of human authentication.');

CREATE TABLE spine.page_source_heads (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 subject_kind text NOT NULL CHECK(subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff')),
 subject_id uuid NOT NULL, revision bigint NOT NULL CHECK(revision>0),
 admission text NOT NULL CHECK(admission IN ('guarded_birth','legacy_unqualified')),
 admission_observed_at timestamptz NOT NULL,
 PRIMARY KEY(tenant_id,subject_kind,subject_id)
);
CREATE TABLE spine.page_source_captures (
 tenant_id uuid NOT NULL, subject_kind text NOT NULL, subject_id uuid NOT NULL,
 revision bigint NOT NULL CHECK(revision>0),
 source_table text NOT NULL CHECK(source_table IN ('escalation_tasks','staging_quarantine','restore_reach_tasks','emergency_handoffs','pages')),
 source_id uuid NOT NULL, operation text NOT NULL CHECK(operation IN ('source_born','legacy_observed','internal_closed','source_transition','origin_corrected','page_linked','page_acknowledged','page_stale')),
 card_id uuid, page_id uuid, before_state jsonb, after_state jsonb NOT NULL,
 authority jsonb NOT NULL, dependencies jsonb NOT NULL,
 staging_id uuid NOT NULL UNIQUE,
 write_xid xid8 NOT NULL,
 payload jsonb NOT NULL,
 PRIMARY KEY(tenant_id,subject_kind,subject_id,revision),
 FOREIGN KEY(tenant_id,subject_kind,subject_id) REFERENCES spine.page_source_heads(tenant_id,subject_kind,subject_id),
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
 FOREIGN KEY(staging_id) REFERENCES spine.event_staging(staging_id) DEFERRABLE INITIALLY DEFERRED
);
ALTER TABLE spine.page_source_heads ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.page_source_heads FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.page_source_heads USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
ALTER TABLE spine.page_source_captures ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.page_source_captures FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.page_source_captures USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.page_source_heads,spine.page_source_captures FROM PUBLIC,spine_console_reader,spine_console_owner;

CREATE FUNCTION spine.pc_refuse() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='page source capture is immutable'; END $$;
CREATE TRIGGER pc_capture_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.page_source_captures FOR EACH STATEMENT EXECUTE FUNCTION spine.pc_refuse();
ALTER TABLE spine.page_source_captures ENABLE ALWAYS TRIGGER pc_capture_immutable;
-- Trigger depth is provenance of this finite source mechanism, NOT human auth.
-- An unrestricted DDL owner can replace triggers and is outside this DML claim.
CREATE FUNCTION spine.pc_internal_write() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF pg_trigger_depth()<2 THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='page source index has no source transition'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER pc_capture_source_only BEFORE INSERT ON spine.page_source_captures FOR EACH ROW EXECUTE FUNCTION spine.pc_internal_write();
ALTER TABLE spine.page_source_captures ENABLE ALWAYS TRIGGER pc_capture_source_only;
CREATE TRIGGER pc_head_source_only BEFORE INSERT OR UPDATE ON spine.page_source_heads FOR EACH ROW EXECUTE FUNCTION spine.pc_internal_write();
ALTER TABLE spine.page_source_heads ENABLE ALWAYS TRIGGER pc_head_source_only;
CREATE TRIGGER pc_head_noerase BEFORE DELETE OR TRUNCATE ON spine.page_source_heads FOR EACH STATEMENT EXECUTE FUNCTION spine.pc_refuse();
ALTER TABLE spine.page_source_heads ENABLE ALWAYS TRIGGER pc_head_noerase;

-- Closed typed projections. r is transient source input, never persisted whole.
-- Unknown free task-kind text is not made permanent in the new proof.
CREATE FUNCTION spine.pc_state(tbl text,r jsonb) RETURNS jsonb LANGUAGE plpgsql IMMUTABLE AS $$
DECLARE k text;
BEGIN
 IF r IS NULL THEN RETURN NULL; END IF;
 CASE tbl
 WHEN 'escalation_tasks' THEN
  k:=CASE WHEN r->>'kind' IN ('notice_draft','assignment_ack','card_waiting_received','card_waiting_understanding','card_waiting_triage_review','card_waiting_routing_exception','card_waiting_triaged','card_waiting_owner_assigned','handoff_unconfirmed','ride_back_negatives') THEN r->>'kind' ELSE 'unclassified' END;
  RETURN jsonb_build_object('task_kind',k,'opened_at',to_jsonb(spine.eh_time((r->>'opened_at')::timestamptz)),'closed_at',to_jsonb(spine.eh_time((r->>'resolved_at')::timestamptz)));
 WHEN 'staging_quarantine' THEN
  RETURN jsonb_build_object('shape',CASE WHEN r->'staging_row'->>'source'='spine.intake_overflow' THEN 'intake_report' WHEN r->'staging_row' ? 'staging_id' THEN 'fold_event' ELSE 'unknown' END,
   'paged_at',to_jsonb(spine.eh_time((r->>'paged_at')::timestamptz)),'opened_at',to_jsonb(spine.eh_time((r->>'created_at')::timestamptz)),'closed_at',to_jsonb(spine.eh_time((r->>'reconciled_at')::timestamptz)));
 WHEN 'restore_reach_tasks' THEN
  RETURN jsonb_build_object('notice_id',r->'notice_id','opened_at',to_jsonb(spine.eh_time((r->>'opened_at')::timestamptz)),'high_need',r->'high_need',
   'opened_reason',CASE WHEN r->>'reason' IN ('unreached_timeout','endpoint_suppressed','channel_failed','outcome_unknown') THEN r->>'reason' ELSE 'unclassified' END,'closed_at',to_jsonb(spine.eh_time((r->>'resolved_at')::timestamptz)));
 WHEN 'emergency_handoffs' THEN
  RETURN jsonb_build_object('source_revision',r->'revision','origin_at',to_jsonb(spine.eh_time((r->>'origin_at')::timestamptz)),'origin_basis',r->'origin_basis','first_due_at',to_jsonb(spine.eh_time((r->>'first_due_at')::timestamptz)),
   'phase',r->'phase','contact_index',r->'contact_index','next_due_at',to_jsonb(spine.eh_time((r->>'next_due_at')::timestamptz)),'recovery_pending',r->'recovery_pending',
   'owner_operator_id',r->'owner_operator_id','artifact_id',r->'artifact_id','predecessor_seq',r->'predecessor_seq');
 WHEN 'pages' THEN
  RETURN jsonb_build_object('page_id',r->'page_id','sent_at',to_jsonb(spine.eh_time((r->>'sent_at')::timestamptz)),'ack_deadline',to_jsonb(spine.eh_time((r->>'ack_deadline')::timestamptz)),
   'acked_at',to_jsonb(spine.eh_time((r->>'acked_at')::timestamptz)),'stale_sealed_at',to_jsonb(spine.eh_time((r->>'stale_sealed_at')::timestamptz)),'contact_ref',r->'contact_ref','channel',r->'channel');
 ELSE RAISE EXCEPTION 'unknown source table';
 END CASE;
END $$;
CREATE FUNCTION spine.pc_kind(tbl text,r jsonb) RETURNS text LANGUAGE sql IMMUTABLE AS $$
 SELECT CASE tbl WHEN 'escalation_tasks' THEN 'escalation_task' WHEN 'staging_quarantine' THEN 'fold_quarantine'
 WHEN 'restore_reach_tasks' THEN 'restore_reach_high_need' WHEN 'emergency_handoffs' THEN 'emergency_handoff' WHEN 'pages' THEN r->>'subject_kind' END
$$;
CREATE FUNCTION spine.pc_id(tbl text,r jsonb) RETURNS uuid LANGUAGE sql IMMUTABLE AS $$
 SELECT (CASE tbl WHEN 'escalation_tasks' THEN r->>'task_id' WHEN 'staging_quarantine' THEN r->>'quarantine_id'
 WHEN 'restore_reach_tasks' THEN r->>'task_id' WHEN 'emergency_handoffs' THEN r->>'episode_id' WHEN 'pages' THEN r->>'subject_id' END)::uuid
$$;
CREATE FUNCTION spine.pc_operation(tbl text,old_r jsonb,new_r jsonb,had_head boolean) RETURNS text LANGUAGE plpgsql IMMUTABLE AS $$
BEGIN
 IF spine.pc_state(tbl,old_r) IS NOT DISTINCT FROM spine.pc_state(tbl,new_r) THEN RETURN NULL; END IF;
 IF tbl='pages' THEN
  IF old_r IS NULL THEN RETURN 'page_linked'; END IF;
  IF old_r->>'acked_at' IS NULL AND new_r->>'acked_at' IS NOT NULL THEN RETURN 'page_acknowledged'; END IF;
  IF old_r->>'stale_sealed_at' IS NULL AND new_r->>'stale_sealed_at' IS NOT NULL THEN RETURN 'page_stale'; END IF;
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='unsupported page transition';
 END IF;
 IF old_r IS NULL THEN RETURN 'source_born'; END IF;
 IF tbl='escalation_tasks' AND old_r->>'resolved_at' IS NULL AND new_r->>'resolved_at' IS NOT NULL THEN RETURN 'internal_closed'; END IF;
 IF tbl='emergency_handoffs' AND old_r->>'origin_at' IS DISTINCT FROM new_r->>'origin_at' THEN RETURN 'origin_corrected'; END IF;
 IF NOT had_head THEN RETURN 'legacy_observed'; END IF;
 RETURN 'source_transition';
END $$;

-- Refuse invented identity/reset/reopen changes without replacing domain law.
-- Emergency retains its original exact origin/callback guard; no reset exception.
CREATE FUNCTION spine.pc_source_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a jsonb; b jsonb; allowed text[]; kept jsonb;
BEGIN
 IF TG_OP IN ('DELETE','TRUNCATE') THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='source erasure is outside6024'; END IF;
 IF TG_OP='INSERT' THEN
  IF TG_TABLE_NAME='pages' THEN
   IF NEW.subject_kind='escalation_task' AND NOT EXISTS(SELECT 1 FROM spine.escalation_tasks t WHERE t.tenant_id=NEW.tenant_id AND t.task_id=NEW.subject_id AND t.card_id IS NOT DISTINCT FROM NEW.card_id) THEN RAISE EXCEPTION 'page task binding'; END IF;
   IF NEW.subject_kind='fold_quarantine' AND (NEW.card_id IS NOT NULL OR NOT EXISTS(SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=NEW.tenant_id AND q.quarantine_id=NEW.subject_id)) THEN RAISE EXCEPTION 'page quarantine binding'; END IF;
   IF NEW.subject_kind='restore_reach_high_need' AND NOT EXISTS(SELECT 1 FROM spine.restore_reach_tasks r JOIN spine.notices n ON n.tenant_id=r.tenant_id AND n.notice_id=r.notice_id WHERE r.tenant_id=NEW.tenant_id AND r.task_id=NEW.subject_id AND r.high_need AND n.card_id=NEW.card_id) THEN RAISE EXCEPTION 'page high-need binding'; END IF;
   -- emergency exact identity, timing and actor law remains original0127's.
  END IF;
  RETURN NEW;
 END IF;
 a:=to_jsonb(OLD);b:=to_jsonb(NEW);
 IF TG_TABLE_NAME='emergency_handoffs' THEN RETURN NEW; END IF;
 -- Preserve selected5734 damper's existing R174 admitted-report scrub.
 -- It changes bounded content custody, not immutable observation payloads.
 IF TG_TABLE_NAME='staging_quarantine' AND OLD.staging_row IS DISTINCT FROM NEW.staging_row THEN
  kept:=jsonb_build_object('source','spine.intake_overflow','payload','{}'::jsonb);
  IF OLD.staging_row ? 'overflow_id' THEN kept:=kept||jsonb_build_object('overflow_id',OLD.staging_row->'overflow_id'); END IF;
  IF OLD.reconciled_at IS NOT NULL AND OLD.staging_row->>'source'='spine.intake_overflow'
   AND NOT (OLD.staging_row->'payload' ? 'appeal') AND NEW.staging_row=kept
   AND (a-'staging_row')=(b-'staging_row') AND EXISTS(
    SELECT 1 FROM spine.event_staging s JOIN spine.reports r ON r.tenant_id=s.tenant_id
     AND r.report_id::text=s.payload->>'report_id' AND r.card_id=s.card_id
    WHERE s.tenant_id=NEW.tenant_id AND s.literal='quarantine.readmitted'
     AND s.payload->>'quarantine_id'=NEW.quarantine_id::text) THEN RETURN NEW; END IF;
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='quarantine content change lacks exact admitted-report scrub';
 END IF;
 allowed:=CASE TG_TABLE_NAME WHEN 'escalation_tasks' THEN ARRAY['resolved_at','resolved_by','resolution_note']
 WHEN 'staging_quarantine' THEN ARRAY['paged_at','reconciled_at','reconciled_by','reconciled_reason']
 WHEN 'restore_reach_tasks' THEN ARRAY['resolved_at','resolved_by','resolved_reason']
 WHEN 'pages' THEN ARRAY['acked_at','acked_by','stale_sealed_at'] END;
 IF (a-allowed) IS DISTINCT FROM (b-allowed) THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='source identity/content is immutable'; END IF;
 IF TG_TABLE_NAME='staging_quarantine' THEN
  IF OLD.paged_at IS NOT NULL AND NEW.paged_at IS DISTINCT FROM OLD.paged_at THEN RAISE EXCEPTION 'quarantine page mark immutable'; END IF;
  IF OLD.reconciled_at IS NOT NULL AND a IS DISTINCT FROM b THEN
   IF (a-'paged_at') IS DISTINCT FROM (b-'paged_at') THEN RAISE EXCEPTION 'quarantine closure immutable'; END IF;
  END IF;
  IF OLD.reconciled_at IS NULL AND NEW.reconciled_at IS NOT NULL AND NEW.staging_row->>'source' IS DISTINCT FROM 'spine.intake_overflow' THEN RAISE EXCEPTION 'fold poison is not an intake report'; END IF;
 ELSIF TG_TABLE_NAME IN ('escalation_tasks','restore_reach_tasks') THEN
  IF a->>'resolved_at' IS NOT NULL AND a IS DISTINCT FROM b THEN RAISE EXCEPTION 'source closure immutable'; END IF;
 ELSIF TG_TABLE_NAME='pages' THEN
  IF (OLD.acked_at IS NOT NULL AND (NEW.acked_at,NEW.acked_by) IS DISTINCT FROM (OLD.acked_at,OLD.acked_by))
   OR (OLD.stale_sealed_at IS NOT NULL AND NEW.stale_sealed_at IS DISTINCT FROM OLD.stale_sealed_at)
   OR (OLD.stale_sealed_at IS NULL AND NEW.stale_sealed_at IS NOT NULL AND (NEW.acked_at IS NOT NULL OR NEW.ack_deadline>=NEW.stale_sealed_at)) THEN RAISE EXCEPTION 'page clock/ack transition'; END IF;
 END IF;
 RETURN NEW;
END $$;

-- Evidence arms are root-FIRST. page_id is null for a true pre-page birth.
-- A private command receipt is named as that receipt, never promoted to an old
-- event or to independent SQL authentication. At-act identity is the stored
-- command owner, not a later directory lookup or the source's nonempty name.
CREATE FUNCTION spine.pc_authority(t uuid,tbl text,r jsonb,op text) RETURNS jsonb LANGUAGE plpgsql VOLATILE AS $$
DECLARE x record;
BEGIN
 IF tbl='escalation_tasks' AND op='internal_closed' THEN
  SELECT e.command_id,c.owner_operator_id,c.version,b.binding_schema,b.purpose,b.key_id,encode(b.digest,'hex') AS binding_digest,o.handle INTO x
   FROM spine.holds_command_task_effects_private e JOIN spine.triage_commands_private c USING(tenant_id,command_id)
   JOIN spine.triage_command_events_private f USING(tenant_id,command_id)
   JOIN spine.triage_command_binding_private b USING(tenant_id,command_id)
   JOIN spine.operators o ON (o.tenant_id,o.operator_id)=(c.tenant_id,c.owner_operator_id)
   WHERE e.tenant_id=t AND e.task_id=(r->>'task_id')::uuid AND e.card_id=(r->>'card_id')::uuid
    AND e.resolved_at=(r->>'resolved_at')::timestamptz AND c.card_id=e.card_id
    AND c.family='holds' AND c.operation='stale-resolve' AND f.event_kind='committed' AND f.effect_kind='task' AND f.staging_id IS NULL
    AND o.handle=r->>'resolved_by' AND b.purpose='holds-command-binding/v1'
    AND 1=(SELECT count(*) FROM spine.holds_command_task_effects_private ee WHERE ee.tenant_id=t AND ee.task_id=(r->>'task_id')::uuid AND ee.resolved_at=(r->>'resolved_at')::timestamptz);
  IF FOUND THEN RETURN jsonb_build_object('state','private_command_effect','command_id',x.command_id,'operator_id',x.owner_operator_id,'command_schema',x.version,
   'actor_ref',x.handle,'binding_schema',x.binding_schema,'binding_purpose',x.purpose,'key_ref',x.key_id,'binding_digest',x.binding_digest,
   'authentication','service_guard_not_independent_DML_authentication'); END IF;
 END IF;
 IF op='internal_closed' OR op='page_acknowledged' OR (r->>'resolved_at' IS NOT NULL) OR (r->>'reconciled_at' IS NOT NULL)
  THEN RETURN jsonb_build_object('state','unavailable','reason','no_durable_authenticated_witness'); END IF;
 RETURN jsonb_build_object('state','source_observation','source_table',tbl);
END $$;


-- Minimal immutable dependency commitments. These record only hashes, typed
-- source associations and the original actor; no source prose/member copy.
-- They are dependencies of the SAME capture mechanism, not a proof exporter.
CREATE TABLE spine.page_source_fact_origins (
 staging_id uuid PRIMARY KEY, tenant_id uuid NOT NULL REFERENCES spine.tenants,
 binding jsonb NOT NULL
);
CREATE TABLE spine.page_source_emergency_dependencies (
 tenant_id uuid NOT NULL REFERENCES spine.tenants, episode_id uuid NOT NULL,
 from_revision bigint NOT NULL, to_revision bigint NOT NULL,
 source_table text NOT NULL CHECK(source_table IN ('emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits')),
 source_id uuid NOT NULL, source_before_sha256 text, source_after_sha256 text NOT NULL,
 facts jsonb NOT NULL, write_xid xid8 NOT NULL,
 PRIMARY KEY(tenant_id,episode_id,from_revision,to_revision),
 CHECK(to_revision>from_revision)
);
DO $$ DECLARE tbl text; BEGIN
 FOREACH tbl IN ARRAY ARRAY['page_source_fact_origins','page_source_emergency_dependencies'] LOOP
  EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',tbl);
  EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',tbl);
  EXECUTE format('CREATE POLICY tenant_isolation ON spine.%I USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant())',tbl);
  EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_console_reader,spine_console_owner',tbl);
  EXECUTE format('CREATE TRIGGER pc_dependency_source_only BEFORE INSERT ON spine.%I FOR EACH ROW EXECUTE FUNCTION spine.pc_internal_write()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER pc_dependency_source_only',tbl);
  EXECUTE format('CREATE TRIGGER pc_dependency_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.%I FOR EACH STATEMENT EXECUTE FUNCTION spine.pc_refuse()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER pc_dependency_immutable',tbl);
 END LOOP;
END $$;
-- 6047 identity/admission protocol v1. INVOKER only, no grant or auth claim.
-- Two-int1885431654 (stage) and1885431655 (subject) are distinct from the
-- selected R302 attempt namespace1885431653 and all inspected bigint protocols.
-- Hash aliases can cause contention/refusal; full UUID/composite keys are identity.
CREATE FUNCTION spine.pc_versioned_uuid(ns uuid, name text) RETURNS uuid
 LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE bytes bytea;
BEGIN
 bytes:=substring(public.digest(pg_catalog.uuid_send(ns)||convert_to(name,'UTF8'),'sha1') FROM 1 FOR 16);
 bytes:=set_byte(bytes,6,(get_byte(bytes,6)&15)|80);
 bytes:=set_byte(bytes,8,(get_byte(bytes,8)&63)|128);
 RETURN encode(bytes,'hex')::uuid;
END $$;
CREATE FUNCTION spine.paging_ack_uuid(t uuid,p uuid) RETURNS uuid
 LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT spine.pc_versioned_uuid('a1a46efb-42aa-5ed2-9bd4-604700000001'::uuid,t::text||'|'||p::text)
$$;
CREATE FUNCTION spine.pc_capture_uuid(t uuid,k text,s uuid,r bigint) RETURNS uuid
 LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT spine.pc_versioned_uuid('a1a46efb-42aa-5ed2-9bd4-604700000002'::uuid,
   t::text||'|'||k||'|'||s::text||'|'||r::text)
$$;
CREATE FUNCTION spine.pc_try_staging_ids(ids uuid[]) RETURNS void LANGUAGE plpgsql AS $$
DECLARE resource integer;
BEGIN
 IF ids IS NULL OR array_ndims(ids) IS DISTINCT FROM 1 OR cardinality(ids) NOT BETWEEN 1 AND 2 THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='pc_stage_identity',MESSAGE='one or two stage identities required';
 END IF;
 IF array_position(ids,NULL::uuid) IS NOT NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='pc_stage_identity',MESSAGE='nonnull stage identities required';
 END IF;
 -- Sort/dedupe ACTUAL signed hash resources, not UUID lexical order. Both
 -- generic producer and public ACK acquisition are try-only: neither may wait
 -- holding an episode while a stage owner is about to enter its EH mirror.
 FOR resource IN SELECT DISTINCT hashtext('spine.stage.identity.v1|'||u::text)
  FROM unnest(ids) AS x(u) ORDER BY 1 LOOP
  IF NOT pg_try_advisory_xact_lock(1885431654,resource) THEN
   RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='pc_stage_busy',MESSAGE='stage identity admission busy';
  END IF;
 END LOOP;
 IF EXISTS(SELECT 1 FROM spine.event_staging WHERE staging_id=ANY(ids))
 OR EXISTS(SELECT 1 FROM spine.page_source_fact_origins WHERE staging_id=ANY(ids)) THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='pc_stage_identity',MESSAGE='stage identity already committed or used';
 END IF;
END $$;
CREATE FUNCTION spine.pc_stage_admit() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='pc_stage_identity',MESSAGE='current tenant required';
 END IF;
 PERFORM spine.pc_try_staging_ids(ARRAY[NEW.staging_id]);
 RETURN NEW;
END $$;
-- Public0131 continues to guard UPDATE/DELETE/TRUNCATE, including every rekey.
-- There is deliberately no new generic staging UPDATE identity guard here.
CREATE TRIGGER a_pc_staging_admit BEFORE INSERT ON spine.event_staging
 FOR EACH ROW EXECUTE FUNCTION spine.pc_stage_admit();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER a_pc_staging_admit;
-- The capture table has an earlier UNIQUE(staging_id) than event_staging's
-- INSERT. This hook admits the SAME resource before that earlier index entry.
CREATE TRIGGER a_pc_capture_stage_admit BEFORE INSERT ON spine.page_source_captures
 FOR EACH ROW EXECUTE FUNCTION spine.pc_stage_admit();
ALTER TABLE spine.page_source_captures ENABLE ALWAYS TRIGGER a_pc_capture_stage_admit;

CREATE FUNCTION spine.pc_admit_subject(t uuid,k text,s uuid,p_nowait boolean DEFAULT true)
 RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE resource integer; n bigint; suffix text;
BEGIN
 IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant() OR s IS NULL OR k IS NULL
 OR k NOT IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff') THEN
  RAISE EXCEPTION USING ERRCODE='23514',CONSTRAINT='pc_subject_identity',MESSAGE='bounded current subject required';
 END IF;
 resource:=hashtext('spine.pc.subject.v1|'||t::text||'|'||k||'|'||s::text);
 IF p_nowait THEN
  IF NOT pg_try_advisory_xact_lock(1885431655,resource) THEN
   RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='pc_subject_busy',MESSAGE='source subject admission busy';
  END IF;
 ELSE
  PERFORM pg_advisory_xact_lock(1885431655,resource);
 END IF;
 suffix:=CASE WHEN p_nowait THEN ' NOWAIT' ELSE '' END;
 -- The key above covers the absent-head case too. Do not create a dummy head
 -- or revision here; the actual deferred source transition owns that write.
 EXECUTE 'SELECT revision FROM spine.page_source_heads WHERE tenant_id=$1 '
   ||'AND subject_kind=$2 AND subject_id=$3 FOR UPDATE'||suffix INTO n USING t,k,s;
 RETURN coalesce(n,0);
EXCEPTION WHEN lock_not_available THEN
 RAISE EXCEPTION USING ERRCODE='55P03',CONSTRAINT='pc_subject_busy',MESSAGE='source head admission busy';
END $$;

CREATE FUNCTION spine.pc_stage_sha(t uuid,c uuid,l text,p jsonb) RETURNS text LANGUAGE sql IMMUTABLE AS $$
 SELECT spine.eh_sha(jsonb_build_object('tenant_id',t,'card_id',c,'literal',l,'payload',p))
$$;
-- Compare original producer meaning with the actual typed source. No new
-- actor/prose retention: existing origin actor/hash and capture state suffice.
-- Source-time and deferred requirement both call this; original0127 remains.
CREATE FUNCTION spine.pc_original_meaning(tbl text,r jsonb,op text,p jsonb) RETURNS boolean LANGUAGE plpgsql IMMUTABLE AS $$
BEGIN
 IF tbl='pages' THEN
  IF p->>'page_id' IS DISTINCT FROM r->>'page_id' OR p->>'subject_kind' IS DISTINCT FROM r->>'subject_kind'
   OR p->>'subject_id' IS DISTINCT FROM r->>'subject_id' THEN RETURN false; END IF;
  IF op='page_linked' THEN
   RETURN p->>'contact' IS NOT DISTINCT FROM r->>'contact_ref' AND p->>'channel' IS NOT DISTINCT FROM r->>'channel'
    AND (p->>'ack_deadline')::timestamptz IS NOT DISTINCT FROM (r->>'ack_deadline')::timestamptz;
  ELSIF op='page_acknowledged' THEN
   RETURN r->>'acked_at' IS NOT NULL AND r->>'acked_by' IS NOT NULL
    AND p->'_actor'=jsonb_build_object('type','human','ref',r->>'acked_by');
  ELSIF op='page_stale' THEN
   RETURN (p->>'ack_deadline')::timestamptz IS NOT DISTINCT FROM (r->>'ack_deadline')::timestamptz;
  END IF;
 ELSIF tbl='restore_reach_tasks' THEN
  IF p->>'task_id' IS DISTINCT FROM r->>'task_id' OR p->>'notice_id' IS DISTINCT FROM r->>'notice_id'
   OR p->'high_need' IS DISTINCT FROM r->'high_need' THEN RETURN false; END IF;
  IF op='source_born' THEN RETURN p->>'reason' IS NOT DISTINCT FROM r->>'reason'; END IF;
  RETURN p->>'opened_reason' IS NOT DISTINCT FROM r->>'reason' AND p->>'resolved_reason' IS NOT DISTINCT FROM r->>'resolved_reason'
   AND p->>'resolved_by' IS NOT DISTINCT FROM r->>'resolved_by'
   AND r->>'resolved_by' IS NOT NULL AND r->>'resolved_at' IS NOT NULL
   AND p->'_actor'=jsonb_build_object('type','human','ref',r->>'resolved_by');
 END IF;
 RETURN true;
 EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN RETURN false;
END $$;
CREATE FUNCTION spine.pc_origin_record() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE kind text; root uuid; tbl text; source uuid; op text; association jsonb; source_row jsonb;
BEGIN
 CASE
 WHEN NEW.literal IN ('report.stale_escalated','notice.stale_escalated','assign.stale_escalated','verification.negative') THEN
  kind:='escalation_task';tbl:='escalation_tasks';root:=coalesce(NEW.payload->>'task_id',NEW.payload->>'escalation_task_id')::uuid;source:=root;op:='source_born';
 WHEN NEW.literal IN ('restore_reach.opened','restore_reach.resolved') THEN
  kind:='restore_reach_high_need';tbl:='restore_reach_tasks';root:=(NEW.payload->>'task_id')::uuid;source:=root;
  op:=CASE NEW.literal WHEN 'restore_reach.opened' THEN 'source_born' ELSE 'source_transition' END;
 WHEN NEW.literal='quarantine.readmitted' THEN
  kind:='fold_quarantine';tbl:='staging_quarantine';root:=(NEW.payload->>'quarantine_id')::uuid;source:=root;op:='source_transition';
 WHEN NEW.literal IN ('redirect.handoff_progress','redirect.contact_attempted') AND NEW.payload ? 'episode_id' THEN
  kind:='emergency_handoff';tbl:='emergency_handoffs';root:=(NEW.payload->>'episode_id')::uuid;source:=root;op:=NEW.payload->>'operation';
 WHEN NEW.literal IN ('page.sent','page.acknowledged','page.stale_escalated') THEN
  kind:=NEW.payload->>'subject_kind';root:=(NEW.payload->>'subject_id')::uuid;tbl:='pages';source:=(NEW.payload->>'page_id')::uuid;
  op:=CASE NEW.literal WHEN 'page.sent' THEN 'page_linked' WHEN 'page.acknowledged' THEN 'page_acknowledged' ELSE 'page_stale' END;
 ELSE RETURN NEW;
 END CASE;
 IF root IS NULL OR kind IS NULL THEN RETURN NEW; END IF;
 IF tbl='pages' THEN
  SELECT to_jsonb(p) INTO source_row FROM spine.pages p WHERE p.tenant_id=NEW.tenant_id AND p.page_id=source
   AND p.card_id IS NOT DISTINCT FROM NEW.card_id;
 ELSIF tbl='restore_reach_tasks' THEN
  SELECT to_jsonb(r) INTO source_row FROM spine.restore_reach_tasks r JOIN spine.notices n USING(tenant_id,notice_id)
   WHERE r.tenant_id=NEW.tenant_id AND r.task_id=source AND n.card_id=NEW.card_id;
 END IF;
 IF tbl IN ('pages','restore_reach_tasks') AND (source_row IS NULL OR spine.pc_original_meaning(tbl,source_row,op,NEW.payload) IS NOT TRUE)
  THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='original source meaning contradicts actual source'; END IF;
 association:=jsonb_build_object('subject_kind',kind,'subject_id',root,'source_table',tbl,'source_id',source,'operation',op);
 IF NEW.literal='redirect.handoff_progress' THEN association:=association||jsonb_build_object('revision',NEW.payload->'revision','attempt_id',NEW.payload->'attempt_id','permit_id',NEW.payload->'permit_id'); END IF;
 INSERT INTO spine.page_source_fact_origins VALUES(NEW.staging_id,NEW.tenant_id,
  jsonb_build_object('state','staged','staging_id',NEW.staging_id,'literal',NEW.literal,
   'sha256',spine.pc_stage_sha(NEW.tenant_id,NEW.card_id,NEW.literal,NEW.payload),
   'actor',NEW.payload->'_actor','association',association));
 RETURN NEW;
END $$;
CREATE TRIGGER pc_origin_record AFTER INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.pc_origin_record();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER pc_origin_record;

-- Source-time bridge for original0127 parent OR actual child capture. The
-- child's projection can leave the parent's transition_snapshot unchanged.
-- Run immediately AFTER original z_eh_stage_capture, never use a later live
-- snapshot to reconstruct an older operation. Preserve each exact ordered set.
CREATE FUNCTION spine.pc_eh_dependencies() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE snap jsonb:=NEW.transition_snapshot; proof jsonb; vector jsonb:='[]';
 ep uuid; lo bigint; hi bigint; sid uuid; binding jsonb; source uuid; n integer;
BEGIN
 IF snap IS NULL OR (TG_OP='UPDATE' AND snap IS NOT DISTINCT FROM OLD.transition_snapshot) THEN RETURN NEW; END IF;
 lo:=coalesce((snap->'episode_before'->>'revision')::bigint,0);hi:=(snap->'episode_after'->>'revision')::bigint;
 IF hi=lo AND jsonb_array_length(snap->'proofs')=0 THEN RETURN NEW; END IF;
 ep:=(snap->'episode_after'->>'episode_id')::uuid;
 source:=(CASE TG_TABLE_NAME WHEN 'emergency_handoffs' THEN to_jsonb(NEW)->>'episode_id'
  WHEN 'emergency_handoff_attempts' THEN to_jsonb(NEW)->>'attempt_id'
  WHEN 'emergency_handoff_outbox' THEN to_jsonb(NEW)->>'attempt_id' ELSE to_jsonb(NEW)->>'permit_id' END)::uuid;
 FOR proof IN SELECT value FROM jsonb_array_elements(snap->'proofs') LOOP
  SELECT count(*),min(s.staging_id::text)::uuid INTO n,sid FROM spine.event_staging s
   WHERE s.tenant_id=NEW.tenant_id AND s.literal='redirect.handoff_progress' AND s.payload=proof;
  IF n<>1 THEN RAISE EXCEPTION 'emergency dependency lacks exact original proof'; END IF;
  SELECT o.binding INTO binding FROM spine.page_source_fact_origins o WHERE o.tenant_id=NEW.tenant_id AND o.staging_id=sid;
  IF binding IS NULL THEN RAISE EXCEPTION 'emergency source-time commitment unavailable'; END IF;
  vector:=vector||jsonb_build_array(binding);
 END LOOP;
 -- An accepted original attempt additionally emits contact_attempted from its
 -- actual mirror. Bind that fact, not just the projected episode revision.
 IF TG_TABLE_NAME='emergency_handoff_attempts' AND to_jsonb(NEW)->>'status'='observed'
  AND to_jsonb(NEW)->>'outcome'='accepted' AND (TG_OP='INSERT' OR to_jsonb(OLD)->>'status' IS DISTINCT FROM 'observed') THEN
  SELECT count(*),min(s.staging_id::text)::uuid INTO n,sid FROM spine.event_staging s
   WHERE s.tenant_id=NEW.tenant_id AND s.literal='redirect.contact_attempted'
    AND s.payload=spine.eh_contact_payload(NEW);
  IF n<>1 THEN RAISE EXCEPTION 'emergency contact dependency unavailable'; END IF;
  SELECT o.binding INTO binding FROM spine.page_source_fact_origins o WHERE o.staging_id=sid AND o.tenant_id=NEW.tenant_id;
  vector:=vector||jsonb_build_array(binding);
 END IF;
 IF TG_NAME='zzz_pc_eh_require' THEN
  IF NOT EXISTS(SELECT 1 FROM spine.page_source_emergency_dependencies d WHERE d.tenant_id=NEW.tenant_id AND d.episode_id=ep
   AND d.from_revision=lo AND d.to_revision=hi AND d.source_table=TG_TABLE_NAME AND d.source_id=source
   AND d.source_before_sha256 IS NOT DISTINCT FROM snap->>'before_sha256' AND d.source_after_sha256=snap->>'after_sha256'
   AND d.facts=vector AND d.write_xid=pg_current_xact_id()) THEN RAISE EXCEPTION 'emergency dependency bridge omitted or altered'; END IF;
 ELSE
  INSERT INTO spine.page_source_emergency_dependencies VALUES(NEW.tenant_id,ep,lo,hi,TG_TABLE_NAME,source,
    snap->>'before_sha256',snap->>'after_sha256',vector,pg_current_xact_id());
 END IF;
 RETURN NEW;
END $$;
DO $$ DECLARE tbl text; BEGIN
 FOREACH tbl IN ARRAY ARRAY['emergency_handoffs','emergency_handoff_attempts','emergency_handoff_outbox','emergency_handoff_permits'] LOOP
  EXECUTE format('CREATE TRIGGER zzz_pc_eh_record AFTER INSERT OR UPDATE ON spine.%I FOR EACH ROW EXECUTE FUNCTION spine.pc_eh_dependencies()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER zzz_pc_eh_record',tbl);
  EXECUTE format('CREATE CONSTRAINT TRIGGER zzz_pc_eh_require AFTER INSERT OR UPDATE ON spine.%I DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.pc_eh_dependencies()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER zzz_pc_eh_require',tbl);
 END LOOP;
END $$;

-- Every capture payload value duplicated in typed columns is independently
-- reconstructed. NULL page belongs only to root transitions; scope is exact.
CREATE FUNCTION spine.pc_payload_exact(c spine.page_source_captures) RETURNS boolean LANGUAGE sql IMMUTABLE AS $$
 SELECT c.payload = (jsonb_build_object('schema','page-source-observation/v1','subject_kind',c.subject_kind,'subject_id',c.subject_id,
  'revision',c.revision,'source_table',c.source_table,'source_id',c.source_id,'operation',c.operation,'page_id',c.page_id,
  'before_state',c.before_state,'after_state',c.after_state,'authority',c.authority,'dependencies',c.dependencies,
  '_actor',jsonb_build_object('type','system_job','ref','page_source_capture'))
  || CASE WHEN c.card_id IS NULL THEN jsonb_build_object('scope','system') ELSE '{}'::jsonb END)
 AND ((c.source_table='pages' AND c.page_id=c.source_id AND c.operation IN ('page_linked','page_acknowledged','page_stale'))
   OR (c.source_table<>'pages' AND c.page_id IS NULL AND c.source_id=c.subject_id AND c.operation NOT IN ('page_linked','page_acknowledged','page_stale')))
$$;
CREATE FUNCTION spine.pc_quarantine_page(t uuid,root uuid) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 IF EXISTS(SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=t AND q.quarantine_id=root AND q.paged_at IS NOT NULL)
 AND NOT EXISTS(SELECT 1 FROM spine.staging_quarantine q JOIN spine.pages p
  ON p.tenant_id=q.tenant_id AND p.subject_kind='fold_quarantine' AND p.subject_id=q.quarantine_id
  JOIN spine.event_staging s ON s.tenant_id=p.tenant_id AND s.literal='page.sent'
   AND s.payload->>'page_id'=p.page_id::text AND s.payload->>'subject_kind'='fold_quarantine' AND s.payload->>'subject_id'=q.quarantine_id::text
  JOIN spine.page_source_captures c ON c.tenant_id=p.tenant_id AND c.source_table='pages' AND c.source_id=p.page_id AND c.operation='page_linked'
  WHERE q.tenant_id=t AND q.quarantine_id=root AND p.card_id IS NULL AND s.card_id IS NULL AND s.payload->>'scope'='system'
   AND q.paged_at=p.sent_at AND c.card_id IS NULL AND c.write_xid=pg_current_xact_id())
 THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='quarantine mark lacks exact same-transaction page/fact/capture'; END IF;
END $$;
-- Finite actual evidence selectors, evaluated at deferred source commit after
-- the existing performer has staged its own fact. No caller payload is accepted.
CREATE FUNCTION spine.pc_source_fact(t uuid,tbl text,root uuid,cid uuid,r jsonb,op text,old_r jsonb DEFAULT NULL) RETURNS jsonb LANGUAGE plpgsql VOLATILE AS $$
DECLARE facts jsonb; n integer;
BEGIN
 IF tbl='emergency_handoffs' THEN
  SELECT count(*),jsonb_agg(d.facts) INTO n,facts FROM spine.page_source_emergency_dependencies d
   WHERE d.tenant_id=t AND d.episode_id=root AND d.from_revision=coalesce((old_r->>'revision')::bigint,0) AND d.to_revision=(r->>'revision')::bigint;
  IF n=1 THEN RETURN jsonb_build_object('state','staged_set','facts',facts->0,'from_revision',coalesce((old_r->>'revision')::bigint,0),'to_revision',(r->>'revision')::bigint,
   'lineage',(SELECT jsonb_build_object('source_table',d.source_table,'source_id',d.source_id,'source_before_sha256',d.source_before_sha256,'source_after_sha256',d.source_after_sha256) FROM spine.page_source_emergency_dependencies d WHERE d.tenant_id=t AND d.episode_id=root AND d.from_revision=coalesce((old_r->>'revision')::bigint,0) AND d.to_revision=(r->>'revision')::bigint)); END IF;
  RETURN jsonb_build_object('state','unavailable','reason','exact_emergency_source_lineage_unavailable');
 END IF;
 SELECT count(*),jsonb_agg(o.binding) INTO n,facts
 FROM spine.event_staging s JOIN spine.page_source_fact_origins o ON o.staging_id=s.staging_id AND o.tenant_id=s.tenant_id WHERE s.tenant_id=t AND (s.card_id IS NOT DISTINCT FROM cid OR tbl='staging_quarantine') AND (
  (tbl='escalation_tasks' AND op='source_born' AND ((s.literal IN ('report.stale_escalated','notice.stale_escalated','assign.stale_escalated') AND s.payload->>'task_id'=root::text)
    OR (s.literal='verification.negative' AND s.payload->>'escalation_task_id'=root::text)))
  OR (tbl='restore_reach_tasks' AND s.literal=CASE WHEN r->>'resolved_at' IS NULL THEN 'restore_reach.opened' ELSE 'restore_reach.resolved' END AND s.payload->>'task_id'=root::text AND s.payload->>'notice_id'=r->>'notice_id')
  OR (tbl='staging_quarantine' AND r->>'reconciled_at' IS NOT NULL AND s.literal='quarantine.readmitted' AND s.payload->>'quarantine_id'=root::text)
  OR (tbl='emergency_handoffs' AND s.literal='redirect.handoff_progress' AND s.payload->>'episode_id'=root::text AND s.payload->>'revision'=r->>'revision')
  OR (tbl='pages' AND s.literal=CASE op WHEN 'page_linked' THEN 'page.sent' WHEN 'page_acknowledged' THEN 'page.acknowledged' WHEN 'page_stale' THEN 'page.stale_escalated' END AND s.payload->>'page_id'=r->>'page_id' AND s.payload->>'subject_kind'=r->>'subject_kind' AND s.payload->>'subject_id'=root::text))
 AND spine.pc_original_meaning(tbl,r,op,s.payload) IS TRUE;
 IF n=1 THEN RETURN facts->0; END IF;
 IF tbl='staging_quarantine' THEN RETURN jsonb_build_object('state','bounded_source_content','quarantine_ref',root); END IF;
 IF tbl='escalation_tasks' AND op='internal_closed' THEN RETURN jsonb_build_object('state','internal_row','task_ref',root); END IF;
 RETURN jsonb_build_object('state','unavailable','reason',CASE WHEN n=0 THEN 'source_fact_missing' ELSE 'source_fact_ambiguous' END);
END $$;

-- Actual source-derived references; independent reverse obligation compares
-- the full object, not only its source_fact member. No private lifetime grows.
CREATE FUNCTION spine.pc_dependencies(tbl text,r jsonb,cid uuid,root uuid,k text,pid uuid,fact jsonb) RETURNS jsonb LANGUAGE sql IMMUTABLE AS $$
 SELECT (CASE tbl
 WHEN 'escalation_tasks' THEN jsonb_build_object('card_id',cid,'task_content_ref',root)
 WHEN 'staging_quarantine' THEN jsonb_build_object('quarantine_content_ref',root,
  'source_staging_id',CASE WHEN r->'staging_row'->>'staging_id' ~ '^[0-9a-f-]{36}$' THEN r->'staging_row'->>'staging_id' ELSE NULL END)
 WHEN 'restore_reach_tasks' THEN jsonb_build_object('notice_id',r->'notice_id','card_id',cid,'task_content_ref',root)
 WHEN 'emergency_handoffs' THEN jsonb_build_object('card_id',cid,'episode_revision',r->'revision','source_capture_ref',root)
 WHEN 'pages' THEN jsonb_build_object('root_kind',k,'root_id',root,'page_content_ref',pid) END)
 || jsonb_build_object('source_fact',fact)
$$;
-- Full at-act service association, with the existing staged-human override.
-- This is independent of the capture producer's supplied au/deps/payload.
CREATE FUNCTION spine.pc_expected_authority(t uuid,tbl text,r jsonb,op text,fact jsonb) RETURNS jsonb LANGUAGE plpgsql VOLATILE AS $$
DECLARE expected jsonb;
BEGIN
 expected:=spine.pc_authority(t,tbl,r,op);
 IF fact->>'state'='staged' AND expected->>'state'<>'private_command_effect' AND fact->'actor'->>'type'='human' THEN
  expected:=jsonb_build_object('state','inherited_source_lineage','staging_id',fact->'staging_id',
   'actor_type',fact->'actor'->>'type','actor_ref',fact->'actor'->>'ref',
   'authentication','original_HTTP_attribution_not_SQL_authentication');
 END IF;
 RETURN expected;
END $$;
CREATE FUNCTION spine.pc_capture_source() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a jsonb; b jsonb:=to_jsonb(NEW); t uuid:=NEW.tenant_id; k text; root uuid; h spine.page_source_heads;
 op text; n bigint; sid uuid; cid uuid; pid uuid; au jsonb; deps jsonb; proof jsonb; fact jsonb;
BEGIN
 IF TG_OP='UPDATE' THEN a:=to_jsonb(OLD); END IF;
 IF TG_TABLE_NAME='restore_reach_tasks' AND (b->>'high_need')::boolean IS NOT TRUE THEN RETURN NULL; END IF;
 k:=spine.pc_kind(TG_TABLE_NAME,b);root:=spine.pc_id(TG_TABLE_NAME,b);
 PERFORM spine.pc_admit_subject(t,k,root,true);
 SELECT * INTO h FROM spine.page_source_heads WHERE tenant_id=t AND subject_kind=k AND subject_id=root FOR UPDATE;
 op:=spine.pc_operation(TG_TABLE_NAME,a,b,h.subject_id IS NOT NULL);
 IF op IS NULL THEN RETURN NULL; END IF;
 n:=coalesce(h.revision,0)+1;
 sid:=spine.pc_capture_uuid(t,k,root,n);
 -- BEFORE both head/revision writes and the earlier capture UUID UNIQUE entry.
 PERFORM spine.pc_try_staging_ids(ARRAY[sid]);
 IF h.subject_id IS NULL THEN
  INSERT INTO spine.page_source_heads VALUES(t,k,root,1,CASE WHEN TG_OP='INSERT' AND TG_TABLE_NAME<>'pages' THEN 'guarded_birth' ELSE 'legacy_unqualified' END,clock_timestamp()); n:=1;
 ELSE n:=h.revision+1; UPDATE spine.page_source_heads SET revision=n WHERE tenant_id=t AND subject_kind=k AND subject_id=root;
 END IF;
 cid:=CASE WHEN TG_TABLE_NAME='staging_quarantine' THEN NULL ELSE (b->>'card_id')::uuid END;
 IF TG_TABLE_NAME='restore_reach_tasks' THEN SELECT card_id INTO cid FROM spine.notices WHERE tenant_id=t AND notice_id=(b->>'notice_id')::uuid; END IF;
 IF TG_TABLE_NAME='pages' THEN pid:=NEW.page_id; END IF;
 au:=spine.pc_authority(t,TG_TABLE_NAME,b,op);
 deps:=CASE TG_TABLE_NAME
 WHEN 'escalation_tasks' THEN jsonb_build_object('card_id',cid,'task_content_ref',root)
 WHEN 'staging_quarantine' THEN jsonb_build_object('quarantine_content_ref',root,
  'source_staging_id',CASE WHEN b->'staging_row'->>'staging_id' ~ '^[0-9a-f-]{36}$' THEN b->'staging_row'->>'staging_id' ELSE NULL END)
 WHEN 'restore_reach_tasks' THEN jsonb_build_object('notice_id',b->'notice_id','card_id',cid,'task_content_ref',root)
 WHEN 'emergency_handoffs' THEN jsonb_build_object('card_id',cid,'episode_revision',b->'revision','source_capture_ref',root)
 WHEN 'pages' THEN jsonb_build_object('root_kind',k,'root_id',root,'page_content_ref',pid) END;
 fact:=spine.pc_source_fact(t,TG_TABLE_NAME,root,cid,b,op,a);
 IF fact->>'state'='staged' AND au->>'state'<>'private_command_effect' AND fact->'actor'->>'type'='human' THEN
  au:=jsonb_build_object('state','inherited_source_lineage','staging_id',fact->'staging_id',
   'actor_type',fact->'actor'->>'type','actor_ref',fact->'actor'->>'ref',
   'authentication','original_HTTP_attribution_not_SQL_authentication');
 END IF;
 deps:=deps||jsonb_build_object('source_fact',fact);
 proof:=jsonb_build_object('schema','page-source-observation/v1','subject_kind',k,'subject_id',root,'revision',n,
  'source_table',TG_TABLE_NAME,'source_id',CASE WHEN TG_TABLE_NAME='pages' THEN pid ELSE root END,'operation',op,'page_id',pid,
  'before_state',spine.pc_state(TG_TABLE_NAME,a),'after_state',spine.pc_state(TG_TABLE_NAME,b),
  'authority',au,'dependencies',deps,'_actor',jsonb_build_object('type','system_job','ref','page_source_capture'));
 IF cid IS NULL THEN proof:=proof||jsonb_build_object('scope','system'); END IF;
 INSERT INTO spine.page_source_captures VALUES(t,k,root,n,TG_TABLE_NAME,CASE WHEN TG_TABLE_NAME='pages' THEN pid ELSE root END,op,cid,pid,
  spine.pc_state(TG_TABLE_NAME,a),spine.pc_state(TG_TABLE_NAME,b),au,deps,sid,pg_current_xact_id(),proof);
 INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload) VALUES(sid,t,cid,'page_source.captured',proof);
 RETURN NULL;
END $$;

-- Independent source obligation: OLD/NEW derives facts even if BOTH capture
-- and head writes are omitted by a broken maker. Never asks a caller manifest.
CREATE FUNCTION spine.pc_require_source() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE a jsonb; b jsonb:=to_jsonb(NEW);k text;root uuid;n integer;
BEGIN
 IF TG_OP='UPDATE' THEN a:=to_jsonb(OLD); END IF;
 IF TG_TABLE_NAME='restore_reach_tasks' AND (b->>'high_need')::boolean IS NOT TRUE THEN RETURN NULL; END IF;
 IF TG_TABLE_NAME='staging_quarantine' AND (a->>'paged_at') IS DISTINCT FROM (b->>'paged_at') THEN PERFORM spine.pc_quarantine_page(NEW.tenant_id,NEW.quarantine_id); END IF;
 IF spine.pc_state(TG_TABLE_NAME,a) IS NOT DISTINCT FROM spine.pc_state(TG_TABLE_NAME,b) THEN RETURN NULL; END IF;
 k:=spine.pc_kind(TG_TABLE_NAME,b);root:=spine.pc_id(TG_TABLE_NAME,b);
 SELECT count(*) INTO n FROM spine.page_source_captures c JOIN spine.event_staging s ON s.staging_id=c.staging_id
  JOIN spine.page_source_heads h ON (h.tenant_id,h.subject_kind,h.subject_id)=(c.tenant_id,c.subject_kind,c.subject_id)
  WHERE c.tenant_id=NEW.tenant_id AND c.subject_kind=k AND c.subject_id=root AND c.source_table=TG_TABLE_NAME
   AND c.operation=spine.pc_operation(TG_TABLE_NAME,a,b,NOT(c.revision=1 AND h.admission='legacy_unqualified'))
   AND c.source_id=CASE WHEN TG_TABLE_NAME='pages' THEN (b->>'page_id')::uuid ELSE root END
   AND c.card_id IS NOT DISTINCT FROM (CASE WHEN TG_TABLE_NAME='staging_quarantine' THEN NULL WHEN TG_TABLE_NAME='restore_reach_tasks' THEN (SELECT nn.card_id FROM spine.notices nn WHERE nn.tenant_id=NEW.tenant_id AND nn.notice_id=(b->>'notice_id')::uuid) ELSE (b->>'card_id')::uuid END)
   AND c.before_state IS NOT DISTINCT FROM spine.pc_state(TG_TABLE_NAME,a) AND c.after_state=spine.pc_state(TG_TABLE_NAME,b)
   AND c.write_xid=pg_current_xact_id() AND c.revision<=h.revision AND s.tenant_id=c.tenant_id AND s.card_id IS NOT DISTINCT FROM c.card_id
   AND s.literal='page_source.captured' AND s.payload=c.payload AND spine.pc_payload_exact(c)
   AND c.dependencies=spine.pc_dependencies(TG_TABLE_NAME,b,c.card_id,root,k,
    CASE WHEN TG_TABLE_NAME='pages' THEN (b->>'page_id')::uuid ELSE NULL END,
    spine.pc_source_fact(NEW.tenant_id,TG_TABLE_NAME,root,c.card_id,b,c.operation,a))
   AND c.authority=spine.pc_expected_authority(NEW.tenant_id,TG_TABLE_NAME,b,c.operation,
    spine.pc_source_fact(NEW.tenant_id,TG_TABLE_NAME,root,c.card_id,b,c.operation,a));
 IF n<>1 THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='source transition missing exact capture/index/staging'; END IF;
 RETURN NULL;
END $$;

CREATE FUNCTION spine.pc_index_complete() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE h spine.page_source_heads; n bigint; lo bigint; hi bigint;
BEGIN
 SELECT * INTO h FROM spine.page_source_heads WHERE tenant_id=NEW.tenant_id AND subject_kind=NEW.subject_kind AND subject_id=NEW.subject_id;
 SELECT count(*),min(revision),max(revision) INTO n,lo,hi FROM spine.page_source_captures
 WHERE tenant_id=NEW.tenant_id AND subject_kind=NEW.subject_kind AND subject_id=NEW.subject_id;
 IF EXISTS(SELECT 1 FROM spine.page_source_captures c JOIN spine.page_source_captures previous
  ON previous.tenant_id=c.tenant_id AND previous.subject_kind=c.subject_kind AND previous.subject_id=c.subject_id
   AND previous.source_table=c.source_table AND previous.source_id=c.source_id
   AND previous.revision=(SELECT max(p.revision) FROM spine.page_source_captures p WHERE p.tenant_id=c.tenant_id
    AND p.subject_kind=c.subject_kind AND p.subject_id=c.subject_id AND p.source_table=c.source_table AND p.source_id=c.source_id AND p.revision<c.revision)
  WHERE c.tenant_id=NEW.tenant_id AND c.subject_kind=NEW.subject_kind AND c.subject_id=NEW.subject_id
   AND c.before_state IS DISTINCT FROM previous.after_state) THEN RAISE EXCEPTION 'capture historical continuity mismatch'; END IF;
 IF h.subject_id IS NULL OR n<>h.revision OR lo<>1 OR hi<>h.revision THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='capture/index missing, extra or reordered revision'; END IF;
 RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER pc_index_complete AFTER INSERT OR UPDATE ON spine.page_source_heads DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.pc_index_complete();
ALTER TABLE spine.page_source_heads ENABLE ALWAYS TRIGGER pc_index_complete;
CREATE CONSTRAINT TRIGGER pc_index_complete AFTER INSERT ON spine.page_source_captures DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.pc_index_complete();
ALTER TABLE spine.page_source_captures ENABLE ALWAYS TRIGGER pc_index_complete;

CREATE FUNCTION spine.pc_stage_fact() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE c spine.page_source_captures;
BEGIN
 IF TG_OP='DELETE' THEN
  IF OLD.literal='page_source.captured' THEN RAISE EXCEPTION 'capture staging is immutable'; END IF; RETURN OLD;
 END IF;
 IF TG_OP='UPDATE' AND OLD.literal='page_source.captured' AND (to_jsonb(NEW)-'folded') IS DISTINCT FROM (to_jsonb(OLD)-'folded') THEN RAISE EXCEPTION 'capture staging is immutable'; END IF;
 IF NEW.literal<>'page_source.captured' THEN RETURN NEW; END IF;
 SELECT * INTO c FROM spine.page_source_captures WHERE staging_id=NEW.staging_id;
 IF c.staging_id IS NULL OR c.tenant_id<>NEW.tenant_id OR c.card_id IS DISTINCT FROM NEW.card_id OR c.payload<>NEW.payload THEN RAISE EXCEPTION 'source-less/extra/mutated capture fact'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER pc_stage_fact BEFORE INSERT OR UPDATE OR DELETE ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.pc_stage_fact();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER pc_stage_fact;
CREATE UNIQUE INDEX pc_stage_revision ON spine.event_staging(tenant_id,(payload->>'subject_kind'),(payload->>'subject_id'),(payload->>'revision')) WHERE literal='page_source.captured';
CREATE FUNCTION spine.pc_event_fact() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.literal='page_source.captured' AND NOT EXISTS(SELECT 1 FROM spine.page_source_captures c
  WHERE c.tenant_id=NEW.tenant_id AND c.card_id IS NOT DISTINCT FROM NEW.card_id AND c.payload-'_actor'=NEW.payload
   AND NEW.actor_type='system_job' AND NEW.actor_ref='page_source_capture') THEN RAISE EXCEPTION 'sealed source observation has no exact source capture'; END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER pc_event_fact BEFORE INSERT ON spine.events FOR EACH ROW EXECUTE FUNCTION spine.pc_event_fact();
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER pc_event_fact;
CREATE UNIQUE INDEX pc_event_revision ON spine.events(tenant_id,(payload->>'subject_kind'),(payload->>'subject_id'),(payload->>'revision')) WHERE literal='page_source.captured';

-- Exact previous0127 card_scope, plus ONLY the one new typed literal arm.
ALTER TABLE spine.events DROP CONSTRAINT card_scope;
ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (
 (card_id IS NOT NULL AND split_part(literal,'.',1) NOT IN ('degrade','restore','anchor'))
 OR (card_id IS NULL AND payload ? 'scope' AND (split_part(literal,'.',1) IN ('degrade','restore','anchor')
  OR literal IN ('access.member_view','access.door_answered','access.holder_registered','appeal.opened','appeal.routed','appeal.answered','page.sent','page.acknowledged','page.stale_escalated')))
 OR (card_id IS NULL AND payload ? 'scope' AND literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'))
 OR (card_id IS NULL AND payload->>'scope'='system' AND literal='page_source.captured'
  AND payload->>'subject_kind' IN ('fold_quarantine','escalation_task'))
);

-- Finite installation, no namespace wildcard, no generic caller registration.
DO $$ DECLARE tbl text; BEGIN
 FOREACH tbl IN ARRAY ARRAY['escalation_tasks','staging_quarantine','restore_reach_tasks','emergency_handoffs','pages'] LOOP
  EXECUTE format('CREATE TRIGGER pc_source_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.%I FOR EACH ROW EXECUTE FUNCTION spine.pc_source_guard()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER pc_source_guard',tbl);
  EXECUTE format('CREATE TRIGGER pc_source_no_truncate BEFORE TRUNCATE ON spine.%I FOR EACH STATEMENT EXECUTE FUNCTION spine.pc_refuse()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER pc_source_no_truncate',tbl);
  EXECUTE format('CREATE CONSTRAINT TRIGGER y_pc_capture AFTER INSERT OR UPDATE ON spine.%I DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.pc_capture_source()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER y_pc_capture',tbl);
  EXECUTE format('CREATE CONSTRAINT TRIGGER z_pc_require AFTER INSERT OR UPDATE ON spine.%I DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.pc_require_source()',tbl);
  EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER z_pc_require',tbl);
 END LOOP;
END $$;
COMMIT;
