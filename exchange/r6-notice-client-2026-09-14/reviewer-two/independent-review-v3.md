# Independent reviewer two — notice client v3 refusal

2026-09-14. T0/off-cliff, report-only. I authored none of the seven-file candidate or shared/server dependencies. I read the runtime delta and source before maker reasoning, then the README, copy/coverage record, selected Q6 design/control labels, D10 boundary and the server contract independently reviewed in the preceding server assignment. This report preserves the first/v2 histories and refuses **these v3 bytes**. No candidate code was changed.

## Exact subject and reconstruction

| Subject | SHA-256 |
|---|---|
| `candidate-v3.patch` | `85f07916a949694c6ec458dd3a9d9defe74b01f46c8eb462b0c8ad9a79247f40` |
| `source-manifest-v3.json` | `c6adca900b6082e0d3db55bf163fc10e8a36627e068429a83d964caf48dcc8e7` |
| `CaseRoom.tsx` | `5c159c62dfcea1c4719eb2e746589a121ed9409ab52307b978565e03dfe436fd` |
| `noticeReview.ts` | `387f6c628031e70be5a9cf3d7176e115be13294bcc568b2949ea05dd1957b2e3` |
| Shared `ReviewConfirm.tsx` dependency | `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1` |
| Shared CSS dependency | `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0` |
| Server `CONTRACT.md` | `5923e76ac86573b0406e129a729d590a5e58f208d00104f1c7532b911878204d` |
| Server cumulative patch basis | `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827` |
| D10 composition dependency | `961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a` |

I reconstructed the seven-target patch from its named actual original files using `/usr/bin/patch` in a reviewer-owned directory, then verified all seven candidate hashes. Shared source, CSS, shared test, server contract and D10 dependency hashes matched the manifest; unchanged `Entry`, `reason`, `lexicon` and token CSS copies also matched their actual original bytes. `source-verification.json` records this measured map, SHA-256 `fbc6ca2f68b533d072cc7de31ff2ca6a4bac3609e35dda4c019d7a89a4ed8e99`. No Git command, product write, protected scanner or full oracle was used.

## F1 — P1: malformed failure bodies unlock another consequential attempt

`noticeReview.ts:138` accepts any array as `detail`, without validating entries or tying arrays to status 422. `CaseRoom.tsx:467–470` consequently converts malformed 409/422 bodies into `kind: 'refused'`. The parent ledger then removes the no-retry restriction for that notice, because only records whose kind is not `refused` block a new attempt.

I independently supplied two responses that contradict the declared error contract:

- HTTP 409 with `{ "detail": [] }`, although 409 detail is a string;
- HTTP 422 with `{ "detail": [null, "not a validation issue"] }`, which is not a validation-issue list.

Both were presented as “the approval was refused (...)”; neither produced the unknown-result status. This is a behavior defect, not merely less precise copy. A second focused probe drove Back to edit, measured the approval opener **enabled**, reopened review and dispatched **two approval POSTs** for the same notice and raw reason. The expected one-request assertion failed. The existing server CAS may reject a second write, but it does not excuse offering another consequential request while the client's first result remains unqualified.

Required cure: distinguish response status and body semantics. Admit nonempty structurally valid FastAPI/Pydantic validation issues only for 422; keep arrays at 401/404/409, malformed/empty 422 arrays, and other unqualified result bodies unknown. Current-visit 401 must still revoke/redact immediately when headers arrive, regardless of whether its body can later establish a definite refusal. Keep a positive control for a proper declared 409 permitting fresh review after a known refusal. Do not change server error semantics or weaken the uncertain-intent latch.

## F2 — P1: a contradictory recorded reason is offered for confirmation

`noticeReview.ts:123–127` checks that refusal `recorded_reason` is a valid visible plain string, but checks no relation to the raw proposed reason. `CaseRoom.tsx:409–410` displays that field as “Reason to be recorded,” while `finalBody` sends the original raw reason. The reviewed server always records **Python `raw_reason.strip()`**; its outer commitment also binds that deterministic recorded representation.

I supplied a review whose raw reason was `"  Keep this original reason.  "`, while `recorded_reason` was `"An unrelated invented reason."`. The client accepted it, rendered the unrelated text under “Reason to be recorded,” and enabled **Refuse this notice**. This contradicts the known server relation and the exact-reason consent requirement. The probe deliberately used ordinary ASCII edge spaces; no Unicode interpretation is needed to establish the failure.

Required cure: validate the exact relation for the server's allowed plain-line reason alphabet. Preserve raw submission bytes and the server's Python normalization semantics. **JavaScript `trim()` is not equivalent:** BOM handling differs, among other relevant details. A finite exact Python-3.12 edge-whitespace predicate with Python-derived cross-runtime fixtures is an appropriate engineering cure; include NBSP/admitted Unicode spaces, BOM retained, forbidden controls and unchanged internal whitespace. This does not require a new normalization policy or founder decision. The root explicitly confirmed that the earlier decision to avoid a JS-trim approximation did not authorize contradictory recorded reasons. I found no factual contract conflict with this cure direction and implemented none of it.

