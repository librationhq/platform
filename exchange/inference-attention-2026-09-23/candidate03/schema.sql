-- Unselected Q5 evidence preparation, after whole-pass source-v6.
-- Fictional scope only; no numbered migration, historical backfill or app grant.
BEGIN;

CREATE TABLE spine.inference_pass_queue_basis (
    tenant_id uuid NOT NULL, card_id uuid NOT NULL, pass_id uuid NOT NULL,
    conclusion_id uuid NOT NULL UNIQUE, basis jsonb NOT NULL,
    recorded_gated_at_u1 boolean NOT NULL, source_created_at timestamptz NOT NULL,
    PRIMARY KEY(tenant_id,card_id,pass_id),
    FOREIGN KEY(tenant_id,card_id,pass_id) REFERENCES spine.understanding_pass_conclusions,
    FOREIGN KEY(conclusion_id) REFERENCES spine.understanding_pass_conclusions(staging_id)
);
CREATE TABLE spine.inference_observation_publications (
    tenant_id uuid NOT NULL, observation_id uuid NOT NULL,
    attempt_id uuid NOT NULL, settlement_id uuid NOT NULL, run_id uuid NOT NULL,
    card_id uuid NOT NULL, pass_id uuid NOT NULL,
    staging_id uuid NOT NULL UNIQUE CHECK(staging_id=observation_id),
    staging_seq bigint NOT NULL, source_recorded_at timestamptz NOT NULL,
    PRIMARY KEY(tenant_id,observation_id),
    FOREIGN KEY(tenant_id,observation_id) REFERENCES spine.inference_attempt_observations,
    FOREIGN KEY(tenant_id,card_id,pass_id) REFERENCES spine.understanding_passes
    -- No FK to erasable staging. Existing fold outcomes remain the sole receipt.
);

CREATE FUNCTION spine.lock_fictional_queue_pass(t uuid,c uuid,p uuid,s uuid) RETURNS void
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
    IF EXISTS(SELECT 1 FROM spine.inference_attempts WHERE tenant_id=t AND card_id=c AND pass_id=p AND scope_id<>s) THEN
        RAISE EXCEPTION 'Queue scope differs' USING ERRCODE='PIQ01'; END IF;
END $$;

CREATE FUNCTION spine.check_historical_queue_run(t uuid,c uuid,p uuid,s uuid,i uuid) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE r spine.ai_runs; x spine.inference_stage_results; a spine.inference_attempts;
        m spine.inference_terminal_meters; f spine.inference_attempt_settlements;
        captured spine.understanding_passes; refs jsonb; dependencies uuid[]; wanted text[];
