# Independent input contract review — 14 September 2026

**T0, off-cliff, report-only. Reviewer: `approval_code_review_one`.** I authored neither the candidate nor its characterization probe. I inspected the complete candidate, the named public source seams, and the exact prior entry, U1/U4, context-header and minimization candidates. I wrote only this report.

**Verdict: ACCEPT for unratified preparation scope, after the material correction recorded below.** I found no remaining preparation-blocking flaw in the final text. This accepts a coherent proposed boundary; it does not qualify an implementation, authorize model processing, ratify prompt/safeguard changes, settle the combined R3 amendment, or grant landing/activation permission. Ordinary comparator, serializer and schema implementation choices do not require a new founder policy question merely because they need engineering work.

## Exact basis

The final `INPUT-CONTRACT-CANDIDATE.md` SHA-256 is **`ddfa80b83b4f4df68b759106a0361ac3c8961a4d382f245008f18510a669cbd6`**. I independently measured it and verified that the original candidate bytes, SHA-256 `c774cfc6c58d92f59a738dce0de0baf2b73fc7c8d7462df9ba56cf8eff9eddd8`, remain intact before the appended correction.

Exact compatibility artifacts, with paths relative to the repository root:

| Artifact | SHA-256 |
|---|---|
| `exchange/intake-decision-preparation-2026-09-14/ENTRY-CONTRACT-CANDIDATE.md` | `158df7b12c84d77ead08edc1ee0de2ba830eacd90f014552b8f538cd9911f925` |
| `exchange/intake-decision-preparation-2026-09-14/U1-TURN-CANDIDATE.txt` | `0fb946ecd7b27536549e2256b1a1631dda38bb7f67ae17a0afb3824a6dc19dae` |
| `exchange/intake-decision-preparation-2026-09-14/U4-TURN-CANDIDATE.txt` | `c1036ae27a6e8b8bac2cc9bc281d20eddd36729556ec04888a853bcadab37548` |
| `exchange/intake-decision-preparation-2026-09-14/U1-CONTEXT-HEADER-CANDIDATE.txt` | `df52e0161f689d7d846d35830a172deba9c03000ca43e0155e52c7c258a4b35a` |
| `exchange/source-minimization-preparation-2026-09-14/standing-minimization-candidate.txt` | `66e8a9745eea9cae7e4f0f88268f9462acd1904815cef927a2eeb9af0ca119d9` |

I read only the permitted source material relevant to this review: `understand/prompts.py`, `contracts.py`, `runs.py`, `replay.py`, the relevant `pipeline.py` and `worker.py` functions, and the applicable extraction/archive sections of `PROMPTS_RATIFICATION.md` and `tests/test_prompts.py`, plus the explicitly named packet and prior candidates. No protected/vault/corpus/transcript content, recursive exchange search, real service, provider, database or parked package was used.

## Material finding and correction

**P1 — A pre-dispatch permission check did not order the disclosure against revocation.** Original §4 ordered result-use validation with relevant revisions/revocations, but required only a prior check before dispatch. A conforming implementation could read and validate a protected snapshot, lose its source or purpose permission, then transmit its bytes. Rejecting the later model result would not undo that disclosure. A generic ability to read an authorized human assessment also does not by itself authorize sending it to a particular provider for this processing purpose.

I reported this before finalizing. The appended correction now requires the actual dispatch transition and final source/purpose/qualification decision to share enforceable ordering with the relevant invalidators. A stale precheck or queued snapshot is not a reusable send permit. An invalidation that wins prevents the new disclosure; an already-started call retains its honest attempt/outcome, cancellation where supported, and separate result-use restrictions. It expressly requires distinct permission for protected-source reading and the approved model-input purpose/provider/data flow. It also refuses to treat a revision, lease, outbox, intent, or permission receipt as proof of the guarantee or of bytes sent.

**Resolved at specification level.** Demonstrating the actual dispatch/invalidation ordering without a database transaction held across the provider call remains required implementation and qualification work. The correction adds no new permission, vendor, store or policy exception.

## Assessment of the final contract

**Input identity and ancestry are coherent.** One finite validated snapshot supplies the trusted entry decision and associated pass. Content and metadata require real source versions, not bare report IDs or timestamps. Prompt rendering and per-step references derive from the same value, and references distinguish available sources from those actually rendered. Prior claims retain their producing run, generation, output version and person-bearing ancestry; public recipe IDs do not stand in for that ancestry. A later correction creates reassessment rather than mutating the earlier pass. Exact reconstruction is expressly limited by lawful source availability and erasure.

The current source supports why this work is needed: `worker._pending_cards` captures report references; `prompts.prompts_for` independently calls `_reports` for each step; and `pipeline._seal` explicitly supplies the original `input_refs` as `source_refs`. It adds the taxonomy reference to U2's input list, while the source ancestry remains the original report list. The helper also discards the returned run ID when returning the claim, so the proposed prior-run linkage requires a concrete pipeline change. These are actual seams to address, not evidence that the new snapshot contract already exists.

**The proposed linkage does not mint facts or action authority.** The closed root/object shapes, local report/person/event/basis/cue labels, protected source-version/span bindings, and validated same-snapshot references give the new context an explicit relationship to the REPORT blocks. Associations come from the trusted snapshot, not model prose, report-shaped instructions, or a client-selected source kind. Cross-report co-reference needs a recorded basis. Unknown, conflicting, unassessed and incomplete states cannot establish the narrow past-event exclusion. Independent emergency grounds and unlinked cues remain in the trusted decision even when the normalized object has no corresponding identified person/event.

