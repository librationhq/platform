-- 0071 — the D1 re-door's P2/P3 parity cures at the schema.
--
-- P2 (the transition guard compared ONE COLUMN): 0070's trigger fired
-- `BEFORE UPDATE OF state`, so the row's other truth-bearing columns were
-- rewritable in place — `endpoint` (the address we ACTUALLY messaged, the
-- very thing 0069 guards on the contact side) and `receipt_ref` (what
-- `record_dlr` matches a carrier's answer against). 0051/0054/0055 compare
-- the WHOLE TUPLE; this now does too:
--   * `endpoint` is immutable after insert — what we messaged is history;
--   * `receipt_ref` may fill ONCE (NULL → value) and never change again —
--     a forged or swapped receipt would let a DLR land on another row.
--
-- P3 (contacts parity vs the cited precedents): a SUPERSEDED contact could
-- be resurrected (0051 refuses exactly this — "already superseded and is
-- closed"), the PK was rewritable, and a FUTURE-DATED `superseded_at` hid a
-- live contact immediately (the shape 0055 refuses for revocations).

BEGIN;

DROP TRIGGER delivery_moves_are_lawful ON spine.delivery_projections;

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.endpoint IS DISTINCT FROM OLD.endpoint THEN
        RAISE EXCEPTION 'delivery %: the endpoint is the address this '
            'machine ACTUALLY messaged — it is history, not a field',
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

-- the WHOLE row now, not just its state column.
CREATE TRIGGER delivery_moves_are_lawful
    BEFORE UPDATE ON spine.delivery_projections
    FOR EACH ROW EXECUTE FUNCTION spine.delivery_moves_are_lawful();
ALTER TABLE spine.delivery_projections
    ENABLE ALWAYS TRIGGER delivery_moves_are_lawful;

CREATE OR REPLACE FUNCTION spine.a_contact_changes_by_supersession()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.contact_id IS DISTINCT FROM OLD.contact_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.member_ref IS DISTINCT FROM OLD.member_ref
       OR NEW.channel IS DISTINCT FROM OLD.channel
       OR NEW.endpoint IS DISTINCT FROM OLD.endpoint
       OR NEW.opted_out IS DISTINCT FROM OLD.opted_out
       OR NEW.source IS DISTINCT FROM OLD.source
       OR NEW.as_of IS DISTINCT FROM OLD.as_of
       OR NEW.mirrored_at IS DISTINCT FROM OLD.mirrored_at THEN
        RAISE EXCEPTION 'a mirrored contact changes by SUPERSESSION only '
            '(a new row + superseded_at on the old): an in-place rewrite '
            'of endpoint or opted_out is a silently changed belief';
    END IF;
    IF OLD.superseded_at IS NOT NULL THEN
        RAISE EXCEPTION 'contact % is already superseded and is closed: a '
            'resurrected belief is one nobody re-asserted', OLD.contact_id;
    END IF;
    IF NEW.superseded_at IS NOT NULL AND NEW.superseded_at > now() THEN
        RAISE EXCEPTION 'a contact cannot be superseded in the FUTURE: a '
            'post-dated supersession hides a live belief now and claims '
            'it was closed later';
    END IF;
    RETURN NEW;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0071', '(computed by the apply harness at apply time)');

COMMIT;
