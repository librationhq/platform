# Independent member-report binding review two

Reviewer: `/root/member_binding_review_two`, 2026-09-15. I built none of the
candidate and read no other review of it. This is T0, off-cliff, exchange-only
source/evidence review. The actual authentication, person-data and deployment
changes remain gated. I executed zero API/database tests and imported no
application module. No Git, provider, vault, sealed-source, parked-package or
service-stopped investigation work was performed.

I found no material defect in the bounded member-binding delta that requires
refusing further fictional preparation. This is not a landing approval, complete
receipt-backend approval, or real-use authorization.

## What I checked

I read the full goal objective, campaign handoff and Codex adapter; verified the
Card and Vision pins; read the prospective member interface, this packet's
README, CURE_REVIEW, both diffs, full receipt module, full member-session module,
both test modules, runtime harness and fixture SQL. I inspected the changed API
edge and its input/output and SMS callers; the tenant owner and database helper;
ARCHITECTURE §§5.0 and 7.1–7.2; the receipt input view and raw-source guard; and
the existing intake producer that propagates provenance into report staging.
Finite existing API/SMS/intake tests and selected downstream readers informed the
compatibility assessment; this was not a repository-wide caller census.

`EVIDENCE-CHECK.json` records my finite digest and metadata checks. The ten
selected source/schema files all match the current and captured runtime
manifest. The current manifest equals `candidate01/inputs.json`. It lists 237
inputs and 133 SQL entries: the disclosed historical 130 plus member SQL,
fixture grants and the INSERT witness. I did not read or rehash all 237 sources.
All 88 loaded-module descriptors in the child record match the captured
manifest; that is descriptor reconciliation, not a fresh execution.

The candidate capture names 14 distinct selected methods and the test log has
14 corresponding `ok` lines. Child results report 14 run, 0 failures, 0 errors,
0 skips. Parent results report success, unchanged inputs, removed owned worker,
and 17.311141666956246 seconds. Those are the root's recorded runtime results;
my independent runtime count is zero. The ASGI transport, real PostgreSQL and
NOSUPERUSER/NOBYPASSRLS assertions are visible in the actual harness and tests.
There is no public HTTP listener, native browser, pooler, current-migration or
full-oracle qualification here.

The preserved baseline log reports 12 passes and two failures. One is the real
post-advisory-wait revocation failure: HTTP 200 and one receipt after revocation
committed while the request waited. The other compares resolver XID 907 with a
later receipt-row version's xmin 911. The revised fixture records the actual
INSERT's `pg_current_xact_id()` in a separate AFTER INSERT witness, and the test
compares that full XID with the real resolver transaction. It does not modify
the receipt or bypass acceptance/admission. The application role has no direct
write grant on that witness. This is a justified instrument correction, not
evidence that the original transaction was wrong. Comparing current source to
the preserved baseline, the app's AST is unchanged and only `accept_receipt`
changes in the receipt module. The lock-wait test itself is unchanged.

The initial member feature's thirteen methods were not demonstrated red against
the pre-feature implementation by this record. The narrower lock-order cure
does have the preserved failing and passing runtime witness. Neither sequence
is committed red-before-green history.

## Binding and replay

`create_report` obtains the tenant from server configuration, canonicalizes it,
captures the presented cookie, and rejects multiple scope header values. It
does not accept a body-supplied tenant, tier, member or provenance. The member
resolver runs within the independently owned receipt transaction, after the
request-key advisory wait and before lookup or insertion. The callback is an
internal adapter argument; the HTTP body cannot invoke or replace it.

The cookie is the bearer. The header is only the exact tenant/session
precondition. A known session UUID or a foreign/stale header cannot authenticate
anything. A present invalid/expired/revoked cookie refuses with 401; a valid
cookie with missing or mismatched scope refuses with 409. Missing cookie plus
explicit unverified scope is allowed; cookie-free, header-free legacy intake
retains its original unverified class. A switched cookie cannot silently bind
old client intent to the newly signed-in member.

For a valid member, the stored reporter reference is the immutable tenant-bound
member UUID and the tier is `authenticated_member`. The body's contact string
cannot impersonate the reporter. Handle/display rename does not change the
durable identity. This uses the member table's retained identity mapping rather
than email, handle or session ID as the person key. It grants no operator role.

Replay compares the existing normalized external input plus tier and stored
session scope. The reporter reference participates in external-input comparison.
Thus an anonymous UUID-shaped contact cannot retrieve a member receipt, another
member cannot replay it, and a new session of the same member cannot revive the
old request identity. Changing an ignored, otherwise valid contact field during
the same authenticated session leaves the retry equivalent. No-header legacy
and explicitly scoped anonymous requests deliberately remain different retry
classes. Missing or retired comparison data refuses instead of relabeling it.

