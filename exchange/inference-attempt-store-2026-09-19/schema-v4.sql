-- Prospective fictional attempt mechanics, unnumbered. Not a live-worker migration.
BEGIN;
CREATE TABLE spine.inference_attempt_scopes (
    scope_id uuid PRIMARY KEY REFERENCES spine.inference_qualification_scopes,
    runner_role name NOT NULL
);
CREATE TABLE spine.inference_attempts (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL,
    scope_id uuid NOT NULL REFERENCES spine.inference_attempt_scopes,
    card_id uuid NOT NULL, pass_id uuid NOT NULL, pass_generation bigint NOT NULL CHECK(pass_generation>0),
    step text NOT NULL CHECK(step IN ('u1','u2','u3','u4','u6','u7','u8')),
    configuration_id uuid NOT NULL, configuration_epoch bigint NOT NULL CHECK(configuration_epoch>0),
    qualification_id uuid NOT NULL, authorization_epoch bigint NOT NULL CHECK(authorization_epoch>0),
    candidate_generation bigint NOT NULL CHECK(candidate_generation>0),
    routing_revision bigint NOT NULL CHECK(routing_revision>=0), routing_id bigint NOT NULL REFERENCES spine.ai_model_routing,
    effective_manifest_commitment text NOT NULL CHECK(effective_manifest_commitment~'^[0-9a-f]{64}$'),
    provider text NOT NULL CHECK(provider IN ('anthropic','moonshot','fireworks')),
    dependency_run_ids uuid[] NOT NULL DEFAULT '{}' CHECK(cardinality(dependency_run_ids)<=8),
    qualification_status text NOT NULL DEFAULT 'not_assessed' CHECK(qualification_status='not_assessed'),
    qualification_reason text NOT NULL DEFAULT 'fictional_unverified' CHECK(qualification_reason='fictional_unverified'),
    admitted_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,attempt_id), UNIQUE(tenant_id,card_id,pass_id,step),
    FOREIGN KEY(tenant_id,card_id,pass_id) REFERENCES spine.understanding_passes,
    FOREIGN KEY(scope_id,configuration_id) REFERENCES spine.inference_configurations,
    FOREIGN KEY(scope_id,qualification_id,candidate_generation) REFERENCES spine.inference_qualifications
);
CREATE TABLE spine.inference_attempt_health_admissions (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL,
    decision text NOT NULL CHECK(decision IN ('closed','probe','breaker_open')),
    probe_nonce uuid, acquired_at timestamptz,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,attempt_id), UNIQUE(tenant_id,attempt_id,probe_nonce),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_attempts,
    CHECK((decision='probe')=(probe_nonce IS NOT NULL)),
    CHECK((decision='probe')=(acquired_at IS NOT NULL))
);
CREATE TABLE spine.inference_attempt_probe_releases (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL, probe_nonce uuid NOT NULL,
    released_current boolean NOT NULL, recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,attempt_id),
    FOREIGN KEY(tenant_id,attempt_id,probe_nonce)
        REFERENCES spine.inference_attempt_health_admissions(tenant_id,attempt_id,probe_nonce)
);
CREATE TABLE spine.inference_attempt_settlements (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL, settlement_id uuid NOT NULL UNIQUE,
    facts jsonb NOT NULL, health_sample boolean,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,attempt_id),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_attempts
);
ALTER TABLE spine.provider_health ADD COLUMN probe_tenant_id uuid,
    ADD COLUMN probe_attempt_id uuid, ADD COLUMN probe_nonce uuid,
    ADD COLUMN probe_acquired_at timestamptz;
ALTER TABLE spine.provider_health ADD CONSTRAINT inference_owned_probe_shape CHECK(
    (probe_tenant_id IS NULL AND probe_attempt_id IS NULL AND probe_nonce IS NULL AND probe_acquired_at IS NULL)
    OR (probing AND probe_tenant_id IS NOT NULL AND probe_attempt_id IS NOT NULL
        AND probe_nonce IS NOT NULL AND probe_acquired_at IS NOT NULL));
