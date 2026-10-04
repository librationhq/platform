# ACT1 sender origin/preparation witnesses — independent source door

Verdict: **SOURCE REPAIR REQUIRED: one grouped P2 witness-oracle finding in the successful detail controls of methods 5 and 7.** No P0 or P1 defect was demonstrated in this finite witness scope. The required cure is confined to exact full-row delta assertions for those successful controls, followed by independent re-review of the new freeze. Root owns adjudication and dispatch. This report neither edits nor accepts its own cure.

All eight new methods are **native UNRUN**. This is T2 fictional source review, adjacent to sender/schema/proof integrity, with no cliff action executed. I am the independent GPT-6.1 Sol High door and authored none of the target witness, product, contract or support. Sole write is this NEW ordinary door, with upfront require_escalated. No canon/product/test/witness/support/Git mutation, product or test import/execution, native SQL/parser/server, database/Docker/network/acquisition, provider/person/paid act occurred. Static parsing and compilation below never execute compiled objects.

C = /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923. P = C/exchange/session-prepared-2026-09-25. W = P/witnesses/act1-sender-origin-2026-10-04/test_notification_activation_origin.py. H = its HANDOFF.md. S = P/source/act1-sender-2026-10-04. Line numbers below identify the frozen W, unless another source is explicitly named. Canon/public main bodies were read only by literal git -C C show origin/main:<path>; working product in C was not substituted.

## P2 — successful detail controls do not prove their declared complete delta

**Claim.** H's finite method table says method 5 leaves detail as the sole durable row change; its genuine-bookkeeping controls are part of the positive/negative discrimination for initially sending and previously committed preparation. The complete delivery-row comparison necessary to establish that claim is absent in method 5, and method 7 has the corresponding gap after its successful later same-value-marker/detail bookkeeping. This weakens the successful controls, while leaving the complete post-refusal snapshot checks intact.

**Exact evidence.** `_delivery`, lines 182–186, selects only delivery_id, state, preparation_transaction_id, the nine origin fields and origin_outbox_id. It excludes detail itself, attempt_count, receipt_ref, updated_at and other incumbent delivery fields. In `test_initial_bound_sending_and_later_detail_cannot_prepare`, lines 380–388, the successful UPDATE at 383 changes detail, then the final equality explicitly omits `deliveries` from the before/after snapshot comparison. The final `_delivery` assertion cannot prove that the requested detail was stored or that every other delivery field stayed equal. It also cannot detect another delivery row appearing or changing in that excluded relation.

In `test_outer_rollback_then_real_edge_and_no_later_adoption`, lines 443–455, `unadmitted` is a complete pre-bookkeeping snapshot. The UPDATE at 450 mentions the marker with the same value and sets detail. After its commit, lines 454–455 compare only `_delivery`'s selected tuple and admissions. There is no exact final delta from `unadmitted` across the delivery row and the other baseline/history relations. `_finish` compares current data with current observer; it proves agreement/durability, not equality with the earlier allowed delta.

**Falsifiable consequence.** Consider a source regression in the delivery BEFORE path that, during one of these successful same-state detail writes, also increments NEW.attempt_count. Attempt_count is incumbent mutable bookkeeping; the admitted `0072_the_whole_tuple_means_the_whole_tuple.sql` lawful-move body permits the same-state case and does not reject that counter change. The marker, state, origin and outbox remain unchanged. The expected MISSING_BINDING refusals still occur. `_refuses` takes its baseline only after the successful UPDATE, so its complete equality faithfully preserves the already changed attempt count. Both final selected tuples and the current-data/current-observer comparison still pass. The witness would thus accept a result that contradicts its detail-only control claim. This is a source-derived surviving counterexample, not an executed mutant or a demonstrated defect in the frozen product. Using endpoint as the counterexample would unnecessarily depend on defeating a separate immutable-field guard; attempt_count supplies the bounded admitted example directly.

