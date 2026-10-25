-- Private static candidate; fictional command recovery only. No grant widening.
-- Number 0133 requires contiguous-number revalidation at composition.
BEGIN;
ALTER TABLE spine.event_staging ADD CONSTRAINT tc_staging_tenant_id UNIQUE(tenant_id,staging_id);
CREATE TABLE spine.triage_command_retention_control (
 tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id),
 restore_epoch uuid NOT NULL, mode text NOT NULL CHECK(mode IN ('ready','reconciling','exit_stayed')),
 inventory_revision bigint NOT NULL CHECK(inventory_revision>0),
 safety_revision bigint NOT NULL DEFAULT 1 CHECK(safety_revision>0),
 ready_session_id uuid,ready_baseline_id uuid,ready_baseline_version integer,
 ready_baseline_sha256 text,ready_at timestamptz,ready_safety_revision bigint,
 reconciled_at timestamptz, settings_sha256 text NOT NULL DEFAULT '94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f'
 CHECK(settings_sha256='94e05926cfffa74a93ec131d0d2b30b079ae65f3930d1e9b722a2c206287d85f')
);
-- No startup INSERT: a missing control fence always refuses.
CREATE TABLE spine.triage_command_keys_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id), purpose text NOT NULL CHECK(purpose='triage-command-binding/v1'),
 key_id text NOT NULL, created_at timestamptz NOT NULL DEFAULT clock_timestamp(), state text NOT NULL CHECK(state IN ('current','lookup')),
 inventory_revision bigint NOT NULL CHECK(inventory_revision>0),
 PRIMARY KEY(tenant_id,purpose,key_id)
);
CREATE UNIQUE INDEX tc_one_current_key ON spine.triage_command_keys_private(tenant_id,purpose) WHERE state='current';
CREATE TABLE spine.triage_commands_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id), command_id uuid NOT NULL,
 owner_operator_id uuid NOT NULL, card_id uuid NOT NULL,
 operation text NOT NULL CHECK(operation IN ('ratify','not-campus')), version integer NOT NULL CHECK(version=1),
 prepare_at timestamptz NOT NULL, execute_until timestamptz NOT NULL,
 CHECK(execute_until=prepare_at+interval '600 seconds'),
 recover_clock_id uuid NOT NULL, restore_epoch uuid NOT NULL,
 PRIMARY KEY(tenant_id,command_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id),
 FOREIGN KEY(tenant_id,recover_clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id)
);
CREATE TABLE spine.triage_command_sources_private (
 tenant_id uuid NOT NULL,command_id uuid NOT NULL,report_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,command_id,report_id),
 FOREIGN KEY(tenant_id,command_id) REFERENCES spine.triage_commands_private(tenant_id,command_id)
 -- Deliberately no report FK: missing captured ancestry must deny, not erase history.
);
CREATE TABLE spine.triage_command_binding_private (
 tenant_id uuid NOT NULL,command_id uuid NOT NULL,binding_schema integer NOT NULL CHECK(binding_schema=1),
 purpose text NOT NULL CHECK(purpose='triage-command-binding/v1'),key_id text NOT NULL,
 digest bytea NOT NULL CHECK(octet_length(digest)=32),binding_clock_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,command_id),
 FOREIGN KEY(tenant_id,command_id) REFERENCES spine.triage_commands_private(tenant_id,command_id),
 FOREIGN KEY(tenant_id,purpose,key_id) REFERENCES spine.triage_command_keys_private(tenant_id,purpose,key_id),
 FOREIGN KEY(tenant_id,binding_clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id)
);
CREATE TABLE spine.triage_command_events_private (
 tenant_id uuid NOT NULL,command_id uuid NOT NULL,event_kind text NOT NULL,
 observed_at timestamptz NOT NULL,staging_id uuid,
 PRIMARY KEY(tenant_id,command_id,event_kind),
 CHECK(event_kind IN ('prepared','committed','refused','cancelled','expired','acknowledged','restore_indeterminate')),
 CHECK((event_kind='committed')=(staging_id IS NOT NULL)),
 FOREIGN KEY(tenant_id,command_id) REFERENCES spine.triage_commands_private(tenant_id,command_id),
 FOREIGN KEY(tenant_id,staging_id) REFERENCES spine.event_staging(tenant_id,staging_id)
);
CREATE UNIQUE INDEX tc_one_final ON spine.triage_command_events_private(tenant_id,command_id)
 WHERE event_kind IN ('committed','refused','cancelled','expired');
