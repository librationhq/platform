-- 0126_stored_terminal_holds.sql — PR-42, the stored tuple holds.
-- This is I1 plus the owed/flight legs of the four terminals, and no flight
-- at resolved_pending_proof. Its existing scalar I3 supplies protect_complete.
-- Full I6, escalation/provenance and overlay expansion are NOT this predicate.
-- 0004 already supplies tenant/card composite FKs: retain those real keys.
--
-- Rollout: quiesce/co-ordinate old writers before this atomic installation.
-- The write-excluding locks precede the all-tenant audit. Invalid history is
-- refused unchanged; this migration never repairs an obligation or notice.
-- No real deployment or privilege change follows from this source migration.
BEGIN;

LOCK TABLE spine.cards, spine.audiences, spine.notices
    IN SHARE ROW EXCLUSIVE MODE;

DO $$
BEGIN
    IF pg_catalog.row_security_active('spine.cards'::regclass)
       OR pg_catalog.row_security_active('spine.audiences'::regclass)
       OR pg_catalog.row_security_active('spine.notices'::regclass) THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            CONSTRAINT = 'card_hold_upgrade_visibility',
            MESSAGE = 'stored hold installation requires authorized complete visibility';
    END IF;
    IF EXISTS (
        SELECT 1 FROM spine.audiences a
        LEFT JOIN spine.cards c USING (tenant_id, card_id)
        WHERE c.card_id IS NULL
    ) OR EXISTS (
        SELECT 1 FROM spine.notices n
        LEFT JOIN spine.cards c USING (tenant_id, card_id)
        LEFT JOIN spine.audiences a USING (tenant_id, card_id, audience_idx)
        WHERE c.card_id IS NULL OR a.card_id IS NULL
    ) THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            CONSTRAINT = 'card_hold_relationship',
            MESSAGE = 'stored hold installation found an incoherent relationship';
    END IF;
    IF EXISTS (
        SELECT 1 FROM spine.cards c WHERE
        ((c.protect = 'protect_complete'
          OR c.base IN ('resolved','closed_unverified','closed_not_campus','merged'))
         AND EXISTS (SELECT 1 FROM spine.audiences a
                     WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id
                       AND a.status = 'unserved'))
        OR (c.base IN ('resolved','closed_unverified','closed_not_campus','merged',
                       'resolved_pending_proof')
            AND EXISTS (SELECT 1 FROM spine.notices n
                        WHERE n.tenant_id = c.tenant_id AND n.card_id = c.card_id
                          AND n.state IN ('approved','dispatching','notice_active')))
    ) THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            CONSTRAINT = 'card_hold_consistency',
            MESSAGE = 'stored card holds are inconsistent';
    END IF;
END $$;

CREATE FUNCTION spine.assert_card_hold_context(affected_tenant uuid) RETURNS void
LANGUAGE plpgsql VOLATILE SECURITY INVOKER SET search_path = pg_catalog, spine AS $$
DECLARE session_tenant uuid;
BEGIN
    BEGIN
        session_tenant := spine.current_tenant();
    EXCEPTION WHEN invalid_text_representation THEN
        RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = 'card_hold_context',
            MESSAGE = 'stored hold validation requires the current tenant context';
    END;
    IF session_tenant IS NULL OR session_tenant IS DISTINCT FROM affected_tenant THEN
        RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = 'card_hold_context',
            MESSAGE = 'stored hold validation requires the current tenant context';
    END IF;
END $$;

CREATE FUNCTION spine.validate_card_holds(affected_tenant uuid, affected_card uuid)
RETURNS void LANGUAGE plpgsql VOLATILE SECURITY INVOKER
SET search_path = pg_catalog, spine AS $$
DECLARE current_base text; current_protect text;
BEGIN
    -- Context is checked BEFORE any RLS-filtered read. With the existing
    -- tenant-isolation policy, a matching context cannot hide this parent.
    PERFORM spine.assert_card_hold_context(affected_tenant);
    SELECT base, protect INTO current_base, current_protect
    FROM spine.cards WHERE tenant_id = affected_tenant AND card_id = affected_card;
    IF NOT FOUND THEN
        -- Existing immediate FKs forbid orphan children. An authorized owner
        -- may have removed children and parent together; no DELETE is granted.
        RETURN;
    END IF;
    IF ((current_protect = 'protect_complete'
         OR current_base IN ('resolved','closed_unverified','closed_not_campus','merged'))
        AND EXISTS (SELECT 1 FROM spine.audiences
                    WHERE tenant_id = affected_tenant AND card_id = affected_card
                      AND status = 'unserved'))
       OR (current_base IN ('resolved','closed_unverified','closed_not_campus','merged',
                           'resolved_pending_proof')
           AND EXISTS (SELECT 1 FROM spine.notices
                       WHERE tenant_id = affected_tenant AND card_id = affected_card
                         AND state IN ('approved','dispatching','notice_active'))) THEN
        RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = 'card_hold_consistency',
            MESSAGE = 'stored card holds are inconsistent';
    END IF;
