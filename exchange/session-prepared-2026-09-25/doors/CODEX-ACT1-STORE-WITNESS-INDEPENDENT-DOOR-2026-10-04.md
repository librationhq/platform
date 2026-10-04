# ACT1 store witness — independent source door

2026-10-04. Independent checker, not the witness or product maker. Delegated report-only review; T2 authority-test source, off runtime/activation/person-effect cliffs. All native assertions remain **UNRUN**. Root owns disposition.

## Verdict

**Finite witness correction required before source qualification for implementation.** Two P1 coverage holes permit specifically broken isolation/locking implementations to pass their advertised controls. Neither requires a new contract, generic harness, broader policy decision or held source. No P0 was found. The selected four-table fixture-only store/reader contract remains useful and bounded; after correction and different-checker review, proceed with its product implementation. This report does not demand complete ACT1 domain acceptance before that work.

The 45 actual test-method definitions cover substantial direct service/SQL behavior. Missing product symbols, schema, privileges, apparatus or timing barriers are explicit errors, not behavioral reds or skips. Source compilation is not native qualification.

## Exact reviewed identities

All five files were read whole. Lengths and SHA256 were independently measured:

| Source under session-prepared-2026-09-25 | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-ACT1-STORE-WITNESS-MAKER-2026-10-04.md | 5495 | a45b8483a06ab26de53b0bd6e61d1f60a0a9e9b40889e5735eb1ce95da945df8 |
| investigations/CODEX-ACT1-FIRST-SLICE-CONTRACT-2026-10-04.md | 63185 | 84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391 |
| doors/CODEX-ACT1-FIRST-SLICE-CONTRACT-INDEPENDENT-DOOR-2026-10-04.md | 25674 | 8057363e4b864f29cb93cc254cdf67f63377cf73f22162d8412f6b04617f1e48 |
| witnesses/act1-store-2026-10-04/test_notification_activation_store.py | 70694 | 1cc5271e91127274117d26321c22e6ef6e2f13a88db3911d5f8a7272317f4408 |
| witnesses/act1-store-2026-10-04/HANDOFF.md | 10104 | 66fcdb06d65be28fbfe5f0b7103df09fc9510a996cd73f1b609d11b212c73760 |

