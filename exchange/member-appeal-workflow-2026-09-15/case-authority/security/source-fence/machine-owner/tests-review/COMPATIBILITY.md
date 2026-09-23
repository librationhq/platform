# Independent recovery-test compatibility review

T0/off-cliff, source-only. I authored none of this recovery implementation, test suite, or fixture. **No material compatibility defect found in the inspected boundaries; bounded source approval for the prepared seven-method suite.** This is not execution readiness or a runtime pass.

Exact subjects:

```text
b590afa08c8a0fd5a67304053376312026013e18eb8825e5a92ff1beaafb9c6b  tests/test_worker_recovery_independent.py
af225aa554fa321ab5f5443ae7fde7c2a9f01f65a49f4b785c01e7d1d9c323e6  tests/fixture.sql
477151551aba1e15f7e1c16ab7f437aba11c7e4119fcdb3aa1c5be630664c8e7  tests/PREPARATION.json
142679e395d8bf64ed143bb700d565f11c96df1872aa158d62d79922fe408473  candidate01/worker.py
```

Paths above are relative to this `machine-owner/` packet. I read the complete test, fixture and README; the five selected worker definitions, constant, walk advance and relevant statespec action; the named owner/fence/privilege and fixture-trigger dependencies. Static stdlib checks found all 22 input and three artifact hashes/sizes exact. All seven function/constant AST-source digests match PREPARATION. The first 132 schema files match their pinned manifest hashes; its old final fixture is correctly excluded and this fixture makes the proposed setup count 133. Hash agreement does not imply a new full semantic review of all 132 schemas.

The extraction supplies actual tenancy, fence, psycopg and statespec objects, whose identities the tests assert. Postponed annotations avoid an unnecessary `Understanding` import. Continuation tripwires are counted and must remain untouched; their deliberate omission cannot qualify the provider, prompt, route or draft paths.

Fixture assumptions align with the inspected guards: 0116 supplies ordinary `spine_app` source/sequence/function rights and no RLS bypass; the fixture adds only explicit fence locking/entry privileges. Card updates invoke the isolated source-witness trigger without granting the application witness DML. Queue reports include mandatory normal intake priority, use the lawful null-receipt/null-overflow branch, and retain actual origin/ancestry guards. Event-only fixtures use the allowed null fold-origin path and do not claim a verified fold. The deferred fault is limited by exact application name, card, synthetic tenant and transition; it checks visible triaged state and existing completion before refusing commit. The actual owner restores LOCAL tenant context through that deferred check.

The schedules are non-vacuous: the exclusion test observes the real blocking PID and source-entry query, removes the sole staged completion before release, then requires false/no advance. The compatibility test requires committed recovery while another shared unit remains INTRANS. The commit-fault test requires zero success counters, exact failure text, unchanged rows, then a successful actual queue retry. Jobs own their connections; finite database timeouts, named cancellation and joins run before observer/connection cleanup. The real-connect observer delegates the captured actual connect function and verifies closed checkouts.

No target imports, SQL, services or tests ran. Dependency availability, final extraction instrument, overall timeout/cleanup, and actual PostgreSQL results remain required. Completion authenticity, retention/publication races, input-refusal matrices, close-after-commit ambiguity, waiting-clock operation, full worker/provider/fold/proof behavior and landing acceptance remain explicitly outside this review.
