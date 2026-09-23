-- Candidate only: I1, I5 and I6 from statespec/explore.py. No new terminal act.
-- Deferred checks read the landed tuple, never an earlier trigger NEW image.
BEGIN;

CREATE FUNCTION spine.check_card_hold_invariants(p_tenant uuid, p_card uuid)
RETURNS void LANGUAGE plpgsql VOLATILE SECURITY INVOKER AS $$
DECLARE c record; unserved bigint; live bigint;
BEGIN
    IF current_setting('transaction_isolation') <> 'read committed' THEN
        RAISE EXCEPTION 'Card hold validation requires READ COMMITTED'
            USING ERRCODE = '0A000';
    END IF;
    -- Migration/maintenance bypass roles see all rows. The app must have the
    -- matching context; absence is never evidence of a clean child set.
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = current_user
                   AND (rolsuper OR rolbypassrls))
       AND spine.current_tenant() IS DISTINCT FROM p_tenant THEN
        RAISE EXCEPTION 'Card hold validation has no matching tenant visibility'
            USING ERRCODE = '42501';
    END IF;
    PERFORM 1 FROM spine.cards WHERE tenant_id=p_tenant AND card_id=p_card
        FOR NO KEY UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Card hold validation requires its readable parent'
            USING ERRCODE = '23503';
    END IF;
    -- A separate VOLATILE-function statement AFTER any lock wait: READ
    -- COMMITTED sees the winner's committed children and this TX's writes.
    SELECT base, protect, stale_pending INTO STRICT c FROM spine.cards
        WHERE tenant_id=p_tenant AND card_id=p_card;
    SELECT count(*) INTO unserved FROM spine.audiences
        WHERE tenant_id=p_tenant AND card_id=p_card
          AND status NOT IN ('served','discharged');
    SELECT count(*) INTO live FROM spine.notices
        WHERE tenant_id=p_tenant AND card_id=p_card
          AND state IN ('approved','dispatching','notice_active');
    IF c.protect='protect_complete' AND unserved<>0 THEN
        RAISE EXCEPTION 'I1: completed protect has unmet obligations'
            USING ERRCODE='23514', CONSTRAINT='card_hold_i1',
            DETAIL=format('tenant=%s card=%s unmet=%s',p_tenant,p_card,unserved);
    END IF;
    IF c.base IN ('resolved','closed_unverified','closed_not_campus','merged')
       AND (unserved<>0 OR live<>0 OR c.stale_pending) THEN
        RAISE EXCEPTION 'I5: a terminal card retains a hold'
            USING ERRCODE='23514', CONSTRAINT='card_hold_i5',
            DETAIL=format('tenant=%s card=%s unmet=%s live=%s stale=%s',
                          p_tenant,p_card,unserved,live,c.stale_pending);
    END IF;
    IF c.base='active' AND c.protect='protect_complete' AND live<>0 THEN
        RAISE EXCEPTION 'I6: active completed protect has an in-flight notice'
            USING ERRCODE='23514', CONSTRAINT='card_hold_i6',
            DETAIL=format('tenant=%s card=%s live=%s',p_tenant,p_card,live);
    END IF;
END $$;

CREATE FUNCTION spine.check_changed_card_holds() RETURNS trigger
LANGUAGE plpgsql VOLATILE SECURITY INVOKER AS $$
DECLARE old_tenant uuid; old_card uuid; new_tenant uuid; new_card uuid; r record;
BEGIN
    IF TG_OP <> 'INSERT' THEN old_tenant=OLD.tenant_id; old_card=OLD.card_id; END IF;
    IF TG_OP <> 'DELETE' THEN new_tenant=NEW.tenant_id; new_card=NEW.card_id; END IF;
    FOR r IN SELECT DISTINCT tenant_id,card_id
        FROM (VALUES(old_tenant,old_card),(new_tenant,new_card)) AS ids(tenant_id,card_id)
        WHERE card_id IS NOT NULL ORDER BY tenant_id,card_id
    LOOP
        PERFORM spine.check_card_hold_invariants(r.tenant_id,r.card_id);
    END LOOP;
    RETURN NULL;
END $$;

-- PREFLIGHT BEGIN
-- Exclude concurrent writes through preflight AND trigger installation.
-- No backfill, state repair, inferred historical exemption or auto-discharge.
LOCK TABLE spine.cards, spine.audiences, spine.notices IN SHARE ROW EXCLUSIVE MODE;
DO $$ DECLARE r record; BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname=current_user
                   AND (rolsuper OR rolbypassrls)) THEN
        RAISE EXCEPTION 'Hold preflight requires complete migration-role visibility'
            USING ERRCODE='42501';
    END IF;
    FOR r IN SELECT tenant_id,card_id FROM spine.cards ORDER BY tenant_id,card_id LOOP
        PERFORM spine.check_card_hold_invariants(r.tenant_id,r.card_id);
    END LOOP;
END $$;
-- PREFLIGHT END

CREATE CONSTRAINT TRIGGER hold_invariants_cards
AFTER INSERT OR UPDATE OR DELETE ON spine.cards DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.check_changed_card_holds();
CREATE CONSTRAINT TRIGGER hold_invariants_audiences
AFTER INSERT OR UPDATE OR DELETE ON spine.audiences DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.check_changed_card_holds();
CREATE CONSTRAINT TRIGGER hold_invariants_notices
AFTER INSERT OR UPDATE OR DELETE ON spine.notices DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.check_changed_card_holds();
ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER hold_invariants_cards;
ALTER TABLE spine.audiences ENABLE ALWAYS TRIGGER hold_invariants_audiences;
ALTER TABLE spine.notices ENABLE ALWAYS TRIGGER hold_invariants_notices;

INSERT INTO spine.schema_migrations(version,file_sha256)
VALUES ('0127','(computed by the apply harness at apply time)');
COMMIT;
