-- Prospective additive preparation after terminal-metering candidate01.
-- One Q5 observation identity, not an adjustment ledger or production grant.
BEGIN;
CREATE TABLE spine.inference_attempt_observations (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL,
    settlement_id uuid NOT NULL, run_id uuid NOT NULL,
    observation_id uuid NOT NULL UNIQUE, observed_at_ms bigint NOT NULL CHECK(observed_at_ms>=0),
    observation_version smallint NOT NULL DEFAULT 1 CHECK(observation_version=1),
    facts jsonb NOT NULL, recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,observation_id),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_terminal_meters,
    FOREIGN KEY(settlement_id) REFERENCES spine.inference_attempt_settlements(settlement_id),
    FOREIGN KEY(run_id) REFERENCES spine.inference_terminal_meters(run_id)
);
CREATE INDEX inference_attempt_observations_attempt ON spine.inference_attempt_observations(tenant_id,attempt_id);
COMMENT ON TABLE spine.inference_attempt_observations IS
'One immutable content-free late snapshot linked to original terminal IDs. Observation UUID is the future Q5 event identity; emitter and safety consumer are not implemented. No raw identity values, second settlement or health sample. Constructors do not authenticate provider provenance.';

CREATE FUNCTION spine.inference_observation_facts_valid(f jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE k text; value_n numeric; allowed text[]; actual text[];
BEGIN
    IF jsonb_typeof(f) IS DISTINCT FROM 'object' OR octet_length(f::text)>4096
       OR (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(f) key) IS DISTINCT FROM ARRAY[
          'answer_chars','cleanup_error_code','conflicting_identity_kinds','empty_identity_count','error_code',
          'exit_code','frame_count','http_status','identity_count','identity_overflow','invalid_identity_count',
          'invalid_usage_fields','overflow_usage_fields','protocol','refusal_signals','stream_bytes',
          'terminal_seen','tokens_in','tokens_out'] THEN RETURN false; END IF;
    IF jsonb_typeof(f->'protocol') IS DISTINCT FROM 'string' OR f->>'protocol' NOT IN ('anthropic','openai_compat','unknown')
       OR jsonb_typeof(f->'exit_code') IS DISTINCT FROM 'string' OR f->>'exit_code' NOT IN
       ('complete','http_error','provider_error','truncated','first_progress','hard_timeout','transport_error','observation_limit','invalid_frame')
       OR jsonb_typeof(f->'terminal_seen') IS DISTINCT FROM 'boolean'
       OR jsonb_typeof(f->'identity_overflow') IS DISTINCT FROM 'boolean' THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['frame_count','stream_bytes','identity_count','empty_identity_count',
                            'invalid_identity_count','answer_chars','tokens_in','tokens_out','http_status'] LOOP
        IF k IN ('tokens_in','tokens_out','http_status') AND f->k='null'::jsonb THEN CONTINUE; END IF;
        IF jsonb_typeof(f->k) IS DISTINCT FROM 'number' THEN RETURN false; END IF;
        value_n:=(f->>k)::numeric;
        IF value_n<>trunc(value_n) OR value_n<0 OR value_n>9223372036854775807
           OR (k='identity_count' AND value_n>32)
           OR (k='http_status' AND (value_n<100 OR value_n>999)) THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['error_code','cleanup_error_code'] LOOP
        IF f->k='null'::jsonb THEN CONTINUE; END IF;
        IF jsonb_typeof(f->k) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
        IF k='cleanup_error_code' THEN
            allowed:=ARRAY['watchdog_cleanup','response_cleanup','connection_cleanup','multiple_cleanup_failures'];
        ELSE
            allowed:=ARRAY['api_error','authentication_error','billing_error','invalid_request_error','not_found_error',
              'overloaded_error','permission_error','rate_limit_error','request_too_large','server_error','other_provider_error',
              'oversized_frame','oversized_stream','identity_limit','invalid_frame','connect_timeout','socket_error',
              'http_protocol_error','request_encoding','callback_error','assembly_error','unsupported_fallback',
              'watchdog_cleanup','response_cleanup','connection_cleanup','multiple_cleanup_failures'];
        END IF;
        IF NOT (f->>k=ANY(allowed)) THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['conflicting_identity_kinds','refusal_signals','invalid_usage_fields','overflow_usage_fields'] LOOP
        IF jsonb_typeof(f->k) IS DISTINCT FROM 'array' THEN RETURN false; END IF;
        allowed:=CASE k WHEN 'conflicting_identity_kinds' THEN ARRAY['model','system_fingerprint']
          WHEN 'refusal_signals' THEN ARRAY['anthropic_stop_reason_refusal','openai_content_filter','openai_delta_refusal']
          ELSE ARRAY['tokens_in','tokens_out'] END;
        IF jsonb_array_length(f->k)>cardinality(allowed)
           OR EXISTS(SELECT 1 FROM jsonb_array_elements(f->k) a WHERE jsonb_typeof(a) IS DISTINCT FROM 'string') THEN RETURN false; END IF;
        SELECT coalesce(array_agg(v ORDER BY v),'{}'::text[]) INTO actual FROM
            (SELECT DISTINCT jsonb_array_elements_text(f->k) AS v) members;
        IF NOT actual <@ allowed OR f->k IS DISTINCT FROM to_jsonb(actual) THEN RETURN false; END IF;
    END LOOP;
    RETURN true;
END $$;
ALTER TABLE spine.inference_attempt_observations ADD CONSTRAINT inference_observation_facts_shape
    CHECK(spine.inference_observation_facts_valid(facts) IS TRUE);

CREATE FUNCTION spine.store_fictional_attempt_observation(t uuid,i uuid,s uuid,r uuid,o uuid,seen bigint,f jsonb)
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
    SELECT * INTO prior FROM spine.inference_attempt_observations WHERE observation_id=o;
    IF FOUND THEN
        IF ROW(prior.tenant_id,prior.attempt_id,prior.settlement_id,prior.run_id,prior.observed_at_ms,prior.facts)
           IS DISTINCT FROM ROW(t,i,s,r,seen,f) THEN RAISE EXCEPTION 'Linked observation retry differs'; END IF;
        RETURN prior;
    END IF;
    INSERT INTO spine.inference_attempt_observations(tenant_id,attempt_id,settlement_id,run_id,observation_id,observed_at_ms,facts)
        VALUES(t,i,s,r,o,seen,f) RETURNING * INTO prior;
    RETURN prior; -- no sample, mutable estimate, run or second completion
END $$;

CREATE TRIGGER inference_observation_history BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_attempt_observations
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt_history();
CREATE TRIGGER inference_observation_no_truncate BEFORE TRUNCATE ON spine.inference_attempt_observations
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.inference_attempt_observations ENABLE ALWAYS TRIGGER inference_observation_history;
ALTER TABLE spine.inference_attempt_observations ENABLE ALWAYS TRIGGER inference_observation_no_truncate;
ALTER TABLE spine.inference_attempt_observations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.inference_attempt_observations FORCE ROW LEVEL SECURITY;
CREATE POLICY inference_observation_tenant ON spine.inference_attempt_observations
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.inference_attempt_observations FROM PUBLIC,spine_app;
REVOKE ALL ON FUNCTION spine.inference_observation_facts_valid(jsonb),
    spine.store_fictional_attempt_observation(uuid,uuid,uuid,uuid,uuid,bigint,jsonb) FROM PUBLIC,spine_app;
COMMIT;
