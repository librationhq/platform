-- PRIVATE, UNRUN symbolic additive migration; no migration version is claimed.
-- Requires schema through0127, including eh_sha canonical JSON/hash functions.
-- R302's core is not joined to legacy page facts; no installation is claimed.
-- No event literal, role, provider, clock duration or permission is added.
BEGIN;

CREATE TABLE spine.paging_deliveries (
    tenant_id uuid NOT NULL,
    page_id uuid NOT NULL,
    root_binding_sha256 text NOT NULL CHECK (root_binding_sha256 ~ '^[0-9a-f]{64}$'),
    primary_ref text,
    backup_ref text,
    ack_seconds integer NOT NULL CHECK (ack_seconds > 0),
    ack_policy_version integer NOT NULL,
    original_deadline timestamptz NOT NULL,
    retention_clock_id uuid NOT NULL,
    retention_policy_ref text NOT NULL CHECK (length(retention_policy_ref) > 0),
    retention_expires_at timestamptz NOT NULL CHECK (isfinite(retention_expires_at)),
    phase text NOT NULL CHECK (phase IN
        ('primary','backup','manual_required','acknowledged','expired')),
    active_slot text NOT NULL CHECK (active_slot IN ('primary','backup')),
    next_due_at timestamptz NOT NULL,
    prepared_at timestamptz NOT NULL,
    escalated_at timestamptz,
    manual_required_at timestamptz,
    acked_at timestamptz,
    acked_by text,
    last_observed_at timestamptz NOT NULL,
    purged_at timestamptz,
    purge_sha256 text CHECK (purge_sha256 ~ '^[0-9a-f]{64}$'),
    PRIMARY KEY (tenant_id,page_id),
    FOREIGN KEY (tenant_id,page_id) REFERENCES spine.pages(tenant_id,page_id),
    FOREIGN KEY (tenant_id,retention_clock_id)
        REFERENCES spine.retention_clocks(tenant_id,clock_id),
    CHECK (isfinite(original_deadline) AND isfinite(next_due_at)
           AND isfinite(prepared_at) AND isfinite(last_observed_at)),
    CHECK (last_observed_at >= prepared_at),
    CHECK ((
        (active_slot='primary' AND escalated_at IS NULL
         AND next_due_at=original_deadline AND manual_required_at IS NULL
         AND phase IN ('primary','acknowledged','expired'))
        OR
        (active_slot='backup' AND escalated_at IS NOT NULL
         AND isfinite(escalated_at) AND escalated_at BETWEEN prepared_at AND last_observed_at
         AND next_due_at=escalated_at+make_interval(secs=>ack_seconds)
         AND phase IN ('backup','manual_required','acknowledged','expired'))
    ) IS TRUE),
    CHECK (phase<>'backup' OR manual_required_at IS NULL),
    CHECK (phase<>'manual_required' OR manual_required_at IS NOT NULL),
    CHECK (manual_required_at IS NULL OR (
        isfinite(manual_required_at) AND active_slot='backup'
        AND manual_required_at BETWEEN escalated_at AND last_observed_at
        AND phase IN ('manual_required','acknowledged','expired')) IS TRUE),
    CHECK (acked_at IS NULL OR (
        isfinite(acked_at) AND acked_at BETWEEN prepared_at AND last_observed_at
        AND (manual_required_at IS NULL OR acked_at >= manual_required_at)
        AND acked_by=CASE active_slot WHEN 'primary' THEN primary_ref ELSE backup_ref END
    ) IS TRUE),
    CHECK ((acked_at IS NULL) = (acked_by IS NULL)),
    CHECK (phase <> 'acknowledged' OR acked_at IS NOT NULL),
    CHECK (acked_at IS NULL OR phase IN ('acknowledged','expired')),
    -- Reserved fields cannot authorize erasure before the proof projection exists.
    CHECK (purged_at IS NULL AND purge_sha256 IS NULL),
    CHECK ((purged_at IS NULL) = (purge_sha256 IS NULL)),
    CHECK (primary_ref IS NULL OR primary_ref ~ '^[!-~]{1,64}$'),
    CHECK (backup_ref IS NULL OR backup_ref ~ '^[!-~]{1,64}$'),
    CHECK (primary_ref IS NULL OR primary_ref <> backup_ref),
    CHECK ((purged_at IS NULL AND backup_ref IS NOT NULL) OR
           (purged_at IS NOT NULL AND phase='expired' AND primary_ref IS NULL
            AND backup_ref IS NULL AND acked_by IS NULL))
);

