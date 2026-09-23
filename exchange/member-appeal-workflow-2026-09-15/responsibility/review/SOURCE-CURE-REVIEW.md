# Candidate03 source cure review

T0/off-cliff, independent source review only; no implementation or execution. The candidate02 finding and report remain intact in `SOURCE-REVIEW.md` (SHA-256 `31b0c1a3dc46713d3e8c7379eef21d882dfa12a788d3a1e25b8783c779eb823c`).

I read the complete candidate03 and its exact diff from candidate02. Candidate03 SHA-256 is `7ccb95696f08a8de86e7aad2774ef8fe592a115d7c546ecb931386702a8d1fc9`; schema v3 remains `2d7541ee191a55e254ee2df55b0ccc5fd46d604e60cfd5445647d4a7a8594da7`.

The cure compares the staged opening concerns with the already-locked same-tenant parent through PostgreSQL JSONB `IS NOT DISTINCT FROM`. The opening branch requires that result. It removes Python container equality and the unnecessary parent concern fetch, avoiding both Boolean/number equivalence and lossy floating-point comparison in this agreement check. The digest still excludes concern content. The query uses bound tenant/appeal/staging identifiers; no permission, protected-reference validation, proof or sending capability is added.

**Bounded source approval for candidate03 with schema v3.** The specific candidate02 P2 is cured by source reasoning, with no further issue found in this narrow delta. The earlier assessment of savepoint atomicity, revision/replay identity, waiting and deadline preservation, separate answer/correction debt, tenant isolation and honest storage limits continues to apply. Actual database mismatch probes, including Boolean/number and precision-sensitive concerns, remain execution evidence to inspect; source approval does not claim they have passed. This is not an authorized appeal facade, completed escalation integration, full-system or landing approval.
