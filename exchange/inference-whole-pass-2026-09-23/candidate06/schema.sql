-- Prospective fictional full-pass extension; no activation or production grants.
BEGIN;
ALTER TABLE spine.inference_terminal_meters ADD COLUMN runner_diagnostic text CHECK(
    runner_diagnostic IN ('graph_release_mismatch','entity_addresses_a_person','unknown_entity','recipient_list_in_a_claim'));
ALTER TABLE spine.inference_stage_results DROP CONSTRAINT inference_stage_results_step_check;
ALTER TABLE spine.inference_stage_results ADD CONSTRAINT inference_stage_results_step_check
    CHECK(step IN ('u1','u2','u3','u4','u6','u7','u8'));

CREATE FUNCTION spine.check_fictional_pass_inputs(t uuid,s uuid,c uuid,p uuid,g bigint,
    next_step text,ids uuid[],conclusion uuid DEFAULT NULL) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE stages text[]; wanted text[]; locks text[]; refs jsonb; input_map jsonb;
        x record; a spine.inference_attempts; b jsonb; expected_ids uuid[];
BEGIN
    PERFORM spine.assert_fictional_attempt_scope(t,s);
    wanted:=CASE WHEN next_step='u1' THEN '{}'::text[]
        WHEN next_step IN ('u2','u3','u4') THEN ARRAY['u1']
        WHEN next_step IN ('u6','u7','u8') THEN ARRAY['u1','u2','u3','u4','u5']
        WHEN next_step='effect' THEN ARRAY['u1','u2','u3','u4','u5','u6','u7','u8'] END;
    IF wanted IS NULL OR ids IS NULL OR array_position(ids,NULL) IS NOT NULL
       OR cardinality(ids)<>(SELECT count(DISTINCT v) FROM unnest(ids) v)
       OR (cardinality(ids)>0 AND (array_ndims(ids)<>1 OR array_lower(ids,1)<>1)) THEN
        RAISE EXCEPTION 'Exact prior-round run identities required' USING ERRCODE='PPI01'; END IF;
    SELECT coalesce(array_agg(step ORDER BY step),'{}'::text[]),
           coalesce(jsonb_object_agg(step,run_id::text),'{}'::jsonb)
      INTO stages,input_map FROM spine.ai_runs WHERE tenant_id=t AND card_id=c
       AND understanding_pass_id=p AND run_id=ANY(ids);
    IF stages IS DISTINCT FROM wanted OR cardinality(ids)<>cardinality(wanted) THEN
        RAISE EXCEPTION 'Prior-round run map differs' USING ERRCODE='PPI01'; END IF;

    -- Immutable discovery determines the COMPLETE global lock set before any
    -- card/pass/attempt lock. Repeated checks only reacquire these owned locks.
    SELECT array_agg(DISTINCT stage ORDER BY stage) INTO locks FROM (
        SELECT next_step AS stage WHERE next_step<>'effect'
        UNION ALL SELECT r.step FROM spine.ai_runs r JOIN spine.inference_stage_results accepted_result
          ON accepted_result.tenant_id=r.tenant_id AND accepted_result.run_id=r.run_id AND accepted_result.acceptance_id=r.result_acceptance_id
          WHERE r.tenant_id=t AND r.card_id=c AND r.understanding_pass_id=p
            AND r.run_id=ANY(ids) AND accepted_result.result_kind='usable') needed;
    IF cardinality(locks)>0 THEN PERFORM spine.lock_fictional_inference_current(s,locks); END IF;
    PERFORM card_id FROM spine.cards WHERE tenant_id=t AND card_id=c FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Current pass card absent' USING ERRCODE='PPI01'; END IF;
    PERFORM pass_id FROM spine.understanding_pass_heads WHERE tenant_id=t AND card_id=c
        AND pass_id=p AND generation=g FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Current pass head differs' USING ERRCODE='PPI01'; END IF;
    SELECT basis INTO b FROM spine.understanding_passes WHERE tenant_id=t AND card_id=c
        AND pass_id=p AND generation=g FOR SHARE;
    IF b IS NULL THEN RAISE EXCEPTION 'Captured pass absent' USING ERRCODE='PPI01'; END IF;
    IF conclusion IS NULL THEN
        IF EXISTS(SELECT 1 FROM spine.understanding_pass_conclusions WHERE tenant_id=t AND card_id=c AND pass_id=p)
           OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=t AND card_id=c
                         AND base IN ('understanding','triage_review')) THEN
            RAISE EXCEPTION 'Open pass no longer available' USING ERRCODE='PPI01'; END IF;
    ELSIF next_step<>'effect' OR NOT EXISTS(SELECT 1 FROM spine.understanding_pass_conclusions
          WHERE tenant_id=t AND card_id=c AND pass_id=p AND staging_id=conclusion
            AND route='continue' AND run_refs=input_map)
          OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=t AND card_id=c AND base='understanding') THEN
        RAISE EXCEPTION 'Exact concluded pass cannot authorize this effect' USING ERRCODE='PPI01';
    END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs
      FROM jsonb_array_elements(b->'reports') WITH ORDINALITY q(item,ord);
    FOR x IN SELECT r.* FROM spine.ai_runs r WHERE r.tenant_id=t AND r.card_id=c
        AND r.understanding_pass_id=p AND r.run_id=ANY(ids) ORDER BY r.step LOOP
        IF x.source_refs IS DISTINCT FROM refs OR x.input_refs IS DISTINCT FROM
           (CASE WHEN x.step='u2' THEN refs||jsonb_build_array('taxonomy:'||(b->>'taxonomy_release')) ELSE refs END) THEN
            RAISE EXCEPTION 'Dependency ancestry differs' USING ERRCODE='PPI01'; END IF;
        IF x.step='u5' THEN
            IF x.result_acceptance_id IS NOT NULL OR x.identity_projection_version<>0
               OR x.output->>'abstained' IS DISTINCT FROM 'true'
               OR x.output->>'cause' IS DISTINCT FROM 'not_dispatched'
               OR x.output->>'failure_kind' IS DISTINCT FROM 'no_recall_producer'
               OR x.output IS DISTINCT FROM jsonb_build_object('abstained',true,'cause','not_dispatched',
                    'failure_kind','no_recall_producer','_prose_withheld',jsonb_build_array('detail'))
               OR x.confidence IS NOT NULL
               OR x.tokens_in IS NOT NULL OR x.tokens_out IS NOT NULL OR x.latency_ms IS NOT NULL
               OR x.tokens_estimated OR x.model_served IS NOT NULL
               OR (SELECT count(*) FROM spine.ai_runs WHERE tenant_id=t AND card_id=c
                   AND understanding_pass_id=p AND step='u5')<>1
               OR EXISTS(SELECT 1 FROM spine.inference_attempts WHERE tenant_id=t AND card_id=c AND pass_id=p AND step='u5') THEN
                RAISE EXCEPTION 'Structural U5 identity differs' USING ERRCODE='PPI01'; END IF;
            IF NOT EXISTS(SELECT 1 FROM spine.event_staging e WHERE e.tenant_id=t AND e.card_id=c
                AND e.literal='understand.abstained' AND e.payload->>'ai_run_id'=x.run_id::text
                AND e.payload->>'step'='u5' AND e.payload->>'cause'='not_dispatched' AND NOT e.folded
                AND e.payload->'_actor'=jsonb_build_object('type','ai_run','ref',x.run_id::text)
                AND NOT EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
                    WHERE o.tenant_id=t AND o.staging_id=e.staging_id))
               AND NOT EXISTS(SELECT 1 FROM spine.events e WHERE e.tenant_id=t AND e.card_id=c
                AND e.literal='understand.abstained' AND e.payload->>'ai_run_id'=x.run_id::text
                AND e.payload->>'step'='u5' AND e.payload->>'cause'='not_dispatched'
                AND e.actor_type='ai_run' AND e.actor_ref=x.run_id::text) THEN
                RAISE EXCEPTION 'Structural U5 event unavailable' USING ERRCODE='PPI01'; END IF;
            CONTINUE;
        END IF;
        SELECT a0.* INTO a FROM spine.inference_attempts a0 JOIN spine.inference_stage_results r0
          ON r0.tenant_id=a0.tenant_id AND r0.attempt_id=a0.attempt_id
          WHERE r0.tenant_id=t AND r0.card_id=c AND r0.pass_id=p AND r0.step=x.step
            AND r0.run_id=x.run_id AND r0.acceptance_id=x.result_acceptance_id;
        IF NOT FOUND OR a.scope_id<>s OR a.pass_generation<>g THEN
            RAISE EXCEPTION 'Dependency accepted association absent' USING ERRCODE='PPI01'; END IF;
        SELECT coalesce(array_agg(run_id ORDER BY run_id),'{}'::uuid[]) INTO expected_ids
          FROM spine.ai_runs WHERE tenant_id=t AND card_id=c AND understanding_pass_id=p AND run_id=ANY(ids)
            AND step=ANY(CASE WHEN a.step='u1' THEN '{}'::text[] WHEN a.step IN ('u2','u3','u4')
              THEN ARRAY['u1'] ELSE ARRAY['u1','u2','u3','u4','u5'] END);
        IF (SELECT coalesce(array_agg(v ORDER BY v),'{}'::uuid[]) FROM unnest(a.dependency_run_ids) v)
            IS DISTINCT FROM expected_ids THEN RAISE EXCEPTION 'Dependency DAG differs' USING ERRCODE='PPI01'; END IF;
        IF EXISTS(SELECT 1 FROM spine.inference_stage_results WHERE tenant_id=t AND attempt_id=a.attempt_id
                  AND result_kind='usable') THEN
            PERFORM spine.check_fictional_attempt_qualification(a);
            PERFORM spine.check_fictional_result_sources(a);
            PERFORM spine.assert_fictional_attempt_time(a);
        ELSIF NOT EXISTS(SELECT 1 FROM spine.inference_stage_results r0
              JOIN spine.inference_terminal_meters m USING(tenant_id,attempt_id)
              JOIN spine.inference_attempt_settlements f USING(tenant_id,attempt_id)
              WHERE r0.tenant_id=t AND r0.attempt_id=a.attempt_id AND r0.result_kind='nonpositive'
                AND r0.acceptance_id=m.acceptance_id AND r0.run_id=m.run_id AND r0.staging_id=m.staging_id
                AND r0.settlement_id=m.settlement_id AND f.settlement_id=m.settlement_id
                AND x.output->>'abstained'='true' AND x.output->>'cause'=r0.nonpositive_cause) THEN
            RAISE EXCEPTION 'Dependency absence lacks its immutable terminal projection' USING ERRCODE='PPI01';
        END IF;
    END LOOP;
