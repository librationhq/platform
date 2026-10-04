-- Supplemental sender binding. Slot unallocated; no schema_migrations write.
-- Fixture declarations authorize only the fixed local transport in admitted code.
-- Invoker triggers preserve origin and serialize consent writers; no new DML rights.
BEGIN;
ALTER TABLE spine.outbox
  ADD COLUMN origin_notice_id uuid,
  ADD COLUMN origin_approval_id uuid,
  ADD COLUMN origin_bundle_id uuid,
  ADD COLUMN origin_authorize_act_id uuid,
  ADD COLUMN origin_authority_revision bigint,
  ADD COLUMN origin_source_epoch bigint,
  ADD COLUMN origin_global_source_epoch bigint,
  ADD COLUMN origin_bundle_digest bytea,
  ADD COLUMN origin_provenance_class text;
ALTER TABLE spine.outbox ADD CONSTRAINT notice_outbox_id_origin_shape CHECK (
  num_nonnulls(origin_notice_id,origin_approval_id,origin_bundle_id,origin_authorize_act_id,origin_authority_revision,origin_source_epoch,origin_global_source_epoch,origin_bundle_digest,origin_provenance_class)=0 OR (num_nonnulls(origin_notice_id,origin_approval_id,origin_bundle_id,origin_authorize_act_id,origin_authority_revision,origin_source_epoch,origin_global_source_epoch,origin_bundle_digest,origin_provenance_class)=9 AND origin_authority_revision>=0 AND origin_source_epoch>=0 AND origin_global_source_epoch>=0
  AND octet_length(origin_bundle_digest)=32 AND origin_provenance_class='fixture_declared'));
ALTER TABLE spine.outbox ADD CONSTRAINT notice_outbox_id_tenant_unique UNIQUE(tenant_id,outbox_id);
ALTER TABLE spine.outbox ADD CONSTRAINT notice_outbox_id_notice_id_fk FOREIGN KEY(tenant_id,origin_notice_id) REFERENCES spine.notices(tenant_id,notice_id);
ALTER TABLE spine.outbox ADD CONSTRAINT notice_outbox_id_approval_id_fk FOREIGN KEY(tenant_id,origin_approval_id) REFERENCES spine.approvals(tenant_id,approval_id);
ALTER TABLE spine.outbox ADD CONSTRAINT notice_outbox_id_bundle_id_fk FOREIGN KEY(tenant_id,origin_bundle_id) REFERENCES activation.notice_bundles(tenant_id,bundle_id);
ALTER TABLE spine.outbox ADD CONSTRAINT notice_outbox_id_authorize_act_id_fk FOREIGN KEY(tenant_id,origin_authorize_act_id) REFERENCES activation.notice_acts(tenant_id,act_id);
ALTER TABLE spine.delivery_projections
  ADD COLUMN origin_notice_id uuid,
  ADD COLUMN origin_approval_id uuid,
  ADD COLUMN origin_bundle_id uuid,
  ADD COLUMN origin_authorize_act_id uuid,
  ADD COLUMN origin_authority_revision bigint,
  ADD COLUMN origin_source_epoch bigint,
  ADD COLUMN origin_global_source_epoch bigint,
  ADD COLUMN origin_bundle_digest bytea,
  ADD COLUMN origin_provenance_class text,
  ADD COLUMN origin_outbox_id uuid,
  ADD COLUMN preparation_transaction_id xid8;
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_preparation_bound
  CHECK(preparation_transaction_id IS NULL OR origin_notice_id IS NOT NULL);
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_origin_shape CHECK (
  num_nonnulls(origin_notice_id,origin_approval_id,origin_bundle_id,origin_authorize_act_id,origin_authority_revision,origin_source_epoch,origin_global_source_epoch,origin_bundle_digest,origin_provenance_class,origin_outbox_id)=0 OR (num_nonnulls(origin_notice_id,origin_approval_id,origin_bundle_id,origin_authorize_act_id,origin_authority_revision,origin_source_epoch,origin_global_source_epoch,origin_bundle_digest,origin_provenance_class,origin_outbox_id)=10 AND origin_authority_revision>=0 AND origin_source_epoch>=0 AND origin_global_source_epoch>=0
  AND octet_length(origin_bundle_digest)=32 AND origin_provenance_class='fixture_declared'));
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_tenant_unique UNIQUE(tenant_id,delivery_id);
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_notice_id_fk FOREIGN KEY(tenant_id,origin_notice_id) REFERENCES spine.notices(tenant_id,notice_id);
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_approval_id_fk FOREIGN KEY(tenant_id,origin_approval_id) REFERENCES spine.approvals(tenant_id,approval_id);
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_bundle_id_fk FOREIGN KEY(tenant_id,origin_bundle_id) REFERENCES activation.notice_bundles(tenant_id,bundle_id);
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_authorize_act_id_fk FOREIGN KEY(tenant_id,origin_authorize_act_id) REFERENCES activation.notice_acts(tenant_id,act_id);
ALTER TABLE spine.delivery_projections ADD CONSTRAINT notice_delivery_id_outbox_id_fk FOREIGN KEY(tenant_id,origin_outbox_id) REFERENCES spine.outbox(tenant_id,outbox_id);

