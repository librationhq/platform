# Independent audit of the actual publisher baseline

T0/off-cliff saved-evidence review by `/root/retention_schedule_review`; maker of
none of these product/test/launcher bytes. No rerun, target import, SQL or Docker
action. Only this report is written. Original RED evidence remains unchanged.

**RED: six methods passed; the seventh reproduced an actual producer/publisher
deadlock.** This is a material integration defect (P1), not the earlier activity
query observation defect, a fixture privilege failure or an accepted refusal.
The corrected observer reached all required lock prerequisites. Seven methods
ran in 2.901 seconds, with one failure, zero errors/skips/expected failures or
unexpected successes; child exit was 1. Parent/child elapsed times were
24.014/3.914 seconds. The batch is not qualified as passing.

| Actual run01 artifact | SHA256 |
| --- | --- |
| parent-results.json | `f4e1bf9127ff1b8d3c41b277d7071637e6ff29837e00daedb26c3d663942c24c` |
| child-results.json | `d0a7a9b3995bed718d37aa8191f702b491ec02f28f98fec57442e758dab59ca1` |
| tests.txt | `78532fdc46bd7a5f80b5c5d4ac57b504987c41e1a8fed1c6589db78b451ce71c` |
| child-terminal.txt | `6f21cb99e4cd3412ab3273827a39f1ed36aa93bcc98e9d2b6e788d1fc28f6c7b` |

I read both full text transcripts and result records, reproduced the exact
prepared selection, verified the saved commands/ownership inspections, and
independently rehashed all 402 observed runtime files. Actual inputs match
runner `1df7cd6ae8db2576e1fce7819a2f8cbcbc99b261ae4ee0dd3c3ebcceabb22610`,
selection `cceeb2bbdcda35bb71b17272cc593d4d93d88fffd5421fce566ba26f3112254f`,
test `e71c811f035c327bd24f5c57b1f9557b651f552bace82c24878c004711bfa1ae`,
unchanged publisher `5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7`
and worker `29c203d863fc3cc28551e314350aaf10c4e741549d6ffa5d52fad46f63cd668d`.

The first six whole methods establish their bounded assertions: actual human
producer → real unanchored worker fold → exact receipt/chain → current human
route/draft once; ordinary-role and wrong-tenant controls; poison quarantine and
explicit machine attribution without old-claim fallback; both late association
fault/cancellation modes with exact whole-batch rollback/retry; outer-owner
rollback and second-connection visibility; and all four paired ordinary
publisher/producer order/commit/rollback schedules. Two actual late-prerequisite
records and four completed paired-schedule records accompany their passes.
These are their specific fictional assertions, not a full publisher or platform
acceptance.

The seventh method's saved observations establish this actual chain:

- Publisher PID 1117 waited on A's holder PID 1113 (`transactionid`).
- Ratifier PID 1118 then waited behind publisher PID 1117 (`tuple`); the
  corrected leading-CTE observation assertion passed.
- Separate B probe PID 1119 waited on ratifier PID 1118 (`transactionid`).
  The source-controlled test canceled and joined that probe before releasing A.

After release, the publisher's result passed its strict two-event/zero-quarantine
assertion. `permitted_producer_result` then encountered
`psycopg.errors.DeadlockDetected` in the actual ratifier job, rejecting it because
only the narrow no-act classification `ValueError` could be accepted. The final
fresh-act/three-event/eligibility assertions were never reached and receive no
credit. The saved traceback records the actual exception class, not PostgreSQL's
full deadlock DETAIL graph; the independently recorded lock edges and source
orders establish the relevant opposed acquisition seam without inventing that
missing detail. There are 13 observation records total and no final opposing-order
success record.

The source explanation matches the failure: publisher locks pending rows by
`created_at, staging_seq`, while the current producer locks their overlapping
ratification rows by `staging_id`. The publisher does not take producer X for
its folded-flag updates. The controlled two-row order exposes partial acquisition
in the opposite order. Aligning acquisition and retaining the specified
publication order is a candidate direction, not an approved or tested cure here.
Ratification-row identities are protected by the current guard; these clauses
do not establish universal immutability of every pending non-ratification ID.
Nor does curing this pair establish every maintenance lock order.

All 138 prepared SQL files were applied in exact order by successful commands.
The 63 actual selected module origins match their paths/hashes: 61 product
modules plus helper and seven-method test, without inherited test execution.
The result records 437 module origins (405 with files), 402 observed file
bindings, and 12 packaged native images before/13 after. No input/runtime/startup
drift or cache creation occurred. These measurements retain the admitted
runtime/native-observation scope.

Cleanup evidence is complete despite RED. Both saved container inspections
match ID `a813b514313720c5627fd2906fae78f5ca0bd56d63f4a30f27fefed32047a2b2`,
owner label `e23947d1b1064aa89bebb80d38d5579c`, exact cached image and
`127.0.0.1:9855`. Resource limits match and no host bind mount was present.
The child was reaped; exact-ID `rm -f -v` succeeded, followed by a successful
empty owned-name listing. No timeout, interruption or cleanup failure is
recorded. This audit did not perform a new container inspection.

Preserve this baseline. Any successor test must distinguish changed acquisition
prerequisites from product behavior while retaining strict no-database-error,
publication-order/current-value and exact-effect assertions; running it on the
old subject can retain a discriminating RED control. No source edit, recovery
authority, parked-package action, landing or comprehensive-pass readiness is
granted by this outcome review.
