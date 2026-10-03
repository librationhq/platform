# OV1b literal physical transport addendum — 2026-10-03

## Status and precedence

F is the plan maker and prospective product maker. B alone authors independent witnesses; D/root review this addendum. Requested GPT-6.1 Sol High; no serving telemetry observed. This is an off-cliff, report-only engineering delivery. The accepted six-cure subject declares the underlying queued-word-loss protection T3; this transport charge does not downgrade that protection. No implementation, migration allocation, witness source, runtime, installed privilege/crypto, legacy certification or product acceptance follows.

Controlling subjects read completely: original plan36314/ceb3be0371216fa6ec447a7c498b721e62f27a0e5c46474e70f6204ba75a5aee; original D door19416/e2fb37afa2106448a4a3d78de891481138321722316e90cf668a02698c0ec0a9; six-cure addendum27986/badcd415eb91bf47abf7373f469b6ec5673355464768f1a2d4bdf6a3c2322312; independent recheck9473/e3b7564c844a164486e878c41939f7884e16b6ac54515d62fc2116e629977ad0. PR298 admits their composed semantics for independent source authoring. This document fills physical names/types/ownership only; their seven states, mappings, no-output negatives, all writers, ten witness families and later acceptance duties remain controlling. Original files remain unchanged.

Every schema column, SQL function and Python addition below is PROPOSED/UNIMPLEMENTED. These names are selected engineering interfaces, not claims that cached main contains them. No migration number is allocated.

## 1. Physical storage and protected origin

Use `spine.overflow_transfers` as the sole claim and retained wordless outcome table. Columns are exactly:

| Column | PostgreSQL type | Rule |
|---|---|---|
| tenant_id, overflow_id, claim_id | uuid | NOT NULL; unique tenant/overflow, unique claim, tenant/claim composite unique; DB-issued claim |
| owner_xid | xid8 | NOT NULL, `pg_catalog.pg_current_xact_id()` at claim |
| owner_backend_pid | integer | NOT NULL, `pg_catalog.pg_backend_pid()` at claim |
| created_at | timestamptz | NOT NULL, DB now |
| binding_version | smallint | NOT NULL, exactly2 |
| state | text | exactly the seven accepted states |
| card_id, dek_id, report_id, received_staging_id, quarantine_id | uuid | NULL/non-NULL exactly the accepted state/cardinality table |

No extra kind column is needed: terminal state determines REPORT or DEAD_LETTER. No last-input, payload, contact, narrative, salt, input digest, historical field shadow or second outcome table is introduced. A rolled-back claim disappears; a committed pending state is forbidden. Completed identity survives the named lawful lifecycle; immutable origin is not a current-narrative proof.

`spine.intake_overflow` gains `completed_claim_id uuid NULL` and `binding_version smallint NULL`. NULL version identifies unproved legacy; all newly admitted active rows use2, NULL completed_claim_id, NULL report_id/drained_at. Only protected finish sets the actual claim and terminal report_id or NULL, scrubs payload to `{}`, and sets drained_at. Protected terminal rows reject even no-op ordinary UPDATE. Source/priority/enqueued_at/not_before remain immutable while active. Accepted render acknowledgement columns remain separately permitted. Runtime DELETE/TRUNCATE remains denied; named R172 maintenance keeps its actual age/wordless predicates and retains transfer outcome.

The following existing tables each gain `overflow_claim_id uuid NULL` and `overflow_binding_version smallint NULL`: `spine.cards`, `spine.dek_registry`, `spine.reports`, `spine.event_staging`, `spine.staging_quarantine`. The pair is either both NULL for ordinary unbound creation or both non-NULL with version2 and the actual owning tenant/claim. Add tenant-coherent composite keys where required. Only the corresponding guarded creator sets it atomically; no caller can adopt an existing artifact, choose its claim, or mutate origin/version. The received pointer is **event_staging.staging_id uuid**, not staging_seq. It is a logical retained observation pointer, with no reverse FK that prohibits lawful stage folding/pruning. The transfer stores the actual IDs before completion, never a guessed replacement after pruning.

All original current-row ALWAYS/deferred, immediate terminal, ownership, no-orphan, RLS, protected-result and grant controls remain mandatory. Runtime receives only bounded public EXECUTE plus necessary ordinary column privileges; private trigger/canonical helpers and transfer writes remain unavailable. Function-owner is the reviewed nonlogin/NOBYPASSRLS owner with no runtime membership. Fix function search_path to pg_catalog and qualify every relation/function/type reference needed outside it. Default/PUBLIC/inherited/table-level grants cannot override these rules. No caller GUC, SET ROLE, superuser fixture or opaque Python object grants ownership.

