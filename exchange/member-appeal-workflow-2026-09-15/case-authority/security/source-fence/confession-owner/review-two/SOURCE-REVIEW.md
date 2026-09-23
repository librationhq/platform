# Confession owner integration: bounded source approval

T0/off-cliff independent review of the frozen prospective sources. I built none of the implementation or intended tests. Read the complete changed functions, exact patches, README and source selections, plus the named transaction, identity, fence, active-card and freeze contracts. No application imports, tests, SQL, HTTP or services ran.

**Disposition: approve this bounded source preparation.** No unresolved concrete defect was found in the frozen delta. This is not runtime, production, full-workflow or landing approval.

The read-time draft findings remain in `DRAFT-FINDING.md`. The selected shared `TenantContextError` now bypasses confession domain translation; the explicit active-card backend wrapper also propagates unchanged when its direct cause is `psycopg.Error`. The combined console applies those same narrow exclusions to the instruction renderer's 422 branch. Ordinary missing/terminal-card refusals still reach 409, and ordinary renderer content refusals still reauthenticate before 422. Actual auth errors, prefix failures and owner exit remain outside these domain handlers. This is a review of the identified paths, not universal backend-wrapper classification.

The HTTP callback closes over the actual cookie and invokes the real same-connection operator guard. It is required, not a boolean permission argument or a default bypass. Notify imports no API authentication module. The correction's sealed actor still supplies approval; the current caller supplies the response's authorization witness. No case permission or §11-A39 policy is invented.

The clean autocommit checkout retains the process mutex, its inside-mutex IDLE check, session lease and checked unlock. UUID normalization precedes lease-key construction. Four separately owned phases acquire source X before operator SHARE and downstream source/lineage/parent locks. Structural, freeze and duplicate-arm checks repeat per phase. A domain failure rolls back the inner body before reauthentication; success checks the cookie and future expiry after all body work. The HTTP naive-expiry predicate now uses the existing 422 response.

C1c still seats expiry and appends the outbox item atomically. Its immutable response fields are read before commit, removing the old post-arm database lookup. Later-phase rollback does not erase earlier snapshots or approved unarmed notices; phase-specific freeze messages acknowledge them. Owner cleanup/deferred commit and lease unlock can subsequently wait or fail. No commit-time clock guarantee, delivery claim, bounded wait, collision-free advisory namespace, or system-wide deadlock closure is established. Mixed old/new noncanonical lease keys and other callers remain unqualified.

Independent mechanical comparisons found both supplied patches exact. Only the two intended notify orchestration functions change, plus six added helpers/types; only the confession and instruction endpoints change among console definitions. Removing precisely the two new instruction exclusions restores its predecessor AST. Eighteen named source bindings and five artifacts match. The inventory-only `store/fold.py` binding was deliberately not reread or rehashed under the carried R3 restriction; no independent whole-caller census is claimed.

The typed-tenancy review is separately recorded at `tenant-context-errors/review-two/SOURCE-REVIEW.md` (`ef6cfa5a45517960ab18cc2c2aac136cdf42d7f75f3e0d06875beb9926994449`). Actual import/privilege closure, concurrency, transient guard failures, expired-cookie/expiry waits and partial-commit behavior still require independent runtime evidence. Prior parent tests do not qualify these successors.

Frozen SHA-256 bindings:

- `confession.py`: `5dad93d71ac9f8ad0d201338c385511c29f2bba10717a9dd8fbeee83b70b9982`
- `console_api.py`: `a024a5d10326c0f5215a9f944847bdf593eff441dde4a900e49e330aaf9916fc`
- `confession.py.patch`: `3daffed9673e02417050414ccb9c50abf9ca05044485bbf885211816d4b0632a`
- `console_api.py.patch`: `7b307501191900d7640de69081ae5791191087b4b0083908e36da865f600ef72`
- `README.md`: `4c93dfc22a480ceb25c6a0f5eb8cefbf4ab009734a61a3dd5d5dcbd1792e4e28`
- `SOURCE-BINDINGS.json`: `0ae543367efa2f3954c7769e05402bd2373df8289e30ff49c4f5f15bae5f0d59`
- Selected tenancy: `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc`