CREATE TABLE spine.triage_command_slots_private (
 tenant_id uuid NOT NULL,owner_operator_id uuid NOT NULL,card_id uuid NOT NULL,command_id uuid,
 status text NOT NULL DEFAULT 'prepared' CHECK(status IN ('prepared','committed','refused','cancelled','expired','indeterminate')),
 PRIMARY KEY(tenant_id,owner_operator_id,card_id),UNIQUE(tenant_id,command_id),
 FOREIGN KEY(tenant_id,command_id) REFERENCES spine.triage_commands_private(tenant_id,command_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id)
);
CREATE TABLE spine.triage_command_access_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),audit_id uuid NOT NULL,requester_operator_id uuid NOT NULL,
 purpose text NOT NULL CHECK(purpose IN ('new_intent','result_recovery','current_queue_discovery','cancel_intent','acknowledge_result')),
 observed_at timestamptz NOT NULL,disposition text NOT NULL CHECK(disposition IN ('disclosed','unavailable')),
 clock_id uuid NOT NULL,PRIMARY KEY(tenant_id,audit_id),
 FOREIGN KEY(tenant_id,requester_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id)
);
CREATE TABLE spine.triage_command_access_targets_private (
 tenant_id uuid NOT NULL,audit_id uuid NOT NULL,command_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,audit_id,command_id),
 FOREIGN KEY(tenant_id,audit_id) REFERENCES spine.triage_command_access_private(tenant_id,audit_id)
 -- Command UUID is a retained audit value, not a FK into the shorter map.
);
CREATE TABLE spine.triage_command_clock_basis_private (
 tenant_id uuid NOT NULL,clock_id uuid NOT NULL,subject_id uuid NOT NULL,
 data_class text NOT NULL CHECK(data_class IN ('triage_command_binding_private','triage_command_recovery_private','triage_command_access_private','triage_command_purge_private')),
 anchor_at timestamptz NOT NULL,lifetime_seconds bigint NOT NULL,
 CHECK((data_class='triage_command_binding_private' AND lifetime_seconds=86400)
    OR (data_class='triage_command_recovery_private' AND lifetime_seconds=604800)
    OR (data_class IN ('triage_command_access_private','triage_command_purge_private') AND lifetime_seconds=2592000)),
 shortened_at timestamptz CHECK(shortened_at IS NULL OR (data_class='triage_command_recovery_private' AND shortened_at>=anchor_at)),policy_ref text NOT NULL CHECK(policy_ref='TC-2026-10-16-v1'),
 policy_revision bigint NOT NULL DEFAULT 1 CHECK(policy_revision>0),
 safety_revision bigint NOT NULL DEFAULT 1 CHECK(safety_revision>0),
 PRIMARY KEY(tenant_id,clock_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id)
);
CREATE TABLE spine.triage_command_purge_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),operation_id uuid NOT NULL,
 subject_id uuid NOT NULL,group_kind text NOT NULL CHECK(group_kind IN ('binding','recovery','audit')),
 observed_at timestamptz NOT NULL,clock_id uuid NOT NULL,
 disposition text NOT NULL CHECK(disposition IN ('intended','completed','stayed','aborted')),
 retained_store_id uuid,retained_sequence bigint CHECK(retained_sequence>0),
 completion_retained boolean NOT NULL DEFAULT false,
 CHECK(disposition<>'completed' OR (retained_store_id IS NOT NULL AND retained_sequence IS NOT NULL)),
 PRIMARY KEY(tenant_id,operation_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id)
);
-- Restore admission is private accounting, not a public recovery capability.
CREATE TABLE spine.triage_command_restore_sessions_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),session_id uuid NOT NULL,
 store_id uuid NOT NULL,source_epoch uuid NOT NULL,target_epoch uuid NOT NULL,
 source_checkpoint bigint NOT NULL CHECK(source_checkpoint>=0),upper_checkpoint bigint NOT NULL,
 entry_at timestamptz NOT NULL,safety_revision bigint NOT NULL,
 clock_id uuid NOT NULL,state text NOT NULL CHECK(state IN ('reconciling','ready')),
 source_ready_receipt jsonb,baseline_id uuid,baseline_version integer,baseline_sha256 text,baseline_sequence bigint,
 ready_at timestamptz,safety_checkpoint bigint,completion_retained boolean NOT NULL DEFAULT false,
 PRIMARY KEY(tenant_id,session_id),UNIQUE(tenant_id,store_id,source_epoch,source_checkpoint),
 CHECK(source_epoch<>target_epoch),CHECK(upper_checkpoint>=source_checkpoint),
 CHECK(safety_revision>0),CHECK(ready_at IS NULL OR ready_at>=entry_at),
 CHECK(state<>'ready' OR (baseline_id IS NOT NULL AND baseline_version IS NOT NULL AND baseline_version>0 AND baseline_sha256 IS NOT NULL AND baseline_sequence IS NOT NULL AND baseline_sequence>0 AND ready_at IS NOT NULL AND safety_checkpoint IS NOT NULL)),
 CHECK(NOT completion_retained OR state='ready'),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id)
);
ALTER TABLE spine.retention_pauses ADD CONSTRAINT tc_pause_tenant_id UNIQUE(tenant_id,pause_id);
CREATE TABLE spine.triage_command_restore_barriers_private (
 tenant_id uuid NOT NULL,session_id uuid NOT NULL,pause_id uuid NOT NULL,
 clock_id uuid NOT NULL,entered_at timestamptz NOT NULL,closed_at timestamptz,
 PRIMARY KEY(tenant_id,session_id,pause_id),UNIQUE(tenant_id,session_id,clock_id),
 FOREIGN KEY(tenant_id,session_id) REFERENCES spine.triage_command_restore_sessions_private(tenant_id,session_id)
 -- Clock/pause UUIDs are accounting values: their shorter targets may be
 -- lawfully deleted by this exact session before its30d accounting expires.
);
CREATE TABLE spine.triage_command_restore_outcomes_private (
 tenant_id uuid NOT NULL,session_id uuid NOT NULL,operation_id uuid NOT NULL,
 source_record_sha256 text NOT NULL CHECK(length(source_record_sha256)=64),
 outcome text NOT NULL CHECK(outcome IN ('reconstructed_deleted','already_absent','stayed_for_safety','unresolved')),
 observed_at timestamptz NOT NULL,safety_revision bigint NOT NULL,
 PRIMARY KEY(tenant_id,session_id,operation_id),
 FOREIGN KEY(tenant_id,session_id) REFERENCES spine.triage_command_restore_sessions_private(tenant_id,session_id)
);
CREATE TABLE spine.triage_command_safety_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),safety_id uuid NOT NULL,
 epoch uuid NOT NULL,clock_id uuid,cause text NOT NULL CHECK(cause IN ('hold','discovery','restore','exit')),
 opened_at timestamptz NOT NULL,closed_at timestamptz,accounting_clock_id uuid NOT NULL,retained_frontier bigint NOT NULL DEFAULT 0,
 CHECK(closed_at IS NULL OR closed_at>=opened_at),
 PRIMARY KEY(tenant_id,safety_id),
 FOREIGN KEY(tenant_id,accounting_clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id) DEFERRABLE INITIALLY DEFERRED
 -- A scope UUID is retained as an accounting value; deletion never cascades.
);
CREATE TABLE spine.triage_command_debts_private (
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),debt_id uuid NOT NULL,
 subject_id uuid NOT NULL,subject_kind text NOT NULL CHECK(subject_kind IN ('restore','safety','purge')),
 observed_at timestamptz NOT NULL,owner_operator_id uuid,
 assignment_state text NOT NULL CHECK(assignment_state IN ('assigned','unassigned')),
 outcome text NOT NULL CHECK(outcome IN ('unresolved','resolved')),clock_id uuid NOT NULL,
 PRIMARY KEY(tenant_id,debt_id),UNIQUE(tenant_id,subject_kind,subject_id),
 FOREIGN KEY(tenant_id,owner_operator_id) REFERENCES spine.operators(tenant_id,operator_id),
 FOREIGN KEY(tenant_id,clock_id) REFERENCES spine.retention_clocks(tenant_id,clock_id),
 CHECK((assignment_state='assigned')=(owner_operator_id IS NOT NULL))
);
-- Retained identities/bindings/events cannot be rewritten. Registered class
-- destruction is DELETE, not an UPDATE disguised as a new identity.
CREATE FUNCTION spine.tc_no_update() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='command immutable record'; END; $$;
CREATE TRIGGER tc_map_immutable BEFORE UPDATE ON spine.triage_commands_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE TRIGGER tc_binding_immutable BEFORE UPDATE ON spine.triage_command_binding_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE TRIGGER tc_source_immutable BEFORE UPDATE ON spine.triage_command_sources_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE TRIGGER tc_event_immutable BEFORE UPDATE ON spine.triage_command_events_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
CREATE FUNCTION spine.tc_slot_consistent() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE bad boolean;
BEGIN
 SELECT EXISTS(
 SELECT 1 FROM spine.triage_command_slots_private s
 LEFT JOIN spine.triage_commands_private c ON (c.tenant_id,c.command_id)=(s.tenant_id,s.command_id)
 WHERE s.tenant_id=coalesce(NEW.tenant_id,OLD.tenant_id) AND
 (c.command_id IS NULL OR c.owner_operator_id<>s.owner_operator_id OR c.card_id<>s.card_id
 OR EXISTS(SELECT 1 FROM spine.triage_command_events_private e WHERE e.tenant_id=s.tenant_id AND e.command_id=s.command_id AND e.event_kind='acknowledged')
 OR NOT EXISTS(SELECT 1 FROM spine.triage_command_events_private e WHERE e.tenant_id=s.tenant_id AND e.command_id=s.command_id AND e.event_kind='prepared')
 OR s.status<>CASE WHEN EXISTS(SELECT 1 FROM spine.triage_command_events_private e WHERE e.tenant_id=s.tenant_id AND e.command_id=s.command_id AND e.event_kind='restore_indeterminate') THEN 'indeterminate' ELSE coalesce((SELECT e.event_kind FROM spine.triage_command_events_private e WHERE e.tenant_id=s.tenant_id AND e.command_id=s.command_id AND e.event_kind IN ('committed','refused','cancelled','expired')),'prepared') END)) INTO bad;
 IF bad THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='command slot inconsistent'; END IF;
 RETURN NULL;