## 2. Exact SQL entries and rows

All entries use positional arguments in the following order. Parameter identifiers in definitions are `p_` plus these names; output names below are distinct from parameters. UUIDs refer to the actual current session tenant/claim, never caller authority to select an output. Every write requires the same actual transaction/backend ownership and locked active source.

| Fully qualified SQL signature | Result family | Selected transition |
|---|---|---|
| `spine.claim_overflow(tenant_id uuid, source_channel text)` | A | actual valid-channel active/not_before/lane-order SKIP LOCKED claim |
| `spine.claim_unchanneled_overflow(tenant_id uuid)` | A | actual NULL-channel active/enqueued-only SKIP LOCKED claim; no deferral/headroom/advisory filter |
| `spine.reclaim_overflow_for_dead_letter(tenant_id uuid, overflow_id uuid, expected_payload jsonb, expected_priority text, expected_enqueued_at timestamptz, expected_not_before timestamptz)` | A | fresh post-rollback exact-input reacquisition; nullable not_before is required |
| `spine.overflow_create_card(claim_id uuid, overlay_state text)` | P | CLAIMED→CARD_READY |
| `spine.overflow_create_envelope(claim_id uuid)` | E | CARD_READY→ENVELOPE_READY |
| `spine.overflow_record_report(claim_id uuid, normalized_reporter_ref text, normalized_provenance jsonb, occurred_at timestamptz, intake_priority text)` | P | ENVELOPE_READY→REPORT_READY |
| `spine.overflow_record_received(claim_id uuid, receipt_payload jsonb)` | P | REPORT_READY→RECEIVED_READY |
| `spine.finish_overflow_report(claim_id uuid)` | P | RECEIVED_READY→FINISHED_REPORT |
| `spine.finish_overflow_dead_letter(claim_id uuid, reason_code text)` | P | CLAIMED→FINISHED_DEAD_LETTER |
| `spine.overflow_outcome(tenant_id uuid, overflow_id uuid)` | R | read-only wordless lookup; never acquisition |
| `spine.shred_bound_slice(tenant_id uuid, dek_id uuid)` | S | exact existing whole-person/card slice erasure, protected bound branch |

For report creation normalized_reporter_ref and occurred_at may be SQL NULL. normalized_provenance and receipt_payload are non-NULL JSON objects. The DB validates them against actual locked input/produced rows; passing a JSON object is not evidence of correspondence. expected_payload is the exact original non-SQL-NULL JSONB value, which may itself be JSON null/scalar/array before validation. No default expected_not_before argument exists. overlay_state/priority retain actual producer policy and upward-floor semantics; DB lineage validation does not invent an independent lexical classifier. reason_code accepts only the existing fixed deterministic poison-code vocabulary or the fixed unchanneled code; SQL constructs the accepted fixed reason text, never a driver exception string.

**Every normal call returns exactly ONE named row.** A SELECT with zero rows, two rows, wrong metadata, wrong NULL/state shape or wrong types is a transport failure, never an empty selection. Creation/finish refusal raises; it does not return a success-like NULL artifact. Functions are not overloaded; no aliases or unnamed private salt-return alternative exist.

A's exact ordered columns (19 total):

`status text; claim_id uuid; tenant_id uuid; overflow_id uuid; payload jsonb; priority text; enqueued_at timestamptz; not_before timestamptz; source_channel text; outcome_tenant_id uuid; outcome_overflow_id uuid; outcome_claim_id uuid; outcome_binding_version smallint; outcome_kind text; outcome_card_id uuid; outcome_dek_id uuid; outcome_report_id uuid; outcome_received_staging_id uuid; outcome_quarantine_id uuid`.

A CLAIMED: first8 claim columns non-NULL except actual not_before/source_channel and possible JSON null payload; all outcome columns SQL NULL. DB payload column is never SQL NULL for CLAIMED. `claim_overflow` and `claim_unchanneled_overflow` return only CLAIMED or NO_ELIGIBLE. Poison reacquisition returns CLAIMED, BUSY, INPUT_CHANGED, NOT_FOUND, LEGACY_UNVERIFIED, UNOBSERVABLE or ALREADY_FINISHED. Negative states have all18 other columns SQL NULL. ALREADY_FINISHED has all8 claim columns SQL NULL and a complete validated outcome. The acquisition result is exactly `{status, claim, outcome}`; claim is `(claim_id, tenant_id, overflow_id, payload, priority, enqueued_at, not_before, source_channel)`, outcome the ten-tuple below. No negative return echoes current input, expected input, timing or foreign existence.

