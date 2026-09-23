# Independent pipeline-test compatibility review

T0/off-cliff; source-only. I authored `pipeline-tests/DESIGN.md`, but neither these tests/fixture nor the root implementation. **Bounded source compatibility approval: no material mismatch found in the inspected test, extraction and SQL boundaries.** The unread contracts/Pydantic closure remains a prerequisite, not a qualified dependency or authorization to execute.

Exact subjects, relative to `machine-owner/`:

```text
2a2490dbcef2772e96be8cf44969fe02caa5594d5959fd4ff057aea20511af25  pipeline-tests/test_pipeline_owner_independent.py
afd9fae80f6aa069a832d4a29fa38ba7b9ef14ad42c41071fb1cc6f315baae11  pipeline-tests/fixture.sql
038aa2afffc2284f035c8beb96be5f4cf518b0a2befd3d7c174d1f82542e74f4  pipeline-tests/PREPARATION.json
d689c83f7755dfb2933287421a6637d8f34354df8b82d5d5fc648a3166c49f76  pipeline-candidate01/pipeline.py
```

I read the complete test, fixture, README and manifest; reused the already-read exact pipeline/tenancy/fence and selected schema boundaries; inspected the actual runs persistence, hash/withholding behavior and reference-reservation trigger relevant here. Static stdlib checks confirm three artifacts, nine selected inputs and 132 schema digests, exact schema ordering/excluded predecessor fixture, all nine extraction spans including decorators, and the seven-method inventory. No target imports or semantic review of contracts.py occurred.

The selected extraction needs only the eight actual helpers and `_MAY_START`; its contextmanager decorators and actual globals are explicitly required. Tests assert identity of the actual owner, fence, psycopg and selected `record_step`. They do not substitute parsing, SQL or lease results. The raw-string fixture targets actual contract validation's `invalid_output` path, not JSON decoding or valid model judgment; its real contract/import compatibility remains pending.

The ordinary role matches historical 0116, including source/staging/sequence privileges, with explicit additional fence access and no superuser/RLS bypass. Real report-origin/reservation and source-witness triggers remain active. Report fixtures include required intake priority and lawful null-receipt provenance. Selected AI-run reservation uses the existing insert privilege; witness DML belongs to its isolated trigger owner. This is the declared broad test profile, not deployment least privilege.

Deferred faults are scoped by exact card, application name and synthetic tenant. NULL-safe predicates establish the intended state or run/staging pair before distinct `PZ101`–`PZ104` refusals; `PZ100` cannot satisfy the tests. State and earlier sentinel rows are checked after rollback. Best-effort coverage first requires the exact direct `PZ104` before observing suppression, avoiding an unknown failure being mistaken for that branch.

Each source-entry schedule observes the real blocker PID and entry query, and checks no visible writes before release. The start schedule changes the card under the blocker and verifies the later CAS preserves it. Lease checks use the actual `understand:tenant:card` key and immediately release successful competing acquisitions. The callback checks no checkout has opened and obtains real exclusive admission independently. Threads own bounded connections; named cancellation/joins precede observer cleanup. The connect observer delegates the captured real function.

No tests, SQL, services or imports ran. Final runtime/extraction readiness, actual provider-wait placement, full failure-catch orchestration, timing, lease-loss/multiworker behavior, proof/fold and full-pipeline acceptance remain unestablished. Prior results are not promoted to this packet.
