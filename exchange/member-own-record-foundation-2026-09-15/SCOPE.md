# Member own-record foundation — bounded source assessment

2026-09-15 · T0, off-cliff, report-only. This is a prospective implementation
boundary, not permission, qualification or a landing claim. No runtime, Git,
provider, vault or parked-package operation was performed for this assessment.

## Recommendation

Build one authenticated, audited member-record projection and its `/my-record`
surface using the existing member session identity. Show the member's retained
report dispositions and notices addressed to them, including their delivery
states. Receipt confirmation is not this right. Keep the full appeal journey as
the immediately following boundary; do not ship a dead appeal button or claim
this first slice completes §5.7.

The highest-rework issue is the identity join. Resolve it in the projection's
producer contract and fixtures before building its UI. Do not add another login,
person directory, graph-person identity or email-based ownership heuristic.

## Identity compatibility: what the sources establish

- `ARCHITECTURE.md:1784–1829` requires a tenant-bound immutable subject with
  issuer/namespace binding. Handles are compatibility/display fields; recycled
  handles must not inherit history. The prospective directory already implements
  the mapping `(tenant_id, identity_namespace, subject) → member_id` and forbids
  identity mutation (`exchange/member-session-foundation-2026-09-15/backend/member_sessions.prospective.sql:6–19,45–60`).
- The graph's nodes are release-scoped entities, not the member directory.
  People enter audience resolution through `memberships.member_ref` and
  `declared_dependencies.member_ref`. The former is printable text, with source
  and validity but no directory foreign key (`db/migrations/0050_the_memberships_mirror.sql:75–119`;
  `packages/spine/criteria/people.py:344–404`). Graph entity references are a
  separate axis; joining a graph label to a member would be incorrect.
- `notify/send.py:391–467` reconstructs the signed audience from its membership
  and declaration reason references into those exact member strings. Its contact
  lookup joins the same string (`:327–334`), and dispatch writes it as
  `delivery_projections.recipient_ref` (`:637–665`). Missing/withheld channels get
  suppression records; they must not vanish from the member's delivery history.
  `member_contacts` contains source-dated SMS/email endpoint beliefs, not identity
  proof (`db/migrations/0069_the_machine_can_finally_reach_a_person.sql:24–39`).
- Reports likewise have text `reporter_ref` plus an independent verification tier
  (`db/migrations/0004_intake_and_cures.sql:65–89`). The new accepted-report binding
  derives a member UUID and session provenance on the server; that bounded
  evidence does not qualify every historical caller or the stopped normalization
  paths (`exchange/member-report-binding-2026-09-15/README.md:13–35,88–98`).

**First-best:** retain the member directory's canonical UUID. Trusted producers
must translate their verified immutable source identity through that existing
directory and write `str(member_id)` into the incumbent person-reference fields:
new member reports, membership/declaration rows, contacts and resulting delivery
rows. Endpoint and handle changes preserve this key. A contact endpoint never
enrolls a person or proves ownership. Do not replace an old signed audience with
the member's current memberships when answering a historical question.

For existing noncanonical references, require evidenced source namespace/subject
mapping and provenance before granting a join. Preserve the original immutable
membership, delivery and event records. No automatic UUID-shaped-string, email,
handle, display-name or matching-contact migration is authorized by this design.
If a historical crosswalk becomes necessary, represent that evidenced binding
within the existing identity boundary, with validity and source, rather than
inventing another identity registry. Its exact schema needs the actual campus
source contract; Q10 remains pilot-first.

Synthetic preparation can seed the **same** canonical UUID across a trusted
member, memberships, contacts, signed audience and delivery records, and use the
accepted-report path. That demonstrates this consistent fixture, not migration
of existing campus records. The read must refuse unqualified joins, even where
an arbitrary legacy reference happens to equal that UUID. A tier string or the
client scope header is insufficient evidence. Establish trusted producer lineage
for normalized report ownership before including that source in this projection.

Second-best would preserve a qualified incumbent immutable member reference as
the canonical principal. The inspected text columns do not establish its
namespace or non-reassignment, so this presently has weaker evidence and would
rework the prepared session contract. It becomes credible only if an actual
campus source contract proves those properties; choosing it for easier joins is
not justified.

## One API boundary, one UI owner

Propose `GET /api/member/record?kind=reports|notices&cursor=<opaque>` under the
existing server-side member session. No caller-selected member/tenant identifier
or console credential. Bind every query to the resolved tenant and principal;
tenant RLS alone is not own-record authorization. A bounded cursor is bound to
that principal, kind and pagination snapshot, never an access credential.

Exact prospective envelope (notation `A | B` denotes a closed union):

```text
{
  version: "member-record/v1",
  scope: { tenant_id: UUID, member_id: UUID, session_id: UUID },
  as_of: ISO8601,
  coverage: "retained_authorized_records",
  kind: "reports" | "notices",
  items: ReportItem[] | NoticeItem[],
  next_cursor: string | null
}
ReportItem = {
  report_id: UUID, received_at: ISO8601,
  disposition: {
    state: "recorded" | "not_recorded" | "unavailable",
    code: string | null, recorded_at: ISO8601 | null,
    reason: SafeText
  }
}
NoticeItem = {
  notice_id: UUID, lifecycle: string, expires_at: ISO8601 | null,
  guidance: SafeText,
  deliveries: [{ channel: string, state: string }]
}
SafeText = {
  availability: "available" | "withheld" | "unavailable",
  text: string | null
}
```