-- Preserve the controlling 0089 whole-row history law. The earlier ALWAYS
-- aa_notice_origin guard alone derives and protects the preparation marker;
-- its server-derived change is the sole additional whole-row exclusion.
-- Every other byte of the 0089 declaration/body is retained. No attachment,
-- owner, ACL, security setting or legal state edge is changed here.
CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    mutable text[] := ARRAY['state', 'detail', 'receipt_ref',
                            'attempt_count', 'updated_at',
                            'first_fetched_at', 'fetch_count',
                            'deferred_until', 'accepted_at', 'preparation_transaction_id'];
BEGIN
    IF (to_jsonb(NEW) - mutable) IS DISTINCT FROM (to_jsonb(OLD) - mutable)
    THEN
        RAISE EXCEPTION 'delivery %: who was messaged, on what channel, at '
            'what address, under which notice, and the capability token '
            'that addresses their page — all history, not fields. Only '
            'state (through the edge list), detail, the once-filled '
            'receipt, the fetch record, the deferral clock, and the '
            'mover''s bookkeeping may change', OLD.delivery_id;
    END IF;
    IF OLD.receipt_ref IS NOT NULL
       AND NEW.receipt_ref IS DISTINCT FROM OLD.receipt_ref THEN
        RAISE EXCEPTION 'delivery %: the provider receipt is what a '
            'carrier answer is matched against — it fills once and never '
            'moves', OLD.delivery_id;
    END IF;
    -- 0089's ONE addition: the accept moment is the anchor Q-28's
    -- prefetch window measures from, and an anchor that can be re-dated
    -- is the defect that migration cured. Email reaches an accept-class
    -- rung TWICE (`dispatched`, then `gateway_accepted` when the MX
    -- answers) — the second one dies here.
    IF OLD.accepted_at IS NOT NULL
       AND NEW.accepted_at IS DISTINCT FROM OLD.accepted_at THEN
        RAISE EXCEPTION 'delivery %: the accept moment was % — it is the '
            'anchor a suppression window measures from and it fills once, '
            'because a later provider event is not a second accept',
            OLD.delivery_id, OLD.accepted_at;
    END IF;
    IF OLD.first_fetched_at IS NOT NULL
       AND NEW.first_fetched_at IS DISTINCT FROM OLD.first_fetched_at THEN
        RAISE EXCEPTION 'delivery %: the first fetch already happened at % '
            '— a later tap is counted, never re-dated', OLD.delivery_id,
            OLD.first_fetched_at;
    END IF;
    IF NEW.fetch_count < OLD.fetch_count THEN
        RAISE EXCEPTION 'delivery %: fetches are counted forward only',
            OLD.delivery_id;
    END IF;
    IF OLD.deferred_until IS NOT NULL AND NEW.deferred_until IS NOT NULL
       AND NEW.deferred_until > OLD.deferred_until THEN
        RAISE EXCEPTION 'delivery %: a deferral may be lifted or brought '
            'forward, never pushed back — a hold that can always be '
            'extended is a drop with a clock on it', OLD.delivery_id;
    END IF;
    IF (OLD.state, NEW.state) IN (
        ('queued','sending'),
        -- D6's ONE addition: a held row ends WITH its notice — withdrawn
        -- before sending, its reason in detail, the human's act sealed
        -- beside it as notice.resolved/expired.
        ('queued','endpoint_suppressed'),
        -- 0088's ONE addition: the ESP accept's own rung. `dispatched`
        -- had four ways OUT and no way IN, so §5.6a's email row was
        -- unreachable and an ESP's "accepted" was recorded at the rung
        -- only the recipient's MX can grant.
        ('sending','dispatched'),
        ('sending','gateway_accepted'), ('sending','failed'),
        ('sending','outcome_ambiguous'),
        ('gateway_accepted','carrier_delivered'),
        ('gateway_accepted','failed'),
        ('gateway_accepted','confirmed_read'),
        ('carrier_delivered','confirmed_read'),
        ('dispatched','gateway_accepted'), ('dispatched','failed'),
        ('dispatched','confirmed_read'), ('dispatched','outcome_ambiguous')
    ) OR OLD.state = NEW.state THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'delivery % may not move % → %: the honest-state '
        'machine has no such edge — a record that walked it would be '
        'dressing one fact as another', OLD.delivery_id, OLD.state,
        NEW.state;
