# LED-1 new contract correction — 2026-10-05

## Status and preserved basis

T0 ordinary exchange proposal, off activation cliff. This is newly authored work from the saved F1–F3 findings. It is neither the unavailable original Q33 report nor a recovery, replacement or reconstruction of it. That original 20,668-byte artifact, digest b8a720bf182c2de8880828f32964c9aa9ade4288fff7bae227f962b6417bbd64, remains unavailable and unsaved. Its historical original-author save authorization supplies no missing content.

A is maker; N and root are different checkers. Requested worker setting was Sol High; effective serving telemetry is unavailable. This report proposes a complete correction contract; no API, baseline, progression record, witness, ledger, checker, map or promotion has been implemented or executed here.

Pinned predecessors, relative to exchange/session-prepared-2026-09-25:

| Artifact | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md | 5951 | 5e24e3367e8544056d041e62b2ab621ff1eb8bf4da2a69a3263e7236ec95991b |
| briefs/CODEX-LED1-F1-F3-LITERAL-CURE-BRIEF-2026-10-02.md | 4044 | c5a32a1bbbfcc2d11db1b414a394cf598b1ab7b9b6a64d532c5d43f8a4596234 |
| doors/CODEX-LED1-ERRATUM-INDEPENDENT-RECHECK-2026-10-02.md | 15576 | ed49901d39fd43daabfb38fd6093065491cb94272d0420b7352d25c8e0aa246c |
| investigations/CODEX-LED1-PLAN-ERRATUM-1-2026-10-01.md | 58395 | 5bfbaa7deefd53b234f4689f3a8e269406f879f26b9adc429d22c66919d30497 |

The first two briefs and complete recheck were read. Complete relevant erratum §§0–2 and §§3.4–9, including grammar, API, witnesses, ownership and limits, were read. Its preserved original plan/door identities and qualifications remain controlling where this report does not correct them. No earlier artifact is rewritten.

Current product/canon basis is exact main e961009eafb54edd1fabae40b7c98726bd23cbfa. Only necessary unheld incumbent ledger-check units were inspected as source: packages/spine/tests/test_capability_ledger.py, Git blob09e3baac47f01897563acf2c55f25d5c8ce216dc. The complete parse342–422, check712–741, _pin744–748, _id_refusals751–769 and truth-call1249–1265 units establish the wiring below. No subject was imported. B PR322 remains unlanded at this preparation point.

Current ordinary authority snapshot: exchange/RULINGS_2026-09-30.md, 199144 bytes, SHA2563760abf94cc2dba3935114171574c95c1a675359469fb40c029329b10a1a6e1b. Line citations below are to this exact continuation snapshot, not to stale candidate records. A future baseline must pin its own actual source versions.

## 1. F1 — one condition-ID grammar

Use case-sensitive ASCII strings; never trim, case-fold, Unicode-normalize, percent-decode or silently rewrite an ID.

1. Ordinary obligation/accounting IDs use the complete grammar `[A-Za-z0-9_.:-]+`. Slash, whitespace, empty strings and non-ASCII characters are forbidden. This accepts the existing I:, P:, AB:, E:, S: and X: examples without treating those prefixes as authority.
2. Ledger-row IDs retain their exact incumbent spelling and every incumbent parse/check/ID predicate. The same ordinary-character grammar is a map schema prerequisite; it does not widen an incumbent accepted ID or bypass its pinned membership/order. A syntactically valid new row is still unknown until the checked actual-base extension admits it.
3. A condition ID is `<obligation-id>/c<ordinal>`: exactly one slash, the exact lower-case letter c, then the unique canonical decimal representation of a positive ordinal padded to a minimum width of two. Thus c01…c09, c10…c99, c100… are valid; c0, c00, c4, c004, c010 and signed/decimal/space forms are invalid. Equivalent suffix regex: `(?:0[1-9]|[1-9][0-9]+)`.
4. Split on that sole slash. The whole left-hand string must exactly equal the enclosing obligation's ID and a key in the independently approved baseline. A prefix resemblance, alias, another obligation's ID or a candidate-only obligation is insufficient.
5. Condition IDs are globally unique across all obligations. Ordinary record IDs are unique within each typed namespace; row IDs and obligation IDs cannot repeat within their respective lists. References resolve by both declared kind and exact ID. Intentional shared conditions are represented by overlap edges; duplicate records cannot manufacture coverage.
6. Ordinals are stable identity components, not current list positions. Reordering cannot renumber them. Retired/superseded conditions remain in version history and cannot be reassigned. The baseline defines membership; contiguous ordinals are not required.
7. There is no implicit alias facility. A future explicit alias/supersession proposal needs checked authority, retained original identity and an independently reviewed baseline version; it cannot make a differently spelled candidate condition silently acceptable.

