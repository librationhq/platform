# Independent initial API refusal — preserved before successor

T0/off-cliff, report-only. I authored none of the scoped tenant/session API runtime. No current peer review was read. This record binds the six exact sources in baseline-sources.json; later edits are successors, never retroactive cures of this record.

**P2: the outer tenant COMMIT bypasses the existing named-constraint HTTP mapping.** A legally committed closed_not_campus card, discharged audience, and resting draft admit approval preparation. Final approval reaches the existing deferred card_hold_i5 constraint at the tenant owner's COMMIT. The database rolls back correctly, but that COMMIT is outside _notice_review_or_act's try/except, so the HTTP response is500 instead of the existing409 refusal.

The independently authored actual-PG probe uses ordinary fixture SQL to establish the valid resting state, then actual FastAPI review/final paths through one max-size1 spine_app pool. No fake constraint or raised exception supplies the failure. A passive wrapper records the real CheckViolation/23514, constraint card_hold_i5. Final response:500 Internal Server Error; approval rows/events:0; original terminal base preserved; both context GUCs empty and connection IDLE. A subsequent rejection of the same draft succeeds200 and records one rejection event. This is an API/error-truth regression, not a failed rollback or unsafe committed approval.

The second independently authored method passes: an owned tenant unit survives a real DivisionByZero rollback in a domain savepoint (including a SESSION-marker assignment rolled back with that savepoint), commits its surviving card, reuses the same restricted backend across A→B→A, hides A's card in B, refuses a bare matching LOCAL transaction as ownership, and admits the next proper owner.

Actual run:2 methods,1 pass,1 failure,0 errors/skips;16.243 seconds unittest/16.287 outer. Python3.12.14, pinned PG18, fictional historical127 component, worker4317/loopback9818,1GiB/2CPU/256PIDs, no pull, label-checked cleanup. All276 inputs unchanged and owned fixture removed. A client pool is not a transaction proxy. This does not qualify every foundation boundary or all API paths.

A successor should wrap the actual tenant unit's COMMIT in the existing narrow named-constraint mapping, preserving rollback and unrelated error visibility. No new policy or wording is needed. The helper's measured RLS/cleanup behavior is preserved as a passing control, not a blanket foundation approval.

Bindings:
- baseline-sources.json: `872510abdce685e21f847c9cec9138653cd1da23c97d83e80f1cb005e52321c3`.
- probes.py: `84f698985f90ddd73d42647c2924b8a3ab65d49046afacd56558bb1f850ba960`.
- run.py: `dc4107409e9b18bd1338f6bbde40c9909a8c102f04993241874ccc91c2864c39`.
- run_env.py: `b1e7ddb5632f8ba42c85a50096773d5f1519fd23839f959d4271575251115e84`.
- baseline01/results.json: `f2f94308ba65d205d88371b9c8ac7300a42d62af48e48184b2412c6c227939b4`.
- baseline01/tests.txt: `f73589d60b8650ea5234cab5b57ecc8965a49f20f1e7ef8d5401b9c0f4d7b289`.
- baseline01/inputs.json: `778130526b23d483fedd3bee4722337af382015a31e22ce90052122977ff296f`.

Initial console_api.py: `037ac69071b8ed891177e3a67502837fc6c276f902c8873dd8edffd925368183`. Foundation helper: `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`.

INITIAL API INTEGRATION: NOT SAFE TO LAND