BEGIN
    -- Caller already holds the historical card/pass fence. Never call the
    -- current-use guard: withdrawal, supersession and human ownership are not
    -- permission to rewrite the original accepted membership.
    SELECT * INTO captured FROM spine.understanding_passes
        WHERE tenant_id=t AND card_id=c AND pass_id=p;
    SELECT * INTO r FROM spine.ai_runs WHERE tenant_id=t AND card_id=c
        AND understanding_pass_id=p AND run_id=i;
    IF captured.pass_id IS NULL OR r.run_id IS NULL THEN
        RAISE EXCEPTION 'Queue historical run is unavailable' USING ERRCODE='PIQ01'; END IF;
    SELECT jsonb_agg('report:'||(item->>0) ORDER BY ord) INTO refs
        FROM jsonb_array_elements(captured.basis->'reports') WITH ORDINALITY q(item,ord);
    IF r.source_refs IS DISTINCT FROM refs OR r.input_refs IS DISTINCT FROM
       (CASE WHEN r.step='u2' THEN refs||jsonb_build_array('taxonomy:'||(captured.basis->>'taxonomy_release')) ELSE refs END) THEN
        RAISE EXCEPTION 'Queue historical ancestry differs' USING ERRCODE='PIQ01'; END IF;
    IF r.step='u5' THEN
        -- Exact existing structural contract, including its actual event.
        IF r.result_acceptance_id IS NOT NULL OR r.identity_projection_version<>0
           OR r.output IS DISTINCT FROM jsonb_build_object('abstained',true,'cause','not_dispatched',
               'failure_kind','no_recall_producer','_prose_withheld',jsonb_build_array('detail'))
           OR r.confidence IS NOT NULL OR r.tokens_in IS NOT NULL OR r.tokens_out IS NOT NULL
           OR r.latency_ms IS NOT NULL OR r.tokens_estimated OR r.model_served IS NOT NULL
           OR (SELECT count(*) FROM spine.ai_runs WHERE tenant_id=t AND card_id=c
               AND understanding_pass_id=p AND step='u5')<>1
           OR EXISTS(SELECT 1 FROM spine.inference_attempts WHERE tenant_id=t AND card_id=c AND pass_id=p AND step='u5') THEN
            RAISE EXCEPTION 'Queue structural U5 identity differs' USING ERRCODE='PIQ01'; END IF;
        IF NOT EXISTS(SELECT 1 FROM spine.event_staging e WHERE e.tenant_id=t AND e.card_id=c
            AND e.literal='understand.abstained' AND e.payload->>'ai_run_id'=r.run_id::text
            AND e.payload->>'step'='u5' AND e.payload->>'cause'='not_dispatched' AND NOT e.folded
            AND e.payload->'_actor'=jsonb_build_object('type','ai_run','ref',r.run_id::text)
            AND NOT EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
                WHERE o.tenant_id=t AND o.staging_id=e.staging_id))
           AND NOT EXISTS(SELECT 1 FROM spine.events e WHERE e.tenant_id=t AND e.card_id=c
            AND e.literal='understand.abstained' AND e.payload->>'ai_run_id'=r.run_id::text
            AND e.payload->>'step'='u5' AND e.payload->>'cause'='not_dispatched'
            AND e.actor_type='ai_run' AND e.actor_ref=r.run_id::text) THEN
            RAISE EXCEPTION 'Queue structural U5 event unavailable' USING ERRCODE='PIQ01'; END IF;
        RETURN;
    END IF;
    SELECT * INTO x FROM spine.inference_stage_results
        WHERE tenant_id=t AND card_id=c AND pass_id=p AND step=r.step
          AND run_id=r.run_id AND acceptance_id=r.result_acceptance_id;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Queue run lacks accepted stage membership' USING ERRCODE='PIQ01'; END IF;
    a:=spine.lock_fictional_attempt(t,x.attempt_id,false);
    SELECT * INTO m FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=a.attempt_id;
    SELECT * INTO f FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=a.attempt_id;
    IF ROW(a.scope_id,a.card_id,a.pass_id,a.pass_generation,a.step)
          IS DISTINCT FROM ROW(s,c,p,captured.generation,r.step)
       OR ROW(x.scope_id,x.card_id,x.pass_id,x.step,x.configuration_epoch,x.authorization_epoch,
              x.candidate_generation,x.routing_revision) IS DISTINCT FROM
          ROW(a.scope_id,a.card_id,a.pass_id,a.step,a.configuration_epoch,a.authorization_epoch,
              a.candidate_generation,a.routing_revision)
       OR m.attempt_id IS NULL OR f.settlement_id IS NULL
       OR ROW(x.acceptance_id,x.run_id,x.staging_id,x.settlement_id,x.dispatch_id,x.request_id)
          IS DISTINCT FROM ROW(m.acceptance_id,m.run_id,m.staging_id,m.settlement_id,m.dispatch_id,m.request_id)
       OR f.settlement_id IS DISTINCT FROM x.settlement_id
       OR r.identity_projection_version<>1 OR r.model_served IS NOT NULL
       OR r.created_at IS DISTINCT FROM m.logical_run_at OR r.prompt_hash IS DISTINCT FROM m.prompt_hash
       OR r.source_refs IS DISTINCT FROM m.source_refs THEN
        RAISE EXCEPTION 'Queue immutable stage membership differs' USING ERRCODE='PIQ01'; END IF;
    -- Result/run/terminal association is immutable and its deferred birth guard
    -- validated model, meter and event members. No current raw source is needed
    -- after lawful cleanup. Check the disposition consumed here explicitly.
    IF x.result_kind='usable' THEN
        IF f.facts->>'outcome' NOT IN ('completed_valid','model_declined_valid')
           OR x.literal IS DISTINCT FROM (CASE WHEN f.facts->>'outcome'='model_declined_valid'
                THEN 'understand.abstained' ELSE 'understand.step_completed' END)
           OR (f.facts->>'outcome'='model_declined_valid' AND
               (r.output->'abstained' IS DISTINCT FROM 'true'::jsonb OR r.output->>'cause' IS DISTINCT FROM 'low_confidence'))
           OR (f.facts->>'outcome'='completed_valid' AND r.output->'abstained'='true'::jsonb) THEN
            RAISE EXCEPTION 'Queue usable disposition differs' USING ERRCODE='PIQ01'; END IF;
    ELSIF x.result_kind='nonpositive' THEN
        IF x.literal IS DISTINCT FROM 'understand.abstained'
           OR r.output->'abstained' IS DISTINCT FROM 'true'::jsonb
           OR r.output->>'cause' IS DISTINCT FROM x.nonpositive_cause THEN
            RAISE EXCEPTION 'Queue nonpositive disposition differs' USING ERRCODE='PIQ01'; END IF;
    ELSE RAISE EXCEPTION 'Queue result kind unavailable' USING ERRCODE='PIQ01'; END IF;
    wanted:=CASE WHEN a.step='u1' THEN '{}'::text[] WHEN a.step IN ('u2','u3','u4')
        THEN ARRAY['u1'] ELSE ARRAY['u1','u2','u3','u4','u5'] END;
    SELECT coalesce(array_agg(run_id ORDER BY run_id),'{}'::uuid[]) INTO dependencies
        FROM spine.ai_runs WHERE tenant_id=t AND card_id=c AND understanding_pass_id=p AND step=ANY(wanted);
    IF cardinality(dependencies)<>cardinality(wanted)
       OR (SELECT coalesce(array_agg(v ORDER BY v),'{}'::uuid[]) FROM unnest(a.dependency_run_ids) v)
            IS DISTINCT FROM dependencies THEN
        RAISE EXCEPTION 'Queue historical dependency identities differ' USING ERRCODE='PIQ01'; END IF;
