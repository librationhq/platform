-- 0012_burst_deferral.sql — the content throttle made REAL (G-13 leg 1,
-- its first door).
--
-- 0011 landed the key store and the count, and `submit_report` queued a
-- burst's third-and-beyond identical report instead of admitting it.
-- The door measured what that actually shed:
--
--     N identical arrivals |  3    8   19   21   40  120
--     landed, throttle ON  |  2    7   18   20   20   20
--     landed, throttle OFF |  3    8   19   20   20   20
--
-- **One report. Ever. And zero at or above the cap.** Not luck —
-- structure: `submit_report` opportunistically drains up to
-- `_DRAIN_BATCH` (3) queued rows at the top of the NEXT arrival
-- whenever there is headroom, while the burst term queues at most ONE
-- row per arrival. A mechanism that adds ≤1 row to a queue drained ≥3
-- rows per arrival cannot shed load; and at the cap
-- `landed + queued >= cap` already damps everything, so the burst term
-- is dead code exactly where a flood lives. The collapsed report was
-- re-landed synchronously by the very next arrival.
--
-- THE FIX IS A CLOCK, NOT A REFUSAL. A collapsed row is not claimable
-- for ONE BURST WINDOW FROM THE MOMENT IT WAS COLLAPSED — stated
-- precisely, because the first version of this header said "until its
-- own burst has expired" and that is not what the column holds. The
-- key's `expires_at` is pushed out by every later hit; `not_before` is
-- a SNAPSHOT taken at insert. Under a burst that outlives one window,
-- a deferred row therefore becomes claimable while the burst is still
-- running. That is a bounded, honest approximation — never a drop —
-- and calling it the burst's own deadline was the over-claim. The
-- report is still visibly queued, still drains in the law's order, and
-- is never dropped; it simply stops re-entering the fast path for that
-- window. That is what "collapsed" can honestly mean before §5.2's card
-- merge exists to make many reports into one desk item with a
-- corroboration count.
--
-- AND NEVER FOR A PROTECTED LANE. A `tripwire_lexicon` body is carved
-- out of the burst count entirely, and an `lep_low_confidence` body is
-- carved out of the DEFERRAL — because deferral pushes a row behind
-- every claimable one, which is precisely the starvation W5-P2 built
-- that lane against. Measured before the carve-out: an LEP row queued
-- FIRST lost to five later `normal` rows.
--
-- NULL means "claimable now", which is every row that was queued by the
-- CAP rather than by the throttle — the rate limit's own overflow must
-- never be deferred, only the burst's.
--
-- THE CEILING, named: the predicate is a FILTER on the claim, not a
-- leading index column, so a queue thick with deferred rows is scanned
-- past. It is bounded by the burst window (60s), after which those rows
-- become claimable — but if that window is ever ratified much longer,
-- this wants `(tenant_id, source_channel, not_before)` and a rethink.

BEGIN;

ALTER TABLE spine.intake_overflow ADD COLUMN not_before timestamptz;

COMMENT ON COLUMN spine.intake_overflow.not_before IS
    'Set only by the content-keyed burst throttle: the moment this '
    'row was collapsed, plus one burst window — NOT the burst''s live '
    'deadline, which later hits push out. NULL = claimable now '
    '(everything the rate '
    'limit queued). Never a drop — only a deferral.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0012', '(computed by the apply harness at apply time)');

COMMIT;
