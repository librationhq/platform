# Tenant transaction ordinary regression coverage — 2026-09-15

T0/off-cliff exchange candidate. Adds only the proposed ordinary test module
`packages/spine/tests/test_tenant_transaction.py`. The helper and all 42 files
in the frozen foundation packet remain unchanged. No product/canon source,
production migration/grant, gate runner, API, worker or parked package was
edited. This is maker evidence awaiting independent review and reserved
integration; it is not a full oracle or landing approval.

## Change and baseline

The previous 29-method harness required `SUBJECT_PATH` and `TEST_DSN` at import.
`discovery.json` preserves an actual import without those variables: the
previous harness raises `KeyError('SUBJECT_PATH')`. It was explicitly a packet
harness, so this is the remaining integration gap, not a newly discovered claim
that its original focused tests failed.

The new module imports `packages.spine.tenancy` and `db_util` normally, starts
the normal database lifecycle in `setUpClass`, and registers class cleanup
before startup. Import itself performs no database work. Ordinary unittest
discovery with both private variables absent finds exactly the same **29
unique methods**, with no discovery errors or imported TestCase duplication.
`adaptation.patch` exposes the conversion from the preserved prior harness.
After the connection-DSN projection, 28 method ASTs are unchanged; the final
method additionally verifies `current_user = session_user = spine_app`.

The fixture uses the existing `spine_app` role from migration 0116. Only inside
the disposable database it gives that role a fictional login and access to the
new test-only schema/relation. Existing production grants remain untouched.
Two fictional campuses and a FORCE-RLS notes relation retain the original
commit/rollback witnesses; a deferred test constraint checks tenant visibility
at COMMIT and provides an explicit rejected-commit case. These are test objects,
not new platform schema. Every test connects as the actual app login, which is
NOSUPERUSER/NOBYPASSRLS and does not own the relation.

## Actual run and reproduction

`candidate01/`: **29/29 passed**, no errors/failures/skips, through ordinary
unittest discovery and the actual `db_util.start_db/stop_db` lifecycle. The
selected profile applied all **127 historical platform migrations** on
PostgreSQL 18.6. Test output reports 15.934s; the bounded runner including its
final verification reports 16.014s. All 270 recorded inputs remained unchanged.
The app-login/direct A → B → A sequence used one actual backend PID; the
max-size-one psycopg client-pool sequence also reused one actual backend PID.

This preserves ambient/wrong-owner/isolation refusal, same-tenant savepoints,
RLS cross-tenant write refusal, independent commits after rollback, body/SQL/
BaseException failure cleanup, deferred tenant context and rejected COMMIT
cleanup. The earlier foundation minimal-schema 29 pass remains intact; this
new run adds full selected schema compatibility and ordinary lifecycle/discovery.
No fixture assumption failed in this run.

The local runner uses the finite server54 manifest, explicit historical-input
aliases and the frozen helper. Candidate mappings take precedence over old
logical-file aliases. Its local-only wrapper adds no-pull/resource/ownership
checks to the existing db_util command interface and waits on main-server TCP.
Worker4318 / localhost9819 was absent before use, created from the existing pinned
PG18 image with 1GiB / 2CPU / 256PIDs and its owner label, and removed with volumes
after label verification. Final evidence records it absent.

From the repository root, with authorization for that absent owned fixture:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/tenant-transaction-gate-coverage-2026-09-15/discovery.py
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/tenant-transaction-gate-coverage-2026-09-15/run.py --output exchange/tenant-transaction-gate-coverage-2026-09-15/fresh-review-run
```

The output directory must be new. The test source also supports the normal
unittest/db_util environment after the proposed file and helper are integrated;
there is no test-specific environment-variable requirement. No packages were
installed. `dependency-evidence.json` records that the declared/CI-installed
procrastinate 3.9.0 already requires `psycopg[pool]`; the actual local pool version
was 3.3.1. This records the existing dependency path, not a new dependency pin.

## Frozen bindings and limits

- New test: `ba944832936e6956b56b6504b1b69d7425e460341c87f0396a3aa238cb9200c6`
- One-new-file patch: `5b2472627ce2a7826a10cee89ab05eecd9f166831065609a9e6db93f183939ad`
- Adaptation diff: `c78d62924ae9eddbd798e143b7866f8c7835f2ae386f93989b13aabfb31aebd7`
- Manifest: `2b76d4d5d4011e5b0a21928f45009a2b41629d2655e72dab8f9b79ab9ed70c50`
- Actual run: `6ced076fa96c3595e1ad91d64a93206cc89c7f04a1e82ac0bd2f47edb5dad738`
- Unchanged helper: `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`

The one-file patch reconstructs the exact source in an owned disposable copy;
compilation, method mapping and frozen-foundation preservation passed. This
supplies the proposed ordinary regression integration left open by the
foundation. It does not certify other API/worker families, the independent
API/session successor, migration-renumbering deployment, real server transaction
pooling or pool-reset behavior. A client pool remains a different mechanism.
Full §7.2 migration, the strict wire/event P0, provider/connection-loss ordering,
independent reviews and the full oracle remain separate. No new product copy
or runtime diagnostic is introduced. Work stops at this frozen test candidate.
