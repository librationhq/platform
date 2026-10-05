# LED1 witness correction contract — 2026-10-05

## Decision and role

SOURCE CORRECTION READY for four finite witness defects. This is inert source adjudication, not execution or instrument acceptance. A prepared the separate LED baseline proposal; D made the frozen witness, and N independently makes the instrument. Root dispatches D's isolated successor and independently adjudicates it. Preserve commit 602c5fafd246f3c36220f53fb91802c4092ab0c1, tree c667c64c1415d4ffcd3912fdd2a80677640f9a57, and all original captures.

All paths below are relative to exchange/session-prepared-2026-09-25/source/led1-witness-2026-10-05 unless stated otherwise. No witness edit, import, test, permission experiment, resource action or Git mutation occurred in this review.

## Checked source and controlling semantics

Frozen files equal their exact 602 objects:

- fixtures/fictional-authority.txt: 38449 bytes / SHA256 209cd31ead750c17ddb1d73d3de65a54e67f0f458168aaaaca50ae64f5ffdb4b.
- test_led1_disposition.py: 21021 / 3797cdb3618be088ea1b4be019bc669a661b428c3a0aa4836b190865d09943b4.
- fixture_tools.py: 4900 / cf02d22a8132e4974e388bb5373f750187a4330fed75929ce7164c66a2ec019b.

Governing records, under exchange/session-prepared-2026-09-25/investigations:

- CODEX-LED1-PLAN-ERRATUM-1-2026-10-01.md: 58395 / 5bfbaa7deefd53b234f4689f3a8e269406f879f26b9adc429d22c66919d30497. Complete sections 4.2–4.4 (527–580) require independently sourced operative selectors and pins; line 572 requires headings/anchors to match pinned source rather than line numbers alone.
- CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md: 34765 / b0fe0b7695129c57bc88f03d7670d182846c65134d32786e777f82e85099e143. Complete relevant interface/render/refusal/witness clauses (55–123) were read. Line 75 retains fixed named paths beneath a qualified root and forbids symlink escape/alternate lookup. Lines 96–97 require actual unreadable inputs to refuse as SCHEMA, with no empty-view fallback. Line 100 retains anchor and complete-span validation. Line 103 separates setup/unknown failures from meaningful behavioral red. Line 120 requires an unreadable-view witness.

## 1. Correct fictional anchors without changing authority

CONFIRMED: source lines 406–450 contain 45 operative clauses, but lack their claimed “Fictional condition …” headings. Existing selected span hashes all match. N must retain anchor validation; these fixture positives are incorrect.

Affected files:

- fixtures/minimal-map.json
- fixtures/minimal-baseline.json
- fixtures/full-map.json
- fixtures/full-baseline.json
- fixtures/promotion-map.json
- fixtures/promotion-baseline.json

Minimal has four absent anchors per file. Each full/promotion file has 47 absent anchor references, representing 45 distinct source lines plus two hold selectors. Across six files the correction is 196 heading scalar replacements.

Literal rule: replace each affected Selector.heading with the COMPLETE actual operative source line at its unchanged start_line, removing only its terminal LF. All 45 replacement lines are unique in the 450-line source. The contract permits anchors; they need not be invented section headings.

Exact affected identity-to-line ranges:

| Condition IDs | Source lines |
|---|---|
| X:EL-1/c01–c02 | 406–407 |
| X:LA-2/c01–c10 | 408–417 |
| X:LA-3/c01–c11 | 418–428 |
| X:WS-1/c01–c07 | 429–435 |
| X:NP-1/c01–c11 | 436–446 |
| X:BLOCK18/c01–c04 | 447–450 |

Also update /obligations/328/holds/0/authority_selector (line 429) and /obligations/329/holds/0/authority_selector (line 436) in each full/promotion map and baseline.

Exact BLOCK18 heading replacements, in order:

1. WS-1/SC-1/SC-2 refresh docket remains.
2. Words regenerate through reviewed instrument64 process.
3. Changed predicate registered as instrument change.
4. Ordinary data refresh is distinct from predicate enforcement change.

Preserve source_id, start/end lines, span_sha256, condition authority_words/digests, IDs, rows, edges, owners, tiers, holds, states and meanings. Leave fictional-authority.txt unchanged. Recompute each corrected baseline's external digest and its paired map baseline_sha256. Regenerate fixtures/minimal-map.md, fixtures/full-map.md and fixtures/promotion-map.md using the retained independent fixture authoring convention, never candidate render_map output. Update affected output pins and append correction provenance.

