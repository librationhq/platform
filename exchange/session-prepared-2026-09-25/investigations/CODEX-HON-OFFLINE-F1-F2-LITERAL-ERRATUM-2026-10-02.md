# HON offline F1/F2 — literal append-only erratum

## Basis, findings and precedence

T0, off cliff, proposal only under founder219/220. Maker B authored the preceding contract and this erratum; root is the different checker. Requested GPT-6.1 Sol High; served model/effort telemetry unavailable. Read clock:2026-10-02 00:29:40 UTC. No operative or runtime acceptance is claimed.

Read completely and authenticated:

| Source under P | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-HON-OFFLINE-F1-F2-LITERAL-ERRATUM-BRIEF-2026-10-02.md |1744|18c4e52e9b0b407d5ea7dc9aad478fd02a0ced0d7a11b9c9d40e36a252eb9fde|
| doors/CODEX-HON-OFFLINE-F1-F2-ROOT-REVIEW-2026-10-02.md |8448|d4ee0350ebf33d1bc5d2567f895e60d9e4bc15f0447125128c440e7cdff636cd|
| investigations/CODEX-HON-OFFLINE-F1-F2-EXACT-CURE-REPORT-2026-10-02.md |19743|e4c6c4c2decaeca2e623cd28ec38d454ada2db84f0537107eeefcb3eb085dd56|

P=/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25.

All three findings are supported. F1-A exposes legitimate generation/marker receipts tied at(type11,S0,I0). F1-B identifies an ambiguous contents list, not a proved conflicting execution. Its conditional-field finding is a clarification:the prior specific unused-field rules already override general requiredness. F2-A correctly identifies the absent between-phase/no-child branch. No finding is mechanically expanded into a broader defect.

This text replaces only prior cure199/212's order/key rules, clarifies172–187's presence rules, and replaces233–257's unconditional child-expiry path. The64-byte header,512-byte layout,closed enums,eight operations,liability semantics,held-FD validation and limits remain unchanged. PS57's9MiB envelope is output-only; the separately bounded ENCODE request is not included in a9MiB total duplex claim.

## E1. Semantic keys and total order — F1-A

S=object_slot; I=index. ID means the exact declared-length ASCII byte string, excluding zero padding. The external admitted-operation descriptor supplies a finite one-to-one mapping from each declared object identity to its allowed slot/ID/held descriptor; an input cannot issue itself a new mapping.

| Type | Exact semantic key within one operation/direction | External identity constraint |
|---|---|---|
|1 START|(1)|Exactly one; ID must equal the issued invocation identity.|
|2 MANIFEST|(2,S)|S identifies exactly one issued manifest; ID must equal its issued ID.|
|3 ASSET|(3,S)|S identifies exactly one issued asset receipt; ID must equal its issued ID.|
|4 SNAPSHOT|(4,S)|S identifies exactly one issued snapshot; ID must equal its issued ID.|
|5 RECOVERY|(5,I,S)|Directory/file pair maps to exactly one issued artifact ID; inconsistent or unissued pair refuses.|
|6 PERIOD|(6)|Exactly one admitted period ID; its basis/chain digests do not remint identity.|
|7 ATTEMPT|(7,S)|S maps to exactly one stable logical attempt ID; changed execution/basis cannot create a second row for the same slot.|
|8 AMOUNT|(8,S,I)|Subject slot and amount code identify exactly one amount; receipt digest/value cannot create a second amount key.|
|9 TRANSACTION|(9)|Exactly one admitted stable transaction ID.|
|10 SUMMARY|(10,ID)|Exactly the issued result-family ID set for the operation; no child-selected extra family.|
|11 VALIDATION|(11,ID)|Exactly the issued held-artifact ID set; each ID maps to one separately held FD identity and expected digest.|
|12 TERMINAL|(12)|Exactly one per direction; transport completion is not publication acknowledgement.|

For VALIDATE_GENERATION, the issuer assigns distinct IDs to each generation and each marker, and binds each separately to its held FD,artifact kind,generation slot,expected identity/digest and required predecessor coverage. A generation and marker for the same slot cannot share an ID. Neither ID can stand in for the other. All admitted generation/marker receipts remain required; no reduction to one receipt.

