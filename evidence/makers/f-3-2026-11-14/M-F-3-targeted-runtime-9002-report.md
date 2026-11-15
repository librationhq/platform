*Saved verbatim from the report of maker 9002 on F-3; nothing below this line is added or removed.*

# F-3 maker targeted runtime addendum

Source pin: `source-sha256-v3.json` in this evidence directory; all ten SHA256 values were checked against the current source bytes after the runs. Base commit `a7da1b34d8b838444af227059b50637d62a519a5`; branch `codex/f-9002-campus-roles`. No source edit, commit, push, or PR followed these tests.

## Successful targeted runs

Each command used the listed interpreter with `-B -P -m unittest packages.spine.tests.<module>`, `PYTHONPATH=.` and the indicated `SPINE_TEST_WORKER`, in the F-3 clone. The two workers ran the same module concurrently, with only one module at a time per worker. `runs/targeted.jsonl` records the full command, interpreter path, UTC start/end, exit code, actual summary, and raw log path for every attempt.

| Module | Python 3.12 / worker 9003 | Python 3.14 / worker 9004 |
| --- | --- | --- |
| `test_operator_roles` | exit 0; Ran 7 tests in 160.678s; OK; 18:48:56.929512Z–18:51:39.078471Z | exit 0; Ran 7 tests in 160.427s; OK; 18:48:56.934299Z–18:51:38.751996Z |
| `test_migrations` | exit 0; Ran 10 tests in 3.397s; OK; 18:53:35.588611Z–18:53:39.381222Z | exit 0; Ran 10 tests in 3.426s; OK; 18:53:35.596114Z–18:53:39.598758Z |
| `test_suite_integrity` | exit 0; Ran 6 tests in 405.998s; OK; 18:53:39.600474Z–19:00:26.549262Z | exit 0; Ran 6 tests in 418.924s; OK; 18:53:39.631801Z–19:00:39.690389Z |
| `test_fictional_register` | exit 0; Ran 13 tests in 94.112s; OK; 19:00:39.694046Z–19:02:14.424784Z | exit 0; Ran 13 tests in 94.915s; OK; 19:00:39.699298Z–19:02:15.277075Z |
| `test_pii` | exit 0; Ran 18 tests in 161.165s; OK; 19:02:15.281086Z–19:04:58.676718Z | exit 0; Ran 18 tests in 159.834s; OK; 19:02:15.296929Z–19:04:57.324245Z |
| `test_stranger` | exit 0; Ran 34 tests in 45.129s; OK; 19:04:58.679270Z–19:05:44.555133Z | exit 0; Ran 34 tests in 40.029s; OK; 19:04:58.688496Z–19:05:39.595783Z |
| `test_tenant_coherence` | exit 0; Ran 6 tests in 155.365s; OK; 19:16:21.894148Z–19:18:58.712591Z | exit 0; Ran 6 tests in 155.360s; OK; 19:16:21.904562Z–19:18:58.818891Z |
| `test_access_matrix` | exit 0; Ran 6 tests in 129.328s; OK; 19:19:11.461608Z–19:21:21.706063Z | exit 0; Ran 6 tests in 129.182s; OK; 19:19:11.472725Z–19:21:21.495601Z |
| `test_tenancy_guard` | exit 0; Ran 11 tests in 158.208s; OK; 19:21:32.918252Z–19:24:12.199980Z | exit 0; Ran 11 tests in 158.295s; OK; 19:21:32.935081Z–19:24:12.311858Z |
| `test_rls_probe` | exit 0; Ran 5 tests in 97.191s; OK; 19:24:22.849647Z–19:26:00.635364Z | exit 0; Ran 5 tests in 97.751s; OK; 19:24:22.854239Z–19:26:01.364610Z |
| `test_schema_immutability` | exit 0; Ran 6 tests in 80.112s; OK; 19:26:11.429602Z–19:27:32.185116Z | exit 0; Ran 6 tests in 78.583s; OK; 19:26:11.435545Z–19:27:30.726233Z |
| `test_migration_release` | exit 0; Ran 18 tests in 291.801s; OK; 19:27:41.961438Z–19:32:34.240828Z | exit 0; Ran 18 tests in 315.139s; OK; 19:27:41.964929Z–19:32:57.911923Z |

All 12 targeted modules passed on both interpreters (24 successful commands). The database-backed `test_pii.py` called `db_util.start_db` in its assigned worker; its passes are isolated database results. The registry test confirms the scoped seeded fields and role behavior. The known synthetic-flag ceiling and no-consumer/no-real-seating limits remain.

## Preserved environment-only attempts

The first two `test_operator_roles` attempts ran without Docker sandbox escalation. Both failed in `setUpClass` before any test ran because access to the Docker socket was denied; they do not indicate a source assertion failure. After the access issue was diagnosed, the same module passed on both assigned workers with Docker permission. The failed raw logs remain alongside the successful logs.

| Interpreter / worker | Exit | Actual summary | UTC start–end | Raw log |
| --- | ---: | --- | --- | --- |
| 3.12 / 9003 | 5 | ERROR: setUpClass (packages.spine.tests.test_operator_roles.OperatorRoles); Ran 0 tests in 0.618s; FAILED (errors=1) | 2026-11-11T18:47:50.464517Z–2026-11-11T18:47:52.791969Z | `runs/test_operator_roles-py312-20261111T184750.464094Z.log` |
| 3.14 / 9004 | 1 | ERROR: setUpClass (packages.spine.tests.test_operator_roles.OperatorRoles); Ran 0 tests in 0.677s; FAILED (errors=1) | 2026-11-11T18:47:50.491344Z–2026-11-11T18:47:52.910483Z | `runs/test_operator_roles-py314-20261111T184750.464094Z.log` |

## Remaining gates

The isolated `db/apply_harness.py` invocation belongs to the root integration run and is not claimed by this maker addendum. Independent ordinary and bypass checker findings, source integration, full gate, and landing on main remain separate decisions. No SAFE or green gate is asserted here.