## Independent checks and what passed

I ran only reviewer-authored focused probes with the existing Node22 and existing dependencies, in a reconstructed private overlay. No package was installed. The tests use jsdom and fictional fake-fetch envelopes; they do not call the root's browser/API fixture or database.

```text
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-notice-client-2026-09-14/reviewer-two/runtime/vitest.config.mjs --configLoader runner
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --config exchange/r6-notice-client-2026-09-14/reviewer-two/runtime/vitest-followup.config.mjs --configLoader runner
```

The first run returned **3 failed / 4 passed out of 7**. The failures are the two F1 malformed bodies and F2 contradictory reason. Four meaningful controls passed:

- A proper declared 409 allows Back to edit and a fresh review, without a second final request by that control.
- An old successful final after a same-UUID actor rename/seat change neither erases another notice's new draft nor steals its focus, rereads the case, reveals old actor/reason context, or misattributes the result.
- The same boundary holds for an old final 401 after that identity change; it does not revoke the current visit.
- A current final 401 redacts acting/review context before a delayed response body resolves. Its later body cannot steal focus from an independent recovery input or show the old refusal text.

The follow-up ran **1 test and failed**, proving F1's actual second POST rather than only inferring it from source. These two runs constitute eight test cases, not an inherited 127-case qualification. I inspected the maker's finite coverage and preserved historical failures but did not replay or claim its suite as my execution.

| Reviewer evidence | SHA-256 |
|---|---|
| `runtime/web/src/console/reviewer-two.test.tsx` | `159262b35711c62ca469d8b1e578a19e23edf6629131f9d62b4bc82adec706e6` |
| `probe-results-v3.txt` | `b928511178c8338f95720f2616ce6955ffbfbf991c01f89c0e311469211f7e25` |
| `runtime/web/src/console/reviewer-two-followup.test.tsx` | `9cd061fe07b4f116d6d2ab60c91307c7d57b3f21973b9d2d389b4d375a5017ca` |
| `retry-followup-v3.txt` | `7e8fba70bb8b3a2d031000691f61a0435d95e57f4f50ac6378e441665e915f99` |
| `prepare-runtime.py` | `f9525bb80cb29f642fa53c3545c746bfd7b7054b69250fe39420095e7d282ffa` |

## Other source-bound assessment

The approval adapter checks all five actor values, exact tenant/card/notice/raw reason, both commitment shapes, and the complete nine-field public safe-view schema. It rejects added private fields and copies/freezes the accepted finite review. Gregorian dates and actual enum-string types are checked; the v3 array-coercion cure is present. Final approval/refusal receipts require their exact declared fields and actor, and refusal additionally binds notice identity and zero withdrawn rows. Those checks do not repair F1 or F2.

The common notice ledger synchronously blocks opposing intents through `recordsRef`, rather than relying solely on React state. Distinct visit objects separate actor/card A→B→A. Current preparations/finals revoke the captured visit on 401; old visits cannot revoke a successor. Ledger completion only refreshes/focuses for its originating current unrevoked visit. Minimal immutable action/notice/card/actor attribution is retained, while old-visit presentations use a generic limitation. The passing independent races support this specific source reading, not every possible shell/navigation interleaving.

Public reads remain display context, not identity proof. A revoked visit may explicitly reread public notices while remaining unsigned. A successful final does not optimistically fabricate the public notice state or delivery evidence. Known pending/unknown rows survive rereads and suppress an unsupported empty-card claim. The root separately notified me of another reviewer's retained **definite-refusal** visibility/focus finding after a reread; I did not consult that reviewer, reproduce it, adopt its verdict, or use it as the basis of my independent refusal. My F1/F2 evidence independently suffices.

## Independent exact-copy classification

The selected D10 boundary permits truthful routine labels, loading/recovery and implementation limits; it reserves policy, safety/outward instructions, authority/access, approval consequences and privacy/legal guarantees. These classifications do not enact the boundary or imply founder authorship of maker text.