END $$;

CREATE FUNCTION spine.read_fictional_pass_queue_basis(t uuid,c uuid,p uuid,s uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE r record; a record; f jsonb; cause_value text; gate_value boolean;
        causes text[]:='{}'; degraded text[]:='{}'; unresolved uuid[]:='{}';
        run_evidence jsonb:='[]'; attempt_evidence jsonb:='[]'; seen_steps text[]:='{}';
        allowed text[]:=ARRAY['breaker_open','card_deadline','first_progress','hard_timeout','invalid_output',
                             'low_confidence','not_dispatched','qualification_unavailable','refusal','spend_ceiling','transport_error'];
BEGIN
    PERFORM spine.lock_fictional_queue_pass(t,c,p,s);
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

CREATE FUNCTION spine.retain_fictional_pass_queue_basis(t uuid,c uuid,p uuid,s uuid,e uuid)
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
    INSERT INTO spine.inference_pass_queue_basis VALUES(t,c,p,e,b,(raw.payload->>'gated_at_u1')::boolean,raw.created_at)
        RETURNING * INTO prior;
    RETURN prior;
END $$;

CREATE FUNCTION spine.require_queue_basis() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM spine.inference_pass_queue_basis WHERE tenant_id=NEW.tenant_id
        AND card_id=NEW.card_id AND pass_id=NEW.pass_id AND conclusion_id=NEW.staging_id) THEN
        RAISE EXCEPTION 'New conclusion requires its retained queue basis' USING ERRCODE='PIQ01'; END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER inference_queue_basis_complete AFTER INSERT ON spine.understanding_pass_conclusions
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_queue_basis();
ALTER TABLE spine.understanding_pass_conclusions ENABLE ALWAYS TRIGGER inference_queue_basis_complete;

INSERT INTO spine.event_literals(literal,namespace,added_version,note) VALUES
    ('understand.attempt_observed','understand','q5-observation-v1',
     'Prospective founder-selected Q5 clause8: original settled attempt observation; no positive use, health sample, state transition or send authority.');

CREATE FUNCTION spine.fictional_observation_event_payload(t uuid,o uuid) RETURNS jsonb
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE obs spine.inference_attempt_observations; a spine.inference_attempts;
        meter spine.inference_terminal_meters; original spine.inference_attempt_settlements;
        baseline jsonb; changed jsonb:='{}'; k text; v jsonb; added jsonb;