## 2. Replace implementation-coupled unreadable control

CONFIRMED: test_W6_fixed_loader_missing_unreadable_malformed_inputs (245–284) patches pathlib.Path.read_bytes at 277–283. A lawful fd-based no-follow loader does not use that method. The mock therefore supplies no implementation-independent unreadable artifact.

Replace only this adverse control with an actual owner-file permission denial on the existing fictional view file:

1. Keep the initial honest same-interface loader positive, and all missing/UTF-8/JSON adverse controls and restorations.
2. Verify the view is an exclusively owned regular nonsymlink fixture with its expected bytes, single link and retained original mode. Save that original mode for restoration.
3. Within try/finally, remove all read/write/execute permission bits from that view alone (mode 000). Do not alter the root or parent permissions, other files, account privileges or ACLs.
4. Before calling the subject, independently attempt a direct ordinary read-only no-follow OS open of that exact file under the SAME effective credentials as the subject. Only an actual PermissionError with EACCES or EPERM earns the inability-to-read prerequisite. If open succeeds, close it and raise an explicit RuntimeError setup failure; privileged/bypass-capable execution must not skip, pass or credit a refusal. Any different OS error is also setup failure, not an unreadable-file success.
5. Given earned permission denial, call load_disposition_inputs with the unchanged root and approved manifest. Assert inputs is None; assert a shaped refusal with code SCHEMA and the view's logical source ID. Absence, stale digest, missing module, unrelated schema failure or generic nonempty errors is insufficient.
6. Finally restore the exact original mode even after an assertion/exception. After restoration verify the unchanged view bytes/digest and earn the same-interface positive again (inputs non-null, errors empty).

The OS-open prerequisite is independent of candidate internals. Do not mock the candidate, pathlib, os.open or another implementation read path. Its permission error may be retained only in later qualified execution custody, without fixture content disclosure. Necessary standard-library imports and this single test-method delta are allowed; preserve all other methods and controls. Actual runtime inability to read remains UNRUN. A failed prerequisite is a setup ERROR and stops acceptance; it is never an expected behavioral red.

## 3. Qualify the temporary root before calling the loader

CONFIRMED source issue: line 253 passes pathlib.Path(tmp) directly. On macOS TemporaryDirectory can return a lexical alias through a symlinked ancestor. Rejecting that lexical root with a strict no-follow loader is compatible with the boundary and cannot count as a product defect.

For this fixture constructor, use pathlib.Path(tmp).resolve(strict=True) once, immediately after exclusive TemporaryDirectory creation and before creating artifacts. Qualify the resulting root and its named ancestry as actual nonsymlink directories with the current owner; root is owner-only mode 0700. A mismatch or inability to establish that prerequisite is explicit setup failure. Resolve only this newly created constructor root, not candidate artifact paths or arbitrary source requests.

Pass that qualified real root unchanged to every loader call. Keep no-follow traversal and rejection of symlink artifact/parent escapes in the instrument. No fallback lookup, relaxation of artifact identity, adoption of another directory, or chmod of pre-existing ancestors is permitted. TemporaryDirectory still owns its original handle and removes its own fixture at context exit; qualification does not transfer cleanup to a different root.

## 4. Preserve checked promotion history

CONFIRMED from exact 602 fixture objects: fixtures/promotion-map.json (583221 / 194b57481911be6c1cb0084c33a8d2234f8c09c730cb97fdd374aacd85eacf99) and fixtures/promotion-baseline.json (587558 / a1bb4c92a843abc511ccadb1a939dddef8fbd8228e621fbca14f70945a266f7f) both declare baseline_version 2 but change_log is empty. The latter contains PROMOTION:emergency and six pinned accepted fictional records. Version alone does not satisfy erratum 575–577 or cure §3.7 (line 148).

Append this same closed Change entry to both promotion change_log lists, retaining every previous entry in order:

```json
{
  "id": "CHANGE:emergency-v2",
  "previous_version": 1,
  "changed_ids": ["R-S7.emergency", "PROMOTION:emergency"],
  "authority_ids": ["RECORD:authority"],
  "door_record_ids": ["RECORD:accepting_door"],
  "reason": "Fictional version 1 R-S7.emergency was AMBER with KEEP and no progression ID; version 2 admits only PROMOTION:emergency from AMBER to GREEN for the unchanged capability and I:R-S7.emergency/c01. Preserve the original narrow claim, STATIC_ONLY contrary/limiting evidence and separate wire/producer/export duties. Version 1 and its original fixture remain retained in commit 602c5faf; no real capability is promoted."
}
```