END $$;
REVOKE ALL ON FUNCTION spine.check_fictional_pass_inputs(uuid,uuid,uuid,uuid,bigint,text,uuid[],uuid)
    FROM PUBLIC,spine_app;
CREATE OR REPLACE FUNCTION spine.check_fictional_attempt_binding(a spine.inference_attempts, require_current boolean)
RETURNS void LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE h record; p record; before_ms numeric; expires_ms numeric; checked_ms numeric; deps text[];
BEGIN
    PERFORM spine.assert_fictional_attempt_scope(a.tenant_id,a.scope_id);
    IF require_current THEN
        PERFORM spine.check_fictional_pass_inputs(a.tenant_id,a.scope_id,a.card_id,a.pass_id,
            a.pass_generation,a.step,a.dependency_run_ids,NULL);
        SELECT qualification_times.not_before_ms,qualification_times.expires_at_ms INTO before_ms,expires_ms
          FROM spine.check_fictional_attempt_qualification(a) qualification_times;
    END IF;
    PERFORM card_id FROM spine.cards WHERE tenant_id=a.tenant_id AND card_id=a.card_id FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Fictional attempt card unavailable'; END IF;
    SELECT generation,pass_id INTO h FROM spine.understanding_pass_heads
        WHERE tenant_id=a.tenant_id AND card_id=a.card_id FOR UPDATE;
    SELECT generation,basis INTO p FROM spine.understanding_passes
        WHERE tenant_id=a.tenant_id AND card_id=a.card_id AND pass_id=a.pass_id FOR SHARE;
    IF NOT FOUND OR p.generation<>a.pass_generation OR p.basis IS NULL THEN
        RAISE EXCEPTION 'Fictional attempt captured pass unavailable';
    END IF;
    IF require_current THEN
        IF ROW(h.generation,h.pass_id) IS DISTINCT FROM ROW(a.pass_generation,a.pass_id)
           OR NOT EXISTS(SELECT 1 FROM spine.cards WHERE tenant_id=a.tenant_id AND card_id=a.card_id
                         AND base IN ('understanding','triage_review'))
           OR EXISTS(SELECT 1 FROM spine.understanding_pass_conclusions WHERE tenant_id=a.tenant_id
                     AND card_id=a.card_id AND pass_id=a.pass_id) THEN
            RAISE EXCEPTION 'Fictional attempt pass is not current';
        END IF;
        checked_ms:=floor(extract(epoch FROM clock_timestamp())*1000);
        IF before_ms IS NULL OR expires_ms IS NULL OR before_ms<>trunc(before_ms) OR expires_ms<>trunc(expires_ms)
           OR before_ms<0 OR expires_ms>9223372036854775807 OR NOT(before_ms<=checked_ms AND checked_ms<expires_ms) THEN
            RAISE EXCEPTION 'Fictional attempt qualification expired or unavailable' USING ERRCODE='PQL01';
        END IF;
    END IF;
    IF NOT require_current THEN RETURN; END IF;
    IF array_position(a.dependency_run_ids,NULL) IS NOT NULL
       OR (cardinality(a.dependency_run_ids)>0 AND
           (array_ndims(a.dependency_run_ids)<>1 OR array_lower(a.dependency_run_ids,1)<>1))
       OR cardinality(a.dependency_run_ids)<>(SELECT count(DISTINCT d) FROM unnest(a.dependency_run_ids) d) THEN
        RAISE EXCEPTION 'Fictional attempt dependency identity invalid';
    END IF;
    SELECT array_agg(step ORDER BY step) INTO deps FROM spine.ai_runs
      WHERE tenant_id=a.tenant_id AND card_id=a.card_id AND understanding_pass_id=a.pass_id
        AND run_id=ANY(a.dependency_run_ids);
    -- The actual pipeline sends the complete prior-round claims map. No latest-run lookup.
    IF cardinality(coalesce(deps,'{}'::text[]))<>cardinality(a.dependency_run_ids)
       OR coalesce(deps,'{}'::text[]) IS DISTINCT FROM
       (CASE WHEN a.step='u1' THEN '{}'::text[] WHEN a.step IN ('u2','u3','u4') THEN ARRAY['u1']
             ELSE ARRAY['u1','u2','u3','u4','u5'] END) THEN
        RAISE EXCEPTION 'Fictional attempt dependencies do not match prior rounds';
    END IF;
