*Saved verbatim from the report of door 9017 on F-3; nothing below this line is added or removed.*

# F-3 / REG-1 — independent instrument-bypass door

2026-11-12 IST. Bounded final reading of the ten staged paths on `codex/f-9002-campus-roles`, base `a7da1b34d8b838444af227059b50637d62a519a5`, v3 manifest. I built none of these bytes and ran no tests, Docker, build, gate, commit, push or pull request. Earlier source-only `INTERIM.md` and the three dated follow-up addenda remain intact; B1 was a real provisional register omission, cured by the v3 entry before this verdict.

**Ruling 64(b) bypass answer: NO.** The staged change weakens or skips no existing checking instrument and gives none a new bypass. **Door verdict: SAFE within the fictional-registry, no-consumer scope on these exact v3 bytes.** This is an independent product/instrument review, not a package signature, full-oracle result, CI result, approval of real seating, or permission to land unchanged if the base moves.

## Identity and terminal evidence

- I rehashed all ten staged paths against `units/9002/evidence/source-sha256-v3.json` after the terminal apply: 10/10 match. `git diff --cached --check` passed; Git still shows exactly those ten staged paths and base HEAD `a7da1b34d8b838444af227059b50637d62a519a5`. The register's final digest is `c06b63911892a27f4bd6d6f5bc3596367cc024c9432cb54ab4bb968795cb547a`.
- I independently parsed `runs/targeted.jsonl` and each named raw log: 24 exit-zero commands carry terminal `Ran N tests ... OK`, exactly 12 named modules and 140 tests on **each** of Python 3.12 and 3.14. The two first `test_operator_roles` attempts are retained failures with **zero** tests: `setUpClass` could not access the Docker socket; they are not counted as passes. The later 7-test module runs pass on both interpreters. The successful modules include the new role witness, migration pins, suite integrity, fictional register, PII, stranger, tenant coherence, access matrix, tenancy guard, RLS probe, schema immutability and migration release.
- I read `ROOT-APPLY-RESULT.md`, `runs/apply-isolated-1.json` and the raw terminal log. The isolated apply ran Python 3.12 from 2026-11-11T19:28:00Z to 19:37:14Z and exited 0; the log applies all 135 migrations, prints catalog/tenant-security checks, executes the 0135 probe and ends `db-apply: GREEN`. The 0135 line confirms eight seeded grants, app-role own-campus read, other/no-context zero, a cross-campus write refused by row security, a fifth role refused by its named CHECK, shield INSERT refused outside the fictional enclosure, and lawful approver INSERT. Root reports an exit-zero exact-name Docker query with no row after cleanup. The outside-tree wrapper at SHA-256 `40005cb0a12fbc342acb538a21cd1f52f2eba1f8235aa4bd7af81956d4522bb7` skipped initial deletion and cleaned by captured container ID; this was an isolated invocation, not a byte-identical harness command. Its limits are in the prior addenda.

## Before → after bypass accounting

| Instrument or check | Base → staged | Finding |
|---|---|---|
| Migration corpus and schema law | 134 → 135 contiguous files; comment-stripped ALWAYS 113 → 114; ENABLE RLS 66 → 67. Per-table RLS/FORCE/policy and weakening enumeration unchanged. | New table and ALWAYS trigger are added; no allowance or threshold is relaxed. The migration module passed on both interpreters; apply completed. |
| Access matrix and tenant coherence | Surface pin 87 → 88; governed-edge pin 55 → 56; internal RI trigger pin 472 → 476. | One table and one composite `(tenant_id, handle)` FK account for the changes. The existing exact pins and ALWAYS requirement remain; both catalog modules passed on both interpreters. |
| RLS, tenancy and trigger sweeps | Existing derived sweeps keep their logic. 0135 adds ENABLE/FORCE RLS, tenant policy, and an ALWAYS `BEFORE INSERT OR UPDATE` trigger. | The new table joins their subjects; neither a checker exemption nor an old check deletion was added. `roles.py` asserts session tenant and scopes both parameterized reads. The RLS, tenancy and immutability modules passed. The apply probe covers INSERT; the new role module tests shield UPDATE by role and campus as well. |
| Seed and reader witnesses | No role table/reader on base → one tenant-scoped table, `holds`/`holders`, seven tests. | The composite FK, four-role CHECK, campus-wide shield CHECK, partial unique index and active-seat/literal-zone reader are exercised. Registry equality is exactly four fields: handle, display name, role and zone; the v2 wording cure states this honestly. Unknown roles raise rather than returning an empty holder set. No consumer is wired. |
| Apply probe and suite reach | Existing probes preserved; the 0135 probe is called before the harness's GREEN line. | Named-refusal `psql` checks fail if success occurs or the wrong mechanism refuses. The new test file is staged and discoverable by the suite path; suite-integrity passed on both interpreters. No existing probe was moved behind an early success. |
| Register and reversal | Base register ends at 54; provisional entry 55 is additive. | I read each new bullet against the source. It names the actual scope and synthetic-flag ceiling, the unattended basis, both pending independent report paths, no premature SAFE/gate assertion, and a reviewed reversal through a new forward migration. B1's missing-field defect is cured. Actual report carry and landing basis remain later-package checks. |

The historical source `claude/reg1-r241-6530` at `7a5a05212a0faa17f23674e34fa5d78ae428cb0d` and W/6554/W/6555 SAFE were reference evidence only. I compared source SQL's non-comment token stream after 0133→0135 substitution (487 tokens each, equal), reader bytes after substitution (equal), and the test delta (seed-test wording/name only after substitution). Neither historical SAFE is treated as this signature.

## Material ceiling and later conditions

**Known product bypass, still open:** `spine_app` may UPDATE its own tenant's `synthetic` flag under 0116. It can flip a non-synthetic campus true, seat a shield role, then flip the flag back. The 0135 grant trigger cannot see or refuse that later flag change. This is expressly disclosed in the migration, registry and register, and remains FOLD-ROLE-1's closure **before real seating or AC-16's consumer**. It is not a new way round an existing checker introduced by this recut, and the accepted cut seats fictional humans only with no consumer. The reader also matches a literal zone, not graph descendants; the consumer must resolve the desired scope.

This verdict binds only v3's ten staged paths and the observed targeted/apply evidence. A re-key, moved main, changed register or any other changed byte requires rehashing, pin re-measurement and fresh door consideration. A full repository gate, CI, committed landing basis, evidence carry, push and merge remain unproved by this report.

**NO — SAFE within the bounded scope above.**

SAFE
