# Operator-action candidate02 source cure review

T0/off-cliff, independent source review; no execution. Candidate01 and this reviewer's earlier `SOURCE-REVIEW.md` remain preserved. That approval missed the subsequently reported tenant-spelling compatibility edge and does not override reviewer one's refusal or establish candidate01 as acceptable for execution.

I read `review-one/CANDIDATE01-FINDING.md`, the complete changed function with its existing claim/read consumers, and the exact full-source candidate01-to-candidate02 delta. The adjacent patch is an incremental patch against candidate01, not a cumulative patch against the captured session; it exactly matches its declared predecessor and successor.

**Bounded source approval for candidate02, SHA-256 `c28cf87748ad0b3a33791a39c46d4b9fa3dfc430d1260d668990f3c6d995c0e3`.** Patch SHA-256: `a46addb3320438627faee48865f120c9c43278226c06e4dfcf73b7bfe67a01c5`.

The finding is supported: existing minting and `_valid_operator_claim` preserve and compare the raw configured tenant spelling, while the owned transaction canonicalizes UUIDs. Candidate01 mixed those comparisons and rejected otherwise valid brace-wrapped or uppercase configurations.

Candidate02 first retains the exact existing raw cookie/deployment comparison. It then parses that validated tenant into a canonical UUID for comparison with the owned tenant, the locking query, active-seat read and returned identity. Its final cookie check compares the unchanged raw claim with the original raw value and rechecks that value against the current deployment setting. Thus equivalent UUID spellings do not acquire a new refusal, while a changed/foreign deployment binding is not silently normalized into permission. Malformed UUID claims refuse before SQL. The existing consumers and shared verifier are otherwise byte-unchanged from candidate01.

The operator lock, post-database cookie recheck, no-commit behavior, service-error boundaries and documented savepoint/expiry/stateless-logout limits remain as previously reviewed. The new helper returns a canonical tenant identity; eventual compositions comparing it with an older raw-spelling identity must compare tenant UUID identity appropriately. No current product integration is claimed here.

Actual compatibility, concurrency and malformed-input regression evidence remains pending. This is this reviewer's source disposition only; it neither supplies another reviewer's cure approval nor authorizes a case action, production grant or landing.