BEGIN
    SELECT * INTO obs FROM spine.inference_attempt_observations WHERE tenant_id=t AND observation_id=o;
    IF NOT FOUND THEN RAISE EXCEPTION 'Observation is unavailable' USING ERRCODE='PIQ01'; END IF;
    a:=spine.lock_fictional_attempt(t,obs.attempt_id,false);
    SELECT * INTO meter FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=a.attempt_id;
    SELECT * INTO original FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=a.attempt_id;
    IF ROW(obs.settlement_id,obs.run_id) IS DISTINCT FROM ROW(meter.settlement_id,meter.run_id)
       OR original.settlement_id IS DISTINCT FROM obs.settlement_id
       OR spine.inference_observation_facts_valid(obs.facts) IS NOT TRUE THEN
        RAISE EXCEPTION 'Observation original identity differs' USING ERRCODE='PIQ01'; END IF;
    baseline:=coalesce(meter.observer_snapshot->'facts',original.facts);
    FOR k,v IN SELECT key,value FROM jsonb_each(obs.facts) LOOP
        IF k IN ('refusal_signals','conflicting_identity_kinds','invalid_usage_fields','overflow_usage_fields') THEN
            SELECT coalesce(jsonb_agg(value ORDER BY value),'[]'::jsonb) INTO added
            FROM jsonb_array_elements(v) value WHERE NOT(coalesce(baseline->k,'[]'::jsonb) @> jsonb_build_array(value));
            IF added<>'[]'::jsonb THEN changed:=changed||jsonb_build_object(k,added); END IF;
        ELSIF v IS DISTINCT FROM baseline->k THEN changed:=changed||jsonb_build_object(k,v); END IF;
    END LOOP;
    RETURN jsonb_build_object('version',1,'observation_id',o,'attempt_id',a.attempt_id,
        'settlement_id',obs.settlement_id,'run_id',obs.run_id,'pass_id',a.pass_id,'step',a.step,
        'original_outcome',original.facts->>'outcome','observation_version',obs.observation_version,
        'observed_at_ms',obs.observed_at_ms,'changed_facts',changed,'usage_cursor',obs.observer_cursor,
        '_actor',jsonb_build_object('type','system_job','ref','understand.attempt_observer'));
END $$;

CREATE FUNCTION spine.publish_fictional_attempt_observation(t uuid,o uuid)
RETURNS spine.inference_observation_publications
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE prior spine.inference_observation_publications; obs spine.inference_attempt_observations;
        a spine.inference_attempts; body jsonb; seq bigint;
BEGIN
    body:=spine.fictional_observation_event_payload(t,o); -- actual scope/fence and original attempt lock
    SELECT * INTO prior FROM spine.inference_observation_publications WHERE tenant_id=t AND observation_id=o;
    IF FOUND THEN RETURN prior; END IF;
    SELECT * INTO obs FROM spine.inference_attempt_observations WHERE tenant_id=t AND observation_id=o;
    SELECT * INTO a FROM spine.inference_attempts WHERE tenant_id=t AND attempt_id=obs.attempt_id;
    INSERT INTO spine.event_staging(staging_id,tenant_id,card_id,literal,payload)
        VALUES(o,t,a.card_id,'understand.attempt_observed',body) RETURNING staging_seq INTO seq;
    INSERT INTO spine.inference_observation_publications VALUES
        (t,o,obs.attempt_id,obs.settlement_id,obs.run_id,a.card_id,a.pass_id,o,seq,obs.recorded_at)
        RETURNING * INTO prior;
    RETURN prior;
END $$;

CREATE FUNCTION spine.guard_inference_evidence() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP<>'INSERT' OR current_user IS DISTINCT FROM
       (SELECT pg_get_userbyid(relowner) FROM pg_class WHERE oid=TG_RELID) THEN
        RAISE EXCEPTION 'Inference evidence requires its fixed owner and is immutable' USING ERRCODE='42501'; END IF;
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
       OR spine.case_source_fence_mode(NEW.tenant_id) IS DISTINCT FROM 'admission' THEN
        RAISE EXCEPTION 'Inference evidence requires actual tenant admission' USING ERRCODE='PIQ01'; END IF;
    RETURN NEW;
END $$;

CREATE FUNCTION spine.observation_source_has_fold_receipt(raw spine.event_staging) RETURNS boolean
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
    -- Existing exact receipt only. Read beneath raw/publisher locks; acquire no
    -- card/pass/attempt lock and neither reconstruct nor duplicate a receipt.
    SELECT EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
        JOIN spine.events e ON e.tenant_id=o.tenant_id AND e.event_id=o.event_id
        WHERE o.tenant_id=(raw).tenant_id AND o.staging_id=(raw).staging_id
          AND e.fold_staging_id=(raw).staging_id AND e.card_id IS NOT DISTINCT FROM (raw).card_id
          AND e.literal=(raw).literal AND e.payload=(raw).payload-'_actor'
          AND e.actor_type=(raw).payload->'_actor'->>'type' AND e.actor_ref=(raw).payload->'_actor'->>'ref')
      OR EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
        JOIN spine.staging_quarantine q ON q.tenant_id=o.tenant_id AND q.quarantine_id=o.quarantine_id
        WHERE o.tenant_id=(raw).tenant_id AND o.staging_id=(raw).staging_id
          AND q.fold_staging_id=(raw).staging_id AND q.fold_binding_available
          AND q.staging_row=jsonb_build_object('staging_id',(raw).staging_id::text,
              'card_id',(raw).card_id::text,'literal',(raw).literal,'payload',(raw).payload))
