Saved by accountable Codex hand at 2026-10-23T21:51:26.255160+00:00. Private independent review6123; original body follows verbatim. Original SHA256 978b98e1d7f3f9af02a6952fe555d68d6d3457fcd6d5ffc2ef21a2d52f214e41. This carry is neither runtime evidence nor publication.

---

# 6123 — Independent ordinary source review of 6120

T2 OFF-CLIFF. Independent reviewer, not maker. Source review completed; changes requested for one P2 test-causality defect. No demonstrated functional failure was found in the narrow historical fixture orchestration. This is not source adoption, a runtime result, an installation judgment, current-stage qualification or acceptance of the whole campaign.

Original registration remains in force: registered 2026-10-23T21:44:11.207715+00:00; mandatory stop 2026-10-23T22:09:11.207715+00:00; hard stop 2026-10-23T22:14:11.207715+00:00. No clock was reset. Review completion/seal time: 2026-10-23T21:47:22.873609+00:00.

## Required correction: 6123-01, P2 — ACK-transition negative controls can pass for the wrong reason

Location: `6120/candidate/packages/spine/tests/test_historical_legacy_ack.py:64-94`, in conjunction with `historical_legacy_ack_fixture.py:164,170-172`.

Three controls mutate only `changed['after_ack']`: wrong actor or missing ACK (64-70), unrelated page/clock change (72-80), and wrong human fact or extra fact (83-94). `after_refusal` remains copied from the genuine witness. Consequently, the validator's final full after-ACK/after-refusal equality check independently rejects every one of those modified records. These tests assert only the exception type, so they cannot establish that the intended ACK-transition discriminator caused the refusal.

A specific falsifiable example is the actor subcase: remove only `_require(root['acked_by'] == seed['primary'], ...)` at helper line120 while retaining the rest of the validator. The changed root actor then survives all the remaining ACK-row checks: the non-ACK root comparison deliberately excludes acked_by, its timestamp remains valid, and the ACK fact still names the original primary. The test nevertheless obtains WitnessRefused at the unchanged final snapshot equality because only after_ack carries the wrong actor. Thus the negative test would stay green despite losing the actor-binding guard it is meant to protect. Analogous independent rejection masks removal of the unrelated-row comparison or exact ACK-fact payload/count guard.

Required source correction: make these transition controls isolate their intended failure. For example, propagate each deliberate mutation consistently into both after_ack and after_refusal so the refusal nonmutation invariant still holds, then require rejection of the invalid transition; or directly assert the precise intended discriminator without relying on the later cross-snapshot mismatch. Preserve all current mutations and exact refusal types. Do not weaken or remove any existing guard, replace actual PostgreSQL qualification with mocks, or report these controls as a runtime result. This review did not execute a mutant or any target test; the counterexample is established by the displayed source control flow.

This is a P2 weakness in regression protection, not evidence that the current actor guard is absent. The current implementation contains the guard and rejects this actor mutation at the intended location. The three cases need correction before an unqualified ordinary source sign-off on the authored controls.

## Narrow fixture judgment and checked dependency claims

Both candidate leaves were read whole. The fixture has an explicit historical-only contract and no process bootstrap. Its five module pins match the exact admitted paging, old delivery, reasons, tenancy and 6089 seed bytes. File identity is source data, not proof of loaded native identity or installation.

The actual entry path at helper179-205 calls `_sources`, `_original`, the real public132 `paging.acknowledge_page` once, an independent committed after-ACK observation, the real old6019 `delivery.prepare_delivery` once, a final observation and validation. There is no loop or recovery branch around those acts. The actual public ACK at admitted paging297-337 uses one transaction for the named ACK pair and human staging fact. Old delivery342-361 checks absence of an existing flow and then raises exactly `Conflict('legacy ACK requires the coordinated integration join')` before policy, clock or workflow insertion. The helper catches that exact class/message; a different Conflict refuses, Unconfigured propagates, and unexpected success refuses without manufacturing historical evidence.

The original is positively produced by exact6089 `make_unprepared_pre_capture_seed`, not inferred from missing flow. Its `_make`, `_create_rows`, `_validate_seed`, `_check_rows` and `qualify_pre_capture_seed` path was read whole. It establishes tenant context before writes, records fictional identities and original finite clock/deadline/policy, observes the writer's successful commits, and requires matching independent rows/xmins and a distinct backend. The helper never prepares this unprepared seed. Original null ACK pair, absent workflow/attempt and applicable finite clock are checked before the actual legacy ACK. No clock is renewed.

The caller owns both connections. `_original` checks separate connection objects, idle/autocommit state, effective ordinary spine_app authority and matching database/different backend observations before row creation. Exact6089 checks NOSUPERUSER/NOBYPASSRLS, row_security on, FORCE RLS and nonownership for the selected relations and schema. These are effective-role observations; authentication, actual grants and host authority still require external qualification. Neither source hashes nor recorded role/database JSON are sufficient native proof.

`_observe`67-87 uses a fresh REPEATABLE READ, READ ONLY transaction on the distinct observer backend, local UTC/tenant context, selected relation rows/xmins and an expanded page-or-subject staging query. The successful read-commit flag is set only after transaction context exit. The same observer backend is reused across separate read transactions; it is not claimed to be a new process or new backend for every read. Source changes or incompatible observer context refuse.

