# Private verbatim review saved 2026-10-23T22:10:56.257925+00:00

Source: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6135/FINAL.md
SHA256: a8fd7a03714a17dd653783bbd7c4bf30b9d26e25037b66bc0aa74c7b63e4c786
Body follows unchanged. All behavior UNRUN; correction required.

# 6135 — Independent bypass source review of frozen6128

T2 OFF-CLIFF PRIVATE STATIC. Independent delegated reviewer, maker-distinct. **REVISION REQUIRED: one P2 post-ACK version-evidence consistency gap.** The prior6123/6124 corrections are present at source level, but they do not close the new finding below. No demonstrated PostgreSQL exploit, test success, installation acceptance, process qualification or source adoption is claimed. Every one of the20 authored definitions remains UNRUN.

The exact frozen fixture is14061bytes, SHA256a50b0cb183dd3543012dbcf41b0e6e6e8464cf905e267f254aa2af70af812055; the exact frozen test leaf is18651bytes, SHA256d47f6c8171c38a09b1123ea2af3ae43df3b50dd48c4c2346a693d4ae00cfc096. Both were read whole under6128/frozen/source-freeze-1/packages/spine/tests. Their candidate counterparts have identical admitted bytes. Locations below are relative to codex-reviews-2026-10-16; INPUTS.json supplies absolute paths and precise read coverage.

## P2 finding6135-F1 — Missing or malformed later version evidence can satisfy the ACK validator

Location:6128/frozen/source-freeze-1/packages/spine/tests/historical_legacy_ack_fixture.py:177-195, reached by validate_legacy_ack_witness:212, with final equality at:218-220.

The source deliberately enforces nonempty ASCII decimal xmin strings for every original selected row at:103-110. Its real observation path obtains each selected row and xmin together through6089 _snapshot:198-202, and obtains associated staging rows as dictionaries containing row and xmin at fixture:86-90. Those observations define the evidence shape. However, _check_ack validates the changed page version only by len(xmins['pages']) ==1 and difference from the old singleton at:182-183. It never validates the new value's type/content. For the new ACK staging record, it extracts ack[0]['row'] at:189 and checks identity/payload, but never reads or requires that record's xmin at all.

Two specific static counterexamples start from any otherwise valid witness. In the first, set after_ack.row_xmins.pages and after_refusal.row_xmins.pages to [None]. The original writer/fresh records and original digest are unchanged. Both later page-version lists remain singletons and differ from the original decimal-string singleton. All unrelated-version comparisons still have their original operands. The final refusal equality still holds because both later copies carry the same missing version value. No reached check inspects that new None.

In the second, remove the xmin key only from the page.acknowledged entry of both later page_staging lists. Preserve each entry's valid row and every original page.sent entry. ACK count, UUID, tenant/card and exact human payload still pass. The non-ACK projection remains identical to original.page_staging. Final equality again holds. No reached code accesses the removed key.

These are source-control-flow counterexamples, not executed mutations. They are narrower than claiming arbitrary fabricated JSON can authenticate itself: the validator accepts missing evidence that its own observation query always promises to supply, and that it explicitly validates for the original rows. The practical consequence is that validate_legacy_ack_witness can return normally while its claimed changed page version or new ACK-fact version is absent/malformed. A downstream caller cannot treat successful data validation as establishing complete version observations. The actual database producer has not been shown to emit these records.

Required correction: require the observed post-ACK page version and new ACK-fact version in their declared containers, with the same actual xmin text discipline as original observations; preserve all row/fact comparisons and the different-page-version requirement. Add causal negative controls that make each omission/malformed value coherent in both later snapshots, then assert its intended discriminator so final refusal equality cannot mask its absence. Refuse missing evidence; do not fill it, relax guards, invent SQL/native provenance, or count a mock as PostgreSQL evidence. Whether additional transaction-identity relations are required should be established against the real authorized producer rather than invented here.

Severity is P2: incomplete supplied-data consistency and regression protection. No P0/P1 finding or observed runtime compromise is claimed.

## Independent assessment of the three prior cures

6123-01 is corrected in the authored transition controls. Test lines69-110 apply every old actor/timestamp, page/clock and human-fact/count mutation to both after_ack and after_refusal. Each uses _assert_refused:64-67 with the exact intended refusal text. Thus the later full equality cannot alone make these cases pass. The explicit missing-timestamp requirement at fixture:170 precedes parsing. Removing just a target actor/unrelated-row/ACK-payload/count guard would no longer be hidden by the old independent final mismatch; no guard-removal experiment was run.