$$;

CREATE FUNCTION spine.guard_observation_source() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE expected_card uuid;
BEGIN
    IF TG_OP='DELETE' THEN
        IF OLD.literal='understand.attempt_observed' OR EXISTS(
            SELECT 1 FROM spine.inference_observation_publications
            WHERE tenant_id=OLD.tenant_id AND staging_id=OLD.staging_id) THEN
            IF current_setting('transaction_isolation')<>'read committed'
               OR spine.observation_source_has_fold_receipt(OLD) IS NOT TRUE THEN
                RAISE EXCEPTION 'Observation cleanup requires its exact fold receipt' USING ERRCODE='PIQ01'; END IF;
        END IF;
        RETURN NULL;
    END IF;
    IF current_setting('transaction_isolation')<>'read committed' THEN
        RAISE EXCEPTION 'Observation source guard requires READ COMMITTED' USING ERRCODE='PIQ01'; END IF;
    IF TG_OP='INSERT' THEN
        IF EXISTS(SELECT 1 FROM spine.inference_observation_publications WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id) THEN
            RAISE EXCEPTION 'Observation source identity cannot be reused' USING ERRCODE='PIQ01'; END IF;
        IF NEW.literal='understand.attempt_observed' THEN
            SELECT a.card_id INTO expected_card FROM spine.inference_attempt_observations o
                JOIN spine.inference_attempts a USING(tenant_id,attempt_id)
                WHERE o.tenant_id=NEW.tenant_id AND o.observation_id=NEW.staging_id;
            IF expected_card IS NULL OR NEW.card_id IS DISTINCT FROM expected_card
               OR NEW.payload IS DISTINCT FROM spine.fictional_observation_event_payload(NEW.tenant_id,NEW.staging_id) THEN
                RAISE EXCEPTION 'Observation source body differs' USING ERRCODE='PIQ01'; END IF;
        END IF;
    ELSE
        IF (EXISTS(SELECT 1 FROM spine.inference_observation_publications WHERE tenant_id=OLD.tenant_id AND staging_id=OLD.staging_id)
            OR NEW.literal='understand.attempt_observed' OR OLD.literal='understand.attempt_observed')
           AND ROW(NEW.staging_id,NEW.tenant_id,NEW.card_id,NEW.literal,NEW.payload,NEW.staging_seq,NEW.created_at)
               IS DISTINCT FROM ROW(OLD.staging_id,OLD.tenant_id,OLD.card_id,OLD.literal,OLD.payload,OLD.staging_seq,OLD.created_at) THEN
            RAISE EXCEPTION 'Observation source cannot change' USING ERRCODE='PIQ01'; END IF;
        IF ROW(NEW.tenant_id,NEW.staging_id) IS DISTINCT FROM ROW(OLD.tenant_id,OLD.staging_id) AND EXISTS(SELECT 1 FROM spine.inference_observation_publications
            WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id) THEN
            RAISE EXCEPTION 'Observation source identity cannot be reused' USING ERRCODE='PIQ01'; END IF;
        IF NEW.literal='understand.attempt_observed' AND NEW.folded
           AND spine.observation_source_has_fold_receipt(NEW) IS NOT TRUE THEN
            RAISE EXCEPTION 'Observation completion requires its exact fold receipt' USING ERRCODE='PIQ01'; END IF;
    END IF;
    RETURN NULL;
END $$;
CREATE TRIGGER zz_observation_source AFTER INSERT OR UPDATE OR DELETE ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.guard_observation_source();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER zz_observation_source;

