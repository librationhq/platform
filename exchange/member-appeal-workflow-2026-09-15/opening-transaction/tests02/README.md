# Narrow staging-sequence fixture successor

T0/off-cliff, fictional local fixture only. Preserve tests/, dbtest01/, the
candidate, schema, runner and prior manifest. Reuse the original sixteen-method
test file unchanged; tests02 contains no test copy or assertion change.

Historical db/migrations/0096_the_staged_seals_learn_their_order.sql:95–96 adds
spine.event_staging.staging_seq as bigserial NOT NULL. Its implicit nextval
default uses spine.event_staging_staging_seq_seq. Table INSERT privilege does
not grant sequence access. Historical0116 grants its sequence privileges to
spine_app; the separately created NOINHERIT member_opening_candidate does not
receive them. The original fixture omitted this dependency.

The only SQL change grants USAGE on that exact sequence to the fictional role.
No SELECT, UPDATE, ALL SEQUENCES, role membership, schema change, explicit
staging-sequence value or bypass is added. This permits the existing default
rather than skipping it. It does not establish any product behavior yet.

dbtest01 preserved16methods,5failures and18error entries, including subtests;
its test log contains18 exact sequence-permission error terminal lines.
Two top-level methods passed. The later count,401 and23514 assertions were
obstructed by42501. Test time6.480s; root result reports total23.850970958010294s
and child/worker/scratch cleanup. These are failed-run observations, not a
passing candidate verdict. The sequence omission escaped this fixture maker's
source review; this successor records and corrects it without rewriting history.

Only source reads, exact-file hashing and diff generation occurred here. No
imports, SQL, tests or services were executed. Independent fixture review and a
new root-owned run remain required.