6124 F1 is corrected at fixture:128-132. _check_original compares the entire nested seed.sources dictionary to the actual pinned helper's _historical_source(), binding helper/core/tenancy hashes, historical stage label and local module-lifetime label, including missing/extra keys. It runs both in the real _original path before requalification/ACK and in supplied-record validation before requalification. Test:121-135 targets all five mismatches plus missing helper/extra key with the exact nested-context refusal. Equality of local labels remains consistency data, not native/process authentication.

6124 F2's original-baseline holes are corrected at fixture:97-139. Writer and fresh snapshots independently require exactly11 row/xmin relations, exact6089-created cardinalities, row/version lists, row dictionaries and nonempty ASCII decimal xmin text. The original page.sent identity, literal, tenant/card and complete page/subject/contact/channel/deadline/system_job payload are bound to the actual seed contract. The original expanded associated-fact list must be exactly that sent row/version. No missing evidence is synthesized. _original:149-153 performs those checks after actual production/observation and before qualify_pre_capture_seed; make:230-233 cannot ACK before _original returns. The supplied-record path checks them again at:209 before requalification:210. F1 above concerns later changed/new versions, not failure of these original-baseline corrections.

The new baseline controls:137-206 keep the affected original and retained row/fact copies coherent across all four snapshots. Where rows change, the existing original digest is refreshed for the deliberately negative record. Exact messages distinguish the new baseline checks from stale digest or later-refusal mismatch. The new orchestration case:251-262 models propagation of _original refusal before ACK/prepare/observe; its mocked _original does not independently test the actual baseline implementation.

## Real helper path and the two-phase obligation

The make function is AST-identical to6120. It calls the exact public132 ACK once at fixture:232-233, observes/checks the result, then calls old6019 preparation once:239-241. The admitted public132 paging.py:297-337 validates a visible named actor, updates the unacked root and inserts the human page.acknowledged fact in one transaction. The old delivery.py:342-361 checks idle state, canonical identities, tenant, relation locks, actual root and flow; with no flow and a non-null root ACK it raises exactly Conflict('legacy ACK requires the coordinated integration join') before policy/clock/preparation insertion. Its reached _lock_relations uses the actual SQL helper. There is no Unconfigured fallback or broad accepted exception. A different Conflict is refused; Unconfigured propagates; unexpected preparation success refuses without manufacturing a witness.

The pinned6089 helper was read whole. It creates a new fictional tenant/card/task/page/sent-fact/finite clock with tenant context established before writes. Its explicit unprepared producer never invokes preparation. It records successful context exits, original IDs/deadline/expiry/policy, and writer observations, then compares actual writer/fresh rows and versions with a distinct ordinary backend. The successor checks the complete originals before permitting ACK. The role checks are observed effective spine_app/NOSUPERUSER/NOBYPASSRLS, row_security, FORCE RLS and nonownership checks; they are not authentication, a proof of all privileges, or an installed-DDL acceptance.

Observer reads use a separate backend and separate REPEATABLE READ READ ONLY transactions, with local UTC/tenant settings. Row/version and associated staging queries share the same snapshot; the read-return flag is set after context exit. The same observer backend is reused, not a new OS process per read. Failed or uncertain seed/ACK/read responses return no witness. No retry, caller close/explicit rollback, clock renewal, reset or repair path was added. Source pinning identifies bytes, not loaded code or custody.

OriginalAtomic:486-492 still requires real legacy ACK, old Conflict and unchanged snapshot. Its34 direct test names were independently counted by nonexecuting AST, with semantic reading bounded445-540; the other33 full bodies were not re-reviewed or accepted. The6113 legacy map and integration interface preserve the separate current obligation: retain/authenticate the successful historical witness and latest acknowledged state, terminate the old process, independently classify the exact root under a qualified fence, then in a distinct current process show current Unconfigured/no promotion. The current runner/inert-data interface is absent here and unreviewed. The current-source bodies are not admitted by their metadata locators and were not read. Historical Conflict cannot be replaced with current Unconfigured or old code loaded under current guards.

## All20 authored definitions assessed; all UNRUN