END $$;

CREATE FUNCTION spine.card_holds_at_constraint() RETURNS trigger
LANGUAGE plpgsql VOLATILE SECURITY INVOKER SET search_path = pg_catalog, spine AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        PERFORM spine.validate_card_holds(OLD.tenant_id, OLD.card_id);
    ELSE
        -- A parent re-key with dependents already fails the immediate composite
        -- FKs. Validate its new identity; do not ban empty-parent maintenance.
        PERFORM spine.validate_card_holds(NEW.tenant_id, NEW.card_id);
    END IF;
    RETURN NULL;
END $$;

CREATE FUNCTION spine.child_card_holds() RETURNS trigger
LANGUAGE plpgsql VOLATILE SECURITY INVOKER SET search_path = pg_catalog, spine AS $$
DECLARE
    old_tenant uuid; old_card uuid; old_idx integer; old_hold boolean := false;
    new_tenant uuid; new_card uuid; new_idx integer; new_hold boolean := false;
    affected record;
BEGIN
    IF TG_OP <> 'INSERT' THEN
        old_tenant := OLD.tenant_id; old_card := OLD.card_id; old_idx := OLD.audience_idx;
        IF TG_TABLE_NAME = 'audiences' THEN
            old_hold := OLD.status = 'unserved';
        ELSE
            old_hold := OLD.state IN ('approved','dispatching','notice_active');
        END IF;
    END IF;
    IF TG_OP <> 'DELETE' THEN
        new_tenant := NEW.tenant_id; new_card := NEW.card_id; new_idx := NEW.audience_idx;
        IF TG_TABLE_NAME = 'audiences' THEN
            new_hold := NEW.status = 'unserved';
        ELSE
            new_hold := NEW.state IN ('approved','dispatching','notice_active');
        END IF;
    END IF;
    -- Membership and identity, not every live-to-live or payload update.
    IF (TG_OP = 'INSERT' AND new_hold)
       OR (TG_OP = 'DELETE' AND old_hold)
       OR (TG_OP = 'UPDATE' AND (
            old_hold IS DISTINCT FROM new_hold
            OR (old_tenant,old_card,old_idx) IS DISTINCT FROM (new_tenant,new_card,new_idx))) THEN
        FOR affected IN
            SELECT DISTINCT t, c FROM (VALUES (old_tenant,old_card),(new_tenant,new_card)) keys(t,c)
            WHERE t IS NOT NULL AND c IS NOT NULL ORDER BY t,c
        LOOP
            IF TG_WHEN = 'BEFORE' THEN
                PERFORM spine.assert_card_hold_context(affected.t);
                -- A real non-key tuple write, even when protect is unchanged.
                -- It serializes RC and invalidates an older RR writer snapshot.
                -- No counter or business-axis change; no equality WHEN filter.
                UPDATE spine.cards SET protect = protect
                WHERE tenant_id = affected.t AND card_id = affected.c;
                IF NOT FOUND THEN
                    RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = 'card_hold_context',
                        MESSAGE = 'stored hold mutation requires a readable parent';
                END IF;
            ELSE
                -- Essential even though the touch also queued a parent check:
                -- in IMMEDIATE mode its nested statement precedes this child's
                -- actual write. This AFTER event sees the completed child row.
                PERFORM spine.validate_card_holds(affected.t, affected.c);
            END IF;
        END LOOP;
    END IF;
    IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER zz_card_hold_serialize BEFORE INSERT OR UPDATE OR DELETE
ON spine.audiences FOR EACH ROW EXECUTE FUNCTION spine.child_card_holds();
CREATE TRIGGER zz_card_hold_serialize BEFORE INSERT OR UPDATE OR DELETE
ON spine.notices FOR EACH ROW EXECUTE FUNCTION spine.child_card_holds();

CREATE CONSTRAINT TRIGGER card_hold_consistency AFTER INSERT OR UPDATE OR DELETE
ON spine.cards DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.card_holds_at_constraint();
CREATE CONSTRAINT TRIGGER card_hold_consistency AFTER INSERT OR UPDATE OR DELETE
ON spine.audiences DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.child_card_holds();
CREATE CONSTRAINT TRIGGER card_hold_consistency AFTER INSERT OR UPDATE OR DELETE
ON spine.notices DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION spine.child_card_holds();

ALTER TABLE spine.cards ENABLE ALWAYS TRIGGER card_hold_consistency;
ALTER TABLE spine.audiences ENABLE ALWAYS TRIGGER card_hold_consistency;
ALTER TABLE spine.notices ENABLE ALWAYS TRIGGER card_hold_consistency;
ALTER TABLE spine.audiences ENABLE ALWAYS TRIGGER zz_card_hold_serialize;
ALTER TABLE spine.notices ENABLE ALWAYS TRIGGER zz_card_hold_serialize;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0126', '(computed by the apply harness at apply time)');
COMMIT;
