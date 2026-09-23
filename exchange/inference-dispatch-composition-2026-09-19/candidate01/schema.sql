-- Prospective synthetic-loopback dispatch claims; unnumbered, not production authority.
BEGIN;
CREATE TABLE spine.inference_attempt_dispatches (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL,
    dispatch_id uuid NOT NULL UNIQUE, request_id uuid NOT NULL UNIQUE,
    capture_id uuid NOT NULL,
    physical_host text NOT NULL CHECK(physical_host='127.0.0.1'),
    physical_port integer NOT NULL CHECK(physical_port BETWEEN 1 AND 65535),
    physical_tls boolean NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,attempt_id),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_attempts
);
CREATE TABLE spine.inference_attempt_dispatch_phases (
    tenant_id uuid NOT NULL, attempt_id uuid NOT NULL,
    phase text NOT NULL CHECK(phase IN ('prepared','before_connect','before_request')),
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    PRIMARY KEY(tenant_id,attempt_id,phase),
    FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.inference_attempt_dispatches
);
COMMENT ON TABLE spine.inference_attempt_dispatches IS
'Fictional request identity and explicit physical loopback substitution. No request content/hash, actual transmission claim, production permission or restart-reconstructible bytes.';
COMMENT ON TABLE spine.inference_attempt_dispatch_phases IS
'Committed local phase claims on the same attempt. Commit is not atomic with network write and does not prove bytes sent. No automatic replay of an existing claim.';

CREATE FUNCTION spine.record_fictional_dispatch_phase(t uuid,i uuid,d uuid,r uuid,c uuid,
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
    IF a.step<>'u1' OR cardinality(a.dependency_run_ids)<>0 THEN
        RAISE EXCEPTION 'Accepted dependency producer is unavailable';
    END IF;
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
DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['inference_attempt_dispatches','inference_attempt_dispatch_phases'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY inference_dispatch_tenant ON spine.%I USING(tenant_id=spine.current_tenant()) '
                       'WITH CHECK(tenant_id=spine.current_tenant())',n);
        EXECUTE format('CREATE TRIGGER inference_dispatch_history BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                       'FOR EACH ROW EXECUTE FUNCTION spine.guard_inference_attempt_history()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_dispatch_history',n);
        EXECUTE format('CREATE TRIGGER inference_dispatch_no_truncate BEFORE TRUNCATE ON spine.%I '
                       'FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER inference_dispatch_no_truncate',n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
    END LOOP;
END $$;
REVOKE ALL ON FUNCTION spine.record_fictional_dispatch_phase(uuid,uuid,uuid,uuid,uuid,text,integer,boolean,text)
    FROM PUBLIC,spine_app;
COMMIT;