The aggregate U1 `support_need` remains a claim, not a per-person assignment, recipient decision or proof that no other need exists. The trusted consumer still applies the entry predicate to the actual linked subjects/events, with scoped human assessment for an apparent but unlocalized need. I found no new exception for ambiguous or otherwise nonqualifying reports, no replacement of the immediate emergency duty, and no conflation of support, priority, guidance or handoff authority.

**Framing and determinism are sufficiently explicit for preparation, without claiming a finished serializer.** The added `REPORT SOURCE` frame is applied to every step containing reports; its label is structurally validated rather than parsed back from report prose. The proposed U1 header expressly extends the prior header and confines the normalized block to U1. Existing report rendering, prior-round visibility and claim-prose withholding remain separate specified components. Root keys, enum values, reference resolution, ordering, locator units and overflow behavior are declared. The concrete comparator/locator encoding and finite resource profile are explicitly left to implementation and verification; sorted JSON keys alone are not claimed to solve array ordering or semantic co-reference.

The mechanism has a bounded purpose: prevent mixed inputs and preserve accountable subject/event linkage. I found no gratuitous generic narrative store, identity system, new vendor, or second action-authority subsystem. Simpler concrete representations remain possible if they satisfy the same identity, linkage, privacy and historical semantics.

**Privacy and failure ceilings are honest after the correction.** Local labels are not names or verified identities. The normalized block excludes free-form instructions, raw spans and a second narrative. Protected source locators and identity tie-breaks stay out of model JSON. Person-bearing ancestry must remain protected; unsupported sources cannot masquerade as `report:` references to satisfy the existing reader. Neither public static digests nor the existing guessable dynamic prompt digest are presented as a privacy cure. The parked storage work is explicitly a dependency. This report does not independently establish any actual source-purpose/provider grant or current protected-reader sufficiency.

Bounded or unavailable input cannot become a silent prefix-based negative assessment. A failure before a call is a local, honestly unattempted failure; invalidation after dispatch cannot erase the call, response or usage. Absent, stale, declined or negative model claims retain the independent emergency and support duties. Input preparation cannot force a questionnaire or delay independent help.

**Whole-generation and legacy behavior are coherent.** Identity covers the complete system instruction, all eight turns, report/frame/context rendering, prior-claim withholding, output/abstention schemas and linked consumer/profile rules. That correctly includes the R4 system change on steps whose own turn text is unchanged. The candidate does not counterfeit a final qualified digest or reinterpret old answers under a new live schema.

I independently verified that the active ratification extraction has ten positional `text` blocks, and that each historical U4/U6 helper currently expects exactly one superseded block. A further U4 amendment therefore needs explicit generation selection. Current replay checks prompt fingerprints and delegates to the current pipeline; that alone is not a historical schema resolver or new-model qualification. The candidate correctly requires generation-aware historical recipes/schemas, preserved old recordings, and new evidence for new-generation qualification. It also accurately notes that current `category_hint` defaults to `None`; adding required `support_need` must not silently rewrite that separate historical behavior. Existing model-declinable abstention remains distinct from runner-owned failure.

## Probe review and limits

I read `characterize_current_inputs.py` (SHA-256 `a83ecbb87a540ee394fc4da4585df388acf9a61a7c5fc5dfe88b3ae9594d535b`) and `characterization.json` (SHA-256 `d91bccfd61945fc2e342b49580aa0842f496f0e5cd3c50fcab11d0b497aa26c3`). All five declared source hashes independently matched the exact permitted files. I did **not** execute the probe, its writer/capture command, broad tests, a pipeline, a database or a provider.

The probe's three retained scripted schedules are consistent with the selected actual source bodies: stable U1 bytes repeat; changed verification metadata changes the prompt and digest; and a synthetic added report appears in a later rendering while the direct record call receives the original references. The U1 claim is supplied fixture data, and that direct call uses `record_step`'s supplied-input fallback. The actual pipeline's explicit original ancestry is independently visible in source, rather than established by that direct call.

The changed metadata and second report are scripted mutations. The current worker comment says its live writer does not produce multi-report cards, and this finite review did not audit every writer. These observations establish neither a current production incident nor an actual privacy disclosure, and they do not show a hash failure. The final candidate preserves those limits.

## Work still owed

Before implementation or qualification claims, the actual change must supply versioned source and prior-run identities; concrete protected readers and purpose/dispatch checks; complete referential and association validation; deterministic comparator/locator encoding; finite measured input/model bounds; historical recipe/schema resolution; and coupled entry/queue/pipeline/consumer cutover through the reserved acts. Tests must exercise real input addition/correction/movement, source or purpose withdrawal before dispatch and result use, late responses, equal-time/equal-span/multi-source ties, ambiguous co-reference, retained emergency grounds, erased sources, complete decline, and schema-generation mismatch. A prepared fixture or hash match cannot substitute for these behaviors.

**Recorded stop:** this bounded independent preparation review is complete for the exact final candidate hash. No additional founder question is required to finish this review or to choose ordinary serializer details. Existing reserved amendments, real protected-processing authority, model/profile qualification and full-flow acceptance remain separate and unfinished.
