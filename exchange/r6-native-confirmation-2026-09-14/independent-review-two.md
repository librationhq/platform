# Independent combined R6 review — reviewer two

Report-only, T0/off-cliff review preparation by `/root/r6_combined_review_two`.
I made neither product candidate. This is a bounded review of the last-inch
contact-task adapter and shared confirmation component, not the formal door,
full oracle, enacted amendment, deployment, or completion of the other R6 paths.

## Frozen first reviewed subject and actual refusal

- Backend: `exchange/r6-last-inch-binding-2026-09-14/candidate.patch`,
  `a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`.
- Client v5: `candidate.patch`,
  `c0f6905e16132bdce2b673ed1a613cb291e2944469b8fc8bab30bf35a10df907`.
  The originally briefed `034479…` was superseded before I reviewed the client;
  it has no verdict from me.
- Exact reconstruction of the seven backend and five client targets was
  independently checked in a finite temporary exchange overlay:
  `reviewer-two-probe/patch-verification.json`. Every reconstructed target
  equalled its declared candidate bytes. The first reconstruction attempt
  inherited the enclosing repository and skipped the patches; the explicit
  byte assertion failed. I corrected the test's Git discovery ceiling and
  repeated it. Product source hashes remained their original values. That
  first failed instrumentation attempt is not a candidate test result.

**P2 — invalid calendar timestamps become established closure.**
`Escalations.tsx::isRecordedTime` accepts a timestamp matching its ISO-shaped
regular expression whenever `Date.parse` returns a finite value. JavaScript
normalizes impossible days. My unchanged v5 component probe supplied otherwise
matching 200 responses with `resolved_at` equal to
`2026-02-30T00:00:00Z` and `2026-02-29T00:00:00Z`. Both reached the completed
branch and rendered `The record is being reloaded.` instead of the required
unknown outcome. The same predicate validates review `opened_at`.