END $$;

CREATE TABLE activation.notice_delivery_admissions (
  tenant_id uuid NOT NULL,
  delivery_id uuid NOT NULL,
  outbox_id uuid NOT NULL,
  observed_authority_revision bigint NOT NULL CHECK(observed_authority_revision>=0),
  observed_at timestamptz NOT NULL,
  provenance_class text NOT NULL CHECK(provenance_class='fixture_declared'),
  PRIMARY KEY(tenant_id,delivery_id),
  FOREIGN KEY(tenant_id,delivery_id) REFERENCES spine.delivery_projections(tenant_id,delivery_id),
  FOREIGN KEY(tenant_id,outbox_id) REFERENCES spine.outbox(tenant_id,outbox_id)
);
ALTER TABLE activation.notice_delivery_admissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE activation.notice_delivery_admissions FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON activation.notice_delivery_admissions
  USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());

CREATE FUNCTION activation.notice_outbox_origin_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_notice uuid; v_approval uuid; d record;
BEGIN
  IF TG_RELID <> 'spine.outbox'::regclass OR TG_LEVEL <> 'ROW' OR TG_WHEN <> 'BEFORE' OR TG_OP NOT IN ('INSERT','UPDATE','DELETE') THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF TG_OP<>'INSERT' THEN
    IF OLD.origin_notice_id IS NOT NULL THEN
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
    END IF;
  END IF;
  IF TG_OP='DELETE' THEN IF OLD.origin_notice_id IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF; RETURN OLD; END IF;
  IF TG_OP='INSERT' THEN IF num_nonnulls(NEW.origin_notice_id,NEW.origin_approval_id,NEW.origin_bundle_id,NEW.origin_authorize_act_id,NEW.origin_authority_revision,NEW.origin_source_epoch,NEW.origin_global_source_epoch,NEW.origin_bundle_digest,NEW.origin_provenance_class) <> 0 THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF; RETURN NEW; END IF;
  IF OLD.origin_notice_id IS NOT NULL AND ((OLD.origin_notice_id,OLD.origin_approval_id,OLD.origin_bundle_id,OLD.origin_authorize_act_id,OLD.origin_authority_revision,OLD.origin_source_epoch,OLD.origin_global_source_epoch,OLD.origin_bundle_digest,OLD.origin_provenance_class) IS DISTINCT FROM (NEW.origin_notice_id,NEW.origin_approval_id,NEW.origin_bundle_id,NEW.origin_authorize_act_id,NEW.origin_authority_revision,NEW.origin_source_epoch,NEW.origin_global_source_epoch,NEW.origin_bundle_digest,NEW.origin_provenance_class) OR (OLD.tenant_id,OLD.outbox_id,OLD.payload_ref,OLD.side_effect_type) IS DISTINCT FROM (NEW.tenant_id,NEW.outbox_id,NEW.payload_ref,NEW.side_effect_type)) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF NOT (OLD.state='pending' AND NEW.state='claimed') THEN
    IF (OLD.origin_notice_id,OLD.origin_approval_id,OLD.origin_bundle_id,OLD.origin_authorize_act_id,OLD.origin_authority_revision,OLD.origin_source_epoch,OLD.origin_global_source_epoch,OLD.origin_bundle_digest,OLD.origin_provenance_class) IS DISTINCT FROM (NEW.origin_notice_id,NEW.origin_approval_id,NEW.origin_bundle_id,NEW.origin_authorize_act_id,NEW.origin_authority_revision,NEW.origin_source_epoch,NEW.origin_global_source_epoch,NEW.origin_bundle_digest,NEW.origin_provenance_class) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF; RETURN NEW; END IF;
  IF OLD.origin_notice_id IS NULL AND num_nonnulls(NEW.origin_notice_id,NEW.origin_approval_id,NEW.origin_bundle_id,NEW.origin_authorize_act_id,NEW.origin_authority_revision,NEW.origin_source_epoch,NEW.origin_global_source_epoch,NEW.origin_bundle_digest,NEW.origin_provenance_class)<>0 THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF jsonb_typeof(NEW.payload_ref) <> 'object' OR jsonb_typeof(NEW.payload_ref->'notice_id') IS DISTINCT FROM 'string' THEN RETURN NEW; END IF;
  BEGIN v_notice:=(NEW.payload_ref->>'notice_id')::uuid; EXCEPTION WHEN invalid_text_representation THEN RETURN NEW; END;
  IF v_notice IS NULL THEN RETURN NEW; END IF;
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
  SELECT n.approval_id INTO v_approval FROM spine.notices n WHERE n.tenant_id=NEW.tenant_id AND n.notice_id=v_notice;
  IF NOT FOUND OR v_approval IS NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  SELECT * INTO d FROM activation.read_notice_authority_v1(NEW.tenant_id,v_notice,v_approval);
  IF NOT d.ok THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL=d.reason; END IF;
  IF NEW.claimed_epoch->'approval'->>'approval_id' IS DISTINCT FROM v_approval::text THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF OLD.origin_notice_id IS NOT NULL THEN
    IF (OLD.origin_notice_id,OLD.origin_approval_id,OLD.origin_bundle_id,OLD.origin_authorize_act_id,OLD.origin_source_epoch,OLD.origin_global_source_epoch,OLD.origin_bundle_digest,OLD.origin_provenance_class) IS DISTINCT FROM (d.notice_id,d.approval_id,d.bundle_id,d.authorize_act_id,d.source_epoch,d.global_source_epoch,d.bundle_digest,d.provenance_class) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
    IF d.authority_revision<OLD.origin_authority_revision THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_REVISION'; END IF;
  ELSE
    NEW.origin_notice_id:=d.notice_id;
    NEW.origin_approval_id:=d.approval_id;
    NEW.origin_bundle_id:=d.bundle_id;
    NEW.origin_authorize_act_id:=d.authorize_act_id;
    NEW.origin_authority_revision:=d.authority_revision;
    NEW.origin_source_epoch:=d.source_epoch;
    NEW.origin_global_source_epoch:=d.global_source_epoch;
    NEW.origin_bundle_digest:=d.bundle_digest;
    NEW.origin_provenance_class:=d.provenance_class;
  END IF; RETURN NEW;