- **Separately approved exact Q6 control labels:** “Review notice approval” / “Approve this notice”; “Review notice refusal” / “Refuse this notice”; inherited “Back to edit” / “Cancel review.” W4's old automatic GET-panel recovery is replaced by the explicit Q6 preparation opener under the recorded selected direction. This is not authority for unrelated label replacement.
- **Exact approved W1–W3/W5/W6 retained:** “Audience summary”; “Notice owner: {owner_ref}. Criteria version: {criteria_version}.”; “This view does not show restricted audience details.”; “The review could not be verified. Reload it before approving.”; “The review is unavailable.” Their attribution is the approved packet. The restricted-details sentence is a uniform view limit, not a per-card privacy flag.
- **Routine factual typed-field labels:** “Notice”, “Card”, “State”, “Notice owner”, “Urgency”, “Safety adjacent”, “Harm correction”, “Expiry”, “Correction event”, “Acting operator”, “Seat”, “Your reason”, “Reason to be recorded”, “Yes”, “No”, “None recorded”. These label the existing server values. F2 prevents approving the truth of the current “Reason to be recorded” presentation for contradictory responses.
- **Routine attribution text:** “Acting as {display_name} · reason required”; “Notice approval · notice {notice_id} · card {card_id} · reviewed actor {display_name} ({handle}).” and its “Notice refusal” equivalent. They identify the bound actor/target without claiming delivery, comprehension or an already executed act. They are maker text under review, not newly founder-authored language.
- **Routine pending status:** “The notice approval review is being prepared.”; “The notice refusal review is being prepared.”; “The notice approval request is in progress.”; “The notice refusal request is in progress.” These correspond to pending operations. Attribution supplies their specific subject when retained.
- **Routine recovery/limit wording in principle:** “The refusal review could not be verified. Review it again before confirming.”; “The proposal changed. Return to editing and review it again.”; “The notice action result could not be verified. This attempt will not be repeated here.”; “The operator session could not be verified. Sign in again before acting.”; “A previous request for this notice still needs its recorded outcome checked.” Their meaning changes no approval or recipient authority. The no-repeat claim is bounded to this retained client lifetime; it does not establish durable reconciliation. F1 currently bypasses this unknown-status path for malformed failures and must be cured.
- **Routine result wording only behind qualified receipts:** “Notice approval recorded by {display_name} ({handle}). Approval does not establish delivery.”; “Notice refusal recorded by {display_name} ({handle}).” The implementation binds their actor/act before use; “recorded” does not assert a folded chain event. The inherited generic “the approval was refused ({status})” / “the refusal was refused ({status})” would be factual for admitted validation failures, but **is false precision in the F1 observations** and cannot receive an unconditional truthfulness approval in v3.
- **Routine public-read navigation/result wording:** “Reload case”; “The case read is being refreshed.”; “The case read could not be refreshed.”; “The case read was refreshed.” These describe the case read, not resolution of an uncertain act. Existing read-error fallback and empty-card text remain inherited; the empty claim is suppressed for retained pending/unknown obligations.
- **Inherited consequential refusal/approval meaning stays reserved:** “A refusal ends this notice. It can never be signed or sent afterwards.”; “Nobody is reached.”; the approval audience count and “a to-be-reached count — the audience this signature binds, never a delivery.” In their review panels these refer to **this draft-side refusal or approval**, not the entire platform's other sends. The reviewed server ends the draft and does not send or end its audience obligation. Their reuse does not grant ordinary authority to change that meaning. Removal of “phones will ring” and the timer slogan follows the selected truthful untimed direction, not a promise of a different delivery mechanism.
- **Narrow factual tense cure:** “your reason will be recorded under your name — nothing carries it to the drafter” replaces a preemptive sealing claim. The future tense matches the distinct final step and existing server event; the no-drafter-notification limit is unchanged. I classify that tense precision as routine under the selected boundary, while its underlying authority/consequence remains reserved. F2 still blocks overall acceptance of the accompanying recorded-reason display.

Server-returned body, instruction, refusal and detail values are data rendered as text, not client-authored HTML or new founder-ratified sentences. Their presence is not a delegation to author safety instructions or privacy assurances. A string's classification alone does not excuse a false behavioral use such as F1.

## Required disposition and limits

Preserve this v3 refusal and its captures. Submit a versioned cure for F1/F2, run these unchanged failing probes plus focused cross-runtime reason/error-shape controls, and obtain fresh independent judgments on the new bytes. Passing identity controls and the maker's other tests must not be transferred into acceptance of these failed boundaries.

This assessment is limited to the seven-file CaseRoom client candidate composed with the exact named shared/server contract dependencies. Parent-lifetime memory is not durable reconciliation across full-page navigation, reload or shell unmount. The server outer review remains transient rather than retained historical proof. Full ConsoleShell identity-flow qualification, complete rendered-browser/API integration, real assistive technology, delivery, full oracle and the later comprehensive adversarial pass remain separate acceptance work. The root owns its browser/API fixture; I did not drive it or inherit its results.

No product/canon, Git metadata, protected scanner, vault, parked campaign package, provider, real data, secret, account, infrastructure or reserved act was changed or advanced. This is not a door identity or landing decision.

**Bounded verdict for client v3 and its exact dependencies above: NOT SAFE TO LAND**

Source-location correction, appended after checking numbered frozen source: F1's broad `refusalBody` predicate is at `noticeReview.ts:131–132` (the earlier `:138` reference points to preparation fetch). F2's weak recorded-reason predicate is at `noticeReview.ts:117–119` (the earlier `:123–127` reference points to the subsequent immutable copy); its display is at `CaseRoom.tsx:412–413` (not `:409–410`). The quoted predicates, reproduced behavior, evidence hashes and required cures above are unchanged.

**Bounded verdict remains: NOT SAFE TO LAND**