P's exact columns: `status text, claim_id uuid, artifact_id uuid`. All non-NULL. Status is the exact resulting state. Artifact is card_id, report_id, received_staging_id, report_id again on report finish, or quarantine_id on dead-letter finish, respectively. Python returns exactly those three keys. Report finish never accepts a report_id argument. Repetition/arm switch/ID replacement/skipped step raises OV_STATE_INVALID before insertion and cannot leave a committed orphan.

E's exact columns: `status text, claim_id uuid, card_id uuid, artifact_id uuid, salt bytea`. All non-NULL; status ENVELOPE_READY, actual registered card/claim, artifact the new dek_id, salt exactly32 raw bytes. Python returns exactly those five keys. No JSON encoding of salt, hex substitute, caller salt/person/class/card/dek input, extra private function or negative salt-bearing return is permitted.

R's exact columns (11 total): `status text, tenant_id uuid, overflow_id uuid, claim_id uuid, binding_version smallint, kind text, card_id uuid, dek_id uuid, report_id uuid, received_staging_id uuid, quarantine_id uuid`.

Python returns exactly `{status, outcome}`. For COMPLETED_REPORT/COMPLETED_DEAD_LETTER, outcome is `(tenant_id, overflow_id, claim_id, binding_version, kind, card_id, dek_id, report_id, received_staging_id, quarantine_id)`. Version2 and kind REPORT require four report-arm IDs non-NULL and quarantine NULL; kind DEAD_LETTER requires those four NULL and quarantine non-NULL. ACTIVE, NOT_FOUND, LEGACY_UNVERIFIED or UNOBSERVABLE has all10 identity columns SQL NULL. No EMPTY status exists. R uses the accepted completed-first/snapshot/contradiction/legacy precedence; foreign/nonexistent UUIDs have the same NOT_FOUND shape. Lookup SQL/permission/connection errors raise rather than becoming ACTIVE/NOT_FOUND.

S's exact row is `status text`, literal SHREDDED. Python's existing shred_envelope returns None after validating that one row. SHREDDED means the actual transaction's whole fixed slice scrub and salt destruction succeeded, subject to its real enclosing commit; it is not a new seal or act. Unknown class/cardless/zero-scrub/failing member refuses and rolls back the slice. Repetition preserves the current operation-timestamp behavior, not an invented once-only timestamp rule.

## 3. Single strict transport boundary

Place the small private shared adapter `_overflow_sql_result(cur, *, family)` in existing `packages/spine/store/envelope.py`; intake already imports this module, and damper can import the same adapter without a reverse intake dependency. It owns no transaction, source lookup or policy. Its five fixed families are A/P/E/R/S above; no extensible registry, alternate shape, name aliases, decoder fallback or second implementation is selected. Wrapper tests enter the actual producer wrappers below, not a copied decoder.

Each wrapper uses `conn.cursor(row_factory=psycopg.rows.tuple_row)`, a fixed `SELECT * FROM spine.<named_function>(%s::<exact_type>, ...)` with the full positional casts above, and that single adapter. It validates exact description names/order/type OIDs and exact row length, fetches exactly one row then demands the next fetch be None. Built-in OIDs are text25, uuid2950, jsonb3802, timestamptz1184, bytea17 and smallint21. It rejects additional rows instead of clipping with LIMIT1. No custom PostgreSQL composite or JSON envelope transports IDs/salt/timestamps.

UUID cells must be actual uuid.UUID, converted exactly to canonical `str(uuid)` in the specified Python dictionaries/tuples. Non-NULL timestamps must be actual datetime.datetime with non-NULL utcoffset; keep that typed aware datetime, with no ISO-string or naive-time decoder. Version must be an actual int (not bool), exactly2. Text cells must be actual str in the closed status/kind/state set. bytea must be actual bytes of length32 for E; no memoryview/hex/string compatibility path. Validate each tag/cardinality/NULL pattern before constructing a result. Returned IDs/status must also equal the requested claim/tenant/overflow and selected entry's allowed transition where supplied; a same-shaped wrong claim/tenant/artifact is not accepted. ensure_envelope further validates actual card and its four existing scoped arguments, as accepted in §6 of the six cures.

