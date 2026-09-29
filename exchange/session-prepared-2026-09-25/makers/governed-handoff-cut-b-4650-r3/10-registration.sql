INSERT INTO spine.event_literals(literal,namespace,added_version,note) VALUES
 ('emergency_handoff.artifact_ratified','emergency_handoff','0127-emergency-handoff/v1','PR81/82: named fictional standing authority, no live activation'),
 ('emergency_handoff.artifact_revoked','emergency_handoff','0127-emergency-handoff/v1','PR81/82: named reversal of standing authority'),
 ('redirect.handoff_progress','redirect','0127-emergency-handoff/v1','PR81/82: bounded fictional handoff state and recovery, never human acknowledgment');

-- PR83: card_scope and pages_subject_kind_check are re-witnessed by named
-- opposite-case probes in db/apply_harness.py. emergency_handoff is the one
-- new page subject. Incumbent compound card_scope arms remain byte-identical.
ALTER TABLE spine.events DROP CONSTRAINT card_scope;
ALTER TABLE spine.events ADD CONSTRAINT card_scope CHECK (
    (card_id IS NOT NULL AND split_part(literal, '.', 1) NOT IN ('degrade','restore','anchor'))
    OR (
        card_id IS NULL
        AND payload ? 'scope'
        AND (
            split_part(literal, '.', 1) IN ('degrade','restore','anchor')
            OR literal IN ('access.member_view','access.door_answered',
                           'access.holder_registered',
                           'appeal.opened','appeal.routed','appeal.answered',
                           'page.sent','page.acknowledged',
                           'page.stale_escalated')
        )
    )
    OR (card_id IS NULL AND payload ? 'scope'
        AND literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'))
);
ALTER TABLE spine.events ADD CONSTRAINT eh_artifact_event_shape CHECK (
 spine.eh_artifact_shape(tenant_id,card_id,literal,payload));
ALTER TABLE spine.pages DROP CONSTRAINT pages_subject_kind_check;
ALTER TABLE spine.pages ADD CONSTRAINT pages_subject_kind_check CHECK (
 subject_kind IN ('escalation_task','fold_quarantine','restore_reach_high_need','emergency_handoff'));


ALTER TABLE spine.pages ADD CONSTRAINT eh_pages_tenant_id UNIQUE(tenant_id,page_id);
ALTER TABLE spine.emergency_handoffs ADD CONSTRAINT eh_episode_page_fkey
 FOREIGN KEY(tenant_id,page_id) REFERENCES spine.pages(tenant_id,page_id);
CREATE UNIQUE INDEX eh_progress_once ON spine.event_staging(tenant_id,(payload->>'episode_id'),(payload->>'revision'))
 WHERE literal='redirect.handoff_progress';
CREATE UNIQUE INDEX eh_contact_once ON spine.event_staging(tenant_id,(payload->>'attempt_id'))
 WHERE literal='redirect.contact_attempted' AND payload->>'variant'='governed_staff_fake';
CREATE TRIGGER eh_episode_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_guard();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_episode_guard;
CREATE TRIGGER eh_no_truncate BEFORE TRUNCATE ON spine.emergency_handoffs FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER eh_no_truncate;
CREATE TRIGGER eh_attempt_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_attempt_guard();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER eh_attempt_guard;
CREATE TRIGGER eh_no_truncate BEFORE TRUNCATE ON spine.emergency_handoff_attempts FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER eh_no_truncate;
CREATE TRIGGER eh_outbox_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.emergency_handoff_outbox FOR EACH ROW EXECUTE FUNCTION spine.eh_outbox_guard();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER eh_outbox_guard;
CREATE TRIGGER eh_no_truncate BEFORE TRUNCATE ON spine.emergency_handoff_outbox FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER eh_no_truncate;
CREATE TRIGGER eh_permit_guard BEFORE INSERT ON spine.emergency_handoff_permits FOR EACH ROW EXECUTE FUNCTION spine.eh_permit_guard();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER eh_permit_guard;
CREATE TRIGGER eh_permit_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.emergency_handoff_permits FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER eh_permit_immutable;
CREATE TRIGGER a_eh_attempt_mirrors AFTER INSERT OR UPDATE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_attempt_mirrors();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER a_eh_attempt_mirrors;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoffs
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoffs ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoff_attempts FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoff_attempts
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoff_attempts ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoff_outbox FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoff_outbox
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoff_outbox ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER z_eh_stage_capture AFTER INSERT OR UPDATE ON spine.emergency_handoff_permits FOR EACH ROW EXECUTE FUNCTION spine.eh_stage_capture();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER z_eh_stage_capture;
CREATE CONSTRAINT TRIGGER zz_eh_exact_transition AFTER INSERT OR UPDATE ON spine.emergency_handoff_permits
 DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.eh_validate_capture();
ALTER TABLE spine.emergency_handoff_permits ENABLE ALWAYS TRIGGER zz_eh_exact_transition;
CREATE TRIGGER eh_staging_guard BEFORE INSERT OR UPDATE OR DELETE ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.eh_staging_guard();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_staging_guard;
CREATE TRIGGER eh_staging_no_truncate BEFORE TRUNCATE ON spine.event_staging FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_staging_guard();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_staging_no_truncate;
CREATE TRIGGER eh_existing_fact_mirror AFTER INSERT ON spine.event_staging FOR EACH ROW EXECUTE FUNCTION spine.eh_existing_fact_mirror();
ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_existing_fact_mirror;
CREATE TRIGGER eh_page_guard BEFORE INSERT OR UPDATE ON spine.pages FOR EACH ROW EXECUTE FUNCTION spine.eh_page_guard();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER eh_page_guard;
ALTER TABLE spine.emergency_handoff_artifacts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_artifacts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_artifacts
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_heads ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_heads FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_heads
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_revocations ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_revocations FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_revocations
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoffs ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoffs FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoffs
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_attempts ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_attempts FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_attempts
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_outbox ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_outbox FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_outbox
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

ALTER TABLE spine.emergency_handoff_permits ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.emergency_handoff_permits FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.emergency_handoff_permits
 USING (tenant_id=spine.current_tenant()) WITH CHECK (tenant_id=spine.current_tenant());

CREATE TRIGGER eh_event_shape BEFORE INSERT ON spine.events FOR EACH ROW EXECUTE FUNCTION spine.eh_event_shape_guard();
ALTER TABLE spine.events ENABLE ALWAYS TRIGGER eh_event_shape;
CREATE TRIGGER eh_page_noerase BEFORE DELETE ON spine.pages FOR EACH ROW EXECUTE FUNCTION spine.eh_page_noerase();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER eh_page_noerase;
CREATE TRIGGER eh_page_no_truncate BEFORE TRUNCATE ON spine.pages FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_page_noerase();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER eh_page_no_truncate;
CREATE CONSTRAINT TRIGGER zz_eh_page_complete AFTER INSERT OR UPDATE ON spine.pages DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.eh_page_complete();
ALTER TABLE spine.pages ENABLE ALWAYS TRIGGER zz_eh_page_complete;
CREATE CONSTRAINT TRIGGER zz_eh_artifact_complete AFTER INSERT ON spine.emergency_handoff_artifacts DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_complete();
ALTER TABLE spine.emergency_handoff_artifacts ENABLE ALWAYS TRIGGER zz_eh_artifact_complete;
CREATE CONSTRAINT TRIGGER zz_eh_artifact_complete AFTER INSERT ON spine.emergency_handoff_revocations DEFERRABLE INITIALLY DEFERRED
 FOR EACH ROW EXECUTE FUNCTION spine.eh_artifact_complete();
ALTER TABLE spine.emergency_handoff_revocations ENABLE ALWAYS TRIGGER zz_eh_artifact_complete;
INSERT INTO spine.schema_migrations(version,file_sha256) VALUES ('0127','(computed by the apply harness at apply time)');
COMMIT;
