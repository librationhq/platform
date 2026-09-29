-- PR89 corrected source draft, NOT APPLIED: emergency-handoff/v1 fictional Cut B.
-- Existing SQL credentials can declare a valid human; this is not a signature
-- proving that arbitrary SQL passed an HTTP session. No privilege enlargement.
BEGIN;

CREATE FUNCTION spine.eh_keys(j jsonb, expected text[]) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE WHEN jsonb_typeof(j) = 'object' THEN
    coalesce((SELECT array_agg(k ORDER BY k COLLATE "C") FROM jsonb_object_keys(j) k),ARRAY[]::text[])
       = coalesce((SELECT array_agg(k ORDER BY k COLLATE "C") FROM unnest(expected) k),ARRAY[]::text[])
  ELSE false END
$$;

CREATE FUNCTION spine.eh_json_string(t text) RETURNS text
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE result_text text := '"'; c text; n integer; i integer;
BEGIN
  FOR i IN 1..length(t) LOOP
    c := substr(t,i,1); n := ascii(c);
    IF c = '"' THEN result_text := result_text || chr(92) || '"';
    ELSIF n = 92 THEN result_text := result_text || chr(92) || chr(92);
    ELSIF n = 8 THEN result_text := result_text || chr(92) || 'b';
    ELSIF n = 9 THEN result_text := result_text || chr(92) || 't';
    ELSIF n = 10 THEN result_text := result_text || chr(92) || 'n';
    ELSIF n = 12 THEN result_text := result_text || chr(92) || 'f';
    ELSIF n = 13 THEN result_text := result_text || chr(92) || 'r';
    ELSIF n < 32 OR n > 126 THEN
      IF n <= 65535 THEN result_text := result_text || chr(92) || 'u' || lpad(to_hex(n),4,'0');
      ELSE
        n := n - 65536;
        result_text := result_text || chr(92) || 'u' || to_hex(55296 + n / 1024)
                   || chr(92) || 'u' || to_hex(56320 + n % 1024);
      END IF;
    ELSE result_text := result_text || c;
    END IF;
  END LOOP;
  RETURN result_text || '"';
END $$;