JSONB is adapted cursor-locally with `psycopg.types.json.set_json_loads`: standard json.loads with parse_int=int, parse_float=decimal.Decimal and rejection of non-finite constants. This preserves JSONB numeric values during poison comparison and normalized-provenance transport. The fixed `_overflow_json_dumps` used only by these queued wrappers emits JSON strings/keys with standard json.dumps, null/bool literals, exact int/finite Decimal numeric tokens, and recursively lists/dicts with string keys. It rejects float/non-finite/foreign objects rather than silently rounding, stringifying Decimal or changing a JSON number into text. Outbound JSON arguments use `psycopg.types.json.Jsonb(value, dumps=_overflow_json_dumps)`. This is one closed JSON transport for these rows, not a generalized sanitization mechanism or a change to ordinary intake's existing codec. JSON null is Python None inside a CLAIMED payload, distinguished by the status and other required claim fields; it does not make the claim absent. Malformed JSON value/root is left for the actual pure input validator/typed poison boundary. It must not be dropped by a dict-only claim decoder.

Closed `overflow_claim` representation in Python is exactly `{'claim_id': <canonical UUID string>}`; no extra keys, default authority, asserted transaction/tenant/card/salt, tuple variant or UUID-object variant is accepted. The actual DB owns xid/backend. The claim/outcome tuples contain canonical UUID strings, typed aware timestamps, exact native JSON values (finite fractional numbers Decimal), and int version as specified. This is the single witness contract; no adapter guessing.

A transport mismatch raises proposed `OverflowTransportError` with fixed code OV_TRANSPORT_INVALID and no row/parameters/SQL/error-detail repr. Explicit SQL checks retain SQLSTATE23514 and exact primary code OV_TENANT_REFUSED, OV_BINDING_REFUSED or OV_STATE_INVALID. Ordinary privilege/schema/FK/connection errors retain their actual error category and rollback duties; diagnostics/handback never print raw parameters or person-bearing exception details. Nothing is converted to IntakeInputInvalid by the decoder. On any decoder failure after a function wrote, the owning attempt must roll back; a caller cannot catch it and commit pending output.

## 4. Producer signatures and transaction custody

All additions below are UNIMPLEMENTED. Keep actual public entry modules rather than a parallel candidate API or harness.

In `packages.spine.intake.damper`:

- `claim_overflow(conn, *, tenant_id: str, source_channel: str) -> dict`: A; calls the exact SQL entry.
- `claim_unchanneled_overflow(conn, *, tenant_id: str) -> dict`: A; distinct SQL entry.
- `reclaim_overflow_for_dead_letter(conn, *, tenant_id: str, overflow_id: str, expected_payload, expected_priority: str, expected_enqueued_at: datetime, expected_not_before: datetime | None) -> dict`: A; no defaults/comparison fields omitted.
- `finish_overflow_report(conn, *, overflow_claim: dict) -> dict`: P.
- `finish_overflow_dead_letter(conn, *, overflow_claim: dict, reason_code: str) -> dict`: P.
- `overflow_outcome(open_connection, *, tenant_id: str, overflow_id: str, closed_attempt=None) -> dict`: owns only its new read connection/transaction; R; detailed below.

In `packages.spine.intake.intake`:

- `overflow_create_card(conn, *, overflow_claim: dict, overlay_state: str) -> dict`: P.
- `overflow_record_report(conn, *, overflow_claim: dict, normalized_reporter_ref: str | None, normalized_provenance: dict, occurred_at: datetime | None, intake_priority: str) -> dict`: P; exact SQL positional order remains claim/ref/provenance/occurred/priority.
- `overflow_record_received(conn, *, overflow_claim: dict, receipt_payload: dict) -> dict`: P.
- Extend the actual existing `intake_report(conn, *, tenant_id, source_channel, reporter_ref, verification_tier, content_text, provenance, intake_priority, occurred_at=None, arrived_at=None, overflow_claim=None) -> dict[str,str]`. All named inputs are keyword-only; overflow_claim defaults None. Absence takes the existing normalization/overlay/card/envelope/report/staging branch with the existing two-key `{card_id,report_id}` output. Presence validates the supplied ordinary arguments against actual claim source and calls the protected creators on the SAME connection/outer transaction; returns those same two actual canonical string IDs, not an outcome/claim/salt to the arrival caller.

The actual queued caller supplies raw accepted ISO occurred_at as today. In the queued branch, obtain its typed instant using a fixed parameterized `SELECT %s::timestamptz AS occurred_at` on the same cursor/transaction (SQL NULL stays NULL), verify exactly one aware datetime/NULL cell, and pass that typed value to overflow_record_report. This uses the same PostgreSQL timestamp interpretation as the incumbent report INSERT and compares it to the original queue value in the guard. No naive datetime/string fallback in result decoding, changed session timezone, invented UTC origin or ordinary-path timestamp rewrite follows. The actual source guard still validates source equality and fixed canonical mapping.

