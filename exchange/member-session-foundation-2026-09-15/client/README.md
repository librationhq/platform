# Member reporting client — prospective composition

T0/off-cliff, exchange-only. Source candidate and finite test evidence; no live
product/canon/Git or activation change. R3 and wording enactment remain separate.
The exact review inputs are in REVIEW-INPUTS.json; candidate05/results.json and
its inputs directory bind the executed sources. Candidate router is explicitly
outside that finite test/type check and remains an owed route integration check.

The new MemberReport host verifies member context through the same-origin
/api/member/session/context endpoint, exposes the form only in a ready context,
and supplies a scope-owned report instance. MemberReporting sends a fixed
X-Libration-Report-Scope on every report/retry; it sends no invented contact.
The server must resolve the cookie and compare scope within receipt acceptance;
the header provides no authority itself. Session publication rejects malformed
or cross-tenant context, requires explicit member:null for unverified mode, and
keeps invalid/failed verification distinct from anonymity.

A same-scope context refresh preserves the exact draft/request/receipt owner.
Checking/uncertainty hides and suspends it; a different tenant/member/session or
explicit sign-in/out disposes it. Disposal cancels local waiting even when a
transport ignores AbortSignal; late responses cannot republish old report state.
Backgrounding/route unmount pauses the owner. Focus/pageshow/visibility return
and route mount recheck context. No browser persistence or offline-envelope
activation is added. Clearing reachable state is not proof of heap erasure,
server revocation or cancellation of an already accepted report.

Login/logout are serialized and bounded through response parsing. Only an
actual success response triggers another context check; failure says the action
was not confirmed. The form clears the password input on submit. The surface
warns that sign-in/out clears the current report and that a submitted report
may already have been received. Server session revocation is implemented and
measured separately in backend/; this client does not claim to prove it.

ReportPage now requires an injected submission. Its old unscoped module
singleton and fictional identity defaults are removed. Two carried request-body
assertions intentionally changed from the old fictional contact to null in
candidate05; all25 original test methods remain. The prospective router replaces
only the root report component import/use with MemberReport, preserving its
standing safety banner source; that full tree has not yet executed here.

Candidate05:46 passing test cases (25 ReportPage,4 lifecycle,8 context,5 adapter,
4 host), finite TypeScript exit0,13 unchanged inputs. Every response in these
client tests uses a stubbed transport; no real API/PG/native browser/layout/AT
qualification follows. The tests cover interrupted sends, exact retries,
receipt meaning, status/focus behavior, scope changes, timeouts, context refusal,
auth-action failure and host visibility. The implementation's router, actual
browser cookie behavior, full session/report integration and independent client
reviews remain owed. No broad full-suite or oracle ran.

Earlier results are retained: baseline01 accidentally selected only the carried
25 tests; baseline02 correctly selected lifecycle and recorded25pass/4fail;
candidate01 passed29, candidate02 passed37, candidate03 passed42, candidate04
passed46. Candidate05 changes the fictional default described above. These are
separate snapshots, not independent reviewer counts. Auth adapter and host test
files were frozen before their implementation; no committed red history claimed.

## Candidate06 integration correction — frozen review target

REVIEW-INPUTS-v6.json is the successor target. The prior manifest remains a
historical candidate05 binding. Two new tests first reproduced two failures
against candidate05: a 200-code-point astral display name was incorrectly
refused by a UTF-16 bound, and returning to a route while sign-in was pending
left the owner paused after sign-in completed. The baseline records46pass/2fail,
TypeScript0. The small corrections use the database's code-point bound and
record the visibility return before deferring to an unfinished auth action.
The host supplies a neutral signed-in label for whitespace-only display text.
Candidate06 records48pass (25 page,4 lifecycle,9 context,6 adapter,4 host),
TypeScript0 and13 unchanged inputs. Backend reviewers supplied the Unicode
compatibility concern; root reproduced and corrected the client. They did not
review or approve this client correction. Independent frontend review is next.

## Candidate07 recovery correction — successor under independent review

Both reviewers refused candidate06: invalid-cookie recovery hid Sign out;
reviewer ONE also reproduced a return during post-login context verification
that stranded Checking. Root read both reports and reproduced both defects in
ordinary regressions: recovery-baseline02 has48pass/2fail, TypeScript0. The
host now keeps the existing logout action available when verification is
unavailable or an auth action is unconfirmed. It still needs an actual logout
success and fresh context before exposing unverified reporting. Auth HTTP
bookkeeping now finishes before its follow-up context check; a later visible
refresh can supersede that check without waiting behind an obsolete auth action.

Candidate07 passes50 tests (25 page,4 lifecycle,9 context,7 adapter,5 host),
TypeScript0,13 unchanged inputs. REVIEW-INPUTS-v7.json points at captured files
under candidate07/inputs, not mutable working paths; both earlier refusals
remain preserved. The successor still needs both reviewers' unchanged probes
and verdicts. A separate root route check passed one actual route-tree/member/
emergency-leaf jsdom scenario with candidate06: context503 preserved the safety
banner, recovery admitted the member form, and emergency navigation/return
retained the draft after revalidation. HTTP and unrelated console leaf were
stubbed, scrollTo was unimplemented in jsdom, and no full TypeScript/native
browser/AT result followed. That route result has not yet been rerun on07.
