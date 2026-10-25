Saved by accountable Codex hand at 2026-10-23T21:51:26.255160+00:00. Private independent review6124; original body follows verbatim. Original SHA256 caf9ad68412cb3e9470251b3d52bc062bd9335ba41ed7f98d9887dfddb5a4d73. This carry is neither runtime evidence nor publication.

---

# 6124 — Independent bypass source review of frozen 6120

T2 OFF-CLIFF. Delegated reviewer, independent of the maker. Source-only review complete. **REVISION REQUIRED for the supplied-data validator: two P2 consistency gaps remain.** No weakened original historical exception assertion or unsafe recovery path was found in the checked orchestration. These are static source judgments, not a demonstrated database exploit, test success, installation acceptance, or native qualification. All14 authored cases remain UNRUN.

The reviewed candidate is exactly historical_legacy_ack_fixture.py,11342bytes,SHA25637775d5427b7742f94a7e35ed825c7380424ef805c613666ce00f759459dcb5e, and test_historical_legacy_ack.py,11607bytes,SHA256921c3bf4938b08dce2929feb17325b085e1e73c0cc32d15cf7b062c05cbf0d0f, under6120/candidate/packages/spine/tests. Both bodies were read whole. References below name admitted files relative to codex-reviews-2026-10-16; INPUTS.json records full absolute paths, exact identity and honest read spans for all35 inputs.

## Required corrections

**P2 F1 — Bind the original seed source record to the exact source context being validated.** Candidate historical_legacy_ack_fixture.py:153 checks the outer evidence sources against _sources(), then:158 requalifies the original through6089. However,6089 prepared_ack_qualification_fixture.py:272-274 checks only original.seed.sources.core_sha256 and tenancy_sha256. Its qualify_pre_capture_seed:360-384 never binds helper_sha256 or lifetime to _historical_source(). Candidate validation does not supply that missing comparison, although its real observation path correctly does so at:71.

Static counterexample: start with an internally consistent witness and change only original.seed.sources.helper_sha256 to a different64-character value, or change original.seed.sources.lifetime to a different stage label. The row digest is unaffected; requalification simply copies that changed seed into the regenerated original. Every invoked source/row comparison still has the same operands and can succeed. The outer sources continue to name the expected helper while the original seed names another source/stage. No target function was invoked to establish this counterexample; it follows from the exact field accesses and comparisons above.

Required correction: enforce consistency of the original historical source record with the pinned helper/source/stage context, and add targeted negative cases for that nested source mismatch. Keep the local lifetime label separate from authenticated native identity; checking it cannot create process authentication. Do not weaken outer source checks or edit the frozen6089 dependency to hide this gap.

**P2 F2 — Validate the complete original baseline before using baseline equality as completeness.** Candidate:158-163 relies on6089 requalification and checks that original page_staging equals the same selected original row/xmin. That equality checks absence of extra associated facts, but6089 _check_rows:305-307 validates the original page.sent fact only by staging identity, literal, page_id and subject_id. It does not validate that fact's tenant/card, subject_kind, contact, channel, original deadline or system actor against the known seed. The original baseline can therefore be internally consistent while carrying a missing or wrong original actor/contact. Candidate:142-145 correctly checks those relationships for the new human ACK fact; it does not validate the original sent fact to the corresponding known producer contract.

There is a related completeness hole in the original row-version baseline.6089:368-371 compares writer/fresh row_xmins but does not check its complete relation roster or its lengths against rows. Candidate:127-133 compares after-ACK keys only to that supplied baseline. Both baselines and both later snapshots may omit, for example, retention_clocks xmins while retaining its rows, and the declared complete-xmin checks will still succeed. The original event_staging xmin and the changed page xmin remain present, so their indexed checks do not close this omission.

Static counterexamples: consistently remove the original sent fact's actor from its writer/fresh/retained copies and regenerate the original rows digest; or consistently omit retention_clocks from all four row_xmins dictionaries. The accessed predicates do not reject these changes. This is narrower than arbitrary JSON fabrication: the validator currently does not check these stated data relationships even when it checks other supplied mutations. It does not demonstrate that the real producer, exact installed schema and qualified fence can be made to emit such records.

Required correction: validate the known original sent-fact relationships and the closed snapshot/xmin roster with row-to-xmin cardinality before treating matching snapshots as complete. Add causal controls for malformed original facts and missing baseline version evidence. Preserve exact full-row comparisons, pristine associated-fact equality and the original clocks; do not repair or synthesize absent evidence.

