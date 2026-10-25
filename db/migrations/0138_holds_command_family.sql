--5758 PRIVATE STATIC / UNRUN. Provisional number; no application/activation.
-- HC logical policy reuses TC physical private classes and its independent
-- retained deletion/safety/restore envelope; operator access adds calendar caps.
BEGIN;
ALTER TABLE spine.triage_commands_private ADD COLUMN family text NOT NULL DEFAULT 'triage' CHECK(family IN ('triage','holds'));
ALTER TABLE spine.triage_commands_private ADD COLUMN captured_source_count integer NOT NULL DEFAULT 0 CHECK(captured_source_count BETWEEN 0 AND 256);
ALTER TABLE spine.triage_commands_private DROP CONSTRAINT triage_commands_private_operation_check;
ALTER TABLE spine.triage_commands_private ADD CONSTRAINT hc_closed_operation CHECK(
 (family='triage' AND operation IN ('ratify','not-campus')) OR
 (family='holds' AND operation IN ('contact-attempt','handoff-confirm','audience-discharge','notice-resolve','stale-resolve')));
ALTER TABLE spine.triage_commands_private ADD CONSTRAINT hc_command_family_unique UNIQUE(tenant_id,command_id,family);
ALTER TABLE spine.triage_command_slots_private ADD COLUMN family text NOT NULL DEFAULT 'triage' CHECK(family IN ('triage','holds'));
ALTER TABLE spine.triage_command_slots_private DROP CONSTRAINT triage_command_slots_private_pkey;
ALTER TABLE spine.triage_command_slots_private ADD PRIMARY KEY(tenant_id,owner_operator_id,card_id,family);
ALTER TABLE spine.triage_command_slots_private ADD CONSTRAINT hc_slot_family_fk FOREIGN KEY(tenant_id,command_id,family) REFERENCES spine.triage_commands_private(tenant_id,command_id,family);
ALTER TABLE spine.triage_command_keys_private ADD COLUMN material_sha256 text;
ALTER TABLE spine.triage_command_keys_private ADD CONSTRAINT hc_key_material CHECK(purpose<>'holds-command-binding/v1' OR (left(key_id,length('TEST_ONLY_HOLDS_BINDING_'))='TEST_ONLY_HOLDS_BINDING_' AND material_sha256 IS NOT NULL AND material_sha256 ~ '^[0-9a-f]{64}$'));
ALTER TABLE spine.triage_command_keys_private DROP CONSTRAINT triage_command_keys_private_purpose_check;
ALTER TABLE spine.triage_command_keys_private ADD CHECK(purpose IN ('triage-command-binding/v1','holds-command-binding/v1'));
ALTER TABLE spine.triage_command_binding_private DROP CONSTRAINT triage_command_binding_private_purpose_check;
ALTER TABLE spine.triage_command_binding_private ADD CHECK(purpose IN ('triage-command-binding/v1','holds-command-binding/v1'));
ALTER TABLE spine.triage_command_events_private ADD COLUMN effect_kind text CHECK(effect_kind IN ('staging','task'));
--0133's second table CHECK equates committed with staging_id. Locate only that
-- exact two-column CHECK; no unrelated CHECK or immutable trigger is removed.
DO $$ DECLARE c record; n integer:=0; BEGIN
 FOR c IN SELECT conname,pg_get_constraintdef(oid) AS definition FROM pg_constraint
 WHERE conrelid='spine.triage_command_events_private'::regclass AND contype='c' LOOP
  IF c.definition LIKE '%committed%' AND c.definition LIKE '%staging_id%' THEN
   EXECUTE format('ALTER TABLE spine.triage_command_events_private DROP CONSTRAINT %I',c.conname);n:=n+1;
  END IF;
 END LOOP;
 IF n<>1 THEN RAISE EXCEPTION 'expected exact committed staging constraint';END IF;
END $$;
ALTER TABLE spine.triage_command_events_private ADD CONSTRAINT hc_typed_final CHECK(coalesce((
 (event_kind='committed' AND ((staging_id IS NOT NULL AND (effect_kind IS NULL OR effect_kind='staging')) OR (staging_id IS NULL AND effect_kind='task'))) OR
 (event_kind<>'committed' AND staging_id IS NULL AND effect_kind IS NULL)),false));
