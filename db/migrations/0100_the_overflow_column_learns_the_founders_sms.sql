-- 0100 — the overflow queue's GENERATED channel learns `member_sms`.
--
-- **THIS IS 0078's OWN RULING, FINISHED — NOT A NEW ONE.** Card 2 (the
-- founder's channel pivot, 2026-08-05) made SMS a REPORTING channel, and
-- 0078 widened `spine.reports`' CHECK by exactly that one word. It did
-- not widen `0010`'s GENERATED expression on
-- `spine.intake_overflow.source_channel`, which enumerates the same
-- vocabulary a second time. Nothing invented here: the word added is the
-- word 0078 added, in the one home 0078 missed.
--
-- **AND THE DIVERGENCE WAS ALREADY DESTROYING LAWFUL REPORTS. MEASURED
-- AT TIP, 2026-08-14, not reasoned:** an `unverified` `member_sms`
-- report submitted past the cap is queued with `source_channel = NULL`
-- while its payload says `member_sms`. That row is invisible to
-- `_CLAIM_SQL` (channel-scoped), so no drain can ever land it — and
-- `intake/worker.py`'s `drain_tick` runs `sweep_unchanneled` FIRST, so
-- the very next tick dead-letters it into `spine.staging_quarantine`
-- under the recorded reason *"queue row names no usable
-- source_channel"*. The reason is a LIE about the row: its payload names
-- a channel the schema ratified two migrations earlier.
--
-- That is verbatim the harm `0010`'s own header memorialises — *"ten
-- real member reports — content, contact, provenance all lawful —
-- quarantined and deleted, under the recorded reason … which was a LIE
-- about a row whose payload said `member_web`"* — reopened on the
-- founder's own SMS-first pivot, on the channel a person in a stairwell
-- uses. The measurement drove the whole chain: `disposition=overflowed`
-- → column NULL → `drain_overflow(member_sms)` returns 0 rows →
-- `drain_tick` → 0 still queued, 0 landed as a report, 1 quarantined.
--
-- **HOW POSTGRES PERMITS IT, MEASURED RATHER THAN ASSUMED.** A generated
-- expression cannot be edited in place before PostgreSQL 17; the repo's
-- image is `pgvector/pgvector:pg18` (server 18.4, read live), where
-- `ALTER COLUMN … SET EXPRESSION AS` exists. It was driven against a
-- real database before this file was written:
--
--   · ACCEPTED on 18.4;
--   · it REWRITES the table, so EXISTING rows are RECOMPUTED — a row
--     queued before this migration with a NULL column and a
--     `member_sms` payload reads `member_sms` afterwards, and there is
--     nothing to backfill because the column is derived and never
--     written;
--   · `intake_overflow_claim_by_channel` (0010's aimed claim index)
--     survives the rewrite.
--
-- So this is one statement and no data migration. `GENERATED ALWAYS`
-- keeps doing what 0010 built it for — the column cannot disagree with
-- the payload because it IS the payload — and the only thing that was
-- wrong was WHICH words it recognised.
--
-- ── WHAT THE RECOMPUTE DOES **NOT** HEAL, AND IT IS ALMOST EVERYTHING ──
--
-- An earlier draft of this header said a stranded row is "HEALED by
-- applying this, not left behind". That is true of the recompute and
-- FALSE of the deployment, and a real deploy reading only the first
-- sentence would under-estimate the recovery it owes. `intake/worker.py`
-- runs `sweep_unchanneled` at line 138 and drains at line 171 — sweep
-- FIRST — on a `TICK_SECONDS = 5` loop. So wherever the standing worker
-- is running, a stranded row survives about FIVE SECONDS before it is
-- dead-lettered. This migration recomputes whatever is still in
-- `spine.intake_overflow` at apply time, which is the rows queued in the
-- last tick and no others.
--
-- **THE REAL POPULATION IS ALREADY IN `spine.staging_quarantine`**,
-- filed under "queue row names no usable source_channel" — a reason that
-- is FALSE about every one of them. Their payloads are intact: channel,
-- tier, content, provenance, the reporter's contact. Nothing here
-- recovers them, and nothing here should.
--
-- **§11-CLASS FLAG — THE FOUNDER'S RULING IS OWED, AND THIS DOES NOT
-- INVENT IT.** Measured 2026-08-14: `spine.staging_quarantine` has
-- exactly THREE WRITERS (`store/fold.py:112`, `intake/damper.py:727`,
-- `intake/damper.py:816`) and **ZERO READERS** — no query, no view, no
-- console projection, no API route anywhere in `packages/` or `web/`
-- reads it, and `restore_reach.py` independently records that its
-- `paged_at` column "has been permanently NULL since 0002". So
-- destroyed-but-recoverable member reports sit in a table no surface can
-- open. A recovery path is three rulings and none of them are
-- engineering's: WHO may read a quarantine row (its payload holds the
-- reporter's own words and contact, behind the sequestration wall);
-- WHAT may be re-admitted (a re-admitted report re-enters the cap, the
-- lexicon has moved since it was queued, and its `received_at` is a
-- desk-load fact that must not be backdated — 0010's own law); and WHAT
-- THE PERSON IS TOLD, given the surface already told them it was
-- received. Docketed, not built.
--
-- ── THE DEPLOY COST, NAMED THE WAY 0010 NAMES ITS OWN ─────────────────
--
-- A rewrite takes a lock, and this header did not say so. MEASURED live
-- on 18.4: `SET EXPRESSION` holds **AccessExclusiveLock on
-- `spine.intake_overflow` AND on all four of its indexes** for the
-- duration. Under a 3-second `statement_timeout`, a plain
-- `SELECT count(*)` and an `INSERT` against the table both TIMED OUT
-- while it ran.
--
-- That is not an idle table on the arrival path: `_BACKLOG_COUNT_SQL`
-- reads it on EVERY submission (it is the `queued` half of the admission
-- decision) and the overflow branch writes it. So against a large live
-- queue this migration is an INTAKE STALL for as long as the rewrite
-- takes — the door open, the member waiting, nothing being admitted.
--
-- Moot in Phase 1, where the queue is small and there is no standing
-- traffic; real the day it is not. The lawful shapes if it ever matters
-- are a maintenance window or draining the queue first, and neither is
-- decided here. 0010's own header put its deploy-order cost in writing
-- and that is why the cost was survivable; this is the same debt paid at
-- the same time.
--
-- **THE TRIPWIRE COULD NOT SEE THIS VERB, AND NOW IT CAN.**
-- `SET EXPRESSION` can NARROW a generated expression exactly as easily as
-- it widens one — narrowing this very column back to six words passes
-- `test_migrations`' L6 lint unenumerated, which the door proved. 0100 is
-- the corpus's first use of the verb, so `_WEAKENING` now matches it and
-- this migration carries the `ALLOWED_WEAKENINGS["0100"]` entry that
-- authorizes it, citing the totality witness as its live referee — the
-- same precedent 0015 set when part of the reporter shield moved into a
-- VIEW and `CREATE OR REPLACE VIEW` joined the list.
--
-- **THE CLASS, NOT THE INSTANCE.** This vocabulary has FOUR homes: this
-- expression, `reports_source_channel_check`, `damper.ALLOWED_CHANNELS`
-- and `intake._ALLOWED_CHANNELS`. Widening one and not the others is how
-- this landed twice. `test_damper.py::test_EVERY_HOME_OF_THE_CHANNEL_
-- VOCABULARY_SAYS_THE_SAME_WORDS` now reads all four from their LIVE
-- source — the catalog for the two SQL copies, the modules for the two
-- Python ones — and fails the day a fifth channel is ratified in one
-- home and not the rest. A law stated four times is four laws that agree
-- by luck until something referees them.

BEGIN;

ALTER TABLE spine.intake_overflow
    ALTER COLUMN source_channel SET EXPRESSION AS (
        CASE WHEN payload->>'source_channel' IN (
                 'member_web','operator_console','coordinator_relay',
                 'campus_email','outage_page','perception_self_report',
                 'member_sms')
             THEN payload->>'source_channel' END);

COMMENT ON COLUMN spine.intake_overflow.source_channel IS
    'DERIVED from the payload, never copied (0010) — and its vocabulary '
    'is one of FOUR copies of the source-channel law, refereed together '
    'by test_damper''s totality witness. A word ratified for '
    'spine.reports and not for this expression makes a lawful queued '
    'report invisible to every channel-scoped claim, and the standing '
    'worker''s unchanneled sweep then destroys it under a reason that '
    'is false about it (measured at tip 2026-08-14, for member_sms).';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0100', '(computed by the apply harness at apply time)');

COMMIT;