Evidence: `reviewer-two-probe/reviewer-two.test.tsx`, frozen component inputs
and their `frozen.json`, and `reviewer-two-probe/result.txt`. Command:

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-native-confirmation-2026-09-14/reviewer-two-probe/vitest.config.mjs
Tests  2 failed | 1 passed (3)
```

The two failures are the two invalid-calendar obligations. The passing case
independently checks a different race: rejection of an old cancelled review
request cannot clear a newer preparation's latch, display its stale error,
enable confirmation, or issue a third preparation. Node 22.23.2 / Vitest
4.1.10 / jsdom, fictional HTTP responses; this is not a browser or live server
integration test. Root was informed immediately and owns cure coordination.
Client v5 is **REFUSED** until corrected and rechecked. No SAFE is inferred
from the maker's preceding 66 component cases.

## Combined code review

I read the exact Q6 design addendum and control-copy candidate, the D10
boundary in the founder's wording packet, both candidates' product changes,
the existing session guard/WhoAmI implementation, the resolve transaction,
and the maintained changed tests.

The separate native `type="button"` controls prevent incidental form submit.
The opener retains its DOM identity, while a newly rendered final control
receives neither opener focus nor the opener's event. The review heading is
focused. There is no new duration, countdown, or key interception. Explicit
scalar task/actor/reason values define the client revision; an observed
change increments an epoch, including change-and-restore. A pending opening
has its own cancellation generation. A synchronous submission latch prevents
two activation events before React renders. Returning from a definite refusal
requires a new review; an uncertain/completed result remains locked for that
mounted component even after Back/Cancel. Component remount is not a durable
uncertainty ledger. Recovery after navigation and a durable exact-review
record remain later work; this candidate must not claim them.

The request body contains only the reviewed reason and opaque commitment,
never a chosen resolver. The review response checks exact keys, task context,
actor identity, reason, and commitment shape. The accepted close response
checks its exact task/person/notice/opening reason/high-need/resolver fields.
The calendar defect above is the specific exception to the intended strict
validation. Transport errors, unexpected status codes and malformed successes
remain unknown, whereas the named 401/404/409/422 statuses are pre-write
refusals in this handler's current control flow. Queue absence does not
establish this operator's success. The parent re-reads the queue only after
accepted closure and owns completion status/focus so removal of the task row
does not erase it.

On the server, review locks notice before task, then the current operator and
campus. The task's notice relationship is checked again after acquiring locks.
The same transaction retains input locks through the CAS and staged event.
The HMAC covers the serialized task, live actor, normalized reason and internal
card identity with a domain separator; the browser receives no new protected
fields. The cookie is reauthorized after lock waits, against the live directory,
and a current signing key is reread. Session expiry while waiting therefore
cannot be turned into a fresh grant. Same-principal reauthentication is not a
new action authority and this mechanism does not invent a review TTL. The
existing internal helper callers retain their prior contract; HTTP cannot omit
its commitment or choose actor fields. This is not a general redesign of role
grants, session revocation, policy epochs, RLS, or database credentials.

The existing one-close CAS and transaction still join the task update with its
`restore_reach.resolved` staging record. They do not prove contact, external
delivery, or a later folded event. Exact review reconstruction is not yet
persisted. I inspected the maker's lock/expiry/rollback test bodies but did not
rerun its PostgreSQL matrix; those reported executions remain maker evidence,
not my independent runtime measurements.

## Exact wording classification

These are classifications under the approved D10 boundary, not a claim that
D10 has already been enacted. Two required independent classifications,
catalog/evidence binding, the full oracle and reserved amendment conditions
remain. Agent-authored text must not acquire founder attribution from this
review.

| Exact candidate text | Classification and behavioral basis |
|---|---|
| `Review contact claim`; `Close this contact task`; `Back to edit`; `Cancel review` | Exact Q6 adopted labels. Opening/editing/cancelling makes no closure; final native activation submits the reviewed act. |
| `The review is unavailable.` | Exact Q2 W6 adopted text; invalid or unavailable review enables no final act. |
| `Person`; `Contact task`; `Notice`; `Opened`; `Why they are unreached`; `High need`; `Notice owner`; `Notice urgency`; `Harm correction`; `Notice state`; `Acting operator`; `Seat` | Delegated neutral field labels. They label existing server-provided context; no new privacy promise, threshold, recipient, or authority is introduced. |
| `Yes`; `No`; `Not available` | Delegated literal boolean and missing-context presentations. Null is not converted to false. |
| `The proposal changed. Return to editing and review it again.` | Delegated routine invalidation/recovery instruction, supported by the observed-epoch check. No assertion that a send or closure happened. |
| `The contact task changed. Reload the last inch before reviewing it again.` | Delegated routine stale-read instruction. A differing server task context refuses preparation rather than substituting it. |
| `The close request’s outcome is unknown. Check the task’s recorded outcome before taking another action.` | Delegated factual limitation and recovery instruction. It grants no new act or retry, and does not say a previous request failed. The mounted uncertain action stays locked. No claim of a completed reconciliation interface. |
| `The record is being reloaded.` | Delegated routine status. It is reached only after the accepted response triggers the parent reload; v5's date defect currently permits malformed evidence to reach it. |
| `The contact task was closed by {actorName}. Reloading the last inch.` | Delegated factual result plus loading status, not a change to closure consequences. Uses the reviewed actor whose handle matches the accepted response. Its result premise requires the timestamp cure. |
| `The contact task was closed by {actorName}. The last inch has been reloaded.` | Same delegated result with successful queue-read status. It says closure, never contact/delivery. |
| `The contact task was closed by {actorName}. The last inch could not be reloaded.` | Same delegated result, preserving the already-established act while admitting subsequent read failure. |
| `This contact-task review cannot be used for this closure. This attempt did not close the task. Review it again before confirming.` | Delegated factual refusal and recovery. All its server paths precede the CAS within the transaction, so this attempt has no close; it does not claim no other actor closed. This is neither new authority nor a revised approval consequence. |
| `Closing the last inch requires a visible reason.` | Existing exact API refusal reused for preparation, preserving the existing reason requirement; no new policy is introduced. |
| `A contact-task review requires its server binding key.`; `No readable contact task.`; `A contact-task review requires AUTOCOMMIT.`; `Incomplete contact-task review precondition.` | Routine implementation/refusal diagnostics. The unreadable-target `LookupError` becomes the existing flat HTTP miss. Other diagnostics describe invalid server/internal invocation conditions and convey no new authority or guarantee. |

The preserved `How you reached them, in your words`, `One person comes off the
last inch.`, and `your claim to have reached them — never a delivery the wire
proved` carry existing A43/A44 attribution. The existing `closed by {name} ·
reason required` class remains at the final control; Q6's explicit rule against
claiming a seal without its evidence supports removal of the old `· sealed`.
The obsolete `The hold is the weight.` is removed under explicit Q6 adoption.
These are not newly delegated protective instructions. A future change to the
meaning of any consequence, who can act/read, or what counts as contact would
remain reserved.

## Limits and next action

No product/canon/index/ref/remote edits, protected-file reads, real person data,
provider calls, purchases, deployment, parked-package access or full oracle.
No browser or assistive-technology qualification by this reviewer. Root's
separate browser observations are not silently claimed as mine. Review of a
fixed cure, including the same failed-date probes, is the next action.

NOT SAFE TO LAND

## Attribution correction after root's read-back

Root correctly challenged my table's description of `Closing the last inch
requires a visible reason.` as an existing exact API sentence. I reread the
unchanged `console_resolve_escalation` guard: it uses the longer lowercase
`closing the last inch carries its reason — how this person was reached, or
why the obligation is closed...` sentence. The concise sentence is **new
maker-proposed text**, not inherited exact wording. It remains eligible for
D10 routine validation-message delegation because it states the same existing
visible-reason requirement without changing who can close or what closure
means; it must carry maker/reviewer attribution, not an existing founder cite.
The original classification table above is preserved as the error's record.
This correction changes attribution, not the date defect or its refusal.

NOT SAFE TO LAND

## v6 cure review — supersedes only the client-v5 refusal

Final reviewed subjects:

- Unchanged seven-target backend patch:
  `a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`.
- Five-target client v6 patch:
  `73f81f6cd9a3779e45c2c07ee4177723a4c6444a926474a0187188f8afdf89de`.

I read the complete product delta from my frozen v5 copies. The time validator
now checks the Gregorian calendar, century/leap-year rule, year/month/day,
ordinary time-of-day bounds, fractional precision and numeric offset bounds
explicitly. It does not normalize a malformed date into a different date.
`ReviewConfirm` adds focused preparation/pending/result status before the
applicable recovery controls. Its cancellation generation, client revision
checks, synchronous submission latch and uncertain-result lock are unchanged.
The adapter supplies two new exact sentences, classified below. I independently
reconstructed all seven backend and five client targets again from their
unchanged source bytes and verified exact candidate hashes. No live product
application occurred.

My original three-case test file is byte-identical between the v5 and v6 runs
(SHA `a0229df863e31e32de9f26e29a42ae025e84e07c34eade9000ce20e54e1ce570`).
The two impossible-date checks that failed v5 now pass; the cancelled-request
race remains passing. The old generic race fixture omits the newly required
status-message props, so this unchanged replay is a runtime comparison, not
strict TypeScript qualification of that fixture. The separate new probe uses
the actual `ResolveAct` adapter, which supplies both messages.

The two additional independent component cases verify (1) focus on preparation,
submission and uncertain-result status, its DOM order before Cancel/Back, and
retained no-retry lock after dismissal; (2) acceptance of an actual Gregorian
leap day with Python-style six-digit fractions and positive/negative numeric
offsets. This tests both rejection and continued useful acceptance.

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-native-confirmation-2026-09-14/reviewer-two-probe-v6/vitest.config.mjs
Test Files  2 passed (2)
Tests  5 passed (5)
```

