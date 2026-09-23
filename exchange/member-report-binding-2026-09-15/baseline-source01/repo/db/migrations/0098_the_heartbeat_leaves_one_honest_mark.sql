-- 0098 — THE HEARTBEAT LEAVES ONE HONEST MARK.
--
-- **THE AUTHORITY IS THE FOUNDER'S RULING C3-4 (THE THIRD COUNCIL,
-- 2026-08-13), §11-A38 answered by its own third column:** *"A38 HONEST
-- MIDDLE (last-beat timestamp on the posture read — a fact, never a pretended
-- NOC)."* A38's flag offered him exactly this shape and no other — *"the
-- honest middle (a rail row that says 'last beat 4 minutes ago' with no
-- colour and no verdict) is available and also undrawn"* — and it priced
-- itself at *"one line of schema and one chip"*. This is that line.
--
-- ── WHAT WAS WRONG, MEASURED ─────────────────────────────────────────────
-- `packages/spine/worker.py` said it in its own "what this worker does not
-- do" list: *"Liveness is a log line and nothing more. No table records that
-- this process ran, and no console surface says whether it is alive."* So a
-- campus whose worker died looked EXACTLY like a campus with nothing to do —
-- and with the worker dead, dispatch, the expiry sweep, the last-inch sweep
-- and the fold all stop silently together.
--
-- ── WHY A COLUMN ON `spine.tenants` AND NOT A TABLE ──────────────────────
-- The fact is one timestamp per campus, and `spine.tenants` is the one row
-- that is GUARANTEED to exist for the campus a beat just ran for — the beat
-- never has to decide whether to INSERT or UPDATE, and there is no second
-- row class that can drift from the campus it describes. It also carries
-- operational per-campus facts already: `activated_at` (0001) and `timezone`
-- (0075, the campus clock).
--
-- The alternatives were measured and each cost more for nothing:
--   * A NEW TABLE would add an FK into `spine.tenants` and its four internal
--     RI triggers — moving `test_tenant_coherence.py`'s governed-edge and RI
--     censuses (32 and 322 at this tip) to record a fact with no rows of its
--     own to hold.
--   * `spine.send_policy` is PLATFORM-scoped (`policy_key` is its whole key,
--     no `tenant_id`) and 0068's allowlist types every key it admits — it
--     cannot express a per-campus fact at all.
--   * `spine.tenant_send_freeze` is keyed per campus but its row EXISTS ONLY
--     IF A HUMAN THREW THE SWITCH — the fence reads a missing row as OPEN —
--     so a beat writing there would mint freeze rows as a side effect of a
--     heartbeat, and the gravest switch's table is not a scratchpad.
--   * `spine.chain_state` is the proof spine's own head. Nothing that is not
--     the chain writes to it.
--
-- ── WHAT THIS COLUMN MAY AND MAY NOT BE READ AS ──────────────────────────
-- **IT IS A FACT, NEVER A VERDICT.** It records that a beat COMPLETED, by
-- the database's own clock. It does not say the worker is healthy, that the
-- organs were configured, or that anything moved — the beat's per-organ
-- return already reports `unconfigured` rather than a zero, and this column
-- says nothing about it. §8.4 asks for *"honest visibility, never a pretended
-- NOC"*, and the pretended one is precisely a green chip with a column like
-- this behind it: the surface renders an AGE and no colour, and `NULL` reads
-- as "no heartbeat recorded" — which at T0, with no worker deployed
-- anywhere, is the ordinary and correct answer rather than an alarm.
--
-- **NULLABLE, and there is no DEFAULT.** A seeded `now()` would make every
-- freshly-migrated campus claim a beat that never ran, which is the one
-- claim this column exists to stop anybody making.
--
-- ── WHAT IS TOUCHED, SAID RATHER THAN GLOSSED ────────────────────────────
-- `spine.tenants` carries 0075's `tenant_timezone_is_real` trigger, BEFORE
-- INSERT OR UPDATE, `ENABLE ALWAYS`. A beat's UPDATE therefore fires it, and
-- it re-validates the campus's zone (a `PERFORM now() AT TIME ZONE …`, or an
-- immediate return when the zone is NULL). That is a per-beat function call
-- and no behaviour change: the beat writes no `timezone`, so `NEW.timezone`
-- is whatever the row already held and already passed. The table keeps its
-- RLS, its FORCE and its one `tenant_isolation` policy (0001); this file adds
-- and drops nothing else.

BEGIN;

ALTER TABLE spine.tenants ADD COLUMN last_beat_at timestamptz;

COMMENT ON COLUMN spine.tenants.last_beat_at IS
    'WHEN THIS CAMPUS''S WORKER LAST FINISHED A BEAT (0098, founder ruling '
    'C3-4 / §11-A38, 2026-08-13) — the last thing `packages/spine/worker.py'
    '::beat` does, by the DATABASE''s clock, so no caller can hand it one. '
    'It is A FACT AND NEVER A VERDICT: it does not say the worker is '
    'healthy, that any seam was configured, or that anything moved. NULL '
    'means NO BEAT HAS EVER BEEN RECORDED for this campus and the surface '
    'must say exactly that — at T0 no worker is deployed anywhere, so NULL '
    'is the ordinary answer and never an alarm. No DEFAULT, deliberately: a '
    'seeded now() would make every migrated campus claim a beat that never '
    'ran. The console renders it as an ELAPSED AGE with no colour and no '
    'verdict (§8.4: honest visibility, never a pretended NOC).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0098', '(computed by the apply harness at apply time)');

COMMIT;