END $$;

CREATE OR REPLACE FUNCTION spine.check_terminal_meter(t uuid,i uuid) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; m spine.inference_terminal_meters;
        s spine.inference_attempt_settlements; d spine.inference_attempt_dispatches; refs jsonb;
BEGIN
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO m FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    SELECT * INTO s FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
    IF m.attempt_id IS NULL OR s.attempt_id IS NULL OR m.settlement_id IS DISTINCT FROM s.settlement_id
       OR spine.terminal_meter_valid(m.metering,s.facts) IS NOT TRUE
       OR spine.inference_identity_projection_valid(m.identity_observation) IS NOT TRUE
       OR (m.prompt_hash IS NULL) IS DISTINCT FROM (m.metering->'prompt_chars'='null'::jsonb) THEN
        RAISE EXCEPTION 'Exact terminal meter and settlement are required'; END IF;
    IF m.runner_diagnostic IS NOT NULL AND (m.observer_version<>2 OR s.facts->>'outcome'<>'invalid_output'
       OR NOT ((a.step='u3' AND m.runner_diagnostic IN ('graph_release_mismatch','entity_addresses_a_person','unknown_entity'))
           OR (a.step='u8' AND m.runner_diagnostic IN ('entity_addresses_a_person','unknown_entity','recipient_list_in_a_claim')))) THEN
        RAISE EXCEPTION 'Runner diagnostic does not describe this stage terminal'; END IF;
    IF s.facts->'transport_started'='false'::jsonb AND
       (m.identity_observation->'identity_count'<>'0'::jsonb
        OR m.identity_observation->'invalid_identity_count'<>'0'::jsonb
        OR m.identity_observation->'empty_identity_count'<>'0'::jsonb
        OR m.identity_observation->'identity_overflow'<>'false'::jsonb) THEN
        RAISE EXCEPTION 'No-transport meter has contradictory observed facts'; END IF;
    SELECT * INTO d FROM spine.inference_attempt_dispatches WHERE tenant_id=t AND attempt_id=i;
    IF d.attempt_id IS NULL OR ROW(d.dispatch_id,d.request_id) IS DISTINCT FROM ROW(m.dispatch_id,m.request_id)
       THEN
        RAISE EXCEPTION 'Terminal request identity differs'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs FROM spine.understanding_passes p,
      jsonb_array_elements(p.basis->'reports') WITH ORDINALITY v(item,ord)
      WHERE p.tenant_id=t AND p.card_id=a.card_id AND p.pass_id=a.pass_id;
    IF refs IS NULL OR m.source_refs IS DISTINCT FROM refs THEN RAISE EXCEPTION 'Terminal source identity differs'; END IF;
