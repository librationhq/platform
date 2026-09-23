-- UNNUMBERED prospective concurrency foundation, no production grants/seeds.
-- Requires the selected 127-file historical/member-target schema closure.
BEGIN;

CREATE TABLE spine.case_security_fences (
    tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id)
);
ALTER TABLE spine.case_security_fences ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.case_security_fences FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.case_security_fences
    USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.case_security_fences FROM PUBLIC,spine_app;

CREATE FUNCTION spine.keep_case_security_fence() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN RAISE EXCEPTION 'Source fence identities are immutable'; END $$;
CREATE TRIGGER keep_case_security_fence BEFORE UPDATE OR DELETE OR TRUNCATE
    ON spine.case_security_fences FOR EACH STATEMENT
    EXECUTE FUNCTION spine.keep_case_security_fence();
ALTER TABLE spine.case_security_fences ENABLE ALWAYS TRIGGER keep_case_security_fence;

-- This marker enforces the cooperating transaction's mode order, not authority.
-- SET LOCAL follows savepoint rollback/release. The owner nonce prevents reuse
-- of a prior owner's marker. SQL can check a declaration, not Python's registry;
-- the Python entry checks the actual captured registry on every call.
CREATE FUNCTION spine.case_source_fence_mode(t uuid) RETURNS text
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
DECLARE owner_nonce text:=current_setting('app.tenant_transaction',true);
        marker text:=coalesce(current_setting('app.case_source_fence',true),'');
        prefix text;
BEGIN
    IF t IS NULL OR t IS DISTINCT FROM spine.current_tenant()
       OR current_setting('transaction_isolation')<>'read committed'
       OR owner_nonce IS NULL
       OR owner_nonce !~ '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' THEN
        RAISE EXCEPTION 'Source fence context is unavailable' USING ERRCODE='PFS03';
    END IF;
    prefix:=owner_nonce||':'||t::text||':';
    IF marker='' THEN RETURN 'none'; END IF;
    IF marker=prefix||'write' THEN RETURN 'write'; END IF;
    IF marker=prefix||'admission' THEN RETURN 'admission'; END IF;
    RAISE EXCEPTION 'Source fence mode scope is stale or malformed' USING ERRCODE='PFS03';
END $$;

CREATE FUNCTION spine.enter_case_source_write(t uuid) RETURNS void
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
DECLARE mode text;
BEGIN
    mode:=spine.case_source_fence_mode(t);
    -- ALWAYS acquire a real lock, including the already-admitted path.
    PERFORM tenant_id FROM spine.case_security_fences WHERE tenant_id=t FOR KEY SHARE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Tenant source fence is unavailable' USING ERRCODE='PFS02';
    END IF;
    IF mode<>'admission' THEN
        PERFORM set_config('app.case_source_fence',
            current_setting('app.tenant_transaction')||':'||t::text||':write',true);
    END IF;
END $$;

CREATE FUNCTION spine.enter_case_security_admission(t uuid) RETURNS void
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
DECLARE mode text;
BEGIN
    mode:=spine.case_source_fence_mode(t);
    -- Refuse BEFORE requesting any UPDATE lock: no shared-to-exclusive wait.
    IF mode='write' THEN
        RAISE EXCEPTION 'Source writer cannot upgrade to admission' USING ERRCODE='PFS01';
    END IF;
    -- The marker is never a lock witness, even when it says admission.
    PERFORM tenant_id FROM spine.case_security_fences WHERE tenant_id=t FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Tenant source fence is unavailable' USING ERRCODE='PFS02';
    END IF;
    PERFORM set_config('app.case_source_fence',
        current_setting('app.tenant_transaction')||':'||t::text||':admission',true);
END $$;

CREATE FUNCTION spine.source_write_statement_fence() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    PERFORM spine.enter_case_source_write(spine.current_tenant());
    RETURN NULL;
END $$;

CREATE FUNCTION spine.source_write_tenant_coherence() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN
    IF TG_OP<>'INSERT' AND OLD.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Source row tenant differs from fence' USING ERRCODE='PFS03';
    END IF;
    IF TG_OP<>'DELETE' AND NEW.tenant_id IS DISTINCT FROM spine.current_tenant() THEN
        RAISE EXCEPTION 'Source row tenant differs from fence' USING ERRCODE='PFS03';
    END IF;
    IF TG_OP='DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END $$;

CREATE FUNCTION spine.source_write_no_truncate() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
BEGIN RAISE EXCEPTION 'A tenant source fence cannot admit TRUNCATE'; END $$;

-- The exact finite set. This catches new set members as well as updates and
-- deletes, including new nodes/edges in an ALREADY existing graph release.
-- Statement guards precede tuples, but cannot precede a caller's prior row
-- locks/reads: actual entry adapters remain necessary. No protected/copy or
-- notice-table closure is asserted by this set.
DO $$ DECLARE relation_name text; BEGIN
    FOREACH relation_name IN ARRAY ARRAY[
        'reports','intake_receipts','report_card_ancestry','cards','dek_registry',
        'graph_releases','graph_nodes','graph_edges'] LOOP
        EXECUTE format('CREATE TRIGGER aa_source_write_fence BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                       'FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_statement_fence()',relation_name);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_source_write_fence',relation_name);
        EXECUTE format('CREATE TRIGGER aa_source_write_tenant BEFORE INSERT OR UPDATE OR DELETE ON spine.%I '
                       'FOR EACH ROW EXECUTE FUNCTION spine.source_write_tenant_coherence()',relation_name);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_source_write_tenant',relation_name);
        EXECUTE format('CREATE TRIGGER aa_source_write_no_truncate BEFORE TRUNCATE ON spine.%I '
                       'FOR EACH STATEMENT EXECUTE FUNCTION spine.source_write_no_truncate()',relation_name);
        EXECUTE format('ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER aa_source_write_no_truncate',relation_name);
    END LOOP;
END $$;

-- 0116 also grants default function EXECUTE. No implicit runtime role is seated.
-- Test/runtime roles need explicit EXECUTE on the three mode/entry functions,
-- SELECT and UPDATE(tenant_id) on the dedicated row for locking, and their
-- existing source privileges. Trigger functions remain invoker, never definer.
REVOKE ALL ON FUNCTION spine.keep_case_security_fence(),spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid),
    spine.source_write_statement_fence(),spine.source_write_tenant_coherence(),
    spine.source_write_no_truncate() FROM PUBLIC,spine_app;
COMMIT;