`code`, lifecycle, channel and delivery state are strictly allowlisted incumbent
vocabularies at implementation, not arbitrary event strings. Unknown or
unqualified data yields `unavailable`, not invented text. `text` is non-null only
for `available`. No raw report content, contact endpoint, other recipients,
membership/criteria rationale, approval artifact, staff identity, provenance or
raw event payload travels in this envelope. A reason lacking a qualified
third-person redaction path is explicitly withheld; the first slice cannot
claim complete redacted-content access until that path is demonstrated.

Reuse `report.dispositioned` evidence for a disposition (`triage/ratify.py:403–432`),
not the receipt or an arbitrary current card state. Preserve the report's
original association when cards merge; do not expose another reporter's history
through the destination card. `not_recorded` says only that this authorized view
has no recorded disposition, not that work is underway. Read notice words from
the exact approved artifact through the existing `signed_words` extraction,
after establishing recipient entitlement and safe outward content; never return
the console's entire card notice view (`console/notice_read.py:270` onward).
Only dispatched/addressed records belong here; draft audiences are not an inbox.

Record `access.member_view` with explicit human member actor, exact returned
object references, time and view scope in the same owned transaction. Commit
durable staging before returning sensitive data; folding/sealing is a separate
existing pipeline obligation. Audit failure means a bounded unavailable response,
not an unlogged successful read. Empty views are logged without revealing any
other person's record existence. Existing literals/staging are reusable
(`db/migrations/0002_sealed_store.sql:99,109–174`); a new role or second audit
framework is unnecessary. The broad app grants tested by
`tests/test_access_matrix.py` establish table privileges, not member filtering.

Use the existing authenticated browser scope owner, no-store responses and
in-memory state. Identity uncertainty hides this view; logout/identity change
discards it and late replies cannot restore it. `/my-record` remains under the
root safety surface (`web/src/router.tsx`; `tests/test_member_surface_floor.py`).
Provide clear empty, unavailable, withheld, loading and retry states, keyboard
focus recovery and status announcements. Do not interpret loading a notice as
comprehension or `confirmed_read`.

## Boundaries this slice must preserve

`ARCHITECTURE.md:1084–1090` specifies own addressed notices, delivery states,
report dispositions, third-person redaction and access logging. Existing
`GET /n/{token}` is a forwardable bearer-capability page, not member ownership
(`api/app.py:792–940`); its inspected query/render path supplies lifecycle metadata,
not a qualified full member inbox. Its tolerant fetch-proxy logging is not the
sensitive-read audit rule. `notify/send.py:541–543` mints SMS/optional-email legs;
this slice must not claim a functioning in-app dispatch/read-acknowledgment
channel merely because the schema admits `in_app`. Public safe guidance, inbox
delivery and proof of reading remain distinct.

Do not use `proof/export.py:59–121`: it intentionally exports the whole tenant
chain and all cards' Merkle leaves. Console card reads and ledger walks likewise
do not supply member-level redaction or authorization. No general redactor was
established by the named-source inspection.

The next appeal boundary must implement both anchored own-object concerns and
the standing unanchored `uncovered_claim`, a registry-named responsible human,
bounded burst collapse, sealed answer/reason and overdue escalation. The existing
appeal container and permanence triggers can be reused
(`0004_intake_and_cures.sql:210–237`; `0112_the_appeal_cannot_be_removed.sql`).
`tests/test_appeal_permanence.py` tests SQL permanence, not named-human routing or
event sealing: its answer fixture directly writes textual humans. Do not treat
the constraint named `answered_is_sealed` as proof that an answer event exists.

An empty retained view never means never targeted. After lawful expiry, the
appeal answer `record_expired` cites only the uniform policy clock; it must not
reveal record-specific existence or dates (`ARCHITECTURE.md:1028–1081`). Notice
expiry is different from erasure. Departed-member access requires the committed
identity-verified non-SSO, verify-and-discard proofing door; recycled handles are
insufficient. That later human-operated door reuses the same immutable subject,
not a second account system. Existing F-005/F-006 rulings already govern direct
own-record access and retained guidance reach (`FORKS.md:169–268`;
`DECISIONS.md:2969–2990`); their historical "open" labels do not create a new
founder choice here. Do not duplicate or advance parked retention work.

## Meaningful acceptance cases before calling this boundary working

1. Two members in one tenant, another tenant, renamed and recycled handles,
   matching contacts, and hostile UUID-shaped legacy references: only evidenced
   canonical ownership returns records. No alternate URL, cursor, body field,
   header or console role widens access. Expired/revoked/inactive sessions fail.
2. A report accepted through the trusted binding reaches only its member's
   disposition; anonymous/self-asserted references and unqualified old callers do
   not. A merged report cannot reveal another origin's text or events.
