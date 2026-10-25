-- 5897 private combined successor; narrow typed-identity correction of 5889. STATIC / UNRUN / UNNUMBERED.
-- Apply only to exact 0133+0138, not after the separate 5881 phase-only draft.
-- This creates no installation, key, tenant, profile, READY row or permission.
BEGIN;
ALTER TABLE spine.triage_command_retention_control DROP CONSTRAINT triage_command_retention_control_mode_check;
ALTER TABLE spine.triage_command_retention_control ADD CONSTRAINT ha_mode_v1 CHECK(mode IN ('ready','reconciling','exit_stayed','profile_reconciling'));
ALTER TABLE spine.triage_command_retention_control
 ADD COLUMN effective_profile_digest text,
 ADD COLUMN profile_generation bigint NOT NULL DEFAULT 0,
 ADD COLUMN profile_transition_id uuid,
 ADD COLUMN profile_ready_digest text,
 ADD COLUMN profile_anchor_basis_digest text,
 ADD COLUMN issuance_generation text,
 ADD COLUMN key_head_digest text;
ALTER TABLE spine.triage_command_keys_private DROP CONSTRAINT triage_command_keys_private_purpose_check;
ALTER TABLE spine.triage_command_keys_private ADD CONSTRAINT ha_keys_purpose_v1 CHECK(purpose IN ('triage-command-binding/v1','holds-command-binding/v1','holds-reservation-token/v1'));
CREATE FUNCTION spine.ha_token_key_v1(purpose text,key_id text,material_sha256 text) RETURNS boolean LANGUAGE sql IMMUTABLE SET search_path=pg_catalog AS $$
SELECT CASE WHEN purpose='holds-reservation-token/v1' THEN coalesce(left(key_id,length('TEST_ONLY_HOLDS_RESERVATION_'))='TEST_ONLY_HOLDS_RESERVATION_' AND material_sha256 ~ '^[0-9a-f]{64}$' AND length(key_id)>length('TEST_ONLY_HOLDS_RESERVATION_'),false) ELSE true END
$$;
ALTER TABLE spine.triage_command_keys_private ADD CONSTRAINT ha_token_material_v1 CHECK(spine.ha_token_key_v1(purpose,key_id,material_sha256));

-- One closed extension of the existing physical clock envelope. Operator
-- visibility and the immutable generation horizon never follow paused expiry.
ALTER TABLE spine.triage_command_clock_basis_private DROP CONSTRAINT triage_command_clock_basis_private_data_class_check;
ALTER TABLE spine.triage_command_clock_basis_private DROP CONSTRAINT triage_command_clock_basis_private_check;
ALTER TABLE spine.triage_command_clock_basis_private ADD CONSTRAINT ha_clock_class_v3 CHECK(data_class IN ('triage_command_binding_private','triage_command_recovery_private','triage_command_access_private','triage_command_purge_private','holds_reservation_control_private','holds_admission_accounting_private'));
ALTER TABLE spine.triage_command_clock_basis_private ADD CONSTRAINT ha_clock_lifetime_v3 CHECK(
 (data_class='triage_command_binding_private' AND lifetime_seconds=86400)
 OR (data_class IN ('triage_command_recovery_private','holds_reservation_control_private') AND lifetime_seconds=604800)
 OR (data_class IN ('triage_command_access_private','triage_command_purge_private','holds_admission_accounting_private') AND lifetime_seconds=2592000));

