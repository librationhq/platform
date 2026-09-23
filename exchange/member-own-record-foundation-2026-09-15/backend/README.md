# Member retained-record backend — prospective candidate

T0/off-cliff fictional preparation. No product, app composition, migration,
provider, parked package or Git change. No API/DB execution or landing claim.

The candidate is `files/packages/spine/api/member_record.py`. Root composes its
router with the existing application; this packet does not edit that app.
`GET /api/member/record?kind=reports|notices&cursor=<opaque>` resolves the current
cookie inside the existing owned tenant transaction. Unknown/duplicate query
parameters are rejected, and no client field selects a tenant or member.
Every response from this route uses `Cache-Control: no-store` and `Vary: Cookie`.

## Response contract

```text
{
  version: "member-record/v1",
  scope: {tenant_id: UUID, member_id: UUID, session_id: UUID},
  pagination_cutoff: ISO8601,
  read_started_at: ISO8601,
  coverage: "retained_authorized_records",
  kind: "reports" | "notices",
  items: ReportItem[] | NoticeItem[],
  next_cursor: string | null
}
ReportItem = {
  report_id: UUID, received_at: ISO8601,
  disposition: {state: "recorded" | "not_recorded" | "unavailable",
    code: "not_campus" | null, recorded_at: ISO8601 | null, reason: SafeText}
}
NoticeItem = {
  notice_id: UUID, lifecycle: IncumbentNoticeState | "unavailable",
  expires_at: ISO8601 | null, guidance: SafeText,
  deliveries: [{channel: IncumbentChannel | "unavailable",
                state: IncumbentDeliveryState | "unavailable"}]
}
SafeText = {availability: "available" | "withheld" | "unavailable", text: string | null}
```

The timestamp fields supersede the earlier `as_of` envelope sketch in SCOPE.md,
as agreed in root's source review. `pagination_cutoff` bounds **receipt accepted
time** for reports and **notice creation time** for notices. It does not freeze
their later state. `read_started_at` is the database clock immediately before the
page read. Statements see READ COMMITTED data; neither timestamp asserts a
historical or simultaneous database snapshot. Audit payloads use these same
names and meanings; the staging row's own timestamp records its insertion.

Pages contain at most 20 items. The encoded keyset binds tenant/member/current
session/kind and the cutoff. It contains no credential and is unsigned: modifying
a position can only navigate the caller's own SQL-filtered view, never grant a
read. Wrong-scope, malformed and future-cutoff cursors receive 409; invalid query
shape receives 422. Refreshing after an identity change requires a new first page.
Availability may change between pages; there is no completeness claim over all
historical records or retained MVCC snapshot.

## Source and authority limits

Reports require the actual member-web server provenance, canonical member UUID,
retained submitting-session binding, matching receipt/source/report/origin, and
`comparison_available=true`. The **old** session need not remain active; the
**current** session authorizes the read. Anonymous UUID-shaped contacts, legacy
records lacking this lineage, and retired comparisons are excluded. This is not
complete post-shred own-record access: a qualified retained ownership mapping
would be needed when this evidence retires, and none is introduced here.

Disposition comes only from a human-actor `report.dispositioned` event on the
immutable origin card, not a receipt or another report's merge destination. The
currently supported code is `not_campus`; unknown codes are unavailable. Reasons
are always explicitly withheld because this unit has no qualified redactor.
`not_recorded` makes no claim that work is underway or that a person is safe.

Notice reading requires a synthetic tenant and `synthetic-local` member. It
filters delivery rows by exact tenant/member, then verifies signed words, the
approval hash, this notice's content fields, snapshot/card correspondence and
signed recipient evidence through existing helpers. Versioned corrections retain
the composed send path's card/audience/harm-correction anchor check. Invalid or
unavailable evidence releases no guidance. No endpoint, other recipient, staff
identity, criteria rationale, raw approval or tenant proof bundle is returned.
This is access to approved outward text, not a general redaction mechanism.

**The notice fixtures are direct synthetic SQL read fixtures.** They exercise real
ASGI queries and the existing hash/audience/word readers when executed; they do
not qualify `run_send`, a real SIS/contact ingestion mapping, authoring/approval
workflow, or a working in-app delivery channel. Non-synthetic notice access
receives 503 until the real producer contract is separately qualified.

Every successful page, including an empty page, stages `access.member_view` with
explicit human member actor, kind, exact returned object references and timestamp
semantics. Response serialization occurs before staging; the function returns
success only after the owned COMMIT succeeds. Audit insert/commit failure gives
a sanitized 503 and no successful record body. **Durable staging is not completed
sealing**; the existing fold/recovery obligations remain separate. Session checks
retain statement-snapshot semantics, not revocation serialization through commit.

## Prepared evidence and composition

- Use `implementation-v2.diff`, `source-checks-v2.json` and `sources.json` for the
  current candidate. Three Python sources parse as AST; the 14 explicitly named
  methods are prepared, not executed. The first 13 are in `MemberRecord`; select
  only the new named method from `MemberRecordCorrection`, not its inherited
  suite a second time. The selection list is explicit in the source checks.
- `tests-before-implementation.json` preserves the original 12-method freeze.
  `correction-test-before-fix.json` records the composed-source compatibility
  correction; `timestamp-tests-before-fix.json` records the reviewed time-field
  change. `prior-source01/` preserves the earlier module/test bytes. There is no
  claimed committed or runtime red-first history.
- Extend the member-report candidate01 fixed-source composition with this module
  and these tests. `sources.json` binds the direct reused modules and schemas;
  its parent hashes match the inherited source manifest. No transitive runtime
  inspection, allocation or environment discovery was performed here.
- No new product SQL is needed. `fixture.sql` is solely a disposable test fixture:
  one immediate and one deferred trigger inject access-audit failures. Root must
  read the exact execution harness and allocate the worker before applying it.
- The harness supplies explicit fictional `MEMBER_RECORD_ADMIN_DSN` and
  `MEMBER_RECORD_APP_DSN`. The application DSN must be NOSUPERUSER/NOBYPASSRLS and
  have the existing member/receipt grants, SELECT on reports, events, notices,
  approvals, impact snapshots, memberships, declarations and delivery projections,
  and INSERT on event staging. The fixture requires the existing base releases,
  report-origin SQL, receipt SQL and member SQL; it does not allocate migrations.
  OIDC must be absent and no provider credential may be seated for these tests.

The remaining full journey includes qualified content redaction, all disposition
paths, retained access after source retirement, real identity-source integration,
actual inbox delivery, appeals and the departed-member door. This candidate does
not advance the stopped ground/quarantine investigations or parked retention work.


### Assembled successor — root runtime and independent review

Use cursor-cure/member_record.py with composition/app.py and runtime/assembled-runtime-sources.json. The original source remains preserved. Root observed14/16 passes plus2 cursor exceptions, cured to16/16; a separate first-case route test then observed404 before app inclusion and401 afterward. Final assembled01 is17/17 with all246 source bindings unchanged, child terminated and owned worker removed. Two independent source/evidence reviewers approve this bounded successor; neither ran the API/DB tests. ASSEMBLED-EVIDENCE.json binds the exact evidence and remaining scope limits.