Fact records have the strict total sort tuple:

`(record_type, S, I, ID)`

Compare the first three components as unsigned integers and the final component lexicographically as unsigned ASCII bytes; a proper prefix sorts before its extension. An absent ID compares as the empty byte string. S/I retain the prior per-type required values or zero when unused. START is first; TERMINAL is last; neither participates in fact sorting.

Semantic-key uniqueness is checked independently of order. A repeated key with identical512 bytes is DUPLICATE; the same key with differing bytes is CONFLICT. Both refuse. Wrong issued ID/slot/FD mapping is IDENTITY_MISMATCH, even when its tuple would otherwise sort. Valid distinct type11 IDs break the former(11,0,0)tie deterministically. No digest/content tie-break can legalize a duplicate key.

This order governs successful reply facts and the ENCODE request facts below. An error/refusal prefix must still be unique and ordered; it does not waive successful cardinalities or become a successful operation.

## E2. Literal ENCODE request order — F1-B

The earlier sentence listing START,TRANSACTION,plan,TERMINAL is superseded as a contents list. It does not authorize TRANSACTION-first serialization.

The only legal successful ENCODE_LEDGER request is:

```text
BEGIN with one START
RECORDS containing one PERIOD(type6)
then all required ATTEMPT(type7)rows in total order
then all required AMOUNT(type8)rows in total order
then exactly one TRANSACTION(type9)
END with one TERMINAL
EOF on the request transport
```

Adjacent facts may be packed into one RECORDS frame,up to eight complete512-byte records; frame boundaries do not alter this order. Zero ATTEMPT rows are legal only when the externally admitted plan requires none. The exact complete plan/cardinality/action relationships remain governed by the admitted transaction descriptor and retained accounting contract. Required amounts cannot be omitted because the plan contains an unknown value.

No MANIFEST,ASSET,SNAPSHOT,RECOVERY,SUMMARY,VALIDATION,canonical or diagnostic payload appears in the request. The reply still requires its existing TRANSACTION/plan/SUMMARY facts and canonical ledger,ordered under E1.

Request START:N0=all request fact records excluding START/TERMINAL;N1=0 canonical bytes;N2=0 diagnostic bytes;N3=actual total request frames. The two zero values are present canonical numeric zeros. Request TERMINAL similarly declares observed request frames/records and two present zero stream lengths,with SHA256(empty)for both stream digests. D1 in START hashes the request facts in this exact order;D2 binds the externally issued request/basis. Request terminalOK certifies transport completion only.

## E3. Exact presence masks — F1-B

Bit0=ID;bit1=D1;bit2=D2;bits3–6=N0–N3. All higher bits zero. Masks below are unsigned16-bit values at offsets2–3,big-endian. No other mask is legal for the indicated type/condition.

| Type / condition | Mask | Numeric lanes present | Conditional rule |
|---|---|---|---|
|1 START|0x007F|N0,N1,N2,N3|Zero-length streams are present zeros.|
|2 MANIFEST|0x001F|N0,N1|N2/N3 absent.|
|3 ASSET|0x000F|N0|N1/N2/N3 absent.|
|4 SNAPSHOT|0x003F|N0,N1,N2|N3 absent.|
|5 RECOVERY,stateABSENT|0x0009|N0|N0 present zero;D1 absent.|
|5 RECOVERY,other allowed state|0x000B|N0|D1 present;N1/N2/N3 absent.|
|6 PERIOD|0x007F|N0,N1,N2,N3|All required,including legitimate zeros.|
|7 ATTEMPT|0x001F|N0,N1|N2/N3 absent.|
|8 AMOUNT,known|0x001A|N0,N1|D1 present;reduced numerator/positive denominator;N2/N3 absent.|
|8 AMOUNT,unknown|0x0002|None|D1 present;stateFROZEN/reasonUNKNOWN_LIABILITY;both operands absent.|
|9 TRANSACTION,action1 reserve or2 settle|0x007F|N0,N1,N2,N3|N2=attempt slot0–31;slot0 is present canonical zero.|
|9 TRANSACTION,action3 refresh or4 recover|0x005F|N0,N1,N3|N2 absent;no numeric zero substitute.|
|10 SUMMARY|0x007B|N0,N1,N2,N3|ID,D1 present;D2 absent.|
|11 VALIDATION,operation7 VALIDATE_RESULT|0x005F|N0,N1,N3|N2 absent;N3 required,including zero predecessor count.|
|11 VALIDATION,operation8 VALIDATE_GENERATION|0x007F|N0,N1,N2,N3|N2=generation slot0–7 for each generation/marker receipt.|
|12 TERMINAL|0x007E|N0,N1,N2,N3|ID absent;D1/D2 present.|