END $$;

CREATE OR REPLACE FUNCTION spine.check_inference_usable_result_members_v1(x spine.inference_stage_results) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; s spine.inference_attempt_settlements;
        r spine.ai_runs; e spine.event_staging; d spine.inference_attempt_dispatches;
        expected jsonb; refs jsonb; registered jsonb; k text; n numeric;
BEGIN
    a:=spine.lock_fictional_attempt(x.tenant_id,x.attempt_id,true);
    IF ROW(x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
           x.candidate_generation,x.routing_revision) IS DISTINCT FROM
       ROW(a.scope_id,a.card_id,a.pass_id,a.step,a.configuration_epoch,a.authorization_epoch,
           a.candidate_generation,a.routing_revision) THEN
        RAISE EXCEPTION 'Fictional result binding differs';
    END IF;
    SELECT * INTO s FROM spine.inference_attempt_settlements WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id;
    IF NOT FOUND OR s.settlement_id IS DISTINCT FROM x.settlement_id OR s.facts->>'outcome' NOT IN ('completed_valid','model_declined_valid')
       OR s.facts->'refusal_signals'<>'[]'::jsonb OR s.facts->'terminal_seen'<>'true'::jsonb
       OR s.facts->'error_code'<>'null'::jsonb THEN RAISE EXCEPTION 'Result lacks a usable observed settlement'; END IF;
    SELECT * INTO d FROM spine.inference_attempt_dispatches WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id;
    IF NOT FOUND OR ROW(d.dispatch_id,d.request_id) IS DISTINCT FROM ROW(x.dispatch_id,x.request_id)
       OR NOT EXISTS(SELECT 1 FROM spine.inference_attempt_dispatch_phases
                     WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id AND phase='before_request') THEN
        RAISE EXCEPTION 'Result lacks its original dispatch';
    END IF;
    IF spine.inference_identity_projection_valid(x.identity_observation) IS NOT TRUE THEN
        RAISE EXCEPTION 'Fictional result identity observations are insufficient'; END IF;
    IF x.identity_observation->'observation_present'<>'true'::jsonb
       OR x.identity_observation->'model_echo_present'<>'true'::jsonb
       OR (x.identity_observation->>'identity_count')::numeric<1
       OR x.identity_observation->'identity_overflow'<>'false'::jsonb
       OR x.identity_observation->'invalid_identity_count'<>'0'::jsonb
       OR x.identity_observation->'conflicting_identity_kinds'<>'[]'::jsonb THEN
        RAISE EXCEPTION 'Fictional result identity observations are insufficient';
    END IF;
    IF jsonb_typeof(x.metering) IS DISTINCT FROM 'object' THEN RAISE EXCEPTION 'Result metering shape differs'; END IF;
    IF (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(x.metering) key)
       IS DISTINCT FROM ARRAY['latency_ms','tokens_estimated','tokens_in','tokens_in_source','tokens_out','tokens_out_source'] THEN
        RAISE EXCEPTION 'Result metering shape differs';
    END IF;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out','latency_ms'] LOOP
        IF jsonb_typeof(x.metering->k) IS DISTINCT FROM 'number' THEN RAISE EXCEPTION 'Result metering is missing'; END IF;
        n:=(x.metering->>k)::numeric;
        IF n<>trunc(n) OR n<0 OR n>9223372036854775807 THEN RAISE EXCEPTION 'Result metering is out of range'; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out'] LOOP
        IF jsonb_typeof(x.metering->(k||'_source')) IS DISTINCT FROM 'string'
           OR x.metering->>(k||'_source') NOT IN ('reported','estimated')
           OR (s.facts->k<>'null'::jsonb AND
               (x.metering->k IS DISTINCT FROM s.facts->k OR x.metering->>(k||'_source')<>s.facts->>(k||'_source')))
           OR (s.facts->k='null'::jsonb AND x.metering->>(k||'_source')<>'estimated') THEN
            RAISE EXCEPTION 'Result metering rewrites the observed counterpart';
        END IF;
    END LOOP;
    IF x.metering->'latency_ms' IS DISTINCT FROM s.facts->'latency_ms'
       OR x.metering->'tokens_estimated' IS DISTINCT FROM to_jsonb(
            x.metering->>'tokens_in_source'='estimated' OR x.metering->>'tokens_out_source'='estimated') THEN
        RAISE EXCEPTION 'Result metering provenance differs';
    END IF;
    SELECT convert_from(manifest_bytes,'UTF8')::jsonb->'body' INTO registered
      FROM spine.inference_configurations WHERE scope_id=a.scope_id AND configuration_id=a.configuration_id;
    IF NOT FOUND THEN RAISE EXCEPTION 'Result registered model is unavailable'; END IF;
    SELECT * INTO r FROM spine.ai_runs WHERE run_id=x.run_id;
    IF NOT FOUND OR ROW(r.tenant_id,r.card_id,r.understanding_pass_id,r.step,r.result_acceptance_id)
       IS DISTINCT FROM ROW(x.tenant_id,x.card_id,x.pass_id,x.step,x.acceptance_id)
       OR r.identity_projection_version<>1 OR r.model_served IS NOT NULL
       OR to_jsonb(r.tokens_in) IS DISTINCT FROM x.metering->'tokens_in'
       OR to_jsonb(r.tokens_out) IS DISTINCT FROM x.metering->'tokens_out'
       OR to_jsonb(r.latency_ms) IS DISTINCT FROM x.metering->'latency_ms'
       OR to_jsonb(r.tokens_estimated) IS DISTINCT FROM x.metering->'tokens_estimated'
       OR r.provider IS DISTINCT FROM a.provider
       OR r.model_id IS DISTINCT FROM registered->>'requested_model_id'
       OR r.model_version IS DISTINCT FROM registered->>'requested_model_version' THEN RAISE EXCEPTION 'Result run differs'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs FROM spine.understanding_passes p,
        jsonb_array_elements(p.basis->'reports') WITH ORDINALITY v(item,ord)
        WHERE p.tenant_id=x.tenant_id AND p.card_id=x.card_id AND p.pass_id=x.pass_id;
    IF r.source_refs IS DISTINCT FROM refs OR r.input_refs IS DISTINCT FROM (CASE WHEN a.step='u2' THEN refs||jsonb_build_array(
          'taxonomy:'||(SELECT basis->>'taxonomy_release' FROM spine.understanding_passes
           WHERE tenant_id=a.tenant_id AND card_id=a.card_id AND pass_id=a.pass_id)) ELSE refs END) THEN
        RAISE EXCEPTION 'Result run source references differ';
    END IF;
    IF x.literal IS DISTINCT FROM (CASE WHEN s.facts->>'outcome'='model_declined_valid'
         THEN 'understand.abstained' ELSE 'understand.step_completed' END)
       OR (x.literal='understand.abstained' AND (r.output->>'abstained' IS DISTINCT FROM 'true'
                                               OR r.output->>'cause' IS DISTINCT FROM 'low_confidence'))
       OR (x.literal='understand.step_completed' AND r.output->>'abstained'='true') THEN
        RAISE EXCEPTION 'Result literal or disposition differs';
    END IF;
    SELECT * INTO e FROM spine.event_staging WHERE tenant_id=x.tenant_id AND staging_id=x.staging_id;
    expected:=jsonb_build_object('step',r.step,'ai_run_id',r.run_id::text,
        'model',jsonb_build_object('id',r.model_id,'version',r.model_version),
        'model_requested',r.model_id,'model_served',NULL,
        '_actor',jsonb_build_object('type','ai_run','ref',r.run_id::text),
        'identity_projection_version',1,'model_observation',x.identity_observation,
        'result_acceptance_id',x.acceptance_id::text);
    IF x.literal='understand.abstained' THEN expected:=expected||jsonb_build_object('cause',r.output->>'cause'); END IF;
    IF e.staging_id IS NULL OR e.card_id IS DISTINCT FROM x.card_id OR e.literal IS DISTINCT FROM x.literal
       OR e.result_acceptance_id IS DISTINCT FROM x.acceptance_id OR e.payload IS DISTINCT FROM expected THEN
        RAISE EXCEPTION 'Result event differs';
    END IF;
    PERFORM spine.check_fictional_result_sources(a);
    PERFORM spine.assert_fictional_attempt_time(a);
