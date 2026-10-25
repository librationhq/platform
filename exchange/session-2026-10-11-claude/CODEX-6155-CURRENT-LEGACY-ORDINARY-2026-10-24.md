# 6155 current legacy ordinary source review — private record

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6155/FINAL.md
Bytes: 14944
SHA256: 71424149e7afc0246a71734ca1605cd43af12104cb6a1406d95aa92773c7adf9
Root authenticated whole report,141 inputs,exact output census and original clock. Source remains unaccepted; all behavior UNRUN. Verbatim body follows,no substitutions.

---

# 6155 ordinary independent source review of 6151

T2 OFF-CLIFF PRIVATE STATIC, report-only. The subject is exactly the three frozen source leaves in6151/source-freeze-1. Source remains **UNACCEPTED; all behavior, including model controls and genuine probes, is UNRUN**. This review grants no execution, adoption, installer, cutover, custody, qualification or platform acceptance. No other reviewer or its judgment was read.

**Bounded judgment: two supported P2 control findings require correction before the promised complete control coverage can receive a clean source judgment.** No additional implementation defect was identified within the reviewed source and relevant dependency semantics. That is a bounded static result, not a claim of runtime correctness or exhaustive absence of defects.

## Findings

### F01 — P2: wrong-identity negative is intercepted by an earlier sent-fact guard

Claim: `test_original_seed_contract_remains_complete` promises the deeper6089 `actual creation UUID binding required` discriminator for its `wrong_identity` subcase, but its mutation violates6138's earlier sent-fact relationship requirement first.

Evidence: the frozen6151 test at `test_current_legacy_ack.py:478-480` declares that expected discriminator, then at492 sets only `seed['page'] = seed['clock']`. It leaves `seed['created_ids']['page']` and all original sent-fact payload page IDs unchanged. Its digest refresh at506 changes the summary hash only. In `legacy_ack_witness_data.py:303-307`, `_check_original` runs before `qualify_pre_capture_seed`; `_check_original` calls `_check_original_snapshot` at236-237. That guard compares the sent payload with `page_id=seed['page']` at216-227 and therefore raises `WitnessRefused('exact original page.sent relationships required')` before `_validate_seed` can reach the creation-UUID comparison at79-81. The test instead asserts the outer `malformed or inconsistent historical witness` plus inner `actual creation UUID binding required` at507-510. The frozen6138 validator has the same ordering (`historical_legacy_ack_fixture.py:119-130,139-140,222-224`).

Falsifiable consequence: source evaluation predicts this subcase fails its own message/cause assertions on the complete declared model. The explicit genuine historical parity function also invokes this method at1048, so that prospective probe inherits the mismatch. This is source inference; neither path was executed.

Bounded correction: mutate only `seed['created_ids']['page']` to a different valid UUID while leaving `seed['page']` and sent-fact relationships intact. That preserves earlier premises and targets the intended creation binding. Keep exact outer/inner assertions and include the corrected control in genuine parity. Do not weaken the production validator or accept a generic rejection.

### F02 — P2: promised ACK interval negative parity is absent

Claim: C03 promises the ACK interval discriminator, but the new finite historical controls and genuine parity function do not exercise either interval boundary.

Evidence:6155/BRIEF explicitly requires ACK actor/interval/only-pair-change coverage.6151/CAUSAL-CONTROLS-FIRST.json C03 explicitly lists `ACK actor/interval/only-pair mutation`, matching6145's C03. The implementation preserves the interval guard at `legacy_ack_witness_data.py:259-261`: original fresh observation <= actual ACK <= after-ACK observation. However, `HistoricalDataModels.test_wrong_actor_or_missing_ack_does_not_establish_transition` at205-215 changes the actor or sets `acked_at` to None only. The other historical methods at199-528 contain no nonnull ACK timestamp outside that interval. The finite parity call list at1033-1048 calls those same methods and adds no interval mutation. The current phase-clock control at712-732 concerns a different discriminator and does not fill this gap.

Falsifiable consequence: deleting or loosening the copied historical ACK interval check would not be challenged by a targeted new negative/parity case, despite the promised C03 coverage. The copied guard is present and structurally preserved; this finding does not claim an existing validator bypass.

Bounded correction: from a first-admitted complete positive, change only the ACK timestamp in both `after_ack` and `after_refusal` to (a) earlier than original.fresh.observed_at and (b) later than after_ack.observed_at. Preserve actors, facts, versions and final invariance; assert `actual ACK must follow original observation and precede its read` for both frozen and new validators. Include that finite control in the genuine historical parity interface. No execution is authorized here.

## Source and semantic checks

