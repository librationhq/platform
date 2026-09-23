-- Additional disposable grants/faults; reuse the admitted capture fixture first.
BEGIN;
GRANT SELECT,INSERT,UPDATE ON spine.understanding_pass_heads TO spine_app;
GRANT SELECT,INSERT,UPDATE(pass_id) ON spine.understanding_passes TO spine_app;
GRANT SELECT,INSERT ON spine.understanding_pass_conclusions TO spine_app;
GRANT SELECT,UPDATE(release_id) ON spine.releases TO spine_app;
GRANT SELECT ON spine.understanding_pass_conclusions TO capture_fixture_source;
GRANT UPDATE(release_id) ON spine.releases TO capture_fixture_source;
GRANT EXECUTE ON FUNCTION spine.understanding_uuid_text(jsonb),spine.understanding_metadata_shape(jsonb),
    spine.guard_understanding_pass(),spine.require_understanding_head(),spine.guard_understanding_run(),
    spine.guard_understanding_source() TO spine_app,capture_fixture_source;
CREATE ROLE pass_fixture_eraser LOGIN PASSWORD 'fictional-pass-eraser'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
GRANT USAGE ON SCHEMA spine TO pass_fixture_eraser;
GRANT EXECUTE ON FUNCTION spine.current_tenant() TO pass_fixture_eraser;
GRANT SELECT,DELETE ON spine.event_staging TO pass_fixture_eraser;
-- Ordinary application privileges plus raw erasure only for the same-TX race.
-- spine_app itself receives no new DELETE privilege or privileged membership.
CREATE ROLE pass_fixture_race LOGIN PASSWORD 'fictional-pass-race'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS INHERIT;
GRANT spine_app TO pass_fixture_race;
GRANT DELETE ON spine.event_staging TO pass_fixture_race;
-- Two actual SQL failures, restricted to a synthetic owner/application name.
CREATE FUNCTION spine.pass_fixture_fail() RETURNS trigger
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,spine AS $$
BEGIN
    IF current_user='spine_app' AND EXISTS(SELECT 1 FROM spine.tenants
       WHERE tenant_id=NEW.tenant_id AND synthetic AND slug LIKE 'capture-%') THEN
        IF TG_ARGV[0]='insert' AND current_setting('application_name')='pass-fixture-insert-fault' THEN
            RAISE EXCEPTION 'Fictional pass conclusion insert refusal' USING ERRCODE='PX971';
        ELSIF TG_ARGV[0]='commit' AND current_setting('application_name')='pass-fixture-commit-fault' THEN
            RAISE EXCEPTION 'Fictional pass conclusion commit refusal' USING ERRCODE='PX972';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER zz_pass_fixture_insert BEFORE INSERT ON spine.understanding_pass_conclusions
    FOR EACH ROW EXECUTE FUNCTION spine.pass_fixture_fail('insert');
CREATE CONSTRAINT TRIGGER zz_pass_fixture_commit AFTER INSERT ON spine.understanding_pass_conclusions
    DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.pass_fixture_fail('commit');
COMMIT;
