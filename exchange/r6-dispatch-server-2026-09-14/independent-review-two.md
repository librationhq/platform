# R6 dispatch server — independent review two

Report-only T0/off-cliff preparation by `/root/r6_combined_review_two`.
I authored neither backend candidate. This review covers the four-file dispatch
delta under the approved Q6 exact-review design and selected D10 wording
boundary. It does not review the still-changing dispatch client, requalify the
unchanged contact predecessor, or substitute for the full oracle, formal door,
reserved enactment or actual landing.

## Exact subject

- Cumulative ten-target patch: `candidate.patch`, SHA-256
  `72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc`.
- Own four-target delta: `dispatch-only.patch`, SHA-256
  `8e021360969c705e9a625202da10237741818ce14dccf137a47905d4e5fac7e8`.
- Unchanged contact predecessor:
  `a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`.

I independently reconstructed the full patch from the named original bytes and
the delta from the named predecessor bytes in separate temporary exchange
directories. Both produced all ten exact candidate hashes in the source
manifest. Every original source hash remained unchanged. AST comparison of
the console predecessor and candidate confines changed existing classes and
functions to the four dispatch request models and five final routes; new
classes/functions are the four review models, common handler and five review
routes. The unrelated contact implementation is not changed by this delta.
Evidence: `reviewer-two/source-verification.json`, SHA
`412a7508ea0866b7c1a9bbd178ab692626d2ce89238ab8dec17385d47b3685bb`.

## Independent checks and their limits

I read the current helper and API changes, existing assignment/page stores,
work-order movement and polling paths, state-transition engine, relevant
folding/read contracts, changed maintained tests, and final maker capture.
I then wrote three finite real-PostgreSQL probes in `reviewer-two/probe-v2.py`:

1. Hold the target card with a separate transaction, start an actual HTTP
   assignment, observe that request waiting through `pg_blocking_pids`, then
   release the lock. The recorded `assigned_at` is after the observed release,
   and a seven-minute proposal yields exactly 420 seconds between assignment
   and deadline. Exactly one assignment event is staged.
2. Hold the work-order row, start an HTTP self acknowledgment that acquires the
   card first and then actually waits on that row, and invoke the real existing
   `close_work_order` on the holder connection. That close finishes and commits
   while the review holds the card. The old review promising `in_progress`
   receives 409, leaving the assignment `assigned` and card at `owner_assigned`.
   A fresh review correctly predicts `acknowledged` for the own-store closure;
   confirmation produces that state, never `work_done`.
3. Create two latest closed work-order rows with tied creation times and
   different recorded closure sources. Review refuses with 409, no new event
   and no assignment change. Giving the own-store closure a unique later time
   allows a fresh review and acknowledgment without manufacturing `work_done`.

Command and result:

```text
python3 -B exchange/r6-dispatch-server-2026-09-14/reviewer-two/run-v2.py --worker 4275
Python 3.14.3; worker=4275; candidate=True
Ran 3 tests in 15.441s
OK
Owned PostgreSQL container absent after label-checked cleanup.
```

Capture: `reviewer-two/result-v2.txt`, SHA
`b8487c40cf456b016a0f4456515ca340c9e2a614c78ace9939c6ca8bfaecee94`.
Probe: SHA `f17a9e4dd7c197a9132a52a1d0d8fc819ff2f4a8317d9f140c1e519c7000ff02`.
Worker 4275 was checked absent before each run, loopback-only, resource limited,
`--pull=never`, labeled `r6-dispatch-reviewer-two`, and removed only after its
owner label matched. Other workers were not stopped. No provider or real data.

The first run's ambiguity case passed, but two later tests hit **my test
helper bug**: `_outcome` collided with `unittest.TestCase`'s internal instance
attribute. That is not a product failure. I preserved `probe.py` and
`result.txt` (capture SHA
`3a118bd7227aa43d5722e22fc74f1e7d04efd9fd9b5be6757c5577b4db01df19`),
renamed only that helper and its calls to `_finish_request` in v2, and reran.
Owned resources were removed after both runs. I did not weaken any assertion.

The maker's final capture records 16 current review tests passing in 19.604s.
The preceding 65-test capture is from before the narrowed public shape and is
not a new 65-test run on these final bytes. Neither is my independent run. I
reviewed their coverage and do not merge the populations into an inflated
qualification claim. My probes use the existing elevated local test role;
they do not qualify least-privilege production grants, managed PostgreSQL,
CI Python 3.12, live identity-provider semantics, or sustained load.

## Authorization, state and transaction assessment

All five final HTTP bodies require a commitment and forbid extra fields.
Review preparation is an explicitly separate read-only endpoint. The actor is
the witnessed cookie principal, never a body claim. The hidden HMAC input
contains the active assignment records and proposed assignee's actual operator
UUID, so replacing the proposed directory row under an identical handle does
not preserve the review. Public proposed-assignee context stays at handle and
active state; private staff history does not become a new public read.

The initial assignment lookup only identifies the card to lock. After card
`FOR UPDATE`, named and active assignment rows are read/locked again, ordered
by UUID. A named historical assignment cannot become an instruction to act on
its replacement. Self acknowledgment remains the assignee's own act; on-behalf
closure retains the actual dispatcher and distinct absent assignee; reassign
still refuses acknowledged work. Terminal-card and existing seat-validation
rules remain. The stricter integer wire shape keeps the existing numerical
range and prevents coercion from making the reviewed JSON value differ in kind
from the accepted minutes; it does not introduce a new response-time policy.
Reason strings retain their existing characters and plain/visible-line rules.