**Finite cure.** For method 5, compare complete before/after delivery rows keyed by actual tenant/delivery identity and allow exactly the requested detail value for exactly this row. Assert that actual detail equals the intended fictional string. Preserve equality of all remaining fields and all other rows; keep the existing equality of the other baseline/history relations. For method 7, perform the equivalent complete final delta comparison against `unadmitted`, allowing only its requested detail and explicitly preserving the old marker. All other relations/history remain equal. A small direct use of the existing SQL-row snapshots suffices; no generic mutation engine, fixture grant, product change, owner construction or native rerun is requested by this finding. Retain exact value fidelity when comparing the existing PostgreSQL JSON-text rows; there is no need to feed decoded values back into PostgreSQL.

Weakening H's detail-only wording would remove an overstatement but would not supply the strongest requested positive-control oracle. The recommended disposition is the small assertion cure. This P2 does not allege failed-statement mutations: `_refuses`, lines 103–137, already compares complete actual data and observer snapshots after each refusal.

## Finite eight-method review

The brief has six obligations; W has exactly eight explicit test methods and the same eight SELECTORS, on a direct unittest.TestCase. Assessment below is source-only. No row, native error, transaction or control has been observed at runtime.

| Method in W | Brief obligation | Independent assessment |
| --- | --- | --- |
| test_direct_claim_derives_origin_and_refuses_existing_wrong_scopes (276–301) | 1 | Source-valid once its separately declared compound fixture exists. It directly uses native claim UPDATE and actual current epoch, refuses each supplied non-NULL server-origin field even when equal to the expected lawful value, distinguishes existing own-approval mismatch, genuinely approved/ungranted own notice and foreign notice/act injection, then demonstrates lawful own claim. Existing payload and actual side_effect_type are retained. Own and foreign complete snapshots are compared. |
| test_bound_outbox_id_and_all_origin_immutable_before_children (303–323) | 2 | Source-valid finite repaired-ID regression. The snapshot explicitly requires no delivery/admission child before renaming outbox_id, so a child FK cannot masquerade as the intended origin guard. Every origin field, tenant, payload and existing label change requires the exact closed refusal. A real attempt_count update succeeds; complete outbox JSON rows allow exactly that counter delta and every other baseline relation stays equal. |
| test_delivery_origin_copy_forgery_and_legacy_authority_refusal (325–349) | 3 | Source-valid finite copy/legacy contrast. Executed actual bound outbox is the prerequisite, supplied server-origin INSERTs and later field/outbox rewrites require the trigger envelope, and genuine ordinary bound INSERT copies exact origin. A legal all-NULL initial sending row is inserted, admission requires MISSING_BINDING, and actual entry.delivery_origin requires exact ActivationRefusal identity/code/string. The legacy savepoint is rolled back before the independent bound insertion, avoiding a uniqueness collision masquerading as a trigger result. |
| test_marker_rejects_caller_values_and_only_real_transition_derives (351–372) | 4; preparation part of 5 | Source-valid marker negatives and real-edge control. Explicit marker INSERT/first-fill UPDATE are refused; queued same-state detail leaves NULL marker and cannot admit. Actual _move_cursor performs queued→sending with seal, then native admission. Changed and cleared marker values refuse. Full native marker/current-ID equality, type xid8, observation fields/time and separate observer durability are asserted. |
| test_initial_bound_sending_and_later_detail_cannot_prepare (374–389) | 4 | The initial-sending and old-sending/no-write/detail admission counterexamples are constructible using actual app INSERT/UPDATE. They require exact MISSING_BINDING and cannot owner-forge a forbidden state edge. Marker/origin checks are sound. Its successful detail-only complete delta is the P2 above. |
| test_one_preparation_duplicate_and_ordinary_acl_immutability (391–414) | 5 | Source-valid within actual privilege limits. Genuine transition/admission commits, a same-transaction duplicate requires 23505 and exact PK constraint, and caller observation-column input/UPDATE/DELETE/TRUNCATE require native42501. The code separately checks absence of UPDATE/DELETE/TRUNCATE privileges. A later INSERT fails MISSING_BINDING before uniqueness can count as transition eligibility. Complete refusal snapshots protect the actual preparation/history. |
| test_outer_rollback_then_real_edge_and_no_later_adoption (416–456) | 5 | Real outer rollback removes the transition/marker/admission/seal and restores the exact queued baseline. Later genuine edge/admission under the same IDs succeeds and is deliberately rolled back. A subsequent actual edge committed without admission supplies the lawful missing-admission uncertainty case. Later no-write admission, then a successful same-value marker/detail write followed by admission, both require MISSING_BINDING; a genuinely changed marker requires SCOPE_MISMATCH. Its complete final successful-bookkeeping delta is the P2 above. |
| test_real_savepoint_rollback_release_and_full_top_level_xid8 (458–481) | 6 | Source-valid real subtransaction control. Top-level full ID is observed before SAVEPOINT. Actual transition/admission inside each savepoint must equal that ID; rollback restores complete queued/NULL/no-admission/no-seal state. The second savepoint's duplicate carries exact native error/aborted-state handling; RELEASE followed by outer commit must become exactly visible to observer. |

