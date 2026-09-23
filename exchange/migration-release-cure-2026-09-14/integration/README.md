# Maintained migration regression candidate

14 September 2026. Prepared by `/root/migration_test_integration`; root completed
the final verification after that agent stopped with a service-side content flag.
T0/off-cliff preparation. No source, canon, index, ref or deployed database changed.

The complete three-file candidate is `candidate.patch`, SHA-256
`e339425e7b555bebf832712a09673f3a14f335f30e09ad08555785843eda25cf`.
It contains the exact v4 runner/helper and one new maintained module,
`packages/spine/tests/test_migration_release.py`, SHA-256
`f4df02c407d20eab9b08bb768e160a943af7c5b9397c17c6d20ae05f54aeba14`.
The existing `test*.py` discovery admits this module; no oracle row, threshold,
waiver, existing check or migration history is changed. V3 remains refused;
the exact recorded failure and v4 correction are explained in `../v4/README.md`.

The module uses the existing PostgreSQL image from `db_util.py`, portable
executable discovery, a unique owner-labelled networkless container, and current
on-disk migration sources. It replaces neither SQL execution nor results with
mocks. Its small psql transport supplies explicit test fault points for capture,
final-query failure and client interruption. Cleanup verifies its own container
label and targets only that identity; interrupted clients are confined to it.
There is no hard-coded historical count/base, additional package or test framework.

Root ran the complete module through ordinary unittest discovery in a finite
overlay of the three candidate files, existing `db_util.py` and 124 current SQL
files. **All 18 tests passed in 33.906 seconds**, using Python 3.12.14 on macOS
and PostgreSQL 18.6 on Linux ARM64. The suite verifies actual bootstrap/current
hashes/unchanged repeat, pending once, history/ledger refusals, rollback/retry,
lock continuity across commits, before/after-commit client death, captured bytes,
required final-query failure, explicit gate/owner DSN, lexical/settings failures,
UTF-8 and supported quoting. The 124 files include unlanded 0124; this is local
bootstrap evidence, not approval of that migration's feature or a deployment.

`v4-tests-verification.json` binds the command, runtime, exact patch and capture
`v4-tests.txt` (`8ed562a1c884fbfd7811ee35317c75c308a7ded2326d648e0ca4a95647d16aa1`).
The owned container was cleaned and the temporary overlay removed. Patch
apply-check succeeds without applying it to the actual repository.

Earlier captures remain intact. The first harness attempts exposed startup
readiness and an unavailable external `kill` executable in the ordinary image;
the corrected harness waits on TCP readiness and uses the shell builtin with
checked exit status for required interruption. Its subsequent v3 run completed
18 tests with exactly the new encoded-control regression failing. The maintained
test source is byte-identical in that v3 run and the final v4 run, although the
Python versions differ (3.14.3 then 3.12.14). Root's separate unchanged one-case
witness holds Python 3.14 constant across v3/v4 and isolates the code correction.

Two independent integrated reviews are pending. Passing this module is not a
full oracle, CI, Linux Python-host, release-host, RDS/role/network, backup/PITR,
server-crash or deployment qualification. The real full-oracle access boundary
is pending Q13; Q11/Q12 and all reserved acts remain as recorded. The ordinary
source and prior evidence are unchanged. No landing is armed by this preparation.
