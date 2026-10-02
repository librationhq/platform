# HON OFFLINE CONTRACT — APPEND-ONLY F1/F2 CURE

## 1. Basis and precedence

This supplements the preserved C1–C5 correction. It replaces its incomplete §1.4 byte specification and §1.5 expired-budget branch. C2 accounting, C5 preservation, the selected Python architecture and existing file allotments remain subject to their recorded qualifications.

- **Role:** contract maker; independent acceptance and F3 witness allocation belong to different authors.
- **Tier:** T0, off cliff, report-only under founder219/220.
- **Requested:** GPT-6.1 Sol High. Served model/effort telemetry was unavailable.
- **Interval:** `2026-10-02 00:01:02–00:04:31 UTC`.
- **Implementation status:** none. Runtime identity, RSS support, signal/reap behavior and filesystem durability remain unproved.
- **PR235:** permits finite preparation; it does not close F1–F3 or authorize implementation.

Authenticated records:

| Record | Bytes | SHA256 |
|---|---:|---|
| F1/F2 brief |3767|`af68c837b3ee2934ca434edbbb107248f953b640678b5e8aa0345798b7a6611f`|
| Complete independent recheck |22837|`5cad41d0dec308a815a30f3fca5982d8d9713eef78dc053390a3d21c98caa26e`|
| C1–C5 correction, relevant retained clauses |61972|`7e36d71b56406a3be2b92be217ece75de15be47b4004b9705277ebc327938e33`|
| Current presumed-rulings snapshot; governing PR235:2247–2257 |644426|`e0f6446fa46a7e0a1a19265a491ee43861ef15427af0cfc4c0c53480e5d84ba3`|

Parent’s subsequent authority correction withdraws the brief’s implication that a one-model worker is itself a policy defect. D094/D137, reported from admitted main history, displace the historical Anthropic-first premise. This provider-agnostic cure selects no current model or dispatch. The independently verified Prompt tuple-length counting defect remains separately owned.

## 2. F1 — complete transport

### 2.1 Header: exactly64 bytes

Offsets are zero-based; ranges are inclusive. Integers are unsigned, big-endian.

| Offset | Width | Field | Exact rule |
|---|---:|---|---|
|0–3|4|magic|Hex `48 4f 4e 43`, ASCII `HONC`|
|4|1|version|`01`|
|5|1|operation|1–8 from operation table below|
|6|1|message|1 BEGIN;2 RECORDS;3 CANONICAL;4 DIAGNOSTIC;5 END|
|7|1|flags|Exactly0; no other combination|
|8–11|4|sequence|Starts0; increments exactly1 for every frame|
|12–15|4|record_count|BEGIN/END:1; RECORDS:1–8; other messages:0|
|16–23|8|payload_length|BEGIN/END:512; RECORDS:`512×record_count`; other messages:1–4096|
|24–55|32|payload_digest|Binary SHA256 of exactly the following payload bytes|
|56–63|8|reserved|All zero|

There are no five unnamed bytes. Header width is mechanically reconciled:

`4 + 1 + 1 + 1 + 1 + 4 + 4 + 8 + 32 + 8 = 64`.

Only the externally admitted fixed operation chooses executable code. A child-returned operation must match that admitted operation.

### 2.2 Streams, packing and termination

The reply consists of one framed transport, with three logically separate payload classes:

```text
BEGIN(START)
→ zero or more RECORDS frames containing facts
→ zero or more CANONICAL frames containing opaque bytes
→ zero or more DIAGNOSTIC frames containing opaque bytes
→ END(TERMINAL)
→ EOF and successfully reaped exit
```

No phase may move backward. Typed records cannot span frames. Canonical and diagnostic chunks concatenate independently; neither stream is interpreted as control data. No arbitrary stdout/stderr side channel is admitted.

Before BEGIN, the child prepares its bounded result or bounded refusal. START declares the actual fact count, stream lengths and total frame count. The parent checks these against fixed limits before receiving subsequent payloads.

The parent:

1. Reads a64-byte header into a fixed buffer.
2. Checks enums, sequence, count and length before accepting payload.
3. Reads at most4096 payload bytes into a fixed buffer.
4. Verifies the frame digest before using typed facts.
5. Hashes the concatenated fact records, canonical stream and diagnostic stream separately.
6. Reconciles every declared and observed count at END.
7. Requires EOF, no trailing bytes and the corresponding reaped exit status.

Canonical bytes are streamed into the existing allotted pending descriptor. The parent never decodes their JSON/CSV/Unicode. Publication requires the appropriate later supervised held-FD validation. Diagnostic bytes are bounded capture data, never raw echoed or interpreted as paths, commands or reasons.

START and TERMINAL count toward the1024-record limit. Their record bytes are excluded from the fact-stream digest; every intervening512-byte fact record is included, in order. Frame digests include all payload bytes, including START and TERMINAL.

For an empty canonical or diagnostic stream, its digest is SHA256 of the empty byte string:

`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

### 2.3 Simultaneous limits

| Quantity, per child reply | Maximum |
|---|---:|
|Payload/frame|4096 bytes|
|Frames, including BEGIN/END|4096|
|Typed records, including START/TERMINAL|1024|
|Canonical stream|8,388,608 bytes|
|Diagnostic stream|262,144 bytes|
|All headers and all payloads together|9,437,184 bytes|

The joint envelope is exactly:

```text
8 MiB canonical
+ 1024 × 512 typed bytes
+ 4096 × 64 header bytes
+ 256 KiB diagnostics
= 9,437,184 bytes
= 9 MiB.
```

All limits apply together. Reaching one maximum does not entitle the child to exceed another. The separate maxima need not be simultaneously attainable under a particular frame packing.

The ENCODE_LEDGER request uses the same grammar, without canonical or diagnostic streams. Its byte counters are separate from the reply counters; request and reply must each satisfy their own envelope. A request’s terminal means transport completion, never transaction acknowledgement.

## 3. F1 — every typed record is exactly512 bytes

### 3.1 Common physical layout

| Offset | Width | Field |
|---|---:|---|
|0|1|record_type|
|1|1|state|
|2–3|2|presence_flags|
|4–5|2|reason|
|6–7|2|ASCII ID length|
|8–11|4|object_slot|
|12–15|4|index|
|16–143|128|ASCII ID storage|
|144–208|65|N0|
|209–273|65|N1|
|274–338|65|N2|
|339–403|65|N3|
|404–435|32|D1|
|436–467|32|D2|
|468–511|44|reserved zero padding|

Width check:

`1+1+2+2+2+4+4+128+4×65+2×32+44 = 512`.

Presence bits are exactly:

| Bit | Meaning |
|---|---|
|0|ID present|
|1|D1 present|
|2|D2 present|
|3|N0 known/present|
|4|N1 known/present|
|5|N2 known/present|
|6|N3 known/present|
|7–15|Zero|

A type’s required fields must be present. Unused fields must have cleared presence bits and all-zero storage. Optional unknown AMOUNT operands are explicitly absent; they cannot be converted into numeric zero.

**ASCII grammar:** present ID length1–128; bytes match `[A-Za-z0-9._:/-]+`; unused ID storage is zero. IDs must match the externally issued finite identity table. No child-selected pathname is accepted.

**Numeric grammar:** each65-byte lane is one length byte followed by64 storage bytes. Present length1–64; significant bytes are ASCII decimal digits; remaining storage is zero. Canonical zero is `"0"`; other values start1–9. Signs, exponent notation, decimal points, whitespace, booleans, embedded zeros and leading zeros refuse. Absent lanes have65 zero bytes.

Conversion follows digit validation. Arithmetic and result bounds are checked before use. Overflow refuses visibly; no wrapping, saturation, clipping, floating conversion or unknown-to-zero substitution.

### 3.2 Closed state and reason vocabularies

States:

`0 UNUSED; 1 OK; 2 REFUSED; 3 ERROR; 4 ABSENT; 5 INTENT; 6 PENDING; 7 PARTIAL; 8 MARKER_CANDIDATE; 9 RESERVED; 10 UNCERTAIN; 11 SETTLED_FINAL; 12 CANCELLED_PROVEN_UNUSED; 13 FROZEN; 14 CONFLICT; 15 OVERRUN`.

Reasons:

`0 NONE; 1 MALFORMED; 2 LIMIT; 3 DIGEST_MISMATCH; 4 IDENTITY_MISMATCH; 5 MISSING_REQUIRED; 6 DUPLICATE; 7 CONFLICT; 8 CORRUPT; 9 UNKNOWN_LIABILITY; 10 OVERFLOW; 11 DEADLINE; 12 RSS; 13 CPU; 14 UNSUPPORTED; 15 IO_ERROR; 16 DURABILITY_UNPROVED; 17 GENERATION_LIMIT; 18 SIGNAL_ERROR; 19 REAP_ERROR; 20 CHILD_EXIT; 21 UNKNOWN_ENTRY; 22 SCHEMA_INVALID; 23 BASIS_INCOMPATIBLE; 24 CAP_REFUSAL`.

Any other value refuses. START and ordinary successful fact records use stateOK/reasonNONE. TERMINAL uses only OK/NONE, REFUSED/nonzero reason or ERROR/nonzero reason. Recovery/attempt/transaction rows use their specifically allowed states below.

### 3.3 Complete record interpretations

In this table, listed fields are required; every unlisted field is unused and zero. `S` denotes object_slot; `I` denotes index. Both must be zero unless specified.

| Type | Required contents and interpretation |
|---|---|
|1 START|ID=issued invocation identity; D1=fact-stream digest; D2=externally bound request/basis digest; N0=fact records excluding START/TERMINAL; N1=canonical bytes; N2=diagnostic bytes; N3=total frames.|
|2 MANIFEST|S=manifest slot0–16; ID=issued manifest ID; D1=consumed digest; D2=expected digest; N0=consumed bytes; N1=issued schema enum. Digests must match.|
|3 ASSET|S=asset receipt slot0–255; ID=issued asset ID; D1=actual digest; D2=expected digest; N0=bytes. No discovery or closure expansion.|
|4 SNAPSHOT|S=snapshot slot0–27; ID=issued snapshot ID; D1=consumed digest; D2=expected digest; N0=bytes; N1=rows; N2=format:1 JSON,2 CSV.|
|5 RECOVERY|S=issued file slot0–241; I=issued directory slot0–4; ID=issued artifact ID; N0=observed bytes. StateABSENT has N0=0 and no digest; other states require D1=observed digest. Allowed states:ABSENT,INTENT,PENDING,PARTIAL,MARKER_CANDIDATE,FROZEN,CONFLICT. State alone never establishes acknowledgement.|
|6 PERIOD|ID=period identity; D1=governing-basis digest; D2=validated predecessor/current-chain digest; N0=freshness version; N1=attempt count0–32; N2=generation slot0–7; N3=attribution-row count. StateOK or FROZEN.|
|7 ATTEMPT|S=allocation slot0–31; ID=stable logical attempt ID; D1=immutable execution digest; D2=governing-basis digest; N0=receipt count; N1=attribution flags,0–3:bit0 included in incurred,bit1 included in external reservation. Allowed states:RESERVED,UNCERTAIN,SETTLED_FINAL,CANCELLED_PROVEN_UNUSED,FROZEN,CONFLICT,OVERRUN.|
|8 AMOUNT|S=subject slot:0 for period,1–32 for corresponding attempt; I=amount code below; N0=exact numerator; N1=positive denominator; D1=attributable evidence/basis digest. Fraction reduced; zero exactly0/1. Unknown value:both operands absent,stateFROZEN,reasonUNKNOWN_LIABILITY; D1 remains required.|
|9 TRANSACTION|ID=stable transaction identity; D1=predecessor digest; D2=request/evidence digest; N0=action:1 reserve,2 settle,3 refresh,4 recover; N1=target generation0–7; N2=attempt slot0–31,unused for refresh/recover; N3=required accompanying amount rows. StateOK or FROZEN.|
|10 SUMMARY|ID=issued result-family ID; N0=expected population; N1=observed population; N2=missing population; N3=held/unresolved population; D1=canonical result digest. StateOK or REFUSED. It does not replace canonical analysis results.|
|11 VALIDATION|ID=issued artifact ID; D1=held-FD consumed digest; D2=expected digest; N0=consumed bytes; N1=schema enum; N2=validated generation slot0–7,unused for result validation; N3=validated predecessor count. StateOK or REFUSED.|
|12 TERMINAL|N0=observed total frames; N1=all typed records including START/TERMINAL; N2=canonical bytes; N3=diagnostic bytes; D1=canonical-stream digest; D2=diagnostic-stream digest. State/reason as above.|

AMOUNT codes:

`1 cap; 2 base_incurred; 3 base_external_reserved; 4 base_unknown_liability; 5 local_settled; 6 local_unresolved_exposure; 7 reserved_ceiling; 8 cumulative_proved_charge; 9 final_charge; 10 proved_unused_remainder; 11 requested_ceiling`.

They denote exact amounts in the externally bound synthetic accounting unit. They are not current provider prices or observed charges.

Multiple partial receipts must reconcile to **cumulative proved liability**. No maximum-individual-receipt shortcut is allowed. Amounts that cannot fit the64-digit numerator/denominator lanes cause OVERFLOW refusal while preserving existing liability; canonical output cannot bypass that parent-control refusal.

## 4. F1 — required records for all eight operations

Every successful reply requires START, the following facts, and TERMINAL. Ordering is increasing type, then slot, then index, except START first and TERMINAL last. Duplicate semantic keys refuse.

| Operation byte | Operation | Required successful facts | Canonical stream |
|---:|---|---|---|
|1|AUTHENTICATE_MANIFEST|Exactly one MANIFEST for its admitted slot; exactly the issued ASSET rows for that manifest, including a declared zero-asset set where applicable.|Absent|
|2|READ_SNAPSHOT|Exactly one SNAPSHOT for its admitted slot.|Absent|
|3|SCAN_RECOVERY|Exactly one RECOVERY per issued file slot in the admitted case’s five-directory scope; absence is an explicit record.|Absent|
|4|READ_PERIOD|One PERIOD; AMOUNT1–6 for period; exactly N1 ATTEMPT rows; for each attempt AMOUNT7/8 and every applicable final/unused amount; exact declared attribution counts.|Absent|
|5|ENCODE_LEDGER|One TRANSACTION; exact referenced PERIOD/ATTEMPT/AMOUNT plan rows; one SUMMARY.|Required, nonempty|
|6|ANALYZE|One SUMMARY; exact issued result-family summary population.|Required, nonempty|
|7|VALIDATE_RESULT|Exactly one VALIDATION for the held result FD.|Absent|
|8|VALIDATE_GENERATION|Exactly one VALIDATION for each admitted generation/marker FD; exact predecessor coverage.|Absent|

ENCODE_LEDGER’s parent request contains START, TRANSACTION and its complete typed plan, then TERMINAL. No untrusted object, arbitrary JSON or executable selector enters this request.

Required-record cardinalities are supplied by the externally authenticated admitted-operation descriptor, not inferred from child output. Missing applicability/attribution freezes; it cannot reduce required rows.

A well-framed REFUSED/ERROR reply may contain a validated prefix of facts, with START/TERMINAL declaring that actual prefix. It cannot be used as a successful result. Missing END, EOF, required successful facts, clean matching exit or held-FD validation means **no successful operation**, regardless of partial facts.

Reaped exit codes:0 for terminalOK,2 for terminalREFUSED,3 for terminalERROR. Signal termination, mismatched exit, malformed framing or absent terminal is operational failure. Only a later independent witness may determine whether a specified refusal was the intended exercise outcome.

## 5. F2 — expired absolute budget

### 5.1 Durable anchors before mutation

Before any transaction publication, the parent must possess the existing validated owner/intent identity and the latest **already durably acknowledged** period/reservation receipt. Required intent preparation, encoding and validation consume the same absolute invocation budget.

If that preparation does not finish, no transaction is admitted. Existing reservation exposure remains. Pending bytes are retained but never treated as a completed generation.

This cure chooses **reliance on existing durable anchors**, not a new post-deadline encoded failure file. There is no new artifact, slot, decoder, parser or mandatory persistence attempt after expiry.

### 5.2 Literal transition

```text
ACTIVE with deadline D
→ observed monotonic time ≥ D
→ EXPIRED: prohibit every new supervised phase
→ cancel further input; accept no new control facts or result authority
→ terminate the exact owned child
→ reap that exact child
→ PRESERVE_UNACKNOWLEDGED
→ release owned locks only after successful reap
→ return operational failure
```

| Expired-state action | Exact rule |
|---|---|
|Budget|Retain original D. No reset, grace decoder budget or replacement invocation inside this invocation.|
|Parsing|No new manifest, ledger, recovery, result or generation decoder. No unsupervised substitute. Fixed header bookkeeping does not confer authority on post-expiry data.|
|Termination|At expiry, one SIGKILL attempt to the parent’s verified owned child; no PID search or child-supplied target. A prior pre-expiry soft termination does not extend D.|
|Reap|One checked reap of that owned identity, with ordinary interrupted-syscall handling. No unbounded application retry loop.|
|Evidence|Keep owner, intent, reservation, pending bytes and existing generations. Do not truncate, delete, overwrite or reuse a slot.|
|Accounting|Retain prior durable settled charges and conservative unresolved ceilings/cumulative liabilities. No acknowledgement, cancellation proof or unused-remainder release.|
|New durability|If it cannot be proved, stateDURABILITY_UNPROVED. Surviving marker presence is insufficient.|
|Failure return|Fixed statusERROR/DEADLINE, or the specific SIGNAL_ERROR/REAP_ERROR/IO_ERROR. Never completion or expected-refusal PASS.|

After successful reap, lock release is a finite operation sequence: stop accepting child facts; close child transport descriptors; perform the checked unlock and close on the owned period-lock descriptor; release the owned run lock; return failure. No new file synchronization is required to manufacture an expiry receipt.

Signal failure, ambiguous identity or failed reap enters **OWNED_CHILD_ERROR**. The normal unlock branch is forbidden while that child remains unaccounted for. There is no false promise of finite wall-clock release against a broken or indefinitely blocked kernel primitive: actual successful termination/reap support is a dispatch prerequisite. This exceptional state is operationalERROR, retains ownership and evidence, and cannot be counted as a successful timeout control.

Thus the contract bounds application actions without inventing a hard elapsed-time guarantee for trusted OS calls.

### 5.3 Next-invocation recovery predicate

A later separately issued recovery invocation has its own disclosed absolute budget. Before any new admission it must:

1. Establish exclusive ownership and obtain the same verified period lock.
2. Supervise the complete known-slot recovery scan.
3. Validate the governing basis and generation chain through held descriptors.
4. Recognize any intent/pending/partial artifact, conflicting successor, unproved synchronization or unreconciled reservation as incomplete.
5. Retain all affected liability; freeze if a compatible conservative bound is unavailable.
6. Publish any required new recovery generation in an unused allotted slot and complete current synchronization before acknowledging **that new recovery act**.

Failure, unknown predecessor, unavailable reap/ownership evidence, exhausted generation slots or ambiguous durability preserves and freezes. Recovery cannot infer historical acknowledgement from marker presence, refund exposure because the old process timed out, or remint an attempt ID.

## 6. Closure and remaining boundary

The header, record widths and9MiB envelope were checked with standard-library integer arithmetic only. No product import, protocol execution, source/witness implementation, runtime trial, file write, provider call or paid act occurred. Displayed source passed through whole-line screening; no guard refusal or new exposure occurred.

Existing PS28–68 remain **unmeasured fictional proposals**. This cure changes byte interpretation, not their numerical maxima. Their consuming protocol/schema version must be updated before any later admitted implementation.

**Not supplied:** F3’s exercise/run/generation schedule; actual runtime/process/filesystem support; independent acceptance of this cure; current billable counts, monetary exposure, measured expected cost or firing readiness.

**Stop for preservation and different-checker review, including a challenge to PR235’s qualifications.**