The exact frozen leaves reviewed whole are:

| Leaf | Bytes | SHA256 |
| --- | ---: | --- |
| legacy_ack_witness_data.py |34058|14463e162cd29c2d51c57c65f727753c45ce2d0a1b5b6f04c5db6f710d681a84|
| current_legacy_ack_fixture.py |12186|3a4f981791c2c687e89597399cf28d9f7f51a18e2f9f47868bee94288ca67912|
| test_current_legacy_ack.py |60698|933a6081cb351da7f1433cd736e714f2f819f79393caaf6d3a939e59f64af580|

Independent nonexecuting AST comparison found all eleven copied historical function structures equal after precisely the disclosed source/context/name substitutions:6089 `_time`, `_sha`, `_validate_seed`, `_check_rows`, `qualify_pre_capture_seed`;6138 `_require`, `_xmin_text`, `_check_original_snapshot`, `_check_original`, `_check_ack`, `validate_legacy_ack_witness` (renamed `_validate_historical`). STATIC-CHECKS.json records the comparisons and adaptations. This establishes structural guard preservation, not behavior or genuine parity. Original6138 test source remains at its admitted identity and has25 source method definitions.

The pure leaf imports only stdlib, with no file/environment/module-loader access. Its public raw-byte interface checks the independently supplied whole retained commitment and exact five-field context; the context is never obtained from the same decoded witness. It checks exact old pins/fixture identity, duplicate JSON keys, bounded raw bytes and nonfinite serialization. Copied exception subclass and cause layering remains distinct. The historical artifact retains exact Conflict semantics, authenticated_process_evidence=False and current_cutover=None. Data consistency stays unauthenticated.

Current comparison uses historical.after_refusal as its baseline. It requires the exact original eleven row/xmin rosters, values and versions; the only row-key additions are pages.paging_birth_xid and retention_clocks.paging_issued_xid/paging_issued_page_id, each NULL. It preserves both associated fact entries and versions, selected policy and ledger. JSON comparisons distinguish booleans and numbers. The positive singleton companion has exactly15 keys, legacy-v1, historical_prepared=False and all eleven metadata fields NULL, including last_preparation_visit_at. Its actual observed xmin must equal the classifier INSERT/committed-observation pair. Each other new slice is independently empty; absence of a flow or matching refusal text does not create membership.

The current driver contains the original eleven closed predicates in order, followed by six current relations. Associated staging uses the expanded original page-or-subject predicate with ORDER BY staging_id. All SQL identifiers/predicates are closed constants; values are parameters. Each observation owns one RR/RO transaction, local UTC/tenant, and sets read_commit_returned only after context exit. It checks ordinary effective spine_app, NOSUPERUSER/NOBYPASSRLS, row_security, FORCE RLS/nonownership and the original database. Connections are caller-owned, distinct, idle/autocommit; writer tenant is prebound and observer starts unbound. No operational receipt-policy query is present.

After full data/cutover/source/current pre-read checks, there is one syntactic current prepare_delivery call with exact original tenant/page/backup/clock and omitted at. It requires exact current Unconfigured type/text and chained DatabaseError23514/paging_ack_unconfigured. Normal return, another class/message/cause, uncertainty, source drift, nonidle exit or changed post-observation yields no successful witness. There is no helper-owned close/reset/manual rollback, retry, old-helper import, ACK, seed creation, installer or repair. Product owns transaction rollback. Current output explicitly remains authenticated_process_evidence=False/qualification=None.

Relevant current product source confirms this refusal ordering: `_prepare_owner` calls `_contract_rows` before its old ACK Conflict branch; `_contract_rows` maps the exact SQLSTATE/constraint to `page contract refused: paging_ack_unconfigured`. Configured SQL's paging_prepare_rows rejects a legacy-v1 companion before joined-only preparation. This is plain source correspondence, not installed SQL or actual DB behavior.

## Control census and disposition

Nonexecuting AST found48 prospective unittest method definitions and two explicit assertion functions. None was discovered, imported, compiled or run. The two assert_* functions are genuine-phase interfaces requiring external inputs; they are not discovered unittest positives. No skip decorator or hidden skip mechanism is present in the reviewed new leaf. Model names/counts do not substitute for original25, originalAtomic34, two separate case26 results or18 capture-only journeys.

