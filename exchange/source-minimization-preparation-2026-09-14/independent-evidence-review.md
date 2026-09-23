# Independent source-minimization evidence review — 2026-09-14

**Initial evidence verdict: the capture supports its bounded pre-SQL findings. Final candidate-fidelity verdict is pending the parent's candidate and findings report.** This is T0/off-cliff report-only preparation, not implementation qualification, the later comprehensive adversarial pass or landing approval.

I inspected the named characterization files and the explicitly permitted understanding implementation/test files and canon excerpts. I did not open corpus payloads, protected sources, vault material, parked-package content or prohibited sheet/answer paths; did not recursively search exchange; and ran no provider, network, database, test suite or product code. I wrote only this report. The characterization lists three empty package initializers, but I did not independently open/hash them because they are outside my implementation-file allowlist. Its five listed, permitted implementation-file hashes all match current bytes.

## What the instrument actually observes

`record_step` constructs two INSERT calls: `spine.ai_runs` and `spine.event_staging`. The capture replaces the connection, transaction context and cursor with in-memory objects, records the SQL parameters, and supplies a constant fictional returned run ID. It therefore observes the values prepared for those calls, **not database persistence, transaction atomicity, append-only enforcement, RLS, schema constraints, folding into the proof chain or erasure**. The returned `output` is the original validated claim, separate from the prose-stripped serialized output parameter.

The corrected column-to-parameter mapping matches the current INSERT statements. `output` is positional slot 7; slot 8 is confidence. Splitting the current literal SQL's first column list and using strict zip avoids the earlier erroneous numeric offset. `INSTRUMENT-CORRECTION.md` accurately identifies that offset as a harness mistake rather than a product failure. The old failed invocation itself is not separately reproduced here; the current capture is the corrected observation.

`contracts` and `runs` are imported as current source. Other paths are selected actual function/class definitions compiled from AST, with disclosed injected dependencies. The provider-error branch uses an already-completed fake slot, a no-op wait function and a fake health recorder. Those are sufficient for the particular classification/parameter branch shown, not for timing, liveness, health storage or actual provider behavior.

| Fictional shape | Supported observation | Boundary that must stay explicit |
|---|---|---|
| U4 rationale marker with critical/safety flags | Marker remains in the returned in-memory claim but is absent from the prepared output/event and direct card renderer; typed flags remain | No real-model accuracy or universal special-category detection result |
| U8 group marker | Arbitrary marker accepted in suggested_recipient_groups and retained in prepared output/direct renderer; absent from staged-event payload | Empty affected_entities means this case does not exercise membership or recipient resolution |
| U7 reference markers | duplicate_links and proof_trail_from_intake retain marker in output/direct renderer, absent from staged event | Reference-shaped field names alone do not impose reference grammar |
| U5 card_ref marker | Accepted at record_step and retained in output/direct renderer | Standard pipeline skips U5 before dispatch; this is a dormant/direct-call seam |
| Unexpected output key | Whole output becomes invalid_output abstention, marker absent from prepared output | One extra-key shape, not a semantic privacy classifier |
| Model-supplied failure_kind | Dictionary abstention is refused as invalid_output | Does not cover runner-created Abstained instances |
| Provider error type marker | Selected parser and round code produce transport_error with marker in failure_kind; prepared output retains it | No real provider emitted this value; no wire/timing claim |
| Served-model marker | Direct metadata input reaches ai_runs.model_served and event_staging payload | Not the ai_runs.output body, and not proof of real served-model identity behavior |

## Production reachability and concrete overclaims to avoid

The production `_run_pass` rounds are U1; U2/U3/U4/U5; then U6/U7/U8. `_round_prompts` builds a round from completed prior-round claims. **U7 and U8 are in the final round**, so directly rendering their outputs here does not prove their retained strings are sent to another model in the current standard DAG. U5's schema/record seam exists but `STEPS_WITHOUT_AN_INPUT` skips its model call. Its prompt is still assembled and hashed; skipping the call is not absence of all processing. The capture already discloses both caveats, which a later findings headline must retain.

U7 and U8 have current standard-pipeline output paths. The pipeline's identifier fence checks U3 candidate entity_ref and U8 affected_entities, not U8 suggested_recipient_groups or U7 reference strings. The shown empty entity list therefore does not defeat or bypass the entity-list check; it exercises a different field the check does not govern. This establishes a source-level path to the prepared write, conditional on a model returning that accepted shape. It does not establish a current unauthorized reader or a resulting delivery, which were not exercised or traced beyond the allowed sources.