## What the source does establish

The historical discriminator is preserved. The original Atomic method at6080/test_prepared_page_ack.py:486-492 calls the real legacy ACK, then requires delivery.Conflict and unchanged snapshot. Candidate:184-185 calls actual public132 paging.acknowledge_page exactly once; the admitted paging.py:297-337 updates the unacked root and inserts page.acknowledged within its own transaction. Candidate:191-196 calls old6019 prepare_delivery exactly once and accepts only the exact delivery.Conflict class with the exact coordinated-integration-join message. The old body:342-361 locks/reads the root and flow, rejects an acknowledged root before policy/clock/preparation writes, and supplies that message. Unconfigured and other errors propagate; another Conflict is refused. No generic exception tuple, old-code-under-current fallback, retry loop or exception relabeling replaces the original obligation.

Positive creation is explicit. Candidate:90-104 obtains two ordinary identities before writing, uses6089 make_unprepared_pre_capture_seed, observes the actual newly created identities through a distinct backend, and requalifies the original.6089:135-179 records new fictional tenant/card/task/page/fact/clock identities and original finite deadline/expiry;:222-255 records successful producer/snapshot context exits and chooses unprepared without calling preparation. This is a controlled escalation-task seed, not the four current subject producers and not an absent-flow inference.

The actual observation path is materially stronger than arbitrary submitted JSON. Candidate:67-87 requires idle autocommit, original source equality and no starting observer tenant, then uses one REPEATABLE READ READ ONLY transaction with local UTC/tenant settings for snapshot and all associated page/subject facts. read_commit_returned is added only after successful context exit. _snapshot's row and xmin queries are inside that transaction. The same observer backend is reused across separate read transactions; it differs from the writer, not a newly authenticated OS process on each read.

6089 _authority:92-121 checks effective spine_app, no superuser/RLS bypass, row_security on, expected tenant, the closed relation list with FORCE RLS and no inherited effective ownership, schema nonownership, and observed database/backend identities. _preflight:124-132 checks the pre-capture relation absence and numeric ledger shape. These are effective-role and observed-state checks. They do not prove that session_user has no elevation power, that every installed grant/trigger matches source, or that a migration ledger proves installation. Such qualification remains external; this review supplies no owner fallback.

For the observed ACK, candidate:107-145 requires the same snapshot keys/context, one root, an exact named ACK pair within before/after observation times, no other page-column change, no unrelated selected row/version change, one new ACK fact with distinct canonical identity and exact tenant/card/page/subject/human payload, and no extra/non-ACK fact change. The clock row is in the preserved selected rows. For refusal, candidate:165-172 requires the exact historical refusal, forward observation time, and complete post-ACK versus post-refusal equality apart from observed_at. Thus an isolated later row/fact/xmin/policy/clock mutation is rejected by these explicit comparisons when the original baseline is complete. F1/F2 concern baseline validation, not removal of those guards.

The failure ordering is honest. A lost seed/ACK/read context response propagates before successful witness return. An unexpected prepare return raises WitnessRefused. A failed post-refusal observation prevents validation and return. _idle refuses an outer transaction and the helper supplies no connection close, explicit caller rollback, cleanup delete, automatic reset, evidence recovery or replay. Normal database context rollback on refusal is not a helper recovery claim.

## All14 authored cases checked

Each case below was semantically read. Counts are nonexecuting AST inventory, not discovery or results.

| Case, test_historical_legacy_ack.py | Static causal purpose | Limit |
| --- | --- | --- |
| :28 actual ACK/exact Conflict | Real producer path, unacked-to-acked root, absent flow/attempt, unchanged refusal rows/versions/facts | SQL-backed, UNRUN |
| :51 same connection | Refuses writer/observer object identity before seed creation | SQL-backed, UNRUN |
| :57 outer transaction | Rejects nonidle writer and retains the outer transaction | SQL-backed, UNRUN |
| :64 wrong actor/missing ACK | Mutates post-ACK root actor or timestamp and expects refusal | SQL-backed baseline, UNRUN |
| :72 unrelated page/clock | Mutates contact, policy or expiry after ACK | SQL-backed baseline, UNRUN |
| :83 wrong/extra human fact | Mutates the ACK actor or duplicates the ACK fact | Does not test original page.sent completeness; UNRUN |
| :96 refusal mutation | Mutates post-refusal page or page xmin | Does not test incomplete original xmin roster; UNRUN |
| :107 refusal/source/COMMIT | Mutates refusal type/message, outer paging pin, read return or ACK return | Does not test nested original helper source; UNRUN |
| :131 source refusal ordering | Refusal from _sources precedes connection execute | Mock orchestration only, UNRUN |
| :139 different Conflict | Wrong Conflict refuses after one preparation call and no final observation | Mock orchestration only, UNRUN |
| :154 Unconfigured | Propagates without historical relabeling | Mock orchestration only, UNRUN |
| :168 uncertain final read | Lost final read prevents validator/witness return | Mock orchestration only, UNRUN |
| :185 lost ACK response | No prepare or observer follow-on after uncertain ACK | Mock orchestration only, UNRUN |
| :198 malformed record | Rejects None, empty shapes and invented format | No complete but inconsistent baseline control; UNRUN |

