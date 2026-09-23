# Ratification query rehearsal

The corrected SQL-only rehearsal completed: 28 assertions, all 13 expected
markers in order, psql exit 0, empty stderr and input-drift list, and labelled
worker 4345 removed. Root consumed execution session 26005 through exit 0.
Elapsed time was 15.680229 seconds. The 133 setup files exactly match the
132 selected schemas plus the new fictional fixture.

This exercises candidate02's actual two SQL statements, extracted without
importing or executing its Python. It covers retained pending/nonpublished
ratifications, exact-origin publication, newest-sequence identity, queue
accounting and filtering before LIMIT10, a later serial source change, and
ordinary restricted-role tenant isolation without staging-payload/quarantine
read access. It does not qualify the real application role or Python owner.

Two observations remain defects/limits, not safety cures: removing raw staging
or moving its card association can erase discoverability and expose an older
claim. Retained quarantine never becomes permission to fall back merely through
reconciliation or quarantine-row deletion. Historical completeness, participating
publishers, concurrency, whole-worker behavior and operational performance remain
unestablished. The separate Python rollback/concurrency tests remain unrun.

All attempts are preserved. sqltest01 stopped at sandbox Docker-socket denial,
before allocation or SQL; its absence flag means it created no owned worker, not
that its denied inspection observed the daemon. The standard approval mechanism
permitted the bounded Docker operation. sqltest02 applied the 133 files and
passed four marker groups, then rejected the fixture's bare reconciled_at update
under migration0101's three-field attribution constraint. Its container was
removed. The v2 fixture adds only fictional reconciled_by/reconciled_reason;
queries, assertions, guards and schema order remain unchanged. Independent
READINESS-v2 preceded sqltest03. There was no automatic approval rejection.

Exact successful artifacts:

- Runner run_sql02.py: c54fe7fd1916e9ac5fd98f4090aa133666e85257ee2bc5d83185d00c7d79c390
- SQL-BOUND-FILES-v2.json: a87ca8f1672bcefbf38826d41bdd891b52b1c95ad4dc7a614008603d3d2fc30c
- sqltest03/results.json: c1b8dfe58e242d9379e4545ac3dc2e98ea869ed5d08e4283c64db01c14e46732
- sqltest03/tests.stdout.txt: 2bd053b780e0ae6306535780c02cba8b8ef49ff64572636cbcfc424b15405a55
- sqltest03/tests.stderr.txt: empty, SHA256 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

The cached image ran with network none, no host ports or host bind mounts, and no
application imports, dependency repair, provider, deployment or landing action.
All product/canon/Git and parked-package boundaries remain unchanged.
