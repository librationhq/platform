# Final responsibility source disposition

T0/off-cliff, independent source-only review. I read complete SQL v4 and compared it with v3. SHA-256: `27b39b8490a808a6b526b999aea827cea563aa76f88d50aa5d851d32f6dca058`.

The sole change adds the nonunique `(tenant_id, revision_staging_id)` index used by candidate04's prior-source lookup. It introduces no grant, trigger change, policy, literal or uniqueness claim; legitimate answer/correction rows sharing one source remain possible. The existing forced RLS, tenant foreign keys, append-only triggers, origins, deadline protections and latest view are unchanged.

**Bounded source approval: candidate04 Python `8b137ab2dd40ee37f40aa696a022feba2d9eb05cf480d2961f83e2f50b17a2cb` with SQL v4 above.** This completes the source disposition described in `SOURCE04-REVIEW.md`; earlier candidates, findings and cure reports remain preserved. It approves the explicit trusted-storage boundary, not authentication/case authorization, protected-reference validation, proof completion, paging, an appeal facade or landing. No candidate or SQL execution was performed. Final runtime/test bindings and execution evidence remain pending; no further investigation is needed before those arrive.