`X:LA-3/c04` is therefore valid if and only if the checked X:LA-3 condition04 exists. It denotes that exact obligation's fourth canonical condition identity; it is not a fourth canonical promise.

Honest fixture: independently reviewed obligation X:LA-3 with canonical condition X:LA-3/c04 and its complete authority clause. One-character-invalid plant: replace the slash with a backslash, yielding `X:LA-3\c04`; all other fixture bytes stay identical. This must produce SCHEMA for that condition before source reading. Separate controls plant c4, c004, c00, C04, a foreign obligation prefix, a duplicate and a syntactically valid but baseline-absent condition. They distinguish syntax, membership and uniqueness rather than crediting all failures to one tooth.

## 2. F2 — explicit human-view input and normal operational reach

### Proposed interfaces and fixed inputs

These are proposed interfaces, not claims of implemented compatibility:

```text
render_map(map_data: ValidatedMap) -> str

validate_disposition(
    *, ledger_text: str, ids_text: str,
    map_data: ValidatedMap, rendered_map_text: str,
    baseline: ApprovedBaseline, source_reader: ApprovedSourceReader,
    parse_ledger: Callable[[str], tuple[list[dict], list[str]]]
) -> list[Refusal]

load_disposition_inputs(
    repo_root: Path, *, approved_inputs: ApprovedInputManifest
) -> tuple[DispositionInputs | None, list[Refusal]]
```

DispositionInputs contains exactly the decoded machine map, raw decoded Markdown text, approved baseline and manifest-bound source reader. The loader reads only those three new fixed map/view/baseline artifacts; ledger_text and ids_text remain the exact strings already read by the incumbent normal test. It does not reread or replace those strings.

Refusal retains the erratum's six fields: code, obligation_id|null, condition_id|null, row_id|null, source_id|null, detail; the closed code set is unchanged.

The baseline carries the checked progression policy defined in §3. It is not read from candidate disposition fields. ApprovedInputManifest is an independently accepted fixed list of artifact paths, versions and digests; it is bound outside the candidate map by the operational loader and independent witness. A candidate cannot authorize its own input manifest.

Fixed repository-relative paths:

- exchange/CAPABILITY_LEDGER.md
- exchange/CAPABILITY_LEDGER_IDS.txt
- exchange/LEDGER_SOURCE_MAP_2026-10-01.json
- exchange/LEDGER_SOURCE_MAP_2026-10-01.md
- exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json

No CLI path override, glob, directory discovery, tilde expansion, symlink escape, fallback or alternate source lookup is permitted by these interfaces. Resolve only named files beneath the qualified repository root. ApprovedSourceReader returns exact bytes for a manifest-listed source/version and refuses every other request before opening it. No held router, cost SQL or Reading52:213–214 source/projection is admitted here.

The JSON file is the checked machine map; the Markdown file is its complete fixed-format human view. Strict UTF-8 decode precedes schema use. Reject BOM, duplicate JSON keys, unknown fields, non-finite numbers, incorrect types and bool-as-int as specified in the erratum. Do not normalize candidate Markdown before comparison.

### Complete rendering convention

Define a versioned, independently reviewed view format, LED1-MAP-V1:

- Exact heading `# LED-1 source map`, blank line, then one three-column table: JSON pointer, type, value. Exact ASCII header/separator and one final LF are part of the golden convention.
- Expand every map field recursively in lexicographic Unicode-codepoint order of object keys and numerical array-index order. JSON pointers use RFC6901 escaping of ~ as ~0 and / as ~1. Emit explicit object/array rows with their type and member count, including empty containers, then all children. Emit every scalar leaf. Nothing is omitted, including holds, limitations, selectors, change history and overlaps.
- Scalar values use strict canonical JSON literals: strings with ensure_ascii=True; true/false/null as such; integers in ordinary decimal. The current map schema introduces no float-valued field. Types distinguish null, bool, int, str, object and array.
- Pointers first use the canonical JSON string-literal representation with ensure_ascii=True. Pointer and value cells use a fixed `<code>` wrapper; each character of the ASCII pointer/JSON-literal representation is emitted as its decimal HTML character reference. This makes bars, backticks, brackets, backslashes, angle brackets and entity text inert inside the fixed table. Non-ASCII, control, bidi and line-separator characters in string values are shown as JSON escapes rather than activating layout or invisible direction changes. No candidate HTML, Markdown link, image, heading or fence is interpreted.
- The type cell is a closed constant. Container member counts are generated integers. No free-form prose before or after the table is allowed by this version.
- Output is UTF-8 with LF only and exactly one terminal LF. CRLF, CR, BOM, trailing spaces, a missing/extra terminal LF, extra prose or a changed field is a mismatch. This convention applies only to the new map view; it does not change the incumbent ledger parser or ID-file pin convention.

