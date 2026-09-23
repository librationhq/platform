-- Prospective additive terminal accounting after the exact acceptance schema.
-- No numbered migration, historical backfill, price/cap change or production grant.
BEGIN;
CREATE TABLE spine.inference_terminal_meters (
    tenant_id uuid NOT NULL,attempt_id uuid NOT NULL,settlement_id uuid NOT NULL UNIQUE,
    acceptance_id uuid NOT NULL UNIQUE,run_id uuid NOT NULL UNIQUE,staging_id uuid NOT NULL UNIQUE,
    dispatch_id uuid NOT NULL,request_id uuid NOT NULL,
    logical_run_at timestamptz NOT NULL,
    prompt_hash bytea CHECK(prompt_hash IS NULL OR octet_length(prompt_hash)=32),
    source_refs jsonb NOT NULL,identity_observation jsonb NOT NULL,requested_echo text NOT NULL
      CHECK(requested_echo IN ('not_observed','incomplete','conflicting','mismatch','consistent_unverified')),
    metering jsonb NOT NULL,
    PRIMARY KEY(tenant_id,attempt_id),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_attempts,
    FOREIGN KEY(settlement_id) REFERENCES spine.inference_attempt_settlements(settlement_id)
      DEFERRABLE INITIALLY DEFERRED
);
COMMENT ON TABLE spine.inference_terminal_meters IS
'Protocol1 terminal basis, same transaction as one terminal settlement/health sample. Logical run attribution is the first terminal transaction timestamp, never late projection arrival. Existing histories have no inferred meter. Not priced spend or dispatch evidence.';
ALTER TABLE spine.inference_stage_results ADD COLUMN result_kind text NOT NULL DEFAULT 'usable'
    CHECK(result_kind IN ('usable','nonpositive'));

