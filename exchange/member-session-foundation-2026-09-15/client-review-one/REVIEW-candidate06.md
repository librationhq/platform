# Independent member/report client review one — candidate06

T0/off-cliff, exchange-only independent nonauthor review. Reviewer built none of
the candidate frontend. Basis: the full goal objective, prospective INTERFACE.md,
client README, REVIEW-INPUTS-v6.json, every named source/test/config/runner input,
and the candidate06 results and logs. No peer review was read.

The candidate is refused for two reproduced recovery defects. This refusal is
specific to the frozen candidate06 and must remain in the record when a successor
is assessed. Root accepted both findings for a prospective cure; that is not a
review or approval of a successor.

## Findings

**R1 — P1: invalid-cookie users cannot reach the unverified reporting path.**
In the frozen MemberReport.tsx lines30 and49–51, Sign out appears only when a
ready member context exists. The interface requires a presented invalid,
expired or revoked cookie to produce401, not member:null. That response hides
the report and leaves only Check session and Sign in. A user without working
credentials cannot invoke the existing server logout to clear the cookie, so
Check session repeats401 while the page says sign-in is optional. Browser-cookie
management is not an implemented product recovery path.

The first independent host test supplies the interface's401 and reproduces the
missing recovery control. It does not claim an actual backend or browser-cookie
run. Fix by exposing an explicit server logout/session-ending recovery while
context is unavailable; verify success by fetching context again. Failed logout
must remain unconfirmed, and401 must never silently become anonymous. New copy
remains prospective under the existing wording boundary.

**R2 — P2: return during post-login context verification strands the page in
Checking without a running check.** In frozen memberReporting.ts lines59–68,
the login action stays set while session.refresh is awaited. If pause cancels
that check and an immediate return calls refresh, lines80–81 clear paused but
discard the refresh because action is still set. The canceled inner refresh
then returns, finally clears action, and no further context request starts.
The independent adapter test performs precisely this order and observes
status:checking, context:null, action:null. Its expected ready state fails.
Manual Check session is available, so this is a recoverable usability defect,
not evidence of cross-member disclosure.

Finish auth-request bookkeeping before the follow-up context refresh, or retain
an explicit pending return check. Preserve serialization of actual auth requests
and ensure an older completion cannot clear newer action state. The carried
candidate06 test covers a return while the login HTTP response is pending;
it does not cover this later context-verification interval.

## Executed evidence

All runtime activity used copied finite inputs, cached Node22.23.2, Vitest4.1.10,
explicit --configLoader runner, jsdom and stubbed fetch. No app/DB imports,
services, dependency installs, downloads, oracle, Git, protected sources or
parked packages were used. The dependency symlink is not an enforcement boundary
and this report does not claim whole-filesystem immutability.

- Independently executed all48 carried cases:48passed; finite TypeScript exit0.
- Authored8 independent test declarations, one parameterized twice:9 runtime
  cases,7passed/2failed; independent finite TypeScript exit0.
- Passing independent cases establish this finite evidence: an old member's
  in-flight report is disposed and late receipt fenced on session change;
  overlapping context checks cannot republish an older scope; hung context-body
  parsing times out without anonymous fallback; background logout waits for
  return before exposing verified context; both member/unverified transitions
  dispose draft and retry identity; display-name markup renders as text.

The two failures are in web/src/IndependentReview.test.tsx lines17 and30.
Carried and independent outcomes are separate; the carried48 are not48
reviewer-authored probes. Seven passing probes do not cancel two failures.

## Source binding and limitations

All15 manifest inputs matched on capture. All15 reviewer copies remained
unchanged after execution; the13 executed candidate inputs also matched the
preserved client/candidate06/inputs snapshot. During the review root appended
successor tests to the shared MemberReporting.test.ts and MemberReport.test.tsx.
Those two shared paths therefore differ at the after-check. The record retains
their measured hashes and does not claim unchanged shared source. Both runtime
runs used this review's frozen copies, not those successor tests.

Evidence files are source-hashes-before.json, source-hashes-after.json,
frozen-candidate06-comparison.json, carried-results.json, carried-tests.log,
independent-results.json, independent-tests.log and the independent test source.
Key SHA256 bindings:

| Artifact | SHA256 |
| --- | --- |
| carried-results.json | ba9e6cfd2db0d958baee7464c5bcca2bce5314f680f3cd4dc3ed13d3887df1f9 |
| independent-results.json | 71606cb8a48882c73758337738c47cc3c3efbbfe38988f45d2e8b602ef240172 |
| independent-tests.log | 1f51b760713e81a20929aca864e6200b9208e930e4e3ba1a23ff923b74eeeea4 |
| web/src/IndependentReview.test.tsx | 672075f6362cc0bffdab4ed9a2a82240500ce2d503e3983a8434a5dd51d81776 |
| source-hashes-after.json | 5df9ab12c079a1c53a66e4c471617135da06c1a27514aae5c6aaddbbe0ccd28d |

No route-tree execution/type qualification, native browser/assistive-technology,
visual-layout, actual cookie/session/report receipt integration, live migration,
full oracle, enactment or real-use acceptance follows. Server receipt identity
and scope binding remain a separate pending integration. The service-stopped
ground-subject and quarantine-normalizer work was neither read nor retried.

REFUSED
