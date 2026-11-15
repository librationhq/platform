*Saved verbatim from the report of door 9016 on F-3; nothing below this line is added or removed.*

# F-3 / REG-1 ordinary security door — 9016

**SAFE for the exact v3 F-3 candidate source and its tested fictional-campus scope.** This is an independent non-maker review. It is not a green full repository gate, CI result, landing, real-campus activation, or approval/shield consumer verdict. I edited no product or test source, ran no tests or Docker myself, and made no commit, push, pull request or board entry. The earlier `REPORT.md` remains the record of the initial static review, its corrected maker-manifest error and its then-open P2 wording advisory. This door reads the subsequent v2/v3 cures and terminal runtime evidence.

## Identity and authority

The staged candidate is exactly ten paths on branch `codex/f-9002-campus-roles`, with HEAD/base `a7da1b34d8b838444af227059b50637d62a519a5`. My final read independently hashed each path against `units/9002/evidence/source-sha256-v3.json`: **10/10 equal**. `git status --porcelain` showed exactly those ten paths staged and no unstaged product change; `git diff --cached --check` and `git diff --check` passed. The full current values are:

| Path | SHA-256 |
|---|---|
| `ARCHITECTURE_MAP.md` | `2822e691f88ee155dbccbcae9a1737974c5d8ad31beda6170d2cb3b4eb9f88b2` |
| `db/apply_harness.py` | `caa142c16d2800f707d49570a614b12f26e4d58b7d9a82a2b95d3979f7f1a728` |
| `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` | `34d10ea34aaec1e7299ddca9e8af4409d7bcc85025aab9a1c56fa07ba2bc2330` |
| `db/migrations/0135_the_campus_seats_its_roles.sql` | `ae4640eb60312d17d629765cfb270627c09b3a3d7bb4cfe2e603173d4b4feafb` |
| `exchange/CHECKER_CHANGES.md` | `c06b63911892a27f4bd6d6f5bc3596367cc024c9432cb54ab4bb968795cb547a` |
| `packages/spine/roles.py` | `e41ea868b0b973b27ed778b4b5c99176e3cca06ffb4e2e125e73818a1b6cf6aa` |
| `packages/spine/tests/test_access_matrix.py` | `76fc5f56c627c7aef57096eb41d9cea5338f2973829a8f8dddd5649f18a04519` |
| `packages/spine/tests/test_migrations.py` | `d68bf65a3a9f192a72bfc6832fddd058f68ba1f0a1f544cd59693647406df2d6` |
| `packages/spine/tests/test_operator_roles.py` | `5d5b8d89647f747e413477d0c6f8181c168fe0f41dea573a29e3e4c3ba3fa941` |
| `packages/spine/tests/test_tenant_coherence.py` | `49b2f5bae0539380bc9e154a8e7217beb61f392adc0c89405dc8d5bc68e1ce98` |

I read `units/9002/START`, the maker report, its correction and P2/register/runtime addenda, the v3 manifest, the staged source, the earlier qualification, repository `AGENTS.md`/door and relevant rulings, the historical W/6554 and W/6555 source doors, and W/6319's addendum whole. The addendum SHA-256 remains `ccfca9c0f4c2052b41ed0ff97d4047110a0450ffc99f8c175ef10cd1a2f632c9`; its A64 §15 does not remove founder-fixed real-campus shield seating. The October SAFE reports cover October source `7a5a05212a0faa17f23674e34fa5d78ae428cb0d`, not this v3 cut.

## Source behavior and adversarial checks

The 0135 migration's SQL statement token stream equals the October source after the version substitution. It creates the tenant-carrying `(tenant_id, handle)` FK into the operator directory, a four-role CHECK, campus-wide shield CHECK, one-grant uniqueness, and one shield officer/backup per tenant. The table has ENABLE and FORCE RLS with tenant-isolation policy. The enclosure trigger is BEFORE INSERT **or UPDATE**, ENABLE ALWAYS, and refuses a shield grant unless the visible tenant's `synthetic` value is TRUE; a NULL or invisible row fails closed. `spine_app` is a nonsuperuser role without BYPASSRLS in migration 0116. A cross-campus INSERT therefore meets the policy's write check, and a fifth role meets the named CHECK. The ordinary module tests the UPDATE route twice: relabeling an approver as shield officer on a non-synthetic tenant, and moving an existing shield role there. The db-apply `psql` helper checks named refusal text, so a different error does not count as an enclosure witness.