For example the string value `a|b` is displayed as the literal JSON string `"a|b"` through fixed numeric entities; its bar never becomes another table cell. A candidate string resembling `<script>` remains displayed JSON text. The format is exhaustive and reviewable; it does not claim a browser renderer has been tested.

render_map accepts only a schema-validated map; passing unvalidated data is an explicit programmer/setup error. The public validator returns SCHEMA and never renders malformed input.

### Refusal and aggregation order

1. Loader verifies fixed-path/approved-manifest boundaries before reads. Read each new named map/view/baseline input once as bytes; catch narrowly file absence, read failure and strict decoding failure. Missing/unreadable required Markdown cannot become an empty view, skipped comparison or a green fallback.
2. Add SOURCE_MISSING for absent required artifacts; SCHEMA for undecodable or unreadable input, with the artifact's logical source ID and a bounded technical reason. Keep original diagnostic privately in an authorized future execution capture. Do not place raw source/cell/contact values in refusal detail.
3. With the usable caller-provided ledger/IDs strings, normal incumbent check and _id_refusals still run. If those inputs are unusable, report their explicit input refusal and mark the incumbent result incomplete; never treat a skipped check as passing.
4. Strictly validate map and baseline schema/grammar, duplicate identities, reference types and external baseline/input pins. Accumulate independent schema faults in deterministic code/obligation/condition/row/source order. Dependent passes stop for malformed nodes; one malformed node cannot trigger speculative imports or suppress independent known refusals.
5. Require approved baseline version/base/source snapshots and exact membership. Reject forbidden source requests before opening; check permitted source identities, anchors, complete spans and authority-word digests. Retain all erratum SOURCE/SELECTOR/BASELINE codes.
6. Invoke the incumbent parse callback on the exact same ledger string. Preserve its refusal text and results; no second ledger parser. Check every ID/order/row/edge/owner/tier/hold/state/evidence/floor predicate from the erratum. A parse failure prevents dependent row certification, not refusal of independently known faults.
7. If the map is schema-valid, compare exact candidate Markdown with render_map(map_data), even when independent semantic refusals already exist. Add RENDER_MISMATCH when unequal. An unavailable view has its explicit input refusal and no view-pass claim.
8. Return all earned structured refusals, preserving provenance and deterministic order. The normal truth check adds their formatted messages to its existing refusals; an exception, unknown prerequisite, timeout or missing input is not an intended behavioral red.

No general catch-and-empty-result path is allowed. Existing parse/check/_pin/_id_refusals controls, walls, floor/evidence/hedge requirements and source-reader exclusions remain unchanged. New refusal details name keys and logical paths, not untrusted cell bodies.

### Incumbent wiring and discriminating witnesses

At e961, CapabilityLedger.test_the_LEDGER_tells_the_truth loads ledger/IDs and calls self._refusals(text, ids). Its real _refusals1263–1265 currently returns check(text, self.tree) + _id_refusals(text, ids). The future instrument maker adds the fixed loader and validate_disposition call at this actual _refusals path, preserving both incumbent terms, existing selected test and first-row-deletion subtest. It passes the actual Markdown text and actual incumbent parse callable explicitly. Concretely, retain the existing two-term result; append loader refusals; when the three new inputs validate, append formatted validate_disposition results using text, ids and parse. No loader exception or absent map can return the incumbent-only result as a LED1 pass.

The loader handles missing new files through the same refusal channel. It cannot conditionally bypass LED1 because a map is missing. Tree construction and _symbol remain genuine runtime/import boundaries; a loader proposal does not qualify their execution.

The separate witness maker must freeze:

- An honest minimal fixture with manually specified expected table bytes and independently checked obligation/source facts; same normal call yields no refusals.
- Identical JSON/baseline/ledger/IDs with only one Markdown value changed; direct API and normal _refusals both yield RENDER_MISMATCH.
- A sentinel comparison spy on that normal call showing the exact fixed Markdown input, exact validated machine map and incumbent parser reach. Also use the unmocked real comparator for the changed-Markdown assertion; spy-only reach is insufficient.
- Independent renderer golden cases for empty objects/arrays, order, null versus string, Unicode/control/bidi literals, quotes, bars, backticks, HTML/entity-like text, CRLF and final-LF mismatch.
- A one-hunk omission of the operational comparator causes the normal-path changed-Markdown witness to fail; exact restoration passes.
- Missing/unreadable/invalid-UTF8 view and malformed JSON refuse; no setup error is credited as the changed-view behavioral red.
- All incumbent honest/LIES/PLANTED and ID controls remain substantive and selected.

Expected golden bytes must be authored or reproduced by the witness/baseline preparer independently from the fixed format and approved fixture/source facts, then checked by another person/agent. They must not call the candidate render_map to manufacture their expectation. Full-candidate expected identities likewise come from the checked source/baseline preparation, not candidate map membership or totals. Comparing two outputs of the same candidate renderer alone earns no discrimination.

## 3. Concrete progression-policy contract

The independent ApprovedBaseline has a closed progression_policy section and an independently pinned accepted-record manifest. The operational loader and witness bind the approved whole baseline digest, version, source snapshots and policy digest. Editing the candidate baseline copy plus its claimed hash cannot update those external pins.

Each allowed progression is one checked record with these required fields:

```text
id, baseline_version, base_commit, row_id,
from_state, to_state, condition_ids, capability_sha256,
qualification_record_ids, admission_record_ids, floor_record_ids,
authority_record_ids, hold_resolution_record_ids, accepting_door_record_ids
```

All IDs resolve in the baseline's accepted-record manifest. Each manifest entry binds exact kind, repository-relative path, immutable ref or approved snapshot version, byte digest, relevant complete selectors, status/limitations, accepted scope and the independently accepted door identity. No arbitrary filesystem record or map-supplied approval label qualifies. Manifest records are proposed preparation outputs and do not exist merely because these fields are specified.

For EARNED_PROMOTION:

1. The exact progression_id exists once; its baseline/base, row, old/new state and complete capability digest match the checked version and parsed row.
2. Every affected condition and intentional overlap is covered; separate wire/producer/export or real-act conditions cannot disappear into a narrow read/type claim.
3. Qualification records are the independently accepted evidence for that complete claim, including exact source/effect/test identities, observed result and limitations. AUTHORITY_ONLY, STATIC_ONLY, unclassified tests, a declared admission or a candidate's self-authored status cannot fill a required behavioral slot.
4. Every required admission resolves its accepted scope and review. Every floor-dependent condition resolves a checked measured-floor record and the applicable actual bounds. No absent floor enumeration or UNMEASURED value passes as measured. A condition may be n/a only where the approved baseline explicitly records its independent authority/basis.
5. Every required hold resolution identifies its actual reserved act and exact independently accepted resolution. Selected prospective policy resolves the policy choice only; it cannot resolve appointments, seating, sealed enactment, real values, paid permission or activation.
6. accepting_door_record_ids resolve nonbuilder acceptance records for this exact progression and baseline version. Where authority requires several doors, all are required. Missing/stale/refused/qualified-only acceptance cannot become complete approval by a spelling change.
7. A checked new baseline/change entry incorporates the progression, preserves the former claim/state and contrary evidence, and updates the independent loader/witness pins under the required instrument/binding ceremony. Until then, the old disposition remains; no permanent AMBER ceiling is imposed.
8. The machine verifies pinned record consistency and the checked policy relation. It cannot infer historical behavioral truth, ancestry or semantic completeness from a record label. Those are duties of the independent qualification that accepted the pinned manifest. Unresolved applicability produces PROMOTION_UNSUPPORTED, FLOOR_UNSUPPORTED, CLASSIFICATION_UNRESOLVED or HOLD_MISMATCH as appropriate.

KEEP uses the checked initial claim/state and retained limitations; it does not need an invented fresh promotion. Valid later-earned GREEN is allowed through the new checked version. A synthetic positive proves this policy can admit lawful promotion; it does not promote a real capability.