END $$;

CREATE OR REPLACE FUNCTION spine.check_inference_result_members(x spine.inference_stage_results) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE m spine.inference_terminal_meters; a spine.inference_attempts; s spine.inference_attempt_settlements;
        r spine.ai_runs; e spine.event_staging; expected jsonb; registered jsonb; failure text; projected jsonb;
BEGIN
    SELECT * INTO m FROM spine.inference_terminal_meters WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id;
    IF x.result_kind='usable' THEN
        PERFORM spine.check_inference_usable_result_members_v1(x); -- unchanged positive contract
    ELSIF x.result_kind='nonpositive' THEN
        a:=spine.lock_fictional_attempt(x.tenant_id,x.attempt_id,false);
        SELECT * INTO s FROM spine.inference_attempt_settlements WHERE tenant_id=x.tenant_id AND attempt_id=x.attempt_id;
        SELECT * INTO r FROM spine.ai_runs WHERE run_id=x.run_id;
        SELECT * INTO e FROM spine.event_staging WHERE tenant_id=x.tenant_id AND staging_id=x.staging_id;
        SELECT convert_from(manifest_bytes,'UTF8')::jsonb->'body' INTO registered
            FROM spine.inference_configurations WHERE scope_id=a.scope_id AND configuration_id=a.configuration_id;
        IF m.attempt_id IS NULL OR m.prompt_hash IS NULL OR m.metering->>'status'='unresolved'
           OR ROW(x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
              x.candidate_generation,x.routing_revision) IS DISTINCT FROM
              ROW(a.scope_id,a.card_id,a.pass_id,a.step,a.configuration_epoch,a.authorization_epoch,
                  a.candidate_generation,a.routing_revision)
           OR ROW(x.settlement_id,x.dispatch_id,x.request_id) IS DISTINCT FROM
              ROW(s.settlement_id,m.dispatch_id,m.request_id) OR x.literal<>'understand.abstained'
           OR x.identity_observation IS DISTINCT FROM m.identity_observation THEN
            RAISE EXCEPTION 'Nonpositive result binding differs'; END IF;
        failure:=coalesce(m.runner_diagnostic,CASE WHEN s.facts->>'outcome'='truncated' THEN 'truncated' ELSE s.facts->>'error_code' END);
        -- failure_kind is closed retained runner data, never arbitrary provider prose.
        expected:=jsonb_build_object('abstained',true,'cause',x.nonpositive_cause,'failure_kind',failure,
                                     '_prose_withheld',jsonb_build_array('detail'));
        IF r.run_id IS NULL OR ROW(r.tenant_id,r.card_id,r.understanding_pass_id,r.step,r.result_acceptance_id)
              IS DISTINCT FROM ROW(x.tenant_id,x.card_id,x.pass_id,x.step,x.acceptance_id)
           OR r.output IS DISTINCT FROM expected OR r.confidence IS NOT NULL
           OR r.provider IS DISTINCT FROM a.provider OR r.model_id IS DISTINCT FROM registered->>'requested_model_id'
           OR r.model_version IS DISTINCT FROM registered->>'requested_model_version'
           OR r.identity_projection_version<>1 OR r.model_served IS NOT NULL THEN
            RAISE EXCEPTION 'Nonpositive run differs'; END IF;
        expected:=jsonb_build_object('step',r.step,'ai_run_id',r.run_id::text,
            'model',jsonb_build_object('id',r.model_id,'version',r.model_version),'model_requested',r.model_id,
            'model_served',NULL,'_actor',jsonb_build_object('type','ai_run','ref',r.run_id::text),
            'identity_projection_version',1,'model_observation',x.identity_observation,
            'result_acceptance_id',x.acceptance_id::text,'cause',x.nonpositive_cause);
        IF e.staging_id IS NULL OR ROW(e.card_id,e.literal,e.result_acceptance_id)
             IS DISTINCT FROM ROW(x.card_id,x.literal,x.acceptance_id) OR e.payload IS DISTINCT FROM expected THEN
            RAISE EXCEPTION 'Nonpositive event differs'; END IF;
    ELSE RAISE EXCEPTION 'Result kind unavailable'; END IF;
    -- Legacy accepted results retain their original timestamp/contract. New
    -- protocol results consume only their exact immutable terminal reservation.
    IF m.attempt_id IS NOT NULL THEN
        SELECT * INTO r FROM spine.ai_runs WHERE run_id=x.run_id;
        projected:=m.metering-ARRAY['version','estimator','prompt_chars','answer_chars','status','invalid_usage_fields','overflow_usage_fields'];
        IF ROW(x.acceptance_id,x.run_id,x.staging_id) IS DISTINCT FROM ROW(m.acceptance_id,m.run_id,m.staging_id)
           OR r.created_at IS DISTINCT FROM m.logical_run_at OR r.prompt_hash IS DISTINCT FROM m.prompt_hash
           OR r.input_refs IS DISTINCT FROM (CASE WHEN x.step='u2' THEN m.source_refs||jsonb_build_array(
             'taxonomy:'||(SELECT basis->>'taxonomy_release' FROM spine.understanding_passes
               WHERE tenant_id=x.tenant_id AND card_id=x.card_id AND pass_id=x.pass_id)) ELSE m.source_refs END)
           OR r.source_refs IS DISTINCT FROM m.source_refs
           OR x.metering IS DISTINCT FROM projected
           OR coalesce(to_jsonb(r.tokens_in),'null'::jsonb) IS DISTINCT FROM projected->'tokens_in'
           OR coalesce(to_jsonb(r.tokens_out),'null'::jsonb) IS DISTINCT FROM projected->'tokens_out'
           OR coalesce(to_jsonb(r.latency_ms),'null'::jsonb) IS DISTINCT FROM projected->'latency_ms'
           OR to_jsonb(r.tokens_estimated) IS DISTINCT FROM projected->'tokens_estimated' THEN
            RAISE EXCEPTION 'Result does not consume its original terminal meter'; END IF;
    ELSIF x.result_kind='nonpositive' THEN RAISE EXCEPTION 'Nonpositive terminal meter is absent'; END IF;
