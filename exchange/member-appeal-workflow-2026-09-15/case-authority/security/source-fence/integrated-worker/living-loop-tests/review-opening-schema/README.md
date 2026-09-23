# Missing review-opening schema: prospective selection successor

T0, off-cliff, source-only preparation. No SQL, target import, test, Docker or
Git action was performed. This packet changes no product source, frozen input,
fixture, grant or historical result.

LivingLoop run03 recorded 18 methods with three errors and 15 passes. Each error
is `psycopg.errors.UndefinedColumn` at the selected compose module's approval
INSERT: it names `spine.approvals.review_opening` even when the value is NULL.
The affected methods are:

- `test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`
- `test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it`
- `test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA`

The exact run03 parent and test output are bound in `PREPARATION.json`. All
137 applied SQL files still match that parent's hashes. None contains
`review_opening`. Canonical
`db/migrations/0125_the_review_opening_stays_private.sql` supplies precisely
the missing nullable bytea column and its NULL-or-32-byte check.

The full original migration cannot be appended unchanged to this rehearsal:
its registry INSERT uses version `0125`, already registered by selected input
133, console v3's `0125_the_switch_names_its_actual_episode.sql`.
`0001_tenants_and_rls.sql` makes the registry version a primary key. This is a
source-established collision, not a newly executed database failure.

`review_opening.prospective.sql` preserves every original byte except that one
registry INSERT and its following blank line. Added leading comments disclose
the omission. The transaction, column, check and private-opening comment are
unchanged. `schema-selection.patch` makes the full difference reviewable.

The column addition needs no new trigger. Selected `0006` creates
`approvals_insert_only` as a statement-level BEFORE UPDATE, DELETE or TRUNCATE
trigger without a column list and enables it ALWAYS. Its function, created in
`0005` and given a class-generic refusal message by `0007`, unconditionally
raises. No later selected SQL replaces that function. The new column inherits the same
source-defined protection. The fragment neither disables/recreates that
trigger nor changes RLS or privileges. NULL historical openings remain valid;
non-NULL openings must be exactly 32 bytes. Actual enforcement remains a
runtime claim to verify, not an outcome of this static preparation.

The exact successor recipe is: preserve run03 inputs 1–136, apply the new
fragment as input 137, then apply the unchanged LivingLoop fixture as input
138. All original paths, hashes and relative order remain. No module or test
selection changes. Root must bind this recipe into a separately reviewed
launcher before execution; this packet contains no executable launcher and
carries no independent readiness approval.

This is qualification of an explicit mixed prospective schema. It does not
register a second `0125`, renumber either source, exercise the canonical
migration harness, or establish a gap-free migration chain. The founder's
2026-09-15 ruling remains: the real review-opening `0125` lands only after
P0's `0124` is on main. P0 and the other parked packages were not inspected or
advanced. The registry collision must be reconciled in a future coherent
landing plan; this rehearsal does not resolve it by claiming a spare number.

Before an actual run, review this derivation and the successor's complete
source/SQL bindings. A later successful LivingLoop run would address these
approval-flow errors only to the extent its assertions establish. It would
not by itself qualify review-opening secrecy, all invalid lengths, immutable
trigger behavior, proof export, or the full review-commitment ceremony.