ALTER TABLE spine.provider_health ADD CONSTRAINT inference_owned_probe_identity
    FOREIGN KEY(probe_tenant_id,probe_attempt_id,probe_nonce)
    REFERENCES spine.inference_attempt_health_admissions(tenant_id,attempt_id,probe_nonce);

CREATE FUNCTION spine.inference_health_protocol() RETURNS jsonb
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
SELECT '{"window":10,"min_samples":4,"error_rate_to_open":0.5,"open_seconds":30.0,
         "latency_to_open_ms":20000.0,"probe_lease_seconds":120.0}'::jsonb
$$;
CREATE FUNCTION spine.assert_fictional_attempt_scope(t uuid,s uuid) RETURNS void
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF t IS DISTINCT FROM spine.current_tenant()
       OR spine.case_source_fence_mode(t) IS DISTINCT FROM 'admission'
       OR current_setting('transaction_isolation')<>'read committed'
       OR NOT EXISTS(SELECT 1 FROM spine.inference_attempt_scopes a
          JOIN spine.inference_qualification_scopes q USING(scope_id)
          JOIN spine.tenants x ON x.tenant_id=q.tenant_id
          JOIN pg_roles r ON r.rolname=a.runner_role
          WHERE a.scope_id=s AND q.tenant_id=t AND q.kind='fictional' AND x.synthetic
            AND a.runner_role=session_user AND NOT r.rolsuper AND NOT r.rolbypassrls) THEN
        RAISE EXCEPTION 'Fictional attempt scope unavailable' USING ERRCODE='42501';
    END IF;
END $$;
CREATE FUNCTION spine.guard_inference_attempt_scope() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP<>'INSERT' OR NOT EXISTS(SELECT 1 FROM spine.inference_qualification_scopes q
       JOIN spine.tenants t ON t.tenant_id=q.tenant_id WHERE q.scope_id=NEW.scope_id AND q.kind='fictional' AND t.synthetic)
       OR NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname=NEW.runner_role AND NOT rolsuper AND NOT rolbypassrls) THEN
        RAISE EXCEPTION 'Only immutable ordinary fictional attempt scopes are prepared';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER inference_attempt_scope_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_attempt_scopes
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt_scope();
CREATE TRIGGER inference_attempt_scope_no_truncate BEFORE TRUNCATE ON spine.inference_attempt_scopes
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();

-- Caller already holds source admission. Global locks precede card/pass locks.
CREATE FUNCTION spine.check_fictional_attempt_binding(a spine.inference_attempts, require_current boolean)
RETURNS void LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE h record; p record; q record; actual_revision bigint; actual_route bigint;
        before_ms numeric; expires_ms numeric; checked_ms numeric; deps text[]; validity jsonb;