END $$;

CREATE OR REPLACE FUNCTION spine.record_fictional_dispatch_phase(t uuid,i uuid,d uuid,r uuid,c uuid,
    h text,p integer,tls boolean,phase_name text) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; prior spine.inference_attempt_dispatches;
        actual_capture uuid; health spine.inference_attempt_health_admissions;
BEGIN
    IF d IS NULL OR r IS NULL OR c IS NULL OR h IS DISTINCT FROM '127.0.0.1'
       OR p IS NULL OR p NOT BETWEEN 1 AND 65535 OR tls IS NULL
       OR phase_name IS NULL OR phase_name NOT IN ('prepared','before_connect','before_request') THEN
        RAISE EXCEPTION 'Fictional dispatch phase shape unavailable';
    END IF;
    -- Source admission and sorted global locks are already owned by the caller.
    -- Rechecks take only locks held earlier in this same short owner.
    a:=spine.lock_fictional_attempt(t,i,true);
    IF EXISTS(SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i)
       OR EXISTS(SELECT 1 FROM spine.inference_attempt_probe_releases WHERE tenant_id=t AND attempt_id=i) THEN
        RAISE EXCEPTION 'Fictional attempt is already finished';
    END IF;
    SELECT capture_id INTO actual_capture FROM spine.understanding_passes
        WHERE tenant_id=t AND card_id=a.card_id AND pass_id=a.pass_id;
    IF actual_capture IS DISTINCT FROM c THEN RAISE EXCEPTION 'Fictional capture identity differs'; END IF;
    IF phase_name<>'prepared' THEN
        SELECT * INTO health FROM spine.inference_attempt_health_admissions WHERE tenant_id=t AND attempt_id=i;
        IF NOT FOUND OR health.decision NOT IN ('closed','probe') THEN
            RAISE EXCEPTION 'Fictional dispatch lacks health admission';
        END IF;
        PERFORM spine.revalidate_fictional_attempt_health(t,i);
    END IF;
    IF phase_name='prepared' THEN
        -- Conflict is refusal, never evidence to retry a connection or request.
        INSERT INTO spine.inference_attempt_dispatches
            (tenant_id,attempt_id,dispatch_id,request_id,capture_id,physical_host,physical_port,physical_tls)
            VALUES(t,i,d,r,c,h,p,tls);
    ELSE
        SELECT * INTO prior FROM spine.inference_attempt_dispatches WHERE tenant_id=t AND attempt_id=i;
        IF NOT FOUND OR ROW(prior.dispatch_id,prior.request_id,prior.capture_id,
              prior.physical_host,prior.physical_port,prior.physical_tls) IS DISTINCT FROM ROW(d,r,c,h,p,tls)
           OR NOT EXISTS(SELECT 1 FROM spine.inference_attempt_dispatch_phases
                         WHERE tenant_id=t AND attempt_id=i AND phase=CASE
                             WHEN phase_name='before_connect' THEN 'prepared' ELSE 'before_connect' END) THEN
            RAISE EXCEPTION 'Fictional dispatch predecessor differs';
        END IF;
    END IF;
    INSERT INTO spine.inference_attempt_dispatch_phases(tenant_id,attempt_id,phase) VALUES(t,i,phase_name);
    PERFORM spine.assert_fictional_attempt_time(a);