`_check_ack`107-145 requires the original root except its named ACK pair, a timestamp bounded by before/after observations, a committed root row-version change, unchanged unrelated selected rows/xmins, exactly one new ACK fact with the exact original tenant/card/page/subject/human actor payload, and preservation of original staging facts. `validate_legacy_ack_witness` requalifies the positive original, preserves honest unauthenticated/current-cutover labels, requires the exact old Conflict, monotone refusal observation time and equality of all final observed state except observation time. Any failed or uncertain call/transaction/read exits without returning a witness; no caller rollback, close or retry is added by this helper.

The static schema reads support only the stated contextual claims: public0120 defines the page ACK pair/literals and RLS shape; the inspected0131 text keeps staged rows; the matched R302 trigger declarations are on delivery/attempt/manual tables. This is not whole-schema, SQL dependency, privilege or installation acceptance. SQL was read only as text, never parsed or executed.

## All 14 authored cases assessed, all UNRUN

| Case and test-source lines | Source assessment |
| --- | --- |
| actual ACK, exact Conflict, unchanged rows, 28-49 | Positive actual-api path plus validator checks; separate observer/commit evidence required at runtime. No runtime result. |
| same connection, 51-55 | Identity refusal precedes row creation; subsequent tenant-none assertion guards unwanted creation. |
| outer transaction, 57-62 | Idle guard refuses before mutation; test retains outer transaction status instead of requesting helper rollback. |
| wrong actor/missing ACK, 64-70 | Current implementation rejects, but intended discriminator is masked by final mismatch; required correction6123-01. |
| unrelated page/clock, 72-80 | Preserves all three mutation premises; same causal defect6123-01. |
| wrong human fact/extra fact, 83-94 | Exact actor/count checks exist; same causal defect6123-01. |
| refusal row/xmin mutation, 96-105 | Deliberately changes final observation only; final nonmutation check is the intended target, so it is appropriate here. |
| wrong refusal/source/commit response, 107-121 | Separate exact refusal, source identity, final commit flag and ACK-return controls reach their relevant validator conditions; no generic exception broadening. |
| source refusal before connection actions, 131-137 | Mock proves orchestration refusal propagation only; does not prove source installation or real connection behavior. |
| different Conflict, 139-152 | Exact historical refusal discriminator and no post-refusal observation are asserted; prepare count one. Model only. |
| Unconfigured propagation, 154-166 | No relabeling as historical Conflict; prepare count one and no successful later witness. Model only. |
| uncertain final read, 168-183 | Final read exception propagates; validation not called, prepare once, two observe attempts. Model only. |
| lost ACK response, 185-196 | Exception prevents preparation and observations; no helper close/rollback. Model only. |
| malformed record, 198-201 | Shape short circuit rejects all four supplied malformed values without a connection. No full malicious-data authentication claim. |

The six orchestration models do not substitute for the eight PostgreSQL-backed definitions. The PostgreSQL-backed evidence-mutation controls obtain actual positive evidence prospectively, then mutate copied records, not database state. This source review ran none of them.

## Inputs, verification and exact boundaries

`INPUTS.json` records all 32 admitted objects with actual bytes/SHA256, expected identity, match result and precise semantic read coverage. All 32 exact identities matched. Own BRIEF and ADMISSION pins matched REGISTRATION. Both empty package initializers were zero-byte checked. Bounded or unread portions are disclosed separately from whole-byte identity. No locator was treated as admission to another body. No extra admission was required for this narrow judgment.

`STATIC-CHECKS.json` records actual nonexecuting AST parsing of the two new leaves, eight direct PostgreSQL case definitions, six direct model definitions, five module-pin matches and the original Atomic file's34 test definitions. Original Atomic semantic coverage was limited to455-530 including case26 at486-492; the other33 bodies were not independently re-reviewed. The full original-byte identity matched its admission; neither its method count nor this review qualifies the34 obligations. The6113 plan was read whole and only the legacy row of its detailed JSON map was semantically selected. Reports/manifests are supporting claims, not self-authenticating acceptance.

All remaining execution prerequisites are preserved: exact historical source/import/runtime/schema/role installation; a writer fence across commits; native participant and source-to-process custody; bounded connection/statement/lock time; complete failure evidence; output persistence/authentication; old-process termination; trusted current classification of the latest real acknowledged state; a distinct current-process Unconfigured/no-promotion counterpart; and the phase runner. No absence, hash or JSON is promoted to provenance, exclusion, installation or durability. The other historical seeds, current-fixture repair, raw-worker custody and18 capture-only journeys remain outside this review and open.

No target module was imported, evaluated, compiled, discovered or tested. No SQL parsing/execution, database/native participant/network/provider work, source correction, canon or vault write, child agent, public action, account/host change or spending occurred. No protected or stopped6115/6117/6118 body or other concurrent review was inspected. Root6120 remains the maker and cannot supply this independent judgment. Report/records were written only under6123.

## Disposition and explicit stop

Ordinary source judgment: **CHANGES REQUESTED, one P2 causal-test correction; no demonstrated narrow orchestration defect.** No P0/P1 finding is claimed. REPORT.md and FINAL.md are byte-identical. COMPLETION.json records the completion clock and preserved deadlines. OUTPUT-INDEX.json is the complete recursive file census; its self record is explicitly unhashed. A local hash/index confirms artifact identity only.

**STOP: unit6123 ends after sealing these report/records and verifying the census. No target execution, correction implementation, retry, unattended continuation or source adoption is armed.**