CREATE FUNCTION spine.eh_canonical(j jsonb) RETURNS text
LANGUAGE plpgsql IMMUTABLE STRICT AS $$
DECLARE result_text text := ''; part record; first boolean := true; kind text := jsonb_typeof(j);
BEGIN
  IF kind = 'null' OR kind = 'boolean' THEN RETURN j::text;
  ELSIF kind = 'string' THEN RETURN spine.eh_json_string(j #>> '{}');
  ELSIF kind = 'number' THEN
    IF j::text !~ '^-?(0|[1-9][0-9]*)$' THEN
      RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_json_scalar', MESSAGE='eh_json_scalar';
    END IF;
    RETURN j::text;
  ELSIF kind = 'array' THEN
    result_text := '[';
    FOR part IN SELECT value FROM jsonb_array_elements(j) LOOP
      IF NOT first THEN result_text := result_text || ','; END IF;
      result_text := result_text || spine.eh_canonical(part.value); first := false;
    END LOOP;
    RETURN result_text || ']';
  ELSIF kind = 'object' THEN
    result_text := '{';
    FOR part IN SELECT key,value FROM jsonb_each(j) ORDER BY key COLLATE "C" LOOP
      IF NOT first THEN result_text := result_text || ','; END IF;
      result_text := result_text || spine.eh_json_string(part.key) || ':' || spine.eh_canonical(part.value);
      first := false;
    END LOOP;
    RETURN result_text || '}';
  END IF;
  RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_json_scalar', MESSAGE='eh_json_scalar';
END $$;

CREATE FUNCTION spine.eh_sha(j jsonb) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
 SELECT encode(public.digest(convert_to(spine.eh_canonical(j),'UTF8'),'sha256'),'hex')
$$;

CREATE FUNCTION spine.eh_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION USING ERRCODE='23514', CONSTRAINT='eh_immutable', MESSAGE='eh_immutable';
END $$;

CREATE TABLE spine.emergency_handoff_settings (
 version integer PRIMARY KEY CHECK (version = 1),
 provisional boolean NOT NULL CHECK (provisional),
 settings jsonb NOT NULL,
 CONSTRAINT eh_settings_shape CHECK (settings = '{"first_deadline_seconds":60,"next_contact_seconds":60,"artifact_validity_seconds":604800,"lease_seconds":10,"permit_entry_seconds":10,"callback_budget_ms":1000,"queue_age_seconds":60,"rolling_window_seconds":60,"reservation_horizon_seconds":70,"max_starts":10,"batch_limit":20,"lock_timeout_ms":250,"statement_timeout_ms":2000,"fake_busy_timeout_ms":100}'::jsonb
  AND spine.eh_canonical(settings) IS NOT NULL)
);
INSERT INTO spine.emergency_handoff_settings VALUES (1,true,
 '{"first_deadline_seconds":60,"next_contact_seconds":60,"artifact_validity_seconds":604800,"lease_seconds":10,"permit_entry_seconds":10,"callback_budget_ms":1000,"queue_age_seconds":60,"rolling_window_seconds":60,"reservation_horizon_seconds":70,"max_starts":10,"batch_limit":20,"lock_timeout_ms":250,"statement_timeout_ms":2000,"fake_busy_timeout_ms":100}');
CREATE TRIGGER eh_settings_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_settings FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_settings ENABLE ALWAYS TRIGGER eh_settings_immutable;

ALTER TABLE spine.operators ADD CONSTRAINT eh_operators_tenant_id UNIQUE (tenant_id,operator_id);
CREATE TABLE spine.emergency_handoff_artifacts (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 artifact_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 request_id uuid NOT NULL,
 request_snapshot jsonb NOT NULL,
 request_canonical_hex text NOT NULL,
 artifact_snapshot jsonb NOT NULL,
 artifact_canonical_hex text NOT NULL,
 artifact_sha256 text NOT NULL CHECK (artifact_sha256 ~ '^[0-9a-f]{64}$'),
 ratification_proof jsonb NOT NULL,
 revision integer NOT NULL CHECK (revision > 0),
 replaces_artifact_id uuid,
 mode text NOT NULL CHECK (mode IN ('fake_auto','human_relay')),
 ratifier_operator_id uuid NOT NULL,
 ratified_by text NOT NULL,
 owner_operator_id uuid NOT NULL,
 owner_handle text NOT NULL,
 graph_release_ref text NOT NULL,
 settings_version integer NOT NULL REFERENCES spine.emergency_handoff_settings(version),
 valid_from timestamptz NOT NULL,
 expires_at timestamptz NOT NULL CHECK (expires_at > valid_from),
 UNIQUE(tenant_id,artifact_id), UNIQUE(tenant_id,request_id), UNIQUE(tenant_id,revision),
 FOREIGN KEY(tenant_id,replaces_artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,ratifier_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,graph_release_ref) REFERENCES spine.graph_releases(tenant_id,release_id)
);
CREATE TABLE spine.emergency_handoff_heads (
 tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id),
 artifact_id uuid NOT NULL,
 revision integer NOT NULL CHECK(revision > 0),
 FOREIGN KEY(tenant_id,artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id)
);
CREATE TABLE spine.emergency_handoff_revocations (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 artifact_id uuid NOT NULL,
 request_id uuid NOT NULL,
 request_snapshot jsonb NOT NULL,
 replacement_artifact_id uuid,
 revoked_by text NOT NULL,
 revoker_operator_id uuid NOT NULL,
 reason text NOT NULL,
 revoked_at timestamptz NOT NULL,
 PRIMARY KEY(tenant_id,artifact_id), UNIQUE(tenant_id,request_id),
 FOREIGN KEY(tenant_id,artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,replacement_artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,revoker_operator_id) REFERENCES spine.operators(tenant_id,operator_id)
);
CREATE TABLE spine.emergency_handoffs (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 episode_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 card_id uuid NOT NULL,
 predecessor jsonb,
 predecessor_seq bigint,
 origin_at timestamptz NOT NULL,
 origin_basis text NOT NULL CHECK(origin_basis IN ('discovery_only','callback_stage')),
 first_due_at timestamptz,
 phase text NOT NULL CHECK(phase IN ('waiting_proof','queued','awaiting_human','manual_required','human_confirmed')),
 manual_reason text,
 artifact_id uuid,
 artifact_sha256 text,
 contact_index integer NOT NULL DEFAULT 0 CHECK(contact_index BETWEEN 0 AND 3),
 next_due_at timestamptz,
 owner_operator_id uuid,
 page_id uuid,
 page_status text NOT NULL DEFAULT 'not_due' CHECK(page_status IN ('not_due','recorded_seam','unconfigured_contact','acknowledged_seam')),
 first_attempt_at timestamptz,
 first_deadline_missed_at timestamptz,
 last_observed_at timestamptz NOT NULL DEFAULT clock_timestamp(),
 recovery_pending boolean NOT NULL DEFAULT false,
 revision integer NOT NULL DEFAULT 1 CHECK(revision > 0),
 claim_requests jsonb NOT NULL DEFAULT '{}',
 claim_request jsonb,
 attempt_ids uuid[] NOT NULL DEFAULT ARRAY[gen_random_uuid(),gen_random_uuid(),gen_random_uuid(),gen_random_uuid()],
 transition_snapshot jsonb,
 CONSTRAINT eh_episode_slots CHECK(cardinality(attempt_ids)=4 AND array_position(attempt_ids,NULL) IS NULL),
 UNIQUE(tenant_id,episode_id), UNIQUE(tenant_id,card_id), UNIQUE(tenant_id,predecessor_seq),
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
 FOREIGN KEY(tenant_id,artifact_id) REFERENCES spine.emergency_handoff_artifacts(tenant_id,artifact_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 CONSTRAINT eh_episode_shape CHECK (
  (phase='manual_required')=(manual_reason IS NOT NULL)
  AND ((artifact_id IS NULL)=(artifact_sha256 IS NULL))
  AND ((origin_basis='discovery_only' AND first_due_at IS NULL)
       OR (origin_basis='callback_stage' AND first_due_at IS NOT NULL AND first_due_at=origin_at+interval '60 seconds'))
  AND (manual_reason IS NULL OR manual_reason IN ('source_incompatible','no_compatible_predecessor','ambiguous_predecessor','quarantined_predecessor','unsupported_occurrence','predecessor_changed','artifact_missing','artifact_expired','artifact_revoked','owner_unavailable','adapter_missing','backend_unavailable','shadow_relay','ladder_exhausted','outcome_unknown','clock_uncertain','release_changed','backend_conflict')))
);
CREATE TABLE spine.emergency_handoff_attempts (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 attempt_id uuid PRIMARY KEY,
 episode_id uuid NOT NULL,
 contact_index integer NOT NULL CHECK(contact_index BETWEEN 0 AND 3),
 expected_store_uuid uuid NOT NULL,
 prepared_xid pg_catalog.xid8 NOT NULL DEFAULT pg_catalog.pg_current_xact_id(),
 request_canonical_hex text NOT NULL,
 lookup_observations jsonb NOT NULL DEFAULT '[]',
 observation_xid pg_catalog.xid8,
 uncertainty_cause text,
 receipt_snapshot jsonb,
 receipt_canonical_hex text,
 result_provenance text,
 actual_result_kind text, -- declared accept unavailable/conflict; never a lookup item
 transition_snapshot jsonb,
 request_snapshot jsonb NOT NULL,
 request_sha256 text NOT NULL CHECK(request_sha256=spine.eh_sha(request_snapshot)),
 status text NOT NULL CHECK(status IN ('prepared','observed')),
 entry_at timestamptz,
 observed_at timestamptz,
 outcome text CHECK(outcome IN ('accepted','refused','unknown')),
 receipt_sha256 text,
 UNIQUE(tenant_id,attempt_id), UNIQUE(tenant_id,episode_id,contact_index),
 FOREIGN KEY(tenant_id,episode_id) REFERENCES spine.emergency_handoffs(tenant_id,episode_id),
 CONSTRAINT eh_attempt_shape CHECK((status='prepared' AND outcome IS NULL AND observed_at IS NULL)
 OR (status='observed' AND outcome IN ('accepted','refused') AND observed_at IS NOT NULL))
);
CREATE TABLE spine.emergency_handoff_outbox (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 attempt_id uuid NOT NULL,
 state text NOT NULL CHECK(state IN ('pending','claimed','reconcile','observed','cancelled')),
 claimant text,
 lease_generation integer NOT NULL DEFAULT 0 CHECK(lease_generation>=0),
 lease_expires_at timestamptz,
 pinned_epoch jsonb,
 settled_generation integer,
 settled_lookup_index integer,
 settled_revision integer,
 transition_snapshot jsonb,
 CONSTRAINT eh_settlement_shape CHECK (
 (settled_generation IS NULL AND settled_lookup_index IS NULL AND settled_revision IS NULL)
 OR (state='pending' AND settled_generation=lease_generation AND lease_generation>0
     AND settled_lookup_index>=0 AND settled_revision>0)),
 PRIMARY KEY(tenant_id,attempt_id),
 FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.emergency_handoff_attempts(tenant_id,attempt_id),
 CONSTRAINT eh_outbox_shape CHECK(state<>'claimed' OR (claimant IS NOT NULL AND length(btrim(claimant))>0
 AND lease_generation>0 AND lease_expires_at IS NOT NULL AND pinned_epoch IS NOT NULL AND jsonb_typeof(pinned_epoch)='object'))
);
CREATE TABLE spine.emergency_handoff_permits (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 permit_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 attempt_id uuid NOT NULL,
 generation integer NOT NULL CHECK(generation>0),
 issued_xid pg_catalog.xid8 NOT NULL DEFAULT pg_catalog.pg_current_xact_id(),
 authorization_epoch jsonb NOT NULL,
 cap_version bigint NOT NULL,
 cap_value integer NOT NULL CHECK(cap_value>=1),
 settings_sha256 text NOT NULL,
 transition_snapshot jsonb,
 settings_version integer NOT NULL REFERENCES spine.emergency_handoff_settings(version),
 reserved_at timestamptz NOT NULL,
 enter_before timestamptz NOT NULL,
 UNIQUE(tenant_id,permit_id), UNIQUE(tenant_id,attempt_id,generation),
 FOREIGN KEY(tenant_id,attempt_id) REFERENCES spine.emergency_handoff_attempts(tenant_id,attempt_id),
 CONSTRAINT eh_permit_shape CHECK(enter_before=reserved_at+interval '10 seconds')
);

-- Authority is a typed directory declaration, not a signature against a SQL
-- credential holder. The normal HTTP boundary supplies this transaction-local
-- declaration after verifying its session; arbitrary SQL can copy a real id.