`roles.holds` and `holders` reject unknown roles and invoke `assert_session_tenant` before querying. Their query binds parameters, joins the operator directory by both tenant and handle, filters inactive seats, and answers only a literal matching zone or a campus-wide NULL grant. The seeded registry witness requires at least eight parsed rows and compares handle, display name, role and zone against the database. The v2 registry and method-name cure now state precisely those four fields; my earlier P2 “byte for byte” advisory is closed. The registered section 1 remains the same eight rows after the 0133-to-0135 substitution. No consumer of the reader is wired.

The register's complete v3 entry 55 now states the `unattended` basis, both pending independent report paths, the absence of any claimed SAFE or green gate at its writing, and a reviewed reversal through a new forward migration after landing. It describes the literal-zone behavior, no consumer or real seating, and the FOLD-ROLE-1 ceiling without claiming closure. The v2-to-v3 hash difference is only `exchange/CHECKER_CHANGES.md`; the P2 cure changed only the registry and its test. I found no register overclaim that changes this verdict. Those pending paths must be matched to the reports actually carried when a landing is prepared.

## Runtime evidence independently read

I read `runs/targeted.jsonl` **and every raw targeted log**. On Python 3.12 with worker 9003, 12 named modules ended exit 0, `OK`, totaling 140 tests. The same 12 modules ended exit 0, `OK`, totaling 140 tests on Python 3.14 with worker 9004. These include `test_operator_roles` (7), `test_migrations` (10), `test_suite_integrity` (6), `test_fictional_register` (13), `test_pii` (18), `test_stranger` (34), `test_tenant_coherence` (6), `test_access_matrix` (6), `test_tenancy_guard` (11), `test_rls_probe` (5), `test_schema_immutability` (6), and `test_migration_release` (18). The two preserved earlier `test_operator_roles` attempts each ran **zero** tests: `setUpClass` could not access the Docker socket. They are environment failures, not green runs or source assertion failures. The later seven-test runs passed on both interpreters.

I also read `runs/apply-isolated-1.json` and the raw `runs/apply-isolated-1.log`. The JSON records Python 3.12, exit 0, 2026-11-11 19:28:00Z–19:37:14Z, wrapper SHA-256 `40005cb0a12fbc342acb538a21cd1f52f2eba1f8235aa4bd7af81956d4522bb7`, and owned container name `spine-scratch-pg-9006-f3`. The log has 135 applied migration lines including 0135, terminal `db-apply: GREEN`, no error/red marker, and one REG-1 probe line: eight seeded grants visible to their own tenant as `spine_app`, zero to another/empty context, named cross-tenant write refusal, fifth-role CHECK refusal, both non-fictional shield-role refusals, and a lawful approver grant there. The same run reports catalog RLS on 80 spine tables with 15 enumerated globals and 65 tenant policies bound on read and write. The targeted live modules exercised the changed catalog pins: governed FKs 56, RI triggers 476, access surfaces 88; the corpus test checks 135 migration files, 114 ALWAYS triggers and 67 ENABLE RLS occurrences.

The isolated wrapper pins all ten source paths before importing the harness, substitutes its unique container name, skips only the harness's initial unconditional removal, captures Docker's returned container ID and uses that ID for final cleanup. I read the wrapper and the independent bypass review's isolation addenda. It changes container setup/cleanup, not the harness's SQL, migration list, assertions or REG-1 probe. Its documented malformed-ID case could leave its own container for manual investigation; it did not occur in this successful run. Root's `ROOT-APPLY-RESULT.md` records a post-exit exact-name Docker query with no scratch-container row. This wrapper result is an isolated db-apply witness, not a claim that the full gate ran.

## Boundary and verdict

The known synthetic-flag path remains: `spine_app` may set its own tenant's `synthetic` flag TRUE, grant a shield role, then restore FALSE; the grant trigger fires only on grant writes. FOLD-ROLE-1 must close that route before an AC-16 consumer or real campus. Ordinary role grants also need an authorization path when a consumer or real-campus workflow is introduced. This cut supplies the fictional registry, table, reader and witnesses; it does not seat a real person, wire a consumer or change member-facing language. A later main movement requires migration re-keying, pin re-measurement, regeneration, tests and a new exact-source read.

**No blocking finding remains for this exact reviewed F-3 candidate.** The full repository gate, CI, landing basis commit, evidence carry and main merge remain separate work and are not certified by this door.

SAFE