END $$;

CREATE FUNCTION activation.notice_delivery_origin_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE o spine.outbox; d record;
BEGIN
  IF TG_RELID <> 'spine.delivery_projections'::regclass OR TG_LEVEL <> 'ROW' OR TG_WHEN <> 'BEFORE' OR TG_OP NOT IN ('INSERT','UPDATE','DELETE') THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF TG_OP<>'INSERT' THEN
    IF OLD.origin_notice_id IS NOT NULL THEN
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
    END IF;
  END IF;
  IF TG_OP='DELETE' THEN IF OLD.origin_notice_id IS NOT NULL THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF; RETURN OLD; END IF;
  IF TG_OP='INSERT' AND NEW.preparation_transaction_id IS NOT NULL THEN
    RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF TG_OP='UPDATE' THEN
    IF OLD.preparation_transaction_id IS DISTINCT FROM NEW.preparation_transaction_id THEN
      RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    IF (OLD.origin_notice_id,OLD.origin_approval_id,OLD.origin_bundle_id,OLD.origin_authorize_act_id,OLD.origin_authority_revision,OLD.origin_source_epoch,OLD.origin_global_source_epoch,OLD.origin_bundle_digest,OLD.origin_provenance_class,OLD.origin_outbox_id) IS DISTINCT FROM (NEW.origin_notice_id,NEW.origin_approval_id,NEW.origin_bundle_id,NEW.origin_authorize_act_id,NEW.origin_authority_revision,NEW.origin_source_epoch,NEW.origin_global_source_epoch,NEW.origin_bundle_digest,NEW.origin_provenance_class,NEW.origin_outbox_id) OR (OLD.origin_notice_id IS NOT NULL AND (OLD.tenant_id,OLD.notice_id,OLD.delivery_id) IS DISTINCT FROM (NEW.tenant_id,NEW.notice_id,NEW.delivery_id)) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
    -- A full transaction identity is derived only by the real bound edge.
    -- A tuple write, initial sending row or same-state update is no preparation.
    IF OLD.origin_notice_id IS NOT NULL AND OLD.state='queued' AND NEW.state='sending' THEN
      IF OLD.preparation_transaction_id IS NOT NULL THEN
        RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      NEW.preparation_transaction_id:=pg_current_xact_id();
    END IF;
    RETURN NEW; END IF;
  IF num_nonnulls(NEW.origin_notice_id,NEW.origin_approval_id,NEW.origin_bundle_id,NEW.origin_authorize_act_id,NEW.origin_authority_revision,NEW.origin_source_epoch,NEW.origin_global_source_epoch,NEW.origin_bundle_digest,NEW.origin_provenance_class)<>0 THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF NEW.origin_outbox_id IS NULL THEN RETURN NEW; END IF;
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
  SELECT * INTO o FROM spine.outbox x WHERE x.tenant_id=NEW.tenant_id AND x.outbox_id=NEW.origin_outbox_id;
  IF NOT FOUND OR o.state <> 'executed' OR o.origin_notice_id IS DISTINCT FROM NEW.notice_id THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
  SELECT * INTO d FROM activation.read_notice_authority_v1(NEW.tenant_id,NEW.notice_id,o.origin_approval_id);
  IF NOT d.ok THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL=d.reason; END IF;
  IF (o.origin_notice_id,o.origin_approval_id,o.origin_bundle_id,o.origin_authorize_act_id,o.origin_source_epoch,o.origin_global_source_epoch,o.origin_bundle_digest,o.origin_provenance_class) IS DISTINCT FROM (d.notice_id,d.approval_id,d.bundle_id,d.authorize_act_id,d.source_epoch,d.global_source_epoch,d.bundle_digest,d.provenance_class) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
  IF d.authority_revision<o.origin_authority_revision THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_REVISION'; END IF;
  NEW.origin_notice_id:=o.origin_notice_id;
  NEW.origin_approval_id:=o.origin_approval_id;
  NEW.origin_bundle_id:=o.origin_bundle_id;
  NEW.origin_authorize_act_id:=o.origin_authorize_act_id;
  NEW.origin_authority_revision:=o.origin_authority_revision;
  NEW.origin_source_epoch:=o.origin_source_epoch;
  NEW.origin_global_source_epoch:=o.origin_global_source_epoch;
  NEW.origin_bundle_digest:=o.origin_bundle_digest;
  NEW.origin_provenance_class:=o.origin_provenance_class;
  RETURN NEW;
