# Independent member-client review two — successor07

T0/off-cliff, exchange-only nonauthor review, 2026-09-15. This is a new judgment
on captured candidate07 inputs; ../REVIEW.md and its candidate06 REFUSED verdict
remain unchanged historical evidence. I inspected the four changed source/test
files against my preserved candidate06 copy, verified all 15 manifest bindings,
and independently exercised the captured source. No peer report was read and no
candidate, product, Git, service, authority or deployment was changed.

**Verdict: APPROVED FOR BOUNDED PREPARATION.** The measured candidate06 F1 refusal
is closed prospectively for this exact successor. No material unresolved defect
was found within this finite client review. This is not approval to land, activate,
use real data or declare the complete platform ready.

## What closes the refusal

MemberReport.tsx now exposes its existing Sign out action when context is
unavailable or an authentication action has failed. It retains the disclosure
that sign-in/out clears this tab's report and that submission may already have
been received. The adapter still requires a successful logout response and a
fresh context check; the host does not infer anonymity from a refusal or outage.

My original six-case probe file is byte-identical to the candidate06 run:
`90585922847a35ec694718cd28a0d6018ff882232fe575c693d759d9e3ad3c69`.
Its formerly failing F1 case now passes all remaining journey steps: a previously
valid member cookie becomes persistently refused; Check session repeats refusal;
Sign out remains reachable; successful logout followed by explicit member:null
context permits reporting without fresh credentials. This closes F1 with an
unchanged independent reproduction, not merely the maker's added test.

A separate new one-case probe, RecoveryFailure.test.tsx, also passes. It exercises
two consecutive logout503 responses: each retains an explicit unconfirmed message
and reachable Sign out; neither displays reporting, claims anonymity or restores
the disposed draft; neither performs a follow-up context GET. A third successful
logout performs the fresh GET and only then opens an empty unverified report.
All HTTP responses here are fictional stubs, so durable database revocation itself
remains outside this review.

The other production change ends completed authentication-action bookkeeping
before the follow-up context refresh. I inspected that ordering: it permits a
visibility-return refresh to supersede an interrupted context read without
remaining blocked behind an already-finished authentication mutation. Context
generation fencing and scope disposal remain unchanged. The added carried test
for that sequence passes in my execution.

## Independently measured results and exact binding

INPUT-VERIFICATION.json records all 15 captured review input SHA-256 matches to
REVIEW-INPUTS-v7.json and all 13 matches to root candidate07's executed input list.
The two changed production files are:

- MemberReport.tsx: `b24ddd18064b08a0823143a2bc2dc38d5555bfb31fa18e128cd536730c6b65dc`
- memberReporting.ts: `0bf0b02540a63b574302b02fc13ada71f40090ed4865c227414aa567c8a71dae`

reportSession.ts, reportSubmission.ts, ReportPage.tsx and source-only router.tsx
retain the candidate06 hashes recorded in the preceding review. These claims
bind the captured files and my copy, not mutable client/files/web paths. The
captured maker runner was read as evidence and not executed; its relocated ROOT
would be wrong. My direct commands used cached Node22.23.2, cached dependencies,
explicit Vitest runner config loading, finite TypeScript includes and jsdom.

- RESULTS.json / carried-*.log: independently executed **50/50 carried cases
  pass**, five files; finite TypeScript exit0. These are the maker-authored cases
  executed by this reviewer, distinct from the root's run.
- RESULTS.json / probe-*.log: **6/6 unchanged independently authored cases pass**;
  finite TypeScript exit0. These are the same cases previously measured 5pass/1fail
  on candidate06.
- RECOVERY-RESULTS.json / recovery-*.log: **1/1 new independently authored recovery
  case passes**; finite TypeScript exit0.

All 15 original captured input hashes were checked again after these runs and
remained unchanged. ARTIFACTS.json binds the report, probe source and result logs.
No candidate06 verdict, failing log or probe source was overwritten.

## Limits carried forward

Approval covers the prospective frontend mechanics and finite stubbed journeys.
I did not execute the route tree, native browser, actual API, PostgreSQL, cookie
transport, back/forward cache, assistive technology, visual or usability tests.
Any separate root router evidence is not part of this independent execution.
Server scope enforcement and durable logout must be integrated and verified at
the actual boundary; scope headers confer no authority by themselves. No full
suite or oracle ran. Dependency symlinks do not enforce write confinement; this
is no claim of a complete filesystem/dependency audit or heap erasure.

Required wording/authority enactment, real-use permissions and full-platform
acceptance remain separate. I accessed no peer review, parked package, stopped
backend task, provider, secret, real data or runtime service in this review.

APPROVED FOR BOUNDED PREPARATION
