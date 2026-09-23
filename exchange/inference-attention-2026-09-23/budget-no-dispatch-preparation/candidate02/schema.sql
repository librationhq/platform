-- Unselected budget no-dispatch extension after source08 + Q5 candidate03.
-- No policy, price, reservation, model call, run/attempt, health or delivery grant.
BEGIN;
ALTER TABLE spine.inference_pass_queue_basis ADD COLUMN budget_disposition jsonb;

-- Exact selected EffectiveSpend CTE/aggregate semantics. Only the scope parameter
-- binding is SQL-owned UTC time; metadata uses the same statement snapshot.
CREATE FUNCTION spine.fictional_budget_snapshot(t uuid,observed_at timestamptz) RETURNS jsonb
LANGUAGE sql VOLATILE SECURITY DEFINER SET search_path=pg_catalog,spine AS $budget$

WITH scope AS (SELECT t AS tenant_id,
  date_trunc('month',observed_at AT TIME ZONE 'UTC') AT TIME ZONE 'UTC' AS starts,
  (date_trunc('month',observed_at AT TIME ZONE 'UTC')+interval '1 month') AT TIME ZONE 'UTC' AS ends),
policy AS MATERIALIZED (
  SELECT (value->>'usd_month')::numeric AS cap,
         (value->>'usd_per_mtok_in')::numeric AS rate_in,
         (value->>'usd_per_mtok_out')::numeric AS rate_out
  FROM (VALUES(true)) singleton(present)
  LEFT JOIN spine.send_policy ON policy_key='ai_spend_ceiling'
),
meters AS MATERIALIZED (
  SELECT m.tenant_id,m.attempt_id,m.settlement_id,m.run_id,m.logical_run_at,m.metering,
         m.observer_version,m.observer_snapshot,a.provider,
         convert_from(c.manifest_bytes,'UTF8')::jsonb->'body'->>'requested_model_id' AS model_id,
         (a.attempt_id IS NULL OR c.configuration_id IS NULL) AS binding_missing
  FROM scope q JOIN spine.inference_terminal_meters m ON m.tenant_id=q.tenant_id
  LEFT JOIN spine.inference_attempts a ON a.tenant_id=m.tenant_id AND a.attempt_id=m.attempt_id
  LEFT JOIN spine.inference_configurations c ON c.scope_id=a.scope_id AND c.configuration_id=a.configuration_id
  WHERE m.logical_run_at>=q.starts AND m.logical_run_at<q.ends
),
fields AS (
  SELECT m.*,k.field_name,m.metering->>(k.field_name||'_source') AS base_source,
         (m.metering->>k.field_name)::numeric AS base_count,
         actual.distinct_count,actual.only_count,actual.flagged,actual.remote_evidence
  FROM meters m CROSS JOIN (VALUES('tokens_in'),('tokens_out')) k(field_name)
  CROSS JOIN LATERAL (
    SELECT count(DISTINCT sample.tokens) AS distinct_count,min(sample.tokens) AS only_count,
           coalesce(sum(sample.flagged),0) AS flagged,coalesce(bool_or(sample.remote_evidence),false) AS remote_evidence
    FROM (
      SELECT CASE WHEN m.metering->>(k.field_name||'_source')='reported'
                  AND NOT EXISTS (
                    SELECT 1 FROM spine.inference_attempt_observations ordered_observation
                    WHERE ordered_observation.tenant_id=m.tenant_id AND ordered_observation.attempt_id=m.attempt_id
                      AND ordered_observation.observation_version=2 AND m.observer_version=2
                      AND ordered_observation.facts->k.field_name<>'null'::jsonb
                      AND (ordered_observation.observer_cursor->>(k.field_name||'_frame'))::numeric
                          >(m.observer_snapshot->'cursor'->>(k.field_name||'_frame'))::numeric
                  ) THEN (m.metering->>k.field_name)::numeric END AS tokens,
             0 AS flagged,false AS remote_evidence
      UNION ALL
      SELECT (o.facts->>k.field_name)::numeric,
             CASE WHEN o.facts->'invalid_usage_fields' ? k.field_name
                         OR o.facts->'overflow_usage_fields' ? k.field_name THEN 1 ELSE 0 END,
             ((o.facts->>'frame_count')::numeric>0 OR o.facts->'terminal_seen'='true'::jsonb
                OR o.facts->'http_status'<>'null'::jsonb OR o.facts->'refusal_signals'<>'[]'::jsonb
                OR o.facts->'tokens_in'<>'null'::jsonb OR o.facts->'tokens_out'<>'null'::jsonb
                OR (o.facts->>'answer_chars')::numeric>0 OR (o.facts->>'identity_count')::numeric>0
                OR (o.facts->>'invalid_identity_count')::numeric>0 OR (o.facts->>'empty_identity_count')::numeric>0
                OR o.facts->'identity_overflow'='true'::jsonb
                OR o.facts->'invalid_usage_fields'<>'[]'::jsonb OR o.facts->'overflow_usage_fields'<>'[]'::jsonb)
      FROM spine.inference_attempt_observations o
      WHERE o.tenant_id=m.tenant_id AND o.attempt_id=m.attempt_id
    ) sample
  ) actual
),
effective AS (
  SELECT f.*,
    CASE WHEN binding_missing OR model_id IS NULL THEN 'unresolved'
         WHEN base_source='not_called' AND remote_evidence THEN 'contradictory_no_transport'
         WHEN distinct_count>1 THEN 'ordering_unavailable'
         WHEN base_source='not_called' THEN 'not_called'
         WHEN distinct_count=1 THEN 'reported' ELSE base_source END AS effective_source,
    CASE WHEN binding_missing OR model_id IS NULL
                OR (base_source='not_called' AND remote_evidence) OR distinct_count>1 THEN NULL
         WHEN base_source='not_called' THEN NULL
         WHEN distinct_count=1 THEN only_count ELSE base_count END AS effective_count
  FROM fields f
),
terminal_totals AS (
  SELECT e.attempt_id,
    bool_or(e.effective_source='unresolved') AS unresolved,
    bool_or(e.effective_source IN ('contradictory_no_transport','ordering_unavailable')) AS conflicting,
    bool_or(e.effective_source='estimated') AS estimated,
    sum(e.flagged) AS flagged,
    bool_or(e.effective_count>0 AND (CASE WHEN e.field_name='tokens_in'
         THEN coalesce(price.usd_per_mtok_in,policy.rate_in)
         ELSE coalesce(price.usd_per_mtok_out,policy.rate_out) END)::text IN ('NaN','Infinity','-Infinity')) AS pricing_unavailable,
    coalesce(sum(CASE WHEN e.effective_source='not_called' OR e.effective_count=0 THEN 0::numeric
                     WHEN (CASE WHEN e.field_name='tokens_in' THEN coalesce(price.usd_per_mtok_in,policy.rate_in)
                       ELSE coalesce(price.usd_per_mtok_out,policy.rate_out) END)::text IN ('NaN','Infinity','-Infinity') THEN NULL
                     ELSE e.effective_count*0.000001::numeric * CASE WHEN e.field_name='tokens_in'
                       THEN coalesce(price.usd_per_mtok_in,policy.rate_in)
                       ELSE coalesce(price.usd_per_mtok_out,policy.rate_out) END END),0) AS known_usd
  FROM effective e CROSS JOIN policy
  LEFT JOIN LATERAL (
    SELECT usd_per_mtok_in,usd_per_mtok_out FROM spine.ai_model_prices
    WHERE authority='FOUNDER_RATIFIED' AND e.provider IS NOT NULL
      AND provider=e.provider AND model_id=e.model_id
    ORDER BY ratified_at DESC,price_id DESC LIMIT 1
  ) price ON true
  GROUP BY e.attempt_id
),
legacy AS (
  SELECT a.run_id,a.created_at,
    ((coalesce(a.tokens_in,0)<>0 AND coalesce(price.usd_per_mtok_in,policy.rate_in)::text IN ('NaN','Infinity','-Infinity'))
      OR (coalesce(a.tokens_out,0)<>0 AND coalesce(price.usd_per_mtok_out,policy.rate_out)::text IN ('NaN','Infinity','-Infinity')))
      AS pricing_unavailable,
    CASE WHEN (coalesce(a.tokens_in,0)<>0 AND coalesce(price.usd_per_mtok_in,policy.rate_in)::text IN ('NaN','Infinity','-Infinity'))
           OR (coalesce(a.tokens_out,0)<>0 AND coalesce(price.usd_per_mtok_out,policy.rate_out)::text IN ('NaN','Infinity','-Infinity')) THEN NULL
      ELSE (CASE WHEN coalesce(a.tokens_in,0)=0 THEN 0::numeric ELSE a.tokens_in*0.000001::numeric*coalesce(price.usd_per_mtok_in,policy.rate_in) END)
         +(CASE WHEN coalesce(a.tokens_out,0)=0 THEN 0::numeric ELSE a.tokens_out*0.000001::numeric*coalesce(price.usd_per_mtok_out,policy.rate_out) END)
      END AS usd
  FROM scope q JOIN spine.ai_runs a ON a.tenant_id=q.tenant_id CROSS JOIN policy
  LEFT JOIN LATERAL (
    SELECT usd_per_mtok_in,usd_per_mtok_out FROM spine.ai_model_prices
    WHERE authority='FOUNDER_RATIFIED' AND a.provider IS NOT NULL
      AND provider=a.provider AND model_id=a.model_id
    ORDER BY ratified_at DESC,price_id DESC LIMIT 1
  ) price ON true
  WHERE a.created_at>=q.starts AND a.created_at<q.ends
    AND NOT EXISTS(SELECT 1 FROM spine.inference_terminal_meters m
                   WHERE m.tenant_id=a.tenant_id AND m.run_id=a.run_id)
),
unallocated AS (
  SELECT s.attempt_id,s.settlement_id,
    (SELECT x.run_id FROM spine.inference_stage_results x WHERE x.tenant_id=s.tenant_id
       AND x.attempt_id=s.attempt_id AND x.settlement_id=s.settlement_id) AS run_id
  FROM scope q JOIN spine.inference_attempt_settlements s ON s.tenant_id=q.tenant_id
  WHERE NOT EXISTS(SELECT 1 FROM spine.inference_terminal_meters m
                   WHERE m.tenant_id=s.tenant_id AND m.attempt_id=s.attempt_id)
    AND NOT EXISTS(SELECT 1 FROM spine.inference_stage_results x JOIN spine.ai_runs a
         ON a.tenant_id=x.tenant_id AND a.run_id=x.run_id AND a.card_id=x.card_id
         AND a.step=x.step AND a.understanding_pass_id=x.pass_id AND a.result_acceptance_id=x.acceptance_id
         WHERE x.tenant_id=s.tenant_id AND x.attempt_id=s.attempt_id AND x.settlement_id=s.settlement_id)
    AND NOT (s.facts->'transport_started' IS NOT DISTINCT FROM 'false'::jsonb
         AND s.facts->'tokens_in' IS NOT DISTINCT FROM 'null'::jsonb
         AND s.facts->'tokens_out' IS NOT DISTINCT FROM 'null'::jsonb
         AND s.facts->'terminal_seen' IS NOT DISTINCT FROM 'false'::jsonb
         AND s.facts->'refusal_signals' IS NOT DISTINCT FROM '[]'::jsonb)
),
in_flight AS (
  SELECT a.attempt_id FROM scope q JOIN spine.inference_attempts a ON a.tenant_id=q.tenant_id
  WHERE NOT EXISTS(SELECT 1 FROM spine.inference_attempt_settlements s
        WHERE s.tenant_id=a.tenant_id AND s.attempt_id=a.attempt_id)
)
, observed(ceiling_usd,known_subtotal_usd,terminal_count,legacy_run_count,estimated_terminal_count,unresolved_terminal_count,conflicting_terminal_count,unallocated_legacy_count,unsettled_attempt_count,flagged_late_field_count,pricing_unavailable_count) AS MATERIALIZED (

SELECT (SELECT cap FROM policy),
       CASE WHEN (SELECT cap FROM policy) IS NOT NULL THEN coalesce((SELECT sum(known_usd) FROM terminal_totals),0)
           +coalesce((SELECT sum(usd) FROM legacy),0) END,
       (SELECT count(*) FROM terminal_totals),(SELECT count(*) FROM legacy),
       (SELECT count(*) FROM terminal_totals WHERE estimated),
       (SELECT count(*) FROM terminal_totals WHERE unresolved),
       (SELECT count(*) FROM terminal_totals WHERE conflicting),
       (SELECT count(*) FROM unallocated),(SELECT count(*) FROM in_flight),
       coalesce((SELECT sum(flagged) FROM terminal_totals),0),
       (SELECT count(*) FROM terminal_totals WHERE pricing_unavailable)
           +(SELECT count(*) FROM legacy WHERE pricing_unavailable)

)
SELECT jsonb_build_object('month_start',(SELECT starts FROM scope),'month_end',(SELECT ends FROM scope),
  'ceiling_usd',o.ceiling_usd::text,
  'known_subtotal_usd',o.known_subtotal_usd::text,
  'terminal_count',o.terminal_count,
  'legacy_run_count',o.legacy_run_count,
  'estimated_terminal_count',o.estimated_terminal_count,
  'unresolved_terminal_count',o.unresolved_terminal_count,
  'conflicting_terminal_count',o.conflicting_terminal_count,
  'unallocated_legacy_count',o.unallocated_legacy_count,
  'unsettled_attempt_count',o.unsettled_attempt_count,
  'flagged_late_field_count',o.flagged_late_field_count,
  'pricing_unavailable_count',o.pricing_unavailable_count,
  'policy_version',(SELECT version FROM spine.send_policy WHERE policy_key='ai_spend_ceiling'),
  'policy_rate_in',(SELECT rate_in::text FROM policy),
  'policy_rate_out',(SELECT rate_out::text FROM policy)) FROM observed o