Required controls: valid checked later promotion; arbitrary ID; self-declared accepted record; same ID with wrong row/condition/claim/base/version; missing or substituted qualification/admission/floor; authority substituted for runtime; unresolved reserved act; stale/refused door; paired removal of a debt; and changed baseline with unchanged external pin. Each earns its named refusal, with an honest same-interface positive and restoration.

## 4. F3 — current authority crosswalk

All spans are one-based, inclusive in the pinned current RULINGS_2026-09-30 snapshot above. Historical “unanswered” sentences inside earlier rulings are retained history, superseded by the later complete selection. The selected policy is read with every common condition and stated execution boundary, not just its option label.

| Question / ruling / complete span | Selected policy and LED mapping | Remaining enactment/evidence/reserved work |
|---|---|---|
| Q21 / R218 /558–578 | Relevant crisis/confidential resource beside emergency route; draft slots until campus seating. B7a/EM-1 carries the selected screen-observer disclosure and no-class-word sealed-record protection. | Complete producer/route/copy witnesses, seated words and actual campus resource values; no real resource or contact invented. |
| Q28 / R221 /537–557 | Separately validated sealed unconfirmed-reply predecessor after authoritative retained wait, human first rung, earlier deadlines, standing destination/template and no-duplicate recovery. TL-1/EM-1. | Attempt/possible-entry identity, scope, correlation and authoritative wait origin, fallback provenance, damping, independent source/store/recovery evidence and actual contract act. R189 cadence stays distinct; missing receipt is not delivery or human action. |
| Q23 / R222 /579–603 | Amendment A: independent durable enrollment, detect distinguishable receipt-store substitution before open within declared fixture. Governed-handoff store owner. | Exact contract sitting and fake/store/restart controls. Preserve exclusions for in-place rollback, indistinguishable identity reuse, enrollment rollback and race with an open transaction; uncertain attempt identities and human reconciliation continue. |
| Q24 / R223 /604–628 | Amendment B: distinguish invalid/missing original-entry evidence with backend_conflict manual diagnosis; ambiguous stays outcome_unknown. Fake/store/progress/recovery owner. | Closed protocol and store compatibility, original diagnostics, witnesses and exact contract act. No success, compliance or resend from diagnosis. |
| Q25 / R224 /629–653 | Amendment C: artifact_proof_refused for eligible unconfirmed episodes. Preserve confirmed and absorbing manual states; store/progress/operator diagnosis agrees. | Contract vocabulary/source witnesses and act. Replacement authority cannot revive absorbing manual episodes; pinned authority and incumbent confirmation remain. |
| Q26 / R225 /654–688 | Case approval's bounded institutional continuity under accepted current owner, committed original scope/validity, revocation and current gates. LK/IF/AR. | Authenticated role-end/conflict records, compatible entry locks, review/race/recovery. Legacy lacking validity needs current bounded remaining-scope review; no retroactive expiry or completed/uncertain replay; ownership is not approval authority. |
| Q27 / R226 /689–713 | Addition-policy continuity separately within signed-policy validity intersected with notice lifetime; Q26 common conditions apply. LK/IF/AR. | Envelope, admission, current owner, withdrawal and supersession/replacement proofs. Notice extension renews neither authority automatically. No invented seven-day real duration. |
| Q29 / R227 /714–748 | Ordinary facts, authored justifications and README at the three named evidence/dependencies homes, incorporated by reviewed §18 pointer. DR-1/C32. | Complete matching current inventory, justification/scans/reviews; composed loadability/pointer and founder sealed sitting. No dependency approved or inventory completed by home selection. |
| Q30 / R228 /749–799 | Prospective six-symbol purpose-review policy and all ten semantic clauses; TP-1. Subject/purpose is separate from lifecycle/urgency/authority/consent. | Exact source/API consumer, profile/version/meaning/compatibility/artifact bindings and independent adverse/positive evidence; no privilege from label, no delay of lawful immediate safety, unknown/mixed explicit, historical interpretation retained. R201 words and activation remain separate. |
| Q31 / R229 /800–848 | Bounded root plus sealed executable companion, all common protections, exact component/combined limits, verified complete loading and public restoration. Constitutional packet owner. | One independently reviewed composed source transition, pointer/R165/Python3.14/pins/instruments, omission/readability/clone evidence and actual founder sealed sitting. Ordinary records do not enact it. |
| Q32 / R230 /849–952 | Complete ten-clause narrow first-Judge policy, including merits and authority lifecycle, purpose-bound evidence, human appeal/reversal and actual repair. Judge owner. | Literal charter/version/effect/grant bindings, separation, independent door, actual founder grant/publication/sealed acts and reachable appointed humans. Policy is not an operative Judge or permission for a broader feature that judges a person. |

