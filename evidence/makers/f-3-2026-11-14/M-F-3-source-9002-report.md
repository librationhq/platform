*Saved verbatim from the report of maker 9002 on F-3; nothing below this line is added or removed.*

# F-3 / REG-1 maker report — source ready for runtime scheduling

Prepared 2026-11-12 IST. This is a maker account, not an independent checker verdict. The source is uncommitted in the independent plain GitHub clone `platform-f-9002`, branch `codex/f-9002-campus-roles`, based on `a7da1b34d8b838444af227059b50637d62a519a5`. Reviewed October source: `claude/reg1-r241-6530` at `7a5a05212a0faa17f23674e34fa5d78ae428cb0d`, verified against GitHub before cloning. Addendum SHA-256 on this turn: `ccfca9c0f4c2052b41ed0ff97d4047110a0450ffc99f8c175ef10cd1a2f632c9`.

## What changed and why

The fictional campus registry, operator-role table, reader, and its seven-test witness were transferred from the reviewed source. Migration 0133 was re-keyed to provisional 0135 because base main ends at 0134. The SQL statement stream is unchanged from the source after that version substitution: the source and recut have equal nonempty `strip_comments` lines and equal token streams. The seeded first registry section is byte-equal to source after the number substitution. `roles.py` and `test_operator_roles.py` are byte-equal to source after that substitution. The SQL header was replaced with a dated current-base note; the registry text explicitly names the synthetic-flag ceiling. No consumer was wired, no real person was seated, and no member-facing words were added.

The db-apply probe is the source probe re-keyed to 0135 and called after the existing main probes. Current main's `test_migrations.py` pins were moved from 113/66 to 114/67; the changed SQL yields 135 contiguous migration files, 114 comment-stripped ALWAYS occurrences and 67 ENABLE RLS occurrences using the test's own `strip_comments` helper and regexes. The new composite FK implies a governed-edge pin of 56 (main 55 + 1) and an internal RI-trigger pin of 476 (main 472 + 4); the new table implies an access-matrix surface pin of 88 (main 87 + 1). Those three catalog values are **static projections pending live database tests**, not measured runtime results. The architecture map was regenerated with `tools/archmap.py`. A new dated register entry records this cut without copying the old branch's stale entry.

## Exact changed-path SHA-256 manifest

| Path | SHA-256 |
|---|---|
| `ARCHITECTURE_MAP.md` | `2822e691f88ee155dbccbcae9a1737974c5d8ad31beda6170d2cb3b4eb9f88b2` |
| `db/apply_harness.py` | `caa142c16d2800f707d49570a614b12f26e4d58b7d9a82a2b95d3979f7f1a728` |
| `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` | `3aaf229cb9978318a61455ca5ef83f48693b2a9ac34d20f2f2536b313fa87074` |
| `db/migrations/0135_the_campus_seats_its_roles.sql` | `ae4640eb60312d17d629765cfb270627c09b3a3d7bb4cfeafb` |
| `exchange/CHECKER_CHANGES.md` | `0744a153526f3fdd509785529d01a636d3fdfc777246713a0c0b5fb1e32a1dbd` |
| `packages/spine/roles.py` | `e41ea868b0b973b27ed778b4b5c99176e3cca06ffb4e2e125e73818a1b6cf6aa` |
| `packages/spine/tests/test_access_matrix.py` | `76fc5f56c627c7aef57096eb41d9cea5338f2973829a8f8dddd5649f18a04519` |
| `packages/spine/tests/test_migrations.py` | `d68bf65a3a9f192a72bfc6832fddd058f68ba1f0a1f544cd59693647406df2d6` |
| `packages/spine/tests/test_operator_roles.py` | `9c109b1cb40c92f9fae22c071046b39ba11397f45cf242b38196c286dd8338a6` |
| `packages/spine/tests/test_tenant_coherence.py` | `49b2f5bae0539380bc9e154a8e7217beb61f392adc0c89405dc8d5bc68e1ce98` |

`git status --porcelain` lists exactly these ten paths. `git diff --check` passed; six changed Python files passed `ast.parse`; `python3 -B tools/archmap.py --check` reported byte equality. These are static checks only. No Docker, runtime module, db-apply, full oracle, CI, commit, push, pull request or landing ran.

## Runtime schedule and independent review owed

When a test slot is available, run targeted modules on the recut in a complete plain clone, with a dedicated `SPINE_TEST_WORKER` for database tests and the project's pinned Python dependencies. Use Python 3.12 (CI interpreter) and 3.14 separately. Command shape for each: `SPINE_TEST_WORKER=<own-id> PYTHONPATH=. <venv-python> -B -P -m unittest packages.spine.tests.<module>`. Modules to cover: `test_operator_roles`, `test_tenant_coherence`, `test_access_matrix`, `test_migrations`, `test_tenancy_guard`, `test_suite_integrity`, `test_fictional_register`, `test_pii`, `test_rls_probe`, `test_schema_immutability`, `test_migration_release`, and `test_stranger`. Run the db-apply harness in a scheduled isolated slot because its scratch container name is fixed. The full repository gate and CI remain landing steps after maker/checker review. Re-derive the module list and counts on the final source if main moves.

Two independent non-maker checkers of different vantage must review the new ten-path cut, including a bypass review of tenant isolation, unknown roles, the shield enclosure's INSERT/UPDATE routes, the seed comparison, pin derivations and any way a guard could pass without reading its subject. The October 6554/6555 SAFE doors are source evidence, not signatures on this recut. I am the maker and cannot sign it.

## Limits and moved-main conditions

The application role can flip the synthetic flag, seat a shield role, then flip it back. This cut does not close that route; FOLD-ROLE-1 is required before a real campus or AC-16 consumer. The reader matches a literal zone only. This cut supplies no consumer, deployment, real data, or real-campus shield seats. Migration 0135 and register heading 55 are provisional: if main takes a migration or register entry first, re-key every reference, re-measure all five pins, regenerate the map, re-run the targeted checks, and re-door the final head. The active F-2 and root-side register/engine work must remain untouched.
