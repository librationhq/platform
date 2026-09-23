# Quarantine tenant unit — 2026-09-15

Frozen exchange-only maker candidate; **not ready for adoption on the existing application role**. The transaction change has an unresolved inherited permission prerequisite. No approval, landing, current migration qualification, or platform-completion claim is made.

T0, off-cliff fictional local preparation under the root agent's bounded assignment. Product/canon/Git, parked campaign packages, providers, privileged real environments and full oracle were not changed or advanced.

## Exact delta

Base: `exchange/dispatch-session-integration-2026-09-15/source-manifest.json`, SHA256 `b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11`.

Two targets only:

- `packages/spine/api/console_api.py`: only `_quarantine_review_or_act` changes. The operation uses `tenant_connection`; its reauthorization callback uses `_require_operator_in_transaction` on that existing connection. The redundant outer `conn.transaction()` is removed. The quarantine review helper's transaction and the intake/receipt savepoint remain. Existing 404/409 mappings enclose owner exit and COMMIT. Function signature, string literals and every other top-level AST remain unchanged.
- `packages/spine/tests/test_quarantine_transactions.py`: six ordinary regression methods, explicit real `db_util.start_db()` lifecycle, module-qualified fixture reuse and no imported TestCase duplicate. The maker wrote these methods; existing quarantine fixture methods remain unchanged.

`source-manifest.json` selects 62 files: the base61 with this API replacement and one new test. `candidate.patch` is the exact two-target patch. Reconstruction with `patch --batch --fuzz=0 -p1` had no offset or fuzz, and both outputs match their candidate hashes. All 59 selected Python sources compile. `source-verification.json` records these limited checks.

## Actual evidence, separated by privilege basis

The commands use `/private/tmp/libration-r6-py312-olh27u7l/bin/python` and the scripts here. Every database run used exclusively owned worker4317, loopback9818, cached PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, no pull, 1GiB/2CPU/256PIDs, and label-checked removal with volumes. All captures report unchanged source inputs and the owned worker absent afterward. The schema basis is the named historical127 fixture, not the current migration chain.

| Capture / command arguments | Actual result | Meaning |
|---|---|---|
| `run.py --baseline --output …/baseline01` | 1 method, 1 failure, 0 errors/skips; 15.656s; 281 inputs unchanged | On unchanged base, the regression's ownership assertion at `locked_quarantine_review` produces 409 instead of required200. This is a test-instrumented owner-invariant failure, not a claim that ordinary old production preparation previously returned that409 or timed out. |
| `run.py --candidate --compat --output …/candidate01` | 34 methods; 5 failure records across4 methods; 0 errors/skips; 57.830s; 282 inputs unchanged | All23 existing review and5 privacy methods pass. Of6 new application-role pool methods,2 pass and4 fail before their intended later assertions because a real backlog drain lacks DELETE permission. No aggregate green is claimed. |
| `diagnostic_run.py --candidate --output …/diagnostic01` | 1 method fails; 16.174s; 282 inputs unchanged | Captures the actual performer exception:42501 on the normal overflow DELETE and then42501 on its quarantine fallback DELETE. |
| `grant_dependency_run.py --output …/inherited-grant01` | 1 negative-control method passes; 16.242s; 282 inputs unchanged | Unchanged base API, actual application role, actual backlog re-admission returns500/42501 and rolls back. Passing assertions establish the defect; they do not establish a working flow. |
| `hypothetical_grant_run.py --candidate --output …/hypothetical-grant01` | Unchanged6 methods pass; 18.794s; 282 inputs unchanged | **Hypothetical modified-privilege diagnostic only:** the disposable fixture receives table-specific `GRANT DELETE ON spine.intake_overflow TO spine_app`. No grant is in the candidate or proposed migration. This result does not qualify the current role or authorize the grant. |

The runs overlap and are not summed as unique coverage. Each directory retains `tests.txt`, `results.json`, `inputs.json`, and the runtime source map.

On the unmodified privilege basis, the new actual-wait method exercises all five existing waits (quarantine, operator, campus, channel and literal) with actual signed-cookie expiry. Its extra row-wait matrix covers prepare/final × expired/disabled/current sessions:401/401/200, with no request mutations on refused paths. The owner-exit method demonstrates409, complete rollback and a lawful200 retry. Each passing new method verifies one actual `spine_app` backend, non-superuser/non-bypass role, idle transaction state and empty tenant/owner context at pool return.

Only the separately labeled modified-privilege run reaches the remaining new backlog assertions: prepare has no effects; admitted result and exact private receipt are verified; an older queue row really drains; overflow retains its existing no-reversal-event contract; receipt failure rolls back the drain. Actual division-by-zero22012 is observed before savepoint rollback; the fresh authentication call sees `INTRANS`, not an aborted transaction. Valid sessions retain500, expired sessions receive401, and subsequent current attempts succeed. Actual deferred23514/`fictional_quarantine_deferred` occurs at owner COMMIT with tenant context still present, leaves the full before-state intact, and retries lawfully after removal of the fixture-only failure trigger.

`structural_probe.py` ran only the existing lifecycle method on the new test file. `discovery_probe.py` used the actual loader on the three named quarantine test modules:23+6+5 =34 unique methods, no imported duplicates; the existing collection method passed on those finite paths. The old privacy module's delegated setup was not qualified against the lifecycle method. No checker source or acceptance threshold was edited, and no full scanner/oracle was run.

## Material prerequisite and limits

See `GRANT-PREREQUISITE.md`. Historical0116 deliberately denies DELETE across `spine`; the queue's established performers consume `spine.intake_overflow`. This is an inherited safeguard/performer mismatch. Both base and successor return500 with queued work present under the existing app role. A cure needs its own reviewed authority and scope; the diagnostic grant is not that cure.

The client-side one-slot pool is not an actual server transaction proxy. `SET ROLE spine_app` establishes runtime permission/RLS semantics, not deployment credentials or a real app-login configuration. The candidate does not migrate other console/worker units, qualify the full application, modify queue policy or recipient copy, seal events, or prove provider behavior. The supported quorum, human authority, exact review binding and queue ordering were preserved, not expanded.

Maker: delegated `/root/quarantine_tenant_unit`. The maker authored the API function delta, new tests and local probes and cannot independently approve them. Existing fixture coverage is reused transparently; no reviewer-authored new probe was adopted.

Next action: root evaluates the documented overflow-consumption prerequisite and its reserved-safeguard implications, then integrates any separately reviewed cure and reruns these unchanged regressions on the actual intended privilege basis. Independent reviews of the resulting exact delta and full required verification remain owed. This packet stops explicitly at that boundary.
