-- 0130 — AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE (AC-10; §5.6/B-14).
--
-- **THE COLLISION CLASS, NAMED BEFORE THE BODY.** Numbered after main's last
-- (0128) on a branch cut from `a2eed0dfb`; any sibling branch cut from the
-- same tip may also take 0129. The collision is LOUD, never silent:
-- `spine.schema_migrations.version` is the PRIMARY KEY (0001), so two files
-- that both insert '0129' fail the apply at the second, and `db_util` and
-- the apply harness both apply in filename order. The cure at landing is a
-- rename of whichever lands second, carried with everything that names this
-- number (its ALLOWED_WEAKENINGS key and KNOWN_WIDENINGS row, the matrix's
-- LAW path, the model's comment, journey 3's prose and its stranger digest,
-- the architecture map), never a merge of two bodies.
-- CORRECTION 2026-10-12 (round 3; door 5075's round-2 A1): the list above
-- is short. Journey 4 names 0129 too, in its dated correction, and it is
-- bound in `tools/stranger_sources.json`, so a renumber forces TWO ruling-123
-- re-bindings (journeys 3 and 4), each with its refusal recorded first and
-- two doors. The number also appears in `db/apply_harness.py`, `send.py`,
-- `restore_reach.py`, `test_migrations.py` (beside the ALWAYS anchor, which
-- a second migration in the same landing re-measures), the matrix, the
-- model, `test_send_worker.py`, `test_ac10_crash_replay.py`, `lexicon.ts`,
-- `design/console/DESIGN.md`, `exchange/PROVISIONAL_SETTINGS.md` and the
-- register's entry 32 (numbered 33 at landing, the hand's assignment of
-- 2026-10-13: HARDENER-1 is entry 32 on main); and the 0129 the hardener
-- branch carries (`0129_the_hardener_names_its_catalogs.sql`) is the
-- known sibling.
-- RE-KEYED 2026-10-13 (round 6): the collision named above happened. Main
-- took 0129 for HARDENER-1 (`0129_the_hardener_names_its_catalogs.sql`,
-- `659efeedd`, #327), so this file is 0130, and every site the two
-- paragraphs above list moved with it: the file name, this file's first
-- line, the self-record, the comments in the guard's body and on the
-- reason column, the ALLOWED_WEAKENINGS key and KNOWN_WIDENINGS row, the
-- matrix's LAW path, the map, and the prose that named the number. The
-- two paragraphs above keep 0129 where they describe the number as it
-- then stood; the 0129 main carries is the hardener's.
--
-- **THE DEFECT, IN THIS REPO'S OWN WORDS.** `notify/send.py`'s docstring:
-- "THE RECONCILE WORKER'S MOVE IS CURRENTLY FORBIDDEN BY THE SCHEMA.
-- `delivery.resent_on_ambiguity` is ratified, but `0070`'s transition guard
-- makes `outcome_ambiguous` TERMINAL". Canon (ARCHITECTURE.md §5.6, B-14)
-- rules what leaving it means: "an `outcome_ambiguous` projection waits one
-- reconciliation window (Registry seed: 15 min) for the provider
-- message-list API before the duplicates-over-drops law forces a resend …
-- sealed as `delivery.resent_on_ambiguity`; bounded retries then an operator
-- task". A terminal ambiguity is the "indefinite visible hold" canon calls
-- "a drop with a dashboard entry".
--
-- **THE EDGES, AND NOTHING ELSE** (in `delivery_moves_are_lawful`, whose text
-- the delivery-receipt matrix pins):
--   * the RECONCILE, channel-checked: `outcome_ambiguous → gateway_accepted`
--     for sms only and `→ dispatched` for email only — each row's OWN
--     accept rung (§5.6a; `send.py`'s `_ACCEPT_STATE`), carrying the
--     provider's receipt, which fills once (0071, untouched);
--   * the RESEND: `outcome_ambiguous → queued`, back through the drive, so
--     the resend meets every law a first send meets.
-- No edge above an accept rung is admitted from ambiguity:
-- `→ carrier_delivered`, `→ confirmed_read`, `→ failed`, `→ sending` and
-- `→ endpoint_suppressed` stay "no such edge".
--
-- **THE RESEND'S OWN TRIGGER, `delivery_resend_is_once_and_live`** (round 2,
-- door 5075's A1, the hand's decision that the wall stays in the schema):
-- before `outcome_ambiguous → queued` is admitted, for every writer —
--   (a) the row's notice must be one a send may still serve (`dispatching`
--       or `notice_active`), read FOR SHARE so an ending waits or is seen;
--   (b) no `delivery.resent_on_ambiguity` may already name the row, read in
--       BOTH homes of the chain: `spine.event_staging` (a seal staged and
--       not yet folded — the only home of a resend made since the last fold)
--       and `spine.events` (the folded chain — the home that survives,
--       because the owner can delete a staged row and nobody can delete an
--       event). Each read is narrowed by tenant, the notice's card and the
--       literal before the jsonb `delivery_id` is compared;
--   (c) and THE TRIGGER STAGES THAT SEAL ITSELF, in the same statement.
--       Why the schema writes it and the code no longer does: a seal the
--       writer stages AFTER its move is invisible to that move's own BEFORE
--       trigger, and a writer may stage none — so (b) alone would admit two
--       resends of one row in one transaction by a writer that writes no
--       seal (door 5075's probe). Staged here, the first resend's seal is
--       what the second meets. Its `_actor` names the trigger
--       (`system_job` / `spine.an_ambiguous_send_is_resent_once`), because
--       the schema knows a resend happened and does not know who made it.
--   (d) EACH REFUSAL CARRIES A NAME (round 5; door 5075's round-4 A1): (a)
--       is raised under `delivery_resend_is_live` and (b) under
--       `delivery_resend_is_once`, both ERRCODE 23514 — 0127's convention,
--       which `resend_seal_immutable` below follows — and each sentence is
--       unchanged. The reconcile (`notify/send.py`) knows them by these
--       names. It knew them by two phrases, and a foreign trigger whose
--       sentence merely contained one was counted as theirs. The lines that
--       closed those two RAISEs are the only lines this round removes from
--       this file: each `;` moved below its new USING clause.
--
-- **AND THE EXHAUSTED ROW GETS A HUMAN** (round 2, item 4; ruling 131 of
-- 2026-09-30, "A human reaches them, under a true word"): the last-inch
-- task's reason CHECK is re-stated with a fourth word, `outcome_unknown`
-- (0094's three arms byte for byte), which `notify/restore_reach.py` writes
-- for a person whose row is still `outcome_ambiguous` after its one resend.
-- The word is the hand's proposal; the sentence an operator reads for it is
-- DRAFT, not seated (SR-5; ruling 147) and the console renders the word raw
-- until he seats one.
--
-- **WHAT THE SCHEMA HOLDS AND WHAT THE CODE HOLDS — said at the level of
-- the guarantees (door 5075's A1).**
--   * HELD BY THE SCHEMA, for the owner and `spine_app` alike: at most one
--     resend per row, ever; a resend only while its notice may still be
--     served; every resend carries its `delivery.resent_on_ambiguity`; a
--     reconcile only onto the row's own channel's accept rung, never above.
--   * HELD BY THE CODE ALONE (`notify/send.py::reconcile_ambiguous`): the
--     15-minute window (it reads `updated_at`, which any writer may move);
--     that a reconcile has PROVIDER EVIDENCE (the schema cannot see a
--     provider); and the order lookup-then-window. The code's own bound
--     (`RESENDS_ON_AMBIGUITY`) and its compare-and-swap on the attempt and
--     the clock it read stand in front of the schema's, which is the wall
--     behind them.
--   * CEILINGS, NAMED: `attempt_count` stays writable by any writer (0089's
--     mutable array), so it can be reset — the schema's once-bound does not
--     read it, and the seal's `attempt` is `OLD.attempt_count + 1`, so a
--     reset makes the seal's number wrong, never the bound. The owner can
--     DELETE an unfolded staged seal (0116 grants `spine_app` no DELETE),
--     which re-opens a resend until the next fold. A superuser can disable
--     any of this (the apply harness's own honest scope).
--   * CORRECTION 2026-10-12 (round 4; door 5075's round-3 A2), to "A
--     superuser can disable any of this" just above and to the remaining
--     ceilings below: read "the table owner or a superuser". Any table owner
--     may `ALTER TABLE … DISABLE TRIGGER`, and the TRUNCATE guard reads the
--     table under the invoker's FORCE RLS (0002), so door 5075 measured a
--     non-superuser table owner whose tenant setting named another tenant
--     TRUNCATE the staging table while a resend seal was staged — ADMITTED
--     (refused by name with the seal's own tenant set). In this tree the
--     owner IS the superuser: measured, `spine.event_staging`'s owner is
--     `postgres`, `rolsuper` true, so that path is not reachable here.
--   * CORRECTION 2026-10-12 (round 3; door 5075's round-2 B1, door 5074's
--     A7), to "HELD BY THE SCHEMA, for the owner and `spine_app` alike" and
--     to the ceiling above: as first written, both overstated. `spine_app`
--     holds UPDATE on `spine.event_staging` (0116) and the owner also
--     DELETE, and nothing guarded this literal there (0127's
--     `eh_staging_guard` covers only its own), so a writer could rewrite
--     the staged seal's `literal` or `delivery_id` — or the owner delete it,
--     folded or not — between two resends, and the second was admitted
--     unsealed. Since round 3 the trigger `resend_seal_immutable` (below)
--     keeps a staged `delivery.resent_on_ambiguity`: DELETE, TRUNCATE while
--     one is staged, and every UPDATE are refused BY NAME, except the
--     fold's one write, `folded` false → true, which is the ONLY write a
--     staged resend seal admits. A folded seal is also in `spine.events`,
--     which is insert-only (0002). The ceiling that remains: a writer may
--     INSERT a forged seal, which can only BLOCK a lawful resend (the
--     person then gets an `outcome_unknown` task), never admit a second.
--   * CORRECTION 2026-10-12 (round 4; door 5075's round-3 A1), to "A
--     folded seal is also in `spine.events`" just above: true when the
--     fold made the flip, false when a writer did. The fold selects only
--     `folded = false` rows (`store/fold.py`'s `fold_staging`), and door
--     5075 measured, on a fresh tip database, `spine_app` flipping `folded`
--     to true on the staged seal BEFORE the fold: the fold then sealed the
--     other rows and NOT the seal, which stayed staged and never reached
--     `spine.events` — while the once-bound still held (the second resend
--     was still REFUSED: the trigger reads the staged row too). So the
--     once-bound does not depend on the sentence; the chain's copy of the
--     seal does. The general gap — the staging area is writable by the app
--     role until the fold, which is older than this unit, and 0127 admits
--     the same flip on its own literals — is docketed as STAGING-1, outside
--     AC-10.
--   * NAMED (round 3; door 5074's round-2 A4): the seal this schema writes
--     carries no `window_minutes`; round 1's code-written seal did. The
--     window a row was resent on lives in the paired `delivery.state_changed`
--     seal's `detail` sentence, which the code stages in the same
--     transaction ("no provider evidence within the 15-minute
--     reconciliation window").
--
-- **THE BODY OF `delivery_moves_are_lawful` IS 0089's, AND THE DIFF IS
-- MEASURED, NOT DESCRIBED.** A unified diff of 0089's function text and this
-- one is EIGHT ADDED LINES (the last 0089 edge line re-spelled with a
-- trailing comma, three of comment, the resend edge, the line that opens
-- the channel-checked list, and its two edges) and ONE REMOVED (that same
-- line's prior spelling). Every other byte, including all fourteen prior
-- edges, the mutable array and all seven refusal sentences, is 0089's.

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
        -- 0130 (AC-10; §5.6/B-14): the resend; its own trigger below
        -- admits it once per row, while the notice may still be served.
        ('outcome_ambiguous','queued')
    ) OR (OLD.state, NEW.state, NEW.channel) IN (
        -- 0130: the reconcile, onto the row's own channel's accept rung.
        ('outcome_ambiguous','gateway_accepted','sms'),
        ('outcome_ambiguous','dispatched','email')
    ) OR OLD.state = NEW.state THEN
        RETURN NEW;
    END IF;
    RAISE EXCEPTION 'delivery % may not move % → %: the honest-state '
        'machine has no such edge — a record that walked it would be '
        'dressing one fact as another', OLD.delivery_id, OLD.state,
        NEW.state;
END $$;

-- ── THE RESEND'S OWN TRIGGER: once per row, while the notice is live ────
CREATE FUNCTION spine.an_ambiguous_send_is_resent_once() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    notice spine.notices;
BEGIN
    -- the share lock first: an ending (which takes the notice FOR UPDATE)
    -- either committed before this read or waits for this transaction.
    PERFORM 1 FROM spine.notices n
     WHERE n.tenant_id = NEW.tenant_id AND n.notice_id = NEW.notice_id
       FOR SHARE;
    notice := (SELECT x FROM spine.notices x
                WHERE x.tenant_id = NEW.tenant_id
                  AND x.notice_id = NEW.notice_id);
    IF notice.state IS NULL
       OR notice.state NOT IN ('dispatching', 'notice_active') THEN
        RAISE EXCEPTION 'delivery %: its notice is % — an ambiguous send is '
            'resent only while its notice may still be served', NEW.delivery_id,
            coalesce(notice.state, 'not visible to this writer')
            USING ERRCODE = '23514', CONSTRAINT = 'delivery_resend_is_live';
    END IF;
    IF EXISTS (SELECT 1 FROM spine.event_staging s
                WHERE s.tenant_id = NEW.tenant_id AND s.card_id = notice.card_id
                  AND s.literal = 'delivery.resent_on_ambiguity'
                  AND s.payload->>'delivery_id' = NEW.delivery_id::text)
       OR EXISTS (SELECT 1 FROM spine.events e
                   WHERE e.tenant_id = NEW.tenant_id AND e.card_id = notice.card_id
                     AND e.literal = 'delivery.resent_on_ambiguity'
                     AND e.payload->>'delivery_id' = NEW.delivery_id::text) THEN
        RAISE EXCEPTION 'delivery %: it was already resent on ambiguity once — '
            'the bound is one resend, and the first one''s seal is on the '
            'record', NEW.delivery_id
            USING ERRCODE = '23514', CONSTRAINT = 'delivery_resend_is_once';
    END IF;
    INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload)
    VALUES (NEW.tenant_id, notice.card_id, 'delivery.resent_on_ambiguity',
            jsonb_build_object(
                'delivery_id', NEW.delivery_id::text,
                'notice_id', NEW.notice_id::text,
                'channel', NEW.channel,
                'attempt', OLD.attempt_count + 1,
                '_actor', jsonb_build_object(
                    'type', 'system_job',
                    'ref', 'spine.an_ambiguous_send_is_resent_once')));
    RETURN NEW;
END $$;

CREATE TRIGGER delivery_resend_is_once_and_live
    BEFORE UPDATE OF state ON spine.delivery_projections
    FOR EACH ROW
    WHEN (OLD.state = 'outcome_ambiguous' AND NEW.state = 'queued')
    EXECUTE FUNCTION spine.an_ambiguous_send_is_resent_once();
ALTER TABLE spine.delivery_projections
    ENABLE ALWAYS TRIGGER delivery_resend_is_once_and_live;

-- ── THE RESEND'S SEAL IS KEPT (round 3; door 5075's round-2 B1) ──────────
-- The once-bound above reads the chain, so the chain's staged seal must not
-- be movable: `spine_app` holds UPDATE on every spine table (0116) and the
-- owner also DELETE, and 0127's `eh_staging_guard` guards only its own
-- literals. This is 0127's shape for this literal: no DELETE, no TRUNCATE
-- while such a seal is staged, and no UPDATE except `folded` false → true
-- (the fold's one write), each refused BY NAME, `resend_seal_immutable`
-- (0127's convention: ERRCODE 23514 with the name as the constraint). No
-- WHEN clause, deliberately: an UPDATE that relabels another staged row AS a
-- resend seal is the same tamper from the other side, and a DELETE trigger's
-- WHEN may not read NEW, so the function asks both sides itself.
CREATE FUNCTION spine.a_resend_seal_is_kept() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'TRUNCATE' THEN
        IF EXISTS (SELECT 1 FROM spine.event_staging
                    WHERE literal = 'delivery.resent_on_ambiguity') THEN
            RAISE EXCEPTION USING ERRCODE = '23514',
                CONSTRAINT = 'resend_seal_immutable',
                MESSAGE = 'resend_seal_immutable: a delivery.resent_on_ambiguity '
                    'seal is staged, and the once-bound reads it';
        END IF;
        RETURN NULL;
    END IF;
    IF OLD.literal IS DISTINCT FROM 'delivery.resent_on_ambiguity'
       AND (TG_OP = 'DELETE'
            OR NEW.literal IS DISTINCT FROM 'delivery.resent_on_ambiguity') THEN
        RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
    END IF;
    IF TG_OP = 'DELETE'
       OR (to_jsonb(OLD) - 'folded') IS DISTINCT FROM (to_jsonb(NEW) - 'folded')
       OR (OLD.folded AND NOT NEW.folded) THEN
        RAISE EXCEPTION USING ERRCODE = '23514',
            CONSTRAINT = 'resend_seal_immutable',
            MESSAGE = 'resend_seal_immutable: a delivery.resent_on_ambiguity '
                'seal is what the once-bound reads — it is never deleted, and '
                'only its folded flag may move, false to true';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER resend_seal_immutable
    BEFORE UPDATE OR DELETE ON spine.event_staging
    FOR EACH ROW EXECUTE FUNCTION spine.a_resend_seal_is_kept();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER resend_seal_immutable;
CREATE TRIGGER resend_seal_no_truncate
    BEFORE TRUNCATE ON spine.event_staging
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_resend_seal_is_kept();
ALTER TABLE spine.event_staging
    ENABLE ALWAYS TRIGGER resend_seal_no_truncate;

-- ── THE EXHAUSTED ROW'S HUMAN: the last-inch reason gains its fourth word ─
-- Ruling 131 (2026-09-30, "A human reaches them, under a true word"): a
-- person whose delivery outcome nobody can know is reached by a human, under
-- its own reason word, following 0094's precedent of widening the list
-- rather than stretching a word. `notify/restore_reach.py` opens the task
-- when a row is still `outcome_ambiguous` after its one resend. The word is
-- the hand's proposal (`outcome_unknown`); the sentence an operator reads
-- for it is DRAFT, not seated, and is his to seat (SR-5; ruling 147).
-- Re-stated whole: 0094's three arms byte for byte, and one more.
ALTER TABLE spine.restore_reach_tasks
    DROP CONSTRAINT restore_reach_tasks_reason_check;
ALTER TABLE spine.restore_reach_tasks
    ADD CONSTRAINT restore_reach_tasks_reason_check CHECK (reason IN (
        -- the channel timeout elapsed from ACTUAL DISPATCH with no
        -- projection at gateway-accepted-or-better (ARCH:803-807)
        'unreached_timeout',
        -- the endpoint-invalidation law: the obligation SURVIVES the
        -- suppression and the person is still owed the notice (ARCH:471)
        'endpoint_suppressed',
        -- R6 (2026-08-12): a channel the machine KNOWS is dead — the
        -- wire refused it (flag 2) or it hard-failed after accept
        -- (flag 5). No clock is waited, because no clock can help.
        'channel_failed',
        -- ruling 131 (2026-09-30): the outcome is UNKNOWN and the machine
        -- has stopped trying — still ambiguous after its one resend.
        'outcome_unknown'));

COMMENT ON COLUMN spine.restore_reach_tasks.reason IS
    'WHY this person is last-inch work, in the words a human working it '
    'needs: a ratified clock ran out (unreached_timeout), the endpoint '
    'is gone but the obligation survives (endpoint_suppressed), a channel '
    'is DEAD and no clock will fix it (channel_failed — R6 2026-08-12), or '
    'nobody can know whether it arrived and the machine has stopped trying '
    '(outcome_unknown — ruling 131 of 2026-09-30, 0130). Never free text: '
    'each word is a founder''s question answered.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0130', '(computed by the apply harness at apply time)');

COMMIT;