| Promised controls | Reviewed source and bounded disposition |
| --- | --- |
|C01|973-994: explicit unmocked current probe; genuine inputs/qualification remain external and UNRUN.|
|C02|997-1031: positive frozen/new validator parity interface; genuine input/callable identity/custody external and UNRUN.|
|C03|180-528 and1033-1048: source/context, original roster/count/xmin/sent relationships, actor/ACK-only change, ACK/page/fact version and final invariance families retained; F01 wrong-identity discriminator and F02 interval coverage prevent a clean complete-control judgment.|
|C04/C05|565-572: missing/joined companion; both observations coherently changed, exact legacy-membership discriminator.|
|C06/C07|574-588: latest acknowledged baseline, actor/fact preservation; historical artifact unchanged.|
|C08|590-613: exact original kwargs/identities and internally coherent replacement current IDs; exact binding error.|
|C09/C10|615-639: each added key/null/extra closure and original value preservation, including boolean-versus-number.|
|C11/C12|641-661: original page/clock/sent/ACK versions and version roster/container/text requirements.|
|C13/C14|663-681: every companion NULL field/false flag, exact keys/singleton, committed xmin binding.|
|C15|683-689: every new empty slice independently challenged; capture entry with no head included by that independent-slice loop.|
|C16|691-700: exact associated fact vector, duplicates/missing facts/version mutations.|
|C17|702-710: intentionally final-only mutations, exact final-invariance discriminator.|
|C18|712-732: phase wall ordering, database/tenant, super/bypass/ownership/FORCE-RLS data guards.|
|C19|734-739: exact current refusal data fields; no historical/current exception union.|
|C20|554-563: fabricated consistent data remains unauthenticated/null qualification; copied result independence.|
|M01|811-829: invalid historical/source input before connection actions; exact errors and no recovery.|
|M02|831-872: same connection, outer transaction/autocommit, unrelated tenant and privileged/RLS role; mock orchestration only.|
|M03|882-922: exact class/message/cause, wrong constraint/state, Conflict/unknown/uncertain/normal-return cases; one target call, no postread on failure.|
|M04|924-931: source drift before target; zero prepare attempts.|
|M05|933-970: uncertain postread/COMMIT, nonidle product exit and read flag placement; no retry/recovery.|

Current data negatives validate their complete model in setUp before mutations and change before/after together except the explicitly final-only checks. Historical semantic negatives serialize fresh commitments and refresh the copied original digest where needed, rather than relying on stale outer hashes. M controls use explicitly fabricated mocks and cannot establish real role/DB/native execution. F01 is a concrete exception to the promised intended-discriminator discipline.

## Coverage, limits and original clock

All141 admitted input paths matched their exact registered byte lengths and SHA256 identities, including candidate/frozen duplicate equality. INPUT-CHECKS.json records every input path/expected/actual identity; INPUTS-FINAL.json rechecks them at sealing. Administrative BRIEF and ADMITTED-SOURCE digests match REGISTRATION exactly (ADMIN-CHECKS.json).

COVERAGE.json distinguishes16 whole semantic file reads,3 partial semantic reads and122 identity-only inputs. Whole reads include the three frozen subject leaves, frozen6138 helper/tests,6089 helper, public tenancy, relevant6151 brief/control/interface/freeze/report/parity/dependency records and6145 phase interface. Partial coverage records exact current delivery/configured-SQL spans and bounded6145 control read. The rest are identity checks only. These141 matches do not prove complete transitive, installed or runtime closure. No additional missing exact body was needed for these findings; no admission was inferred from a locator.

Current cutover/classifier/installer, actual native supervisor, exclusion fence over separate COMMITs, authenticated exclusive persistence, actual old-process termination/distinct current process proof, complete runtime/import/package/psycopg closure, base/R302/catalog/ACL/trigger qualification and bounded deadlines remain absent/unqualified external obligations. Nothing in this review certifies them. Original other33, historical25 runtime evidence,18 capture-only journeys and platform obligations remain open; original historical Conflict and current Unconfigured/case26 association remain separately owed.

Original registration:2026-10-23T23:00:19.142461+00:00. Mandatory stop:23:25:19.142461UTC. Hard stop:23:30:19.142461UTC. No clock reset. COMPLETION.json records the actual sealing/completion clock within those original limits.

Only own6155 private review outputs were written. No target import/eval/compile/discovery/test, SQL parser/application, database/native/process/provider/network operation, repository/session/status/verify script, protected/vault/host/account access, source adoption/edit, Git change, child work or fallback occurred. No service refusal or approval rejection occurred. REPORT.md and FINAL.md are byte-identical. OUTPUT-INDEX.json is the recursive exact own-directory regular-file census, including administrative inputs and its own byte length with its own hash explicitly omitted.

**EXPLICIT STOP:6155 ends after sealing this bounded report. No execution, source adoption, retry, next firing or acceptance is armed. Root owns adjudication and any later commission.**