END $$;

CREATE OR REPLACE FUNCTION spine.store_fictional_ordered_terminal(t uuid,i uuid,s uuid,d uuid,q uuid,
    accept_id uuid,run_identity uuid,event_identity uuid,digest bytea,ident jsonb,echo text,meter jsonb,facts jsonb,observed jsonb)
RETURNS spine.inference_terminal_meters LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; prior spine.inference_terminal_meters; refs jsonb; old spine.inference_attempt_settlements;
BEGIN
    observed:=nullif(observed,'null'::jsonb);
    IF spine.inference_observer_snapshot_valid(observed,q) IS NOT TRUE THEN
        RAISE EXCEPTION 'Ordered terminal snapshot is unavailable'; END IF;
    IF s IS NULL OR d IS NULL OR q IS NULL OR accept_id IS NULL OR run_identity IS NULL OR event_identity IS NULL
       OR spine.inference_settlement_facts_valid(facts) IS NOT TRUE OR spine.terminal_meter_valid(meter,facts) IS NOT TRUE
       OR spine.inference_identity_projection_valid(ident) IS NOT TRUE THEN RAISE EXCEPTION 'Terminal shape unavailable'; END IF;
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO prior FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN
        IF prior.runner_diagnostic IS NOT NULL OR prior.observer_version<>2 OR prior.observer_snapshot IS DISTINCT FROM observed THEN
            RAISE EXCEPTION 'Ordered terminal retry differs'; END IF;
        SELECT * INTO old FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
        IF ROW(prior.settlement_id,prior.dispatch_id,prior.request_id,prior.acceptance_id,prior.run_id,prior.staging_id,
            prior.prompt_hash,prior.identity_observation,prior.requested_echo,prior.metering) IS DISTINCT FROM
           ROW(s,d,q,accept_id,run_identity,event_identity,digest,ident,echo,meter)
           OR old.settlement_id IS DISTINCT FROM s OR old.facts IS DISTINCT FROM facts THEN
            RAISE EXCEPTION 'Terminal retry identity or snapshot differs'; END IF;
        RETURN prior; -- no second settlement/health sample
    END IF;
    IF EXISTS(SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i) THEN
        RAISE EXCEPTION 'Historical terminal has no reconstructible meter'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs FROM spine.understanding_passes p,
      jsonb_array_elements(p.basis->'reports') WITH ORDINALITY v(item,ord)
      WHERE p.tenant_id=t AND p.card_id=a.card_id AND p.pass_id=a.pass_id;
    INSERT INTO spine.inference_terminal_meters(tenant_id,attempt_id,settlement_id,dispatch_id,request_id,
        acceptance_id,run_id,staging_id,prompt_hash,source_refs,identity_observation,requested_echo,metering,observer_version,observer_snapshot)
      VALUES(t,i,s,d,q,accept_id,run_identity,event_identity,digest,refs,ident,echo,meter,2,observed) RETURNING * INTO prior;
    PERFORM spine.settle_fictional_inference_attempt(t,i,s,facts); -- existing one health sampler, unchanged
    PERFORM spine.check_terminal_meter(t,i);
    RETURN prior;
END $$;
CREATE FUNCTION spine.store_fictional_diagnosed_terminal(t uuid,i uuid,s uuid,d uuid,q uuid,
    accept_id uuid,run_identity uuid,event_identity uuid,digest bytea,ident jsonb,echo text,meter jsonb,facts jsonb,observed jsonb,diagnostic text)
