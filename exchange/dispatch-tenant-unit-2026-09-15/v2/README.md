# Dispatcher refusal reauthentication

T0/off-cliff exchange successor. Detailed target-state refusals now pass the
current session/directory guard inside the held tenant transaction before their
details escape. The existing successful path and HTTP403/404/409 meanings for a
valid session remain. An expired or otherwise unwitnessed session receives the
existing flat401. No permission, wording, schema, provider or landing changes.

The initial three-target candidate is REFUSED/P1 by reviewerONE. Actual page
and card lock waits yielded target-specific409/403 after cookie expiry without
another verification. Both preparation/final page paths failed; the other-seat
assignment refusal failed too. Identical probes reproduce the gap in the parent
API. No rejected HTTP request recorded an action; page history contained only
the legitimate blocking performer's event. The reports preserve the precise
limited disclosures rather than claiming a full row or actor leaked.

Inside `_dispatch_review_or_act`, a narrow inner handler for existing mapped
LookupError/PermissionError/ValueError calls the existing same-connection guard
and reraises. The owner still encloses this check and rolls back the refused
unit; no simultaneous second checkout is introduced. Unknown database errors
remain errors. Existing outer mappings still include COMMIT. No other runtime
function changes. This is a measured refusal-path cure, not a claim that every
platform endpoint or authorization dimension is complete.

Source manifest:
`351f462cc96b4f2ad8d3a42a9cbc40fa52999717b52c4a464967216d47c62112`.
Two-target successor patch:
`08efbcbdfac4bf8935b45e41c527749691f35762050d61d8789f54a5001b9aab`.
Cumulative three-target dispatcher patch:
`02ecc49720aaaa5867f308e653bb51202a83ed4359cf9fdd5dff4f648b8ee62c`.
The60 selected files retain all parent dependencies; both patches reconstruct
exact bytes with zero fuzz/offset;57 selected Python files compile. The ordinary
dispatcher fixture remains unchanged from the initial candidate.

The two failing independent methods and their wait helper are adopted with
identical ASTs into the ordinary transaction test class. `probe-authorship.json`
credits `/root/approval_code_review_one`. Their `pool` name aliases the existing
maintained `_pooled` owner-checking fixture. That reviewer can recheck the exact
finding, but cannot count as maker-of-none for the entire successor containing
their tests. The original P1 refusal and other review's initial approval remain
unchanged; neither is silently transferred to this source.

`candidate01`:5/5 actual PostgreSQL methods pass,16.418s,280 recorded inputs
unchanged. The prior three controls and both exact new regressions all run:
expired page preparation/final and other-assignee refusal now401; valid controls
still409/403, with no extra HTTP action/event. The five-act roundtrip, original
card-wait expiry/disable checks and exact deferred23514 rollback/recovery retain
their passing assertions. Counts include subtests and reused existing methods;
five methods are not represented as five independent journeys.

Ordinary module discovery finds26 unique cases across the unchanged base
dispatcher21 and revised transaction5. The unchanged collection method passes
over those two files; lifecycle checking passes on the one newly revised test
file. No repository scan or full oracle ran. Runtime uses historical127,
cached PG18.6, Python3.12.14, one app-role client-pool backend and owned loopback
worker4320/9821 with the usual no-pull/resource/label checks. Final worker absence
and volume removal are recorded. No other runtime or source changed.

Independent successor reviews remain owed. Every other API/worker unit, complete
role/zone/officer access, actual server transaction pooling, current migration
qualification, the separate UUID cure, strict wire/event P0 and full-platform
acceptance remain outside this candidate. Parked packages and all founder
reserved acts remain untouched.
