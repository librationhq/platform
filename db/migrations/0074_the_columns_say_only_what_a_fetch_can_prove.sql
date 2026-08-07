-- 0074 — G-23 D2's door: the open columns are renamed to the only word a
-- fetch can honestly carry, and 0073's header is corrected in the record.
--
-- **0073 SHIPPED THE WORD ITS OWN QUEUE ITEM RULES OUT.** In the same
-- commit, Q-27 says of the missing chain literal: *"my recommendation:
-- `delivery.page_fetched` — because that is literally all we know. Not
-- `opened` (a handset or carrier PREFETCH fetches links with no human
-- present), not `read`"* — and then the columns landed as
-- `first_opened_at` and `open_count`. They sit on a row that also carries
-- `recipient_ref` and `endpoint`, so the schema read: *this named person
-- opened it, N times.* iOS Messages and Google Messages fetch link
-- previews ON RECEIPT, before any human touches the screen; a resident who
-- forwards a notice to a floor group chat mints forty more. Nothing
-- consumes these columns yet, and no row of real person-data has ever
-- existed — which is exactly why the window to name them correctly is now,
-- before the first reader and the first row. They become
-- `first_fetched_at` and `fetch_count`.
--
-- **0073'S HEADER CLAIMED A LIFETIME THE TOKEN DOES NOT HAVE.** It says:
-- "The token expires WITH the notice — the notice's own `expiry` is the
-- single source of truth, so no second clock can disagree with it." That
-- is FALSE and was false when it landed: nothing anywhere gates on the
-- token's age, and the page deliberately renders after expiry (a notice
-- that silently vanishes is a rewrite of what the institution told
-- someone). Migrations are append-only, so the correction is recorded HERE
-- rather than edited into a file whose sha is already sealed:
--
--   THE TRUTH: the token does not expire. The notice's `expiry` is a FACT
--   THE PAGE STATES, never a gate on the page. What DOES stop at expiry is
--   the COUNTING — a notice that is over cannot accrue more evidence about
--   a person, and an unthrottled counter on a shareable URL is otherwise a
--   permanent open surface for driving a named person's number anywhere.
--   Revocation of a leaked token has NO cure today; it is docketed (Q-29),
--   not solved, and that is stated rather than implied.
--
-- 0073:15 says "A comment is a specification." It is, including when the
-- comment is 0073's.

BEGIN;

ALTER TABLE spine.delivery_projections
    RENAME COLUMN first_opened_at TO first_fetched_at;
ALTER TABLE spine.delivery_projections
    RENAME COLUMN open_count TO fetch_count;

CREATE OR REPLACE FUNCTION spine.delivery_moves_are_lawful() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    mutable text[] := ARRAY['state', 'detail', 'receipt_ref',
                            'attempt_count', 'updated_at',
                            'first_fetched_at', 'fetch_count'];
BEGIN
    -- THE INVERSION (0073's, unchanged): the whole row minus the mutable
    -- keys must be identical. A column added next year is frozen the day
    -- it exists.
    IF (to_jsonb(NEW) - mutable) IS DISTINCT FROM (to_jsonb(OLD) - mutable)
    THEN
        RAISE EXCEPTION 'delivery %: who was messaged, on what channel, at '
            'what address, under which notice, and the capability token '
            'that addresses their page — all history, not fields. Only '
            'state (through the edge list), detail, the once-filled '
            'receipt, the fetch record, and the mover''s bookkeeping may '
            'change', OLD.delivery_id;
    END IF;
    IF OLD.receipt_ref IS NOT NULL
       AND NEW.receipt_ref IS DISTINCT FROM OLD.receipt_ref THEN
        RAISE EXCEPTION 'delivery %: the provider receipt is what a '
            'carrier answer is matched against — it fills once and never '
            'moves', OLD.delivery_id;
    END IF;
    -- The FIRST fetch is a fact about a moment; later fetches are counted,
    -- never re-dated. Neither is a claim that a person read anything.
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

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0074', '(computed by the apply harness at apply time)');

COMMIT;