CREATE FUNCTION spine.terminal_meter_valid(m jsonb,f jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE k text; src text; n numeric; chars numeric; expected numeric; transport boolean;
BEGIN
    IF jsonb_typeof(m) IS DISTINCT FROM 'object' OR octet_length(m::text)>4096
       OR (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(m) key) IS DISTINCT FROM ARRAY[
         'answer_chars','estimator','invalid_usage_fields','latency_ms','overflow_usage_fields','prompt_chars','status','tokens_estimated',
         'tokens_in','tokens_in_source','tokens_out','tokens_out_source','version']
       OR m->'version' IS DISTINCT FROM '1'::jsonb
       OR m->>'estimator' IS DISTINCT FROM 'observed_char_floor_v1'
       OR m->'latency_ms' IS DISTINCT FROM f->'latency_ms' THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['prompt_chars','answer_chars','tokens_in','tokens_out'] LOOP
        IF m->k='null'::jsonb THEN CONTINUE; END IF;
        IF jsonb_typeof(m->k) IS DISTINCT FROM 'number' THEN RETURN false; END IF;
        n:=(m->>k)::numeric;
        IF n<>trunc(n) OR n<0 OR n>9223372036854775807 THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['invalid_usage_fields','overflow_usage_fields'] LOOP
        IF m->k NOT IN ('[]'::jsonb,'["tokens_in"]'::jsonb,'["tokens_out"]'::jsonb,
                        '["tokens_in","tokens_out"]'::jsonb) THEN RETURN false; END IF;
    END LOOP;
    transport:=f->'transport_started'='true'::jsonb;
    IF NOT transport AND (m->'invalid_usage_fields'<>'[]'::jsonb OR m->'overflow_usage_fields'<>'[]'::jsonb
       OR (m->'answer_chars'<>'null'::jsonb AND m->'answer_chars'<>'0'::jsonb)) THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out'] LOOP
        src:=m->>(k||'_source');
        IF jsonb_typeof(m->(k||'_source')) IS DISTINCT FROM 'string'
           OR src NOT IN ('reported','estimated','unresolved','not_called') THEN RETURN false; END IF;
        IF NOT transport THEN
            IF src<>'not_called' OR m->k IS DISTINCT FROM 'null'::jsonb
               OR f->k IS DISTINCT FROM 'null'::jsonb THEN RETURN false; END IF;
        ELSIF f->k<>'null'::jsonb THEN
            IF m->k IS DISTINCT FROM f->k OR src IS DISTINCT FROM f->>(k||'_source') THEN RETURN false; END IF;
        ELSE
            chars:=(m->>(CASE WHEN k='tokens_in' THEN 'prompt_chars' ELSE 'answer_chars' END))::numeric;
            IF chars IS NULL THEN
                IF src<>'unresolved' OR m->k IS DISTINCT FROM 'null'::jsonb THEN RETURN false; END IF;
            ELSE
                expected:=floor(chars/4);
                IF k='tokens_in' THEN expected:=greatest(1,expected); END IF;
                IF src<>'estimated' OR m->k IS DISTINCT FROM to_jsonb(expected) THEN RETURN false; END IF;
            END IF;
        END IF;
    END LOOP;
    RETURN m->'tokens_estimated' IS NOT DISTINCT FROM to_jsonb(
        m->>'tokens_in_source'='estimated' OR m->>'tokens_out_source'='estimated')
      AND m->>'status' IS NOT DISTINCT FROM CASE WHEN NOT transport THEN 'not_called'
        WHEN m->>'tokens_in_source'='unresolved' OR m->>'tokens_out_source'='unresolved' THEN 'unresolved'
        ELSE 'resolved' END;
END $$;

CREATE FUNCTION spine.set_terminal_meter_birth() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog AS $$
BEGIN
    NEW.logical_run_at:=transaction_timestamp();
    RETURN NEW;
END $$;
CREATE TRIGGER terminal_meter_birth BEFORE INSERT ON spine.inference_terminal_meters
    FOR EACH ROW EXECUTE FUNCTION spine.set_terminal_meter_birth();
ALTER TABLE spine.inference_terminal_meters ENABLE ALWAYS TRIGGER terminal_meter_birth;

CREATE FUNCTION spine.check_terminal_meter(t uuid,i uuid) RETURNS void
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
    IF s.facts->'transport_started'='false'::jsonb AND
       (m.identity_observation->'identity_count'<>'0'::jsonb
        OR m.identity_observation->'invalid_identity_count'<>'0'::jsonb
        OR m.identity_observation->'empty_identity_count'<>'0'::jsonb
        OR m.identity_observation->'identity_overflow'<>'false'::jsonb) THEN
        RAISE EXCEPTION 'No-transport meter has contradictory observed facts'; END IF;
    SELECT * INTO d FROM spine.inference_attempt_dispatches WHERE tenant_id=t AND attempt_id=i;
    IF d.attempt_id IS NULL OR ROW(d.dispatch_id,d.request_id) IS DISTINCT FROM ROW(m.dispatch_id,m.request_id)
       OR a.step<>'u1' OR cardinality(a.dependency_run_ids)<>0 THEN
        RAISE EXCEPTION 'Terminal request identity differs'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs FROM spine.understanding_passes p,
      jsonb_array_elements(p.basis->'reports') WITH ORDINALITY v(item,ord)
      WHERE p.tenant_id=t AND p.card_id=a.card_id AND p.pass_id=a.pass_id;
    IF refs IS NULL OR m.source_refs IS DISTINCT FROM refs THEN RAISE EXCEPTION 'Terminal source identity differs'; END IF;
END $$;
CREATE FUNCTION spine.require_terminal_meter() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    PERFORM spine.check_terminal_meter(NEW.tenant_id,NEW.attempt_id);
    RETURN NULL;
END $$;
-- INSERT-only constraints apply to new terminals; no scan/backfill of old rows.
CREATE CONSTRAINT TRIGGER terminal_meter_complete AFTER INSERT ON spine.inference_attempt_settlements
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_terminal_meter();
CREATE CONSTRAINT TRIGGER terminal_settlement_complete AFTER INSERT ON spine.inference_terminal_meters
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_terminal_meter();
ALTER TABLE spine.inference_attempt_settlements ENABLE ALWAYS TRIGGER terminal_meter_complete;
ALTER TABLE spine.inference_terminal_meters ENABLE ALWAYS TRIGGER terminal_settlement_complete;

CREATE FUNCTION spine.store_fictional_terminal_meter(t uuid,i uuid,s uuid,d uuid,q uuid,
    accept_id uuid,run_identity uuid,event_identity uuid,digest bytea,ident jsonb,echo text,meter jsonb,facts jsonb)
RETURNS spine.inference_terminal_meters LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; prior spine.inference_terminal_meters; refs jsonb; old spine.inference_attempt_settlements;
BEGIN
    IF s IS NULL OR d IS NULL OR q IS NULL OR accept_id IS NULL OR run_identity IS NULL OR event_identity IS NULL
       OR spine.inference_settlement_facts_valid(facts) IS NOT TRUE OR spine.terminal_meter_valid(meter,facts) IS NOT TRUE
       OR spine.inference_identity_projection_valid(ident) IS NOT TRUE THEN RAISE EXCEPTION 'Terminal shape unavailable'; END IF;
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO prior FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN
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
        acceptance_id,run_id,staging_id,prompt_hash,source_refs,identity_observation,requested_echo,metering)
      VALUES(t,i,s,d,q,accept_id,run_identity,event_identity,digest,refs,ident,echo,meter) RETURNING * INTO prior;
    PERFORM spine.settle_fictional_inference_attempt(t,i,s,facts); -- existing one health sampler, unchanged
    PERFORM spine.check_terminal_meter(t,i);
    RETURN prior;
