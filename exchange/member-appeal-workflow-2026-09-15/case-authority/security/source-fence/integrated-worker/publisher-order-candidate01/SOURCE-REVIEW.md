# Independent source review: publisher acquisition order and v3 tests

T0/off-cliff report, prospective T2 subjects. Reviewer
`/root/retention_schedule_review` made neither cure nor successor tests. Only
this report is written; no target import, execution, SQL or Docker action.

**Source-ready for finite paired qualification, with no material source defect
found.** This approves neither a passing implementation nor a landing. The same
eight v3 methods must run on the preserved baseline and candidate; all database
errors remain failures. The actual earlier deadlock and its outcome review stay
unchanged.

Reviewed final bindings:

| Input | SHA256 |
| --- | --- |
| fold.py | `21c59e7467230273aaad0cd31fd1c734b3ac0312fa1ea733b622b924a235675e` |
| fold.patch | `97b34b4e4428be0227902c59720f72a990379f52cfb8cb8a59610ee47635c7a2` |
| SOURCE-BINDINGS.json | `ba67dee6141369ce1630cc7524b4db34615c9c20f295992cc0d11faa1c4ead49` |
| README.md | `aa1f1cf303b1aa4fb431db2f59399972095f58edeb2a9fe429086982aa217b9d` |
| ../publisher-tests/test_publisher_integration_v3.py | `0f581d1d1f454e18cb4c79ea30480f511c4c6ed798e7b7592f30b07813226918` |
| ../publisher-tests/publisher-v3.patch | `9eb47592ebd4e782fb0fe98e25e4532e7298deb5f345a3f21a46876c52cb87b9` |

All eight embedded source/test/evidence bindings match current bytes. Both saved
patches exactly reproduce their respective predecessor-to-successor differences.
Static AST comparison finds one product change: the pending SELECT literal in
`fold_staging`. Replacing that literal with its predecessor makes the complete
product AST equal. Imports, globals, all other functions, chain-state locking,
tenant filtering, transaction/savepoint scope, actor/receipt handling, P0F01
batch abort and return values remain unchanged.

The candidate separates acquisition from publication. Its materialized CTE
selects and locks pending rows by `staging_id`, aligning the overlapping
ratification identities with the actual producer's `FOR SHARE` order. The outer
query sorts those locking-read results by the existing `created_at, staging_seq`
publication keys. It retains the locking read rather than capturing payloads
in an unlocked preliminary query. No limit, SKIP LOCKED omission, automatic
deadlock retry, new fence or schema authority hides the problem. The outer
sort consumes the materialized results; it is not an alternative UUID publication
order. The current-value behavior after waiting remains a runtime obligation,
directly discriminated by the new eighth test.

Ratification source identity is protected by the existing guard; the cure does
not make every pending non-ratification ID immutable. Other maintenance orders,
isolation levels and changes to pending membership remain outside this pair's
claim. The extra sort/materialization also needs later volume qualification;
this finite fixture does not establish production cost.

The first six test bodies are byte-identical. The seventh preserves actual A
contention, a recognizable actual pending query, the separate actual B probe,
cancellation/reaping and strict successful publication/producer obligations.
It permits either observed publisher/ratifier blocker so both source versions
can reach the same assertions, then additionally requires publication origins
`[A, B]` despite the opposite UUID acquisition order. Only the existing exact
no-act classification `ValueError` can be followed by a fresh producer; database
deadlock/timeout is not accepted. The same bytes on the old subject supply a
discriminating control instead of erasing the original failure.

One wording limit matters: the B probe proves an observed blocker in the B wait
chain, not necessarily the hard row-lock holder. PostgreSQL may report a queued
tuple-lock waiter. The test's permitted PID/actual-query assertions remain valid;
`actual_B_owner` and README “holder” must not be cited as stronger ownership
proof. Root was notified. This requires precise outcome interpretation, not a
weakened assertion or a new policy decision.

The eighth test uses two actual producer sources. Its real ordinary-role UPDATE
holds A's clock/actor edit uncommitted; publication must demonstrably wait before
the edit commits. It then requires `[B, A]` under the current clock values,
the actual refreshed human actor, exact chain hashes/outcomes, two sealed rows
and an empty repeat fold. This is a valid fixture mutation under the current
same-identity retention guard. It distinguishes a fresh payload with stale
pre-lock ordering from the intended result. It does not separately exercise
concurrent deletion or every source mutation.

The unchanged fictional schema/role controls and publisher/human execution
guards retain their earlier review basis. No inherited nine-test execution,
provider/send, signing/checkpoint or stopped composite is introduced. Pending
recovery authority and parked packages remain separate. Paired launcher
readiness, actual database observations and all broader integration/oracle/
performance obligations still remain; no full-platform verdict follows.

## Final binding addendum before execution

While this report was being completed, root corrected the blocker/holder
wording. I verified that the final test differs from the version above only
in that comment and the observation phase string `actual_B_blocker`; restoring
those two strings reproduces the previous exact test hash. No assertion or
product byte changed. All updated embedded bindings and the exact test patch
were rechecked. The source-ready verdict applies to these final bytes:

- Test: `b6d72743b1216d2bde14e0b9ed09a30c1d91cfe674d01a6c6125fc6b895b3d60`.
- Test patch: `9382e03e2892800c327370a73a596d127462cfc9aef9c9b8010783c77b09eea4`.
- SOURCE-BINDINGS: `d1ad1c2d5caf459f792bf166f31a760277da4450fdee416106135f88cc2a33f8`.
- README: `54390c087cc0c60dd16759aaf53607cd3b8c7a901c22e43882e5018a993ea4f6`.

The README now expressly limits blocker evidence and cites PostgreSQL 18,
matching the saved image's PostgreSQL 18.6 metadata. This source review does not
substitute documentation for actual paired qualification.
