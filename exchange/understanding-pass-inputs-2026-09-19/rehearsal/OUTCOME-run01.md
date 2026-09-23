# Capture run01 — independent setup-failure audit

**Setup failed before child launch. Zero test methods ran.** This is neither a capture-test pass nor a failed capture assertion. The ten prepared methods remain unqualified. My prior static reviews missed the fixture's required `intake_priority` value; the actual result corrects that readiness assumption without weakening the schema.

T0/off-cliff audit of saved evidence only. No rerun, target import, SQL, Docker or source edit was performed.

| Saved/input artifact | SHA-256 |
|---|---|
| `run01/parent-results.json` | `2b331362daf2fe551c9c972c2c462a8f9dee2a67b45e249c618bb2aba0d56cff` |
| Enabled `run_db-v3.py` | `a0ef7c62a352ef47dc394f85947c0fb76d3764c06d5eb4f7a28c9cd5c4477752` |
| `SELECTION-v3.json` | `4264fd04fca7564f1327c09845f4e8953d818d2c02d823137faa9941b06198d4` |
| Failed pre-version fixture | `02da8bc439545d6462de9a11f9a8059c3128de0b8b0db5ffb3b90ff53120a80b` |

The enabled successor preserves every launcher function/class AST; its selection changes only the enabled flag, two exact accepted review references and unmet-prerequisite text. Its recorded ten-module selection still names prompts `3c8968ea…`, tests `f57b9594…` and the same runtime. I rehashed all 131 applied SQL files, ten selected module files and both required reviews, and verified their recorded identities and SQL order.

The first 131 of 134 SQL applications succeeded. Application 132 is the pre-version fixture, before the case-access version schema and final fixture. Its actual `psql` command returned 3 with `null value in column "intake_priority" of relation "reports" violates not-null constraint`. The failed row is the intended fictional legacy report. Migration `0014_triage_read_paths.sql:54` already makes that column NOT NULL; the fixture INSERT omits it. The source-write entry succeeded before the report INSERT failed. Its transaction was not committed. The fixture needs lawful required values; this is not evidence to relax the constraint or manufacture a source witness.

Saved cleanup is complete: container `e5e50803389e2139b410c3979e576ebb9bbf55e791db5c0a81dc26d105d50c77`, owner label `8825e0715b29471abc2e926f80e4fd67`, was inspected with the exact cached image and loopback port 9868, 1 GiB/2 CPU/256 PID limits and no host bind. The matching `rm -f -v` returned 0, followed by an empty exact-name listing. The 145 recorded commands show three initial readiness refusals, later readiness, 131 successful SQL applications and the one fixture failure. No other SQL application failed.

Parent elapsed time was 19.232 seconds; input drift and interruptions are empty, cache creation is false, and owned-container absence is true. Both `child_spawned` and `child_reaped` are false because no child existed. There is no child-results, test transcript or child terminal file; the saved output hashes are null. Consequently this run supplies no subject-import, native-image, ordinary-role, concurrency or test-execution evidence. Preserve run01 unchanged and review the exact fixture successor before a fresh bounded run.