BEGIN
    PERFORM spine.assert_fictional_attempt_scope(a.tenant_id,a.scope_id);
    IF require_current THEN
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
            RAISE EXCEPTION 'Fictional attempt current binding unavailable';
        END IF;
        SELECT routing_id INTO actual_route FROM spine.ai_model_routing
          WHERE authority='FOUNDER_RATIFIED' AND rank=0 AND (step=a.step OR step IS NULL)
          ORDER BY (step IS NULL),ratified_at DESC,routing_id DESC LIMIT 1;
        IF actual_route IS DISTINCT FROM a.routing_id THEN RAISE EXCEPTION 'Fictional attempt route unavailable'; END IF;
        -- Python validates the complete canonical candidate before admission/revalidation.
        -- This SQL boundary independently refuses invalid or expired stored time fields.
        BEGIN
            validity:=convert_from(q.envelope_bytes,'UTF8')::jsonb;
            IF jsonb_typeof(validity#>'{body,payload,not_before_ms}') IS DISTINCT FROM 'number'
               OR jsonb_typeof(validity#>'{body,payload,expires_at_ms}') IS DISTINCT FROM 'number' THEN
                RAISE EXCEPTION 'Fictional attempt validity unavailable';
            END IF;
            before_ms:=(validity#>>'{body,payload,not_before_ms}')::numeric;
            expires_ms:=(validity#>>'{body,payload,expires_at_ms}')::numeric;
        EXCEPTION WHEN invalid_text_representation OR character_not_in_repertoire OR numeric_value_out_of_range THEN
            RAISE EXCEPTION 'Fictional attempt validity unavailable';
        END;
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
            RAISE EXCEPTION 'Fictional attempt qualification expired or unavailable';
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
CREATE FUNCTION spine.guard_inference_attempt() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP<>'INSERT' THEN RAISE EXCEPTION 'Attempt admission is immutable'; END IF;
    PERFORM spine.check_fictional_attempt_binding(NEW,true);
    NEW.admitted_at:=clock_timestamp();
    RETURN NEW;
END $$;
CREATE TRIGGER inference_attempt_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.inference_attempts
    FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt();

CREATE FUNCTION spine.lock_fictional_attempt(t uuid,i uuid,require_current boolean)
RETURNS spine.inference_attempts LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts;
BEGIN
    SELECT * INTO a FROM spine.inference_attempts WHERE tenant_id=t AND attempt_id=i;
    IF NOT FOUND THEN RAISE EXCEPTION 'Fictional attempt unavailable'; END IF;
    PERFORM spine.check_fictional_attempt_binding(a,require_current);
    SELECT * INTO a FROM spine.inference_attempts WHERE tenant_id=t AND attempt_id=i FOR UPDATE;
    RETURN a;
END $$;

-- Only the fixed definer health operations (or the trusted schema owner) write
-- global health now. A legacy ordinary writer cannot clear an owned probe.
CREATE FUNCTION spine.guard_owned_provider_health() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_user IS DISTINCT FROM (SELECT pg_get_userbyid(relowner) FROM pg_class
                                      WHERE oid='spine.provider_health'::regclass) THEN
        RAISE EXCEPTION 'Provider health requires the attempt-owned writer' USING ERRCODE='42501';
    END IF;
    IF TG_OP='DELETE' OR TG_OP='TRUNCATE' THEN RAISE EXCEPTION 'Provider health history cannot be erased here'; END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER inference_owned_health_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.provider_health
    FOR EACH ROW EXECUTE FUNCTION spine.guard_owned_provider_health();
CREATE TRIGGER inference_owned_health_no_truncate BEFORE TRUNCATE ON spine.provider_health
    FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_owned_provider_health();
ALTER TABLE spine.provider_health ENABLE ALWAYS TRIGGER inference_owned_health_guard;
ALTER TABLE spine.provider_health ENABLE ALWAYS TRIGGER inference_owned_health_no_truncate;
REVOKE INSERT,UPDATE,DELETE,TRUNCATE ON spine.provider_health FROM PUBLIC,spine_app;

-- No new lock: immutable validity bytes already bound by the locked attempt.
-- Resample time after a provider-row wait, before spending a probe.
CREATE FUNCTION spine.assert_fictional_attempt_time(a spine.inference_attempts) RETURNS void
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE b jsonb; first_ms numeric; last_ms numeric; now_ms numeric;
BEGIN
    SELECT convert_from(envelope_bytes,'UTF8')::jsonb INTO b FROM spine.inference_qualifications
      WHERE scope_id=a.scope_id AND qualification_id=a.qualification_id AND candidate_generation=a.candidate_generation;
    IF NOT FOUND OR jsonb_typeof(b#>'{body,payload,not_before_ms}') IS DISTINCT FROM 'number'
       OR jsonb_typeof(b#>'{body,payload,expires_at_ms}') IS DISTINCT FROM 'number' THEN
        RAISE EXCEPTION 'Fictional attempt validity unavailable';
    END IF;
    first_ms:=(b#>>'{body,payload,not_before_ms}')::numeric;
    last_ms:=(b#>>'{body,payload,expires_at_ms}')::numeric;
    now_ms:=floor(extract(epoch FROM clock_timestamp())*1000);
    IF first_ms<>trunc(first_ms) OR last_ms<>trunc(last_ms) OR first_ms<0 OR last_ms>9223372036854775807
       OR NOT(first_ms<=now_ms AND now_ms<last_ms) THEN
        RAISE EXCEPTION 'Fictional attempt qualification expired or unavailable';
    END IF;
END $$;

CREATE FUNCTION spine.revalidate_fictional_attempt_health(t uuid,i uuid) RETURNS void
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; p spine.inference_attempt_health_admissions; h spine.provider_health;
BEGIN
    a:=spine.lock_fictional_attempt(t,i,true);
    IF EXISTS(SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i)
       OR EXISTS(SELECT 1 FROM spine.inference_attempt_probe_releases WHERE tenant_id=t AND attempt_id=i) THEN
        RAISE EXCEPTION 'Fictional attempt is already finished';
    END IF;
    SELECT * INTO p FROM spine.inference_attempt_health_admissions WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN
        IF p.decision='breaker_open' THEN RAISE EXCEPTION 'Attempt was not admitted by provider health'; END IF;
        IF p.decision='probe' THEN
            SELECT * INTO h FROM spine.provider_health WHERE provider=a.provider FOR UPDATE;
            IF NOT FOUND OR NOT h.probing
               OR ROW(h.probe_tenant_id,h.probe_attempt_id,h.probe_nonce) IS DISTINCT FROM ROW(t,i,p.probe_nonce)
               OR clock_timestamp()-h.probe_acquired_at>=interval '120 seconds' THEN
                RAISE EXCEPTION 'Fictional attempt no longer owns its live probe';
            END IF;
        END IF;
    END IF;
    PERFORM spine.assert_fictional_attempt_time(a);
END $$;

CREATE FUNCTION spine.admit_fictional_attempt_health(t uuid,i uuid)
RETURNS spine.inference_attempt_health_admissions LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; h spine.provider_health; r spine.inference_attempt_health_admissions; stamp timestamptz;
BEGIN
    a:=spine.lock_fictional_attempt(t,i,true);
    IF EXISTS(SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i)
       OR EXISTS(SELECT 1 FROM spine.inference_attempt_probe_releases WHERE tenant_id=t AND attempt_id=i) THEN
        RAISE EXCEPTION 'Fictional attempt is already finished';
    END IF;
    INSERT INTO spine.provider_health(provider) VALUES(a.provider) ON CONFLICT DO NOTHING;
    SELECT * INTO h FROM spine.provider_health WHERE provider=a.provider FOR UPDATE;
    stamp:=clock_timestamp();
    PERFORM spine.assert_fictional_attempt_time(a);
    SELECT * INTO r FROM spine.inference_attempt_health_admissions WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN
        IF r.decision='probe' AND (ROW(h.probe_tenant_id,h.probe_attempt_id,h.probe_nonce) IS DISTINCT FROM ROW(t,i,r.probe_nonce)
           OR stamp-h.probe_acquired_at>=interval '120 seconds') THEN
            RAISE EXCEPTION 'Fictional attempt no longer owns its live probe';
        END IF;
        RETURN r;
    END IF;
    r.tenant_id:=t; r.attempt_id:=i;
    -- A delayed unrelated success may close the rolling window, but it
    -- cannot make a concurrently owned live probe non-exclusive.
    IF h.probing AND stamp-coalesce(h.probe_acquired_at,h.updated_at)<interval '120 seconds' THEN
        r.decision:='breaker_open';
    ELSIF h.opened_at IS NULL THEN r.decision:='closed';
    ELSIF stamp-h.opened_at<interval '30 seconds' THEN r.decision:='breaker_open';
    ELSE r.decision:='probe'; r.probe_nonce:=gen_random_uuid(); r.acquired_at:=stamp;
    END IF;
    INSERT INTO spine.inference_attempt_health_admissions(tenant_id,attempt_id,decision,probe_nonce,acquired_at)
        VALUES(t,i,r.decision,r.probe_nonce,r.acquired_at) RETURNING * INTO r;
    IF r.decision='probe' THEN
        UPDATE spine.provider_health SET probing=true,probe_tenant_id=t,probe_attempt_id=i,
            probe_nonce=r.probe_nonce,probe_acquired_at=stamp,updated_at=stamp WHERE provider=a.provider;
    END IF;
    RETURN r;
END $$;

CREATE FUNCTION spine.release_fictional_attempt_probe(t uuid,i uuid)
RETURNS spine.inference_attempt_probe_releases LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; p spine.inference_attempt_health_admissions;
        r spine.inference_attempt_probe_releases; h spine.provider_health; ours boolean;
BEGIN
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO r FROM spine.inference_attempt_probe_releases WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN RETURN r; END IF;
    IF EXISTS(SELECT 1 FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i) THEN
        RAISE EXCEPTION 'Settled attempt cannot acquire a new release receipt';
    END IF;
    SELECT * INTO p FROM spine.inference_attempt_health_admissions WHERE tenant_id=t AND attempt_id=i;
    IF NOT FOUND OR p.decision<>'probe' THEN RAISE EXCEPTION 'Attempt has no acquired probe'; END IF;
    SELECT * INTO h FROM spine.provider_health WHERE provider=a.provider FOR UPDATE;
    ours:=ROW(h.probe_tenant_id,h.probe_attempt_id,h.probe_nonce) IS NOT DISTINCT FROM ROW(t,i,p.probe_nonce);
    IF ours THEN
        UPDATE spine.provider_health SET probing=false,probe_tenant_id=NULL,probe_attempt_id=NULL,
            probe_nonce=NULL,probe_acquired_at=NULL,updated_at=clock_timestamp() WHERE provider=a.provider;
    END IF;
    INSERT INTO spine.inference_attempt_probe_releases(tenant_id,attempt_id,probe_nonce,released_current)
        VALUES(t,i,p.probe_nonce,ours) RETURNING * INTO r;
    RETURN r;
END $$;

CREATE FUNCTION spine.inference_settlement_facts_valid(f jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
DECLARE k text; v jsonb; n numeric; outcome text; prior text;
BEGIN
    IF f IS NULL OR jsonb_typeof(f)<>'object' OR octet_length(f::text)>8192
       OR (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(f) key) IS DISTINCT FROM ARRAY[
         'call_started','cleanup_error_code','error_code','latency_ms','observed_at_ms','outcome',
         'qualification_at_acceptance','qualification_reason','refusal_signals','request_write_attempted',
         'terminal_seen','tokens_in','tokens_in_source','tokens_out','tokens_out_source','transport_started'] THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['outcome','qualification_at_acceptance','tokens_in_source','tokens_out_source'] LOOP
        IF jsonb_typeof(f->k) IS DISTINCT FROM 'string' THEN RETURN false; END IF;
    END LOOP;
    outcome:=f->>'outcome';
    IF outcome NOT IN ('completed_valid','model_declined_valid','refusal','transport_error','truncated','invalid_output',
                      'first_progress','hard_timeout','not_dispatched','qualification_unavailable','local_failure') THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['call_started','transport_started','request_write_attempted','terminal_seen'] LOOP
        IF jsonb_typeof(f->k)<>'boolean' THEN RETURN false; END IF;
    END LOOP;
    IF (f->'transport_started'='true'::jsonb AND f->'call_started'<>'true'::jsonb)
       OR (f->'request_write_attempted'='true'::jsonb AND f->'transport_started'<>'true'::jsonb)
       OR (f->'terminal_seen'='true'::jsonb AND f->'request_write_attempted'<>'true'::jsonb) THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out','latency_ms','observed_at_ms'] LOOP
        v:=f->k;
        IF v='null'::jsonb AND k<>'observed_at_ms' THEN CONTINUE; END IF;
        IF jsonb_typeof(v)<>'number' OR (v#>>'{}')!~'^(0|[1-9][0-9]{0,18})$' THEN RETURN false; END IF;
        n:=(v#>>'{}')::numeric; IF n>9223372036854775807 THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['tokens_in','tokens_out'] LOOP
        IF f->>(k||'_source') NOT IN ('unknown','reported','estimated')
           OR ((f->k='null'::jsonb) IS DISTINCT FROM (f->>(k||'_source')='unknown')) THEN RETURN false; END IF;
    END LOOP;
    IF jsonb_typeof(f->'refusal_signals')<>'array' OR jsonb_array_length(f->'refusal_signals')>3 THEN RETURN false; END IF;
    prior:=NULL;
    FOR v IN SELECT value FROM jsonb_array_elements(f->'refusal_signals') LOOP
        IF jsonb_typeof(v)<>'string' OR (v#>>'{}') NOT IN
          ('anthropic_stop_reason_refusal','openai_content_filter','openai_delta_refusal')
          OR (prior IS NOT NULL AND prior>=(v#>>'{}')) THEN RETURN false; END IF;
        prior:=v#>>'{}';
    END LOOP;
    IF f->'error_code'<>'null'::jsonb AND (jsonb_typeof(f->'error_code')<>'string' OR f->>'error_code' NOT IN (
       'api_error','authentication_error','billing_error','invalid_request_error','not_found_error','overloaded_error',
       'permission_error','rate_limit_error','request_too_large','server_error','other_provider_error',
       'oversized_frame','oversized_stream','identity_limit','invalid_frame','connect_timeout','socket_error',
       'http_protocol_error','request_encoding','callback_error','assembly_error','unsupported_fallback',
       'watchdog_cleanup','response_cleanup','connection_cleanup','multiple_cleanup_failures')) THEN RETURN false; END IF;
    IF f->'cleanup_error_code'<>'null'::jsonb AND (jsonb_typeof(f->'cleanup_error_code')<>'string' OR f->>'cleanup_error_code' NOT IN
       ('watchdog_cleanup','response_cleanup','connection_cleanup','multiple_cleanup_failures')) THEN RETURN false; END IF;
    IF f->>'qualification_at_acceptance' NOT IN ('not_assessed','unavailable') THEN RETURN false; END IF;
    IF f->>'qualification_at_acceptance'='not_assessed' THEN
        IF f->'qualification_reason'<>'null'::jsonb THEN RETURN false; END IF;
    ELSIF jsonb_typeof(f->'qualification_reason')<>'string' OR f->>'qualification_reason' NOT IN
       ('withdrawn','expired','changed_configuration','missing_binding','superseded_pass','dependency_unavailable','production_unavailable') THEN RETURN false;
    END IF;
    -- Remote outcomes/refusal evidence cannot predate transport entry.
    -- Connect/socket failure needs entry, not successful request writing.
    IF f->'transport_started'='false'::jsonb AND
       (f->'refusal_signals'<>'[]'::jsonb OR outcome IN
        ('completed_valid','model_declined_valid','refusal','transport_error','truncated','invalid_output')) THEN
        RETURN false;
    END IF;
    IF f->'call_started'='false'::jsonb THEN
        IF outcome NOT IN ('not_dispatched','qualification_unavailable','local_failure')
           OR f->'latency_ms'<>'null'::jsonb OR f->'refusal_signals'<>'[]'::jsonb
           OR f->'tokens_in'<>'null'::jsonb OR f->'tokens_out'<>'null'::jsonb THEN RETURN false; END IF;
    ELSIF f->'latency_ms'='null'::jsonb OR outcome='not_dispatched' THEN RETURN false;
    END IF;
    IF outcome='qualification_unavailable' AND (f->>'qualification_at_acceptance'<>'unavailable'
       OR f->'call_started'='true'::jsonb) THEN RETURN false; END IF;
    IF outcome IN ('completed_valid','model_declined_valid') AND (f->'terminal_seen'<>'true'::jsonb
       OR f->'refusal_signals'<>'[]'::jsonb OR f->'error_code'<>'null'::jsonb) THEN RETURN false; END IF;
    IF outcome='refusal' AND f->'refusal_signals'='[]'::jsonb THEN RETURN false; END IF;
    IF outcome IN ('local_failure','not_dispatched','qualification_unavailable')
       AND f->'error_code'<>'null'::jsonb AND f->>'error_code' NOT IN
       ('request_encoding','callback_error','watchdog_cleanup','response_cleanup','connection_cleanup','multiple_cleanup_failures') THEN
        RETURN false;
    END IF;
    -- Local process/control/cleanup errors are never promoted to provider faults.
    IF outcome='transport_error' AND f->>'error_code' IN
       ('request_encoding','callback_error','watchdog_cleanup','response_cleanup','connection_cleanup','multiple_cleanup_failures') THEN RETURN false; END IF;
    RETURN true;
END $$;

CREATE FUNCTION spine.settle_fictional_inference_attempt(t uuid,i uuid,s uuid,f jsonb)
RETURNS spine.inference_attempt_settlements LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
DECLARE a spine.inference_attempts; old spine.inference_attempt_settlements;
        p spine.inference_attempt_health_admissions; h spine.provider_health; v jsonb;
        sample boolean; outcomes jsonb; bad integer; count_samples integer; ours boolean; stamp timestamptz;
BEGIN
    IF s IS NULL OR spine.inference_settlement_facts_valid(f) IS NOT TRUE THEN
        RAISE EXCEPTION 'Invalid closed attempt settlement';
    END IF;
    a:=spine.lock_fictional_attempt(t,i,false);
    SELECT * INTO old FROM spine.inference_attempt_settlements WHERE tenant_id=t AND attempt_id=i;
    IF FOUND THEN
        IF old.settlement_id<>s OR old.facts IS DISTINCT FROM f THEN RAISE EXCEPTION 'Attempt terminal settlement differs'; END IF;
        RETURN old;
    END IF;
    SELECT * INTO p FROM spine.inference_attempt_health_admissions WHERE tenant_id=t AND attempt_id=i;
    IF f->'call_started'='true'::jsonb AND (p.decision IS NULL OR p.decision='breaker_open'
       OR EXISTS(SELECT 1 FROM spine.inference_attempt_probe_releases WHERE tenant_id=t AND attempt_id=i)) THEN
        RAISE EXCEPTION 'Observed call lacks its unreleased health admission';
    END IF;
    sample:=NULL;
    IF f->'call_started'='true'::jsonb THEN
        IF f->'refusal_signals'<>'[]'::jsonb OR f->>'outcome' IN
          ('refusal','transport_error','truncated','invalid_output')
          OR (f->>'outcome' IN ('first_progress','hard_timeout') AND f->'transport_started'='true'::jsonb) THEN
            sample:=false;
        ELSIF f->>'outcome' IN ('completed_valid','model_declined_valid') THEN sample:=true;
        END IF;
    END IF;
    INSERT INTO spine.inference_attempt_settlements(tenant_id,attempt_id,settlement_id,facts,health_sample)
        VALUES(t,i,s,f,sample) RETURNING * INTO old;
    -- No sample and no probe means no global health write at all.
    IF sample IS NULL AND (p.decision IS NULL OR p.decision<>'probe') THEN RETURN old; END IF;
    SELECT * INTO h FROM spine.provider_health WHERE provider=a.provider FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Attempt health admission has no provider row'; END IF;
    stamp:=clock_timestamp();
    ours:=p.decision='probe' AND ROW(h.probe_tenant_id,h.probe_attempt_id,h.probe_nonce)
        IS NOT DISTINCT FROM ROW(t,i,p.probe_nonce);
    IF sample IS NOT NULL THEN
        IF jsonb_typeof(h.outcomes)<>'array' THEN RAISE EXCEPTION 'Existing breaker window unavailable'; END IF;
        SELECT coalesce(jsonb_agg(value ORDER BY n),'[]'::jsonb) INTO outcomes FROM (
            SELECT value,n FROM jsonb_array_elements(h.outcomes||jsonb_build_array(jsonb_build_array(sample,f->'latency_ms')))
                WITH ORDINALITY AS x(value,n) ORDER BY n DESC LIMIT 10) last_window;
        FOR v IN SELECT value FROM jsonb_array_elements(outcomes) LOOP
            IF jsonb_typeof(v)<>'array' OR jsonb_array_length(v)<>2
               OR jsonb_typeof(v->0)<>'boolean'
               OR (v->1<>'null'::jsonb AND (jsonb_typeof(v->1)<>'number'
                   OR (v->>1)!~'^(0|[1-9][0-9]{0,18})$'
                   OR (v->>1)::numeric>9223372036854775807)) THEN
                RAISE EXCEPTION 'Existing breaker sample unavailable';
            END IF;
        END LOOP;
        count_samples:=jsonb_array_length(outcomes);
        SELECT count(*) INTO bad FROM jsonb_array_elements(outcomes) x
            WHERE x->0='false'::jsonb OR (x->1<>'null'::jsonb AND (x->>1)::numeric>=20000);
        UPDATE spine.provider_health SET outcomes=settle_fictional_inference_attempt.outcomes,
            opened_at=CASE WHEN count_samples<4 THEN opened_at
                           WHEN bad::numeric/count_samples>=0.5 THEN stamp ELSE NULL END,
            updated_at=stamp WHERE provider=a.provider;
    END IF;
    -- An unrelated old sample may update the window but cannot clear or renew
    -- a successor's probe. Its acquisition clock never follows updated_at.
    IF ours THEN
        UPDATE spine.provider_health SET probing=false,probe_tenant_id=NULL,probe_attempt_id=NULL,
            probe_nonce=NULL,probe_acquired_at=NULL,updated_at=stamp WHERE provider=a.provider;
    END IF;
    RETURN old;
END $$;

CREATE FUNCTION spine.guard_inference_attempt_history() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP<>'INSERT' OR current_user IS DISTINCT FROM
       (SELECT pg_get_userbyid(relowner) FROM pg_class WHERE oid=TG_RELID) THEN
        RAISE EXCEPTION 'Attempt outcome history is owned and immutable' USING ERRCODE='42501';
    END IF;
    RETURN NEW;
END $$;
DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['inference_attempts','inference_attempt_health_admissions',
                            'inference_attempt_probe_releases','inference_attempt_settlements'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY inference_attempt_tenant ON spine.%I USING(tenant_id=spine.current_tenant()) '
                       'WITH CHECK(tenant_id=spine.current_tenant())',n);
        IF n<>'inference_attempts' THEN
            EXECUTE format('CREATE TRIGGER inference_attempt_history BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                           'FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt_history()',n);
            EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_attempt_history',n);
        END IF;
        EXECUTE format('CREATE TRIGGER inference_attempt_no_truncate BEFORE TRUNCATE ON spine.%I '
                       'FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_attempt_no_truncate',n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
    END LOOP;
END $$;
ALTER TABLE spine.inference_attempts ENABLE ALWAYS TRIGGER inference_attempt_guard;
ALTER TABLE spine.inference_attempt_scopes ENABLE ALWAYS TRIGGER inference_attempt_scope_guard;
ALTER TABLE spine.inference_attempt_scopes ENABLE ALWAYS TRIGGER inference_attempt_scope_no_truncate;
ALTER TABLE spine.inference_attempt_scopes ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.inference_attempt_scopes FORCE ROW LEVEL SECURITY;
CREATE POLICY inference_attempt_scope_tenant ON spine.inference_attempt_scopes USING(EXISTS(
    SELECT 1 FROM spine.inference_qualification_scopes q WHERE q.scope_id=inference_attempt_scopes.scope_id
        AND q.tenant_id=spine.current_tenant()));
REVOKE ALL ON spine.inference_attempt_scopes FROM PUBLIC,spine_app;
REVOKE ALL ON FUNCTION spine.inference_health_protocol(),spine.assert_fictional_attempt_scope(uuid,uuid),
    spine.guard_inference_attempt_scope(),spine.check_fictional_attempt_binding(spine.inference_attempts,boolean),
    spine.guard_inference_attempt(),spine.lock_fictional_attempt(uuid,uuid,boolean),
    spine.guard_owned_provider_health(),spine.assert_fictional_attempt_time(spine.inference_attempts),
    spine.revalidate_fictional_attempt_health(uuid,uuid),
    spine.admit_fictional_attempt_health(uuid,uuid),
    spine.release_fictional_attempt_probe(uuid,uuid),spine.inference_settlement_facts_valid(jsonb),
    spine.settle_fictional_inference_attempt(uuid,uuid,uuid,jsonb),spine.guard_inference_attempt_history()
    FROM PUBLIC,spine_app;
COMMIT;