END $$;

-- Exact predecessor positive guard, retained separately without relaxed OR paths.
CREATE FUNCTION spine.check_inference_usable_result_members_v1(x spine.inference_stage_results) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; s spine.inference_attempt_settlements;
        r spine.ai_runs; e spine.event_staging; d spine.inference_attempt_dispatches;
        expected jsonb; refs jsonb; registered jsonb; k text; n numeric;
BEGIN
    a:=spine.lock_fictional_attempt(x.tenant_id,x.attempt_id,true);
    IF ROW(x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
           x.candidate_generation,x.routing_revision) IS DISTINCT FROM
       ROW(a.scope_id,a.card_id,a.pass_id,a.step,a.configuration_epoch,a.authorization_epoch,
           a.candidate_generation,a.routing_revision) OR a.step<>'u1' OR cardinality(a.dependency_run_ids)<>0 THEN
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
    IF r.source_refs IS DISTINCT FROM refs OR r.input_refs IS DISTINCT FROM refs THEN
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


ALTER TABLE spine.inference_stage_results ADD COLUMN nonpositive_cause text,
    ADD COLUMN nonpositive_reason text,
    ADD CONSTRAINT terminal_result_kind CHECK(
      (result_kind='usable' AND nonpositive_cause IS NULL AND nonpositive_reason IS NULL)
      OR (result_kind='nonpositive' AND nonpositive_cause IS NOT NULL AND nonpositive_reason IS NOT NULL AND nonpositive_cause IN
          ('refusal','transport_error','first_progress','hard_timeout','invalid_output','not_dispatched','qualification_unavailable')
          AND nonpositive_reason IN ('observed_terminal','identity_unavailable','current_binding_unavailable')));

