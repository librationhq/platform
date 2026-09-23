# Regression scenarios written before the store subject

T0 preparation for a prospective T2, fictional-only durable registry. No tests
have run. This suite must use actual PostgreSQL transactions and separate
ordinary login roles, not a simulated registry or a `verified=True` input.

1. Missing scope/head, unavailable production issuer and production current-use
   refuse. A synthetic scope's exact candidate/envelope/evidence survives a
   real publication and locked read, with distinct candidate/auth/config epochs.
2. Withdraw and republish the same signed generation: authorization epochs grow,
   history survives, and an earlier receipt is never current by ABA equality.
3. Replacement configuration increments its own epoch; stale expected epochs,
   mutation/deletion/truncation/reset and a transition without its head refuse.
4. Ordinary reader cannot issue, update, grant itself scope or reset routing
   revision. An issuer of another scope cannot publish into this scope; a
   tenant mismatch and an ambient transaction fail actual owner admission.
5. A genuine newer route INSERT, exact-step precedence and a wildcard change
   invalidate mismatching configuration without selecting a fallback. Existing
   route immutability remains enforced.
6. Actual reader-first and withdrawal-first schedules identify real PostgreSQL
   blockers; current state is observed according to committed ordering.
7. Routing INSERT held before current read produces NOWAIT; reader first blocks
   the actual INSERT until owner close. Record the actual blocker PID/query.
8. A held global head causes NOWAIT through the whole tenant owner. Another
   owner can immediately reacquire the tenant fence afterward; no inner retry.
9. Expiry is evaluated after an actual source-fence wait, not transaction-start
   time. Future not-before and an expired qualification refuse as well.
10. Actual SQL insert/commit faults roll back configuration/qualification/head
    and transitions together; exact bytes remain unchanged. Malformed stored
    candidate bytes or wrong structural bindings refuse current reads.

The scope row is privileged test setup bound to a synthetic tenant and an
ordinary fictional issuer login. It never claims a verified signature, quality
floor, real provider identity, production issuer, attempt, health or run result.
