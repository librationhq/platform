-- 0078 — D4: `member_sms` joins the source-channel vocabulary.
--
-- **THE AUTHORITY IS THE FOUNDER'S OWN RULING, NOT MINE.** Card 2 (the
-- channel pivot, 2026-08-05): *"Messages for reporting incidents and for
-- receiving incidents"* — SMS is a REPORTING channel by his decision.
-- 0004's CHECK enumerated the channels before that ruling existed;
-- widening it by exactly this one word implements the ruling, exactly as
-- ruled — never wider (no other channel rides along), never narrower.
--
-- The contrast with the TIER is deliberate and is the D6-P0 lesson
-- applied in advance: no ruling covers a `phone_matched` verification
-- tier, so inbound SMS enters as `unverified` (canon: "unverified
-- reports still enter, as low-reliability signals") with the phone-match
-- recorded as PROVENANCE, and Q-36 asks the founder whether a ratified
-- tier word should exist. A ruled word lands; an unruled word waits.
--
-- 0004's CHECK is unnamed in its migration, so it carries the
-- PostgreSQL-generated name `reports_source_channel_check` — dropped and
-- re-added with the one addition, inside one transaction, the same
-- declared-L6 shape as every widening before it.

BEGIN;

ALTER TABLE spine.reports DROP CONSTRAINT reports_source_channel_check;
ALTER TABLE spine.reports ADD CONSTRAINT reports_source_channel_check
    CHECK (source_channel IN (
        'member_web','operator_console','coordinator_relay','campus_email',
        'outage_page','perception_self_report','member_sms'));

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0078', '(computed by the apply harness at apply time)');

COMMIT;