In `packages.spine.store.envelope`:

- `overflow_create_envelope(conn, *, overflow_claim: dict) -> dict`: E, the single salt-bearing SQL entry.
- Extend actual `ensure_envelope(conn, *, tenant_id: str, person_ref: str, data_class: str, card_id: str, overflow_claim=None) -> tuple[str,bytes]`. Absent uses the existing lookup/create/reuse behavior. Present calls E, validates protected identities plus the four scoped arguments, then returns `(artifact_id, salt)` to the current commitment producer only. No second queued call can reuse an envelope silently.
- Keep `shred_envelope(conn, *, tenant_id: str, dek_id: str) -> None` as the concrete existing destruction entry; its actual existing transaction context remains. For a slice with any protected origin, delegate to proposed `shred_bound_slice(conn, *, tenant_id: str, dek_id: str) -> None`, which calls S. Identify the slice inside this transaction from actual selected envelope tenant/person/card, including any protected envelope on that same slice; checking only the selected ai_prose envelope's own nullable origin would miss a bound report envelope. S re-resolves/locks/validates the whole slice and actual origin. For an entirely unbound slice, retain the actual existing fixed scrub-map branch. No downstream human/retention-clock caller was read or invented; callers of the already admitted shred_envelope reach the guarded bound branch through this same entry. The operation's authority/effective-clock/seal remains a separate acceptance duty.

Thin write wrappers require an already-open live transaction, not an idle autocommit call; they do not begin/commit/rollback it. Validate psycopg TransactionStatus.INTRANS before SQL. No wrapper promises durability on statement return. intake_report's incumbent nested transaction is a savepoint when enclosed; ensure_envelope does not own commit. Existing drain_overflow/_drain_locked/sweep_unchanneled and worker.drain_tick remain the real loops and law-order/headroom consumers; replace their raw acquisition/finish writes with these entries, preserving existing returned drained/swept counts only after actual success.

The outer row-attempt owner encloses advisory→queue→transfer→artifact ordering, commits only a completed terminal transfer, and rolls back on every error/refusal. Python's typed pure IntakeInputInvalid alone permits poison; let it leave the failed attempt's entire real outer transaction before new poison acquisition. Exiting a nested savepoint while an arrival/worker outer transaction remains open is NOT that boundary. The caller owning that outer transaction must roll it back, then start a new actual top-level transaction for poison; it cannot reuse stale claim or claim ownership. Thin wrappers do not hide this requirement. Non-poison failure propagates to the actual retry/unobservable boundary and retains input. A per-row interface called inside somebody else's outer transaction must surface the failure to that owner, never create a covert independent commit. Previous committed unrelated rows survive; no accepted count rests on an uncommitted return.

### Fresh recovery connection

`open_connection` is a zero-argument callable, invoked exactly once, returning a genuinely new non-owner lawful psycopg connection: open, autocommit=True, TransactionStatus.IDLE, already set to the requested tenant via the existing tenant-binding connection entry, no pooled/reused attempted connection or pre-existing transaction. The concrete existing worker binding is `functools.partial(packages.spine.intake.worker._connect, dsn, tenant_id)`, using its actually supplied lawful configuration; no DSN/account value is read or authored here. Its _connect creates psycopg.connect(..., autocommit=True), sets app.tenant_id and closes on initialization failure. Effective non-owner privilege remains later fixture/runtime qualification, not something the factory name proves.

If closed_attempt is supplied, require it is closed before invoking the factory and require the returned object is different. Factory failure propagates sanitized, with no fallback or second connection attempt. Reject/close an incompatible returned connection before lookup. Record actual owned connection identity in controlled witness evidence; do not assume PID inequality is a session-freshness proof or a necessary invariant after a real old-session close.

Recovery owns `with new_conn.transaction():` and FIRST issues `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY`. Then check actual spine.current_tenant against requested tenant inside that snapshot and execute the fixed R query. No prior query in that transaction, autocommit lookup, reconnect mid-snapshot or read-committed multi-read is allowed. R itself also validates tenant. Decode exactly one R row before exiting the transaction. Commit the read-only transaction only on success, rollback on failure, close the new connection in finally on both paths. It creates/reopens no claim. A result or close/cleanup failure never authorizes replay; existing unobservable/retry duties remain visible. This wrapper alone owns this new connection. Writer wrappers never close a caller connection.

