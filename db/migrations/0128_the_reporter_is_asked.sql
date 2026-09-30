-- 0128_the_reporter_is_asked.sql — THE RIDE-BACK ASK (unit U-RP): the row
-- that records one question put to the person who reported a problem —
-- "did the fix hold?" — and the one word a reporter's No seals.
--
-- WHOSE, AND UNDER WHAT. The founder's rulings 134–137 of 2026-09-30
-- (`exchange/RULINGS_2026-09-30.md`): a named operator approves each ask
-- (136); texters are asked by text, only at a number the intake matched to
-- a member (137); a reporter's No reopens the work (134); the word is
-- `verification.negative` (135). The plan is investigator 4685's v3 as
-- corrected by Errata 1, revision 2 (door 4689 SAFE; PR-146, PR-149,
-- PR-151, PR-159). Written by maker 4718 (Claude Opus 5.5); none of these
-- sentences is the founder's.
--
-- THE ROW. One row per ask, born `approved` by the approve act and moved
-- by the worker, the housekeeping and the reporter's own answer. It
-- carries no person: the reporter's number stays on the report
-- (`spine.reports.reporter_ref`) and the page token is a capability, not
-- a name. `report_id` says whose report the ask is about; the approval
-- row says who approved it and why.
--
-- THE ONE FENCE (the errata's A3). The partial unique index below admits
-- ONE open ask per card — approved, sending, sent or outcome_ambiguous.
-- Two operators approving one card at once meet it, and nothing else
-- refuses the second; closed asks sit outside its WHERE, so a card asked
-- again after the next fix carries its history beside its live ask.
--
-- THE MOVES, HELD HERE BECAUSE A ROW THAT IS A RECORD MAY NOT BE REWRITTEN.
-- `spine.ride_back_ask_moves` (its OWN function, not 0005's or 0069's, so
-- neither immutability class grows) freezes the ask's identity, freezes
-- the window and the answer once set, admits only the plan's moves
-- (approved → sending | suppressed | withdrawn; sending → sent | failed |
-- outcome_ambiguous; sent | outcome_ambiguous → answered | lapsed |
-- withdrawn), lets "I can't tell from here" be written once on a live ask,
-- and refuses DELETE and every TRUNCATE that would erase an ask (one that
-- would erase none — an ask-less campus reached by TRUNCATE reports
-- CASCADE — is admitted; the trigger body says why and how it reads that
-- without trusting a partial view). INSERT is lawful in any state: the
-- store's writers insert only `approved`, and the witnesses' fixture rows
-- are born where they are needed.
--
-- THE WORD. `verification.negative`, ruled by the founder's 135. Its cell
-- in ARCHITECTURE §5.7's closed table is NOT written by this migration:
-- the hand brings the cell to him by digest and enacts it under ruling 95
-- only then, so `test_assignment_words`' canon leg is red on a tree that
-- carries this file and not the cell, by construction.

BEGIN;

CREATE TABLE spine.ride_back_asks (
    ask_id         uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    card_id        uuid NOT NULL,
    report_id      uuid NOT NULL,
    approval_id    uuid NOT NULL,
    leaf           text NOT NULL,
    channel        text NOT NULL CHECK (channel IN ('sms')),
    page_token     uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    state          text NOT NULL CHECK (state IN (
                       'approved', 'sending', 'sent', 'outcome_ambiguous',
                       'answered', 'lapsed', 'withdrawn', 'suppressed',
                       'failed')),
    claimant       text,
    sending_at     timestamptz,
    provider_ref   text,
    wire           text,
    window_ends_at timestamptz,
    answer         text CHECK (answer IN ('yes', 'no')),
    answered_at    timestamptz,
    unsure_at      timestamptz,
    why            text,
    created_at     timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, card_id)
        REFERENCES spine.cards (tenant_id, card_id),
    FOREIGN KEY (tenant_id, report_id)
        REFERENCES spine.reports (tenant_id, report_id),
    FOREIGN KEY (tenant_id, approval_id)
        REFERENCES spine.approvals (tenant_id, approval_id),
    CONSTRAINT ride_back_asks_one_per_approval UNIQUE (tenant_id, approval_id),
    CONSTRAINT ride_back_answer_is_the_answered_state
        CHECK ((state = 'answered') = (answer IS NOT NULL)),
    CONSTRAINT ride_back_window_once_sent
        CHECK (state NOT IN ('sent', 'outcome_ambiguous', 'answered',
                             'lapsed') OR window_ends_at IS NOT NULL),
    CONSTRAINT ride_back_sending_is_claimed
        CHECK (state <> 'sending'
               OR (claimant IS NOT NULL AND sending_at IS NOT NULL)),
    CONSTRAINT ride_back_an_end_says_why
        CHECK (state NOT IN ('suppressed', 'failed', 'withdrawn')
               OR spine.is_visible_text(why))
);

CREATE UNIQUE INDEX ride_back_asks_one_open
    ON spine.ride_back_asks (tenant_id, card_id)
    WHERE state IN ('approved', 'sending', 'sent', 'outcome_ambiguous');

