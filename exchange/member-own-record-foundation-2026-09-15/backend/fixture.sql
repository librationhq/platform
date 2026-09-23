-- Disposable test database only. No product migration or live configuration.
-- The runner applies this after the existing receipt and member schemas.
BEGIN;
CREATE FUNCTION spine.member_record_test_insert_failure() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN
    IF NEW.literal='access.member_view'
       AND current_setting('member_record_test.fail_phase',true)='insert' THEN
        RAISE EXCEPTION 'Fictional access audit insert failure';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER member_record_test_insert_failure BEFORE INSERT ON spine.event_staging
FOR EACH ROW EXECUTE FUNCTION spine.member_record_test_insert_failure();

CREATE FUNCTION spine.member_record_test_commit_failure() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN
    IF NEW.literal='access.member_view'
       AND current_setting('member_record_test.fail_phase',true)='commit' THEN
        RAISE EXCEPTION 'Fictional access audit commit failure';
    END IF;
    RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER member_record_test_commit_failure AFTER INSERT ON spine.event_staging
DEFERRABLE INITIALLY DEFERRED FOR EACH ROW
EXECUTE FUNCTION spine.member_record_test_commit_failure();
COMMIT;