END; $$;
CREATE CONSTRAINT TRIGGER tc_slot_check AFTER INSERT OR UPDATE OR DELETE ON spine.triage_command_slots_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.tc_slot_consistent();
CREATE CONSTRAINT TRIGGER tc_event_slot_check AFTER INSERT OR DELETE ON spine.triage_command_events_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.tc_slot_consistent();
-- 5529 integration: the same closed table set and security operations,
-- written explicitly so the existing per-table RLS law can inspect them.
ALTER TABLE spine.triage_command_retention_control ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_retention_control FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_retention_control USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_retention_control FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_keys_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_keys_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_keys_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_keys_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_commands_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_commands_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_commands_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_commands_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_sources_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_sources_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_sources_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_sources_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_binding_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_binding_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_binding_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_binding_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_events_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_events_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_events_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_events_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_slots_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_slots_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_slots_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_slots_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_access_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_access_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_access_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_access_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_access_targets_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_access_targets_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_access_targets_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_access_targets_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_clock_basis_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_clock_basis_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_clock_basis_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_clock_basis_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_purge_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_purge_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_purge_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_purge_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_restore_sessions_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_restore_sessions_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_restore_sessions_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_restore_sessions_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_restore_barriers_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_restore_barriers_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_restore_barriers_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_restore_barriers_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_restore_outcomes_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_restore_outcomes_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_restore_outcomes_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_restore_outcomes_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_safety_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_safety_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_safety_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_safety_private FROM PUBLIC, spine_console_reader, spine_console_owner;
ALTER TABLE spine.triage_command_debts_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.triage_command_debts_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.triage_command_debts_private USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());
REVOKE ALL ON spine.triage_command_debts_private FROM PUBLIC, spine_console_reader, spine_console_owner;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0133', '(computed by the apply harness at apply time)');

COMMIT;
