*Additional evidence-copy disclosure: 1 decimal INT32_MAX code constant(s) are redacted by the unchanged fictional-register shape guard. The marker names the integer bound exactly; original source remains frozen in scratch at raw SHA256 8f1e8d055aa3c3329d308f9141da73b801b9c493d19ed3c7eb8effc93ae2df1e. No code behavior is changed here. This disclosure qualifies any following copy notice that says nothing else differs.*

-- Specific handoff validation helpers. None writes state or grants authority.
CREATE FUNCTION spine.eh_refuse(n text) RETURNS void LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT=n, MESSAGE=n; END $$;
CREATE FUNCTION spine.eh_time(t timestamptz) RETURNS text LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT to_char(t AT TIME ZONE 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"')
$$;
CREATE FUNCTION spine.eh_context(t uuid) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant() THEN PERFORM spine.eh_refuse('eh_tenant_context'); END IF;
 IF current_setting('transaction_isolation') <> 'read committed' THEN PERFORM spine.eh_refuse('eh_connection'); END IF;
END $$;
CREATE FUNCTION spine.eh_lock_authority(t uuid, writer boolean DEFAULT false) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 PERFORM spine.eh_context(t);
 LOCK TABLE spine.emergency_handoff_settings IN SHARE MODE;
 LOCK TABLE spine.send_policy IN SHARE MODE;
 LOCK TABLE spine.tenant_send_freeze IN SHARE MODE;
 LOCK TABLE spine.releases IN SHARE MODE;
 LOCK TABLE spine.graph_releases IN SHARE MODE;
 LOCK TABLE spine.operators IN SHARE MODE;
 LOCK TABLE spine.tenants IN SHARE MODE;
 IF writer THEN
  LOCK TABLE spine.emergency_handoff_heads IN ROW EXCLUSIVE MODE;
  LOCK TABLE spine.emergency_handoff_revocations IN ROW EXCLUSIVE MODE;
 ELSE
  LOCK TABLE spine.emergency_handoff_heads IN SHARE MODE;
  LOCK TABLE spine.emergency_handoff_revocations IN SHARE MODE;
 END IF;
END $$;
CREATE FUNCTION spine.eh_chain_row(e spine.events) RETURNS boolean LANGUAGE plpgsql STABLE AS $$
DECLARE canonical_row bytea; prior bytea;
BEGIN
 IF e.seq IS NULL OR e.seq<1 THEN RETURN false; END IF;
 canonical_row:=convert_to(spine.eh_canonical(jsonb_build_object('tenant_id',e.tenant_id,'seq',e.seq,
  'card_id',e.card_id,'literal',e.literal,'actor',jsonb_build_object('type',e.actor_type,'ref',e.actor_ref),'payload',e.payload)),'UTF8');
 prior:=CASE WHEN e.seq=1 THEN ''::bytea ELSE
  (SELECT x.row_hash FROM spine.events x WHERE x.tenant_id=e.tenant_id AND x.seq=e.seq-1) END;
 RETURN coalesce(e.canonical_bytes=canonical_row AND coalesce(e.prev_hash,''::bytea)=prior
   AND e.row_hash=public.digest(prior||canonical_row,'sha256'),false);
END $$;
CREATE FUNCTION spine.eh_artifact_proof(a spine.emergency_handoff_artifacts) RETURNS text LANGUAGE plpgsql STABLE AS $$
DECLARE s spine.event_staging; e spine.events; n integer;
BEGIN
 IF a.artifact_id IS NULL OR a.ratification_proof->'_actor' IS DISTINCT FROM
  jsonb_build_object('type','human','ref',a.ratified_by) THEN RETURN 'refused'; END IF;
 n:=(SELECT count(*) FROM spine.event_staging x WHERE x.tenant_id=a.tenant_id
  AND x.literal='emergency_handoff.artifact_ratified' AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF n<>1 THEN RETURN 'refused'; END IF;
 s:=(SELECT x FROM spine.event_staging x WHERE x.tenant_id=a.tenant_id
  AND x.literal='emergency_handoff.artifact_ratified' AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF s.card_id IS NOT NULL OR s.payload IS DISTINCT FROM a.ratification_proof OR EXISTS(
  SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=a.tenant_id AND
  (q.staging_row->>'staging_id'=s.staging_id::text OR
   (q.staging_row->>'literal'=s.literal AND q.staging_row->'payload'->>'artifact_id'=a.artifact_id::text))) THEN RETURN 'refused'; END IF;
 n:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=a.tenant_id AND x.literal=s.literal
  AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF n=0 AND NOT s.folded THEN RETURN 'pending'; END IF;
 IF n<>1 OR NOT s.folded THEN RETURN 'refused'; END IF;
 e:=(SELECT x FROM spine.events x WHERE x.tenant_id=a.tenant_id AND x.literal=s.literal
  AND x.payload->>'artifact_id'=a.artifact_id::text);
 IF e.card_id IS NOT NULL OR e.payload IS DISTINCT FROM (a.ratification_proof-'_actor')
  OR e.actor_type<>'human' OR e.actor_ref IS DISTINCT FROM a.ratified_by
  OR s.created_at>e.recorded_at OR NOT spine.eh_chain_row(e) THEN RETURN 'refused'; END IF;
 RETURN 'sealed';
END $$;
CREATE FUNCTION spine.eh_predecessor(t uuid,c uuid) RETURNS jsonb LANGUAGE plpgsql STABLE AS $$
DECLARE s spine.event_staging; e spine.events; d spine.events; count_stage integer; count_event integer;
 report_id text; result jsonb;
BEGIN
 PERFORM spine.eh_context(t);
 result:=jsonb_build_object('status','no_compatible_predecessor','origin_at',NULL,
  'staging_id_transport',NULL,'staging_seq',NULL,'predecessor',NULL,'report_id',NULL);
 count_stage:=(SELECT count(*) FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web');
 IF count_stage=0 THEN RETURN result; END IF;
 IF count_stage<>1 THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 s:=(SELECT x FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.contact_attempted' AND x.payload->>'surface'='member_web');
 report_id:=s.payload->>'report_ref';
 IF report_id IS NULL OR report_id!~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
  OR s.payload IS DISTINCT FROM jsonb_build_object('surface','member_web','report_ref',report_id,
   '_actor',jsonb_build_object('type','system_job','ref','member_web_surface'))
  OR NOT EXISTS(SELECT 1 FROM spine.reports r WHERE r.tenant_id=t AND r.card_id=c
   AND r.report_id::text=report_id AND r.source_channel='member_web') THEN
  RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 IF EXISTS(SELECT 1 FROM spine.staging_quarantine q WHERE q.tenant_id=t AND
  (q.staging_row->>'staging_id'=s.staging_id::text OR
   (q.staging_row->>'literal'=s.literal AND q.staging_row->'payload'->>'report_ref'=report_id))) THEN
  RETURN result||jsonb_build_object('status','quarantined_predecessor'); END IF;
 IF NOT EXISTS(SELECT 1 FROM spine.event_staging x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.staging_seq<s.staging_seq
  AND x.payload=jsonb_build_object('surface','member_web','report_ref',report_id,
   '_actor',jsonb_build_object('type','system_job','ref','member_web_surface'))) THEN RETURN result; END IF;
 result:=result||jsonb_build_object('status','awaiting_fold','origin_at',spine.eh_time(s.created_at),
  'staging_id_transport',s.staging_id,'staging_seq',s.staging_seq,'report_id',report_id);
 count_event:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal=s.literal AND x.payload->>'surface'='member_web');
 IF count_event=0 AND NOT s.folded THEN RETURN result; END IF;
 IF count_event<>1 OR NOT s.folded THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 e:=(SELECT x FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal=s.literal AND x.payload->>'surface'='member_web');
 IF e.payload IS DISTINCT FROM (s.payload-'_actor') OR e.actor_type<>'system_job'
  OR e.actor_ref<>'member_web_surface' OR s.created_at>e.recorded_at OR NOT spine.eh_chain_row(e)
 THEN RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 count_event:=(SELECT count(*) FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.seq<e.seq
  AND x.payload=jsonb_build_object('surface','member_web','report_ref',report_id)
  AND x.actor_type='system_job' AND x.actor_ref='member_web_surface');
 IF count_event<>1 THEN RETURN result||jsonb_build_object('status','ambiguous_predecessor'); END IF;
 d:=(SELECT x FROM spine.events x WHERE x.tenant_id=t AND x.card_id=c
  AND x.literal='redirect.deflection_sealed' AND x.seq<e.seq
  AND x.payload=jsonb_build_object('surface','member_web','report_ref',report_id)
  AND x.actor_type='system_job' AND x.actor_ref='member_web_surface');
 IF NOT spine.eh_chain_row(d) THEN RETURN result||jsonb_build_object('status','source_incompatible'); END IF;
 RETURN result||jsonb_build_object('status','eligible','predecessor',jsonb_build_object(
  'tenant_id',t,'seq',e.seq,'row_hash_sha256_hex',encode(e.row_hash,'hex')));
END $$;
CREATE FUNCTION spine.eh_current_epoch(t uuid,ep uuid,recoverable boolean DEFAULT false) RETURNS jsonb LANGUAGE plpgsql AS $$
DECLARE e spine.emergency_handoffs; a spine.emergency_handoff_artifacts; src jsonb;
 gf spine.send_policy; cap spine.send_policy; tf spine.tenant_send_freeze; graph_ref text; moment timestamptz;
BEGIN
 PERFORM spine.eh_lock_authority(t);
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=t AND x.episode_id=ep);
 IF e.episode_id IS NULL THEN PERFORM spine.eh_refuse('eh_entry_authority'); END IF;
 PERFORM 1 FROM spine.cards WHERE tenant_id=t AND card_id=e.card_id FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoff_heads WHERE tenant_id=t FOR UPDATE;
 PERFORM 1 FROM spine.emergency_handoffs WHERE tenant_id=t AND episode_id=ep FOR UPDATE;
 e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=t AND x.episode_id=ep);
 a:=(SELECT x FROM spine.emergency_handoff_artifacts x WHERE x.tenant_id=t AND x.artifact_id=e.artifact_id);
 moment:=clock_timestamp();
 src:=spine.eh_predecessor(t,e.card_id);
 graph_ref:=(SELECT r.release_id FROM spine.graph_releases g JOIN spine.releases r ON r.release_id=g.release_id
  WHERE g.tenant_id=t AND r.kind='graph' ORDER BY r.ratified_at DESC,r.release_id DESC LIMIT 1);
 gf:=(SELECT x FROM spine.send_policy x WHERE x.policy_key='global_send_freeze');
 cap:=(SELECT x FROM spine.send_policy x WHERE x.policy_key='blast_radius_cap');
 tf:=(SELECT x FROM spine.tenant_send_freeze x WHERE x.tenant_id=t);
 IF NOT coalesce(jsonb_typeof(gf.value->'frozen')='boolean' AND gf.value->'frozen'='false'::jsonb
  AND jsonb_typeof(cap.value->'cap')='number' AND cap.value->>'cap'~'^[1-9][0-9]*$'
  AND (cap.value->>'cap')::numeric<=[INT32_MAX decimal code constant redacted by shape guard] AND NOT coalesce(tf.frozen,false),false)
  OR a.artifact_id IS NULL OR a.mode<>'fake_auto' OR a.valid_from>moment OR a.expires_at<=moment
  OR NOT (e.phase='queued' AND e.manual_reason IS NULL OR recoverable AND e.phase='manual_required'
     AND e.manual_reason IN ('adapter_missing','backend_unavailable')) OR e.recovery_pending
  OR e.last_observed_at>moment OR (NOT recoverable AND (e.next_due_at IS NULL OR e.next_due_at>moment))
  OR NOT EXISTS(SELECT 1 FROM spine.tenants WHERE tenant_id=t AND synthetic)
  OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=t AND card_id=e.card_id AND overlay='contact_attempted')
  OR NOT EXISTS(SELECT 1 FROM spine.emergency_handoff_heads WHERE tenant_id=t AND artifact_id=a.artifact_id)
  OR EXISTS(SELECT 1 FROM spine.emergency_handoff_revocations WHERE tenant_id=t AND artifact_id=a.artifact_id)
  OR NOT EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=t AND operator_id=a.owner_operator_id AND active)
  OR NOT EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=t AND operator_id=e.owner_operator_id AND active)
  OR NOT EXISTS(SELECT 1 FROM spine.operators WHERE tenant_id=t AND operator_id=a.ratifier_operator_id AND active AND handle=a.ratified_by)
  OR graph_ref IS DISTINCT FROM a.graph_release_ref OR spine.eh_artifact_proof(a)<>'sealed'
  OR src->>'status' IS DISTINCT FROM 'eligible' OR src->'predecessor' IS DISTINCT FROM e.predecessor
  OR e.artifact_sha256 IS DISTINCT FROM a.artifact_sha256
 THEN PERFORM spine.eh_refuse('eh_entry_authority'); END IF;
 RETURN jsonb_build_object('artifact_id',a.artifact_id,'artifact_sha256',a.artifact_sha256,
  'artifact_revision',a.revision,'graph_release_ref',graph_ref,'owner_operator_id',e.owner_operator_id,
  'global_freeze_version',gf.version,'tenant_freeze_version',coalesce(tf.version,0),
  'cap_version',cap.version,'cap_value',(cap.value->>'cap')::integer,'settings_version',1,
  'settings_sha256',(SELECT spine.eh_sha(settings) FROM spine.emergency_handoff_settings WHERE version=1));
END $$;