CREATE TABLE spine.paging_delivery_attempts (
    tenant_id uuid NOT NULL,
    page_id uuid NOT NULL,
    attempt_id uuid NOT NULL DEFAULT gen_random_uuid(),
    slot text NOT NULL CHECK (slot IN ('primary','backup')),
    recipient_ref text,
    state text NOT NULL CHECK (state IN
        ('ready','submitting','unknown','accepted','refused','cancelled')),
    created_at timestamptz NOT NULL,
    submitted_at timestamptz,
    reconciled_at timestamptz,
    observed_at timestamptz,
    lease_token uuid,
    lease_until timestamptz,
    lease_kind text CHECK (lease_kind IN ('submit','lookup')),
    receipt jsonb,
    PRIMARY KEY (tenant_id,attempt_id),
    UNIQUE (tenant_id,page_id,slot),
    FOREIGN KEY (tenant_id,page_id)
        REFERENCES spine.paging_deliveries(tenant_id,page_id),
    CHECK (recipient_ref IS NULL OR recipient_ref ~ '^[!-~]{1,64}$'),
    CHECK (recipient_ref IS NOT NULL OR state='refused'),
    CHECK ((lease_token IS NULL) = (lease_until IS NULL)),
    CHECK ((lease_token IS NULL) = (lease_kind IS NULL)),
    CHECK ((state='submitting') = (lease_token IS NOT NULL)),
    CHECK ((state='accepted') = (receipt IS NOT NULL)),
    CHECK (isfinite(created_at)),
    CHECK (submitted_at IS NULL OR (isfinite(submitted_at) AND submitted_at>=created_at)),
    CHECK (observed_at IS NULL OR (isfinite(observed_at) AND observed_at>=created_at
           AND (submitted_at IS NULL OR observed_at>=submitted_at))),
    CHECK (lease_until IS NULL OR (isfinite(lease_until) AND submitted_at IS NOT NULL
           AND lease_until>submitted_at)),
    CHECK (state<>'ready' OR (submitted_at IS NULL AND observed_at IS NULL
           AND reconciled_at IS NULL)),
    CHECK (state NOT IN ('unknown','accepted') OR
           (submitted_at IS NOT NULL AND observed_at IS NOT NULL)),
    CHECK (state NOT IN ('refused','cancelled') OR submitted_at IS NULL OR observed_at IS NOT NULL),
    CHECK (state<>'submitting' OR (submitted_at IS NOT NULL AND reconciled_at IS NULL
           AND (lease_kind<>'submit' OR observed_at IS NULL))),
    CHECK (reconciled_at IS NULL OR (isfinite(reconciled_at)
           AND submitted_at IS NOT NULL AND observed_at IS NOT NULL
           AND reconciled_at BETWEEN submitted_at AND observed_at
           AND state IN ('unknown','accepted','refused','cancelled'))),
    CHECK (receipt IS NULL OR (
        jsonb_typeof(receipt)='object'
        AND jsonb_typeof(receipt->'outcome')='string'
        AND jsonb_typeof(receipt->'boundary')='string'
        AND jsonb_typeof(receipt->'tenant_id')='string'
        AND jsonb_typeof(receipt->'page_id')='string'
        AND jsonb_typeof(receipt->'attempt_id')='string'
        AND jsonb_typeof(receipt->'recipient_ref')='string'
        AND jsonb_typeof(receipt->'slot')='string'
        AND receipt->>'outcome'='accepted'
        AND receipt->>'boundary'='fictional_paging_v1'
        AND receipt->>'tenant_id'=tenant_id::text
        AND receipt->>'page_id'=page_id::text
        AND receipt->>'attempt_id'=attempt_id::text
        AND receipt->>'recipient_ref'=recipient_ref
        AND receipt->>'slot'=slot
        AND jsonb_typeof(receipt->'payload_sha256')='string'
        AND jsonb_typeof(receipt->'receipt_id')='string'
        AND receipt->>'payload_sha256' ~ '^[0-9a-f]{64}$'
        AND receipt->>'payload_sha256'=spine.eh_sha(jsonb_build_object(
            'boundary','fictional_paging_v1','tenant_id',tenant_id::text,
            'page_id',page_id::text,'attempt_id',attempt_id::text,
            'recipient_ref',recipient_ref,'slot',slot))
        AND receipt->>'receipt_id' ~ '^[ -~]{1,128}$'
        AND receipt ?& ARRAY['outcome','boundary','tenant_id','page_id',
             'attempt_id','recipient_ref','slot','payload_sha256','receipt_id']
        AND receipt - ARRAY['outcome','boundary','tenant_id','page_id',
             'attempt_id','recipient_ref','slot','payload_sha256','receipt_id'] = '{}'::jsonb
    ) IS TRUE)
);

