# V3: give the deletion witness its own ordinary principal

2026-09-19 · runtime_preflight_review · T0/off-cliff fixture repair. Original
tests, fixtures, preparation and failed run remain unchanged. No test, SQL,
target import, Docker or product change was executed here.

The actual run01 transcript has nine methods, three failures and five errors.
Five errors and two failed blocker observations arise from missing DELETE on
spine.event_staging. They cannot establish erased-history or deletion-race
behavior. Migration 0116 deliberately denies spine_app that capability. The
remaining failure independently reproduces the strict diagnostic assertion:
the real route refusal includes the fictional sensitive SQL detail instead of
`route: RaiseException`. That expectation is unchanged and is not an expected
failure exemption.

`test_ratification_integration_v3.py` and `fixture_v3.sql` correct only the
eraser fixture principal and prerequisite controls. The dedicated ordinary
`ratification_eraser` role explicitly receives schema USAGE,
SELECT(tenant_id,staging_id), DELETE on raw event_staging, and execution of
current_tenant. It owns nothing, is neither superuser nor BYPASSRLS, has no
role membership or CREATE/replication/inheritance capability, and cannot read
payload or update actors. No privilege is added to spine_app. No product
policy/trigger is disabled, role bypass enabled, or retention/recovery authority
granted. Selected raw-staging DELETE has no additional trigger requiring
source-fence privileges; no unnecessary admission/coverage privilege is given.

The eraser connection is used only for raw deletion and its privilege controls.
Producers and actor updates continue on the real spine_app role. In the reverse
race matrix, owner/contender connections explicitly follow those roles and the
blocker PID follows the actual owner. Each successful delete must affect exactly
one row. Job names retain the v2 maximum of 62 ASCII bytes; cancellation names
and timing bounds are unchanged.

Each setup checks ordinary role flags, absence of privileged/definer membership,
nonownership, RLS/FORCE RLS, required grants and forbidden payload/update/coverage
privileges. Separate fictional control tenants establish actual positive own-row
visibility, an actual app-role SQLSTATE 42501 refusal, foreign-row deletion
count 0 and own-row deletion count 1. The latter transaction rolls back and an
independent read verifies both source rows remain. These controls are outside
the scenario tenant, so they cannot inflate queue or witness counts.

All nine method IDs and existing behavioral/diagnostic expectations remain.
The only existing method-body change selects the appropriate deletion principal
and asserts its actual delete count in the pending-row race. V3 retains the
original subject bindings; the root-owned launcher must separately bind any
consolidated or cured source selection. No new product version is selected by
this fixture repair. The original raw-diagnostic assertion remains red on
candidates 01/02 until a separately reviewed source cure changes that behavior.

PREPARATION-v3.json binds the additive files and failed-run evidence;
fixture-repair-v3.patch is the exact test/fixture delta from v2. Independent
review and an actual bounded execution remain due. These grants establish only
a disposable fictional erasure test capability, not a production erasure service,
retention policy, purge protocol, founder recovery disposition or landing.
