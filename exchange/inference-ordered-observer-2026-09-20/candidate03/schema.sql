-- Prospective additive successor after terminal-metering and effective-spend.
-- One existing terminal and at most one ordered final observation; no new ledger.
BEGIN;

-- Format1 accepted integral JSON numerics with a fractional representation.
-- Preserve its validator/retries; format2 records use the integer representation
-- expected by the typed cursor and facts readers.
CREATE FUNCTION spine.inference_ordered_facts_valid(f jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE k text;
BEGIN
    IF spine.inference_observation_facts_valid(f) IS NOT TRUE THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['frame_count','stream_bytes','identity_count','empty_identity_count',
                            'invalid_identity_count','answer_chars','tokens_in','tokens_out','http_status'] LOOP
        IF f->k='null'::jsonb THEN CONTINUE; END IF;
        IF f->>k !~ '^[0-9]+$' THEN RETURN false; END IF;
    END LOOP;
    RETURN true;
END $$;

CREATE FUNCTION spine.inference_usage_cursor_valid(c jsonb,f jsonb,q uuid) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE k text; position_n numeric; frame_n numeric;
BEGIN
    IF jsonb_typeof(c) IS DISTINCT FROM 'object' OR octet_length(c::text)>512
       OR (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(c) key) IS DISTINCT FROM
          ARRAY['frame_count','request_id','tokens_in_frame','tokens_out_frame']
       OR jsonb_typeof(c->'request_id') IS DISTINCT FROM 'string'
       OR c->>'request_id' IS DISTINCT FROM q::text
       OR jsonb_typeof(c->'frame_count') IS DISTINCT FROM 'number'
       OR c->>'frame_count' !~ '^[0-9]+$'
       OR c->'frame_count' IS DISTINCT FROM f->'frame_count' THEN RETURN false; END IF;
    frame_n:=(c->>'frame_count')::numeric;
    IF frame_n<0 OR frame_n>9223372036854775807 OR frame_n<>trunc(frame_n) THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out'] LOOP
        IF c->(k||'_frame')='null'::jsonb THEN
            IF f->k IS DISTINCT FROM 'null'::jsonb THEN RETURN false; END IF;
        ELSE
            IF jsonb_typeof(c->(k||'_frame')) IS DISTINCT FROM 'number'
               OR c->>(k||'_frame') !~ '^[0-9]+$'
               OR f->k='null'::jsonb THEN RETURN false; END IF;
            position_n:=(c->>(k||'_frame'))::numeric;
            IF position_n<>trunc(position_n) OR position_n<1 OR position_n>frame_n THEN RETURN false; END IF;
        END IF;
    END LOOP;
    RETURN true;
END $$;

CREATE FUNCTION spine.inference_observer_snapshot_valid(b jsonb,q uuid) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF b IS NULL THEN RETURN true; END IF;
    IF jsonb_typeof(b) IS DISTINCT FROM 'object' OR octet_length(b::text)>8192
       OR (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(b) key) IS DISTINCT FROM ARRAY['cursor','facts']
       OR spine.inference_ordered_facts_valid(b->'facts') IS NOT TRUE
       OR spine.inference_usage_cursor_valid(b->'cursor',b->'facts',q) IS NOT TRUE THEN RETURN false; END IF;
    RETURN true;
END $$;

ALTER TABLE spine.inference_terminal_meters
    ADD COLUMN observer_version smallint NOT NULL DEFAULT 1 CHECK(observer_version IN (1,2)),
    ADD COLUMN observer_snapshot jsonb,
    ADD CONSTRAINT terminal_observer_format CHECK(
      (observer_version=1 AND observer_snapshot IS NULL) OR
      (observer_version=2 AND spine.inference_observer_snapshot_valid(observer_snapshot,request_id) IS TRUE));
COMMENT ON COLUMN spine.inference_terminal_meters.observer_snapshot IS
'Format2 closed actual observer cursor/facts at terminal selection, not raw identity/content or remote attestation. NULL means no owned prefix. Version1 history stays NULL. Logical run attribution remains unchanged.';

ALTER TABLE spine.inference_attempt_observations
    DROP CONSTRAINT inference_attempt_observations_observation_version_check,
    ADD CONSTRAINT inference_observation_version CHECK(observation_version IN (1,2)),
    ADD COLUMN observer_cursor jsonb,
    ADD CONSTRAINT inference_observation_cursor_shape CHECK(
      (observation_version=1 AND observer_cursor IS NULL) OR
      (observation_version=2 AND observer_cursor IS NOT NULL
       AND spine.inference_ordered_facts_valid(facts) IS TRUE));
CREATE UNIQUE INDEX inference_one_ordered_final_observation
    ON spine.inference_attempt_observations(tenant_id,attempt_id) WHERE observation_version=2;

CREATE FUNCTION spine.check_ordered_terminal() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE terminal_facts jsonb; b jsonb; k text; expected_wire text; a spine.inference_attempts;
BEGIN
    IF NEW.observer_version=1 THEN RETURN NULL; END IF;
    a:=spine.lock_fictional_attempt(NEW.tenant_id,NEW.attempt_id,false);
    SELECT facts INTO terminal_facts FROM spine.inference_attempt_settlements
      WHERE tenant_id=NEW.tenant_id AND attempt_id=NEW.attempt_id;
    IF NOT FOUND THEN RAISE EXCEPTION 'Ordered terminal lacks its settlement'; END IF;
    b:=NEW.observer_snapshot;
    IF b IS NULL THEN
        IF terminal_facts->'tokens_in' IS DISTINCT FROM 'null'::jsonb
           OR terminal_facts->'tokens_out' IS DISTINCT FROM 'null'::jsonb
           OR terminal_facts->'refusal_signals' IS DISTINCT FROM '[]'::jsonb
           OR terminal_facts->'terminal_seen' IS DISTINCT FROM 'false'::jsonb
           OR NEW.identity_observation->'observation_present' IS DISTINCT FROM 'false'::jsonb THEN
            RAISE EXCEPTION 'Absent prefix cannot supply observed evidence'; END IF;
        RETURN NULL;
    END IF;
    IF spine.inference_observer_snapshot_valid(b,NEW.request_id) IS NOT TRUE THEN
        RAISE EXCEPTION 'Ordered terminal snapshot is unavailable'; END IF;
    SELECT convert_from(c.manifest_bytes,'UTF8')::jsonb #>> '{body,scope,settings,wire}'
      INTO expected_wire FROM spine.inference_configurations c
      WHERE c.scope_id=a.scope_id AND c.configuration_id=a.configuration_id;
    IF b->'facts'->>'protocol' IS DISTINCT FROM expected_wire
       OR expected_wire NOT IN ('anthropic','openai_compat') THEN
        RAISE EXCEPTION 'Ordered terminal protocol differs'; END IF;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out','refusal_signals','terminal_seen','cleanup_error_code'] LOOP
        IF b->'facts'->k IS DISTINCT FROM terminal_facts->k THEN
            RAISE EXCEPTION 'Ordered terminal facts differ'; END IF;
    END LOOP;
    IF b->'facts'->'answer_chars' IS DISTINCT FROM NEW.metering->'answer_chars'
       OR b->'facts'->'invalid_usage_fields' IS DISTINCT FROM NEW.metering->'invalid_usage_fields'
       OR b->'facts'->'overflow_usage_fields' IS DISTINCT FROM NEW.metering->'overflow_usage_fields' THEN
        RAISE EXCEPTION 'Ordered terminal meter differs'; END IF;
    FOREACH k IN ARRAY ARRAY['identity_count','empty_identity_count','invalid_identity_count',
                            'identity_overflow','conflicting_identity_kinds'] LOOP
        IF b->'facts'->k IS DISTINCT FROM NEW.identity_observation->k THEN
            RAISE EXCEPTION 'Ordered terminal identity projection differs'; END IF;
    END LOOP;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER ordered_terminal_complete AFTER INSERT ON spine.inference_terminal_meters
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.check_ordered_terminal();
ALTER TABLE spine.inference_terminal_meters ENABLE ALWAYS TRIGGER ordered_terminal_complete;

CREATE FUNCTION spine.inference_observation_follows(b jsonb,c jsonb,f jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE k text; prior_position numeric; later_position numeric; previous_facts jsonb;
BEGIN
    IF b IS NULL THEN RETURN true; END IF;
    previous_facts:=b->'facts';
    IF previous_facts->>'protocol' IS DISTINCT FROM f->>'protocol'
       OR (previous_facts->>'frame_count')::numeric>(f->>'frame_count')::numeric
       OR (previous_facts->'http_status'<>'null'::jsonb AND previous_facts->'http_status' IS DISTINCT FROM f->'http_status')
       OR (previous_facts->'terminal_seen'='true'::jsonb AND f->'terminal_seen'<>'true'::jsonb)
       OR (previous_facts->'identity_overflow'='true'::jsonb AND f->'identity_overflow'<>'true'::jsonb) THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['stream_bytes','answer_chars','identity_count','empty_identity_count','invalid_identity_count'] LOOP
        IF (previous_facts->>k)::numeric>(f->>k)::numeric THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['refusal_signals','conflicting_identity_kinds','invalid_usage_fields','overflow_usage_fields'] LOOP
        IF NOT ((f->k) @> (previous_facts->k)) THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out'] LOOP
        prior_position:=(b->'cursor'->>(k||'_frame'))::numeric;
        later_position:=(c->>(k||'_frame'))::numeric;
        IF prior_position IS NOT NULL THEN
            IF later_position IS NULL OR later_position<prior_position
               OR (later_position=prior_position AND previous_facts->k IS DISTINCT FROM f->k) THEN RETURN false; END IF;
        END IF;
        IF later_position IS DISTINCT FROM prior_position
           AND later_position <= (previous_facts->>'frame_count')::numeric THEN RETURN false; END IF;
    END LOOP;
    RETURN true;
END $$;

-- Whole exact terminal/observation entry successors are below. They preserve
-- actual scope, retained attempt locks, exact retry and the one sampler.

CREATE OR REPLACE FUNCTION spine.store_fictional_terminal_meter(t uuid,i uuid,s uuid,d uuid,q uuid,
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
        IF prior.observer_version<>1 THEN RAISE EXCEPTION 'Terminal retry format differs'; END IF;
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

CREATE FUNCTION spine.store_fictional_ordered_terminal(t uuid,i uuid,s uuid,d uuid,q uuid,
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
        IF prior.observer_version<>2 OR prior.observer_snapshot IS DISTINCT FROM observed THEN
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

CREATE OR REPLACE FUNCTION spine.store_fictional_attempt_observation(t uuid,i uuid,s uuid,r uuid,o uuid,seen bigint,f jsonb)
RETURNS spine.inference_attempt_observations LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE attempt spine.inference_attempts; meter spine.inference_terminal_meters;
        original spine.inference_attempt_settlements; prior spine.inference_attempt_observations;
        expected_wire text;
BEGIN
    IF s IS NULL OR r IS NULL OR o IS NULL OR seen IS NULL OR seen<0
       OR spine.inference_observation_facts_valid(f) IS NOT TRUE THEN RAISE EXCEPTION 'Linked observation shape unavailable'; END IF;
    -- Actual caller-owned source admission -> retained card/pass -> attempt.
    -- No current positive qualification/head required to retain historical facts.
    attempt:=spine.lock_fictional_attempt(t,i,false);
    SELECT convert_from(c.manifest_bytes,'UTF8')::jsonb #>> '{body,scope,settings,wire}'
      INTO expected_wire FROM spine.inference_configurations c
      WHERE c.scope_id=attempt.scope_id AND c.configuration_id=attempt.configuration_id;
    IF expected_wire IS NULL OR expected_wire NOT IN ('anthropic','openai_compat')
       OR f->>'protocol' IS DISTINCT FROM expected_wire THEN
        RAISE EXCEPTION 'Linked observation protocol differs'; END IF;
    SELECT * INTO meter FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    SELECT * INTO original FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
    IF meter.attempt_id IS NULL OR original.attempt_id IS NULL
       OR ROW(meter.settlement_id,meter.run_id,original.settlement_id) IS DISTINCT FROM ROW(s,r,s) THEN
        RAISE EXCEPTION 'Linked observation terminal identity differs'; END IF;
    IF meter.observer_version<>1 THEN RAISE EXCEPTION 'Unsequenced observation cannot attach to ordered terminal'; END IF;
    SELECT * INTO prior FROM spine.inference_attempt_observations WHERE observation_id=o;
    IF FOUND THEN
        IF prior.observation_version<>1 THEN RAISE EXCEPTION 'Observation retry format differs'; END IF;
        IF ROW(prior.tenant_id,prior.attempt_id,prior.settlement_id,prior.run_id,prior.observed_at_ms,prior.facts)
           IS DISTINCT FROM ROW(t,i,s,r,seen,f) THEN RAISE EXCEPTION 'Linked observation retry differs'; END IF;
        RETURN prior;
    END IF;
    INSERT INTO spine.inference_attempt_observations(tenant_id,attempt_id,settlement_id,run_id,observation_id,observed_at_ms,facts)
        VALUES(t,i,s,r,o,seen,f) RETURNING * INTO prior;
    RETURN prior; -- no sample, mutable estimate, run or second completion
END $$;

CREATE FUNCTION spine.store_fictional_ordered_observation(t uuid,i uuid,s uuid,r uuid,o uuid,seen bigint,f jsonb,cursor_value jsonb)
RETURNS spine.inference_attempt_observations LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE attempt spine.inference_attempts; meter spine.inference_terminal_meters;
        original spine.inference_attempt_settlements; prior spine.inference_attempt_observations;
        expected_wire text;
BEGIN
    IF s IS NULL OR r IS NULL OR o IS NULL OR seen IS NULL OR seen<0
       OR spine.inference_ordered_facts_valid(f) IS NOT TRUE THEN RAISE EXCEPTION 'Linked observation shape unavailable'; END IF;
    -- Actual caller-owned source admission -> retained card/pass -> attempt.
    -- No current positive qualification/head required to retain historical facts.
    attempt:=spine.lock_fictional_attempt(t,i,false);
    SELECT convert_from(c.manifest_bytes,'UTF8')::jsonb #>> '{body,scope,settings,wire}'
      INTO expected_wire FROM spine.inference_configurations c
      WHERE c.scope_id=attempt.scope_id AND c.configuration_id=attempt.configuration_id;
    IF expected_wire IS NULL OR expected_wire NOT IN ('anthropic','openai_compat')
       OR f->>'protocol' IS DISTINCT FROM expected_wire THEN
        RAISE EXCEPTION 'Linked observation protocol differs'; END IF;
    SELECT * INTO meter FROM spine.inference_terminal_meters WHERE tenant_id=t AND attempt_id=i;
    SELECT * INTO original FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
    IF meter.attempt_id IS NULL OR original.attempt_id IS NULL
       OR ROW(meter.settlement_id,meter.run_id,original.settlement_id) IS DISTINCT FROM ROW(s,r,s) THEN
        RAISE EXCEPTION 'Linked observation terminal identity differs'; END IF;
    IF meter.observer_version<>2
       OR original.facts->>'outcome' NOT IN ('first_progress','hard_timeout')
       OR spine.inference_usage_cursor_valid(cursor_value,f,meter.request_id) IS NOT TRUE
       OR spine.inference_observation_follows(meter.observer_snapshot,cursor_value,f) IS NOT TRUE
       OR f IS NOT DISTINCT FROM meter.observer_snapshot->'facts' THEN
        RAISE EXCEPTION 'Ordered observation is not an additional same-request completion'; END IF;
    SELECT * INTO prior FROM spine.inference_attempt_observations WHERE observation_id=o;
    IF FOUND THEN
        IF prior.observation_version<>2 OR prior.observer_cursor IS DISTINCT FROM cursor_value THEN
            RAISE EXCEPTION 'Ordered observation retry differs'; END IF;
        IF ROW(prior.tenant_id,prior.attempt_id,prior.settlement_id,prior.run_id,prior.observed_at_ms,prior.facts)
           IS DISTINCT FROM ROW(t,i,s,r,seen,f) THEN RAISE EXCEPTION 'Linked observation retry differs'; END IF;
        RETURN prior;
    END IF;
    INSERT INTO spine.inference_attempt_observations(tenant_id,attempt_id,settlement_id,run_id,observation_id,observed_at_ms,facts,observation_version,observer_cursor)
        VALUES(t,i,s,r,o,seen,f,2,cursor_value) RETURNING * INTO prior;
    RETURN prior; -- no sample, mutable estimate, run or second completion
END $$;

REVOKE ALL ON FUNCTION
    spine.inference_ordered_facts_valid(jsonb),
    spine.inference_usage_cursor_valid(jsonb,jsonb,uuid),
    spine.inference_observer_snapshot_valid(jsonb,uuid),
    spine.inference_observation_follows(jsonb,jsonb,jsonb),
    spine.check_ordered_terminal(),
    spine.store_fictional_ordered_terminal(uuid,uuid,uuid,uuid,uuid,uuid,uuid,uuid,bytea,jsonb,text,jsonb,jsonb,jsonb),
    spine.store_fictional_ordered_observation(uuid,uuid,uuid,uuid,uuid,bigint,jsonb,jsonb)
    FROM PUBLIC,spine_app;
COMMIT;
