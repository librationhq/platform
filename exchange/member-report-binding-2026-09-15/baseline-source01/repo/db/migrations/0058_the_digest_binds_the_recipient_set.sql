-- 0058_the_digest_binds_the_recipient_set.sql
--
-- A door refused `0057`'s comment on `memberships_digest`, and it was
-- right. `0057` said the column *"digests the membership-sourced
-- reasons only… declared dependencies are deliberately NOT in it"* —
-- and measured, that made a **one-identity swap under constant count
-- produce a BYTE-IDENTICAL digest** when the swapped person was a
-- declaration holder.
--
-- §5.6 names that exact case as a negative acceptance criterion: *"a
-- one-identity swap under constant count and sample must FAIL approval
-- verification"*, and *"the approval binds the recipient SET, not a
-- summary"*. So the failure landed on the `high_need` class — §5.5's
-- *"people most at risk"* — which is the worst possible place for it.
--
-- **THE COLUMN'S NAME IS NARROWER THAN ITS DUTY.** `0057` reasoned from
-- the name; the duty comes from §5.6. The digest commits to EVERY
-- reason now, membership and declaration alike, and each entry records
-- which kind it was so the two cannot be swapped for one another.
--
-- **AND THE DIGEST IS NORMALIZED TO UTC.** `as_of` is `timestamptz`,
-- which psycopg renders in the SESSION's timezone — so the same
-- evidence digested three different ways under UTC, America/New_York
-- and Asia/Kolkata (measured). Nothing in this repo pins `TimeZone` and
-- the snapshot recorded none, so a verifier on a differently-configured
-- session would have concluded a truthful audience was tampered with.

BEGIN;

COMMENT ON COLUMN spine.impact_snapshots.memberships_digest IS
    'A commitment to EVERY reason this assessment used — membership and '
    'DECLARED alike, each tagged with which kind it was. The column '
    'name is narrower than its duty: §5.6 says "the approval binds the '
    'recipient SET, not a summary", and its negative AC is that "a '
    'one-identity swap under constant count and sample must fail '
    'approval verification". 0057 scoped this to memberships by '
    'reasoning from the NAME, and a door then swapped one declaration '
    'holder for another under constant count and got a byte-identical '
    'digest — on the high_need class. Timestamps are normalized to UTC '
    'before hashing, because `timestamptz` renders in the SESSION''s '
    'timezone and nothing here pins one.';

INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('0058', '(computed by the apply harness at apply time)');

COMMIT;
