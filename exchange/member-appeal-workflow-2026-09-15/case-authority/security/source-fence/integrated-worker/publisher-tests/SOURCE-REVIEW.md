# Independent source review: actual publisher integration, v2 tests

T0/off-cliff, prospective T2 subjects. Reviewer `/root/retention_schedule_review`
authored neither publisher, producer/consumer, fixtures nor tests. Only this
report is written. No target import, SQL, Docker, test execution or product edit.

**The corrected seven-method packet is source-ready for a separately reviewed
finite launcher.** This does not approve the composition as working: opposed
source-row acquisition order remains a concrete unexecuted integration risk.
Database deadlock/timeout must remain a failing result. No source cure, landing,
recovery policy or platform acceptance follows from this review.

Exact accepted test `test_publisher_integration_v2.py`:
`e71c811f035c327bd24f5c57b1f9557b651f552bace82c24878c004711bfa1ae`;
`PREPARATION-v2.json`:
`564555fad4ed22f0519f458dd8070b13ce1b5736e56870b5c238bba7b1355454`;
unchanged `fixture.sql`:
`af800ce0a08a4d4f93673b046777a1fd3939dfc8c20e5837f401976291a8c4d1`;
`README-v2.md`:
`ce8d326b1158559364501ca858c255393a5a749fcf753ccf82472fa4d9fcc0d2`.

I read the full actual v2 publisher, receipt helper, own 0128 schema and own test
source; the current retention/schema/ratifier and candidate03 worker seams;
the complete new test and fixture, inherited helper behavior, both preparation
versions and their descriptions. The existing broader module review remains
the basis for unchanged modules. No stopped composite Python was admitted.

The first frozen test (`16187b1138033e8625dc71c996472bfa04ed63ea8147f22a33db4349f4587902`)
had a material observation defect found during this review: it required the
`FOR SHARE` suffix in `pg_stat_activity.query`, although the actual 3360-byte
statement places that phrase at byte 1103, beyond ordinary 1024-byte capture.
This could stop the schedule in its fixture prerequisite. The preserved v2
changes only `blocked_by_one_of`, checking the identifiable normalized leading
pending CTE within the first 1023 bytes. I independently verified that prefix,
the statement hash `8beab34f7fd17a0aaebcc25a96ed8a0a5c6e0a9847f99fe9fdf9747ada0487fe`,
and all seven unchanged method bodies/other helper ASTs. Original packet and
unexecuted original launcher remain historical; no server setting was changed.

The source map materializes 61 product modules, actual human-v3 helper and this
test, with 11 actual empty packages. Independent static checks reproduced 63
modules, 138 ordered SQL files, all 246 repository from-import names resolving,
and exactly seven new methods. The original materialization check rehashed 224
references/210 unique paths; all 25 embedded v2 references/22 unique paths also
match. Product/helper map digest is
`7c17e6f6259636c6a9ba734e0e7a3095ce57ae70301901101da5132070340a67`;
ordered SQL digest is
`5dbfe0a79ebc0ea539b9d7cff5164a8a634c7ae1d2be2abdb4d69a6710e857d4`.
The new `load_tests` admits only its seven IDs; none of the inherited nine
methods, old receipt tests or old startup machinery is selected. Helper `_CONFIG`
assignment is explicit test configuration after exact 9855 validation, not a
product substitution.

The actual subjects are publisher `5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7`,
receipt reader `a8306f89d67871def406672b6fb70018a2ddfdb8f988c4e5eeb17d7e676093a3`,
0128 `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517`,
current ratifier `80d372bd03f02376a95f19d6b8b142bcf97ba9628fb0301464fd02df649ddf9b`,
retention schema `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be`
and worker `29c203d863fc3cc28551e314350aaf10c4e741549d6ffa5d52fad46f63cd668d`.
No product bytes change in this packet.

The tests distinguish meaningful contracts:

- Actual producer → `_seal(sign=None)` → exact event/receipt → current human
  routing/draft once. Independent canonical bytes, sequence, previous hash,
  row hash, head and origin checks accompany the exact actor/newest identity
  checks. Unconfigured anchoring remains explicit and checkpoints cannot run
  inside the publisher profile.
- Real ordinary-role/RLS/nonowner checks, metadata permission refusal and
  wrong-tenant refusal preserve pending work; a positive app publication follows.
  The unchanged v3 fixture supplies its already reviewed role controls. Setup
  authority and synthetic capture-complete seeding are not production grants.
- Actual poison quarantine stays unresolved and prevents older-claim fallback.
  Explicit machine attribution remains faithfully published, without becoming
  a human declaration. The current producer cannot treat terminal quarantine
  as a merely pending named-human predecessor.
- The new invoker SQL trigger faults only the selected third synthetic source,
  after checking a real earlier event/outcome and a real quarantine/outcome,
  each with its folded source. A NOTICE witnesses those prerequisites. Both
  ordinary error and actual SQL cancellation must emerge as P0F01 and abort the
  whole batch. Exact five-table snapshot equality, idle connection and a
  successful real retry distinguish this from poison isolation or prefix loss.
- Actual enclosing rollback remains caller-owned: the inner connection can see
  its provisional receipt while a second connection still sees pending. No
  published effect may survive the outer rollback.
- Four paired publisher/producer schedules require actual PostgreSQL blocker
  evidence before release, both orders and commit/rollback. Only the precise
  conservative producer `ValueError` is allowed after a waited-for snapshot
  becomes unclassifiable; it must leave no new witness and a fresh real act
  must work. A database error is never treated as that refusal.

The remaining order conflict is specific: publisher pending selection locks by
`created_at, staging_seq`; the producer's materialized pending CTE locks the same
sources `FOR SHARE` by `staging_id`. Publisher folded-flag updates do not acquire
the source fence, so producer X does not serialize this pair. With opposite
two-row order, partial acquisition can oppose A and B. The last test establishes
an actual A holder, publisher queued on A, ratifier's original-holder/queue edge,
and a separate actual B-lock probe blocked by the ratifier PID before releasing
A. The probe is canceled and joined first. PostgreSQL can rearrange soft queues;
neither source order nor a possible passing schedule proves universal deadlock
freedom. Preserve the exact observed outcome before deciding whether a product
cure is needed. This is ordinary integration work, not a founder policy fork.

Source coverage remains default-false outside qualified setup. Immutable source
witnesses carry no raw payload/actor/reason; exact outcomes do not create a new
data-purpose or access grant. The receipt reader returns only bounded status
and the applicable opaque outcome ID. Existing event/quarantine content and
exact source association are exercised with fiction; this does not qualify
protected retention or make an opaque ID an authentication proof. Receipt origin
metadata also remains outside the canonical hash envelope.

Finite publisher calls use a default-deny product-code profile in the actual
calling thread, including job threads when entering `actual_fold`; human
consumer calls retain the inherited observer. Exact fixture query/fault controls
do not fabricate product results. Jobs retain real statement/lock/connect
limits, named cancellation and joins; the future launcher must retain its
separate process/container deadline and cleanup. Profiles are observation
instruments, not general sandboxes.

Actual import, schema privileges/triggers, test results and lock behavior remain
unestablished until execution. Missing-tenant entry, post-publication raw cleanup,
immediate-constraint override, every maintenance order/isolation, performance,
authenticated case authority, recovery/discharge, provider/send, full beat,
signing/TSA, protected external access and comprehensive acceptance remain
outside these seven methods. No approval is inferred for the pending recovery
direction or any parked package.
