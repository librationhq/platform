*Saved verbatim from the report of door 9016 on F-3; nothing below this line is added or removed.*

# F-3 / REG-1 independent static security review — 2026-11-12

**Verdict: source review clear for runtime qualification; no full SAFE signature yet.** I am a non-maker checker. I read the ten-path uncommitted candidate on `codex/f-9002-campus-roles` in the independent `platform-f-9002` plain clone at base `a7da1b34d8b838444af227059b50637d62a519a5`. I changed no product or test file. This review ran no database, test module, Docker harness, full oracle, CI, landing engine, or push. A final source hash read and actual runtime evidence are required before a full verdict.

Authority read: `units/9002/START`; `units/9002/evidence/MAKER-REPORT.md`; `recovery-20261111/f3-qualification/REPORT.md`; repository `AGENTS.md`, `START_HERE.md`, Codex adapter, constitution pins and rulings 140/259; historical W/6554 and W/6555 final doors; and W/6319 entry addendum in full. Addendum SHA-256 was `ccfca9c0f4c2052b41ed0ff97d4047110a0450ffc99f8c175ef10cd1a2f632c9`. Its §15 removes root's restrictions, not the founder's fixed laws or reserved real-campus shield seating. The October doors ended SAFE on source `7a5a05212a0faa17f23674e34fa5d78ae428cb0d`; they do not sign this cut.

## Exact candidate bytes reviewed

I independently hashed all ten candidate paths from the plain clone. Nine matched the maker report's SHA-256 table. Its migration value is incomplete/incorrect: that table prints `ae4640eb60312d17d629765cfb270627c09b3a3d7bb4cfeafb`, while the actual migration hashes to the full value below. This is a maker-report evidence error, not a source-content difference. The clone's `git status --short` named exactly these ten paths, and HEAD was the stated base.

| Path | SHA-256 |
|---|---|
| `ARCHITECTURE_MAP.md` | `2822e691f88ee155dbccbcae9a1737974c5d8ad31beda6170d2cb3b4eb9f88b2` |
| `db/apply_harness.py` | `caa142c16d2800f707d49570a614b12f26e4d58b7d9a82a2b95d3979f7f1a728` |
| `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` | `3aaf229cb9978318a61455ca5ef83f48693b2a9ac34d20f2f2536b313fa87074` |
| `db/migrations/0135_the_campus_seats_its_roles.sql` | `ae4640eb60312d17d629765cfb270627c09b3a3d7bb4cfe2e603173d4b4feafb` |
| `exchange/CHECKER_CHANGES.md` | `0744a153526f3fdd509785529d01a636d3fdfc777246713a0c0b5fb1e32a1dbd` |
| `packages/spine/roles.py` | `e41ea868b0b973b27ed778b4b5c99176e3cca06ffb4e2e125e73818a1b6cf6aa` |
| `packages/spine/tests/test_access_matrix.py` | `76fc5f56c627c7aef57096eb41d9cea5338f2973829a8f8dddd5649f18a04519` |
| `packages/spine/tests/test_migrations.py` | `d68bf65a3a9f192a72bfc6832fddd058f68ba1f0a1f544cd59693647406df2d6` |
| `packages/spine/tests/test_operator_roles.py` | `9c109b1cb40c92f9fae22c071046b39ba11397f45cf242b38196c286dd8338a6` |
| `packages/spine/tests/test_tenant_coherence.py` | `49b2f5bae0539380bc9e154a8e7217beb61f392adc0c89405dc8d5bc68e1ce98` |

I independently compared comment-stripped SQL token streams to the October source after substituting `0133` with `0135`: equal. The seeded registry section is byte-equal after that substitution. The candidate corpus contains 135 migration files; with the repository's `strip_comments` helper and the test's regexes, I counted 114 `ENABLE ALWAYS TRIGGER` and 67 `ENABLE ROW LEVEL SECURITY` occurrences. The catalog pins 56 governed edges, 476 RI triggers and 88 access-matrix surfaces are consistent with adding one composite FK and one table to the current main baseline, but are **static projections, not live catalog measurements**.