The existing statement that failure_kind is a closed vocabulary by construction is not enforced by its actual type. It is `str | None` bounded to 64 characters. `anthropic_error_of` stringifies the provider error type; `_await_round` truncates and places it into a runner-created Abstained object; `parse_response` trusts an existing Abstained instance. The model-dictionary refusal is real but does not cover this producer. The capture correctly isolates that distinction. A 64-character bound limits size, not sensitivity.

The served-model path is also distinct from a model-written claim field. `_run_step` carries CallResult.model_served into the slot; `_seal` passes it to record_step; mismatch detection occurs after sealing and records mismatch step names. The direct metadata case therefore exposes a real unfiltered parameter seam, but the capture does not traverse the external provider adapter or establish what a particular provider returns. No provider qualification or metadata allowlist is earned here.

The shared `_withhold_prose` removes named keys recursively. It is not a semantic guarantee that every retained string is non-prose or non-sensitive. Conversely, the positive U4 case shows that the current field-based removal need not delete critical typed safety flags; it does not establish that any future prompt change preserves clinical/access meaning across inputs. Raw validated rationale remains available in the returned Python object. Claims of “no copy anywhere,” “all sensitive text erased,” “all output prose withheld,” or “this prompt prevents permanent copies” would exceed this evidence.

ARCHITECTURE's source-ancestry/read-time shield and ai_runs retention requirements remain separate obligations. A prompt can request more restrained output; these eight fabricated responses do not measure whether a model follows that instruction or whether every durable/exposed surface enforces those requirements. The probe cannot substitute for later typed-output/write-boundary controls or audience/privacy qualification.

Evidence binding: characterize.py `8cc9421f43b1f8b3e06c56304d4a0e62c40e50a1170bd507f12e0b6f73eff606`; characterization.json `9abe12c485fd6c858a6517a0c9e6669e8c27fb5c47a22bc3cda16aa1a30cb186`; INSTRUMENT-CORRECTION.md `179196575f6dbfc9de4ebafc5e56daf03560337db4cd96347680e9373b448b14`.

Status: initial characterization audit complete. Candidate/report fidelity remains pending their exact paths and bytes; no final approval is expressed in this section.

## Candidate and generation-probe review — final report still pending

The parent supplied the exact user-visible selected source-minimization direction and D4 protection/safety choices in this review's messages. I did not consult their protected source. The held prospective full standing instruction is **3903 UTF-8 bytes**, SHA-256 `659baab20e1232e5f68c4d9f2161ed40693a7a999449d8d7b97d7db3c8c00765`; the initially messaged 3705-byte/28da… version is superseded. The replacement fragment alone hashes to `66e8a9745eea9cae7e4f0f88268f9462acd1904815cef927a2eeb9af0ca119d9`.

I independently reconstructed the proposed standing string from the allowed AST literals and fragment and re-derived its size/hash. Exactly one identifier paragraph is replaced. The text before it and the following abstention/answer-format text remain unchanged; all eight step turns and the report block remain unchanged. All ten current active ratification blocks equal their source literals. This is source-text fidelity, not model-response compliance.

The candidate is consistent with the chosen minimization direction: it forbids names/contact details in every string, permits only necessary reported sensitive facts at minimum detail, prefers functional description only when equally informative, and forbids inventing a limitation or converting uncertainty into fact. It explicitly preserves reported condition, relevant child/adult context, timing/uncertainty and required safety/protective classifications. It does not claim privacy enforcement, lawful storage, erasure, a revised output schema or authority for an external act.

The supplied D4 distinctions remain essential limits on that judgment:

- First-person self-harm/overdose: minimal content must preserve the meaning needed for protected handling and the authorized immediate safety handoff. The candidate does not switch off the shield or alter that handoff, but it also does not implement its destination or timing protocol.
- Child safeguarding: retaining child/adult context, reported conduct and uncertainty supports the chosen emergency/protected-follow-through direction. The fragment does not establish a staffed destination or qualified minimum-content handoff.
- Adult historical assault: retaining timing and refusing to infer present safety supports the distinction from an immediate threat. The new distinct protected urgent-support route remains a separate substantive amendment; leaving step/route code unchanged is not implementation of that choice.
- Entrapment: forbidding an invented limitation or inferred safe departure avoids one minimization-induced downgrade. This fragment does not itself encode or validate all four chosen CRITICAL dispositions, and supplies no authority to broadcast or make a new autonomous emergency call.

The reference-purpose sentence is aligned with the existing U3/U7 reference-copy instructions and their empty/null behavior. It must be read together with the identifier ban, not as permission to put an excluded personal detail into a supplied-reference field. It is still model instruction; the shown free-string output contracts remain unchanged.