VALIDATION is forbidden in other operations. An absent numeric lane has its presence bit cleared and all65 storage bytes zero. A present zero has its bit set,length byte1,ASCII0 and63 zero padding bytes. Absent ID/digest and all unused fields retain their prior all-zero representation. Unknown AMOUNT retains its unknown semantics; its mask does not grant accounting permission.

## E4. Expiry with and without a current child — F2-A

Track current ownership separately from historical child/PID receipts:

- NONE:no child admitted in the current phase and no owned unreaped child.
- REAPED:the last owned child has a checked reap receipt;no currently owned unreaped child.
- OWNED_UNREAPED:the current child has exact parent-established identity and no reap receipt.
- AMBIGUOUS:ownership/reap identity cannot be proved.

The recorded monotonic absolute deadline D never changes. Before admitting each next phase and before any new transaction/publication action,check D. If expired,prohibit the next child and all new decoder/encoder/parser/persistence phases;accept no further result authority.

| Ownership at expiry | Exact branch |
|---|---|
|NONE or REAPED|No signal,no wait/reap call and no use of a remembered PID. Close only actually owned residual transport handles. Preserve evidence and conservative liabilities. Perform the checked unlock/close only for lock descriptors currently owned;return ERROR/DEADLINE. A prior reap failure cannot be labelled REAPED.|
|OWNED_UNREAPED|Use the prior exact-owned-child termination/reap branch. Normal checked lock release follows only successful accounted reap. Failed signal/reap enters OWNED_CHILD_ERROR and prohibits unsafe normal unlock.|
|AMBIGUOUS|Return/record operationalERROR with IDENTITY_MISMATCH or REAP_ERROR as applicable;do not signal an unproved identity or manufacture successful reap. Preserve ownership/evidence;normal unlock remains prohibited while a potentially owned child is unaccounted for.|

An already completed durable act retains its historical receipt;expiry does not rewrite it. No new acknowledgement,liability release,cancellation proof or completed-generation claim is issued for the unfinished act. If new durability is unproved,the prior durable intent/period/reservation anchors and retained pending evidence govern conservative recovery. No post-deadline failure-file encoder is added.

The NONE/REAPED release branch is finite:stop accepting facts;close actually owned transports;checked unlock and close of the owned period lock;release the owned run lock;return failure. Omit operations for handles/locks never acquired. A failed release is IO_ERROR,not successful timeout evidence. No reset/retry loop or new budget is created.

Next invocation follows the retained mandatory supervised recovery predicate under its own separately issued budget. It recognizes incomplete intent/pending/partial evidence,validates current chain/ownership,retains unresolved liability,and acknowledges only its own newly established durable act. It cannot acknowledge the expired invocation. Actual kernel behavior and successful ownership/signal/reap/filesystem primitives remain factual dispatch prerequisites;no hard kernel-time bound is asserted.

## Static checks, history and remaining boundary

Static text checks cover all12 semantic-key types,the16 presence-mask rows,the exact request type order6→7→8→9,and complete ownership branch coverage. They establish specification structure and mask arithmetic only;no packet parser,candidate executable,protocol interaction or OS trial was run.

No field offset,numerical PS maximum,64-byte header,512-byte record or9MiB output limit changes. The consuming protocol/schema version must bind this complete append-only definition before implementation. F3 remains assigned to a distinct planner:the withdrawn assignment to B created no files and fulfilled no independence requirement.

Actual implementation,source/witness independence,runtime support,F3 sufficiency,monetary bound,measured expected cost and firing readiness remain unaccepted. Only this new erratum file is authored;the preceding reports remain unchanged. Root independently checks this cure. Recorded stop:preservation and review before further work.
