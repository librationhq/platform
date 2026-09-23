# Member intake receipt client candidate — 15 September 2026

T0/off-cliff, exchange-only preparation. Root authored three prospective targets:
ReportPage, its small in-memory submission owner, and nine focused tests. The
live web source is unchanged. This is not an enacted R3 generation or deployment.

The current page creates no retry identity, labels any response failure "Not
received", gives queued reports no reference, claims a named owner on admission,
and invokes the historical deflection-rendered mutation. The candidate instead
uses the agreed R3 receipt contract: request_id, strict affirmative request;
receipt_id, receipt_generation, admission_state and existing response fields.
The backend maker agreed to echo request_id and admit empty narrative only for
an explicit affirmative request. That agreement is not implemented-API evidence.

One immutable external request survives uncertainty and React route remounts in
memory. Concurrent submissions are suppressed. Retrying sends the same ID and
body. A different report requires an explicit separate-report action; its prior
uncertainty remains visible. A received result clears retained request text/body.
Nothing is written to localStorage/sessionStorage or another browser store.
Reload/tab-close recovery is not implemented and the surface says so. This owner
is scoped to the present single-campus page; future campus/session switching
needs its actual scope invalidation before that use can be claimed.

The page validates the acceptance receipt shape and optional echoed request ID.
Saved receipt and admission state remain distinct. Unknown or malformed results
do not become a claim that nothing was saved. A local failure before constructing
or sending a request is distinguished from response uncertainty. Internal failure
details are not displayed. Receipt IDs do not claim human reading, acceptance,
attendance or successful handoff. New-generation guidance sends no legacy render
callback and makes no contact claim. Guidance observation/proof and complete
handoff remain separate unfinished consumers.

The submitted affirmative fact has a native labeled checkbox; it does not require
invented narrative. Emergency guidance is visible immediately when it is selected,
including during a slow request. The ordinary empty-report restriction and20k
limit remain. The existing page-wide safety line belongs to the outer app and
was not modified or qualified by these component tests.

## Actual checks and limits

`run01`: finite TypeScript compilation passes (0.908s); nine Vitest/jsdom tests
pass (1.00s Vitest duration,1.354s process wall time). One test contains seven
distinct malformed-response cases; it is counted as one test, not seven passes.
The six source/config inputs stayed unchanged. Node22.23.2 and already installed
Vitest4.1.10 were used; no package installation or network service was used.
The exact six inputs and logs are retained in run01. The local runner links the
existing dependencies read-only for use; it creates no new dependency version.

Tests cover in-flight remount/double submit, exact retry body, deliberate new
identity after uncertainty, affirmative-only input and immediate guidance,
malformed/mismatched/legacy receipt refusal, non-disclosure of error detail,
no browser persistence and cold-state limit, pre-send preparation failure, and
ordinary empty/new-report behavior. They use stubbed fetch. There is no actual
backend, provider, reload, layout, keyboard-browser, screen-reader, language,
performance or full-application acceptance evidence here. No full oracle ran.
Two nonauthor reviews and real HTTP/client composition remain owed.

## Copy and authority

The exact founder-approved disclosure is retained: "AI helps organize reports.
People remain responsible for decisions." Neutral receipt/admission/loading and
retry text is proposed within selected D10 bounded delegation, subject to its
truth/classification review and reserved initial guard enactment.

The affirmative label, emergency guidance and responsibility/new-submission
consequence text are **prospective governed wording**, not claimed already
ratified. Their exact bytes are in the bound ReportPage candidate: the label
"I am asking for emergency help with this report."; the emergency heading and
two following paragraphs; the sentence distinguishing receipt from a human's
reading/responsibility; and the separate-report consequence paragraph. This
packet does not grant a new call, recipient, staffing claim, data purpose or
authority to enact those words. Existing fictional telephone guidance was
carried without the old unestablished promise that someone answers immediately.

The backend/source-generation and guarded-transfer candidate is owned separately
under r3-intake-engagement-2026-09-15. Q11/Q12/Q13, reserved amendments and the
parked packages retain their boundaries. Preparation can continue without
calling this source selection or component test a complete platform.
