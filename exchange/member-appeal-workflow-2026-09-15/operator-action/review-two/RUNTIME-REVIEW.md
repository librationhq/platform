# Operator-action final runtime readiness

T0/off-cliff, independent review. I authored none of the implementation, test module or fixture. I read the complete final manifest, all 13 independent test methods and helpers, and the complete fictional SQL fixture. No runtime, database, Docker, API or browser was executed by this reviewer.

**Approved for the single bounded fictional PostgreSQL rehearsal. No execution-readiness blocker found.** This supplements the preserved draft review and candidate02 source-cure approval; it does not revive candidate01's rejected compatibility behavior.

All 15 bound file hashes match. The ten exact import paths and three SQL inputs are present in the bound set. The SQL is the reviewed historical 0001/0092 pair plus fictional role grants, not current full migrations. Replacing only the final runner's manifest digest with its previous placeholder reproduces the fully read draft hash `c9fafe8a57d6efcc8395a02115f657dab3686e92621e43201deb12df1520a1fc`. Therefore the disposal, environment, baseline-observation and exact-count/zero-skip mechanics are unchanged. Source inspection independently counted 13 methods, matching `expected_tests`.

The suite exercises current directory identity without committing caller work; flat credential refusals; transaction ownership/RLS; valid brace-spelled tenant compatibility; both operator-disable race orders; observed wall-clock token expiry during a PostgreSQL-confirmed lock wait; successful savepoint release, rollback/reacquisition and independent-operator progress; propagated lock-timeout errors; HMAC/TTL/expiry and session-versus-flow behavior; and real in-process login/whoami/logout routes. Copied-token validity after logout is explicitly tested as the retained stateless limit. Test-owned connections have bounded lock/statement waits and joined/cancelled threads. These are controlled schedules, not stress qualification.

The tenant UUID contains only digits, so `TENANT.upper()` is vacuous: this run cannot establish tenant letter-case coverage. The brace case is non-vacuous, and the test also uppercases its generated operator UUID. Key rotation during a wait is **not tested by these 13 methods**. The final verifier's reread of the signing key remains a source-reviewed property. That gap does not block running the described finite suite, but results must not claim that race was runtime-qualified.

The fixture role is NOSUPERUSER/NOBYPASSRLS with directory/tenant SELECT and UPDATE only on display metadata to permit row locking. It grants neither active-state nor key/password changes and makes no production grant claim. ASGI TestClient requests remain in-process; OIDC configuration is unconfigured in the replaced child environment and no provider is contacted. Separate predecessor observations use the exact captured module and fictional signing key; they are not candidate passes or evidence of attacker-forged authentication.

Worker 4337 is loopback-only at port 9838, with exact cached image/no pull, a 120-second child cap and 360-second parent main-work bound. Recorded cancellation, TERM/KILL/reaping, guarded final hashes and labelled worker/scratch cleanup retain the reviewed design. Actual pass counts, loaded-module closure, observations and disposal remain evidence to inspect after execution. This is identity/storage-seam readiness, not case authorization, durable logout revocation, IdP qualification, full appeal integration or landing acceptance.

| Frozen input | SHA-256 |
| --- | --- |
| Manifest | `de661388f28969e57b0ae2c827be235ccbbbc5ea91410bf46eb3457b2ae593af` |
| Runner | `33c675dee3234dfb7b56f26c7bddd855ccb233a31c4b7ca0e92ee61fce98726c` |
| Independent tests | `7dac9ac0a8c1a6a6471478ee967a5cefeabc3b42b100f0b82eca94b03f24a8f7` |
| Fictional fixture | `704b37fe5d546866d664424d74ec5458265f8bd4c25de636b7aa8214f1c761a5` |
| Candidate02 session | `c28cf87748ad0b3a33791a39c46d4b9fa3dfc430d1260d668990f3c6d995c0e3` |
| Captured predecessor session | `afbc7c54e9d229352571674b3eaa201240bc24972a76f3efe485553068d60c56` |