The population is two original date failures, one original cancellation race,
one new focus/recovery case, and one new valid-date case. Evidence:
`reviewer-two-probe-v6/result.txt` SHA
`efd4c7cde70d820496b6f64bb156ee8b23ad7783e347654f38690eb557791a61`;
source/probe hashes and exact patch reconstruction are in
`reviewer-two-probe-v6/verification.json`. These are my measurements under
Node 22.23.2 / Vitest 4.1.10 / jsdom. I did not claim the maker's 109-case
suite or its strict TypeScript result as my runs. No full oracle was run.

**Additional wording classification:** `The contact-task review is being
prepared.` and `The close request is in progress.` are eligible delegated
routine status sentences under D10. The former appears during the pending
read-only preparation request; the latter during the pending close request.
Neither promises success, human attention, contact, delivery, a seal or new
authority. Both remain maker-authored text requiring the applicable catalog
and two-reviewer evidence, never founder-attributed text. The earlier concise
visible-reason sentence remains **new maker-proposed routine validation copy**,
as corrected above; no old exact-wording attribution is restored.

The invalid-date refusal is cured on these v6 bytes. The independent focused
checks and code review disclose no remaining material refusal for this bounded
combined candidate. This verdict does not close the remaining R6 controls,
prove durable review reconstruction or uncertainty reconciliation, qualify
real assistive technology, establish live API/browser integration, replace
Q13's pending full-oracle boundary, enact any reserved amendment, or authorize
landing/deployment. Root retains those obligations and the other independent
review. Next: root combines exact-byte reviews and its separate browser evidence
before any wider acceptance claim. My bounded review is complete.

SAFE TO LAND
