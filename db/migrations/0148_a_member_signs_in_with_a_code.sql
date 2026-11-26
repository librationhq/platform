-- 0148_a_member_signs_in_with_a_code.sql — issue #504, slice 1.1: the code
-- door. A member who lost her receipt asks for a code at `/m/code`; the
-- worker texts it to her number (after every notice and page of the beat);
-- typed in the same browser, it opens a stored session only when exactly one
-- current member holds that number, the campus's own records last gave it to
-- her, and her membership is live (the founder's decision of 26 November
-- 2026 on #504). The number is TAKEN AT THE LANDING, in the migration order:
-- the lander re-keys this file and its schema_migrations row below together.
--
-- WHAT THIS ADDS, expand-only:
--   (1) spine.member_sign_ins: kind `code` rows (one per readable phone
--       number asked for, from one browser's challenge) and kind `session`
--       rows (one per opened session). NO SECRET AT REST: a code row holds
--       the sha256 of the browser's challenge, a keyed MAC of the number and,
--       once sent, a keyed MAC of the code; a session row holds the sha256 of
--       its token. No code, number or token is stored. `contact_id` is a
--       plain uuid, never a foreign key: contacts are never deleted
--       (0069), and slice 1c scrubs the column.
--   (2) its guard, its OWN function (never 0147's or the kept-forever
--       class's), ENABLE ALWAYS: no DELETE or TRUNCATE; the keys written once;
--       state only forward; an outcome once, with `done`; the code's MAC and
--       its two instants once, with `sending`; the contact ids only removed,
--       once the row is done; tries only rise; a consumption and an ending
--       each once; and the four instants that set a clock may only move
--       EARLIER (which is how the tests reach expiry and the windows, through
--       the owner connection, the 0142 pattern).
-- No GRANT: spine_app's reach rides 0116's default privileges. No other
-- table, row, literal or index is changed.

BEGIN;

-- (1)
CREATE TABLE spine.member_sign_ins (
    sign_in_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id      uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    kind           text NOT NULL,
    channel        text NOT NULL,
    -- a code row
    challenge_hash bytea,
    handle_mac     bytea,
    contact_ids    uuid[],
    requested_at   timestamptz,
    state          text,
    outcome        text,
    code_mac       bytea,
    sent_at        timestamptz,
    expires_at     timestamptz,
    tries          integer,
    consumed_at    timestamptz,
    consumed_as    text,
    -- a session row
    token_hash     bytea,
    member_ref     text,
    contact_id     uuid,
    proof          text,
    started_at     timestamptz,
    ends_at        timestamptz,
    ended_at       timestamptz,
    ended_why      text,
    CONSTRAINT member_sign_in_kind_is_known CHECK (
        kind IN ('code', 'session')),
    CONSTRAINT member_sign_in_channel_is_known CHECK (
        channel IN ('sms', 'email')),
    CONSTRAINT member_sign_in_state_is_known CHECK (
        state IS NULL OR state IN ('queued', 'sending', 'done')),
    CONSTRAINT member_sign_in_outcome_is_known CHECK (
        outcome IS NULL
        OR outcome IN ('frozen', 'stale', 'not_on_file', 'not_sent_departed',
                       'suppressed', 'throttled', 'sent', 'ambiguous',
                       'refused')),
    CONSTRAINT member_sign_in_consumed_as_is_known CHECK (
        consumed_as IS NULL OR consumed_as IN ('fresh', 'not_fresh')),
    CONSTRAINT member_sign_in_ended_why_is_known CHECK (
        ended_why IS NULL OR ended_why IN ('signed_out', 'eligibility')),
    CONSTRAINT member_sign_in_hashes_are_sha256 CHECK (
        (challenge_hash IS NULL OR octet_length(challenge_hash) = 32)
        AND (handle_mac IS NULL OR octet_length(handle_mac) = 32)
        AND (code_mac IS NULL OR octet_length(code_mac) = 32)
        AND (token_hash IS NULL OR octet_length(token_hash) = 32)),
    -- a code row: its own columns present, a session's absent
    CONSTRAINT member_sign_in_a_code_is_whole CHECK (
        kind <> 'code'
        OR (challenge_hash IS NOT NULL AND handle_mac IS NOT NULL
            AND requested_at IS NOT NULL AND state IS NOT NULL
            AND tries IS NOT NULL AND tries >= 0
            AND token_hash IS NULL AND member_ref IS NULL
            AND contact_id IS NULL AND proof IS NULL AND started_at IS NULL
            AND ends_at IS NULL AND ended_at IS NULL AND ended_why IS NULL)),
    -- a session row: its own columns present, a code's absent
    CONSTRAINT member_sign_in_a_session_is_whole CHECK (
        kind <> 'session'
        OR (token_hash IS NOT NULL AND member_ref IS NOT NULL
            AND contact_id IS NOT NULL AND proof = 'code_sms'
            AND started_at IS NOT NULL AND ends_at IS NOT NULL
            AND ends_at > started_at
            AND challenge_hash IS NULL AND handle_mac IS NULL
            AND contact_ids IS NULL AND requested_at IS NULL
            AND state IS NULL AND outcome IS NULL AND code_mac IS NULL
            AND sent_at IS NULL AND expires_at IS NULL AND tries IS NULL
            AND consumed_at IS NULL AND consumed_as IS NULL)),
    CONSTRAINT member_sign_in_outcome_goes_with_done CHECK (
        kind <> 'code' OR (state = 'done') = (outcome IS NOT NULL)),
    CONSTRAINT member_sign_in_a_send_is_whole CHECK (
        (code_mac IS NULL) = (sent_at IS NULL)
        AND (code_mac IS NULL) = (expires_at IS NULL)
        AND (expires_at IS NULL OR expires_at > sent_at)),
    -- a code is drawn only for a send: `sending`, and a send's three
    -- outcomes, carry it; nothing else does (a refusal at the open has none)
    CONSTRAINT member_sign_in_a_code_only_where_sent CHECK (
        kind <> 'code'
        OR (state = 'queued' AND code_mac IS NULL)
        OR (state = 'sending' AND code_mac IS NOT NULL)
        OR (outcome IN ('sent', 'ambiguous') AND code_mac IS NOT NULL)
        OR outcome = 'refused'
        OR (outcome IN ('frozen', 'stale', 'not_on_file',
                        'not_sent_departed', 'suppressed', 'throttled')
            AND code_mac IS NULL)),
    CONSTRAINT member_sign_in_contacts_kept_until_done CHECK (
        kind <> 'code' OR contact_ids IS NOT NULL OR state = 'done'),
    CONSTRAINT member_sign_in_consumption_is_whole CHECK (
        (consumed_at IS NULL) = (consumed_as IS NULL)
        AND (consumed_at IS NULL OR code_mac IS NOT NULL)),
    CONSTRAINT member_sign_in_ending_is_whole CHECK (
        (ended_at IS NULL) = (ended_why IS NULL)),
    CONSTRAINT member_sign_in_member_ref_is_a_name CHECK (
        member_ref IS NULL OR member_ref ~ '^[!-~]{1,64}$'),
    CONSTRAINT member_sign_in_token_is_unique UNIQUE (tenant_id, token_hash)
);

ALTER TABLE spine.member_sign_ins ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.member_sign_ins FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.member_sign_ins
    USING (tenant_id = spine.current_tenant())
    WITH CHECK (tenant_id = spine.current_tenant());

-- the lane's queue, oldest first
CREATE INDEX member_sign_ins_queued
    ON spine.member_sign_ins (tenant_id, requested_at)
    WHERE state = 'queued';
-- one browser's code rows (verify), and one number's sends (the cap)
CREATE INDEX member_sign_ins_challenge
    ON spine.member_sign_ins (tenant_id, challenge_hash)
    WHERE kind = 'code';
CREATE INDEX member_sign_ins_number
    ON spine.member_sign_ins (tenant_id, channel, handle_mac, sent_at)
    WHERE kind = 'code';
-- a double tap: one queued row per browser and number
CREATE UNIQUE INDEX member_sign_ins_one_queued
    ON spine.member_sign_ins (tenant_id, challenge_hash, handle_mac)
    WHERE state = 'queued';

-- (2)
CREATE FUNCTION spine.a_member_sign_in_is_kept()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP IN ('DELETE', 'TRUNCATE') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a member sign-in is kept: removing it would erase that '
                      'a code was asked for, sent or used (issue #504)';
    END IF;
    IF TG_OP = 'INSERT' THEN
        IF NEW.kind = 'code'
           AND (NEW.state <> 'queued' OR NEW.tries <> 0
                OR NEW.code_mac IS NOT NULL OR NEW.consumed_at IS NOT NULL
                OR NEW.requested_at > clock_timestamp() + interval '1 second')
        THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a code is asked for queued, untried and unsent, '
                          'by the database''s clock';
        END IF;
        IF NEW.kind = 'session' AND NEW.ended_at IS NOT NULL THEN
            RAISE EXCEPTION USING ERRCODE = 'check_violation',
                MESSAGE = 'a session opens unended';
        END IF;
        RETURN NEW;
    END IF;
    -- UPDATE
    IF NEW.sign_in_id IS DISTINCT FROM OLD.sign_in_id
       OR NEW.tenant_id IS DISTINCT FROM OLD.tenant_id
       OR NEW.kind IS DISTINCT FROM OLD.kind
       OR NEW.channel IS DISTINCT FROM OLD.channel
       OR NEW.challenge_hash IS DISTINCT FROM OLD.challenge_hash
       OR NEW.handle_mac IS DISTINCT FROM OLD.handle_mac
       OR NEW.token_hash IS DISTINCT FROM OLD.token_hash
       OR NEW.member_ref IS DISTINCT FROM OLD.member_ref
       OR NEW.contact_id IS DISTINCT FROM OLD.contact_id
       OR NEW.proof IS DISTINCT FROM OLD.proof
       OR NEW.started_at IS DISTINCT FROM OLD.started_at THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a member sign-in is not re-keyed: its keys, its hashes '
                      'and whose it is are written once';
    END IF;
    IF NEW.state IS DISTINCT FROM OLD.state
       AND NOT ((OLD.state = 'queued' AND NEW.state IN ('sending', 'done'))
                OR (OLD.state = 'sending' AND NEW.state = 'done')) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a code''s state only moves forward';
    END IF;
    IF NEW.outcome IS DISTINCT FROM OLD.outcome
       AND NOT (OLD.outcome IS NULL AND OLD.state <> 'done'
                AND NEW.state = 'done') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a code''s outcome is written once, when it is done';
    END IF;
    IF NEW.code_mac IS DISTINCT FROM OLD.code_mac
       AND NOT (OLD.code_mac IS NULL AND OLD.state = 'queued'
                AND NEW.state = 'sending') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a code is drawn once, when it is sent';
    END IF;
    IF (OLD.sent_at IS NULL AND NEW.sent_at IS NOT NULL
        AND NOT (OLD.state = 'queued' AND NEW.state = 'sending'))
       OR (OLD.expires_at IS NULL AND NEW.expires_at IS NOT NULL
           AND NOT (OLD.state = 'queued' AND NEW.state = 'sending')) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a code''s send and expiry are written when it is sent';
    END IF;
    IF (OLD.requested_at IS NOT NULL
        AND (NEW.requested_at IS NULL OR NEW.requested_at > OLD.requested_at))
       OR (OLD.sent_at IS NOT NULL
           AND (NEW.sent_at IS NULL OR NEW.sent_at > OLD.sent_at))
       OR (OLD.expires_at IS NOT NULL
           AND (NEW.expires_at IS NULL OR NEW.expires_at > OLD.expires_at))
       OR (OLD.ends_at IS NOT NULL
           AND (NEW.ends_at IS NULL OR NEW.ends_at > OLD.ends_at)) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a sign-in''s clocks only move earlier: later, a code '
                      'or a session would outlive its bound';
    END IF;
    IF NEW.contact_ids IS DISTINCT FROM OLD.contact_ids
       AND NOT (NEW.contact_ids IS NULL AND NEW.state = 'done') THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a code''s contact ids are only removed, once it is done';
    END IF;
    IF NEW.tries < OLD.tries OR (OLD.tries IS NOT NULL AND NEW.tries IS NULL)
    THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a challenge''s tries only rise';
    END IF;
    IF OLD.consumed_at IS NOT NULL
       AND (NEW.consumed_at IS DISTINCT FROM OLD.consumed_at
            OR NEW.consumed_as IS DISTINCT FROM OLD.consumed_as) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a code is used once';
    END IF;
    IF OLD.ended_at IS NOT NULL
       AND (NEW.ended_at IS DISTINCT FROM OLD.ended_at
            OR NEW.ended_why IS DISTINCT FROM OLD.ended_why) THEN
        RAISE EXCEPTION USING ERRCODE = 'check_violation',
            MESSAGE = 'a session ends once';
    END IF;
    RETURN NEW;
END $$;

CREATE TRIGGER a_member_sign_in_is_kept
    BEFORE INSERT OR UPDATE OR DELETE ON spine.member_sign_ins
    FOR EACH ROW EXECUTE FUNCTION spine.a_member_sign_in_is_kept();
ALTER TABLE spine.member_sign_ins
    ENABLE ALWAYS TRIGGER a_member_sign_in_is_kept;
CREATE TRIGGER a_member_sign_in_is_kept_by_truncate
    BEFORE TRUNCATE ON spine.member_sign_ins
    FOR EACH STATEMENT EXECUTE FUNCTION spine.a_member_sign_in_is_kept();
ALTER TABLE spine.member_sign_ins
    ENABLE ALWAYS TRIGGER a_member_sign_in_is_kept_by_truncate;

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0148', '(computed by the apply harness at apply time)');

COMMIT;