No selected answer supplies general real/provider/account/paid activation, seated words or enacted sealed bytes. A common “holds resolved” flag is forbidden. W3 must now reject an obsolete PENDING_POLICY classification for these selected choices while continuing to refuse false resolution of their distinct reserved acts. The baseline source selectors must retain the whole conditions above; a shortened option-title selector fails completeness.

### Subsequent applicable changes

- R232953–971 parks cost work and removes cost closure as an audit/build prerequisite; specific spending/safety/source/real holds survive.
- R233972–1003 withdraws all founder spending ceilings, retaining explicit paid-run approval and every specific hold. Existing bounded fictional accounting fixtures are not a revived budget or acceptance floor.
- The current new brief repeats “Q22 remains unasked.” This is true as a historical statement that no option was selected, but not a current pending-decision gate. PR270 at exchange/PRESUMED_RULINGS.md2592–2600 expressly retires/supersedes Q22's cap-choice premise after R233. The contract records HISTORICAL_UNASKED / RETIRED_SUPERSEDED, no fabricated answer, no replacement ceiling, no renewed cost prerequisite.
- PR271–275 close audit disposition and the narrow QG D1/D2/record work at their exact scopes, not QG full-unit acceptance. R2341004–1028 permits the exact delegated QG ordinary record change, not LED canon/checker/binding work. Actual accepted additions are inputs to later serial reconciliation, not a new fixed denominator.
- Later DL1/L12/ACT/FD source/runtime/custody grants remain purpose-specific. They do not release LED's normal app/symbol importer, baseline source closure, paid run or physical binding. Q33's original-author save cannot produce unavailable bytes and is not revived here.

## 5. Accepted clauses retained and remaining sequence

B1: keep R-S7.token's narrow ordinary construction/revoked-token GREEN and R-ALL.shield's narrow existing-evidence read-time GREEN. Separate G-A2-b wire/LK-2, G-A16-a elevation, G-A16-c export and all full privacy/floor debts remain visible. Emergency reach and universal scanner claims receive only the proposed AMBER qualifications; provider acceptance and recognized scanner grammar do not satisfy those universal promises.

B2: preserve the erratum's complete EL-1 versus EH-1 producers, LA-2 surfaces, all LA-3 variants/renewal/marks, general WS-1 versus ACT wire words, NP-1 named-seat/correction/HR-2 prerequisite and block18 refresh/instrument distinction. Every condition retains complete source words, home, tier, owner, holds and explicit overlap; reuse of one row cannot omit another producer.

B4: retain PR121 attribution for E14/E15, separate PR141 source-contract/register tooth for E29, complete A19 danger dependency/sealed flag/handoff, A29 every account/holder/supersession/reissue/no global recall, B6 proxy/withdrawal and B9 two-worker/same-campus clauses. This proposal neither reruns their behavior nor reopens held narratives.

The eight partial RED→AMBER proposals keep all specific qualifications. The nine hand-buildable waits remain proposed RED allocations with their separate real acts; the three genuinely reserved waits remain distinct. All153 historical non-GREEN dispositions and unavailable E*/floor enumerations remain qualified.

Historical318 proposed rows and331 accounting keys describe the old projection/overlap accounting. Neither is a current denominator. The later serial writer must capture the actual reviewed base, preserve accepted IDs/order, join accepted QG/ACT additions and overlaps, compute only still-needed additions and generate Counts, full integrated ID pin, source map and independently checked baseline extension from final bytes. No accepted row is removed to preserve a count.

Next finite sequence:

1. N/root review this new F1–F3/progression contract.
2. Separate baseline preparer and source checker materialize the complete permitted source/condition/overlap/hold/progression manifest and independent pins. Qualify every necessary source before reading; an actually held unit needs its exact release.
3. Different witness maker freezes valid fixtures, independent golden expectations and W1–W6; no constructor/import failure counts as a behavioral red.
4. Separate instrument maker implements API, renderer, loader and real _refusals wiring. Serial data maker prepares actual-base ledger/IDs/maps. Distinct ordinary/bypass checkers examine each.
5. Effective act1, ruling123 source/manifest/register ceremony for the bound incumbent checker and coordinated full pin; genuine authorized normal-path, sabotage/restoration, full gate/CI/clone/final-tree evidence.
6. Required independent final product signatures and root adjudication. Accounting completion never means capability, floor, Judge or activation completion.