Counts mean direct AST test method definitions, not discovery, outcomes or completed coverage:13 in HistoricalLegacyAckPostgres and7 in HistoricalLegacyAckOrchestrationModel. All14 original names remain;11 original bodies are AST-identical and exactly the three causal transition methods differ. Five new PostgreSQL-baseline definitions and one new model explain the increase. The database-baseline data-mutation methods validate copies of real evidence prospectively, not mutated database state.

| Test-source line and case | Static purpose and boundary |
| --- | --- |
|28 actual ACK/exact Conflict/nonmutation|Actual producer/API path; ordinary backend/runtime qualification still owed.|
|51 same connection|Refuses object identity before creation; checks tenant remains absent.|
|57 outer transaction|Refuses nonidle state; retains caller's outer transaction.|
|69 wrong actor/missing ACK|Both later copies mutated; exact actor/timestamp refusals.|
|81 unrelated page/clock|All three old premises retained coherently; exact row discriminator.|
|96 wrong/extra human fact|Exact actor payload/count; later equality preserved.|
|121 nested source context|All five fields, missing helper, extra source key; exact context refusal.|
|137 original sent relationships|Nine row/payload/actor omissions or mismatches; all copies/digest coherent.|
|166 closed relation/version rosters|Extra rows key, missing/extra version key; exact roster refusal.|
|180 original cardinalities|Duplicate operator plus matching version, or missing clock version.|
|195 malformed original versions|None/integer/empty/nondigit and bad-container controls; limited to original baseline.|
|208 refusal row/version mutation|Deliberate final-only mutation appropriately targets nonmutation; does not cover6135-F1.|
|219 refusal/source/commit response|Wrong exception/message, outer pin, final read flag, ACK-return flag.|
|243 source refusal ordering|Mock only: no connection execution/close/rollback after refusal.|
|251 original refusal ordering|Mock only: no ACK/prepare/observe after rejected original.|
|264 different Conflict|Mock only: exact discriminator; one prepare, no final observation.|
|279 Unconfigured|Mock only: propagation with no historical relabeling.|
|293 lost final read|Mock only: no validation/witness after uncertain read response.|
|310 lost ACK response|Mock only: no preparation/observation/recovery follow-on.|
|323 malformed record|Four malformed shapes refuse without a connection; no authentication claim.|

## Coverage, remaining proof and explicit stop

INPUT-IDENTITIES.json and INPUTS.json record61 admitted file identities, all matching exact expected bytes/SHA256, plus3 administrative inputs in INPUTS. Both administrative pins match REGISTRATION. Whole semantic reads versus selected spans, AST-only comparison, duplicate-byte identity and identity-only inputs are individually disclosed. Both corrected frozen leaves, complete6089 helper, prior6123/6124 reports, reasons/tenancy and nonempty tests initializer were read whole. Public paging/old delivery, SQL text, originalAtomic and map coverage are bounded. Full bytes were hashed even where only selected content was semantically reviewed. No transitive admission or whole dependency/install closure follows. Governing-document output truncation is disclosed in DOOR-OBSERVATIONS.json.

Externally owed prerequisites remain exact source/import/runtime/schema/role qualification, complete writer exclusion over separate commits, bounded statement/lock/connection time, source-to-native custody, complete failures and authenticated/no-overwrite persistence, old-process termination, current classification and current Unconfigured counterpart. The tests package socket monkeypatch is not a process/native fence. Coherently fabricated JSON can still satisfy a relationship validator; authenticated_process_evidence=False and current_cutover=None remain mandatory. Those honest boundaries survive F1 and are not cured by a hash or model. The other originalAtomic work, historical prepared seeds, raw participant custody and18 capture-only journeys remain open.

No target import/eval/compile/discovery/test, SQL parsing/application, database/native/process/provider/network qualification, Git mutation, publication/adoption, source implementation, host/account change, spend, vault write, protected/stopped-body read or child work occurred. No other concurrent review body was accessed. No service refusal occurred. Writes are only6135 private review records; source/canon are untouched.

Original clocks are unchanged: registered2026-10-23T22:06:09.543917+00:00; mandatory stop2026-10-23T22:31:09.543917+00:00; hard stop2026-10-23T22:36:09.543917+00:00. COMPLETION.json records actual completion. REPORT.md and FINAL.md are byte-identical. OUTPUT-INDEX.json is the complete recursive regular-file census, with self byte length and explicitly unhashed self record.

**STOP:6135 ends after sealing these private records and handback. Revision is required for6135-F1; root adjudicates. No correction implementation, target execution, retry, source adoption, next firing or general acceptance is armed.**