CREATE TABLE spine.paging_manual_fallbacks (
    tenant_id uuid NOT NULL,
    action_id uuid NOT NULL,
    page_id uuid NOT NULL,
    actor_ref text NOT NULL CHECK (actor_ref ~ '^[!-~]{1,64}$'),
    outcome text NOT NULL CHECK (outcome IN ('attempted','reached','unreachable')),
    recorded_at timestamptz NOT NULL CHECK (isfinite(recorded_at)),
    PRIMARY KEY (tenant_id,action_id),
    FOREIGN KEY (tenant_id,page_id)
        REFERENCES spine.paging_deliveries(tenant_id,page_id)
);

ALTER TABLE spine.paging_deliveries ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.paging_deliveries FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.paging_deliveries
    USING (tenant_id=spine.current_tenant());
ALTER TABLE spine.paging_delivery_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.paging_delivery_attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.paging_delivery_attempts
    USING (tenant_id=spine.current_tenant());
ALTER TABLE spine.paging_manual_fallbacks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.paging_manual_fallbacks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.paging_manual_fallbacks
    USING (tenant_id=spine.current_tenant());

-- Acquire every later ordinary relation mode before row/identity arbitration
-- and authoritative time. These compatible modes add no privilege or global
-- exclusive writer lock. Direct manual INSERT already holds its target's
-- ROW EXCLUSIVE lock; reacquiring it here cannot upgrade that lock.
CREATE FUNCTION spine.paging_lock_relations() RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 LOCK TABLE spine.paging_deliveries,spine.paging_delivery_attempts,
            spine.paging_manual_fallbacks IN ROW EXCLUSIVE MODE;
 LOCK TABLE spine.pages,spine.retention_clocks,spine.operators IN ROW SHARE MODE;
 LOCK TABLE spine.tenants,spine.send_policy,spine.retention_pauses IN ACCESS SHARE MODE;
END $$;