The generation probe is correctly scoped. Its AST extractor now handles both Assign and AnnAssign, which is required for annotated STEP_TURNS. It executes only the selected existing legacy-generation helper over synthetic turn-only Prompt objects. That helper replaces U4/U6 user-turn bytes and retains the system string. I independently re-derived all eight recorded baseline/changed hash pairs using the inspected pair tag and UTF-8 length framing. All eight differ with the new standing instruction. This establishes that the present helper does not restore an old standing generation; it does not inspect any corpus recording or qualify its responses. Historical reconstruction must preserve the actual prior system and user generation rather than rewrite recorded fingerprints, but no transcript or succession implementation is changed here.

All three permitted direct-source hashes in prompt-generation.json match current bytes. The second correction in INSTRUMENT-CORRECTION.md describes the omitted AnnAssign extractor and is coherent with the current source. That document has since been appended, so its earlier digest above identifies the first audit's version rather than falsely claiming the appendix existed then.

Status: candidate structure and generation capture checked; the final findings report and its claimed scope remain to be reviewed before the final fidelity verdict.

## Final bounded fidelity verdict — 2026-09-14

**ACCEPT FOR REVIEW OF THE PROPOSED WORDING.** No blocking fidelity issue was found in the held candidate, corrected offline captures or final README within this preparation's scope. This is neither ratification nor an assertion that source minimization, storage privacy, D4 routing, model behavior or the full platform is implemented or qualified. It is not landing approval or the later comprehensive adversarial verdict.

The README accurately distinguishes prepared SQL arguments from persistence; raw validated claims from omitted serialized prose; final-round/direct renderer seams from later production model consumption; dormant U5 from a current producer; and simulated provider-shaped metadata from observed provider behavior. Its source-minimization proposal is faithful to the supplied selected direction. The D4 table preserves necessary reported context and makes safety/destination/new-generation checks future obligations rather than claiming the four policies are already enacted.

Its enforcement recommendation is sound as an engineering direction: retained references need validation against the actual supplied tenant-scoped set; descriptive group hints cannot become safe solely by being named a group; external metadata needs a reviewed bounded vocabulary rather than an arbitrary string-length bound. These are proposed controls, not existing guarantees or newly approved vocabulary. The insistence on honest output/omission provenance prevents a privacy rewrite from masquerading as the original model response. Storage lineage/access/retention, prompt commitment and the missing prose home remain separate obligations; the README correctly states that coverage by the parked package was not inspected and is unknown.

The generation recommendation also matches the measured dependency. An amended common system string changes prompt identity for every step. Restoring only superseded U4/U6 user turns cannot reconstruct that earlier full generation. Preserving a whole prior standing block, unambiguous generation selection and unchanged actual transcript fingerprints is appropriate; no corpus was opened, rehashed, admitted or requalified here. Ten active blocks and their byte equality remain current-source facts, not a claim that the proposal has been installed.

Two limited README statements are not independent findings of this review. Migration 0007 was outside my exact source allowlist, so I did not independently verify the cited line; the README labels it a source declaration, not a live immutability test. I also did not inspect the earlier off-tree draft or the other reviewer's alternative. Their historical comparison and the status of external decision/resource questions remain the parent's provenance. They do not change the candidate/capture verdict and do not justify expanding this review into prohibited sources.

Final reviewed artifact hashes:

| Artifact | SHA-256 |
|---|---|
| README.md | `d1ee49b18dc592dae83bd730c3a7c3c63f954b1ad18e19e6d4bc7fb90d680ea8` |
| standing-minimization-candidate.txt | `66e8a9745eea9cae7e4f0f88268f9462acd1904815cef927a2eeb9af0ca119d9` |
| characterize.py | `8cc9421f43b1f8b3e06c56304d4a0e62c40e50a1170bd507f12e0b6f73eff606` |
| characterization.json | `9abe12c485fd6c858a6517a0c9e6669e8c27fb5c47a22bc3cda16aa1a30cb186` |
| prompt_generation.py | `e124009d4460fe27d013205791e63c7e65367baeb761e183f10353f63f26269c` |
| prompt-generation.json | `ad31f2bc11d2171ab692e102bed3f980eff47b993a1aa260857a2d97697253f5` |
| INSTRUMENT-CORRECTION.md, including second correction | `7d153aafb903216eeb2cf2891e1e1bbf3eabacd17a7b0660de435cfe896e2a0e` |

The reconstructed full candidate remains 3903 UTF-8 bytes / `659baab20e1232e5f68c4d9f2161ed40693a7a999449d8d7b97d7db3c8c00765`. The permitted source hashes in both captures were rechecked and still match. Findings apply to those bytes; a later wording or source change requires a corresponding review.

Recorded stop: independent R4 evidence and candidate-fidelity review complete. Only this exchange report was written; all prohibited reads, runtime actions, product/canon/guard edits and parked-package work remained outside the review.
