-- Prospective, unnumbered retained pass mechanics. No production grants.
BEGIN;
CREATE TABLE spine.understanding_pass_heads (
    tenant_id uuid NOT NULL, card_id uuid NOT NULL,
    generation bigint NOT NULL DEFAULT 0 CHECK(generation>=0), pass_id uuid,
    PRIMARY KEY(tenant_id,card_id),
    FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
    CHECK((generation=0)=(pass_id IS NULL))
);
CREATE TABLE spine.understanding_passes (
    tenant_id uuid NOT NULL, card_id uuid NOT NULL, pass_id uuid NOT NULL UNIQUE,
    generation bigint NOT NULL CHECK(generation>0), capture_id uuid, basis jsonb,
    producer text NOT NULL DEFAULT 'understand.pipeline' CHECK(producer='understand.pipeline'),
    started_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    assembling_xid xid8 NOT NULL DEFAULT pg_current_xact_id(),
    PRIMARY KEY(tenant_id,card_id,pass_id), UNIQUE(tenant_id,card_id,generation),
    FOREIGN KEY(tenant_id,card_id) REFERENCES spine.understanding_pass_heads(tenant_id,card_id),
    CHECK((capture_id IS NULL)=(basis IS NULL))
);
ALTER TABLE spine.understanding_pass_heads ADD CONSTRAINT understanding_head_pass
    FOREIGN KEY(tenant_id,card_id,pass_id) REFERENCES spine.understanding_passes(tenant_id,card_id,pass_id);
ALTER TABLE spine.ai_runs ADD COLUMN understanding_pass_id uuid;
ALTER TABLE spine.ai_runs ADD CONSTRAINT understanding_run_pass
    FOREIGN KEY(tenant_id,card_id,understanding_pass_id)
    REFERENCES spine.understanding_passes(tenant_id,card_id,pass_id);
CREATE INDEX understanding_runs_by_pass ON spine.ai_runs(tenant_id,card_id,understanding_pass_id);
CREATE TABLE spine.understanding_pass_conclusions (
    tenant_id uuid NOT NULL, card_id uuid NOT NULL, pass_id uuid NOT NULL,
    staging_id uuid NOT NULL UNIQUE, staging_seq bigint NOT NULL,
    literal text NOT NULL CHECK(literal IN ('understand.pipeline_completed','understand.pipeline_degraded')),
    run_refs jsonb NOT NULL, route text NOT NULL CHECK(route IN ('continue','triage_review')),
    PRIMARY KEY(tenant_id,card_id,pass_id),
    FOREIGN KEY(tenant_id,card_id,pass_id) REFERENCES spine.understanding_passes(tenant_id,card_id,pass_id)
    -- No FK to erasable raw staging, raw reports or mutable source revisions.
);