ALTER TABLE spine.ride_back_asks ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.ride_back_asks FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.ride_back_asks
    USING (tenant_id = spine.current_tenant());

CREATE FUNCTION spine.ride_back_ask_moves() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  -- A TRUNCATE that would erase NO ask is admitted, and only that one:
  -- `spine.reports` is decided mutable (0006), and TRUNCATE reports
  -- CASCADE reaches this table through its report FK, so an ask-less
  -- campus must stay truncatable. Emptiness is read only where every
  -- tenant's asks are visible (0126's complete-visibility precedent): under
  -- live row security the TRUNCATE is refused, never judged on a partial
  -- view.
  IF TG_OP = 'TRUNCATE' THEN
    IF pg_catalog.row_security_active('spine.ride_back_asks'::regclass)
       OR EXISTS (SELECT 1 FROM spine.ride_back_asks) THEN
      RAISE EXCEPTION 'a ride-back ask is never deleted: it ends by a lawful move, and its row is the record of that end';
    END IF;
    RETURN NULL;
  END IF;
  IF TG_OP = 'DELETE' THEN
    RAISE EXCEPTION 'a ride-back ask is never deleted: it ends by a lawful move, and its row is the record of that end';
  END IF;
  IF (NEW.ask_id, NEW.tenant_id, NEW.card_id, NEW.report_id,
      NEW.approval_id, NEW.leaf, NEW.channel, NEW.page_token,
      NEW.created_at)
     IS DISTINCT FROM
     (OLD.ask_id, OLD.tenant_id, OLD.card_id, OLD.report_id,
      OLD.approval_id, OLD.leaf, OLD.channel, OLD.page_token,
      OLD.created_at) THEN
    RAISE EXCEPTION 'a ride-back ask''s identity is frozen at its birth';
  END IF;
  IF OLD.window_ends_at IS NOT NULL
     AND NEW.window_ends_at IS DISTINCT FROM OLD.window_ends_at THEN
    RAISE EXCEPTION 'a ride-back ask''s window, once set, does not move';
  END IF;
  IF OLD.answer IS NOT NULL AND NEW.answer IS DISTINCT FROM OLD.answer THEN
    RAISE EXCEPTION 'a reporter''s answer, once recorded, does not move';
  END IF;
  IF NEW.state IS DISTINCT FROM OLD.state AND NOT (
       (OLD.state = 'approved'
        AND NEW.state IN ('sending', 'suppressed', 'withdrawn'))
    OR (OLD.state = 'sending'
        AND NEW.state IN ('sent', 'failed', 'outcome_ambiguous'))
    OR (OLD.state IN ('sent', 'outcome_ambiguous')
        AND NEW.state IN ('answered', 'lapsed', 'withdrawn'))) THEN
    RAISE EXCEPTION 'a ride-back ask does not move from % to %',
      OLD.state, NEW.state;
  END IF;
  IF NEW.unsure_at IS DISTINCT FROM OLD.unsure_at AND NOT (
       OLD.unsure_at IS NULL
       AND OLD.state IN ('sent', 'outcome_ambiguous')) THEN
    RAISE EXCEPTION '"I can''t tell from here" is written once, on a live ask';
  END IF;
  RETURN NEW;
END $$;

CREATE TRIGGER ride_back_ask_moves
    BEFORE UPDATE OR DELETE ON spine.ride_back_asks
    FOR EACH ROW EXECUTE FUNCTION spine.ride_back_ask_moves();
ALTER TABLE spine.ride_back_asks ENABLE ALWAYS TRIGGER ride_back_ask_moves;
CREATE TRIGGER ride_back_asks_no_truncate
    BEFORE TRUNCATE ON spine.ride_back_asks
    FOR EACH STATEMENT EXECUTE FUNCTION spine.ride_back_ask_moves();
ALTER TABLE spine.ride_back_asks ENABLE ALWAYS TRIGGER ride_back_asks_no_truncate;

-- The literal (0002's closed table, the FK every staged seal must pass).
INSERT INTO spine.event_literals (literal, namespace, added_version, note)
VALUES
  ('verification.negative', 'verification', '0128-ride-back/v1',
   'ruled by the founder''s ruling 135 of 2026-09-30 (the word he chose '
   'for a reporter''s No; this note is the build''s, not his words): the '
   'reporter answered No to the ride-back ask by the ask''s own link, '
   'sealed against the card the ask''s token names. Its transition, by his '
   'ruling 134, moves the resolve track from work_done back to '
   'in_progress. Payload: class, leaf, ask_id, answer, negatives (the '
   'count of Nos on the card, this one included) and, when this No opened '
   'the escalation a named human must answer, escalation_task_id. The '
   'actor is reporter-of:<report_id> — it claims the link, never who held '
   'it. Card-scoped; the fold refuses it with no human to attribute it to.');

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0128', '(computed by the apply harness at apply time)');

COMMIT;