Observed origin/main: f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Product/canon evidence below came only from git show/grep of that ref; stale worktree product was not used. START_HERE and Codex adapter were read from that ref. Constitution Card and E2 tier/role clauses were read; no full-constitution reading claim. Pins printed:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
```

## Actionable findings

### W1 — P1: production reader's global guard is supplied by the witness

Witness lines 721–736 explicitly acquire global_source_epoch FOR SHARE on the app connection before calling production require_notice_authority. Lines 269–278 likewise test explicitly written locking statements. These prove lock privileges and the staged cycle, but cannot establish that the production reader itself takes its required global guard.

**Falsifiable consequence:** remove the global guard from read_notice_authority_v1 while retaining tenant/control guards. The staged mixed-cycle test still holds that guard and can still produce the expected 40P01 victim/survivor result. A broken production lock protocol escapes this control. The exact contract requires global → tenant → control.

**Finite cure:** keep the explicitly staged mixed-cycle case with that narrower description. Add one bounded test invoking the real reader with no app-side prelock. Observer holds global FOR UPDATE; registrar independently holds the own tenant FOR UPDATE. Start the real reader on app. Its first blocking backend must be observer; release observer's global lock, then require its blocker to become registrar. Release tenant and verify the actual decision/currentness result. A separate control-lock barrier can verify tenant precedes control using the same fixed connections. Use actual pg_blocking_pids barriers, finite cancellation/join cleanup and loud setup errors. The omitted-global and reversed-order mutants must fail this production-path case. No callback or invented API is needed.

### W2 — P1: cross-campus table negatives can be vacuous

Witness lines 342–355 expect no foreign rows from each tenant activation table. NativeFixture lines 35–60 and setUp lines 96–136 require foreign source IDs, but never require or positively observe a foreign campus_control, notice_bundles or notice_acts row. FORCE-RLS flags at 1024–1040 do not prove the policy predicate isolates an existing foreign row.

**Falsifiable consequence:** an overly broad USING policy, with ENABLE/FORCE flags still true, can pass the table negatives if the supplied foreign activation tables are empty. The explicit foreign reader call can still refuse on its own tenant-context check, leaving the base-table disclosure defect unchallenged.

**Finite cure:** the dedicated cross-campus fixture must contain an actual foreign control/bundle/act chain, prepared by the later fixture owner. For this test supply observer under trusted foreign tenant context and positively observe each foreign table's rows before checking app tenant A returns none. Assert observer's actual context; do not infer existence from UUID labels. The fixture owns setup and connections; tests still do not provision/connect. A permissive RLS-policy mutant must fail. This uses the existing fixture shape and known tables.

### W3 — P2: source-vector expectation roundtrips through Python JSON

Witness lines 552–589 builds independent positional arrays correctly in SQL, but line 586 sends json.dumps(value) from the driver-decoded JSONB value back into PostgreSQL. The line 581 comment's “never Python JSON” claim is false. Final serialization is PostgreSQL text, yet Python sits between the original SQL numeric representation and that text.

**Consequence and precise scope:** driver conversion of arbitrary JSONB decimal numerics can lose precision or scale; re-encoding can disagree with an honest original JSONB commitment. A default Python float decoding can turn an exact decimal with more precision into a rounded value, or a numeric scale such as 1.000 into 1.0. No actual numeric-loss result was run, and no concrete loss was established for this prescribed fixture: ordinary production Python constructors plus the existing boolean/integer policy rows can roundtrip faithfully. This is a canonical expectation defect/coverage limit, not an observed product authority failure.

**Finite cure:** return each independently constructed array as SQL ::text, or hash that independently constructed array in the same SQL statement. Consume those exact text/byte results directly, without driver JSON decoding and json.dumps. Add one finite nested numeric/text vector if broad JSONB canonical fidelity is claimed. Preserve all field ordering, signed decimal expiry text, UUID sorting, absent tenant-freeze and empty-token semantics. Product source_commitments_v1 must remain outside expected-value construction.

### W4 — P2: known service error cases are prematurely grouped with product-specific deferrals

HANDOFF line 36 groups owned bundle/act-service 40P01 coverage with unknown nested helper names and sabotage seams. Witness lines 640–675 exercises a direct registrar transaction followed by 22012; lines 721–812 exercise the production Python reader and explicitly staged cycle. Neither measures record_fixture_bundle/apply_fixture_act rollback/error propagation.

The service APIs and connections are already exact. Their test source can be prepared now. For each operation, W performs the earlier tenant/control mutation; service S on registrar follows its own global → tenant → control path and blocks on W; W then seeks global via the fixed policy mutation. Record the actual 40P01 victim. If S loses, assert original 40P01 propagation, absent new bundle/act/request/revision/digest changes, idle/context recovery and zero hidden replay. If W loses, label only that observed branch and verify the service's lawful coherent outcome. For an act whose bundle predates a committed W change, fresh evaluation must refuse its stale pin. An unobserved service-victim branch remains unobserved and needs later native capture; source preparation does not require an invented error-injection API.

A compact shared finite arrangement is sufficient. Actual transaction victims, missing-grant mutants and per-hunk sabotage stay native evidence, never source assertions of success.

## Accepted finite coverage and source checks

- The exact dataclass/SQL interfaces, normal TypeError versus supplied-value ValueError distinction, closed P0001 DETAIL mapping, tagged 13-column read row and native 42501/23505/22012/40P01 distinctions align with §11. No broad DatabaseError earns a negative. Server-field inputs are ACL-negative cases; they do not claim trigger mismatch verification under broader grants.
- Fresh stored-synthetic TRUE, named fictional seat, signed artifact/case-token, future expiry and owner-provisioned zero-revision control are rechecked. Four supplied connections are distinct; actual app/writer and registrar principals/context are asserted. Supplied module names are compatibility checks, as handback says; genuine import/provisioning/custody closure remains with apparatus.
- Direct SQL registrar chain, service replay/non-replay, no-authorize control, exact target revoke, nonrevival and fresh replacement are meaningful new-contract cases. They claim neither incumbent B2 red nor a real issuance permit.
- Actual-role row-lock success and zero-row/self-assignment guard UPDATE refusal are separate. Present helper grants plus later-created function/table/sequence role probes are useful. Absence of a PUBLIC default-ACL row alone proves little, but effective future-function denials and app invocation refusal provide the paired control. Actual creator/probe creation and explicit intended-reader grants still require owned native capture.
- Revoke tests cover synthetic flip, actor disable, expiry/ended notice, frozen/missing policy and exact prior/second-stop refusal. Lines 1145–1205 supply an actual tenant-before-control/no-global-wait arrangement; native barriers remain unrun.
- The source matrix uses pre-approval preparation for signed-word variants. Current 0106 forbids changing OLD approved content but explicitly admits invalidation first, then editing pending content. The denied signed instruction test is separately labeled incumbent evidence. Current 0006 makes approvals UPDATE/DELETE/TRUNCATE immutable via an ENABLE ALWAYS statement trigger; approvals are not a missing mutable-hook family. New immutable approval insertion alone cannot alter the bound commitment; notices.approval_id is the source hook. No new approvals invalidation hook is demanded.
- The six mutable attachment homes are tenants, operators, notices, case-token changes, tenant freeze and the two global policy keys. The matrix observes real affected rows/epoch deltas and rolls them back; individual committed-source tests check old decisions/authority do not repin. Ordinary state-only moves preserve exact expiry; NULL, elapsed and writer-changed expiry are distinct. Actual source constraints/grants and variants remain fixture qualification, not presumed runtime success.
- LP bundle/request/act expected bytes are independent of product encoders; NULL/present UUID, zero/int and empty-field helper examples are present. The maximum-u64 check exercises the witness helper only, so it is not a product bigint-boundary acceptance result.
- Mixed-cycle cases record one actual victim, and deterministic writer/reader rollback controls are separately labeled. No timeout is called a deadlock; two finite threads are canceled/joined under supplied connection custody. W1 narrows what their staging can prove.

## What to complete now and what genuinely waits

Complete W1–W3 in the witness correction and prepare W4's finite known-service cases. Do not promote absent actual victim evidence. Other inexpensive known-interface controls can share finite cases: same-tenant wrong bound actor/prior/bundle; fresh ratify/authorize after elapsed/frozen readiness; app/registrar cannot SET ROLE invalidator; grant attempts leave effective forbidden privileges unchanged. PostgreSQL GRANT may warn and grant nothing, so do not assume every failed grant attempt raises 42501. These are useful bounded additions, not a demand for all combinations.

Actual nested trigger/helper signature closure, isolated deferred-chain sabotage, malicious TG_RELID/attachment/search_path variants, source/bound-file/per-hunk mutants, migration/default creator capture and all native imports/apply/isolation/role/timing/victim evidence genuinely await independently checked product bytes and owned apparatus. A negative that reaches an unrelated setup/schema error cannot earn acceptance. The current direct pointer refusal is useful but does not replace the deferred-chain sabotage pair.

## Static result, manifest and stop

Observed with python3 -S -B: ast.parse succeeded; compile of the AST succeeded without execution; **45 test-method AST definitions**. This count excludes helpers and parameterized subcases. No module import/collection/test run, SQL/native/database/container/provider/network/install/paid/person effect, Git mutation, gate/CI/PR/merge/deploy occurred.

Sole new write: this named ordinary exchange door, through normal require_escalated. No witness/product/canon/instrument or existing file was edited. No held/private/vault/secret/client/session-transcript/raw47/five-consumer/rejected content was read; no ACT0 A2/Q45 metadata or RET write. Q39–Q45 and named holds survive.

**STOP:** root receives two finite P1 holes and two P2 corrections. One witness correction and independent recheck are the next bounded action. Store implementation can follow scoped source qualification; consumer wiring, guard-to-adapter/SEC7b, sealed proof/export, fake-runtime isolation, actual human/campus custody and every real gate remain separate owed work. No blanket complete-store or ACT1 verdict is issued.

## Independent W1–W4 correction recheck — 2026-10-04

**Scoped witness-source qualification: W1–W4 are resolved. No material new defect remains in this correction.** Root's separate review still applies. The selected fixture-only store/reader implementation can proceed after that source disposition; neither this door nor compilation earns a native, complete-store, consumer, sealed-proof, real-custody or ACT1 verdict.

### Exact basis

Reviewed the entire diff from continuation 335d91880, all new helpers/call sites at current witness lines 1238–1568, the changed cross-campus/vector cases, and the full handback append. The baseline witness at that ref was independently measured as 70694 bytes / SHA256 1cc5271e91127274117d26321c22e6ef6e2f13a88db3911d5f8a7272317f4408, matching this door's original target.

Current identities independently observed:

- Test source: **91473 bytes / SHA256 5d74d65afe9b8e6b8f819ad8b7bf4d83f2b80dba2e44fbc7a6ee1c105fdc07fd**.
- HANDOFF: **15200 bytes / SHA256 7aad371373d6ff1ff5965c6b40696ee69ddc7999d56e19bc3ff0a218b4dbfda9**. Its first 10104 bytes still hash to 66fcdb06d65be28fbfe5f0b7103df09fc9510a996cd73f1b609d11b212c73760; the 5096-byte append preserves its history.
- This door before this append: **14103 bytes / SHA256 ceb5db160f309a120a2de7e66f86edf907b8d67434230544aa85a4a0abd5a68b**.
- Contract remains the previously reviewed 63185-byte 84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391 source. No contract or product correction was needed or made here.

### Dispositions

| Finding | Independent disposition |
|---|---|
| W1 P1, witness-supplied global guard | **CURED in source.** The new production-reader case at 1252–1310 invokes the actual Python reader with no app prelock. Independent observer, registrar and writer hold global, tenant and control respectively. Actual blocker observations must name those principals in that order; the test releases each barrier sequentially and requires the exact resulting decision. Omitting global or reversing these acquisitions fails this case instead of inheriting a test-supplied lock. The old mixed cycle is explicitly described as staged abort/survivor evidence. Native guard retention and implementation-specific per-hunk mutants still require actual product review/capture; this source observation does not claim them. |
| W2 P1, vacuous foreign rows | **CURED in source.** Lines 343–381 require observer to be actual nonprivileged spine_app under trusted foreign context, positively join a foreign bundle→ratify→authorize/control chain, and positively read nonempty foreign rows from all three tenant metadata tables. The own-context foreign reader succeeds before appA table/function negatives. A permissive RLS predicate can no longer pass merely because those tables are empty. Fixture-owner creation, actual import/custody and trusted context remain later apparatus duties. |
| W3 P2, JSON roundtrip | **CURED in source.** Lines 607–617 return independently constructed arrays as exact PostgreSQL ::text and hash their UTF8 bytes directly in the witness. No driver JSON decoding or json.dumps remains on that expected path. The added 1312–1321 finite decimal/nested-text vector challenges scale, precision and escaping through SQL text; it does not use the product encoder or claim broad serializer qualification. Its actual PostgreSQL result remains UNRUN. |
| W4 P2, deferred known-service errors | **CURED as source preparation.** Helper 1323–1461 and tests 1463–1467 invoke the exact production record/apply services, with no registrar prelock, proxy, failpoint or fake implementation. Their original error, owned rollback, IDLE/context, source/epoch/chain and request-row assertions are present. No actual victim is claimed until native execution supplies one. |

The W4 cycle is reachable under the declared protocol: W's timezone update acquires tenant and the source hook's control lock; S takes its own global SHARE then blocks on W's tenant. Only after that actual blocking barrier does W update the fixed global policy row and seek the globally conflicting invalidation lock. Both connections therefore participate in the intended cycle. Unknown helper names are not needed to prepare it.

Exactly one original native DeadlockDetected/40P01 must escape. A service victim cannot return a receipt; it must restore IDLE and the registrar/trusted-tenant context, leave its requested bundle or act absent, and preserve authority revision/pointer/digest. A surviving writer commits only its expected source/epoch changes. The act's explicit subsequent evaluation keeps the original request/revision and must refuse the now-stale pre-existing bundle. If W is the actual victim, source/epoch changes roll back and the service must return a lawful coherent receipt. The source labels and prints only that measured victim; the other branch stays unobserved. Hidden retry swallowing the sole error fails the one-victim assertion.

### Compact additional controls

The added same-tenant actor/prior/bundle negatives at 1469–1496 positively observe a different active bound-context seat and avoid foreign-FK/setup ambiguity. Elapsed-expiry and committed-freeze act negatives at 1498–1535 keep the actual applicable refusal sets finite; freeze plus global-source drift appropriately admits FROZEN or STALE_SOURCE without inventing priority.

The actual SET ROLE case at 1537–1545 requires non-superuser authenticated session custody without invalidator membership, then demands native 42501 under app/registrar. A privileged authenticated session merely SET ROLE'd into a runtime role is explicitly unqualified for this control. The GRANT case at 1547–1568 checks effective forbidden INSERT privilege inside the same transaction before rollback, so a successful unauthorized grant cannot be concealed by test cleanup. A native 42501 or warning/no-op is acceptable only when effective privilege remains absent; a subsequent app INSERT still denies. No generic policy framework or additional API was introduced.

Threaded cases have finite waits, actual blocker queries, cancellation limited to supplied operations and joins before return. Missing barriers, changed fixture facts, unexpected native errors and nonquiescent workers remain errors. Runtime ownership must ensure adequate initial future expiry, the declared short-expiry timing window, appropriate observer role/context per dedicated case, actual creator/default probes and a bounded native deadlock detector. None has been measured here.

### Static evidence, manifest and stop

Observed with python3 -S -B: AST_PARSE_OK; COMPILE_ONLY_OK; no module execution; **53 test-method definitions** (prior 45 plus 8 new definitions; helpers/subcases excluded). Current source identities and both preserved prefixes were checked before this append.

This recheck acquired no new product/native/held/private source and ran no imports of the witness or product, test collection/execution, SQL, database, container/Docker, network/provider/install, Git mutation, gate/CI/PR/merge/deploy or person effect. Sole write is this append through normal require_escalated, preserving the original 14103-byte door. T2 static review evidence remains off runtime/activation/person-effect cliffs.

**STOP:** return this scoped source qualification to root. Exact product nested-helper closure, deferred-chain/attachment/search_path sabotage, bound-file/per-hunk mutants, actual migration/default creator/role/import/isolation/timing/victim captures and the separate consumer/SEC7b/proof/fake-runtime/real-use obligations remain owed. All runtime assertions are UNRUN. No further source permutations or broad replan are requested by this correction door.
