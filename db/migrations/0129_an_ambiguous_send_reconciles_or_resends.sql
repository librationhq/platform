-- 0129 — AN AMBIGUOUS SEND RECONCILES OR RESENDS (AC-10; §5.6/B-14).
--
-- **THE COLLISION CLASS, NAMED BEFORE THE BODY.** Numbered after main's last
-- (0128) on a branch cut from `a2eed0dfb`; any sibling branch cut from the
-- same tip may also take 0129. The collision is LOUD, never silent:
-- `spine.schema_migrations.version` is the PRIMARY KEY (0001), so two files
-- that both insert '0129' fail the apply at the second, and `db_util` and
-- the apply harness both apply in filename order. The cure at landing is a
-- rename of whichever lands second (and its ALLOWED_WEAKENINGS key), never
-- a merge of two bodies: both would replace this same function.
--
-- **THE DEFECT, IN THIS REPO'S OWN WORDS.** `notify/send.py`'s docstring:
-- "THE RECONCILE WORKER'S MOVE IS CURRENTLY FORBIDDEN BY THE SCHEMA.
-- `delivery.resent_on_ambiguity` is ratified, but `0070`'s transition guard
-- makes `outcome_ambiguous` TERMINAL". Canon (ARCHITECTURE.md §5.6, B-14)
-- rules what leaving it means: "an `outcome_ambiguous` projection waits one
-- reconciliation window (Registry seed: 15 min) for the provider
-- message-list API before the duplicates-over-drops law forces a resend …
-- sealed as `delivery.resent_on_ambiguity`". A terminal ambiguity is the
-- "indefinite visible hold" canon calls "a drop with a dashboard entry".
--
-- **THE THREE EDGES, AND NOTHING ELSE.**
--   * `outcome_ambiguous → gateway_accepted` and `→ dispatched` — the
--     RECONCILE: the provider's message list holds the send, so the row
--     takes the rung its channel's accept earns (§5.6a; `send.py`'s
--     `_ACCEPT_STATE`: sms `gateway_accepted`, email `dispatched`) with the
--     provider's receipt, which fills once (0071's law, untouched).
--   * `outcome_ambiguous → queued` — the RESEND: the window elapsed with no
--     such evidence. The row goes back through the drive, so the resend
--     meets every law a first send meets (the freeze legs on
--     `queued → sending`, the epoch across the hold, consent asked again,
--     the signed words), and `attempt_count` makes it visible.
-- No edge above an accept rung is admitted from ambiguity:
-- `outcome_ambiguous → carrier_delivered`, `→ confirmed_read` and
-- `→ failed` stay refused "no such edge" (a reconcile proves acceptance,
-- never delivery, never a failure).
--
-- **THE BODY IS 0089's, AND THE DIFF IS MEASURED, NOT DESCRIBED.** A
-- unified diff of 0089's function text and this one is ELEVEN ADDED LINES —
-- the last 0089 edge line re-spelled with a trailing comma, seven of
-- comment, three edges — and ONE REMOVED, that same line's prior spelling.
-- Every other byte, including all fourteen prior edges, the mutable array
-- and all seven refusal sentences, is 0089's.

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
        ('sending','gateway_accepted'), ('sending','failed'),
        ('sending','outcome_ambiguous'),
        ('gateway_accepted','carrier_delivered'),
        ('gateway_accepted','failed'),
        ('gateway_accepted','confirmed_read'),
        ('carrier_delivered','confirmed_read'),
        ('dispatched','gateway_accepted'), ('dispatched','failed'),
        ('dispatched','confirmed_read'), ('dispatched','outcome_ambiguous'),
        -- 0129's THREE additions (AC-10; §5.6/B-14): an ambiguous send
        -- leaves ambiguity two ways and only two. The provider's
        -- message list holds it → its channel's own accept rung (sms
        -- `gateway_accepted`, email `dispatched`); the ratified window
        -- elapses with no such evidence → `queued`, the resend the
        -- duplicates-over-drops law forces, sealed beside the move as
        -- `delivery.resent_on_ambiguity`.
        ('outcome_ambiguous','gateway_accepted'),
        ('outcome_ambiguous','dispatched'),
        ('outcome_ambiguous','queued')
    ) OR OLD.state = NEW.state THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'delivery % may not move % → %: the honest-state '
        'machine has no such edge — a record that walked it would be '
        'dressing one fact as another', OLD.delivery_id, OLD.state,
        NEW.state;
END $$;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