END $$;

CREATE FUNCTION activation.notice_delivery_admission_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE p spine.delivery_projections; d record;
BEGIN
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
  IF TG_RELID <> 'activation.notice_delivery_admissions'::regclass OR TG_LEVEL <> 'ROW' OR TG_WHEN <> 'BEFORE' OR TG_OP <> 'INSERT' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  IF num_nonnulls(NEW.outbox_id,NEW.observed_authority_revision,NEW.observed_at,NEW.provenance_class)<>0 THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  SELECT * INTO p FROM spine.delivery_projections x WHERE x.tenant_id=NEW.tenant_id AND x.delivery_id=NEW.delivery_id;
  IF NOT FOUND OR p.state<>'sending' OR p.origin_outbox_id IS NULL
    OR p.preparation_transaction_id IS NULL
    OR p.preparation_transaction_id IS DISTINCT FROM pg_current_xact_id() THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='MISSING_BINDING'; END IF;
  SELECT * INTO d FROM activation.read_notice_authority_v1(NEW.tenant_id,p.origin_notice_id,p.origin_approval_id);
  IF NOT d.ok THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL=d.reason; END IF;
  IF (p.origin_notice_id,p.origin_approval_id,p.origin_bundle_id,p.origin_authorize_act_id,p.origin_source_epoch,p.origin_global_source_epoch,p.origin_bundle_digest,p.origin_provenance_class) IS DISTINCT FROM (d.notice_id,d.approval_id,d.bundle_id,d.authorize_act_id,d.source_epoch,d.global_source_epoch,d.bundle_digest,d.provenance_class) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_SOURCE'; END IF;
  IF d.authority_revision<p.origin_authority_revision THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='STALE_REVISION'; END IF;
  NEW.outbox_id:=p.origin_outbox_id; NEW.observed_authority_revision:=d.authority_revision;
  NEW.observed_at:=d.observed_at; NEW.provenance_class:=d.provenance_class; RETURN NEW;
END $$;

CREATE FUNCTION activation.notice_delivery_admission_immutable_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
BEGIN
  IF TG_RELID <> 'activation.notice_delivery_admissions'::regclass OR TG_LEVEL <> 'ROW' OR TG_WHEN <> 'BEFORE' OR TG_OP NOT IN ('UPDATE','DELETE') THEN
    RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH';
END $$;
CREATE FUNCTION activation.notice_origin_truncate_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
BEGIN
  IF TG_RELID NOT IN ('spine.outbox'::regclass,'spine.delivery_projections'::regclass,'activation.notice_delivery_admissions'::regclass)
    OR TG_LEVEL<>'STATEMENT' OR TG_WHEN<>'BEFORE' OR TG_OP<>'TRUNCATE' THEN
    RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  -- TRUNCATE has no tenant grain. Never infer foreign emptiness through RLS.
  RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH';