## 5. Logical→physical→Python crosswalk and observations

| Logical call | SQL family | Python output / consumer |
|---|---|---|
| channel/NULL-channel/exact poison claim | A19 columns | closed 3-key dict, eight-field claim or ten-field prior outcome; real damper loop |
| card/report/received creators | P3 columns | closed status/claim/artifact dict; actual intake_report |
| envelope creator | E5 columns | closed five-key dict; ensure_envelope validates then existing string/bytes pair |
| report/DL finish | P3 columns | actual terminal ID; real damper counts only after owning commit |
| recovery | R11 columns | closed status/outcome dict with ten-field wordless tuple; fresh connection wrapper |
| slice shred | S1 column | validated SHREDDED mapped to existing None; actual shred_envelope branch |

Independent direct-SQL observations use actual table columns, not helper-generated hashes or production predicates. All parameters are fictional tenant/actual IDs, and tests execute them under their reviewed lawful roles only. These statements are report text, UNRUN:

```sql
SELECT tenant_id,overflow_id,claim_id,binding_version,state,
       owner_xid::text,owner_backend_pid,
       card_id,dek_id,report_id,received_staging_id,quarantine_id
FROM spine.overflow_transfers
WHERE tenant_id=%s::uuid AND overflow_id=%s::uuid;

SELECT tenant_id,overflow_id,binding_version,completed_claim_id,
       drained_at,report_id,payload='{}'::jsonb AS scrubbed
FROM spine.intake_overflow
WHERE tenant_id=%s::uuid AND overflow_id=%s::uuid;

SELECT count(*) FROM spine.overflow_transfers
WHERE tenant_id=%s::uuid AND overflow_id=%s::uuid;

SELECT count(*) FROM spine.cards
WHERE tenant_id=%s::uuid AND overflow_claim_id=%s::uuid;
SELECT count(*) FROM spine.dek_registry
WHERE tenant_id=%s::uuid AND overflow_claim_id=%s::uuid;
SELECT count(*) FROM spine.reports
WHERE tenant_id=%s::uuid AND overflow_claim_id=%s::uuid;
SELECT count(*) FROM spine.event_staging
WHERE tenant_id=%s::uuid AND overflow_claim_id=%s::uuid;
SELECT count(*) FROM spine.staging_quarantine
WHERE tenant_id=%s::uuid AND overflow_claim_id=%s::uuid;
```

For each actual produced object, independently select its `tenant_id`, actual primary-key ID and the two literal origin columns using tenant plus ID: cards.card_id, dek_registry.dek_id, reports.report_id, event_staging.staging_id, staging_quarantine.quarantine_id. Receipt observation also selects literal/card_id and demands report.received on the registered card. Use explicit columns, never SELECT * for these source observations. Pending-stage counts/IDs are checked before lawful folding/pruning; later absence is evaluated only through the accepted lifecycle, never recertified by these counts. Receipt salted bytes/hex/dek_ref, exact source mapping, actual pager three writes, actual scrub rowcounts/rollback and EM2/QR1 controls remain B's independently derived assertions, not a count-equality shortcut.

Grant controls query the effective runtime role with `has_table_privilege`, `has_column_privilege`, and `has_function_privilege` against the exact qualified signatures in §2, including inherited/PUBLIC paths, and attempt the already selected illegal writes under that role. Per-artifact birth/origin/version/ID and transfer ownership columns are denied direct modification even where ordinary report shield or pager/reconciliation writes remain lawful. Owner-only fixture construction does not prove the runtime negative. Exact installed owner/function body/default grants/crypto/Unicode and all ten control families remain source/runtime acceptance duties; this transport does not replace them.

## 6. Source receipts and finite limits

Only inert public object reads used GIT_NO_LAZY_FETCH=1, GIT_NO_REPLACE_OBJECTS=1, GIT_ALLOW_PROTOCOL='' and protocol.allow=never. Main basis remains f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Newly read/recovered bounded spans:

