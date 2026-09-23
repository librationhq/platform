# Independent focus successor03 review

**APPROVED FOR BOUNDED PREPARATION.** The exact successor closes my preserved
P2 focus-intent refusal. I found no remaining blocking defect in this finite
frontend change. This is not native accessibility, HTTP integration, landing
or whole-platform approval.

Reviewer `/root/member_continuity_scope`, 2026-09-15; T0/off-cliff,
exchange-only. I authored neither implementation change, read no peer review
and preserved all earlier reports and failed captures.

## Change and independent evidence

Only `ReportPage.tsx` changes against successor02. Its focus effect now returns
for an unchanged `preparation_failed` phase regardless of where focus currently
rests. Previously, the exception required focus inside the report form; when
a deliberately chosen temporary session control disappeared, focus fell to the
body and the old failure status took it. The new condition at line 27 covers
that return without imposing another focus destination.

The fresh transition remains distinct: `previousPhase` contains `editing`, so
the exception does not apply when a new local preparation failure occurs. The
existing ownership guard still precedes the focus operation. Other phase
transitions and status markup are unchanged.

I verified the frozen manifest, copied its exact inputs into this review and
ran the existing cached tools with explicit `--configLoader runner`:

| Independent execution | Actual result |
|---|---|
| Frozen 61-test suite | 61 passed; zero failed/skipped/todo; TypeScript 0 |
| Five unchanged earlier probes | All 5 passed |
| Two new StrictMode probes | Both passed; combined probe TypeScript 0 |

My three failure-focus regressions are now included in the frozen suite and
are byte-identical to their preserved successor02 version. The formerly failing
temporary-control case passes unchanged. Root's preserved baseline03 independently
records 60 passes and that one failure; candidate03 records 61 passes. My
61-test execution is separate from those root records.

The StrictMode probes mount the actual host and owners. They verify that an
initial local failure focuses status, a same-failure return restores the chosen
textarea range without a later effect overriding it, and editing followed by
another fresh failure focuses status again. A second case verifies that the
old failure does not take focus after a chosen temporary Member handle control
disappears. Its text and polite status region remain present while focus stays
on the body. These tests inspect DOM behavior, not spoken announcements.

The unchanged tests also cover overlapping return checks, stale responses,
owner replacement, route remount, logout during checking, changed member/session
scope, and a receipt arriving during verification. The host's exact-submission
and exact-phase restoration guards remain intact. Neither old text nor selection
is restored into another session. The change adds no identity authority,
credential storage, narrative copy or browser persistence.

## Exact bindings and limits

All 18 inputs matched `REVIEW-INPUTS-v3.json`, SHA-256
`a98d5f02981560af3e0ec05d18d7e34a41c3d454ebbb33d9f57c1ec542823bd4`.
The relevant implementation bytes are:

| File | SHA-256 |
|---|---|
| ReportPage.tsx | `91eafc15a95f5da0c7afe284e319ab0d40350a1c070fb9fbc0cbc303f747b736` |
| MemberReport.tsx, unchanged from successor02 | `d12da15baf199cbe9a81d737768fb8a1e9b7721ecac7090ac54c8babcd4ee67b` |

All maker inputs, executed fixture files and probe implementation copies remain
unchanged. `EVIDENCE-CHECK.json` binds these comparisons, root record counts and
my actual logs/results under `rerun01/` and `probes01/`. The captured runner
was retained as evidence and never executed from its relocated path.

Runtime was finite cached TypeScript/jsdom with stubbed context transport and
a forced local UUID preparation failure. There were no network, API, database,
native-browser, assistive-technology, install or Git operations. Product and
frozen source files were not modified. Native focus/scroll behavior, browser event ordering and actual
announcements remain unqualified. The previous focus01 HTTP result does not
establish this successor's HTTP integration. Existing backend refusals and
member-journey limits are unaffected.

Review complete. The earlier refusal remains preserved as the failing baseline;
this successor's narrow cure is supported by its unchanged regression and the
additional passing checks. Root owns any further integration or native check.