### Source-derived errors, privileges and genuine prerequisites

The repaired supplemental SQL was read as actual source, not accepted from its checklist. Its outbox origin guard at 78 includes outbox_id and complete bound identity. First claim derives from the exact own-tenant canonical payload notice/approval and frozen reader; explicit non-NULL first-fill input fails before independent FK/CHECK errors can count as the expected result. The reader returns UNAUTHORIZED for an actually approved own notice without an authorize bundle, and foreign-notice scope is unavailable in the primary tenant. C1 binds canonical UUID payload plus own notice/approval, preserving and later freezing the existing label; no invented type discriminator is required.

The delivery origin trigger rejects supplied marker INSERT and any OLD/NEW marker VALUE CHANGE, retains complete origin/identity immutability, copies from its same-tenant executed bound outbox, and derives pg_current_xact_id only on the actual bound queued→sending edge. Initial bound sending, legacy null origin and same-state detail do not derive it. Admission requires actual sending, bound outbox, non-NULL marker equal to current full xid8 before fresh authority/origin/revision derivation. A duplicate in the same transaction therefore reaches its actual PK after those checks. A later transaction's INSERT instead fails the marker equality first. These expected outcomes agree with W's exact errors.

**Same-value marker target-list assignment is a valid control.** Method 7's UPDATE does not change the marker value. The contract and root clarification prohibit a value change, not the mere appearance of the column in the SET list. The product's IS DISTINCT FROM guard preserves that distinction. The old marker remains old, so a new tuple write cannot satisfy the admission's current full-ID equality. I do not flag this lawful control as caller-forged preparation.

Actual main 0116 gives app SELECT/INSERT/UPDATE on spine tables; the sender adds only SELECT and column-limited INSERT(tenant_id,delivery_id) to the admission relation and revokes other listed roles/PUBLIC rights. Thus W's genuine direct app outbox/delivery writes are viable under declared roles. Admission UPDATE/DELETE/TRUNCATE and supplied observation-column INSERT cannot exercise their trigger bodies under these ACLs. The witness and H correctly classify these as native42501, not P0001 body execution. Missing installed ACLs/defaults, wrong session roles or an early unrelated FK/CHECK/permission error must fail qualification. No grant widening, definer wrapper, owner SET ROLE positive or owner row fabrication substitutes for them.

A deleted-preparation/refill slot or repeated queued→sending edge with a prior committed marker cannot lawfully be manufactured under the admitted app permissions/state laws. DELETE is denied and incumbent sending→queued is absent. W instead uses real rollback to restore queued state and real committed missing-admission uncertainty. Those are honest constructible hard cases. The unreachable branch still needs source/installed attachment review; this packet does not claim native coverage of an impossible owner-made state.

