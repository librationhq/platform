*Saved verbatim from the report of maker 9002 on F-3; nothing below this line is added or removed.*

# F-3 maker addendum — seed-comparison wording

Recorded 2026-11-11T18:44:48.543849Z. This is a P2 wording cure to the uncommitted F-3 source. The initial `MAKER-REPORT.md`, its `CORRECTION.md`, and `source-sha256.json` remain preserved as earlier snapshots. `source-sha256-v2.json` was generated from the current bytes of all ten source paths and binds this revision.

The registry's former “byte for byte” claim exceeded the witness: the parser takes the first table in section 1 and compares the four fields handle, display name, role and zone. The registry now states that scope and expressly excludes its other prose, its `relied on by` column and other database columns. In `test_operator_roles.py`, the one test method was renamed from `test_the_SEED_is_the_REGISTRY_FILE_byte_for_byte` to `test_the_SEED_matches_REGISTRY_handle_display_role_and_zone`; its docstring and failure message now name those four fields. A repository search before the rename found no other reference to the old method name. The parser, query, equality assertion and all other tests remain untouched. No behavior, SQL, seed row, consumer, real seating or synthetic-flag ceiling changed.

Only the registry and `test_operator_roles.py` changed from the prior source snapshot. Their current SHA-256 values are:

- `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md`: `34d10ea34aaec1e7299ddca9e8af4409d7bcc85025aab9a1c56fa07ba2bc2330`
- `packages/spine/tests/test_operator_roles.py`: `5d5b8d89647f747e413477d0c6f8181c168fe0f41dea573a29e3e4c3ba3fa941`

Static checks: the changed test file parsed as Python; the new method occurs once; the old method occurs nowhere in the repository's permitted search scope; `tools/archmap.py --check` reports byte equality, so map regeneration was unnecessary; `git diff --check` passed. No Docker, runtime test, commit, push, pull request or landing ran. Independent bypass review is owed on this source revision; I am its maker and cannot sign it.

At this record's exact UTC time, F-1's START at `2026-11-11T13:08:20.113381Z` was 5:36:28.430468 old. The current count of units outside main was not re-derived in this addendum.
