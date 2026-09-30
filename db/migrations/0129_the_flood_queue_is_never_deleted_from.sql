-- 0129_the_flood_queue_is_never_deleted_from.sql — A DRAINED QUEUE ROW IS
-- MARKED AND ITS WORDS REMOVED; NOTHING IN THE RUNTIME DELETES IT (unit OV-1).
--
-- WHOSE, AND UNDER WHAT. The founder's ruling 160 of 2026-09-30
-- (`exchange/RULINGS_2026-09-30.md`), the option he selected: "A drained
-- queue row is marked done and the person's words are removed from it in
-- the same transaction. The runtime still cannot delete any record, which
-- keeps your migration's own promise." The plan is investigator 4754's
-- OV-1 (door 4761 SAFE) with the hand's A1; the witnesses are maker 4770's,
-- written red before this file. Written by maker 4787 (Claude Opus 5.5);
-- none of these sentences is the founder's except the one quoted.
--
-- THE FAILURE. 0116's `spine_app` holds no DELETE on `spine.intake_overflow`,
-- and the drain's three branches removed a row by DELETE. As that role,
-- after a flood the queued reports never reached an operator, the standing
-- worker exited on `permission denied for table intake_overflow`, and every
-- later report on the channel answered 500 and was not stored (re-driven
-- by investigator 4754 and by door 4761 on `main`).
--
-- THE MARK is 0004's `drained_at`, set to the database's `now()` — the
-- column 0020/0023's backlog view already filters on, so the operator's
-- counts need no change (0021 kept that filter "because a future drain
-- could use it"; this is that drain). THE LINK is `report_id`: the report
-- a finished row became, by a composite key as the tenancy law requires. A
-- row finished as a dead letter carries NULL, and its dead letter names it
-- by `staging_row->>'overflow_id'`, the key 0110 already holds unique.
--
-- THE LAWS OF A FINISHED ROW, held here and not in the code:
--   · the CHECK: an active row names no report; a finished row holds `{}`;
--   · the GUARD (BEFORE UPDATE, ENABLE ALWAYS): a finished row does not
--     change at all — no un-mark, no rewrite, no re-link;
--   · the DEAD-LETTER TIE (door 4761's A1, a deferred constraint trigger,
--     ENABLE ALWAYS): a row finished with no report must have an OPEN dead
--     letter by commit, or the commit is refused — without it the runtime
--     could end an active row's words with no report and no dead letter,
--     terminally and invisibly to every reader. It is DEFERRED because the
--     drain's poison arm finishes the row first and files the dead letter
--     second, in one transaction. So inside a caller's transaction it
--     judges at THAT transaction's commit: `drain_tick`'s per-channel
--     transaction, or `submit_report`'s arrival transaction around the
--     opportunistic drain. A refusal there rolls the whole transaction
--     back — loudly, nothing dead-lettered, the row still active with its
--     words — and on the arrival path the arriving report rolls back with
--     it.
--   · DELETE: the runtime has no grant (0116). Nothing here refuses the
--     owner's DELETE, and this file decides nothing about whether or when
--     a finished row is ever removed.
--
-- THE INDEXES. All three queue indexes are re-created UNDER THEIR OWN
-- NAMES and made partial on the active set, so every read the arrival path
-- and the beat run stays off the finished history (the apply harness's
-- four-name census holds by name). 0008's rule that index creation on a
-- database with live traffic goes CONCURRENTLY does not bind yet: T0, a
-- fictional campus, no live traffic.
-- ponytail: the three rebuilds run inside this transaction and block the
-- queue's writes while they build; the upgrade, from the first database
-- with live traffic, is 0008's — CONCURRENTLY, in its own
-- non-transactional file.
--
-- EXISTING ROWS. Nothing wrote `drained_at` before this unit, so every
-- existing row is active and the constraints validate; a hand-stamped row
-- (marked, words kept) fails this migration loudly, which is right.
--
-- WHAT A FINISHED ROW HOLDS, AND EVERY OTHER COPY OF THE WORDS (door
-- 4761's A6). A finished row keeps `overflow_id`, `tenant_id`, `priority`
-- (the lane, derived from the words and also on the report as
-- `intake_priority`; not the words), `enqueued_at`, `not_before`,
-- `drained_at`, `report_id` or NULL, and `payload = {}`; its GENERATED
-- `source_channel` is therefore NULL. Elsewhere: the report is the words'
-- home after a transfer; a dead letter's `staging_row` is their home after
-- a failure, under the quarantine's own law (and it keeps them after a
-- human re-admits the row — pre-existing, and not this unit's). The
-- content keys (`intake_meta.content_keys`) are NOT the queue's to scrub:
-- an unsalted digest of the normalised text, keyed by tenant x channel x
-- digest and never by queue row, written only for arrivals below the cap
-- that are not tripwire-held, expiring 60 s after its last hit and deleted
-- by every tick's `sweep_expired_keys` under intake_meta's lawful DELETE.
-- Dead tuples, WAL and backups hold the old payload until vacuum and
-- rotation, exactly as they held a deleted row.
--
-- DEPLOY (the Gate A runbook line; door 4761's A2): stop the intake worker
-- AND every API process before applying this file, and start both on the
-- new code. An old arrival path counts finished rows as backlog — measured
-- by door 4761, twenty finished rows queued every unverified arrival of the
-- tenant — and an old worker on the owner role would sweep finished rows
-- (NULL channel) into empty dead letters.

BEGIN;

ALTER TABLE spine.intake_overflow
    ADD COLUMN report_id uuid,
    ADD CONSTRAINT intake_overflow_finished_names_its_report
        FOREIGN KEY (tenant_id, report_id)
        REFERENCES spine.reports (tenant_id, report_id),
    ADD CONSTRAINT intake_overflow_a_finished_row_holds_no_words
        CHECK ((drained_at IS NULL AND report_id IS NULL)
            OR (drained_at IS NOT NULL AND payload = '{}'::jsonb));

CREATE FUNCTION spine.intake_overflow_finished_is_final() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF OLD.drained_at IS NOT NULL THEN
    RAISE EXCEPTION 'a finished queue row does not change: its words are gone and what it became is its record';
  END IF;
  RETURN NEW;
END $$;

CREATE TRIGGER intake_overflow_finished_is_final
    BEFORE UPDATE ON spine.intake_overflow
    FOR EACH ROW EXECUTE FUNCTION spine.intake_overflow_finished_is_final();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER intake_overflow_finished_is_final;

CREATE FUNCTION spine.intake_overflow_reportless_finish_is_a_dead_letter()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF NOT EXISTS (
      SELECT 1 FROM spine.staging_quarantine q
      WHERE q.tenant_id = NEW.tenant_id
        AND q.staging_row->>'overflow_id' = NEW.overflow_id::text
        AND q.reconciled_at IS NULL) THEN
    RAISE EXCEPTION 'a queue row finished with no report must have become a dead letter';
  END IF;
  RETURN NULL;
END $$;

CREATE CONSTRAINT TRIGGER intake_overflow_reportless_finish_is_a_dead_letter
    AFTER INSERT OR UPDATE ON spine.intake_overflow
    DEFERRABLE INITIALLY DEFERRED
    FOR EACH ROW
    WHEN (NEW.drained_at IS NOT NULL AND NEW.report_id IS NULL)
    EXECUTE FUNCTION spine.intake_overflow_reportless_finish_is_a_dead_letter();
ALTER TABLE spine.intake_overflow ENABLE ALWAYS TRIGGER intake_overflow_reportless_finish_is_a_dead_letter;

DROP INDEX spine.intake_overflow_claim_by_channel;
CREATE INDEX intake_overflow_claim_by_channel ON spine.intake_overflow (
    tenant_id,
    source_channel,
    array_position(
        ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[],
        priority),
    enqueued_at)
    WHERE drained_at IS NULL;

DROP INDEX spine.intake_overflow_age;
CREATE INDEX intake_overflow_age
    ON spine.intake_overflow (tenant_id, enqueued_at)
    WHERE drained_at IS NULL;

DROP INDEX spine.intake_overflow_unchanneled;
CREATE INDEX intake_overflow_unchanneled
    ON spine.intake_overflow (tenant_id, enqueued_at)
    WHERE source_channel IS NULL AND drained_at IS NULL;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0129', '(computed by the apply harness at apply time)');

COMMIT;