These existing IDs resolve to fixtures/records/authority.txt (100 bytes / faaf8f5a7eb946c0b654620f64df1b379af76d5b5f64ec60318d5926307a9d63) and accepting_door.txt (105 / 39551e01b742bdeeda944cae8f43e9ec2b8c3253e8a2cd80f9614f95452f0682). The accepted-record manifest binds FICTIONAL-SECOND-CHECKER and exact scope I:R-S7.emergency/c01. Retain those existing pinned bytes and all six record bindings; this entry does not manufacture real authority or behavioral acceptance.

The full version-1 row and promotion row already retain identical capability_sha256, condition ID, AMBER initial_state, evidence and its limitations, floor and narrow reason. Preserve all of them; only the reviewed transition and its history are incorporated. Anchor corrections do not change this progression's existing selector or condition words; use the exact unchanged selector from the frozen fixture.

Update the promotion baseline's independent fixture pin and map baseline_sha256, and regenerate its view after both anchor and history corrections. Add a focused missing-history adverse control to test_W2_checked_later_promotion_and_wrong_records: start from the honest corrected promotion positive; remove its map change entry while retaining the approved baseline history, all progression records and other bytes; regenerate only the adverse view; require BASELINE_MISMATCH or PROMOTION_UNSUPPORTED, then restore and require the honest positive. Also retain the externally bound baseline control: clearing baseline history and changing a candidate's claimed hash does not authorize a new approved baseline. Do not credit arbitrary pre-existing malformed fixture errors or general nonempty refusals as the missing-history result.

D may add only this finite W2 control beside the existing wrong-record controls. N/root must check its exact adverse delta and baseline-pin semantics; no policy change, new real promotion or execution is granted.

## Preservation, discrimination and handback

D's successor may change the six JSONs, three paired view goldens, the finite W6 method/import correction and W2 missing-history control, and package pin/provenance records. The new test module is a new version: do not relabel old 602 captures as execution of it. Preserve the W4 selected method's exact source bytes and the selected fixture_tools loader source byte-for-byte; verify both with an inert literal/AST comparison. run_w4.py, EXPECTED-FACTS.json, INCUMBENT-CLOSURE.json, original checker/ID inputs, SEMANTIC-CLAUSES.json and fictional-authority.txt remain unchanged.

W4 unaffected proof: IncumbentPrefix.test_W4_paired_append_loss calls incumbent_units, id_ledger, original parse and _id_refusals with FACTS.incumbent_ids. It never calls load_fixture, source_reader, fixture_view or the new validator. fixture_tools module initialization reads only EXPECTED-FACTS and INCUMBENT-CLOSURE. The original seven-input W4 evidence remains bound to its exact 602 test module; any successor test module has a different whole-file pin despite its identical W4 method. A future operation must bind the actual new version separately.

Required different-source review checks: exact heading-only JSON delta plus three baseline pin changes; all anchors present, unique and bound to unchanged whole spans; paired goldens independently reproduced; only intended W6 method/import and W2 history-control changes; original W4 method/selected helper retained; permission-denial prerequisite cannot become skip/pass; restored positive and cleanup remain explicit; qualified real-root handling retains no-follow boundaries. No source correction supplies execution, full W1–W6 pass, ApprovedBaseline, normal guarded application admission or product acceptance. Root/N qualify the frozen successor and any later literal operation before firing.

Actual review receipts: 185b1b and 54b9cf checked governing spans, all affected selectors/span hashes and W4 AST calls; 158188 checked unique replacement anchors; fb58f6 read complete W6 construction/control and W4 source; b76c23 read governing loader/refusal clauses; 08c4c9 authenticated frozen source and controlling record identities. ac8b64 and 6beba2 checked exact empty promotion histories, record bindings and retained row facts; 7a57e4 read complete progression and Change-entry schema clauses. One targeted search used the wrong witness working directory and returned file-not-found before that source read; its corrected named read succeeded. The initial save-construction cell encountered an unavailable TextEncoder before any shell/write call; the retained draft was preserved. No guard refusal or source effect occurred.

## Root-ownership precision

In §3, current-owner qualification applies to the exclusively created temporary fixture root and its owned artifact parent directories. System ancestors need verified real nonsymlink directory traversal; they are not required to have the caller UID. Never chmod or adopt those ancestors. This narrows the earlier ancestry wording to the actual owned-fixture boundary. The two progression authority/door files were also read in full and authenticated against their frozen 602 objects; their listed pins match.