The8 SQL-backed definitions create actual baselines only when separately authorized; mutation assertions then exercise the data validator. The6 mocked definitions patch out state/DB checks and support only failure propagation/order. None is actual PostgreSQL, privilege, source-installation, writer-exclusion or native-process evidence. The unchanged original34 names were statically inventoried;14 is not an additive completed coverage count.

## Explicit bypass and proof boundaries

Coherently fabricated JSON can satisfy a relationship validator, even after F1/F2 are corrected. The fixture docstring:17-18, validator docstring:149, outer authenticated_process_evidence=False/current_cutover=None, and INTEGRATION-INTERFACE.md:9-15 explicitly preserve that boundary. F1/F2 are required consistency corrections; they are not a request to represent JSON validation as authentication.

Absent native/fence custody is not an input field checked by this fixture. It can return observation data without demonstrating that custody. Such data cannot lawfully be accepted as the historical qualification. Exact installer/import/runtime qualification, ordinary role/grants, source-to-executing-code identity, full writer exclusion over separate COMMITs, deadlines, full failure capture, no-overwrite persistence and authentication remain external prerequisites. A source read/hash is not loaded-code identity; even the self fixture digest at:56 only labels current file bytes and needs the independent SOURCE-FREEZE anchor. Package initializers are explicitly named dependencies rather than entries in _PINS; the whole tests initializer was read and its socket guard is not a native network/process fence. Third-party psycopg/runtime closure is expressly outstanding. No further source body was needed to distinguish these stated prerequisites from implemented checks.

The five pinned dependency bodies were read whole in this review and their exact hashes matched. Two empty initializers and the nonempty tests initializer were also read at whole-body scope. No unlisted transitive source was silently accepted. The SQL semantic audit was bounded to the spans/searches in INPUTS.json, so full StageA installation and privileges are not signed. Full-module hashes bind more bytes than the actual called branch, but neither hash binding nor this branch review accepts every unrelated historical API behavior.

Current Unconfigured remains a separate owed result in a distinct current process, on the exact positively classified retained root and latest acknowledged state. The current inert-data/row interface, phase runner, installer/fence and process termination are absent here and require separate review. Importing this old fixture under current guards would violate the declared stage contract. The other33 Atomic cases, current fixture repair, three other historical prepared seeds, raw participant custody and18 capture-only journeys are unaffected and unfinished.

## Actual static verification, records and stop

IDENTITY-CHECKS.json records all32 admitted file byte lengths/digests, all matching. INPUTS.json adds the3 complete administrative packet files with registration pin comparisons and exact semantic coverage. STATIC-CHECKS.json records two nonexecuting candidate AST parses,5 matching module-pin constants,8 SQL-backed plus6 model direct test definitions,34 original direct method names, and zero tests run. No target import/eval/compile/discovery, SQL parse/execution, DB/native/provider/network operation, source change, Git mutation, installation, source adoption or child work occurred. Other concurrent review and stopped6115/6117/6118 bodies were not read. All writes are private6124 records; canon and candidate sources are untouched.

Original clock retained: registered2026-10-23T21:44:11.209597+00:00; mandatory stop2026-10-23T22:09:11.209597+00:00; hard stop2026-10-23T22:14:11.209597+00:00. COMPLETION.json records the actual completion clock. REPORT.md and FINAL.md are byte-identical. OUTPUT-INDEX.json is the complete recursive census, including its own explicitly unhashed record to avoid self-reference.

**Explicit stop:6124 ends after sealing its private report/records and handback. No correction implementation, target execution, retry, source adoption or next firing is armed. Root is maker and cannot convert this independent source judgment into runtime acceptance or sign its own candidate.**
