-- 0072 — the D1 door's F8: "the whole tuple" meant TWO COLUMNS, and the
-- ceiling fell in two statements.
--
-- 0071 claimed 0051/0054/0055's whole-tuple discipline and compared
-- `endpoint` and `receipt_ref` — 2 of 12. The door probed the gap: on a
-- real worker-written SMS row, `UPDATE … SET channel='in_app'` then
-- `UPDATE … SET state='confirmed_read'` both PASSED, so an SMS delivery
-- read as *"a human confirmed they read it"* with the phone number still
-- sitting in `endpoint`. The direct one-step move was refused; the
-- two-step was not — and §5.6a's honesty ceiling is exactly what the
-- slice stakes its name on. `recipient_ref` was rewritable too: the
-- per-person record of WHO the machine messaged, reassignable in place.
--
-- SO THE LIST IS INVERTED. Instead of naming what may not change (and
-- forgetting ten), this names what MAY — every other column is immutable
-- by construction, and a column added later is immutable until someone
-- deliberately widens this list:
--   * `state`      — through the edge list, and only there;
--   * `detail`     — the recorded reason, appended by the mover;
--   * `receipt_ref`— fills ONCE (NULL → value) and never moves;
--   * `attempt_count`, `updated_at` — the mover's own bookkeeping.
-- Everything else — `delivery_id`, `tenant_id`, `notice_id`,
-- `recipient_ref`, `channel`, `endpoint`, `created_at` — is history.
--
-- P3 (same commit): `member_contacts` gated INSERT too — a contact could
-- be born already-superseded-in-the-future (the shape 0071 closed on
-- UPDATE) or with a future `as_of` (0050 refuses that for memberships).

BEGIN;

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.delivery_id   IS DISTINCT FROM OLD.delivery_id
       OR NEW.tenant_id  IS DISTINCT FROM OLD.tenant_id
       OR NEW.notice_id  IS DISTINCT FROM OLD.notice_id
       OR NEW.recipient_ref IS DISTINCT FROM OLD.recipient_ref
       OR NEW.channel    IS DISTINCT FROM OLD.channel
       OR NEW.endpoint   IS DISTINCT FROM OLD.endpoint
       OR NEW.created_at IS DISTINCT FROM OLD.created_at THEN
        RAISE EXCEPTION 'delivery %: who was messaged, on what channel, at '
            'what address, under which notice — all history, not fields. '
            'Only state (through the edge list), detail, the once-filled '
            'receipt, and the mover''s bookkeeping may change',
            OLD.delivery_id;
    END IF;
    IF OLD.receipt_ref IS NOT NULL
       AND NEW.receipt_ref IS DISTINCT FROM OLD.receipt_ref THEN
        RAISE EXCEPTION 'delivery %: the provider receipt is what a '
            'carrier answer is matched against — it fills once and never '
            'moves', OLD.delivery_id;
    END IF;
    IF (OLD.state, NEW.state) IN (
        ('queued','sending'),
        ('sending','gateway_accepted'), ('sending','failed'),
        ('sending','outcome_ambiguous'),
        ('gateway_accepted','carrier_delivered'),
        ('gateway_accepted','failed'),
        ('gateway_accepted','confirmed_read'),
        ('carrier_delivered','confirmed_read'),
        ('dispatched','gateway_accepted'), ('dispatched','failed'),
        ('dispatched','confirmed_read'), ('dispatched','outcome_ambiguous')
    ) OR OLD.state = NEW.state THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'delivery % may not move % → %: the honest-state '
        'machine has no such edge — a record that walked it would be '
        'dressing one fact as another', OLD.delivery_id, OLD.state,
        NEW.state;
END $$;

CREATE FUNCTION spine.a_contact_is_born_present() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.superseded_at IS NOT NULL AND NEW.superseded_at > now() THEN
        RAISE EXCEPTION 'a contact cannot be born superseded in the '
            'FUTURE: it would hide a live belief now and claim it closed '
            'later';
    END IF;
    IF NEW.as_of > now() THEN
        RAISE EXCEPTION 'a mirrored contact cannot be as-of the FUTURE: a '
            'belief the source has not yet formed is not a belief';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER member_contacts_born_present
    BEFORE INSERT ON spine.member_contacts
    FOR EACH ROW EXECUTE FUNCTION spine.a_contact_is_born_present();
ALTER TABLE spine.member_contacts
    ENABLE ALWAYS TRIGGER member_contacts_born_present;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0072', '(computed by the apply harness at apply time)');

COMMIT;