CREATE TABLE spine.holds_admission_transition_clocks_private (
 tenant_id uuid NOT NULL, transition_id uuid NOT NULL,
 observed_at timestamptz NOT NULL, accounting_clock_id uuid NOT NULL,
 CONSTRAINT ha_transition_clock_pk PRIMARY KEY(tenant_id,transition_id),
 CONSTRAINT ha_transition_finite CHECK(isfinite(observed_at)),
 CONSTRAINT ha_transition_tenant_fk FOREIGN KEY(tenant_id) REFERENCES spine.triage_command_retention_control(tenant_id),
 CONSTRAINT ha_transition_clock_fk FOREIGN KEY(tenant_id,accounting_clock_id) REFERENCES spine.triage_command_clock_basis_private(tenant_id,clock_id) DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE spine.holds_admission_phases_private (
 tenant_id uuid NOT NULL,transition_id uuid NOT NULL,phase text NOT NULL,
 intention_digest text NOT NULL,intention text NOT NULL,payload text NOT NULL,
 payload_sha256 text NOT NULL,write_transaction bigint NOT NULL,
 retained_prepare text,control_before text NOT NULL,
 CONSTRAINT ha_phase_pk PRIMARY KEY(tenant_id,transition_id,phase),
 CONSTRAINT ha_phase_tenant_fk FOREIGN KEY(tenant_id) REFERENCES spine.triage_command_retention_control(tenant_id),
 CONSTRAINT ha_phase_clock_fk FOREIGN KEY(tenant_id,transition_id) REFERENCES spine.holds_admission_transition_clocks_private(tenant_id,transition_id) DEFERRABLE INITIALLY DEFERRED,
 CONSTRAINT ha_phase_closed CHECK(phase IN ('FENCED','APPLIED','READY')),
 CONSTRAINT ha_phase_tx CHECK(write_transaction>0),
 CONSTRAINT ha_phase_digests CHECK(intention_digest ~ '^[0-9a-f]{64}$' AND payload_sha256 ~ '^[0-9a-f]{64}$')
);
CREATE TABLE spine.holds_admission_profiles_private (
 tenant_id uuid NOT NULL,profile_generation bigint NOT NULL,
 profile_digest text NOT NULL,profile text NOT NULL,anchor_basis_digest text NOT NULL,
 admission_policy_digest text NOT NULL,provider_identity_digest text NOT NULL,
 transition_id uuid NOT NULL,
 CONSTRAINT ha_profile_pk PRIMARY KEY(tenant_id,profile_generation),
 CONSTRAINT ha_profile_identity UNIQUE(tenant_id,profile_generation,profile_digest),
 CONSTRAINT ha_profile_policy_identity UNIQUE(tenant_id,profile_generation,admission_policy_digest,anchor_basis_digest),
 CONSTRAINT ha_profile_source CHECK(admission_policy_digest='5a84fbee3e4f259da535f23f7dcbfa5cb6751343aad6fd00ac69eb69e3fa3e7d' AND provider_identity_digest='b370775707aa981280c8486702ee4dd51d96a905e8b7f44cf560372e7907bf0c'),
 CONSTRAINT ha_profile_generation CHECK(profile_generation>0),
 CONSTRAINT ha_profile_digests CHECK(profile_digest ~ '^[0-9a-f]{64}$' AND anchor_basis_digest ~ '^[0-9a-f]{64}$'),
 CONSTRAINT ha_profile_transition_fk FOREIGN KEY(tenant_id,transition_id) REFERENCES spine.holds_admission_transition_clocks_private(tenant_id,transition_id) DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE spine.holds_issuance_generations_private (
 tenant_id uuid NOT NULL,generation_id uuid NOT NULL,
 installation_identity_digest text NOT NULL,store_identity_digest text NOT NULL,
 profile_generation bigint NOT NULL,profile_policy_digest text NOT NULL,
 profile_anchor_digest text NOT NULL,token_key_id text NOT NULL,
 activated_at timestamptz NOT NULL,hard_not_after timestamptz NOT NULL,
 predecessor_digest text NOT NULL,transition_id uuid NOT NULL,
 purpose text NOT NULL DEFAULT 'holds-reservation-token/v1',
 CONSTRAINT ha_generation_pk PRIMARY KEY(tenant_id,generation_id),
 CONSTRAINT ha_generation_identity UNIQUE(tenant_id,generation_id,profile_policy_digest,token_key_id),
 CONSTRAINT ha_generation_purpose CHECK(purpose='holds-reservation-token/v1'),
 CONSTRAINT ha_generation_digests CHECK(installation_identity_digest ~ '^[0-9a-f]{64}$' AND store_identity_digest ~ '^[0-9a-f]{64}$' AND profile_policy_digest ~ '^[0-9a-f]{64}$' AND profile_anchor_digest ~ '^[0-9a-f]{64}$' AND predecessor_digest ~ '^[0-9a-f]{64}$'),
 CONSTRAINT ha_generation_horizon CHECK(isfinite(activated_at) AND isfinite(hard_not_after) AND hard_not_after=activated_at+interval '604800 seconds'),
 CONSTRAINT ha_generation_profile_fk FOREIGN KEY(tenant_id,profile_generation,profile_policy_digest,profile_anchor_digest) REFERENCES spine.holds_admission_profiles_private(tenant_id,profile_generation,admission_policy_digest,anchor_basis_digest) DEFERRABLE INITIALLY DEFERRED,
 CONSTRAINT ha_generation_key_fk FOREIGN KEY(tenant_id,purpose,token_key_id) REFERENCES spine.triage_command_keys_private(tenant_id,purpose,key_id) DEFERRABLE INITIALLY DEFERRED,
 CONSTRAINT ha_generation_transition_fk FOREIGN KEY(tenant_id,transition_id) REFERENCES spine.holds_admission_transition_clocks_private(tenant_id,transition_id) DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE spine.holds_reservations_private (
 tenant_id uuid NOT NULL,command_id uuid NOT NULL,owner_operator_id uuid NOT NULL,
 card_id uuid NOT NULL,operation text NOT NULL,admission_class text NOT NULL,
 issuance_generation uuid NOT NULL,issuing_profile_policy_digest text NOT NULL,
 issued_at timestamptz NOT NULL,expires_at timestamptz NOT NULL,
 token_key_id text NOT NULL,control_clock_id uuid NOT NULL,
 creation_state text NOT NULL DEFAULT 'active',actual_command_id uuid,
 binding_schema integer NOT NULL DEFAULT 3,
 protocol text NOT NULL DEFAULT 'holds-reservation/v1',
 CONSTRAINT ha_reservation_pk PRIMARY KEY(tenant_id,command_id),
 CONSTRAINT ha_reservation_map_identity UNIQUE(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,protocol,issuance_generation,creation_state),
 CONSTRAINT ha_reservation_class CHECK(admission_class IN ('fictional-j6/v1','holds-operator/v1')),
 CONSTRAINT ha_reservation_operation CHECK(operation IN ('contact-attempt','handoff-confirm','audience-discharge','notice-resolve','stale-resolve')),
 CONSTRAINT ha_reservation_state CHECK(creation_state IN ('active','consumed','retired')),
 CONSTRAINT ha_reservation_actual CHECK((creation_state='consumed' AND actual_command_id IS NOT NULL AND actual_command_id=command_id) OR (creation_state<>'consumed' AND actual_command_id IS NULL)),
 CONSTRAINT ha_reservation_protocol CHECK(protocol='holds-reservation/v1' AND binding_schema=3),
 CONSTRAINT ha_reservation_expiry CHECK(isfinite(issued_at) AND isfinite(expires_at) AND expires_at>issued_at AND expires_at<=issued_at+interval '604800 seconds'),
 CONSTRAINT ha_reservation_owner_fk FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 CONSTRAINT ha_reservation_card_fk FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
 CONSTRAINT ha_reservation_generation_fk FOREIGN KEY(tenant_id,issuance_generation,issuing_profile_policy_digest,token_key_id) REFERENCES spine.holds_issuance_generations_private(tenant_id,generation_id,profile_policy_digest,token_key_id) DEFERRABLE INITIALLY DEFERRED,
 CONSTRAINT ha_reservation_clock_fk FOREIGN KEY(tenant_id,control_clock_id) REFERENCES spine.triage_command_clock_basis_private(tenant_id,clock_id) DEFERRABLE INITIALLY DEFERRED,
 CONSTRAINT ha_reservation_actual_fk FOREIGN KEY(tenant_id,actual_command_id) REFERENCES spine.triage_commands_private(tenant_id,command_id) DEFERRABLE INITIALLY DEFERRED
);
CREATE INDEX ha_reservation_owner ON spine.holds_reservations_private(tenant_id,owner_operator_id,card_id);
CREATE INDEX ha_reservation_key ON spine.holds_reservations_private(tenant_id,token_key_id);

-- Existing immutable map and binding triggers protect every added field.
-- Legacy schema1 bytes and key purpose remain exact; schema2 is never admitted.
ALTER TABLE spine.triage_commands_private DROP CONSTRAINT triage_commands_private_version_check;
ALTER TABLE spine.triage_commands_private
 ADD COLUMN admission_class text NOT NULL DEFAULT 'fictional-j6/v1',
 ADD COLUMN reservation_protocol text,
 ADD COLUMN issuance_generation uuid,
 ADD COLUMN reservation_state text,
 ADD CONSTRAINT ha_map_dispatch CHECK(coalesce(
   (version=1 AND admission_class='fictional-j6/v1' AND reservation_protocol IS NULL AND issuance_generation IS NULL AND reservation_state IS NULL)
   OR (version=3 AND family='holds' AND admission_class IN ('fictional-j6/v1','holds-operator/v1') AND reservation_protocol='holds-reservation/v1' AND issuance_generation IS NOT NULL AND reservation_state='consumed'),false)),
 ADD CONSTRAINT ha_map_class_schema_identity UNIQUE(tenant_id,command_id,admission_class,version),
 ADD CONSTRAINT ha_map_binding_identity UNIQUE(tenant_id,command_id,admission_class,version,reservation_protocol,issuance_generation),
 ADD CONSTRAINT ha_map_reservation_fk FOREIGN KEY(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,reservation_protocol,issuance_generation,reservation_state) REFERENCES spine.holds_reservations_private(tenant_id,command_id,owner_operator_id,card_id,operation,admission_class,protocol,issuance_generation,creation_state) DEFERRABLE INITIALLY DEFERRED;
ALTER TABLE spine.triage_command_binding_private DROP CONSTRAINT triage_command_binding_private_binding_schema_check;
ALTER TABLE spine.triage_command_binding_private
 ADD COLUMN admission_class text NOT NULL DEFAULT 'fictional-j6/v1',
 ADD COLUMN reservation_protocol text,
 ADD COLUMN issuance_generation uuid,
 ADD CONSTRAINT ha_binding_dispatch CHECK(coalesce(
   (binding_schema=1 AND admission_class='fictional-j6/v1' AND reservation_protocol IS NULL AND issuance_generation IS NULL)
   OR (binding_schema=3 AND purpose='holds-command-binding/v1' AND admission_class IN ('fictional-j6/v1','holds-operator/v1') AND reservation_protocol='holds-reservation/v1' AND issuance_generation IS NOT NULL),false)),
 ADD CONSTRAINT ha_binding_identity UNIQUE(tenant_id,command_id,admission_class,binding_schema,reservation_protocol,issuance_generation),
 ADD CONSTRAINT ha_binding_class_schema_fk FOREIGN KEY(tenant_id,command_id,admission_class,binding_schema) REFERENCES spine.triage_commands_private(tenant_id,command_id,admission_class,version) DEFERRABLE INITIALLY DEFERRED,
 ADD CONSTRAINT ha_binding_map_fk FOREIGN KEY(tenant_id,command_id,admission_class,binding_schema,reservation_protocol,issuance_generation) REFERENCES spine.triage_commands_private(tenant_id,command_id,admission_class,version,reservation_protocol,issuance_generation) DEFERRABLE INITIALLY DEFERRED;

ALTER TABLE spine.holds_reservations_private DROP CONSTRAINT ha_reservation_actual_fk;
ALTER TABLE spine.holds_reservations_private ADD CONSTRAINT ha_reservation_actual_fk FOREIGN KEY(tenant_id,actual_command_id,admission_class,binding_schema,protocol,issuance_generation) REFERENCES spine.triage_commands_private(tenant_id,command_id,admission_class,version,reservation_protocol,issuance_generation) DEFERRABLE INITIALLY DEFERRED;
ALTER TABLE spine.triage_command_retention_control
 ADD COLUMN active_profile_generation bigint,
 ADD COLUMN issuance_generation_id uuid,
 ADD CONSTRAINT ha_control_profile_fk FOREIGN KEY(tenant_id,active_profile_generation,effective_profile_digest) REFERENCES spine.holds_admission_profiles_private(tenant_id,profile_generation,profile_digest) DEFERRABLE INITIALLY DEFERRED,
 ADD CONSTRAINT ha_control_generation_fk FOREIGN KEY(tenant_id,issuance_generation_id) REFERENCES spine.holds_issuance_generations_private(tenant_id,generation_id) DEFERRABLE INITIALLY DEFERRED;
CREATE FUNCTION spine.ha_control_v3(g bigint,a bigint,i uuid,generation text,profile text,anchor text,head text) RETURNS boolean LANGUAGE sql IMMUTABLE SET search_path=pg_catalog AS $$
SELECT coalesce((g=0 AND a IS NULL AND i IS NULL AND generation IS NULL AND anchor IS NULL AND head IS NULL)
 OR (g>0 AND a=g AND i IS NOT NULL AND i=(generation::jsonb->>'generation_id')::uuid AND profile ~ '^[0-9a-f]{64}$' AND anchor ~ '^[0-9a-f]{64}$' AND head ~ '^[0-9a-f]{64}$'),false)
$$;
ALTER TABLE spine.triage_command_retention_control ADD CONSTRAINT ha_control_shape CHECK(spine.ha_control_v3(profile_generation,active_profile_generation,issuance_generation_id,issuance_generation,effective_profile_digest,profile_anchor_basis_digest,key_head_digest));

-- Enforce immutable identity and a one-way physical creation state. Expiry is
-- independently compared with G below; physical retention never renews it.
CREATE FUNCTION spine.ha_reservation_update_v3() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
 IF (to_jsonb(NEW)-'creation_state'-'actual_command_id') IS DISTINCT FROM (to_jsonb(OLD)-'creation_state'-'actual_command_id')
    OR OLD.creation_state<>'active' OR NEW.creation_state NOT IN ('consumed','retired') THEN
  RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='reservation immutable identity or terminal state';
 END IF;
 RETURN NEW;
END;
$$;
CREATE TRIGGER ha_reservation_update BEFORE UPDATE ON spine.holds_reservations_private FOR EACH ROW EXECUTE FUNCTION spine.ha_reservation_update_v3();

-- Deferred joins are evaluated on the final transaction state. They establish
-- storage coherence only; actor/source entitlement and actual K/R lineage are
-- separate request obligations, and READY remains closed in this source cut.
CREATE FUNCTION spine.ha_storage_consistent_v3() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE t uuid; bad boolean;
BEGIN
 t:=coalesce(NEW.tenant_id,OLD.tenant_id);
 -- Creation proof is event-local. The binding may later be lawfully purged
 -- before the recovery map; no reverse lifetime-extending FK is installed.
 IF TG_TABLE_NAME='holds_reservations_private' AND TG_OP<>'DELETE' THEN
  IF NEW.creation_state='consumed' AND NOT EXISTS(
   SELECT 1 FROM spine.triage_command_binding_private b
   WHERE (b.tenant_id,b.command_id,b.admission_class,b.binding_schema,b.reservation_protocol,b.issuance_generation)
    =(NEW.tenant_id,NEW.command_id,NEW.admission_class,NEW.binding_schema,NEW.protocol,NEW.issuance_generation)) THEN
   RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='reservation consumption requires exact binding';
  END IF;
 END IF;
 SELECT EXISTS(
  SELECT 1 FROM spine.holds_reservations_private r
  JOIN spine.holds_issuance_generations_private g ON (g.tenant_id,g.generation_id)=(r.tenant_id,r.issuance_generation)
  LEFT JOIN spine.triage_commands_private m ON (m.tenant_id,m.command_id)=(r.tenant_id,r.actual_command_id)
  JOIN spine.triage_command_clock_basis_private b ON (b.tenant_id,b.clock_id)=(r.tenant_id,r.control_clock_id)
  JOIN spine.retention_clocks c ON (c.tenant_id,c.clock_id)=(b.tenant_id,b.clock_id)
  WHERE r.tenant_id=t AND (r.issued_at<g.activated_at OR r.issued_at>=g.hard_not_after
   OR r.expires_at<>least(r.issued_at+interval '604800 seconds',g.hard_not_after)
   OR (r.creation_state='consumed' AND (m.command_id IS NULL OR m.prepare_at<r.issued_at OR m.prepare_at>=r.expires_at))
   OR b.subject_id<>r.command_id OR b.anchor_at<>r.issued_at
   OR b.data_class<>'holds_reservation_control_private' OR b.lifetime_seconds<>604800
   OR b.shortened_at IS NOT NULL OR b.policy_revision<>1 OR b.policy_ref<>'TC-2026-10-16-v1'
   OR c.subject_ref<>r.command_id::text OR c.data_class<>b.data_class OR c.policy_ref<>b.policy_ref)
 ) INTO bad;
 IF bad THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='reservation generation or clock inconsistent'; END IF;
 SELECT EXISTS(
  SELECT 1 FROM spine.holds_admission_transition_clocks_private a
  JOIN spine.triage_command_clock_basis_private b ON (b.tenant_id,b.clock_id)=(a.tenant_id,a.accounting_clock_id)
  JOIN spine.retention_clocks c ON (c.tenant_id,c.clock_id)=(b.tenant_id,b.clock_id)
  WHERE a.tenant_id=t AND (b.subject_id<>a.transition_id OR b.anchor_at<>a.observed_at
   OR b.data_class<>'holds_admission_accounting_private' OR b.lifetime_seconds<>2592000
   OR b.shortened_at IS NOT NULL OR b.policy_revision<>1 OR b.policy_ref<>'TC-2026-10-16-v1'
   OR c.subject_ref<>a.transition_id::text OR c.data_class<>b.data_class OR c.policy_ref<>b.policy_ref)
 ) INTO bad;
 IF bad THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='admission accounting clock inconsistent'; END IF;
 RETURN NULL;
END;
$$;
CREATE CONSTRAINT TRIGGER ha_reservation_storage AFTER INSERT OR UPDATE OR DELETE ON spine.holds_reservations_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.ha_storage_consistent_v3();
CREATE CONSTRAINT TRIGGER ha_generation_storage AFTER INSERT OR DELETE ON spine.holds_issuance_generations_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.ha_storage_consistent_v3();
CREATE CONSTRAINT TRIGGER ha_transition_storage AFTER INSERT OR DELETE ON spine.holds_admission_transition_clocks_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.ha_storage_consistent_v3();
CREATE TRIGGER ha_phase_immutable BEFORE UPDATE ON spine.holds_admission_phases_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE TRIGGER ha_profile_immutable BEFORE UPDATE ON spine.holds_admission_profiles_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE TRIGGER ha_generation_immutable BEFORE UPDATE ON spine.holds_issuance_generations_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE TRIGGER ha_transition_immutable BEFORE UPDATE ON spine.holds_admission_transition_clocks_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();

-- Fixed table set. Preserve 0116 application SELECT/INSERT/UPDATE; no DELETE,
-- TRUNCATE, console or PUBLIC grants. These grants are not request authority.
ALTER TABLE spine.holds_admission_transition_clocks_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_admission_transition_clocks_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_admission_transition_clocks_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_admission_transition_clocks_private FROM PUBLIC,spine_console_reader,spine_console_owner;
ALTER TABLE spine.holds_admission_phases_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_admission_phases_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_admission_phases_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_admission_phases_private FROM PUBLIC,spine_console_reader,spine_console_owner;
ALTER TABLE spine.holds_admission_profiles_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_admission_profiles_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_admission_profiles_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_admission_profiles_private FROM PUBLIC,spine_console_reader,spine_console_owner;
ALTER TABLE spine.holds_issuance_generations_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_issuance_generations_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_issuance_generations_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_issuance_generations_private FROM PUBLIC,spine_console_reader,spine_console_owner;
ALTER TABLE spine.holds_reservations_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_reservations_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_reservations_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_reservations_private FROM PUBLIC,spine_console_reader,spine_console_owner;
REVOKE ALL ON FUNCTION spine.ha_token_key_v1(text,text,text),spine.ha_reservation_update_v3(),spine.ha_storage_consistent_v3(),spine.ha_control_v3(bigint,bigint,uuid,text,text,text,text) FROM PUBLIC,spine_console_reader,spine_console_owner;
GRANT SELECT,INSERT,UPDATE ON spine.holds_admission_transition_clocks_private TO spine_app;
GRANT SELECT,INSERT,UPDATE ON spine.holds_admission_phases_private TO spine_app;
GRANT SELECT,INSERT,UPDATE ON spine.holds_admission_profiles_private TO spine_app;
GRANT SELECT,INSERT,UPDATE ON spine.holds_issuance_generations_private TO spine_app;
GRANT SELECT,INSERT,UPDATE ON spine.holds_reservations_private TO spine_app;
GRANT EXECUTE ON FUNCTION spine.ha_token_key_v1(text,text,text),spine.ha_reservation_update_v3(),spine.ha_storage_consistent_v3(),spine.ha_control_v3(bigint,bigint,uuid,text,text,text,text) TO spine_app;
-- No schema_migrations INSERT: root reserves the eventual number and ceremony.
COMMIT;