END $$;
CREATE TRIGGER aa_notice_origin BEFORE INSERT OR UPDATE OR DELETE ON spine.outbox FOR EACH ROW EXECUTE FUNCTION activation.notice_outbox_origin_v1();
ALTER TABLE spine.outbox ENABLE ALWAYS TRIGGER aa_notice_origin;
CREATE TRIGGER aa_notice_origin BEFORE INSERT OR UPDATE OR DELETE ON spine.delivery_projections FOR EACH ROW EXECUTE FUNCTION activation.notice_delivery_origin_v1();
ALTER TABLE spine.delivery_projections ENABLE ALWAYS TRIGGER aa_notice_origin;
CREATE TRIGGER aa_notice_admission BEFORE INSERT ON activation.notice_delivery_admissions FOR EACH ROW EXECUTE FUNCTION activation.notice_delivery_admission_v1();
ALTER TABLE activation.notice_delivery_admissions ENABLE ALWAYS TRIGGER aa_notice_admission;
CREATE TRIGGER aa_notice_admission_immutable BEFORE UPDATE OR DELETE ON activation.notice_delivery_admissions FOR EACH ROW EXECUTE FUNCTION activation.notice_delivery_admission_immutable_v1();
ALTER TABLE activation.notice_delivery_admissions ENABLE ALWAYS TRIGGER aa_notice_admission_immutable;
CREATE TRIGGER aa_notice_origin_no_truncate BEFORE TRUNCATE ON spine.outbox FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_origin_truncate_v1();
ALTER TABLE spine.outbox ENABLE ALWAYS TRIGGER aa_notice_origin_no_truncate;
CREATE TRIGGER aa_notice_origin_no_truncate BEFORE TRUNCATE ON spine.delivery_projections FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_origin_truncate_v1();
ALTER TABLE spine.delivery_projections ENABLE ALWAYS TRIGGER aa_notice_origin_no_truncate;
CREATE TRIGGER aa_notice_origin_no_truncate BEFORE TRUNCATE ON activation.notice_delivery_admissions FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_origin_truncate_v1();
ALTER TABLE activation.notice_delivery_admissions ENABLE ALWAYS TRIGGER aa_notice_origin_no_truncate;

CREATE FUNCTION activation.lock_notice_consent_tenant_v1(p_tenant_id uuid) RETURNS void
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_tenant uuid;
BEGIN
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
  BEGIN v_tenant:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
  IF v_tenant IS NULL OR v_tenant IS DISTINCT FROM p_tenant_id OR current_setting('transaction_isolation')<>'read committed' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
  PERFORM t.tenant_id FROM spine.tenants t WHERE t.tenant_id=p_tenant_id FOR NO KEY UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
END $$;

CREATE FUNCTION activation.notice_consent_source_before_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_tenant uuid; v_context uuid; relevant boolean;
BEGIN
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
  IF TG_RELID NOT IN ('spine.member_contacts'::regclass,'spine.channel_suppressions'::regclass,'spine.declared_dependencies'::regclass,'spine.memberships'::regclass) OR TG_LEVEL<>'ROW' OR TG_WHEN<>'BEFORE' OR TG_OP NOT IN ('INSERT','UPDATE','DELETE') THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  v_tenant:=CASE WHEN TG_OP='DELETE' THEN OLD.tenant_id ELSE NEW.tenant_id END;
  BEGIN v_context:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
  IF v_tenant IS NULL OR v_context IS NULL OR v_context IS DISTINCT FROM v_tenant OR current_setting('transaction_isolation')<>'read committed' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
  relevant:=TG_OP IN ('INSERT','DELETE');
  IF TG_OP='UPDATE' THEN
    IF TG_RELID='spine.member_contacts'::regclass THEN
      IF (OLD.contact_id,OLD.tenant_id,OLD.member_ref,OLD.channel,OLD.endpoint) IS DISTINCT FROM (NEW.contact_id,NEW.tenant_id,NEW.member_ref,NEW.channel,NEW.endpoint) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.member_ref,OLD.channel,OLD.endpoint,OLD.opted_out,OLD.superseded_at) IS DISTINCT FROM (NEW.tenant_id,NEW.member_ref,NEW.channel,NEW.endpoint,NEW.opted_out,NEW.superseded_at);
    ELSIF TG_RELID='spine.channel_suppressions'::regclass THEN
      IF (OLD.suppression_id,OLD.tenant_id,OLD.channel,OLD.endpoint) IS DISTINCT FROM (NEW.suppression_id,NEW.tenant_id,NEW.channel,NEW.endpoint) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.channel,OLD.endpoint,OLD.suppressed,OLD.superseded_at) IS DISTINCT FROM (NEW.tenant_id,NEW.channel,NEW.endpoint,NEW.suppressed,NEW.superseded_at);
    ELSIF TG_RELID='spine.declared_dependencies'::regclass THEN
      IF (OLD.dep_id,OLD.tenant_id,OLD.member_ref) IS DISTINCT FROM (NEW.dep_id,NEW.tenant_id,NEW.member_ref) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.dep_id,OLD.member_ref,OLD.revoked_at) IS DISTINCT FROM (NEW.tenant_id,NEW.dep_id,NEW.member_ref,NEW.revoked_at);
    ELSIF TG_RELID='spine.memberships'::regclass THEN
      IF (OLD.membership_id,OLD.tenant_id,OLD.member_ref) IS DISTINCT FROM (NEW.membership_id,NEW.tenant_id,NEW.member_ref) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.membership_id,OLD.member_ref) IS DISTINCT FROM (NEW.tenant_id,NEW.membership_id,NEW.member_ref);
    END IF;
  END IF;
  IF relevant THEN PERFORM activation.lock_notice_consent_tenant_v1(v_tenant); END IF;
  IF TG_OP='DELETE' THEN RETURN OLD; END IF; RETURN NEW;