3. The signed audience's intended member sees own queued/suppressed/failed and
   delivered legs without other recipients or endpoints. Changing current
   membership/contact does not rewrite historical entitlement. Never-targeted
   members learn no audience membership and retain the future unanchored route.
4. Exact approved safe text and a disposition containing another person's data:
   only qualified safe content appears; raw payloads, criteria and tenant proof
   bundles never do. Unknown/expired/unavailable data is not a fabricated answer.
5. Every successful page commits one correctly scoped access record; audit/commit
   failure releases no body. Pagination cannot cross people/tenants or silently
   duplicate scope. Session switching during an in-flight reply leaves no prior
   member data visible, including back/forward navigation and background return.
6. Keyboard and assistive-technology completion of sign-in → record → notice or
   disposition → retry/return/logout, with useful announcements and no focus
   trap. Source guards and axe alone do not satisfy GROUNDWORK AC7 (`:276–286`).

These are prospective tests, not executed results. The identity/projection unit
can be prepared locally without choosing a campus or buying infrastructure.
Real source reconciliation, retention qualification, the complete appeal and
departed-member paths, actual in-app delivery, and field gates remain explicit
dependencies of the full destination (GROUNDWORK AC13, `:307–315`).

## Clarification — minimum enforceable lineage, same-day continuation

The earlier warning about unqualified joins must not be read as requiring a new
ownership registry or rejection of the actual authenticated producer. **The
existing rows suffice for that bounded producer.** In the inspected HTTP and
receipt/re-admission paths, I found no external caller able to supply the complete
authenticated provenance. The report packet's `files/packages/spine/api/app.py`
rejects extra body authority (`:138–162`), derives scope/tier/member UUID from the
real resolver (`:495–515`), and supplies the callback to acceptance (`:518–536`).
Anonymous and SMS callers remain unverified; SMS contact matching does not create
member identity (`:628–668`). The old canon app also returns `unverified`
(`packages/spine/api/app.py:77–90`). Re-admission takes the stored payload, not new
identity fields from its operator's request. Internal `intake_report` and
`accept_receipt` accept trusted adapter arguments; their existence is not a
demonstrated untrusted path that forges this full lineage.

The first read can therefore use these predicates, all within the current
authenticated tenant transaction:

1. Resolve the **current** valid session to member M. Join a retained submitting
   `member_sessions` row S by the same tenant and `S.member_id=M.member_id`.
2. Require a retained report R with channel `member_web`, tier
   `authenticated_member`, `reporter_ref=str(M.member_id)`, and server provenance
   `source=member_web`, `chain=direct`, `report_session_scope=tenant/S.session_id`.
   Compare the canonical concatenation to the JSON text; malformed stored scope
   must simply fail the join, not cause a UUID-cast server error.
3. Join its receipt I with tenant, `R.intake_receipt_id=I.receipt_id`,
   `I.source_kind=report`, `I.source_id=I.report_id=R.report_id`,
   `I.original_card_id=R.origin_card_id`, and **`I.comparison_available=true`**.
   Preserve this origin for the disposition query; current merged-card ownership
   is not interchangeable with report ownership.

Use the submitting session as retained identity evidence, **not a currently live
credential**. Requiring S to remain unexpired/unrevoked would wrongly remove old
reports after ordinary logout. Its immutable member binding is retained by the
member SQL (`:26–35,63–80`); the current session independently authorizes the read.
No inference from a client scope header alone is involved.

The receipt SQL's `keep_receipt` checks actual report/source/origin correspondence,
and `check_report_transfer` compares tier, reporter and full provenance with the
claimed overflow (`exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/prospective/receipt_engagement.sql:142–215`).
`keep_intake_source` allows later raw cleanup/mutation but irreversibly sets
`comparison_available=false` (`:344–391`). Ignoring that flag would admit a real
post-acceptance mutation path; requiring it conservatively excludes altered or
retired sources without inventing another ledger. Ordinary transfer preserves
the fields (`.../files/packages/spine/intake/damper.py:927–984`). This source
analysis does not reopen or qualify the stopped normalizer/ground investigations.
Exclude legacy, unverified, absent-lineage and retired-comparison rows from this
first projection; do not call their absence a determination about the person's
whole record. Test the actual endpoint-to-read join and these exclusion cases.

For notices the specific missing piece is an actual trusted membership/contact
ingestion mapping into the prepared member directory, not evidence of an
externally forgeable delivery writer. The inspected `run_send` derives recipients
from approved source references and writes them server-side. Local preparation
may consistently seed canonical member UUIDs into those existing inputs and join
`delivery_projections.recipient_ref=str(M.member_id)` within the tenant; it need
not create a registry to resist arbitrary privileged SQL fabrication. Existing
tests seed membership/declaration refs directly (`test_memberships.py:70` onward;
`test_criteria_declared.py:52–66`), so that evidence cannot qualify a real SIS or
legacy crosswalk. Contact STOP/START preserves existing member refs rather than
inventing membership (`report packet app.py:803–827`). The future trusted adapter
must establish canonical mapping before its rows become eligible; no new
founder policy decision or parallel identity system is warranted by this gap.