RETURNS spine.inference_terminal_meters LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; prior spine.inference_terminal_meters; refs jsonb; old spine.inference_attempt_settlements;
BEGIN
    observed:=nullif(observed,'null'::jsonb);
    IF spine.inference_observer_snapshot_valid(observed,q) IS NOT TRUE THEN
        RAISE EXCEPTION 'Ordered terminal snapshot is unavailable'; END IF;
    IF s IS NULL OR d IS NULL OR q IS NULL OR accept_id IS NULL OR run_identity IS NULL OR event_identity IS NULL
       OR spine.inference_settlement_facts_valid(facts) IS NOT TRUE OR spine.terminal_meter_valid(meter,facts) IS NOT TRUE
       OR spine.inference_identity_projection_valid(ident) IS NOT TRUE THEN RAISE EXCEPTION 'Terminal shape unavailable'; END IF;
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO prior FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN
        IF prior.runner_diagnostic IS DISTINCT FROM diagnostic OR prior.observer_version<>2 OR prior.observer_snapshot IS DISTINCT FROM observed THEN
            RAISE EXCEPTION 'Ordered terminal retry differs'; END IF;
        SELECT * INTO old FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
        IF ROW(prior.settlement_id,prior.dispatch_id,prior.request_id,prior.acceptance_id,prior.run_id,prior.staging_id,
            prior.prompt_hash,prior.identity_observation,prior.requested_echo,prior.metering) IS DISTINCT FROM
           ROW(s,d,q,accept_id,run_identity,event_identity,digest,ident,echo,meter)
           OR old.settlement_id IS DISTINCT FROM s OR old.facts IS DISTINCT FROM facts THEN
            RAISE EXCEPTION 'Terminal retry identity or snapshot differs'; END IF;
        RETURN prior; -- no second settlement/health sample
    END IF;
    IF EXISTS(SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i) THEN
        RAISE EXCEPTION 'Historical terminal has no reconstructible meter'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs FROM spine.understanding_passes p,
      jsonb_array_elements(p.basis->'reports') WITH ORDINALITY v(item,ord)
      WHERE p.tenant_id=t AND p.card_id=a.card_id AND p.pass_id=a.pass_id;
    INSERT INTO spine.inference_terminal_meters(tenant_id,attempt_id,settlement_id,dispatch_id,request_id,
        acceptance_id,run_id,staging_id,prompt_hash,source_refs,identity_observation,requested_echo,metering,observer_version,observer_snapshot,runner_diagnostic)
      VALUES(t,i,s,d,q,accept_id,run_identity,event_identity,digest,refs,ident,echo,meter,2,observed,diagnostic) RETURNING * INTO prior;
    PERFORM spine.settle_fictional_inference_attempt(t,i,s,facts); -- existing one health sampler, unchanged
    PERFORM spine.check_terminal_meter(t,i);
    RETURN prior;
END $$;
REVOKE ALL ON FUNCTION spine.store_fictional_diagnosed_terminal(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb,jsonb,text) FROM PUBLIC,spine_app;

ALTER TABLE spine.inference_stage_results DROP CONSTRAINT terminal_result_kind;
ALTER TABLE spine.inference_stage_results ADD CONSTRAINT terminal_result_kind CHECK(
    (result_kind='usable' AND nonpositive_cause IS NULL AND nonpositive_reason IS NULL)
    OR (result_kind='nonpositive' AND nonpositive_cause IS NOT NULL AND nonpositive_reason IS NOT NULL
        AND nonpositive_cause IN ('refusal','transport_error','first_progress','hard_timeout','invalid_output',
                                 'not_dispatched','qualification_unavailable','breaker_open')
        AND nonpositive_reason IN ('observed_terminal','identity_unavailable','current_binding_unavailable')));
CREATE OR REPLACE FUNCTION spine.fictional_terminal_disposition(t uuid,i uuid) RETURNS TABLE(cause text,reason text)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; m spine.inference_terminal_meters; f jsonb; outcome text;
BEGIN
    -- Read immutable discovery before ANY card/attempt locks. Current check uses
    -- the existing source X -> sorted global NOWAIT -> card/pass lock protocol.
    SELECT * INTO a FROM spine.inference_attempts WHERE tenant_id=t AND attempt_id=i;
    IF NOT FOUND THEN RAISE EXCEPTION 'Terminal attempt unavailable'; END IF;
    PERFORM spine.assert_fictional_attempt_scope(t,a.scope_id);
    SELECT * INTO m FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    SELECT facts INTO f FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
    IF m.attempt_id IS NULL OR f IS NULL THEN RAISE EXCEPTION 'Terminal projection basis unavailable'; END IF;
    outcome:=f->>'outcome';reason:='observed_terminal';
    IF outcome='not_dispatched' AND f->'call_started'='false'::jsonb
       AND EXISTS(SELECT 1 FROM spine.inference_attempt_health_admissions WHERE tenant_id=t AND attempt_id=i AND decision='breaker_open') THEN
        cause:='breaker_open';
    ELSIF outcome IN ('refusal','transport_error','first_progress','hard_timeout','invalid_output',
                   'not_dispatched','qualification_unavailable') THEN cause:=outcome;
    ELSIF outcome='truncated' THEN cause:='transport_error';
    ELSIF outcome IN ('completed_valid','model_declined_valid') THEN
        IF m.requested_echo<>'consistent_unverified' THEN
            cause:='qualification_unavailable';reason:='identity_unavailable';
        ELSE
            BEGIN
                PERFORM spine.check_fictional_attempt_qualification(a);
                PERFORM spine.assert_fictional_attempt_time(a);
            EXCEPTION WHEN SQLSTATE 'PQL01' THEN
                -- Only the existing fixed binding refusal. Busy/NOWAIT, driver,
                -- timeout and permission errors are NOT transformed into this fact.
                cause:='qualification_unavailable';reason:='current_binding_unavailable';
            END;
        END IF;
    END IF;
    -- Local/control/cleanup faults remain local recovery work. No invented
    -- transport_error, spend_ceiling or qualification verdict for those cases.
    IF cause IS NULL THEN RAISE EXCEPTION 'No nonpositive stage disposition is established'; END IF;
    RETURN NEXT;
END $$;
COMMIT;
