-- 0144 — A PROVIDER'S ACCEPT IS `dispatched`; NO ACCEPT EARNS THE CEILING
-- (#512, SMS-1; founder ruling 161 of 2026-09-30).
--
-- **THE RULING, VERBATIM:** *"A provider's accept becomes "dispatched"; only
-- the carrier's delivery report earns "gateway-accepted" and counts as
-- reached."* §5.6a's evidence table (ARCHITECTURE.md:843) grounds SMS
-- `gateway-accepted` in the carrier's DLR `delivered`, and the send path
-- wrote it at the provider's accept: the last-inch sweep counted that as
-- reach, and the ratified 30-minute SMS window timed nothing. The writer
-- moves in `notify/send.py` (`_ACCEPT_STATE`); this migration makes the
-- schema agree, for every writer.
--
-- **THE GUARD'S EDGE LIST, TWO CHANGES:**
--   (1) `sending → gateway_accepted` is REMOVED. After #512 no lawful writer
--       uses it: `_ACCEPT_STATE` is `dispatched` on both channels, and the
--       only writers of the ceiling are the far side's answers
--       (`record_dlr`, `dispatched → gateway_accepted`). A reverted or second
--       writer that still grants the ceiling at an accept is refused here,
--       and its row ends swept ambiguous, resent once and a named human's
--       `outcome_unknown` task: a duplicate and a human, never a false reach
--       (the design attack's m1; witnessed in `test_sms_accept_is_dispatched`).
--   (2) The reconcile's SMS edge moves from `outcome_ambiguous →
--       gateway_accepted` to `outcome_ambiguous → dispatched`. The provider's
--       message list proves the provider holds the send, which is exactly
--       what an accept proves. Without this edge the reconcile's
--       `_ACCEPT_STATE['sms']` would be refused, counted `refused_other` on
--       every beat, and an ordinary person whose only row it was would never
--       be tasked (measured by the design attack, f2).
--
-- **WHAT THIS DOES NOT DO.** No column, no backfill, no new state, no
-- trigger beside this one. `gateway_accepted → carrier_delivered` stays:
-- an SMS row a carrier's report moved before #512 may hold that rung, and
-- the edge list is not where history is rewritten. Rows that already sit at
-- `gateway_accepted` on a provider's word alone are not moved (0089's rule:
-- no invented evidence); none persist, since every database here is built
-- from migration zero.
--
-- **THE BODY IS 0130's, AND THE DIFF IS MEASURED, NOT DESCRIBED.** A unified
-- diff of 0130's function text and this one is TEN ADDED LINES and THREE
-- REMOVED: the `sending` edge line re-spelled without its
-- `('sending','gateway_accepted')` pair, with four lines of comment above
-- it; the reconcile list's comment line re-spelled as four; and its SMS edge
-- re-spelled `gateway_accepted` → `dispatched`. Every other byte, including
-- the mutable array, every other edge and all seven refusal sentences, is
-- 0130's. 0130's second trigger (the resend's, once per row while the
-- notice may still be served) is untouched.

BEGIN;

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    mutable text[] := ARRAY['state', 'detail', 'receipt_ref',
                            'attempt_count', 'updated_at',
                            'first_fetched_at', 'fetch_count',
                            'deferred_until', 'accepted_at'];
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
    -- 0089's ONE addition: the accept moment is the anchor Q-28's
    -- prefetch window measures from, and an anchor that can be re-dated
    -- is the defect that migration cured. Email reaches an accept-class
    -- rung TWICE (`dispatched`, then `gateway_accepted` when the MX
    -- answers) — the second one dies here.
    IF OLD.accepted_at IS NOT NULL
       AND NEW.accepted_at IS DISTINCT FROM OLD.accepted_at THEN
        RAISE EXCEPTION 'delivery %: the accept moment was % — it is the '
            'anchor a suppression window measures from and it fills once, '
            'because a later provider event is not a second accept',
            OLD.delivery_id, OLD.accepted_at;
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
        -- 0144 (#512, founder ruling 161): `sending → gateway_accepted`
        -- is GONE. No accept earns the ceiling on either channel: a
        -- provider's accept is `dispatched`, and only the far side's own
        -- answer (the carrier's DLR, the recipient's MX) moves it on.
        ('sending','failed'),
        ('sending','outcome_ambiguous'),
        ('gateway_accepted','carrier_delivered'),
        ('gateway_accepted','failed'),
        ('gateway_accepted','confirmed_read'),
        ('carrier_delivered','confirmed_read'),
        ('dispatched','gateway_accepted'), ('dispatched','failed'),
        ('dispatched','confirmed_read'), ('dispatched','outcome_ambiguous'),
        -- 0130 (AC-10; §5.6/B-14): the resend; its own trigger below
        -- admits it once per row, while the notice may still be served.
        ('outcome_ambiguous','queued')
    ) OR (OLD.state, NEW.state, NEW.channel) IN (
        -- 0130: the reconcile, onto the row's own channel's accept rung,
        -- which since 0144 (#512) is `dispatched` on SMS as on email: the
        -- provider's message list is the provider's word, never the
        -- carrier's.
        ('outcome_ambiguous','dispatched','sms'),
        ('outcome_ambiguous','dispatched','email')
    ) OR OLD.state = NEW.state THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'delivery % may not move % → %: the honest-state '
        'machine has no such edge — a record that walked it would be '
        'dressing one fact as another', OLD.delivery_id, OLD.state,
        NEW.state;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0144', '(computed by the apply harness at apply time)');

COMMIT;