END $$;

CREATE FUNCTION activation.notice_consent_source_after_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
DECLARE v_tenant uuid; v_context uuid; relevant boolean;
BEGIN
  IF current_user <> 'spine_app' OR EXISTS(SELECT 1 FROM pg_catalog.pg_roles r WHERE r.rolname=session_user AND
    (r.rolsuper OR r.rolbypassrls OR EXISTS(SELECT 1 FROM pg_catalog.pg_namespace n
      WHERE n.nspname IN ('spine','activation') AND n.nspowner=r.oid))) THEN
    RAISE EXCEPTION USING ERRCODE='42501',MESSAGE='ACT1 principal refused'; END IF;
  IF TG_RELID NOT IN ('spine.member_contacts'::regclass,'spine.channel_suppressions'::regclass,'spine.declared_dependencies'::regclass,'spine.memberships'::regclass) OR TG_LEVEL<>'ROW' OR TG_WHEN<>'AFTER' OR TG_OP NOT IN ('INSERT','UPDATE','DELETE') THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  v_tenant:=CASE WHEN TG_OP='DELETE' THEN OLD.tenant_id ELSE NEW.tenant_id END;
  BEGIN v_context:=spine.current_tenant(); EXCEPTION WHEN invalid_text_representation THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END;
  IF v_tenant IS NULL OR v_context IS NULL OR v_context IS DISTINCT FROM v_tenant OR current_setting('transaction_isolation')<>'read committed' THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='CONTEXT_INVALID'; END IF;
  relevant:=TG_OP IN ('INSERT','DELETE');
  IF TG_OP='UPDATE' THEN
    IF TG_RELID='spine.member_contacts'::regclass THEN
      IF (OLD.contact_id,OLD.tenant_id,OLD.member_ref,OLD.channel,OLD.endpoint) IS DISTINCT FROM (NEW.contact_id,NEW.tenant_id,NEW.member_ref,NEW.channel,NEW.endpoint) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.member_ref,OLD.channel,OLD.endpoint,OLD.opted_out,OLD.superseded_at) IS DISTINCT FROM (NEW.tenant_id,NEW.member_ref,NEW.channel,NEW.endpoint,NEW.opted_out,NEW.superseded_at);
    ELSIF TG_RELID='spine.channel_suppressions'::regclass THEN
      IF (OLD.suppression_id,OLD.tenant_id,OLD.channel,OLD.endpoint) IS DISTINCT FROM (NEW.suppression_id,NEW.tenant_id,NEW.channel,NEW.endpoint) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.channel,OLD.endpoint,OLD.suppressed,OLD.superseded_at) IS DISTINCT FROM (NEW.tenant_id,NEW.channel,NEW.endpoint,NEW.suppressed,NEW.superseded_at);
    ELSIF TG_RELID='spine.declared_dependencies'::regclass THEN
      IF (OLD.dep_id,OLD.tenant_id,OLD.member_ref) IS DISTINCT FROM (NEW.dep_id,NEW.tenant_id,NEW.member_ref) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.dep_id,OLD.member_ref,OLD.revoked_at) IS DISTINCT FROM (NEW.tenant_id,NEW.dep_id,NEW.member_ref,NEW.revoked_at);
    ELSIF TG_RELID='spine.memberships'::regclass THEN
      IF (OLD.membership_id,OLD.tenant_id,OLD.member_ref) IS DISTINCT FROM (NEW.membership_id,NEW.tenant_id,NEW.member_ref) THEN RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
      relevant:=(OLD.tenant_id,OLD.membership_id,OLD.member_ref) IS DISTINCT FROM (NEW.tenant_id,NEW.membership_id,NEW.member_ref);
    END IF;
  END IF;
  IF relevant THEN PERFORM activation.lock_notice_consent_tenant_v1(v_tenant); END IF;
  RETURN NULL;
END $$;

CREATE FUNCTION activation.notice_consent_source_no_truncate_v1() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
BEGIN
  IF TG_RELID NOT IN ('spine.member_contacts'::regclass,'spine.channel_suppressions'::regclass,
    'spine.declared_dependencies'::regclass,'spine.memberships'::regclass)
    OR TG_LEVEL<>'STATEMENT' OR TG_WHEN<>'BEFORE' OR TG_OP<>'TRUNCATE' THEN
    RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH'; END IF;
  RAISE EXCEPTION USING ERRCODE='P0001',MESSAGE='ACT1 refusal',DETAIL='SCOPE_MISMATCH';