CREATE FUNCTION spine.understanding_uuid_text(v jsonb) RETURNS boolean
LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
SELECT jsonb_typeof(v)='string' AND (v#>>'{}')~'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
$$;
CREATE FUNCTION spine.understanding_metadata_shape(b jsonb) RETURNS boolean
LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE k text; item jsonb; part jsonb; i integer;
BEGIN
    IF jsonb_typeof(b)<>'object' OR (SELECT array_agg(key ORDER BY key) FROM jsonb_object_keys(b) key)
       IS DISTINCT FROM ARRAY['ancestry','cards','deks','graph_nodes','graph_release','receipts',
                             'reports','taxonomy_leaves','taxonomy_release','versions'] THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['reports','versions','ancestry','receipts','cards','deks','graph_nodes','taxonomy_leaves'] LOOP
        IF jsonb_typeof(b->k)<>'array' OR jsonb_array_length(b->k)>
           (CASE WHEN k IN ('ancestry','graph_nodes','taxonomy_leaves') THEN 4096 ELSE 512 END) THEN RETURN false; END IF;
    END LOOP;
    IF jsonb_array_length(b->'reports')=0 OR jsonb_array_length(b->'cards')=0
       OR jsonb_array_length(b->'taxonomy_leaves')=0 THEN RETURN false; END IF;
    IF NOT(jsonb_typeof(b->'graph_release') IN ('null','string'))
       OR jsonb_typeof(b->'taxonomy_release')<>'string'
       OR length(b->>'taxonomy_release') NOT BETWEEN 1 AND 512 THEN RETURN false; END IF;
    IF jsonb_typeof(b->'graph_release')='string' AND length(b->>'graph_release') NOT BETWEEN 1 AND 512 THEN RETURN false; END IF;
    FOREACH k IN ARRAY ARRAY['graph_nodes','taxonomy_leaves'] LOOP
        FOR item IN SELECT value FROM jsonb_array_elements(b->k) LOOP
            IF jsonb_typeof(item)<>'string' OR length(item#>>'{}') NOT BETWEEN 1 AND 512 THEN RETURN false; END IF;
        END LOOP;
    END LOOP;
    FOR item IN SELECT value FROM jsonb_array_elements(b->'cards') LOOP
        IF spine.understanding_uuid_text(item) IS NOT TRUE THEN RETURN false; END IF;
    END LOOP;
    FOREACH k IN ARRAY ARRAY['reports','ancestry','receipts','deks'] LOOP
        FOR item IN SELECT value FROM jsonb_array_elements(b->k) LOOP
            IF jsonb_typeof(item)<>'array' OR jsonb_array_length(item)<>
               (CASE WHEN k IN ('reports','receipts') THEN 3 ELSE 2 END) THEN RETURN false; END IF;
            FOR i IN 0..jsonb_array_length(item)-1 LOOP
                IF k='reports' AND i=2 AND item->i='null'::jsonb THEN CONTINUE; END IF;
                IF spine.understanding_uuid_text(item->i) IS NOT TRUE THEN RETURN false; END IF;
            END LOOP;
        END LOOP;
    END LOOP;
    FOR item IN SELECT value FROM jsonb_array_elements(b->'versions') LOOP
        IF jsonb_typeof(item)<>'array' OR jsonb_array_length(item)<>4
           OR item->>0 NOT IN ('report','receipt','dek')
           OR spine.understanding_uuid_text(item->1) IS NOT TRUE
           OR jsonb_typeof(item->2)<>'number' OR (item->>2)!~'^[1-9][0-9]{0,18}$'
           OR item->3<>'true'::jsonb THEN RETURN false; END IF;
    END LOOP;
    RETURN true;
END $$;

CREATE FUNCTION spine.guard_understanding_pass() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE h bigint; p uuid; body jsonb; e spine.event_staging%ROWTYPE; step_name text; run_text text;
BEGIN
    IF TG_OP IN ('DELETE','TRUNCATE') OR (TG_OP='UPDATE' AND TG_TABLE_NAME<>'understanding_pass_heads') THEN
        RAISE EXCEPTION 'Understanding pass history is immutable';
    END IF;
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
       OR spine.case_source_fence_mode(NEW.tenant_id)<>'admission' THEN
        RAISE EXCEPTION 'Understanding pass requires owned admission';
    END IF;
    PERFORM spine.enter_case_security_admission(NEW.tenant_id);
    PERFORM card_id FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Understanding card is unavailable'; END IF;
    IF TG_TABLE_NAME='understanding_pass_heads' THEN
        IF TG_OP='INSERT' THEN
            IF NEW.generation<>0 OR NEW.pass_id IS NOT NULL THEN RAISE EXCEPTION 'Understanding head starts empty'; END IF;
        ELSE
            IF ROW(NEW.tenant_id,NEW.card_id) IS DISTINCT FROM ROW(OLD.tenant_id,OLD.card_id)
               OR NEW.generation<>OLD.generation+1 OR NOT EXISTS(
                   SELECT 1 FROM spine.understanding_passes WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id
                    AND pass_id=NEW.pass_id AND generation=NEW.generation AND assembling_xid=pg_current_xact_id()) THEN
                RAISE EXCEPTION 'Understanding head advances to its newly assembled pass';
            END IF;
        END IF;
    ELSE
        SELECT generation,pass_id INTO h,p FROM spine.understanding_pass_heads
            WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR UPDATE;
        IF NOT FOUND THEN RAISE EXCEPTION 'Understanding head is unavailable'; END IF;
        IF TG_TABLE_NAME='understanding_passes' THEN
            IF NEW.generation<>h+1 OR NEW.assembling_xid<>pg_current_xact_id()
               OR (NEW.basis IS NOT NULL AND spine.understanding_metadata_shape(NEW.basis) IS NOT TRUE) THEN
                RAISE EXCEPTION 'Invalid understanding start';
            END IF;
            IF NEW.basis IS NOT NULL THEN
                IF NOT EXISTS(SELECT 1 FROM spine.releases WHERE release_id=NEW.basis->>'taxonomy_release' AND kind='taxonomy')
                   OR EXISTS(SELECT 1 FROM jsonb_array_elements_text(NEW.basis->'taxonomy_leaves') AS l(value)
                       WHERE NOT EXISTS(SELECT 1 FROM spine.taxonomy_leaves t
                           WHERE t.release_id=NEW.basis->>'taxonomy_release' AND t.leaf=l.value))
                   OR (NEW.basis->'graph_release'='null'::jsonb AND NEW.basis->'graph_nodes'<>'[]'::jsonb)
                   OR (NEW.basis->'graph_release'<>'null'::jsonb AND NOT EXISTS(
                       SELECT 1 FROM graph.releases WHERE tenant_id=NEW.tenant_id
                           AND release_id=NEW.basis->>'graph_release'))
                   OR EXISTS(SELECT 1 FROM jsonb_array_elements_text(NEW.basis->'graph_nodes') AS n(value)
                       WHERE NOT EXISTS(SELECT 1 FROM graph.nodes g WHERE g.tenant_id=NEW.tenant_id
                           AND g.release_id=NEW.basis->>'graph_release' AND g.node_id=n.value)) THEN
                    RAISE EXCEPTION 'Understanding metadata must contain existing release identities';
                END IF;
            END IF;
        ELSE
            SELECT basis INTO body FROM spine.understanding_passes
                WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND pass_id=NEW.pass_id;
            IF NOT FOUND THEN RAISE EXCEPTION 'Understanding pass is unavailable'; END IF;
            IF jsonb_typeof(NEW.run_refs)<>'object' OR (SELECT count(*) FROM jsonb_object_keys(NEW.run_refs))>8 THEN
                RAISE EXCEPTION 'Invalid understanding run map';
            END IF;
            FOR step_name,run_text IN SELECT key,value FROM jsonb_each_text(NEW.run_refs) LOOP
                IF step_name NOT IN ('u1','u2','u3','u4','u5','u6','u7','u8')
                   OR spine.understanding_uuid_text(NEW.run_refs->step_name) IS NOT TRUE
                   OR NOT EXISTS(SELECT 1 FROM spine.ai_runs WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id
                       AND understanding_pass_id=NEW.pass_id AND step=step_name AND run_id=run_text::uuid) THEN
                    RAISE EXCEPTION 'Understanding map must name actual same-pass runs';
                END IF;
            END LOOP;
            SELECT * INTO e FROM spine.event_staging WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id FOR SHARE;
            IF NOT FOUND OR e.card_id IS DISTINCT FROM NEW.card_id OR e.literal<>NEW.literal
               OR e.staging_seq<>NEW.staging_seq OR e.folded
               OR e.payload->'_actor' IS DISTINCT FROM '{"type":"system_job","ref":"understand.pipeline"}'::jsonb
               OR e.payload->'needs_operator' IS DISTINCT FROM to_jsonb(NEW.route='triage_review') THEN
                RAISE EXCEPTION 'Understanding conclusion must bind actual pending source';
            END IF;
            IF body IS NULL AND (NEW.run_refs<>'{}'::jsonb OR NEW.literal<>'understand.pipeline_degraded'
                OR NEW.route<>'triage_review' OR jsonb_typeof(e.payload->'build_failed') IS DISTINCT FROM 'string'
                OR length(e.payload->>'build_failed')=0) THEN
                RAISE EXCEPTION 'Unavailable capture cannot acquire a qualified conclusion';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE FUNCTION spine.require_understanding_head() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NOT EXISTS(SELECT 1 FROM spine.understanding_pass_heads
        WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id AND generation>=NEW.generation) THEN
        RAISE EXCEPTION 'Understanding start must publish its head';
    END IF;
    RETURN NULL;
END $$;

CREATE FUNCTION spine.guard_understanding_run() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
DECLARE b jsonb; refs jsonb;
BEGIN
    IF TG_RELID<>'spine.ai_runs'::regclass OR TG_WHEN<>'BEFORE' OR TG_LEVEL<>'ROW' OR TG_OP<>'INSERT' THEN
        RAISE EXCEPTION 'Unbound understanding run guard';
    END IF;
    IF NEW.understanding_pass_id IS NULL THEN RETURN NEW; END IF;
    IF NEW.tenant_id IS DISTINCT FROM spine.current_tenant()
       OR spine.case_source_fence_mode(NEW.tenant_id) NOT IN ('write','admission') THEN
        RAISE EXCEPTION 'Understanding run requires owned source write';
    END IF;
    PERFORM spine.enter_case_source_write(NEW.tenant_id);
    PERFORM card_id FROM spine.cards WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR KEY SHARE;
    PERFORM generation FROM spine.understanding_pass_heads WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id FOR SHARE;
    SELECT basis INTO b FROM spine.understanding_passes WHERE tenant_id=NEW.tenant_id AND card_id=NEW.card_id
        AND pass_id=NEW.understanding_pass_id FOR SHARE;
    IF NOT FOUND OR b IS NULL THEN RAISE EXCEPTION 'Understanding run requires its actual captured pass'; END IF;
    SELECT jsonb_agg(to_jsonb('report:'||(r.value->>0)) ORDER BY r.ordinality) INTO refs
        FROM jsonb_array_elements(b->'reports') WITH ORDINALITY r(value,ordinality);
    IF NEW.source_refs IS DISTINCT FROM refs OR NEW.input_refs IS DISTINCT FROM
       (CASE WHEN NEW.step='u2' THEN refs||jsonb_build_array('taxonomy:'||(b->>'taxonomy_release')) ELSE refs END) THEN
        RAISE EXCEPTION 'Understanding run references differ from captured inputs';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_understanding_run BEFORE INSERT ON spine.ai_runs
    FOR EACH ROW EXECUTE FUNCTION spine.guard_understanding_run();
ALTER TABLE spine.ai_runs ENABLE ALWAYS TRIGGER zz_understanding_run;

CREATE FUNCTION spine.guard_understanding_source() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP='INSERT' THEN
        -- AFTER actual unique-key arbitration; a new statement in this
        -- VOLATILE function sees a winner's committed reservation at RC.
        IF current_setting('transaction_isolation')<>'read committed' THEN
            RAISE EXCEPTION 'Understanding identity check requires READ COMMITTED';
        END IF;
        -- FORCE RLS and invoker privileges deliberately reserve a source only
        -- in its original tenant. This is not global raw UUID reservation.
        IF EXISTS(SELECT 1 FROM spine.understanding_pass_conclusions
                  WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id) THEN
            RAISE EXCEPTION 'A retained understanding source identity cannot be reused';
        END IF;
    ELSE
        IF EXISTS(SELECT 1 FROM spine.understanding_pass_conclusions
                  WHERE tenant_id=OLD.tenant_id AND staging_id=OLD.staging_id)
           AND ROW(NEW.staging_id,NEW.tenant_id,NEW.card_id,NEW.literal,NEW.payload,NEW.staging_seq)
               IS DISTINCT FROM ROW(OLD.staging_id,OLD.tenant_id,OLD.card_id,OLD.literal,OLD.payload,OLD.staging_seq) THEN
            RAISE EXCEPTION 'Retained understanding source cannot change';
        END IF;
        IF NEW.staging_id IS DISTINCT FROM OLD.staging_id AND EXISTS(
            SELECT 1 FROM spine.understanding_pass_conclusions
            WHERE tenant_id=NEW.tenant_id AND staging_id=NEW.staging_id) THEN
            RAISE EXCEPTION 'A retained understanding source identity cannot be reused';
        END IF;
    END IF;
    RETURN NULL;
END $$;
CREATE TRIGGER zz_understanding_source AFTER INSERT OR UPDATE ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.guard_understanding_source();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER zz_understanding_source;

DO $$ DECLARE n text; BEGIN
    FOREACH n IN ARRAY ARRAY['understanding_pass_heads','understanding_passes','understanding_pass_conclusions'] LOOP
        EXECUTE format('ALTER TABLE spine.%I ENABLE ROW LEVEL SECURITY',n);
        EXECUTE format('ALTER TABLE spine.%I FORCE ROW LEVEL SECURITY',n);
        EXECUTE format('CREATE POLICY tenant_isolation ON spine.%I USING(tenant_id=spine.current_tenant())',n);
        EXECUTE format('CREATE TRIGGER understanding_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                       'FOR EACH ROW EXECUTE FUNCTION spine.guard_understanding_pass()',n);
        EXECUTE format('CREATE TRIGGER understanding_no_truncate BEFORE TRUNCATE ON spine.%I '
                       'FOR EACH STATEMENT EXECUTE FUNCTION spine.guard_understanding_pass()',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER understanding_guard',n);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER understanding_no_truncate',n);
        EXECUTE format('REVOKE ALL ON spine.%I FROM PUBLIC,spine_app',n);
    END LOOP;
END $$;
CREATE CONSTRAINT TRIGGER understanding_started_head AFTER INSERT ON spine.understanding_passes
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.require_understanding_head();
ALTER TABLE spine.understanding_passes ENABLE ALWAYS TRIGGER understanding_started_head;
REVOKE ALL ON FUNCTION spine.understanding_uuid_text(jsonb),spine.understanding_metadata_shape(jsonb),
    spine.guard_understanding_pass(),spine.require_understanding_head(),spine.guard_understanding_run(),
    spine.guard_understanding_source() FROM PUBLIC,spine_app;
COMMIT;