CREATE FUNCTION spine.paging_delivery_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE page_row spine.pages%ROWTYPE; expected_primary text;
BEGIN
 IF TG_OP='DELETE' THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging proof projection missing; root deletion refused';
 END IF;
 IF TG_OP='INSERT' THEN
  SELECT * INTO page_row FROM spine.pages
   WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id FOR KEY SHARE;
  IF NOT FOUND THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='existing root page required';
  END IF;
  expected_primary:=CASE WHEN page_row.contact_ref ~ '^[!-~]{1,64}$'
                         THEN page_row.contact_ref ELSE NULL END;
  IF NEW.primary_ref IS DISTINCT FROM expected_primary
     OR NEW.original_deadline IS DISTINCT FROM page_row.ack_deadline THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='primary responsibility must match original page';
  END IF;
  IF NEW.phase NOT IN ('primary','backup') OR NEW.last_observed_at<>NEW.prepared_at
     OR NEW.acked_at IS NOT NULL OR NEW.acked_by IS NOT NULL
     OR NEW.manual_required_at IS NOT NULL
     OR (NEW.active_slot='backup' AND NEW.escalated_at IS DISTINCT FROM NEW.prepared_at) THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='invalid initial paging responsibility';
  END IF;
  RETURN NEW;
 END IF;
 IF ROW(NEW.tenant_id,NEW.page_id,NEW.root_binding_sha256,NEW.ack_seconds,
        NEW.ack_policy_version,NEW.original_deadline,NEW.retention_clock_id,
        NEW.retention_policy_ref,NEW.retention_expires_at,NEW.prepared_at)
    IS DISTINCT FROM
    ROW(OLD.tenant_id,OLD.page_id,OLD.root_binding_sha256,OLD.ack_seconds,
        OLD.ack_policy_version,OLD.original_deadline,OLD.retention_clock_id,
        OLD.retention_policy_ref,OLD.retention_expires_at,OLD.prepared_at)
    OR NEW.last_observed_at<OLD.last_observed_at OR OLD.purged_at IS NOT NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging binding is immutable';
 END IF;
 IF ROW(NEW.primary_ref,NEW.backup_ref) IS DISTINCT FROM ROW(OLD.primary_ref,OLD.backup_ref) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging recipients are immutable';
 END IF;
 IF NEW.phase<>OLD.phase AND NOT (
    (OLD.phase='primary' AND NEW.phase IN ('backup','acknowledged','expired')) OR
    (OLD.phase='backup' AND NEW.phase IN ('manual_required','acknowledged','expired')) OR
    (OLD.phase='manual_required' AND NEW.phase IN ('acknowledged','expired')) OR
    (OLD.phase='acknowledged' AND NEW.phase='expired')) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='invalid paging phase transition';
 END IF;
 -- The responsibility tuple changes only in the one primary->backup transfer.
 -- Terminal observations preserve it; an ACK cannot silently rebind its actor.
 IF ROW(NEW.active_slot,NEW.next_due_at,NEW.escalated_at) IS DISTINCT FROM
    ROW(OLD.active_slot,OLD.next_due_at,OLD.escalated_at) AND NOT (
     OLD.phase='primary' AND NEW.phase='backup'
     AND OLD.active_slot='primary' AND NEW.active_slot='backup'
     AND OLD.escalated_at IS NULL AND NEW.escalated_at IS NOT NULL
     AND NEW.escalated_at=NEW.last_observed_at
     AND NEW.next_due_at=NEW.escalated_at+make_interval(secs=>NEW.ack_seconds)) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging responsibility tuple cannot be rewritten';
 END IF;
 IF NEW.manual_required_at IS DISTINCT FROM OLD.manual_required_at AND NOT (
     OLD.manual_required_at IS NULL AND NEW.manual_required_at IS NOT NULL
     AND OLD.phase='backup' AND NEW.phase='manual_required'
     AND NEW.manual_required_at=NEW.last_observed_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging manual transition is immutable';
 END IF;
 IF ROW(NEW.acked_at,NEW.acked_by) IS DISTINCT FROM ROW(OLD.acked_at,OLD.acked_by) AND NOT (
     OLD.acked_at IS NULL AND OLD.acked_by IS NULL
     AND NEW.acked_at IS NOT NULL AND NEW.acked_by IS NOT NULL
     AND OLD.phase IN ('primary','backup','manual_required') AND NEW.phase='acknowledged'
     AND NEW.acked_at=NEW.last_observed_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging acknowledgement is immutable';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER paging_delivery_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.paging_deliveries
 FOR EACH ROW EXECUTE FUNCTION spine.paging_delivery_guard();
ALTER TABLE spine.paging_deliveries ENABLE ALWAYS TRIGGER paging_delivery_guard;

-- New attempt identities arbitrate before the service selects the first
-- immutable responsibility tuple. Every ordinary INSERT (including a SQL
-- DEFAULT UUID) enters this invoker guard before creating its index entry.
-- The full tenant/attempt UUID pair is still the primary key. Two-int keys
-- use fixed namespace1885431653 plus a32-bit hash; they cannot alias the
-- existing manual protocol's bigint advisory space. Multiple new identities
-- acquire their distinct ACTUAL signed hash resources in ascending order before
-- authoritative time; there is no global page writer lock.
CREATE FUNCTION spine.paging_lock_attempt_ids(p_tenant uuid,p_attempts uuid[])
RETURNS void LANGUAGE plpgsql AS $$
DECLARE lock_key integer;
BEGIN
 -- Validate the complete original allocation before requesting ANY resource.
 -- Preparation needs at most primary+backup; single INSERT/advance needs one.
 IF p_tenant IS NULL OR p_tenant IS DISTINCT FROM spine.current_tenant()
    OR p_attempts IS NULL OR pg_catalog.array_ndims(p_attempts) IS DISTINCT FROM 1
    OR pg_catalog.cardinality(p_attempts) NOT BETWEEN 1 AND 2 THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='current tenant and one or two non-null paging attempt identities required';
 END IF;
 -- Keep the null-element check after shape validation: array_position itself
 -- rejects multidimensional arrays, and SQL boolean evaluation may reorder.
 IF pg_catalog.array_position(p_attempts,NULL::uuid) IS NOT NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='current tenant and one or two non-null paging attempt identities required';
 END IF;
 FOR lock_key IN
  SELECT DISTINCT pg_catalog.hashtext(
      'spine.paging.attempt.v1|' || p_tenant::text || '|' || original.attempt_id::text)
  FROM pg_catalog.unnest(p_attempts) AS original(attempt_id)
  ORDER BY 1
 LOOP
  PERFORM pg_catalog.pg_advisory_xact_lock(1885431653,lock_key);
 END LOOP;
END $$;

CREATE FUNCTION spine.paging_lock_attempt_id(p_tenant uuid,p_attempt uuid)
RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 PERFORM spine.paging_lock_attempt_ids(p_tenant,ARRAY[p_attempt]);
END $$;

CREATE FUNCTION spine.paging_attempt_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE flow spine.paging_deliveries%ROWTYPE; expected_recipient text; expected_created timestamptz;
BEGIN
 IF TG_OP='DELETE' THEN
  RAISE EXCEPTION 'paging proof projection missing; attempt deletion refused';
 END IF;
 IF TG_OP='INSERT' THEN
  -- Target ROW EXCLUSIVE is implicit already. Match the public flow->identity
  -- order: an INSERT waiting for that flow must not already own its UUID lock.
  PERFORM spine.paging_lock_relations();
  SELECT * INTO flow FROM spine.paging_deliveries
   WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id FOR KEY SHARE;
  IF NOT FOUND THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='prepared paging responsibility required';
  END IF;
  PERFORM spine.paging_lock_attempt_id(NEW.tenant_id,NEW.attempt_id);
  expected_recipient:=CASE NEW.slot WHEN 'primary' THEN flow.primary_ref ELSE flow.backup_ref END;
  expected_created:=CASE NEW.slot WHEN 'primary' THEN flow.prepared_at ELSE flow.escalated_at END;
  IF NEW.slot NOT IN ('primary','backup') OR expected_created IS NULL
     OR NEW.recipient_ref IS DISTINCT FROM expected_recipient
     OR NEW.created_at IS DISTINCT FROM expected_created
     OR NEW.state NOT IN ('ready','refused')
     OR NEW.submitted_at IS NOT NULL OR NEW.reconciled_at IS NOT NULL
     OR NEW.observed_at IS NOT NULL OR NEW.receipt IS NOT NULL
     OR NEW.lease_token IS NOT NULL OR NEW.lease_until IS NOT NULL OR NEW.lease_kind IS NOT NULL THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='attempt must bind its frozen slot at creation';
  END IF;
  RETURN NEW;
 END IF;
 IF ROW(NEW.tenant_id,NEW.page_id,NEW.attempt_id,NEW.slot,NEW.recipient_ref,NEW.created_at)
    IS DISTINCT FROM ROW(OLD.tenant_id,OLD.page_id,OLD.attempt_id,OLD.slot,OLD.recipient_ref,OLD.created_at)
    OR (OLD.submitted_at IS NOT NULL AND NEW.submitted_at IS DISTINCT FROM OLD.submitted_at)
    OR (OLD.receipt IS NOT NULL AND NEW.receipt IS DISTINCT FROM OLD.receipt)
    OR (OLD.reconciled_at IS NOT NULL AND NEW.reconciled_at IS DISTINCT FROM OLD.reconciled_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging attempt identity or settled observation is immutable';
 END IF;
 IF NEW.state<>OLD.state AND NOT (
    (OLD.state='ready' AND NEW.state IN ('submitting','refused','cancelled')) OR
    (OLD.state='submitting' AND NEW.state IN ('unknown','accepted','refused')) OR
    (OLD.state='unknown' AND NEW.state IN ('submitting','cancelled'))) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='invalid paging attempt transition';
 END IF;
 -- Entering/changing an active lease can only claim the original submit or
 -- its first lookup. A pending lookup cannot acquire another token or lease.
 IF NEW.state='submitting' AND ROW(NEW.state,NEW.lease_token,NEW.lease_until,NEW.lease_kind)
       IS DISTINCT FROM ROW(OLD.state,OLD.lease_token,OLD.lease_until,OLD.lease_kind) THEN
  IF OLD.reconciled_at IS NOT NULL OR NOT (
      (OLD.state='ready' AND NEW.lease_kind='submit' AND NEW.submitted_at IS NOT NULL) OR
      (OLD.state='unknown' AND NEW.lease_kind='lookup') OR
      (OLD.state='submitting' AND OLD.lease_kind='submit' AND NEW.lease_kind='lookup'
       AND NEW.lease_token IS DISTINCT FROM OLD.lease_token)) THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='paging submit or lookup already claimed';
  END IF;
 END IF;
 IF NEW.submitted_at IS DISTINCT FROM OLD.submitted_at AND NOT (
     OLD.submitted_at IS NULL AND OLD.state='ready' AND NEW.state='submitting'
     AND NEW.lease_kind='submit' AND NEW.submitted_at IS NOT NULL) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='submitted time belongs to original submit claim';
 END IF;
 IF NEW.observed_at IS DISTINCT FROM OLD.observed_at AND NOT (
     NEW.observed_at IS NOT NULL
     AND (OLD.observed_at IS NULL OR NEW.observed_at>=OLD.observed_at)
     AND ((OLD.state='ready' AND NEW.state='refused') OR
          (OLD.state='submitting' AND NEW.state IN ('unknown','accepted','refused')))) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='observation must complete a claimed operation';
 END IF;
 IF NEW.reconciled_at IS DISTINCT FROM OLD.reconciled_at AND NOT (
     OLD.reconciled_at IS NULL AND OLD.state='submitting' AND OLD.lease_kind='lookup'
     AND NEW.state IN ('unknown','accepted','refused') AND NEW.reconciled_at IS NOT NULL
     AND NEW.reconciled_at=NEW.observed_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='reconciliation must settle the one lookup';
 END IF;
 IF OLD.state='submitting' AND OLD.lease_kind='lookup' AND NEW.state<>'submitting'
    AND (NEW.reconciled_at IS NULL OR NEW.reconciled_at IS DISTINCT FROM NEW.observed_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='lookup completion must retain settled reconciliation';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER paging_attempt_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.paging_delivery_attempts
 FOR EACH ROW EXECUTE FUNCTION spine.paging_attempt_guard();
ALTER TABLE spine.paging_delivery_attempts ENABLE ALWAYS TRIGGER paging_attempt_guard;

-- A hash collision merely serializes unrelated identities. The full UUID pair
-- remains the primary key. This invoker function adds no role or read authority.
CREATE FUNCTION spine.paging_lock_manual_action(p_tenant uuid,p_action uuid)
RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 IF p_tenant IS NULL OR p_tenant IS DISTINCT FROM spine.current_tenant() OR p_action IS NULL THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='current tenant and manual identity required';
 END IF;
 PERFORM pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(
     'spine.paging.manual.v1|' || p_tenant::text || '|' || p_action::text,0));
END $$;

CREATE FUNCTION spine.paging_manual_guard() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE flow spine.paging_deliveries%ROWTYPE; clock_row spine.retention_clocks%ROWTYPE;
        actor_active boolean; fictional boolean; witness text; decision_at timestamptz; wall_at timestamptz;
BEGIN
 IF TG_OP<>'INSERT' THEN
  RAISE EXCEPTION 'paging manual proof is immutable; projection missing';
 END IF;
 PERFORM spine.paging_lock_relations();
 -- The service takes this same identity lock BEFORE its root/flow locks.
 -- Direct ordinary INSERTs must follow the identical order before admission.
 PERFORM spine.paging_lock_manual_action(NEW.tenant_id,NEW.action_id);
 PERFORM 1 FROM spine.pages WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id FOR UPDATE;
 IF NOT FOUND THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='existing root page required';
 END IF;
 SELECT * INTO flow FROM spine.paging_deliveries
  WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id FOR UPDATE;
 IF NOT FOUND THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='prepared paging responsibility required';
 END IF;
 SELECT * INTO clock_row FROM spine.retention_clocks
  WHERE tenant_id=NEW.tenant_id AND clock_id=flow.retention_clock_id FOR UPDATE;
 IF NOT FOUND OR clock_row.subject_ref IS DISTINCT FROM 'page:' || NEW.page_id::text
    OR clock_row.data_class IS DISTINCT FROM 'delivery_notice'
    OR clock_row.policy_ref IS DISTINCT FROM flow.retention_policy_ref
    OR clock_row.expires_at IS NULL OR NOT isfinite(clock_row.expires_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='applicable finite paging retention clock required';
 END IF;
 PERFORM 1 FROM spine.paging_delivery_attempts
  WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id ORDER BY slot FOR UPDATE;
 PERFORM 1 FROM spine.operators WHERE tenant_id=NEW.tenant_id
  AND handle=ANY(ARRAY[flow.primary_ref,flow.backup_ref,NEW.actor_ref])
  ORDER BY handle COLLATE "C" FOR SHARE;
 SELECT active INTO actor_active FROM spine.operators
  WHERE tenant_id=NEW.tenant_id AND handle=NEW.actor_ref;
 -- Always sample actual database time AFTER the complete admission lock set.
 -- A mutable synthetic classification or caller-set witness cannot waive this.
 wall_at:=clock_timestamp();
 IF flow.phase='expired' OR wall_at>=LEAST(flow.retention_expires_at,clock_row.expires_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='paging_manual_live',
      MESSAGE='paging manual wall-clock operational access expired';
 END IF;
 witness:=COALESCE(current_setting('spine.paging_manual_witness_at',true),'');
 IF witness='' THEN
  decision_at:=wall_at;
 ELSE
  SELECT synthetic INTO fictional FROM spine.tenants WHERE tenant_id=NEW.tenant_id;
  IF fictional IS DISTINCT FROM true OR length(witness)>40 OR witness !~
      '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]{1,6})?(Z|[+-][0-9]{2}:[0-9]{2})$' THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='explicit aware fictional paging witness required';
  END IF;
  BEGIN
   decision_at:=witness::timestamptz;
  EXCEPTION WHEN invalid_datetime_format OR datetime_field_overflow THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='finite fictional paging witness required';
  END;
  IF NOT isfinite(decision_at) THEN
   RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='finite fictional paging witness required';
  END IF;
 END IF;
 IF flow.phase='expired' OR decision_at>=LEAST(flow.retention_expires_at,clock_row.expires_at) THEN
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='paging_manual_live',
      MESSAGE='paging manual operational access expired';
 END IF;
 IF flow.phase<>'manual_required' OR flow.manual_required_at IS NULL
    OR actor_active IS DISTINCT FROM true
    OR NEW.recorded_at IS NULL OR NOT isfinite(NEW.recorded_at)
    OR NEW.recorded_at<flow.manual_required_at OR NEW.recorded_at<flow.last_observed_at
    OR NEW.recorded_at>decision_at OR decision_at<flow.last_observed_at THEN
  RAISE EXCEPTION USING ERRCODE='23514', MESSAGE='live manual responsibility, active actor and coherent time required';
 END IF;
 -- recorded_at is the admission instant, not an asserted physical contact time.
 NEW.recorded_at:=decision_at;
 UPDATE spine.paging_deliveries SET last_observed_at=decision_at
  WHERE tenant_id=NEW.tenant_id AND page_id=NEW.page_id;
 RETURN NEW;
END $$;
CREATE TRIGGER paging_manual_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.paging_manual_fallbacks
 FOR EACH ROW EXECUTE FUNCTION spine.paging_manual_guard();
ALTER TABLE spine.paging_manual_fallbacks ENABLE ALWAYS TRIGGER paging_manual_guard;

CREATE FUNCTION spine.paging_truncate_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'paging proof projection missing; truncate refused';
END $$;
CREATE TRIGGER paging_delivery_no_truncate BEFORE TRUNCATE ON spine.paging_deliveries
 FOR EACH STATEMENT EXECUTE FUNCTION spine.paging_truncate_guard();
CREATE TRIGGER paging_attempt_no_truncate BEFORE TRUNCATE ON spine.paging_delivery_attempts
 FOR EACH STATEMENT EXECUTE FUNCTION spine.paging_truncate_guard();
CREATE TRIGGER paging_manual_no_truncate BEFORE TRUNCATE ON spine.paging_manual_fallbacks
 FOR EACH STATEMENT EXECUTE FUNCTION spine.paging_truncate_guard();
ALTER TABLE spine.paging_deliveries ENABLE ALWAYS TRIGGER paging_delivery_no_truncate;
ALTER TABLE spine.paging_delivery_attempts ENABLE ALWAYS TRIGGER paging_attempt_no_truncate;
ALTER TABLE spine.paging_manual_fallbacks ENABLE ALWAYS TRIGGER paging_manual_no_truncate;

COMMIT;
