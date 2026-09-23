-- 0088 — THE EMAIL LADDER: the one inbound edge `dispatched` never had.
--
-- §5.6a's per-channel evidence table (ARCHITECTURE.md:799) grounds each
-- honest state in the evidence that channel can actually give, and for
-- EMAIL it reads: `dispatched` = ESP accept · `gateway_accepted` =
-- recipient MX SMTP 250 (bounces demote) · confirmed-read = **never
-- claimed**. `dispatched` is 0006's state — and 0006's column DEFAULT,
-- so an INSERT could always be born there — but 0070's EDGE LIST gave it
-- FOUR ways OUT (`gateway_accepted`, `failed`, `confirmed_read`,
-- `outcome_ambiguous`) and NO WAY IN: no lawful MOVE could reach it. So
-- the rung canon assigns to an ESP's "yes" was unreachable by any state
-- machine walk, and the send worker recorded that "yes" at
-- `gateway_accepted` — one rung above canon, claiming the recipient's own
-- mail server had spoken when only the ESP had. The repo's own docket
-- admits it (fix_plan.md, D3 residual (c)); `notify/email.py`'s docstring
-- says it in prose. **A COMMENT IS NOT A GUARD, AND PROSE IS NOT A RUNG.**
--
-- **THIS MIGRATION ADDS EXACTLY ONE EDGE: `sending → dispatched`.** It is
-- the fourteenth, and it invents no vocabulary: `dispatched` has been in
-- 0070's ratified state CHECK since the day the CHECK was widened, and
-- every edge leading OUT of it was ratified in the same statement. What
-- was missing was the door in.
--
-- **THE BODY IS 0077's, AND THAT CLAIM WAS MECHANICALLY DERIVED RATHER
-- THAN ASSERTED** — 0077's own header claimed "byte-for-byte" of 0075 and
-- was WRONG (it silently dropped two comment blocks; the correction is
-- recorded in `ALLOWED_WEAKENINGS['0077']`). This body was produced by
-- reading 0077's function text and substituting one anchor, and the
-- reviewer can check it the same way: a unified diff of the two function
-- bodies is FIVE ADDED LINES — four of comment, one of edge — and ZERO
-- removed. Every other byte, including all thirteen prior edges and all
-- five refusal sentences, is 0077's.
--
-- WHAT THIS MIGRATION DELIBERATELY DOES NOT DO: it does not make
-- `dispatched` reachable for SMS. Nothing writes it there — a Twilio
-- accept IS the gateway rung on that channel, per the same table — and
-- the guard is an edge list, not a channel policy, so the CHANNEL law
-- lives where the channel is known: `notify/send.py`.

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
        -- 0088's ONE addition: the ESP accept's own rung. `dispatched`
        -- had four ways OUT and no way IN, so §5.6a's email row was
        -- unreachable and an ESP's "accepted" was recorded at the rung
        -- only the recipient's MX can grant.
        ('sending','dispatched'),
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
VALUES ('0088', '(computed by the apply harness at apply time)');

COMMIT;
