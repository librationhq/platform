# Private structural member-opening preparation

T0/off-cliff, prospective exchange-only. This is an internal database transaction
rehearsal, not an HTTP/UI accepted-appeal endpoint, protected store, landing or
completed producer. `concern_ref` is required printable ASCII of 1–200 characters
and is trusted-storage input **unvalidated here**. No protected body is accepted,
read, copied or hashed. Actual shared-store/reference validation, the governed
expiring burst damper and departed-person proofing remain separate dependencies.

`candidate01/member_opening.py` exports:

```python
append_member_opening(conn, *, tenant_id, token, request_id, target, concern_ref)
```

The caller must already own the captured READ COMMITTED tenant transaction.
`target` is exactly one selected `appeal_member_targets` input dataclass:
UnanchoredTarget, ReportTarget, OriginCardTarget, DispositionTarget or NoticeTarget.
No caller-supplied member, resolved witness, validation flag, owner or grant is
accepted. Current identity is obtained from the actual bearer. One local savepoint
contains admissions and every write, so even a caller catching a failure cannot
commit a partial opening. Successful savepoint release retains admission locks
until outer completion; rollback invalidates the returned result. No implicit
outer commit, external action or fold/checkpoint is performed.

The returned frozen `OpeningResult` contains tenant/member/request/appeal/staging
UUIDs, database creation time, the exact original `ResolvedOpeningTarget`, frozen
`InitialAnswerDuty` and `replayed`. Initial duty means revision 1, not the latest
answer-duty state. It preserves waiting time, staging references, structural
digest and recorded time; owner, route and clock remain unconfigured. Flags say
structural record `recorded`, proof and protected-reference validation
`not_evaluated`, public acceptance and producer completion `False`. A stored event
row hash is local relationship metadata, not a verified seal or content-integrity
claim. A replay's original opening session is evidence, not the current credential.

Idempotency is the full typed `(tenant_id, durable_member_id, request_id)` key.
After current identity admission, a transaction advisory lock serializes this
key before lookup. Its signed 64-bit value is SHA256 of a domain separator and
the three normalized UUID bytes; neither concern content nor its reference is
hashed. A hash collision merely serializes different full keys. This avoids
upgrading shared member/session locks or allocating incomplete request rows.
Exact retries through a different current session return the original unit
without re-resolving changed source data. Changed target/ref raises flat
`OpeningConflict`; inconsistent retained metadata raises `OpeningStateError`.
This is durable idempotency, not a rate/burst policy. Compose one opening per
outer unit; any future batch needs globally ordered request/target fences.

Lock/write order is member SHARE → current session SHARE → request advisory
fence → selected target resolver's existing fences → new appeal → opened staging
→ initial responsibility → association. The resolver alone determines the optional
card FK: only OriginCardTarget has its separately fenced original card anchor;
report/disposition/notice IDs remain provenance, without a current/merged-card
substitution. Unanchored input requires no object. Existing receipt-before-card
order is preserved; no report or DEK row lock is added. Fresh actual authentication
follows the request fence and every final response query. Logical refusals recheck
credentials after the local rollback; database failures retain their actual type.
Final authentication failure rolls back the complete unit. This is immediate
admission, not a claim that a clock cannot expire before the caller commits.

`schema/opening_metadata.prospective.sql` adds one immutable typed association
table. Tenant-coherent member/session/appeal/card/initial-duty keys, exact target
shape checks, tenant RLS, parent/session/staging/duty agreement and ALWAYS
UPDATE/DELETE/TRUNCATE refusal guard it. Historical source IDs deliberately have
no live FK: source cleanup must not erase the admitted association. Staging is a
temporary source, never proof. The trusted INSERT role still supplies the target
facts; this table does not independently authenticate arbitrary privileged SQL.
All inherited PUBLIC and spine_app table rights are revoked; no new role or view
is introduced. Functions are SECURITY INVOKER trigger functions, not ordinary
callable writer interfaces. Fictional test grants belong to the runtime fixture.

SQL setup is the exact member-target 127-file closure recorded in its selected
ORDERED-SQL.json, then responsibility v4, then this unnumbered schema: 129 files.
That closure is historical 0001–0123 plus selected 0128 source retention, 0131
report-origin retention, member sessions and receipt schema. It is not current
full-migration qualification. Python imports use selected target02 as
`appeal_member_targets`, responsibility04 as `appeal_responsibility`, actual
member-action02 at `packages.spine.api.member_session`, and captured ownership.

The source and dependencies are bound in SOURCE-BINDINGS.json. Only static AST
parsing and exact-file hashes were performed by the maker. Independent review,
actual PostgreSQL fixture execution and permission/race tests remain the root's
next steps. R1/R2/D10 remain pending; Q11/Q12 deferred; Q13 unanswered.