### Transactions, diagnostics and observer handling

The composed primary fixture requires actual open psycopg3.3.4 binary connections: separately authenticated data/guard/observer spine_app and registrar spine_activation_registrar, distinct native backend PIDs, same database/server endpoint, UTC, READ COMMITTED, autocommit true, initial IDLE and trusted primary context. Session checks reject owner/super/BYPASSRLS/createdb/createrole/replication, schema ownership or ownership membership, and invalidator membership. These are actual SQL observations when run, not assertions supplied as decisions by the fixture.

Autocommit reads do not leave an implicit caller transaction. `_bound` commits its direct claim; public proceed_to_wire is invoked outside that transaction and respects its public IDLE contract. Test-owned explicit transactions and savepoints then govern the direct invariants. `_finish` requires restored full session stamps and durable data/observer agreement before and after caller rollback. Foreign observation uses a short guard transaction with trusted SET LOCAL context, then explicitly checks restoration to the primary stamps. No owner lookup or persistent foreign context replacement is present.

`_refuses` catches only actual driver.Error for its one statement. P0001 requires exact message_primary ACT1 refusal and exact closed detail; duplicate requires 23505 plus notice_delivery_admissions_pkey; ACL failures require42501. It retains error class, SQLSTATE, primary/detail/constraint/context in native_diagnostics; requires actual INERROR; attempts SELECT1 to require native25P02; then explicitly ROLLBACK TO/RELEASE and requires INTRANS. The complete data and independent observer snapshots remain equal. Unexpected exceptions and missing expected errors fail loudly. No retry, permission modification, fake reader decision, broad Exception-as-pass or swallowed database failure supplies an oracle.

`_transition` observes pg_current_xact_id and pg_typeof natively, performs actual _move_cursor CAS/seal, compares preparation_transaction_id with pg_current_xact_id using native xid8 operands and boolean equality, retains native_xid_observations, inserts actual admission, and checks exact delivery/outbox/current observation/provenance plus clock bounds. It uses neither xmin, small xid, attempts nor incidental last-write text. W asserts prepared observer visibility only after commit, and verifies absence before it. Outer and savepoint rollback compare the complete baseline. `_prepared_delta` also requires one new incumbent delivery.state_changed seal with exact actor/card/tenant, edge/wire/channel/detail and origin metadata, no changes to other baseline relations, and one added admission. Actual PostgreSQL full-ID/subtransaction behavior and native diagnostic/transaction restoration remain unearned until executed.

### Composition and loaded-code custody

NativeOriginFixture and ScopeFacts carry immutable resources/actual identities, not callbacks, decisions, factories or provisioning authority. Missing scope facts are loud apparatus errors. W imports stdlib only. Its class directly derives from unittest.TestCase; first-witness test methods are neither inherited nor discovered/invoked. The composed first object is instantiated with a method name solely to select a local fixture-map key, then W calls explicit _fixture/_rows/_one/_snapshot/_sessions helpers; `_fixture`'s internal _grant is an actual source-observation helper, not a test invocation. The original four methods and frozen module bytes remain unchanged.

Exact module name act1_sender_first_witness, absolute FIRST_PATH, 30098 bytes/SHA25695970d8e..., exact first test-name set, actual NativeSenderFixture class identity, and exact nine-origin tuple are checked. The inherited helper preflight checks actual source rows, signed audience/contact/token/freeze/cap/approval/grant, repaired send/entry and unchanged module pins, connection identities and baseline. It calls the actual cascade plan for source viability. Nothing in the new witness replaces that product result with a mocked expected decision.

On-disk hash/path/name and ModuleType/class identity are necessary source checks but cannot prove that a mutable loaded module still executes those bytes. H explicitly leaves loaded-code/transitive import and migration custody to the separately qualified owner. That owner must load the exact frozen first module under the exact alias without code replacement, retain actual loaded-source closure, and invoke only the named selector. No current controller is source-qualified by this report, and no hidden test execution is accepted on faith from a module name.