$budget$;

CREATE FUNCTION spine.fictional_budget_queue_basis() RETURNS jsonb
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
SELECT '{"version":1,"causes":["spend_ceiling"],"steps_degraded":["u1","u2","u3","u4","u6","u7","u8"],"evidenced_gated_at_u1":null,"unresolved_attempt_ids":[],"runs":[],"attempts":[]}'::jsonb
$$;
CREATE FUNCTION spine.fictional_budget_payload() RETURNS jsonb
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
SELECT '{"steps_degraded":["u1","u2","u3","u4","u6","u7","u8"],"gated_at_u1":false,"needs_operator":true,"cause":["spend_ceiling"],"_actor":{"type":"system_job","ref":"understand.pipeline"}}'::jsonb
$$;

CREATE FUNCTION spine.fictional_budget_shape(b jsonb) RETURNS boolean
LANGUAGE plpgsql STABLE SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE snap jsonb; name text; k text[];
        aware_iso text:='^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?([+-][0-9]{2}:[0-9]{2}|Z)$';
BEGIN
    IF jsonb_typeof(b) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
    SELECT array_agg(key ORDER BY key) INTO k FROM jsonb_object_keys(b) key;
    IF k IS DISTINCT FROM ARRAY['observed_at','pass_generation','scope_id','spend','structurally_unasked_steps','version']
       OR b->'version' IS DISTINCT FROM '1'::jsonb
       OR spine.understanding_uuid_text(b->'scope_id') IS NOT TRUE
       OR jsonb_typeof(b->'pass_generation') IS DISTINCT FROM 'number'
       OR (b->>'pass_generation')!~'^[1-9][0-9]{0,18}$'
       OR (b->>'pass_generation')::numeric>9223372036854775807
       OR jsonb_typeof(b->'observed_at') IS DISTINCT FROM 'string'
       OR (b->>'observed_at')!~aware_iso
       OR b->'structurally_unasked_steps' IS DISTINCT FROM '["u5"]'::jsonb THEN RETURN false; END IF;
    snap:=b->'spend';
    IF jsonb_typeof(snap) IS DISTINCT FROM 'object' THEN RETURN false; END IF;
    SELECT array_agg(key ORDER BY key) INTO k FROM jsonb_object_keys(snap) key;
    IF k IS DISTINCT FROM ARRAY['ceiling_usd','conflicting_terminal_count','estimated_terminal_count',
        'flagged_late_field_count','known_subtotal_usd','legacy_run_count','month_end','month_start',
        'policy_rate_in','policy_rate_out','policy_version','pricing_unavailable_count','terminal_count',
        'unallocated_legacy_count','unresolved_terminal_count','unsettled_attempt_count'] THEN RETURN false; END IF;
    FOREACH name IN ARRAY ARRAY['terminal_count','legacy_run_count','estimated_terminal_count',
        'unresolved_terminal_count','conflicting_terminal_count','unallocated_legacy_count',
        'unsettled_attempt_count','flagged_late_field_count','pricing_unavailable_count'] LOOP
        IF jsonb_typeof(snap->name) IS DISTINCT FROM 'number' OR (snap->>name)!~'^[0-9]+$' THEN RETURN false; END IF;
    END LOOP;
    FOREACH name IN ARRAY ARRAY['ceiling_usd','known_subtotal_usd','policy_rate_in','policy_rate_out'] LOOP
        IF jsonb_typeof(snap->name) IS DISTINCT FROM 'string' OR (snap->>name)!~'^[0-9]+(\.[0-9]+)?$' THEN RETURN false; END IF;
    END LOOP;
    IF jsonb_typeof(snap->'policy_version') IS DISTINCT FROM 'number'
       OR (snap->>'policy_version')!~'^-?[0-9]+$'
       OR jsonb_typeof(snap->'month_start') IS DISTINCT FROM 'string'
       OR jsonb_typeof(snap->'month_end') IS DISTINCT FROM 'string'
       OR (snap->>'month_start')!~aware_iso OR (snap->>'month_end')!~aware_iso THEN RETURN false; END IF;
    -- Explicit offsets precede every cast. STABLE matches PostgreSQL's timestamp
    -- input volatility rather than declaring session-sensitive input IMMUTABLE.
    IF (snap->>'month_start')::timestamptz>= (snap->>'month_end')::timestamptz
       OR NOT ((snap->>'month_start')::timestamptz<=(b->>'observed_at')::timestamptz
           AND (b->>'observed_at')::timestamptz<(snap->>'month_end')::timestamptz)
       OR (snap->>'unresolved_terminal_count')::numeric<>0
       OR (snap->>'conflicting_terminal_count')::numeric<>0
       OR (snap->>'unallocated_legacy_count')::numeric<>0
       OR (snap->>'pricing_unavailable_count')::numeric<>0
       OR (snap->>'known_subtotal_usd')::numeric<(snap->>'ceiling_usd')::numeric THEN RETURN false; END IF;
    RETURN true;
