-- 0077 — D6: the ONE edge a notice's ending needs.
--
-- Q-30 (the D3 third door's escalation, ruled into the build order by the
-- founder 2026-08-07): nothing in the system could END a notice — the
-- four ratified endings had schema states (0003), chain literals (0002),
-- statespec actions, and page renderings, and no act. D6 builds the acts
-- in `notify/lifecycle.py`. This migration is the single piece of them
-- that is schema-shaped:
--
-- **`queued → endpoint_suppressed` joins the delivery edge list.** When a
-- named human resolves a notice whose routine rows are still HELD for
-- morning, those rows must end WITH the notice — withdrawn-not-sent,
-- never driven, never stranded. The edge list had no lawful move out of
-- `queued` except `sending`, so an ended notice's held rows would have
-- sat `queued` forever behind a state `verify_hold_epoch` refuses to
-- drive: exactly the "indefinite visible hold" canon forbids, created by
-- the act that was supposed to prevent it.
--
-- **WHY `endpoint_suppressed` AND NOT A NEW STATE.** The states are
-- ratified vocabulary (0006/0070) and inventing one is not mine to do.
-- Within the ratified set, `endpoint_suppressed` is ALREADY the record's
-- "withheld, never sent, with its reason in `detail`" terminal — D1 uses
-- it for a member's own revocation (`declaration_revoked`), which is a
-- person-level withholding, not an endpoint defect. The ending follows
-- that precedent: `detail` carries "notice resolved: never sent — <the
-- human's reason>", so the row says exactly what happened and who ended
-- it is in the sealed `notice.resolved` event beside it. The door is
-- licensed to judge this as dressing; the alternative it would have to
-- prefer is unratified vocabulary.
--
-- The guard body is otherwise 0075's, byte-for-byte: the jsonb inversion,
-- the receipt/fetch/deferral laws, every other edge. One edge is added;
-- nothing else moves.

BEGIN;

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    mutable text[] := ARRAY['state', 'detail', 'receipt_ref',
                            'attempt_count', 'updated_at',
                            'first_fetched_at', 'fetch_count',
                            'deferred_until'];
BEGIN
    IF (to_jsonb(NEW) - mutable) IS DISTINCT FROM (to_jsonb(OLD) - mutable)
    THEN
        RAISE EXCEPTION 'delivery %: who was messaged, on what channel, at '
            'what address, under which notice, and the capability token '
            'that addresses their page — all history, not fields. Only '
            'state (through the edge list), detail, the once-filled '
            'receipt, the fetch record, the deferral clock, and the '
            'mover''s bookkeeping may change', OLD.delivery_id;
    END IF;
    IF OLD.receipt_ref IS NOT NULL
       AND NEW.receipt_ref IS DISTINCT FROM OLD.receipt_ref THEN
        RAISE EXCEPTION 'delivery %: the provider receipt is what a '
            'carrier answer is matched against — it fills once and never '
            'moves', OLD.delivery_id;
    END IF;
    IF OLD.first_fetched_at IS NOT NULL
       AND NEW.first_fetched_at IS DISTINCT FROM OLD.first_fetched_at THEN
        RAISE EXCEPTION 'delivery %: the first fetch already happened at % '
            '— a later tap is counted, never re-dated', OLD.delivery_id,
            OLD.first_fetched_at;
    END IF;
    IF NEW.fetch_count < OLD.fetch_count THEN
        RAISE EXCEPTION 'delivery %: fetches are counted forward only',
            OLD.delivery_id;
    END IF;
    IF OLD.deferred_until IS NOT NULL AND NEW.deferred_until IS NOT NULL
       AND NEW.deferred_until > OLD.deferred_until THEN
        RAISE EXCEPTION 'delivery %: a deferral may be lifted or brought '
            'forward, never pushed back — a hold that can always be '
            'extended is a drop with a clock on it', OLD.delivery_id;
    END IF;
    IF (OLD.state, NEW.state) IN (
        ('queued','sending'),
        -- D6's ONE addition: a held row ends WITH its notice — withdrawn
        -- before sending, its reason in detail, the human's act sealed
        -- beside it as notice.resolved/expired.
        ('queued','endpoint_suppressed'),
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0077', '(computed by the apply harness at apply time)');

COMMIT;
