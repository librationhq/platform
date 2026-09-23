-- Isolated fictional DB only, after the selected real schemas. Not a service
-- launcher. All existing RLS, immutable, content and source guards stay enabled.
BEGIN;
ALTER ROLE spine_app LOGIN PASSWORD 'fictional-confession';
GRANT SELECT,UPDATE(tenant_id) ON spine.case_security_fences TO spine_app;
GRANT EXECUTE ON FUNCTION spine.case_source_fence_mode(uuid),
    spine.enter_case_source_write(uuid),spine.enter_case_security_admission(uuid)
    TO spine_app;
INSERT INTO spine.case_security_fences(tenant_id)
VALUES('00000000-0000-4000-8000-000000000001');

-- Additive fault instruments. These are deliberately not product rules.
CREATE FUNCTION spine.confession_fixture_phase_fault() RETURNS trigger
LANGUAGE plpgsql SET search_path=pg_catalog,spine AS $$
DECLARE selected text:=current_setting('confession_fixture.fault',true);
BEGIN
    IF TG_TABLE_NAME='impact_snapshots' THEN
        IF NEW.harm_correction AND selected='seal' THEN
            RAISE EXCEPTION 'Fictional confession seal fault';
        END IF;
    ELSIF TG_TABLE_NAME='notices' THEN
        IF NEW.harm_correction AND selected='compose' THEN
            RAISE EXCEPTION 'Fictional confession compose fault';
        END IF;
    ELSIF TG_TABLE_NAME='outbox' AND NEW.side_effect_type='notice.dispatch' THEN
        IF selected='arm' THEN
            RAISE EXCEPTION 'Fictional confession arm fault';
        END IF;
        IF COALESCE(current_setting('confession_fixture.wait_key',true),'')<>'' THEN
            PERFORM pg_advisory_xact_lock(hashtextextended(
                'confession-fixture-wait:'||current_setting('confession_fixture.wait_key'),0));
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER confession_fixture_seal_fault BEFORE INSERT ON spine.impact_snapshots
FOR EACH ROW EXECUTE FUNCTION spine.confession_fixture_phase_fault();
CREATE TRIGGER confession_fixture_compose_fault BEFORE INSERT ON spine.notices
FOR EACH ROW EXECUTE FUNCTION spine.confession_fixture_phase_fault();
CREATE TRIGGER confession_fixture_arm_fault BEFORE INSERT ON spine.outbox
FOR EACH ROW EXECUTE FUNCTION spine.confession_fixture_phase_fault();

-- At successful arm COMMIT, remove the privilege a post-arm approval lookup
-- would need. This distinguishes result capture from an assertion about source
-- shape. The test restores the grant in cleanup. No product role policy changes.
CREATE FUNCTION spine.confession_fixture_after_arm() RETURNS trigger
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF NEW.tenant_id='00000000-0000-4000-8000-000000000001'::uuid
       AND NEW.side_effect_type='notice.dispatch'
       AND EXISTS(SELECT 1 FROM spine.notices n
                  WHERE n.tenant_id=NEW.tenant_id AND n.harm_correction
                    AND n.notice_id::text=NEW.payload_ref->>'notice_id'
                    AND n.correction_event_id::text=
                        current_setting('confession_fixture.revoke_correction',true)) THEN
        EXECUTE 'REVOKE SELECT ON spine.approvals FROM spine_app';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER confession_fixture_after_arm AFTER INSERT ON spine.outbox
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
EXECUTE FUNCTION spine.confession_fixture_after_arm();
REVOKE ALL ON FUNCTION spine.confession_fixture_phase_fault(),
    spine.confession_fixture_after_arm() FROM PUBLIC,spine_app;
COMMIT;
