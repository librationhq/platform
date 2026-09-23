# Member and report continuity — source assessment, 15 September 2026

T0, off-cliff, report-only. This report is the only authored artifact. No product,
canon, service, account, provider, configuration, vault or parked package was
changed or exercised. No Git command, runtime import, test or oracle ran.

**Recommendation:** prepare a fictional local member-session slice, then bind the
R3 in-memory submission owner to its witnessed scope. Member authentication and
scope invalidation are current obligations. Durable offline draft storage is
not the next obligation; H-17 expressly keeps the signed offline envelope dormant.
No new founder fork is needed to make that distinction.

## What is already committed

- `GROUNDWORK.md:206` includes the member report, member inbox and local auth in
  Phase 1; SSO is excluded there and placed in Phase 2 (`:352`). The operator
  OIDC implementation is evidence of an existing operator mechanism, not evidence
  that the member boundary has been built.
- `ARCHITECTURE.md:95` admits both authenticated-member and unverified intake;
  provenance is not a verdict. Adding member login must preserve the lawful
  unverified path rather than making all reporting require an institutional seat.
- `ARCHITECTURE.md:1803` requires every durable person-bound record to use the
  tenant-scoped, non-reassignable subject. A new subject with an old display
  name is a new person; a rename with the same subject preserves continuity.
  Subject absence and collisions must refuse visibly. Email is not that key.
- `ARCHITECTURE.md:1028` commits anchored and unanchored appeals;
  `:1061` preserves an identity-verified non-SSO door for departed members.
  `:1084` commits own notices, delivery states and report dispositions, redacted
  of others' person-data, with `access.member_view` logging. A report receipt
  is neither authority to read another person's record nor proof that this
  member experience exists.
- `ARCHITECTURE.md:220` requires honest client-queue mortality and a manual path.
  `:1636` explicitly calls H-17 dormant: signed immutable reporter bytes,
  separated local derivations, policy/template versions, attestation slots,
  encryption, expiry, monotonic sequence and idempotent reconnection. Nothing in
  that contract requires introducing browser persistence to finish local auth.

## What these sources actually contain

There is no `web/src/App.tsx` in the finite web filename listing. The application
mount is `web/src/main.tsx:7`; `web/src/router.tsx:62` owns the shared root and
mounts the report page at `/` (`:75`). These files have no member-session owner.
The live `web/src/ReportPage.tsx:11` expressly identifies its contact as
self-asserted/unverified and says local auth must replace the constant.

The inspected candidate is
`exchange/r3-intake-client-2026-09-15/v5/files/web/src/`. Its
`reportSubmission.ts:65` promises route-remount survival only; `:108` freezes
the fictional email into the external request; `:140` drops text and retained
request after a valid receipt. Its module singleton (`:152`) has no tenant,
subject, session generation, reset or disposal boundary. `ReportPage.tsx:7`
can accept an injected owner, so an app-level scope owner can replace that
singleton without rewriting the receipt state machine. The README explicitly
defers campus/session switching until actual invalidation exists. The page
discloses reload/tab-close loss (`ReportPage.tsx:92`). These are source facts;
the README's earlier test claims were not independently rerun here.

`packages/spine/api/session.py` provides a reusable *pattern*: signed tenant-bound
cookie (`:301`), server-only identity guard (`:521`), live active-directory read
on each request (`:488`), a server-derived whoami (`:666`), and an OIDC callback
that validates identity before resolving an existing institutional seat (`:745`).
`oidc.py:369` checks signature, exact issuer, audience/authorized party, expiry,
nonce and a nonempty subject. Member roles must remain separate from operator
seats; reusing transport/validation does not grant operator authority.

Two limits are explicit: operator logout only deletes the browser cookie and a
copied token remains valid until expiry (`session.py:830`, 12-hour TTL at `:199`);
the OIDC flow nonce is bound but not single-use (`:774`). `oidc.py:49` provides
neither refresh tokens nor IdP logout. Therefore browser state disposal is a
necessary client privacy boundary, not server revocation. A member implementation
must state its actual revocation guarantee and cannot advertise global logout
by copying this endpoint unchanged.

## Next concrete implementation and acceptance basis

Prepare one bounded member-session and report-scope candidate using fictional
fixtures. The server witnesses the tenant and immutable member subject and sets
the authenticated provenance; client fields cannot assert either. An app owner
injects one R3 submission instance for the confirmed tenant/member/session
generation. Route changes within that scope retain it. Logout, expiry/revocation
and identity/tenant change invalidate it, suppress late callbacks, and prevent
old bytes or receipts appearing or being retried in a new scope. Uncertain
session revalidation blocks access/send until the same scope is confirmed.
Preserve the distinct unverified intake path and the existing no-persistence
disclosure. The eventual auth change is a gated change, not this report's T0.

Required acceptance cases for that candidate:

1. Forged, missing, expired, disabled or foreign-tenant member credentials cannot
   witness a member; client-supplied identity/tier cannot override the server;
   member credentials never authorize operator acts. Unverified reports still
   enter with their truthful tier.
2. Same subject/new display name retains own-record linkage; recycled name/new
   subject does not; missing subject and duplicate-subject collisions refuse.
3. Same confirmed scope survives route remount and suppresses double-send;
   uncertainty retries the exact request ID and immutable external bytes.
4. During an in-flight request, logout or scope change removes access to the old
   narrative, affirmative choice, receipt and retry identity. A late success,
   failure or timeout cannot restore them or mutate the new owner's state.
5. A new member/tenant cannot read or retry an old receipt merely by presenting
   its ID. Own-record access checks tenant and subject and logs the access;
   receipt confirmation must not stand in for that protected read.
6. Actual server logout/expiry/revocation behavior matches its stated guarantee,
   including a copied pre-logout cookie. Client cleanup alone does not pass a
   server-revocation claim. Session uncertainty makes no false saved/unsaved claim.
7. No narrative, contact, request or receipt enters browser persistence. The
   existing cold-state loss disclosure, receipt/admission distinction, malformed
   receipt refusal, immediate emergency guidance and keyboard/status behavior
   survive composition with the real route tree.

Run these first against fictional local fixtures with no vendor integration.
They are proposed checks, not results. Own-record, inbox, appeal and the
departed-member door remain required consumers; this slice alone would not
complete them or activate H-17. The next action is root review and selection of
this bounded candidate. This delegated source investigation stops here.

## Pin output observed

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
```