- packages/spine/store/envelope.py:1–46,47–61,62–189,10417/ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382; actual ensure signature18–19, commitment44–46, complete shred84–189/fixed map62–81.
- packages/spine/intake/intake.py:1–177, middle/tail133–177 recovered after output truncation,9666/a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844; actual keyword-only signature36–40, scoped normalization78–110 and transaction145–177.
- packages/spine/intake/damper.py: bounded reads470–660 and995–1175 (tool output partially truncated, NOT a complete fresh receipt), then complete896–947 and933–962;78102/27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a. Retained previously admitted complete historical/current orientation supplies selection/poison/unchanneled semantics; this addendum does not newly attest a whole raw main damper read.
- packages/spine/intake/worker.py:90–180,182–215;13178/d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c. Actual _connect191–207 establishes the concrete fresh-connection factory seam; no supplied DSN or environment/config values were read.
- db/migrations/0004_intake_and_cures.sql:1–105,11447/ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04; db/migrations/0006_approvals_and_projections.sql:181–189,10667/cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd.
- Root expressly admitted and F freshly read db/migrations/0002_sealed_store.sql:145–169,12625/784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476, and db/migrations/0096_the_staged_seals_learn_their_order.sql:95–110,6958/071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157. These establish staging_id UUID versus staging_seq bigserial. No held proof reader or staging execution was accessed.

Git confstr temporary-directory warnings were tooling diagnostics, not a guard refusal. No runtime/API/import/DB/provider/account/private/held/transcript read or product/witness/Git mutation occurred. No report source was copied from a transcript. One new ordinary report save is this charge's sole mutation. GS's separate comment-only charge is already frozen at a7bb6a8407eaa430c35a3bcba1846b3e6ffd5d8d; DL1 stays frozen.

Remaining obligations are the already assigned implementation/source/witness/grant/crypto/Unicode/lifecycle and actual runtime acceptance, plus truthful legacy unresolved states. No additional founder question, generic prerequisite program, historical backfill or permission grant is proposed. Freeze this literal transport for D/root's different review and B's independent witness binding. STOP.

## 7. Append-only literal dead-letter code binding

This closes only the reason_code vocabulary omitted above; all30513 preceding bytes remain history. The symbols below are new internal engineering names, UNIMPLEMENTED. Existing main `_validate` raises ValueError/TypeError rather than these symbols. The future pure extraction/validator raises `IntakeInputInvalid(code)` at these exact deterministic outcomes, before DB effects; no exception-text parser or catch-all reclassification is allowed.

For valid-channel poison, extract required payload keys in actual producer order source_channel, verification_tier, content_text, provenance. Then use the actual `_validate` first-failure order source_channel, verification_tier, content, provenance shape, missing source, missing chain, occurred_at. Preserve accepted hashable membership, visible-character and datetime.fromisoformat semantics. No broadened valid-input policy is introduced.

| Literal reason_code | Deterministic condition | Existing fixed suffix |
|---|---|---|
| OV_INPUT_PAYLOAD_OBJECT | queued payload is not a JSON object, so required keyed extraction cannot proceed | TypeError |
| OV_INPUT_REQUIRED_FIELD | first required key above is absent | KeyError |
| OV_INPUT_SOURCE_CHANNEL_UNHASHABLE | source_channel is JSON array/object, so actual set membership cannot proceed | TypeError |
| OV_INPUT_SOURCE_CHANNEL | hashable source_channel not in actual ALLOWED_CHANNELS | ValueError |
| OV_INPUT_VERIFICATION_TIER_UNHASHABLE | verification_tier is JSON array/object, so actual set membership cannot proceed | TypeError |
| OV_INPUT_VERIFICATION_TIER | hashable verification_tier not in actual _ALLOWED_TIERS | ValueError |
| OV_INPUT_CONTENT | content is not str or lacks actual has_visible_character | ValueError |
| OV_INPUT_PROVENANCE_OBJECT | provenance is not object | ValueError |
| OV_INPUT_PROVENANCE_SOURCE | object lacks source | ValueError |
| OV_INPUT_PROVENANCE_CHAIN | object has source but lacks chain | ValueError |
| OV_INPUT_OCCURRED_ISO | non-NULL str occurred_at fails actual datetime.fromisoformat with ValueError | ValueError |
| OV_INPUT_OCCURRED_TYPE | non-NULL occurred_at is neither str nor datetime | ValueError |
| OV_UNCHANNELED | separate unchanneled claim has actual generated source_channel IS NULL | separate exact reason below |

For all valid-channel poison codes, stored reason is exactly `undrainable intake_overflow row: ` followed by the fixed suffix in this table. No value, missing key name, traceback, driver detail or `str(exc)` is included. OV_UNCHANNELED stores exactly `queue row names no usable source_channel`, byte-for-byte unchanged. These existing fixed reason classes do not assert an actual future ValueError was caught: the internal code identifies the pure input defect. Exceptions from `.strip`, priority/EM2 computation, privilege/schema/binding/connection or unrelated programming remain non-poison unless they are precisely one of the enumerated pure extraction/validator outcomes; no fallback code is permitted.