EXCEPTION WHEN invalid_text_representation OR datetime_field_overflow OR numeric_value_out_of_range THEN RETURN false;
END $$;
ALTER TABLE spine.inference_pass_queue_basis ADD CONSTRAINT budget_disposition_is_typed
    CHECK(budget_disposition IS NULL OR spine.fictional_budget_shape(budget_disposition) IS TRUE);

-- Read an exact existing stop only. Null means no conclusion/basis was visible
-- after these locks; it does NOT prove an earlier pre-lock owner cannot commit.
CREATE FUNCTION spine.read_fictional_budget_stop(t uuid,c uuid,p uuid,s uuid,g bigint,e uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE q spine.inference_pass_queue_basis; x spine.understanding_pass_conclusions;
        raw spine.event_staging; receipt spine.event_staging_outcomes; expected_payload jsonb;
BEGIN
    PERFORM spine.lock_fictional_queue_pass(t,c,p,s);
    IF NOT EXISTS(SELECT 1 FROM spine.understanding_passes WHERE tenant_id=t AND card_id=c
                  AND pass_id=p AND generation=g AND basis IS NOT NULL) THEN
        RAISE EXCEPTION 'Budget pass identity unavailable' USING ERRCODE='PIB01'; END IF;
    SELECT * INTO q FROM spine.inference_pass_queue_basis WHERE tenant_id=t AND card_id=c AND pass_id=p;
    SELECT * INTO x FROM spine.understanding_pass_conclusions WHERE tenant_id=t AND card_id=c AND pass_id=p;
    IF q.conclusion_id IS NULL AND x.staging_id IS NULL THEN RETURN NULL; END IF;
    IF q.conclusion_id IS DISTINCT FROM e OR x.staging_id IS DISTINCT FROM e
       OR q.budget_disposition IS NULL OR spine.fictional_budget_shape(q.budget_disposition) IS NOT TRUE
       OR q.budget_disposition->>'scope_id' IS DISTINCT FROM s::text
       OR (q.budget_disposition->>'pass_generation')::bigint IS DISTINCT FROM g
       OR q.basis IS DISTINCT FROM spine.fictional_budget_queue_basis()
       OR q.recorded_gated_at_u1 IS DISTINCT FROM false
       OR x.literal IS DISTINCT FROM 'understand.pipeline_degraded'
       OR x.route IS DISTINCT FROM 'triage_review' OR x.run_refs IS DISTINCT FROM '{}'::jsonb
       OR EXISTS(SELECT 1 FROM spine.ai_runs WHERE tenant_id=t AND card_id=c AND understanding_pass_id=p)
       OR EXISTS(SELECT 1 FROM spine.inference_attempts WHERE tenant_id=t AND card_id=c AND pass_id=p)
       OR EXISTS(SELECT 1 FROM spine.inference_stage_results WHERE tenant_id=t AND card_id=c AND pass_id=p) THEN
        RAISE EXCEPTION 'Budget history differs from exact no-dispatch disposition' USING ERRCODE='PIB01'; END IF;
    expected_payload:=spine.fictional_budget_payload();
    SELECT * INTO raw FROM spine.event_staging WHERE tenant_id=t AND staging_id=e FOR SHARE;
    SELECT * INTO receipt FROM spine.event_staging_outcomes WHERE tenant_id=t AND staging_id=e;
    IF receipt.staging_id IS NULL THEN
        IF raw.staging_id IS NULL OR raw.folded OR raw.card_id IS DISTINCT FROM c
           OR raw.literal IS DISTINCT FROM x.literal OR raw.staging_seq IS DISTINCT FROM x.staging_seq
           OR raw.created_at IS DISTINCT FROM q.source_created_at OR raw.payload IS DISTINCT FROM expected_payload THEN
            RAISE EXCEPTION 'Budget original source unavailable' USING ERRCODE='PIB01'; END IF;
    ELSIF receipt.event_id IS NULL OR receipt.quarantine_id IS NOT NULL OR NOT EXISTS(
        SELECT 1 FROM spine.events proof WHERE proof.tenant_id=t AND proof.event_id=receipt.event_id
          AND proof.fold_staging_id=e AND proof.card_id=c AND proof.literal=x.literal
          AND proof.payload=expected_payload-'_actor' AND proof.actor_type='system_job'
          AND proof.actor_ref='understand.pipeline') THEN
        RAISE EXCEPTION 'Budget original sealed source unavailable' USING ERRCODE='PIB01';
    END IF;
    RETURN jsonb_build_object('status','recorded','replayed',true,'conclusion_id',e,
        'budget',q.budget_disposition,'basis',q.basis,'source_created_at',q.source_created_at);
END $$;

CREATE FUNCTION spine.record_fictional_budget_stop(t uuid,c uuid,p uuid,s uuid,g bigint,e uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE prior jsonb; snap jsonb; disposition jsonb; decision_at timestamptz;
        source_seq bigint; source_time timestamptz;
BEGIN
    prior:=spine.read_fictional_budget_stop(t,c,p,s,g,e);
    IF prior IS NOT NULL THEN RETURN prior; END IF;
    -- This is first creation, not a recovery inference. The caller must use a
    -- fresh conclusion identity after proved prior noncommit; uncertain owners
    -- remain in its existing custody/reconciliation lane.
    IF NOT EXISTS(SELECT 1 FROM spine.understanding_pass_heads WHERE tenant_id=t AND card_id=c
                     AND pass_id=p AND generation=g)
       OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=t AND card_id=c
                     AND base IN ('understanding','triage_review'))
       OR EXISTS(SELECT 1 FROM spine.ai_runs WHERE tenant_id=t AND card_id=c AND understanding_pass_id=p)
       OR EXISTS(SELECT 1 FROM spine.inference_attempts WHERE tenant_id=t AND card_id=c AND pass_id=p)
       OR EXISTS(SELECT 1 FROM spine.inference_stage_results WHERE tenant_id=t AND card_id=c AND pass_id=p) THEN
        RAISE EXCEPTION 'Fresh budget stop requires an empty current captured pass' USING ERRCODE='PIB01'; END IF;
    decision_at:=clock_timestamp();
    snap:=spine.fictional_budget_snapshot(t,decision_at);
    -- Exact EffectiveSpend precedence: absent cap does not invent a ceiling;
    -- known subtotal is incomplete when any of these four flags is nonzero.
    -- Unsettled and flagged-late counts remain reported, not new refusal rules.
    IF snap->'ceiling_usd'='null'::jsonb THEN
        RETURN jsonb_build_object('status','not_stopped','spend',snap,'observed_at',decision_at); END IF;
    IF (snap->>'unresolved_terminal_count')::numeric<>0
       OR (snap->>'conflicting_terminal_count')::numeric<>0
       OR (snap->>'unallocated_legacy_count')::numeric<>0
       OR (snap->>'pricing_unavailable_count')::numeric<>0 THEN
        RETURN jsonb_build_object('status','accounting_unavailable','spend',snap,'observed_at',decision_at); END IF;
    IF (snap->>'known_subtotal_usd')::numeric<(snap->>'ceiling_usd')::numeric THEN
        RETURN jsonb_build_object('status','not_stopped','spend',snap,'observed_at',decision_at); END IF;
    disposition:=jsonb_build_object('version',1,'scope_id',s,'pass_generation',g,'observed_at',decision_at,
        'spend',snap,'structurally_unasked_steps',jsonb_build_array('u5'));
    IF spine.fictional_budget_shape(disposition) IS NOT TRUE THEN
        RAISE EXCEPTION 'Budget accounting snapshot unavailable' USING ERRCODE='PIB01'; END IF;
    INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
        VALUES(e,t,c,'understand.pipeline_degraded',spine.fictional_budget_payload())
        RETURNING staging_seq,created_at INTO source_seq,source_time;
    INSERT INTO spine.understanding_pass_conclusions
        (tenant_id,card_id,pass_id,staging_id,staging_seq,literal,run_refs,route)
        VALUES(t,c,p,e,source_seq,'understand.pipeline_degraded','{}'::jsonb,'triage_review');
    INSERT INTO spine.inference_pass_queue_basis
        (tenant_id,card_id,pass_id,conclusion_id,basis,recorded_gated_at_u1,source_created_at,budget_disposition)
        VALUES(t,c,p,e,spine.fictional_budget_queue_basis(),false,source_time,disposition);
    -- No card state/human effect here. Caller owns any separately guarded card
    -- landing in this SAME transaction, and owns COMMIT/recovery after return.
    RETURN jsonb_build_object('status','recorded','replayed',false,'conclusion_id',e,
        'budget',disposition,'basis',spine.fictional_budget_queue_basis(),'source_created_at',source_time);
END $$;

-- Both producer families already take the conflicting source/card/head/pass
-- locks before these AFTER INSERT checks. With READ COMMITTED the check sees a
-- budget owner's committed row after the producer's lock wait. Same-owner
-- insertion after the stop is rejected too; no post-stop history fabrication.
CREATE FUNCTION spine.reject_budget_stop_population() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE pass_identity uuid;
BEGIN
    IF TG_OP<>'INSERT' OR TG_WHEN<>'AFTER' OR TG_LEVEL<>'ROW' THEN
        RAISE EXCEPTION 'Unbound no-dispatch population guard' USING ERRCODE='PIB01'; END IF;
    IF TG_RELID='spine.ai_runs'::regclass THEN pass_identity:=NEW.understanding_pass_id;
    ELSIF TG_RELID='spine.inference_attempts'::regclass THEN pass_identity:=NEW.pass_id;
    ELSE RAISE EXCEPTION 'Wrong no-dispatch population relation' USING ERRCODE='PIB01'; END IF;
    IF pass_identity IS NOT NULL AND EXISTS(SELECT 1 FROM spine.inference_pass_queue_basis
        WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND pass_id=pass_identity
          AND budget_disposition IS NOT NULL) THEN
        RAISE EXCEPTION 'Budget-stopped pass cannot acquire inference population' USING ERRCODE='PIB01'; END IF;
    RETURN NULL;
END $$;
CREATE TRIGGER budget_stop_run_population AFTER INSERT ON spine.ai_runs
    FOR EACH ROW EXECUTE FUNCTION spine.reject_budget_stop_population();
ALTER TABLE spine.ai_runs ENABLE ALWAYS TRIGGER budget_stop_run_population;
CREATE TRIGGER budget_stop_attempt_population AFTER INSERT ON spine.inference_attempts
    FOR EACH ROW EXECUTE FUNCTION spine.reject_budget_stop_population();
ALTER TABLE spine.inference_attempts ENABLE ALWAYS TRIGGER budget_stop_attempt_population;

-- Ordinary queue/run membership remains unchanged; only the separately
-- proven budget row has an exact committed historical read path.
CREATE OR REPLACE FUNCTION spine.lock_fictional_queue_pass(t uuid,c uuid,p uuid,s uuid) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    PERFORM spine.assert_fictional_attempt_scope(t,s);
    IF spine.case_source_fence_mode(t) IS DISTINCT FROM 'admission' THEN
        RAISE EXCEPTION 'Queue basis requires an owned admission' USING ERRCODE='PIQ01'; END IF;
    PERFORM card_id FROM spine.cards WHERE tenant_id=t AND card_id=c FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Queue card is unavailable' USING ERRCODE='PIQ01'; END IF;
    PERFORM generation FROM spine.understanding_pass_heads WHERE tenant_id=t AND card_id=c FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Queue head is unavailable' USING ERRCODE='PIQ01'; END IF;
    PERFORM pass_id FROM spine.understanding_passes WHERE tenant_id=t AND card_id=c AND pass_id=p FOR SHARE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Queue pass is unavailable' USING ERRCODE='PIQ01'; END IF;
    IF EXISTS(SELECT 1 FROM spine.inference_pass_queue_basis WHERE tenant_id=t AND card_id=c AND pass_id=p
              AND budget_disposition IS NOT NULL AND budget_disposition->>'scope_id' IS DISTINCT FROM s::text) THEN
        RAISE EXCEPTION 'Queue budget scope differs' USING ERRCODE='PIQ01'; END IF;
    IF EXISTS(SELECT 1 FROM spine.inference_attempts WHERE tenant_id=t AND card_id=c AND pass_id=p AND scope_id<>s) THEN
        RAISE EXCEPTION 'Queue scope differs' USING ERRCODE='PIQ01'; END IF;
END $$;

CREATE OR REPLACE FUNCTION spine.read_fictional_pass_queue_basis(t uuid,c uuid,p uuid,s uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE budget_row spine.inference_pass_queue_basis; budget_generation bigint; r record; a record; f jsonb; cause_value text; gate_value boolean;
        causes text[]:='{}'; degraded text[]:='{}'; unresolved uuid[]:='{}';
        run_evidence jsonb:='[]'; attempt_evidence jsonb:='[]'; seen_steps text[]:='{}';
        allowed text[]:=ARRAY['breaker_open','card_deadline','first_progress','hard_timeout','invalid_output',
                             'low_confidence','not_dispatched','qualification_unavailable','refusal','spend_ceiling','transport_error'];
BEGIN
    PERFORM spine.lock_fictional_queue_pass(t,c,p,s);
    SELECT * INTO budget_row FROM spine.inference_pass_queue_basis
        WHERE tenant_id=t AND card_id=c AND pass_id=p AND budget_disposition IS NOT NULL;
    IF FOUND THEN
        SELECT generation INTO budget_generation FROM spine.understanding_passes
            WHERE tenant_id=t AND card_id=c AND pass_id=p;
        PERFORM spine.read_fictional_budget_stop(t,c,p,s,budget_generation,budget_row.conclusion_id);
        RETURN budget_row.basis; -- committed SQL-derived stop, never live repricing
    END IF;
    FOR r IN SELECT step,run_id,output FROM spine.ai_runs
              WHERE tenant_id=t AND card_id=c AND understanding_pass_id=p ORDER BY step,run_id LOOP
        IF r.step=ANY(seen_steps) OR cardinality(seen_steps)>=8 THEN
            RAISE EXCEPTION 'Queue stage evidence is ambiguous' USING ERRCODE='PIQ01'; END IF;
        PERFORM spine.check_historical_queue_run(t,c,p,s,r.run_id);
        seen_steps:=array_append(seen_steps,r.step);
        run_evidence:=run_evidence||jsonb_build_array(jsonb_build_array(r.step,r.run_id));
        IF r.output->'abstained'='true'::jsonb THEN
            cause_value:=r.output->>'cause';
            IF cause_value IS NULL OR NOT(cause_value=ANY(allowed)) THEN
                RAISE EXCEPTION 'Queue stage disposition is unavailable' USING ERRCODE='PIQ01'; END IF;
            IF r.step<>'u5' THEN -- full structural identity/event validated above
                causes:=array_append(causes,cause_value); degraded:=array_append(degraded,r.step);
            END IF;
            IF r.step='u1' THEN gate_value:=true; END IF;
        ELSIF r.step='u1' THEN
            IF jsonb_typeof(r.output->'campus_relevant') IS DISTINCT FROM 'boolean' THEN
                RAISE EXCEPTION 'Queue U1 evidence is unavailable' USING ERRCODE='PIQ01'; END IF;
            gate_value:=NOT (r.output->>'campus_relevant')::boolean;
        END IF;
    END LOOP;
    seen_steps:='{}';
    FOR a IN SELECT attempt_id,step FROM spine.inference_attempts
             WHERE tenant_id=t AND card_id=c AND pass_id=p ORDER BY step,attempt_id LOOP
        IF a.step=ANY(seen_steps) OR cardinality(seen_steps)>=8 THEN
            RAISE EXCEPTION 'Queue attempt evidence is ambiguous' USING ERRCODE='PIQ01'; END IF;
        seen_steps:=array_append(seen_steps,a.step);
        PERFORM spine.lock_fictional_attempt(t,a.attempt_id,false);
        SELECT settlement_id,facts INTO r FROM spine.inference_attempt_settlements
            WHERE tenant_id=t AND attempt_id=a.attempt_id;
        attempt_evidence:=attempt_evidence||jsonb_build_array(jsonb_build_array(a.step,a.attempt_id,r.settlement_id));
        IF r.settlement_id IS NULL OR NOT EXISTS(SELECT 1 FROM spine.inference_stage_results
            WHERE tenant_id=t AND attempt_id=a.attempt_id) THEN
            unresolved:=array_append(unresolved,a.attempt_id);
        END IF;
        IF r.settlement_id IS NULL THEN CONTINUE; END IF;
        f:=r.facts; cause_value:=NULL;
        -- Immutable runner facts only: health_sample is deliberately not read.
        IF f->>'outcome' IN ('refusal','transport_error','first_progress','hard_timeout','invalid_output',
                            'not_dispatched','qualification_unavailable') THEN cause_value:=f->>'outcome';
        ELSIF f->>'outcome'='truncated' THEN cause_value:='transport_error';
        ELSIF f->>'outcome'='model_declined_valid' THEN cause_value:='low_confidence'; END IF;
        IF cause_value='not_dispatched' AND f->'call_started'='false'::jsonb AND EXISTS(
            SELECT 1 FROM spine.inference_attempt_health_admissions
            WHERE tenant_id=t AND attempt_id=a.attempt_id AND decision='breaker_open') THEN
            cause_value:='breaker_open'; END IF;
        IF cause_value IS NOT NULL THEN
            causes:=array_append(causes,cause_value); degraded:=array_append(degraded,a.step);
            IF a.step='u1' AND gate_value IS NULL THEN gate_value:=true; END IF;
        END IF;
        IF jsonb_array_length(f->'refusal_signals')>0 THEN
            causes:=array_append(causes,'refusal'); degraded:=array_append(degraded,a.step);
            IF a.step='u1' AND gate_value IS NULL THEN gate_value:=true; END IF;
        END IF;
    END LOOP;
    SELECT coalesce(array_agg(DISTINCT v ORDER BY v),'{}') INTO causes FROM unnest(causes) v;
    SELECT coalesce(array_agg(DISTINCT v ORDER BY v),'{}') INTO degraded FROM unnest(degraded) v;
    SELECT coalesce(array_agg(DISTINCT v ORDER BY v),'{}') INTO unresolved FROM unnest(unresolved) v;
    RETURN jsonb_build_object('version',1,'causes',causes,'steps_degraded',degraded,
        'evidenced_gated_at_u1',gate_value,'unresolved_attempt_ids',unresolved,
        'runs',run_evidence,'attempts',attempt_evidence);
END $$;

CREATE OR REPLACE FUNCTION spine.retain_fictional_pass_queue_basis(t uuid,c uuid,p uuid,s uuid,e uuid)
RETURNS spine.inference_pass_queue_basis
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE prior spine.inference_pass_queue_basis; x spine.understanding_pass_conclusions;
        raw spine.event_staging; b jsonb;
BEGIN
    PERFORM spine.lock_fictional_queue_pass(t,c,p,s);
    SELECT * INTO prior FROM spine.inference_pass_queue_basis WHERE tenant_id=t AND card_id=c AND pass_id=p;
    IF FOUND THEN
        IF prior.conclusion_id IS DISTINCT FROM e THEN
            RAISE EXCEPTION 'Queue conclusion retry differs' USING ERRCODE='PIQ01'; END IF;
        RETURN prior; -- exact immutable association; later facts never rewrite it
    END IF;
    SELECT * INTO x FROM spine.understanding_pass_conclusions WHERE tenant_id=t AND card_id=c AND pass_id=p;
    SELECT * INTO raw FROM spine.event_staging WHERE tenant_id=t AND staging_id=e FOR SHARE;
    IF x.staging_id IS DISTINCT FROM e OR raw.staging_id IS NULL OR raw.folded
       OR ROW(raw.card_id,raw.literal,raw.staging_seq) IS DISTINCT FROM ROW(c,x.literal,x.staging_seq)
       OR raw.payload->'_actor' IS DISTINCT FROM '{"type":"system_job","ref":"understand.pipeline"}'::jsonb
       OR jsonb_typeof(raw.payload->'gated_at_u1') IS DISTINCT FROM 'boolean' THEN
        RAISE EXCEPTION 'Queue original conclusion is unavailable' USING ERRCODE='PIQ01'; END IF;
    b:=spine.read_fictional_pass_queue_basis(t,c,p,s);
    IF coalesce(raw.payload->'cause','[]'::jsonb) IS DISTINCT FROM b->'causes'
       OR raw.payload->'steps_degraded' IS DISTINCT FROM b->'steps_degraded'
       OR (b->'evidenced_gated_at_u1'<>'null'::jsonb
           AND raw.payload->'gated_at_u1' IS DISTINCT FROM b->'evidenced_gated_at_u1') THEN
        RAISE EXCEPTION 'Queue conclusion differs from recorded facts' USING ERRCODE='PIQ01'; END IF;
    INSERT INTO spine.inference_pass_queue_basis
        (tenant_id,card_id,pass_id,conclusion_id,basis,recorded_gated_at_u1,source_created_at)
        VALUES(t,c,p,e,b,(raw.payload->>'gated_at_u1')::boolean,raw.created_at)
        RETURNING * INTO prior;
    RETURN prior;
END $$;

REVOKE ALL ON FUNCTION spine.fictional_budget_snapshot(uuid,timestamptz),
    spine.fictional_budget_queue_basis(),spine.fictional_budget_payload(),spine.fictional_budget_shape(jsonb),
    spine.read_fictional_budget_stop(uuid,uuid,uuid,uuid,bigint,uuid),
    spine.record_fictional_budget_stop(uuid,uuid,uuid,uuid,bigint,uuid),
    spine.reject_budget_stop_population() FROM PUBLIC,spine_app;
COMMIT;
