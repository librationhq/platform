-- 0089 — THE ACCEPT MOMENT: an anchor that does not move.
--
-- **THE DEFECT IS THIS REPO'S OWN DOCKET, IN ITS OWN WORDS.** Q-28 (ruled
-- 2026-08-07) gives the notice page a prefetch-suppression window of TEN
-- SECONDS: a link fetch inside it is a handset's preview, not a person,
-- and must not fill the record. The window was implemented against the
-- only timestamp the row then had — `state = 'gateway_accepted' AND
-- updated_at > now() - N` — and `api/app.py`'s own docstring records what
-- that costs: *"it reads a state that moves, so a fast DLR closes the
-- window early, and the ruled cure is to anchor on a moment that does not
-- move (the accept timestamp, recordable AT the move)"*. This migration
-- is that column.
--
-- TWO MEASURED DEFECTS, ONE ANCHOR:
--   (a) THE WINDOW ENDED ON THE PROVIDER'S CLOCK. A carrier DLR two
--       seconds after the accept moves the row to `carrier_delivered`,
--       the one-state predicate goes false, and the founder's ten seconds
--       are over whenever the carrier happened to answer.
--   (b) EMAIL WAS NEVER IN THE WINDOW AT ALL, AND THEN WAS IN IT TWICE.
--       0088 landed §5.6a's email rung: an ESP accept is `dispatched`, a
--       word the one-state predicate does not name — so EVERY fetch on an
--       email token counted, on the one channel where Gmail's image proxy,
--       Outlook SafeLinks and corporate scanners fetch links with no human
--       anywhere near them. Then the MX answers, the webhook writes
--       `dispatched → gateway_accepted`, `updated_at` moves to the
--       WEBHOOK's arrival, and the window RE-OPENS hours late: a real tap
--       inside it is silently dropped. Overcount, then undercount, from
--       the same moving anchor.
--
-- **THE RULING IS UNTOUCHED.** N is still ten seconds and still the
-- ratified `page_fetch_suppression` policy row, byte for byte. Nothing
-- here widens what is suppressed or narrows it; only the moment it is
-- measured from stops moving. The filter that reads this column drops its
-- state predicate entirely (`api/app.py`), which is what covers email at
-- `dispatched` AND after the MX answers, without naming a channel: an
-- anchor that never moves needs no state to tell it when it is valid.
--
-- **FILLS ONCE, AND THAT IS THE WHOLE POINT — 0071's receipt law, one
-- column over.** `accepted_at` is stamped by the FIRST accept-class move
-- (sms `gateway_accepted`, email `dispatched` — `notify/send.py`'s
-- `_ACCEPT_STATE`, §5.6a's own table) and never again. Email's second
-- accept-class move, `dispatched → gateway_accepted`, is exactly the
-- re-stamp that would re-create defect (b), so the guard below refuses it
-- at the schema and `_move`'s COALESCE never attempts it. A cure that let
-- the anchor be re-dated would be the defect it just fixed, wearing the
-- new column's name (0044's lesson, by name).
--
-- **WHAT THIS DOES NOT DO:** it does not backfill. Rows that reached an
-- accept rung before this migration carry `accepted_at IS NULL` — and a
-- NULL anchor COUNTS the fetch (the filter's `IS NULL OR ...` leg), which
-- is the same fail-toward-the-plain-fact direction the missing-policy-row
-- case already takes: suppression is the added feature, so its absence
-- must not become a silent drop. Inventing an accept moment for a row that
-- never recorded one would be fabricating the very evidence this column
-- exists to be honest about.
--
-- THE BODY IS 0088's, AND THE CLAIM IS MECHANICALLY DERIVED RATHER THAN
-- ASSERTED (0077's header claimed byte-for-byte and was wrong; 0088 fixed
-- the method, not just the instance). This body was produced by adding one
-- element to the mutable array and one guard block to 0088's function
-- text, and the diff was then MEASURED rather than described: a unified
-- diff of the two function bodies is THIRTEEN ADDED LINES — one the
-- mutable array re-spelled one element longer, five of comment, seven of
-- guard — and ONE REMOVED, that same array line's prior spelling. Every
-- other byte, including all fourteen edges and all five prior refusal
-- sentences, is 0088's, and a reviewer can check it the same way.

BEGIN;

ALTER TABLE spine.delivery_projections
    ADD COLUMN accepted_at timestamptz;

COMMENT ON COLUMN spine.delivery_projections.accepted_at IS
    'The moment this row reached its own channel''s ACCEPT rung (sms: '
    'gateway_accepted; email: dispatched, per §5.6a). Fills once, never '
    'moves — it is the anchor Q-28''s prefetch window measures from, and '
    'an anchor that moves is the defect 0089 cured. NULL means no accept '
    'was ever recorded (including every row that predates 0089), and a '
    'NULL anchor counts the fetch.';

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
VALUES ('0089', '(computed by the apply harness at apply time)');

COMMIT;