SQL `spine.finish_overflow_dead_letter(uuid,text)` accepts exactly these13 non-NULL code strings. It rechecks the locked current source and corresponding deterministic condition before writing: OV_UNCHANNELED only on the unchanneled acquisition; a channel-claim poison code must equal its first failing extraction/validation condition. Known code on valid input, wrong arm, later-error substitution, unknown/NULL code or malformed spelling raises SQLSTATE23514 / OV_BINDING_REFUSED with no output or source echo. The accepted fixed Unicode predicate and ISO interpretation implementation must support these checks; missing/incompatible checking refuses rather than trusting Python's assertion. DB-issued current claim and CLAIMED/no-artifact state remain required.

Independent lawful direct-DL positives therefore use a real protected claim on actual input with the chosen matching defect (for example valid channel with empty content → OV_INPUT_CONTENT) or a real NULL-channel claim → OV_UNCHANNELED, in the owning transaction. They observe actual copied quarantine/finish/scrub and fixed reason. Valid report input cannot be destroyed by passing a vocabulary member. Invalid-code controls use the same real claim and require refusal/input retention, not a synthetic B/C or fabricated successful state. Negative code return is an exception, not a P row; rollback/cardinality duties remain unchanged.

Fresh inert main read `_validate`441–475: damper.py78102 / SHA25627ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a, pinned f05c1bc6. Previously read actual keyed intake forwarding933–962 and unchanneled fixed reason1082–1101 support structural extraction/reason fidelity; no new source scope, runtime or person-facing wording was introduced. D/root judge this literal appendix; B remains independent witness maker.

## 8. Append-only JSON-null transport distinction

This prevails over §3's ambiguous top-level JSON null sentence; the physical A19 row and public eight-field tuple remain unchanged. Select one private singleton `_OV_JSON_NULL` in the shared adapter. The cursor-local JSONB loader parses with the already specified exact numeric loader, then returns this singleton ONLY when the entire JSON value is null. It leaves nested nulls as ordinary None. No other JSON object/value is wrapped; no alternate loader/shape is supported.

For A CLAIMED, raw fetched payload None means SQL NULL and MUST raise OV_TRANSPORT_INVALID before a public claim is constructed. The private singleton means actual top-level JSON null and is the ONLY value normalized to public claim payload None. A JSON object/list/scalar stays its exact typed value. Thus an actual JSON-null queue input reaches the real pure extraction/OV_INPUT_PAYLOAD_OBJECT poison boundary; it cannot become NO_ELIGIBLE or disappear. The singleton never leaves the adapter, is never persisted/logged, and is not an accepted public input variant. Negative A states require actual SQL NULL payload (None), so a sentinel/non-null payload on a negative state refuses as an echo/malformed row. Other JSON cells requiring objects reject the sentinel as well as SQL NULL.

Public payload None sent back as expected_payload uses Jsonb(None, dumps=_overflow_json_dumps), producing JSON null, not SQL NULL; the SQL comparison argument explicitly rejects SQL NULL. Nested None serializes as nested JSON null as before. B's independent controls must distinguish a forged SQL-NULL CLAIMED row (transport refusal) from a real JSON-null claim (actual poison path), without adding a public key/column/alias or clipping either observation. This closes D's concrete typed-row finding; no runtime was performed.

## 9. Controlling JSON-null positive-route correction

This supersedes §8's claim that the real top-level JSON-null queue journey reaches OV_INPUT_PAYLOAD_OBJECT. Actual generated source_channel is NULL, so the real positive uses claim_unchanneled_overflow → finish_overflow_dead_letter with OV_UNCHANNELED and exact unchanged reason `queue row names no usable source_channel`. Pure root-object validation/OV_INPUT_PAYLOAD_OBJECT is a separate contract, not a demonstrated reachable valid-channel journey for JSON null. Keep the private top-level sentinel, SQL-NULL CLAIMED refusal, nested nulls, A19/eight-field public shapes and entire13-code vocabulary unchanged. No runtime occurred.

F freshly read only admitted main0100_the_overflow_column_learns_the_founders_sms.sql131–137:8508/SHA25680db6a5a2d94f3ce2f3da871e5b5ef6bfa39d608352368cae5c1a58d4d81e5e4. Its generated CASE uses payload source_channel and ELSE NULL. Root/D identified this finite reachability correction; no semantic requirement or control is reduced.