END $$;
CREATE TRIGGER aa_notice_consent_before BEFORE INSERT OR UPDATE OR DELETE ON spine.member_contacts FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_before_v1();
ALTER TABLE spine.member_contacts ENABLE ALWAYS TRIGGER aa_notice_consent_before;
CREATE TRIGGER zz_notice_consent_after AFTER INSERT OR UPDATE OR DELETE ON spine.member_contacts FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_after_v1();
ALTER TABLE spine.member_contacts ENABLE ALWAYS TRIGGER zz_notice_consent_after;
CREATE TRIGGER aa_notice_consent_no_truncate BEFORE TRUNCATE ON spine.member_contacts FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_consent_source_no_truncate_v1();
ALTER TABLE spine.member_contacts ENABLE ALWAYS TRIGGER aa_notice_consent_no_truncate;
CREATE TRIGGER aa_notice_consent_before BEFORE INSERT OR UPDATE OR DELETE ON spine.channel_suppressions FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_before_v1();
ALTER TABLE spine.channel_suppressions ENABLE ALWAYS TRIGGER aa_notice_consent_before;
CREATE TRIGGER zz_notice_consent_after AFTER INSERT OR UPDATE OR DELETE ON spine.channel_suppressions FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_after_v1();
ALTER TABLE spine.channel_suppressions ENABLE ALWAYS TRIGGER zz_notice_consent_after;
CREATE TRIGGER aa_notice_consent_no_truncate BEFORE TRUNCATE ON spine.channel_suppressions FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_consent_source_no_truncate_v1();
ALTER TABLE spine.channel_suppressions ENABLE ALWAYS TRIGGER aa_notice_consent_no_truncate;
CREATE TRIGGER aa_notice_consent_before BEFORE INSERT OR UPDATE OR DELETE ON spine.declared_dependencies FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_before_v1();
ALTER TABLE spine.declared_dependencies ENABLE ALWAYS TRIGGER aa_notice_consent_before;
CREATE TRIGGER zz_notice_consent_after AFTER INSERT OR UPDATE OR DELETE ON spine.declared_dependencies FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_after_v1();
ALTER TABLE spine.declared_dependencies ENABLE ALWAYS TRIGGER zz_notice_consent_after;
CREATE TRIGGER aa_notice_consent_no_truncate BEFORE TRUNCATE ON spine.declared_dependencies FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_consent_source_no_truncate_v1();
ALTER TABLE spine.declared_dependencies ENABLE ALWAYS TRIGGER aa_notice_consent_no_truncate;
CREATE TRIGGER aa_notice_consent_before BEFORE INSERT OR UPDATE OR DELETE ON spine.memberships FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_before_v1();
ALTER TABLE spine.memberships ENABLE ALWAYS TRIGGER aa_notice_consent_before;
CREATE TRIGGER zz_notice_consent_after AFTER INSERT OR UPDATE OR DELETE ON spine.memberships FOR EACH ROW EXECUTE FUNCTION activation.notice_consent_source_after_v1();
ALTER TABLE spine.memberships ENABLE ALWAYS TRIGGER zz_notice_consent_after;
CREATE TRIGGER aa_notice_consent_no_truncate BEFORE TRUNCATE ON spine.memberships FOR EACH STATEMENT EXECUTE FUNCTION activation.notice_consent_source_no_truncate_v1();
ALTER TABLE spine.memberships ENABLE ALWAYS TRIGGER aa_notice_consent_no_truncate;

REVOKE ALL ON activation.notice_delivery_admissions FROM PUBLIC,spine_app,spine_activation_registrar,spine_activation_invalidator;
GRANT SELECT ON activation.notice_delivery_admissions TO spine_app;
GRANT INSERT(tenant_id,delivery_id) ON activation.notice_delivery_admissions TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_outbox_origin_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_outbox_origin_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_delivery_origin_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_delivery_origin_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_delivery_admission_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_delivery_admission_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_delivery_admission_immutable_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_delivery_admission_immutable_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_origin_truncate_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_origin_truncate_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.lock_notice_consent_tenant_v1(uuid) FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.lock_notice_consent_tenant_v1(uuid) TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_consent_source_before_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_consent_source_before_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_consent_source_after_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_consent_source_after_v1() TO spine_app;
REVOKE ALL ON FUNCTION activation.notice_consent_source_no_truncate_v1() FROM PUBLIC,spine_activation_registrar,spine_activation_invalidator;
GRANT EXECUTE ON FUNCTION activation.notice_consent_source_no_truncate_v1() TO spine_app;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO spine_app;
-- Existing spine_app SELECT/UPDATE tenant privileges supply row-lock permission.
-- No source DML, principal, sequence, definer or broad function grant is added.
COMMIT;