CREATE FUNCTION spine.check_fictional_attempt_qualification(a spine.inference_attempts)
RETURNS TABLE(not_before_ms numeric,expires_at_ms numeric)
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE q record; actual_revision bigint; actual_route bigint; validity jsonb; before_ms numeric; expires_ms numeric;
BEGIN
    PERFORM spine.assert_fictional_attempt_scope(a.tenant_id,a.scope_id);
        actual_revision:=spine.lock_fictional_inference_current(a.scope_id,ARRAY[a.step]);
        SELECT ch.configuration_id,ch.configuration_epoch,qh.qualification_id,qh.authorization_epoch,
               qh.candidate_generation,qh.state,c.stage,c.routing_id,c.manifest_bytes,qf.envelope_bytes,
               qf.configuration_id AS qualified_configuration,r.provider
          INTO q FROM spine.inference_configuration_heads ch
          JOIN spine.inference_configurations c ON c.scope_id=ch.scope_id AND c.configuration_id=ch.configuration_id
          JOIN spine.inference_qualification_heads qh ON qh.scope_id=ch.scope_id AND qh.qualification_id=ch.qualification_id
          JOIN spine.inference_qualifications qf ON qf.scope_id=qh.scope_id AND qf.qualification_id=qh.qualification_id
             AND qf.candidate_generation=qh.candidate_generation
          JOIN spine.ai_model_routing r ON r.routing_id=c.routing_id
          WHERE ch.scope_id=a.scope_id AND ch.stage=a.step;
        IF NOT FOUND OR q.state<>'active' OR q.stage<>a.step
           OR ROW(q.configuration_id,q.configuration_epoch,q.qualification_id,q.authorization_epoch,q.candidate_generation,
                  q.routing_id,q.provider,actual_revision)
              IS DISTINCT FROM ROW(a.configuration_id,a.configuration_epoch,a.qualification_id,a.authorization_epoch,
                  a.candidate_generation,a.routing_id,a.provider,a.routing_revision)
           OR q.qualified_configuration<>a.configuration_id
           OR encode(sha256(convert_to('libration/inference-backend-candidate/v1','UTF8')||decode('00','hex')||q.manifest_bytes),'hex')
              <>a.effective_manifest_commitment THEN
            RAISE EXCEPTION 'Fictional attempt current binding unavailable' USING ERRCODE='PQL01';
        END IF;
        SELECT routing_id INTO actual_route FROM spine.ai_model_routing
          WHERE authority='FOUNDER_RATIFIED' AND rank=0 AND (step=a.step OR step IS NULL)
          ORDER BY (step IS NULL),ratified_at DESC,routing_id DESC LIMIT 1;
        IF actual_route IS DISTINCT FROM a.routing_id THEN RAISE EXCEPTION 'Fictional attempt route unavailable' USING ERRCODE='PQL01'; END IF;
        -- Python validates the complete canonical candidate before admission/revalidation.
        -- This SQL boundary independently refuses invalid or expired stored time fields.
        BEGIN
            validity:=convert_from(q.envelope_bytes,'UTF8')::jsonb;
            IF jsonb_typeof(validity#>'{body,payload,not_before_ms}') IS DISTINCT FROM 'number'
               OR jsonb_typeof(validity#>'{body,payload,expires_at_ms}') IS DISTINCT FROM 'number' THEN
                RAISE EXCEPTION 'Fictional attempt validity unavailable' USING ERRCODE='PQL01';
            END IF;
            before_ms:=(validity#>>'{body,payload,not_before_ms}')::numeric;
            expires_ms:=(validity#>>'{body,payload,expires_at_ms}')::numeric;
        EXCEPTION WHEN invalid_text_representation OR character_not_in_repertoire OR numeric_value_out_of_range THEN
            RAISE EXCEPTION 'Fictional attempt validity unavailable' USING ERRCODE='PQL01';
        END;
    not_before_ms:=before_ms;expires_at_ms:=expires_ms;
    RETURN NEXT;
END $$;

CREATE OR REPLACE FUNCTION spine.check_fictional_attempt_binding(a spine.inference_attempts, require_current boolean)
RETURNS void LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE h record; p record; before_ms numeric; expires_ms numeric; checked_ms numeric; deps text[];
BEGIN
    PERFORM spine.assert_fictional_attempt_scope(a.tenant_id,a.scope_id);
    IF require_current THEN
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
CREATE OR REPLACE FUNCTION spine.assert_fictional_attempt_time(a spine.inference_attempts) RETURNS void
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE b jsonb; first_ms numeric; last_ms numeric; now_ms numeric;
BEGIN
    SELECT convert_from(envelope_bytes,'UTF8')::jsonb INTO b FROM spine.inference_qualifications
      WHERE scope_id=a.scope_id AND qualification_id=a.qualification_id AND candidate_generation=a.candidate_generation;
    IF NOT FOUND OR jsonb_typeof(b#>'{body,payload,not_before_ms}') IS DISTINCT FROM 'number'
       OR jsonb_typeof(b#>'{body,payload,expires_at_ms}') IS DISTINCT FROM 'number' THEN
        RAISE EXCEPTION 'Fictional attempt validity unavailable' USING ERRCODE='PQL01';
    END IF;
    first_ms:=(b#>>'{body,payload,not_before_ms}')::numeric;
    last_ms:=(b#>>'{body,payload,expires_at_ms}')::numeric;
    now_ms:=floor(extract(epoch FROM clock_timestamp())*1000);
    IF first_ms<>trunc(first_ms) OR last_ms<>trunc(last_ms) OR first_ms<0 OR last_ms>9223372036854775807
       OR NOT(first_ms<=now_ms AND now_ms<last_ms) THEN
        RAISE EXCEPTION 'Fictional attempt qualification expired or unavailable' USING ERRCODE='PQL01';
    END IF;
END $$;

CREATE FUNCTION spine.fictional_terminal_disposition(t uuid,i uuid) RETURNS TABLE(cause text,reason text)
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
    IF outcome IN ('refusal','transport_error','first_progress','hard_timeout','invalid_output',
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
        failure:=CASE WHEN s.facts->>'outcome'='truncated' THEN 'truncated' ELSE s.facts->>'error_code' END;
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
           OR r.input_refs IS DISTINCT FROM m.source_refs OR r.source_refs IS DISTINCT FROM m.source_refs
           OR x.metering IS DISTINCT FROM projected
           OR coalesce(to_jsonb(r.tokens_in),'null'::jsonb) IS DISTINCT FROM projected->'tokens_in'
           OR coalesce(to_jsonb(r.tokens_out),'null'::jsonb) IS DISTINCT FROM projected->'tokens_out'
           OR coalesce(to_jsonb(r.latency_ms),'null'::jsonb) IS DISTINCT FROM projected->'latency_ms'
           OR to_jsonb(r.tokens_estimated) IS DISTINCT FROM projected->'tokens_estimated' THEN
            RAISE EXCEPTION 'Result does not consume its original terminal meter'; END IF;
    ELSIF x.result_kind='nonpositive' THEN RAISE EXCEPTION 'Nonpositive terminal meter is absent'; END IF;
END $$;

CREATE OR REPLACE FUNCTION spine.store_fictional_stage_result(t uuid,i uuid,s uuid,d uuid,q uuid,
    a uuid,r uuid,e uuid,l text,ident jsonb,meter jsonb) RETURNS spine.inference_stage_results
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE attempt spine.inference_attempts; x spine.inference_stage_results;
BEGIN
    IF a IS NULL OR r IS NULL OR e IS NULL THEN RAISE EXCEPTION 'Result identity is missing'; END IF;
    attempt:=spine.lock_fictional_attempt(t,i,true);
    x.tenant_id:=t;x.attempt_id:=i;x.acceptance_id:=a;x.run_id:=r;x.staging_id:=e;x.settlement_id:=s;
    x.dispatch_id:=d;x.request_id:=q;x.scope_id:=attempt.scope_id;x.card_id:=attempt.card_id;
    x.pass_id:=attempt.pass_id;x.step:=attempt.step;x.configuration_epoch:=attempt.configuration_epoch;
    x.authorization_epoch:=attempt.authorization_epoch;x.candidate_generation:=attempt.candidate_generation;
    x.routing_revision:=attempt.routing_revision;x.literal:=l;x.identity_observation:=ident;x.metering:=meter;
    x.result_kind:='usable';
    PERFORM spine.check_inference_result_members(x);
    INSERT INTO spine.inference_stage_results(tenant_id,attempt_id,acceptance_id,run_id,staging_id,settlement_id,
        dispatch_id,request_id,scope_id,card_id,pass_id,step,configuration_epoch,authorization_epoch,
        candidate_generation,routing_revision,literal,identity_observation,metering)
        VALUES(t,i,a,r,e,s,d,q,x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
               x.candidate_generation,x.routing_revision,l,ident,meter) RETURNING * INTO x;
    RETURN x;
END $$;

CREATE FUNCTION spine.store_fictional_nonpositive_result(t uuid,i uuid) RETURNS spine.inference_stage_results
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; m spine.inference_terminal_meters; x spine.inference_stage_results; disposition record;
BEGIN
    SELECT * INTO disposition FROM spine.fictional_terminal_disposition(t,i); -- globals before card locks
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO m FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    x.tenant_id:=t;x.attempt_id:=i;x.acceptance_id:=m.acceptance_id;x.run_id:=m.run_id;x.staging_id:=m.staging_id;
    x.settlement_id:=m.settlement_id;x.dispatch_id:=m.dispatch_id;x.request_id:=m.request_id;
    x.scope_id:=a.scope_id;x.card_id:=a.card_id;x.pass_id:=a.pass_id;x.step:=a.step;
    x.configuration_epoch:=a.configuration_epoch;x.authorization_epoch:=a.authorization_epoch;
    x.candidate_generation:=a.candidate_generation;x.routing_revision:=a.routing_revision;
    x.literal:='understand.abstained';x.identity_observation:=m.identity_observation;
    x.metering:=m.metering-ARRAY['version','estimator','prompt_chars','answer_chars','status','invalid_usage_fields','overflow_usage_fields'];
    x.result_kind:='nonpositive';x.nonpositive_cause:=disposition.cause;x.nonpositive_reason:=disposition.reason;
    PERFORM spine.check_inference_result_members(x);
    INSERT INTO spine.inference_stage_results(tenant_id,attempt_id,acceptance_id,run_id,staging_id,settlement_id,
       dispatch_id,request_id,scope_id,card_id,pass_id,step,configuration_epoch,authorization_epoch,
       candidate_generation,routing_revision,literal,identity_observation,metering,result_kind,nonpositive_cause,nonpositive_reason)
      VALUES(t,i,x.acceptance_id,x.run_id,x.staging_id,x.settlement_id,x.dispatch_id,x.request_id,x.scope_id,x.card_id,
       x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,x.candidate_generation,x.routing_revision,x.literal,
       x.identity_observation,x.metering,x.result_kind,x.nonpositive_cause,x.nonpositive_reason) RETURNING * INTO x;
    RETURN x;
END $$;

CREATE TRIGGER terminal_meter_history BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_terminal_meters
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt_history();
CREATE TRIGGER terminal_meter_no_truncate BEFORE TRUNCATE ON spine.inference_terminal_meters
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.inference_terminal_meters ENABLE ALWAYS TRIGGER terminal_meter_history;
ALTER TABLE spine.inference_terminal_meters ENABLE ALWAYS TRIGGER terminal_meter_no_truncate;
ALTER TABLE spine.inference_terminal_meters ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.inference_terminal_meters FORCE ROW LEVEL SECURITY;
CREATE POLICY terminal_meter_tenant ON spine.inference_terminal_meters
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.inference_terminal_meters FROM PUBLIC,spine_app;
REVOKE ALL ON FUNCTION spine.terminal_meter_valid(jsonb,jsonb),spine.set_terminal_meter_birth(),
    spine.check_terminal_meter(uuid,uuid),spine.require_terminal_meter(),
    spine.store_fictional_terminal_meter(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb),
    spine.check_inference_usable_result_members_v1(spine.inference_stage_results),
    spine.fictional_terminal_disposition(uuid,uuid),spine.store_fictional_nonpositive_result(uuid,uuid),
    spine.check_fictional_attempt_qualification(spine.inference_attempts)
    FROM PUBLIC,spine_app;
COMMIT;