Old internal callers may omit the optional binding callback. SMS continues to
use the same receipt entry point with `unverified` tier and its endpoint fact as
provenance; no member cookie is promoted into SMS identity. The newly strict
tier/scope retry comparison applies to all callers, so an adapter that changes
its witnessed tier under an old request ID now gets a mismatch rather than
silently replaying. That is consistent with truthful provenance, but the full
existing caller regression suite was not executed in this review.

## Failure and acceptance boundaries

HTTP authentication exceptions propagate through transaction rollback. Receipt
input mismatch/unavailability stays a non-disclosing 409. The outer handler
maps database, transaction and configuration failures to a fixed 503 that says
receipt could not be confirmed. It does not claim the report was rejected or
safe to replace. A confirmed acceptance commit followed by admission/status
failure retains the accepted receipt ID and reports unavailable admission; that
distinction remains in the existing receipt implementation.

The cure addresses the observed request-lock wait because READ COMMITTED takes
the member lookup snapshot after that wait. It does not hold member/session row
locks through commit. Revocation, deactivation or expiry after the successful
member read can still precede a later acceptance commit. Other waits can occur
after that read. I have not run that remaining schedule. The source makes its
possibility clear and both packet records disclose it.

Accordingly, this verdict covers statement-snapshot authentication and the
specific cured wait ordering. It does not establish “all work completing after
logout is refused,” cancellation of already accepted reports, or current
membership serialized with every acceptance commit. Any later action requiring
current authorization at its effect boundary must establish that guarantee in
its own consumer. The known limit must stay visible during frontend composition
and before anyone declares the full acceptance journey complete.

## Retention and integration conditions

The session scope is not merely transient request metadata. `_bind_report_member`
adds it to source provenance; the existing `intake_report` copies the complete
provenance into the staged `report.received` payload. Therefore a successful
future fold can make it durable proof metadata. The value is a public scope UUID,
not the bearer or its digest, but it still correlates reports made in one
session. The member SQL also retains identity/session rows and refuses deletion.
This review establishes neither a lawful retention schedule nor deletion/shred
qualification for these representations. Fictional preparation does not grant
real-person retention or a new data purpose.

The report, overflow and quarantine source view is the replay authority. Its
existing transfer integrity, comparison retirement and normalizer-version
mechanisms are dependencies; this delta does not requalify them. I did not retry
the service-stopped ground-subject or quarantine-normalizer tasks. Their status
is unchanged by any passing member-binding test or by this review.

An authenticated reporter UUID is not a contact endpoint. The member directory
currently has no qualified member contact resolution, own-record API, inbox,
appeal or departed-member recovery flow. Ignoring a self-asserted authenticated
contact avoids confusing contact claims with principal identity, but does not
complete human reach-back. Downstream identity joins must use the tenant/member
mapping and preserve shield restrictions; they cannot equate an unverified
UUID-shaped string with an authenticated principal. No joined end-to-end or
protected-read qualification follows from storing this ID.

Before landing or claiming the complete journey, the root still owes frontend
composition and independent interaction verification, applicable existing
regressions, current ordered migration integration, full oracle, required
reviews/enactment, and resolution of the disclosed action/retention/downstream
limits appropriate to the claim. This approval does not erase any actual
refusal on a dependency or reserve a future landing verdict.

## Exact reviewed bindings

| Artifact | SHA-256 |
|---|---|
| app.py | `e1537d40f6e9ce3c529eb2d6a36987379125b4e344f73f4d9bbbefccfc3fedb4` |
| receipt_intake.py | `1d9f1c04adabfcc54d98b33a3a1713fcd0decbd8f9f5b84306c2d6415cc8bae6` |
| member_session.py | `68d7870e24998c0cdddec75f0ebb2224811e19dcac6dbede8420e116a0761b46` |
| test_member_report_binding.py | `9fe38d13fd8378ee2f2ede15039966869bf8d5cdc941778e000c9fd4bde3dfc2` |
| test_member_report_lock_wait.py | `cfbb0d4034d790aa3f2387b7d84a77d4a5a60a7f7402d2aaa6bf2aed206fec92` |
| runtime-insert-witness.sql | `1ffb84f14667f67214b7b743a934c406afc06e07bb7f6e94b87b6a14d2afa9e0` |
| runtime-sources.json / candidate01/inputs.json | `d6a300840f315f5c1dde514b84f94518c226f6f41738c633b0fac664b5dc5f44` |
| run.py | `bc4865ad7341dfed2b4781e11d53e6f74b7dde8b35863a75beaedee503d9612b` |
| candidate01/results.json | `a10886e73cac5a18783a3feb3d937b3c35a4ab632894dc1b4e9ab5da79bf3ad4` |
| candidate01/tests.txt | `7ff8e7d926c855e2cf5fe0df062b35739f46906c09250cb157eb9d9cf83a670b` |

The remaining finite hashes and definitions are in `EVIDENCE-CHECK.json`.
Review preparation stops here; next action belongs to the root's bounded
integration work. No independent runtime is pending under my ownership.

APPROVED FOR BOUNDED PREPARATION