## Fixtures and result classification still owed

The actual frozen native fixture creates one genuine approved campus/notice/approval/token/contact/pending outbox and grants only its original cases1/4. It has no two-notice/foreign-scope constructor and no new eight-selector composition. Its exact historical/current pin was still unchanged when read:17158/0ed881fdacfe7e90a678bc219fe5bb60d306f1b817c0713f80477657ad8203c7. Therefore the contingency read of git show2303c69a2 fixture was unnecessary. No mutable controller/manifest was followed as a frozen input.

Method1 still needs an additional genuinely approved own notice with a different actual approval and no activation grant, plus a separately fictional foreign tenant with a genuinely approved notice/approval and registrar-created current ratify/authorize grant. Source construction must precede supplemental enforcement as admitted; foreign authority must use its own trusted registrar context, and primary revision must remain2. Then observe the same-tenant join and actual foreign read_notice_authority result using the authenticated app guard. Extra source changes must not stale the current primary/foreign commitments. Missing these facts is setup failure, not permission to guess IDs, fabricate a decision, bypass guards or skip a subcase.

Every selected method needs its own fresh, independently owned complete fictional database and properly materialized repaired/store/unchanged dependency closure, with all ordinary primary prerequisites from H and first-witness preflight. Existing initial-four R1, as attributed by root, stopped before test bodies on an unattributed open-freeze INSERT. It is not a positive or a proof that this future compound fixture exists. Its separate support cure remains independently owned. No R1 packet or mutable support was acquired to expand this review.

The future result classifier must retain exact phase and full trace. Failures in `_fixture`/`_scope_fixture` before the first claimed UPDATE are apparatus. Native setup/_bound/_queued failures stay loud and cannot count as semantic passes. Later IDLE/context/row/history/observer failures are behavioral assertions, even when reached through a helper also used during preflight. Do not globally classify a shared helper name as setup. Retain native_diagnostics/full-ID observations, actual module/migration/catalog/role closure, exact selected invocation, and actual owned lifecycle/retirement. There is no result classification or native outcome in this source review.

## Read custody, exact identities and static output

Public instructions used canonical START_HERE, AGENTS, Codex adapter, traveling Vision and Card, full relevant tiers/reflexivity/truth/testing duties and public handoff walls. No private vault/secrets/transcripts/held consumers were read. Large aggregate displays were not assumed complete: truncated contract middle, product handback and fixture spans were recovered by bounded source reads. The complete maker brief, new W/H, corrected contract, product door/HANDOFF/MANIFEST, first witness/HANDOFF/door and actual native fixture were read. Relevant actual repaired SQL, dispatch current-epoch/fence, send CAS/seal, entry origin/identity, complete locking/tenancy and frozen store reader/refusal/ACL source were inspected. Complete relevant canonical0006/0069/0070/0072/0116 DDL was read via literal main shows. Hashes are not represented as whole semantic rereads of every transitive product input.

Pasted pin tool output:

```text
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
CARD_ACTUAL_SHA256=e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

The actual Card block was extracted from the canonical shown bytes using the oracle's exact marker-boundary definition and hashed without executing the oracle. Vision is SHA256, not SHA512; the supplied512407... value matches its canonical SHA256.

Independently measured ordinary inputs/targets under P:

| Path | Bytes | SHA256 |
| --- | ---: | --- |
| briefs/CODEX-ACT1-SENDER-ORIGIN-WITNESS-MAKER-2026-10-04.md | 8585 | 5beaff96ac1809fc9c2221cf4f13cfcb0e81e1dafb9172efea1da41326a98d0c |
| investigations/CODEX-ACT1-SENDER-INTEGRATION-CONTRACT-2026-10-04.md | 69112 | 27c0e5dedb89ef6268289b62f21e3fe6755953cb126c5a77cbf600ac630077d4 |
| doors/CODEX-ACT1-SENDER-PRODUCT-INDEPENDENT-DOOR-2026-10-04.md | 31859 | 11340fd91c06829e721bd7a99395c122845fce100db65e701f6eceafd63a52be |
| source/act1-sender-2026-10-04/HANDOFF.md | 23419 | e3d7ed72ef49bc62bb3c90e9bc77711c88b3be8e97395c1882d9b3a50d3a7f18 |
| source/act1-sender-2026-10-04/MANIFEST.json | 11419 | 82a7c901b45c53f7ddd5aca356d94d167152e358c06e752e1dcda0d901f6e48d |
| witnesses/act1-sender-first-2026-10-04/test_notification_activation_sender.py | 30098 | 95970d8efe6d462f674be120417b0b0191d3b7dc024cbedb37de1e883e619188 |
| witnesses/act1-sender-first-2026-10-04/HANDOFF.md | 19104 | 6f6e878e6568ee76289bb10f5c6b8c6c30e3f4fdc5bcdfdb19c76b888738a659 |
| doors/CODEX-ACT1-SENDER-FIRST-WITNESS-INDEPENDENT-DOOR-2026-10-04.md | 14752 | f238d25e9afc947b0e25a002718b024c048158abdb5e589825117221adfb151c |
| source/act1-sender-native-2026-10-04/fixture.py | 17158 | 0ed881fdacfe7e90a678bc219fe5bb60d306f1b817c0713f80477657ad8203c7 |
| source/act1-store-2026-10-04/db/migrations/01NN_notification_activation_store.sql | 56023 | 02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb |
| source/act1-store-2026-10-04/packages/spine/activation/authority.py | 16942 | 150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2 |
| witnesses/act1-sender-origin-2026-10-04/test_notification_activation_origin.py | 30962 | 2cf3180717dd0899c681c7812b8a1a5b5d427a404a2615d72fa932239c583427 |
| witnesses/act1-sender-origin-2026-10-04/HANDOFF.md | 18593 | 61bbf122e8e1b8c3285c587234db8330f2d1ae19011a832b88f8720ebf1867ba |

All six repaired product source identities independently reproduce current MANIFEST outputs: SQL35972/266b9c4b094e933592c51b347a090be1657cc89cb75b4395e2449d4d08b76aba; dispatch60904/d5b973457b092dc25c86cb47eaa3c37c3e2c75687a5f08fb7becc5c348c82b6c; entry17380/896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1; locking2530/a052e41999cbfea84386594ec1454c3a1a022ff3ac38b216c3ff025d675340b6; send96444/d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f; tenancy8608/8396652410b2249fda0f5cee338ce0c33f595b8f34fa56c77e01a9ea2f454c8e. Historical c24f6cbc7 product identities are not this target.

Independent static tool output:

```text
Product six-source and HANDOFF manifest pins MATCH
AST parse PASS; compile-in-memory PASS; no code execution
Base: unittest.TestCase
Methods/selectors: exactly the eight methods in the table, same ordered SELECTORS
Imports: dataclasses, hashlib, json, pathlib, types, unittest, uuid (stdlib only)
```

Compilation here establishes Python source syntax only. No module import, collection, pycache, test execution, SQL/native parser or installed runtime behavior is implied.

## Stop, holds and next firing

Explicit stop: this door is handed to root for the bounded P2 cure and fresh independent review. No source self-fix or self-acceptance. Native support/compound setup, actual installed helper/trigger/FK/RLS/ACL/defaults and effective-role closure, full xid8 and savepoint/outer-rollback results, exact diagnostics/aborted states, loaded-source custody and owned retirement remain separate duties.

This finite packet targets the selected S3/origin/preparation repairs. It is not another full run_send positive or real transport proof. S2/S4–S8/S10–S12, full D1 A–I, mint-gap FK races, recovery/uncertainty, full gate/inspector/pool/held consumers/proof/export/real authority and platform completion remain owed. Ordinary ACL42501 cannot claim body execution; impossible repeated edges cannot be owner-forged to fill coverage.

Q39–Q46 and prior held44/five consumers/raw37/raw47/Reading52/RET/ACT0/private/vault/transcript/sealed/provider/person/paid/main/force/admin/auto holds persist. Q46 is the stopped fifteen-case store contrast: no alternate execution or retry. Cost/Q22 stays parked; audit is not reopened. This report creates no runtime authorization and no claim of completion. Output identity is returned after save, without a recursive self hash.

## Independent P2 cure re-review — 2026-10-04

**Verdict: SOURCE-QUALIFIED for the finite eight-method origin/preparation witness packet at the corrected freeze below.** The one grouped P2 finding in the original report is closed. This verdict supersedes SOURCE REPAIR REQUIRED for these corrected witness bytes and preserves the original finding and its counterexample as the complete unchanged 26,797-byte prefix. No further material source defect was demonstrated within this bounded cure. Root owns acceptance and any subsequent support/native dispatch.

This is the same independent door; I made neither the original witness nor its cure. T2 source-only, no cliff action executed. Sole write is this append with upfront require_escalated. No witness/product/support/canon/Git mutation, witness or product import/collection/execution, database/SQL/native parser/network/acquisition occurred. All eight methods remain native UNRUN. Source qualification is not a native pass or authorization to execute.

### Actual correction and closure of the surviving counterexample

I read the complete original-to-current diff using read-only git diff75436b528 limited to the two named witness files, the complete new helper and its integrated call sites, and the complete appended HANDOFF. Historical witness/HANDOFF were read by their exact literal git show75436b528 paths. The actual frozen pins independently match root's dispatch. There is no product/source substitution.

`_detail_only_delta`, current W lines252–280, compares the before/after snapshot relation sets and retains exact SQL text equality for every relation other than deliveries. Within deliveries, it keys actual decoded complete rows by their actual tenant_id/delivery_id, rejects duplicate identities, requires identical before/after row-key sets and requires the actual target key to exist. Every other delivery row retains exact SQL text. For the target, it copies the complete old decoded row, changes only expected['detail'], explicitly requires the requested detail in the actual new row, then compares the complete actual new row to expected. No omitted target column or extra/missing row is accepted by this comparison.

The original P2 attempt_count counterexample is excluded by that last assertion. If the old actual count is n, expected keeps n because detail is the only substituted key. A successful detail update that also increments the actual count supplies n+1 in the complete new row, so new[target][1] differs from expected and line280 fails. The admission's expected MISSING_BINDING and the unchanged selected marker/origin tuple cannot mask that difference. This conclusion follows from the actual assertion and its complete input rows; no helper, mutant or test was executed.

Method5 now calls this helper at line418 against the complete observer snapshot immediately before the later no-write/detail transaction and the complete observer snapshot after its commit. It allows exactly detail='fictional same-state detail' on its actual row. Method7 now captures the complete final observer snapshot at485 and calls the helper at486 against `unadmitted`, which was already observed durably at475. It allows exactly detail='fictional later bookkeeping'. That target's previous preparation marker, attempts, receipt, timestamps, identities and every other column remain equal, as do all other rows/relations/history. The existing selected marker/origin assertions and final data/observer/session checks remain additional checks.

The new helper has no SQL, mutation, callback, retry, exception swallowing, skip, grant widening or substituted product decision. Missing keys, malformed rows, duplicate identities and unexpected deltas fail loudly. Its post-commit observer snapshots preserve the earlier transaction boundaries and caller/observer handling. Method7's same-value marker SET remains the lawful control previously reviewed; the cure does not change that SQL or turn an old preparation into a current one.

### Numeric precision and unchanged execution scope

Actual `json.loads(raw, parse_float=Decimal)` converts fractional JSON numeric tokens directly from their source spelling into Decimal. It uses no binary float intermediate or Decimal arithmetic, so decimal context rounding is not introduced. The unchanged default integer decoder preserves arbitrary-precision integers. The complete target-row dictionary compares exact numeric values without JSON reserialization or database write-back. Other rows/relations still compare original SQL-rendered text directly. This is appropriate value equality for the typed complete delivery row; the cure does not claim a distinct numeric JSON spelling represents a different database fact. No numeric precision is dropped to make an unexpected delta pass.

Independent AST comparison against the historical original proves exactly two existing function ASTs changed: test_initial_bound_sending_and_later_detail_cannot_prepare and test_outer_rollback_then_real_edge_and_no_later_adoption. Exactly one helper was added: _detail_only_delta. All other function/helper ASTs are identical. The sole added import is stdlib decimal.Decimal. The eight ordered SELECTORS are identical. The original SQL and transaction-action string inventory is identical. The complete limited diff contains only that import/helper, the two oracle call-site edits and the append-only handback; no other test action, error, pin, fixture interface or result oracle was replaced.

Independent AST parse and compile-in-memory succeeded. Compiled objects were never executed; there was no runtime test of the helper or counterexample. These checks establish source syntax and exact limited change scope, alongside the direct source reasoning above.

### Exact custody

Independently pasted tool identities:

```text
ORIGINAL_WITNESS 30962 / 2cf3180717dd0899c681c7812b8a1a5b5d427a404a2615d72fa932239c583427
NEW_WITNESS 32620 / 91042eba8917edc9962b3c4235dada35e6163c12007eee14b16bf8b38e17c8dd
ORIGINAL_HANDOFF 18593 / 61bbf122e8e1b8c3285c587234db8330f2d1ae19011a832b88f8720ebf1867ba
NEW_HANDOFF 22850 / 14e0c758e84f9cb5d013a88cabb7e9fe0fd55c55a2cb6ae22d7e073a341b8ac0
HANDOFF_PREFIX_MATCH 18593 / 61bbf122e8e1b8c3285c587234db8330f2d1ae19011a832b88f8720ebf1867ba
HANDOFF_APPEND 4257 / bc5e73981204fe37eb9a83fbf0360f2faac732af5ef3798c50ab6bcfd37e7749
DOOR_ORIGINAL_PREFIX 26797 / 177a4318c51dca819f567a60810a5936bb2f8d6bba9abe03d5ac9a809a9563de
ALL_OTHER_FUNCTION_AST_IDENTICAL
EIGHT_SELECTORS_IDENTICAL
SQL_AND_TRANSACTION_ACTION_STRING_INVENTORY_IDENTICAL
SOLE_IMPORT_ADDITION_decimal.Decimal
AST_PARSE_PASS_COMPILE_IN_MEMORY_PASS_NO_CODE_EXECUTED
```

W/H are the same exact paths defined in the original report. The HANDOFF is the full original18,593-byte prefix plus4,257-byte cure append; no history was rewritten. The original door was exactly26,797 bytes and reproduced its required SHA256 before this append. Whole-door and this-append identities are returned after save, without a recursive self hash.

### Stop and retained duties

The finite P2 cure is closed at source. The complete original report's valid assessments, compound method1 fixture needs, loaded helper/code custody, native result classification, privilege/body distinction, full xid8/savepoint/outer-rollback obligations and scope limits remain. The initial-four R1 setup failure is not a positive; separate support cure and new eight-selector/compound-scope fixture remain independently owned. This source verdict claims none of their future results.

Explicit stop: hand this corrected source verdict to root; any next firing is root's separately qualified fixture/support work, under its own authority. All eight methods are UNRUN; no SQL, native test or attempt_count mutant was run. Q39–Q46 and every earlier hold persist. Q46 remains the stopped fifteen-case store contrast, with no alternate execution or retry. Cost/Q22 remains parked; audit is not reopened. Full S/D1, installed combined closure, held consumers, real authority/transport/person effects and platform completion are not earned by this append.