Card-first locking is compatible with the existing assignment stores. Page
acknowledgment locks its page and then directory/campus inputs; it does not
gain an unnecessary card read. Self-acknowledgment also locks the relevant
work-order rows and selected closure staging fact. The work-order/card FK
blocks insertion of a new work order behind the card update lock. Existing
polling takes card then work order; existing own-store movement finishes
without seeking the card, as independently exercised above. This is a finite
check of those actual paths, not a proof against every future writer or a
malicious database owner. Folding retains staging rows; it does not remove the
closure evidence the existing store reads.

Actor and proposed-seat rows are held in UUID order, then campus. The same
request cookie is checked again after these input waits, before an eligible
review is returned or the business act is attempted. A matching signed entry
identity cannot bypass current directory inactivity or cookie expiry. The
locked five-field actor must equal both entry and refreshed identities, and
the refreshed key is used for comparison. Same-principal reauthentication is
not a new permission or a minted review TTL. Role expansion, durable session
epochs and privileged account setup remain outside this change.

The state prediction for self acknowledgment matches the existing store's
secondary effects: only active/owner-assigned cards enter the catch-up;
`status_synced` advances to in-progress; only the recorded poll closure can
advance to work-done. An own-store closure does not become a foreign completed
job. Tied latest work-order creation times are an actual ambiguity in the
existing store's ordering. Refusing that precondition is a narrow honesty
requirement of exact review, not a new choice of closure policy or a silent
winner. The independent tied/untied control demonstrates the intended boundary.
Likewise, the unassigned-placeholder/live-row combination is refused rather
than allowing a card-keyed store to affect a different live assignment.

Verification and the existing store act share the outer transaction; nested
store transactions are savepoints. Locks remain through the state CAS and its
event staging, and commit exits before a successful HTTP return. On-page,
assignment, reassign and on-behalf results preserve the existing business
outcomes. Self acknowledgment adds the already-established signer handle for
client verification. No response asserts contact, problem resolution, external
delivery, or a folded seal. A page acknowledgment leaves the underlying issue
open. Exceptions before or within the transaction refuse or roll back; an
unexpected transport/server failure must remain an unknown outcome to the
client. This packet does not provide a durable same-intent receipt or prove
reconciliation after browser reload or a separate client.

## Exact new wording classification

`This dispatch review cannot be used for this action. This attempt did not
record the action. Review it again before confirming.` is **new maker-authored,
delegated routine refusal/status and recovery wording** under the selected D10
boundary. Each helper path using it rejects before the business call, and
the common handler's transaction encloses confirmation and act. The sentence
speaks only about this refused attempt; it does not claim another actor did
nothing or that the underlying problem is resolved. It changes no approver,
recipient, permission, evidence class or consequence.

`A dispatch review requires its server binding key.` is **new maker-authored
routine internal failure text**, describing a missing server prerequisite,
not granting a key or promising security. Existing assignee/history/state,
flat-miss and visible-reason refusals retain their existing behavioral basis;
the dynamic terminal diagnostic's act identifier is a machine identifier, not
a new policy. JSON field names and state values describe the existing machine
records, not new protective guidance.

These classifications do not enact D10, seat exact wording automatically,
change the copy safeguard, or attribute these new sentences to the founder.
The applicable two independent copy reviews, catalog/evidence binding and
reserved initial enactment still apply. No additional consequential wording
in the moving client is approved by this backend review.

## Contract clarification and retained dependencies

I reported one narrow README contract correction to root: the assign success
sketch says `assignment_id: new_id`, but the supported unassigned-placeholder
leg updates and returns the **existing** placeholder UUID. The existing
`assign_card` SQL makes this explicit; reassign does mint a new row. This does
not require a product change. The contract/client must accept the reviewed
placeholder ID when present and a minted assignment ID otherwise; it must not
require a different UUID in both cases.

The cumulative patch's unchanged contact predecessor is only a composition
anchor here. Root is coordinating a separate contact-retention cure. This
report does not requalify those copied contact files or bless their unchanged
limitations, and it is not approval of an integrated client/server/cure tree.
No protected/vault/parked content, full-oracle scanner, product source, Git
state, remote, provider, secret, account, repository setting or deployment was
changed. Final source bindings and the contract clarification disposition are
recorded below before the bounded verdict.

## Final disposition

Root accepted the placeholder-ID correction and directed that it be appended
to the maker README without a candidate-code change. Root also relayed the
client maker's statement that its current logic already preserves an explicitly
reviewed placeholder ID. I have not reviewed that moving client, so this relay
is not client qualification. The exact backend return behavior, stated above,
is the contract this review supports; the misleading `new_id` shorthand is
not accepted as a newly minted-ID guarantee.

Final direct SHA-256 reads still return cumulative
`72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc`
and own dispatch delta
`8e021360969c705e9a625202da10237741818ce14dccf137a47905d4e5fac7e8`.
There is no remaining material refusal in this **bounded dispatch-delta
review**. The explicit predecessor, integration, durable-recovery, runtime,
copy-enactment and full-oracle limits above remain. This is a review verdict,
not permission to publish or land. Root's next action is to compose the
independently reviewed server/client candidates and separate contact cure,
then obtain evidence for that actual integrated subject. My review is complete.

SAFE TO LAND
