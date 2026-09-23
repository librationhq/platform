# Independent member-session review two — 2026-09-15

The frozen backend is suitable for continued bounded fictional preparation. I
found no established blocking defect in the identity/session primitive against
the assigned interface. This is not approval to land, activate real users, or
claim authenticated report intake or member-record continuity is complete.

Reviewer: `/root/member_session_review_two`, a nonauthor of the candidate. I
read no peer review and changed no candidate, product, canon, Git state, or
runtime fixture. This report is T0/off-cliff, exchange-only. Served-model and
reasoning-effort metadata were not independently exposed to this review, so I
make no claim about model identity or relative capability.

## Basis and exact evidence

I read the full goal-objective attachment, the packet's `INTERFACE.md`, backend
`REPORT.md`, candidate `member_session.py`, `member_sessions.prospective.sql`,
ordinary tests, fixture, runtime harness and its transaction dependencies. I
consulted the finite architecture spans covering intake, own-record/appeal
continuity and the durable-key law (§§5.0, 5.7, 7.1). The repository door and
Codex adapter were read; current task boundaries supersede their older
operational instructions. No status tool, scanner or full oracle was run.

The two pin readings returned:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
```

I independently recalculated the 14 `sources.json` input hashes, the harness
hash, the equality of `run02/inputs.json` to the manifest, and the nine recorded
repository-module bindings in `run02/runtime-sources.json`. There was no
disagreement. These are filesystem/evidence checks, not execution of the API.
The repeatable, finite instrument is `review-two/verify_bindings.py`; its
exit-0 output is preserved as `review-two/BINDINGS.json`.

| Artifact | SHA-256 |
|---|---|
| `backend/sources.json` | `86ca9e909d3ad44bc193d97be3045ba8c08aecc8c965a2a2a9828b9f96af7270` |
| `backend/files/packages/spine/api/member_session.py` | `68d7870e24998c0cdddec75f0ebb2224811e19dcac6dbede8420e116a0761b46` |
| `backend/member_sessions.prospective.sql` | `5394e65ca4bc685d4afb9649d9d09217cf9abe8a95c3b35607d4b07d1188f7d6` |
| `backend/run02/results.json` | `90de9df8be3b0d496d1486870c94520470475727a5d034b46544d359019fb26e` |
| `backend/run02/tests.txt` | `d12ee72c51658cb0e5329530c195f584242847cc21ed26f96bee4cf43d46fcc5` |

The maker's root-authorized `run02` reports **17 unittest methods: 17 passed,
0 failed, 0 errored, 0 skipped**. I read every method and its result line.
Subcases are not additional methods. The fixture uses existing 0001 and 0092
plus the unnumbered candidate, with an actual NOSUPERUSER/NOBYPASSRLS API role;
it is not the current migration chain. The capture reports stable inputs and
owned-worker removal. I have not independently measured current Docker state.

**My candidate/API/database runtime count is zero.** I performed only source,
hash and recorded-evidence review, plus a standard-library JSON control
described below. I do not relabel the maker's 17 methods as independent runtime.

## Findings against the interface

- **Identity continuity:** `(tenant_id, identity_namespace, subject)` is unique;
  the directory trigger freezes that tuple, member ID and creation time. Handles
  and display names may change without changing the member ID. Retaining the old
  identity row prevents delete/reinsert reuse of its subject. The rename and
  recycled-handle test exercises two distinct members: the new holder gets the
  new member ID while the original token remains tied to the original member.
  This meets the local foundation's durable-key requirement; it does not prove
  that a future IdP supplies a nonreassignable claim.
- **Tenant and credential boundaries:** session lookup uses both tenant and
  digest and joins the directory on tenant plus member ID. Foreign-tenant and
  public-session-ID tokens are refused. Both new tables force RLS, and the
  fixture grants the API directory reads and narrowly scoped session writes,
  not identity mutation. The token is generated from 32 random bytes; only its
  SHA-256 digest is stored. The returned UUID tuple is not accepted as a bearer.
- **Current eligibility:** each authenticated read checks revocation, expiry
  and `members.active`. The tests cover those refusals and reread display-name
  changes. Session identity, token digest and expiry cannot be changed through
  ordinary row updates; a revocation cannot be removed or rewritten. The table
  owner remains privileged; these triggers are not an impossibility proof
  against arbitrary owner DDL.
- **Durable logout:** cookie clearing follows the tenant transaction's
  successful exit, including COMMIT. The copied token then refuses; another
  separately issued session remains valid. The deferred-constraint test is a
  meaningful commit-failure witness: the operation returns unavailable, emits
  no clearing cookie, and the old session remains valid. Missing/malformed
  cookies can be cleared without inventing a successful database revocation.
- **Truthful absence and failure:** only absent credentials become `None`;
  presented invalid credentials refuse. Anonymous `/context` also verifies
  tenant availability, so a database failure does not become confirmed
  unverified mode. The transaction hook deliberately leaves database-error
  mapping to its caller. Successful responses use `no-store`.
- **Limited authority:** synthetic-local issuance is closed by synthetic-tenant
  status and the existing OIDC configuration/required predicates. Strict input
  and the custom validation path avoid echoing passwords. Cross-origin POSTs
  with a foreign Origin refuse; the cookie is Secure, HttpOnly, host-only and
  SameSite strict. The operator dependency does not accept the member token.
  No enrollment, proofing, report acceptance or operator act is added.

## Limits that must survive composition

These are integration and real-use obligations, not newly discovered founder
forks or reasons to claim the bounded primitive failed its stated scope.

1. **Authentication is read at one statement snapshot.**
   `member_in_transaction` does not lock the directory/session through a later
   report mutation. `/context` followed by a POST also allows an intervening
   browser-cookie change. The report endpoint must bind its intended scope to
   the actual resolved tenant/member/session and reject a mismatch rather than
   relabel old text as a different person's report. Its action boundary must
   define and test concurrency with logout, expiry and directory deactivation.
   Merely calling `optional_member` before a later independent transaction
   does not establish that property.
2. **Issuance posture and ongoing credential validity differ.** The local-login
   predicates prevent new issuance when the tenant ceases to be synthetic or
   SSO becomes configured/required. Existing valid local cookies are not
   invalidated by those predicates in `member_in_transaction`. Separately,
   deactivation followed by reactivation permits an otherwise unexpired,
   unrevoked token again, as the maker explicitly discloses. A real activation,
   credential-reset or deprovisioning procedure cannot assume either event
   revoked sessions. It needs an explicit revocation/reset discipline and
   transition tests before crossing that boundary.
3. **Retention has not been designed here.** Member subjects and session rows
   are retained by triggers; session expiry only changes authentication
   eligibility. This is neither a production retention policy nor evidence of
   person-data erasure. Preserve nonreassignment without carrying permanent raw
   identity/session storage into real use by accident. Resolve it in the
   authorized data-lifecycle work; this review grants no work on parked P0.
4. **The member journeys remain separate work.** No own-record query, redacted
   access event, anchored/unanchored appeal or departed-member proofing path is
   exercised by these tests. A stable identity makes those possible; it does
   not implement them. Frontend validation and API display-name limits also
   need an explicit Unicode-compatible interface test when composed.
5. **Deployment and operational qualification remain unestablished.** No
   browser/HTTPS/proxy-origin qualification, timing-oracle resistance,
   rate-limit policy, IdP qualification or current-migration/full-oracle result
   follows. The 12-hour lifetime remains a fictional prototype value.

The most useful next regression is an actual report transaction preceded by a
confirmed member scope, followed by a cookie/session change before the POST.
It must refuse the stale scope, write no misattributed receipt/report and retain
an honest client recovery state. Complement it with explicit absent-cookie
unverified intake, invalid-cookie refusal, same-member/new-session refusal,
and logout/deactivation scheduling at the chosen acceptance boundary. None of
these has been executed by this reviewer.

## Investigative correction and stop

I initially considered whether nested JSON could escape `_login_body`'s
validation handling through `RecursionError` despite its 2048-byte cap. A
standard-library-only Python 3.12.14 control parsed 1000 nested arrays (2001
bytes) and 1023 nested arrays (2047 bytes) successfully. I therefore withdrew
the hypothesis: I have no demonstrated in-cap parser failure and raise none.
This control imported no candidate or API and allocated no service.

Review complete at the bound hashes above. No new runtime is armed. Root's
next action is integration with the report/client owner boundary, followed by
appropriate independent verification. No parked package, hold, reserved
enactment or stopped ground/quarantine task was advanced.

APPROVED FOR BOUNDED PREPARATION