## Security and behavior findings

**Blocking findings: none at source level.** The composite `(tenant_id, handle)` FK ties a grant to a same-campus operator; the four-role CHECK, campus-wide shield CHECK, unique shield index, and unique grant constraint prevent the named invalid rows (`0135:77-102`). `ENABLE` plus `FORCE` RLS and `tenant_isolation` apply the same tenant predicate to reads and, implicitly, writes (`0135:104-107`); `spine_app` is `NOSUPERUSER NOBYPASSRLS` (`0116:39-52`). The trigger is `BEFORE INSERT OR UPDATE`, `ENABLE ALWAYS`, and tests `IS NOT TRUE`, so a missing or invisible tenant does not pass as synthetic (`0135:109-128`). A concrete cross-tenant INSERT, a fifth role, and both shield roles on a non-synthetic campus are named refusals in the db-apply probe; its `psql` helper checks the specified error text rather than accepting any failure (`db/apply_harness.py:178-200, 500-545`). The live module additionally tries UPDATE of `role` and UPDATE moving a shield grant to the non-synthetic campus (`test_operator_roles.py:222-262`). This is source inspection of those witnesses, not a claim they passed now.

The reader validates the role before querying, checks the session tenant before either set read, binds all values as parameters, joins operators by both tenant and handle, requires `o.active`, and matches a literal zone or a campus-wide NULL grant (`roles.py:38-84`). The seed test parses the first registry table, requires at least eight parsed rows, and compares sorted seeded tuples including display name, role and zone (`test_operator_roles.py:69-128`); the hold/holders tests cover campus-wide, zoned, inactive, absent and wrong-role answers (`:130-178`). The RLS module observes the application role seeing its own seeded rows, zero from another or empty context, and a loud reader refusal when the session names another tenant (`:203-220`). A malformed or missing session GUC is also refused by the shared `assert_session_tenant` implementation.

**Known ceiling, still open:** `spine_app` can update its own `spine.tenants.synthetic` flag under 0116's broad UPDATE grant, insert a shield grant while the row reads synthetic, and restore the flag. The enclosure only checks grant writes; existing grants survive a later flag flip. The migration header (`:43-70`), registry (`:5`), test module (`:35-47`) and new register entry all disclose this, and name FOLD-ROLE-1 as a precondition before any real campus or AC-16 consumer. This is a source-known bypass of the future real-campus shield guarantee, not a newly closed route. The current unit seeds fictional seats only and wires no consumer. The broad `spine_app` INSERT/UPDATE privilege also means a later consumer must specify who may grant ordinary roles; this unit supplies no such authorization path and claims none.

**P2 wording advisory:** the registry says section 1 is the database “byte for byte” (`FICTIONAL_CAMPUS_REGISTRY.md:13`), and the test method repeats “byte for byte” (`test_operator_roles.py:111`). The comparison checks four parsed fields, not literal bytes, `granted_by`, `granted_at`, or the registry's “relied on by” column. For example, changing only `granted_by` on a seeded row would leave this equality test green. The intended contract appears to be those four fields; say “matches on handle, display name, role and zone” when this prose is next touched. This is not a release blocker for the stated seed contract.

The new register entry describes only the fictional registry/table/reader cut and names the flag-flip ceiling, literal-zone behavior, and provisional migration. I found no claim of a wired consumer, real seat, runtime green, or closure of FOLD-ROLE-1. Migration `0135` and the register number must be re-keyed and all pins revisited if main moves before landing.

## Runtime handoff

Run the maker's targeted module schedule and db-apply in an isolated slot, inspect actual named refusals and measured catalog counts, then read final path hashes again. Re-review if any path changes. The October SAFE doors and this static review alone do not establish a new full SAFE verdict.