ALTER TABLE spine.triage_command_access_private ADD COLUMN family text NOT NULL DEFAULT 'triage' CHECK(family IN ('triage','holds'));
CREATE TABLE spine.holds_command_policy_private(
 tenant_id uuid PRIMARY KEY REFERENCES spine.tenants(tenant_id),
 policy_ref text NOT NULL CHECK(policy_ref='HC-2026-10-21-v1-LOCAL-PROVISIONAL'),
 record_sha256 text NOT NULL CHECK(record_sha256='25a6a5e365ff4f91f7578b11edfd25958149fada191588b74c5535be3ffc040d')
);
ALTER TABLE spine.holds_command_policy_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_command_policy_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_command_policy_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_command_policy_private FROM PUBLIC, spine_console_reader, spine_console_owner;
CREATE TABLE spine.holds_command_task_effects_private(
 tenant_id uuid NOT NULL,command_id uuid NOT NULL,card_id uuid NOT NULL,task_id uuid NOT NULL,resolved_at timestamptz NOT NULL,
 PRIMARY KEY(tenant_id,command_id),
 FOREIGN KEY(tenant_id,command_id) REFERENCES spine.triage_commands_private(tenant_id,command_id) ON DELETE CASCADE,
 FOREIGN KEY(tenant_id,card_id) REFERENCES spine.cards(tenant_id,card_id)
 -- No task FK: lawful task deletion cannot be blocked by a longer private map;
 -- missing/replaced task evidence yields indeterminate after restore, never commit.
);
CREATE TRIGGER hc_task_effect_immutable BEFORE UPDATE ON spine.holds_command_task_effects_private FOR EACH ROW EXECUTE FUNCTION spine.tc_no_update();
ALTER TABLE spine.holds_command_task_effects_private ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.holds_command_task_effects_private FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.holds_command_task_effects_private USING(tenant_id=spine.current_tenant()) WITH CHECK(tenant_id=spine.current_tenant());
REVOKE ALL ON spine.holds_command_task_effects_private FROM PUBLIC, spine_console_reader, spine_console_owner;
CREATE FUNCTION spine.hc_typed_consistent() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE t uuid:=coalesce(NEW.tenant_id,OLD.tenant_id);bad boolean;
BEGIN
 SELECT EXISTS(SELECT 1 FROM spine.triage_command_binding_private b JOIN spine.triage_commands_private c USING(tenant_id,command_id)
 WHERE c.tenant_id=t AND b.purpose<>CASE c.family WHEN 'holds' THEN 'holds-command-binding/v1' ELSE 'triage-command-binding/v1' END) INTO bad;
 IF bad THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='command binding family inconsistent';END IF;
 SELECT EXISTS(SELECT 1 FROM spine.triage_command_events_private e JOIN spine.triage_commands_private c USING(tenant_id,command_id)
 WHERE c.tenant_id=t AND e.event_kind='committed' AND
 ((e.effect_kind='task' AND (c.family<>'holds' OR c.operation<>'stale-resolve' OR NOT EXISTS(
 SELECT 1 FROM spine.holds_command_task_effects_private x WHERE x.tenant_id=c.tenant_id AND x.command_id=c.command_id AND x.card_id=c.card_id)))
 OR (c.family='holds' AND c.operation='stale-resolve' AND e.effect_kind IS DISTINCT FROM 'task'))) INTO bad;
 IF bad THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='command effect family inconsistent';END IF;
 SELECT EXISTS(SELECT 1 FROM spine.holds_command_task_effects_private x
 JOIN spine.triage_commands_private c USING(tenant_id,command_id)
 WHERE x.tenant_id=t AND (c.family<>'holds' OR c.operation<>'stale-resolve' OR x.card_id<>c.card_id
 OR NOT EXISTS(SELECT 1 FROM spine.triage_command_events_private e WHERE e.tenant_id=x.tenant_id AND e.command_id=x.command_id AND e.event_kind='committed' AND e.effect_kind='task'))) INTO bad;
 IF bad THEN RAISE EXCEPTION USING ERRCODE='23514',MESSAGE='orphan command task effect';END IF;
 RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER hc_binding_family AFTER INSERT OR DELETE ON spine.triage_command_binding_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.hc_typed_consistent();
CREATE CONSTRAINT TRIGGER hc_event_family AFTER INSERT OR DELETE ON spine.triage_command_events_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.hc_typed_consistent();
CREATE CONSTRAINT TRIGGER hc_task_effect_family AFTER INSERT OR DELETE ON spine.holds_command_task_effects_private DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.hc_typed_consistent();
-- No key/control INSERT, default runtime installation or source adoption.
-- The ordinary apply harness reconciles this existing row to the file hash.
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0138', '(computed by the apply harness at apply time)');
COMMIT;