CREATE FUNCTION spine.require_observation_publication() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NEW.literal='understand.attempt_observed' AND NOT EXISTS(
        SELECT 1 FROM spine.inference_observation_publications p WHERE p.tenant_id=NEW.tenant_id
        AND p.observation_id=NEW.staging_id AND p.staging_id=NEW.staging_id
        AND p.card_id=NEW.card_id AND p.staging_seq=NEW.staging_seq) THEN
        RAISE EXCEPTION 'Observation event requires its exact publication association' USING ERRCODE='PIQ01'; END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER observation_publication_complete AFTER INSERT ON spine.event_staging
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_observation_publication();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER observation_publication_complete;

CREATE FUNCTION spine.require_observation_source_survival() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE raw spine.event_staging;
BEGIN
    -- Reciprocal birth constraint. A publication cannot commit after deleting
    -- its just-created source. Existing fold birth also requires its completed
    -- raw row at COMMIT; legitimate deletion is a later transaction after fold.
    SELECT * INTO raw FROM spine.event_staging
        WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id;
    IF raw.staging_id IS NULL
       OR ROW(raw.card_id,raw.staging_seq,raw.literal) IS DISTINCT FROM
          ROW(NEW.card_id,NEW.staging_seq,'understand.attempt_observed'::text)
       OR raw.payload->'_actor' IS DISTINCT FROM
          '{"type":"system_job","ref":"understand.attempt_observer"}'::jsonb
       OR (CASE WHEN raw.folded THEN spine.observation_source_has_fold_receipt(raw)
           ELSE NOT EXISTS(SELECT 1 FROM spine.event_staging_outcomes o
               WHERE o.tenant_id=raw.tenant_id AND o.staging_id=raw.staging_id) END) IS NOT TRUE THEN
        RAISE EXCEPTION 'Observation source must survive publication assembly' USING ERRCODE='PIQ01'; END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER observation_source_survives AFTER INSERT ON spine.inference_observation_publications
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_observation_source_survival();
ALTER TABLE spine.inference_observation_publications ENABLE ALWAYS TRIGGER observation_source_survives;

CREATE FUNCTION spine.guard_observation_fold() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    -- Read only immutable publication plus the fold's already locked raw row.
    -- No card/attempt/source lock acquisition beneath the publisher chain lock.
    IF NEW.literal='understand.attempt_observed' AND (
        NEW.actor_type<>'system_job' OR NEW.actor_ref<>'understand.attempt_observer'
        OR NOT EXISTS(SELECT 1 FROM spine.inference_observation_publications p
          JOIN spine.event_staging s ON s.tenant_id=p.tenant_id AND s.staging_id=p.staging_id
          WHERE p.tenant_id=NEW.tenant_id AND p.staging_id=NEW.fold_staging_id
            AND p.card_id=NEW.card_id AND p.staging_seq=s.staging_seq
            AND s.literal=NEW.literal AND s.card_id=NEW.card_id
            AND s.payload-'_actor'=NEW.payload)) THEN
        RAISE EXCEPTION 'Observation fold differs from original publication' USING ERRCODE='PIQ01';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER inference_observation_fold BEFORE INSERT ON spine.events
    FOR EACH ROW EXECUTE FUNCTION spine.guard_observation_fold();
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER inference_observation_fold;

DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['inference_pass_queue_basis','inference_observation_publications'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY tenant_isolation ON spine.%I USING(tenant_id=spine.current_tenant())',n);
        EXECUTE format('CREATE TRIGGER immutable_inference_evidence BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                       'FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_evidence()',n);
        EXECUTE format('CREATE TRIGGER no_truncate_inference_evidence BEFORE TRUNCATE ON spine.%I '
                       'FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_inference_evidence()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER immutable_inference_evidence',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER no_truncate_inference_evidence',n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
    END LOOP;
END $$;
REVOKE ALL ON FUNCTION spine.lock_fictional_queue_pass(uuid,uuid,uuid,uuid),
    spine.check_historical_queue_run(uuid,uuid,uuid,uuid,uuid),
    spine.read_fictional_pass_queue_basis(uuid,uuid,uuid,uuid),
    spine.retain_fictional_pass_queue_basis(uuid,uuid,uuid,uuid,uuid),
    spine.require_queue_basis(),spine.fictional_observation_event_payload(uuid,uuid),
    spine.publish_fictional_attempt_observation(uuid,uuid),spine.guard_inference_evidence(),
    spine.guard_observation_source(),spine.require_observation_publication(),
    spine.observation_source_has_fold_receipt(spine.event_staging),spine.require_observation_source_survival(),
    spine.guard_observation_fold() FROM PUBLIC,spine_app;
COMMIT;