The incumbent Tree constructs routes and _symbol imports product modules. No claim of a text-only full guard or transferable runtime grant is made. All implementation/witness/baseline/data/import/runtime/census/scan/sabotage/floor/CI/clone/activation work described here remains UNRUN or unmade, except historical evidence explicitly reused by its accepted scope.

Only this new report was authored. No predecessor or product/source-baseline/ledger/checker/sealed file was changed, no old report recovered, and no private/held body, source scan, importer, runtime, resource, acquisition, provider, paid act, Git mutation or publication was performed. Stop for N/root independent contract review; this is not self-acceptance.

## F2 literal-format correction — 2026-10-05

This append closes the different checker's finite ambiguity finding against the preserved 30,838-byte report prefix (SHA256 b14cfdb9820b0608c325a45b88d63d0c8117114709247692dfd6af3b142c15f3). It specifies bytes already required by LED1-MAP-V1; no implementation or runtime is added.

The exact document prefix is these four LF-terminated lines, including the empty second line:

```text
# LED-1 source map

| JSON pointer | type | value |
|---|---|---|
```

Emit the root row first, even for an empty root. Its JSON pointer is the empty string. Traverse depth-first in preorder: emit each container before its children; object children sort by Unicode codepoint key order; array children retain numerical index order. A child pointer appends slash plus the RFC6901-escaped key or canonical unpadded nonnegative array index. After traversing the last child, emit nothing else. Do not emit a closing row, footer, empty trailing line or prose.

Every row is exactly:

```text
| <code>{P}</code> | {T} | <code>{V}</code> |
```

The braces above are specification placeholders, absent from generated output. Each row terminates with one LF. There is exactly one ASCII space after the first bar, on each side of the two internal bars, and before the final bar. T is exactly one of the lower-case ASCII literals object, array, null, bool, int, str, with no wrapper or escaping. P is the decimal-character-reference encoding of the canonical JSON string literal for that row's pointer. V uses the same encoding on the canonical JSON value literal for a scalar. For a container, V is the ordinary decimal JSON integer member count: an object counts its direct key/value members, an array its direct elements; neither counts descendants. A container value is not a quoted number, JSON container, label or omitted cell.

For both P and V, encode every character individually as `&#<decimal-codepoint>;`, using unsigned decimal without zero padding. Thus the JSON literal empty string becomes `&#34;&#34;`; the integer zero becomes `&#48;`. String/pointer literals are first encoded using ensure_ascii=True JSON string escaping, as the original convention requires. No byte-order mark or platform line-ending substitution is permitted. The header/separator do not acquire spaces or alignment colons.

### Manually derived complete golden example

The tiny input tree is `{"x":["a|b"]}`. This is a view-format encoding example, not a schema-valid full LED1 operational map and not an honest validate_disposition positive. The separately authored full-map witness must still satisfy the closed map/baseline schemas and all incumbent setup predicates.

Derivation independent of any candidate renderer: root object has one direct member, pointer ""; x is an array with one element, pointer "/x"; its element is the string "a|b", pointer "/x/0". The pointer/value JSON literals are encoded character by character: quote34, slash47, x120, zero48, a97, bar124, b98. The exact complete golden bytes are the following ASCII payload, with one LF after every displayed line, including the last row; code fences are not part of it:

```text
# LED-1 source map

| JSON pointer | type | value |
|---|---|---|
| <code>&#34;&#34;</code> | object | <code>&#49;</code> |
| <code>&#34;&#47;&#120;&#34;</code> | array | <code>&#49;</code> |
| <code>&#34;&#47;&#120;&#47;&#48;&#34;</code> | str | <code>&#34;&#97;&#124;&#98;&#34;</code> |
```

The manually specified tree and payload make root inclusion, container counts, exact header capitalization/spacing, preorder, pointer indices, quoting, cell escaping and final LF decidable. They do not instantiate or test render_map. Empty-container, null/bool/int, Unicode/control and semantic full-map witnesses remain the already required finite controls. All other report and predecessor bytes remain intact. Independent N/root contract review is still required.
