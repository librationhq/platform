# Prompt-estimate correction — independent review

## 0. Disposition, role and scope

B is different checker of D's two proposals. T0/off-cliff, exchange-only review under founder219/220; requested GPT-6.1 Sol High, served model/effort telemetry unavailable. Start2026-10-02 02:02:42 UTC. Main product/canon basis f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. My authored CP/HON/LED/ACT work is not accepted by this different-author review.

A's type-aware numeric measurement is supported. B's separate output guard is supported. Their composed executable delta is supported as a finite proposal, not implemented behavior. The original worker-marker wording is corrected by D's exact append-only erratum, independently checked below. A+B+that erratum is SAFE as a bounded static proposal, with the finite mandatory witness-plan/citation corrections below. It is not implemented or measured. No unresolved public source blocker prevents this static judgment; runtime/landing and full cost acceptance remain unproved.

Review brief3393 bytes SHA256 a3d5f6ec05a67fc244f714be65b11f4c663d5ec5b3e5d7008821cff23018d7f4; maker brief4088 bytes SHA256 0846e65b64f17094ab85feff4d833ce37150577caf3c033a31d0215f8e91e2b2; both read completely subject to whole-line excluded-source output discipline. Complete original proposal22736 bytes SHA256 651329b92d25ec7371c24626727b9621dfc359dadd10b2b5417c68cabdefc46f, A patch5436 bytes SHA256 c9e1ecdc6611574ed00b5c5b9fef35da5baa2efb768ebf848f1d8d14a7c11ec9, maker final1469 bytes SHA256 5a376eebaf02f39a7cb43aa691d1c53e0c35c737f5d9589a30758b9369c7b3d read in full; all match dispatch.

## 1. Exact source and authority manifest

| Ref | Exact current public source | Read selectors | Bytes / SHA256 |
|---|---|---|---|
| S1 | origin/main:packages/spine/understand/pipeline.py | 1–100;260–400;1715–1840;1883–1920 | 116075 / cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2 |
| S2 | origin/main:packages/spine/understand/runs.py | 95–160;552–561;670–681;691–707 | 38195 / 1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac |
| S3 | origin/main:packages/spine/understand/prompts.py | 690–713 | 41007 / de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e |
| A1 | current C/exchange/PRESUMED_RULINGS.md | PR2392296–2305 | captured665462 / 5257c9476200b2ec47f9823d006ad926d8064260ab7c1eca1f43e91a7c880a7b |
| A2 | P/briefs/CODEX-PROMPT-ESTIMATE-CORRECTION-PROPOSAL-BRIEF-2026-10-02.md | complete | 4088 / 0846e65b64f17094ab85feff4d833ce37150577caf3c033a31d0215f8e91e2b2 |
| A3 | P/briefs/CODEX-PROMPT-ESTIMATE-INDEPENDENT-REVIEW-BRIEF-2026-10-02.md | complete | 3393 / a3d5f6ec05a67fc244f714be65b11f4c663d5ec5b3e5d7008821cff23018d7f4 |

C and P have their dispatched meanings. Source digests cover exact full blobs; semantic content inspection stays within the admitted spans. Opaque surrounding bytes were retained for permitted in-memory diff reconstruction, not used for wider source discovery. No provider-module content was read. Historical provider words inside the admitted public runs/pipeline excerpts do not select a current service.

PR239:2298 records the tuple defect;2300 assigns type-aware measurement, estimated-versus-observed honesty, missing/partial-usage controls and structural separation;2302 retains the finite producer/request/attempt/exposure prerequisite;2304 keeps the unqualified road and forbids runtime/fire/status promotion. D094/D137 selection is supplied by the governing brief; I made no new model decision or source search.

## 2. A: supported exact arithmetic and preserved boundaries

S2:95–130 defines Prompt as a two-field NamedTuple. S3:712–713 returns Prompt(system=STANDING_INSTRUCTION,user=...). S1:319–320 sets the worker marker then assigns len(prompt). Thus the original Prompt path measures2 fields, giving max(1,2//4)=1 when its later missing-input fallback is taken.

A replaces only that numeric assignment with:

    len(prompt.system) + len(prompt.user) if isinstance(prompt, Prompt) else len(prompt)

It measures Python Unicode code points, preserves bare-string length and minimum1, and adds two integers without combining system/user request text. It introduces no import: Prompt is already imported at S1:68. The proposal's citation67 is an off-by-one report locator;67 imports chars_in_events.

Independent inert AST comparison of the admitted _run_step excerpts found four top-level statements before/after. Only body statement1, the prompt_chars assignment, changes; all other body AST, including the one call(step,prompt,on_progress), is identical. _spawn/_run_step annotation changes reflect str|Prompt under existing future annotations. _seal, record_step forwarding, ratified prompt text, dispatch order, response/error/progress behavior and hash call sites are unchanged by the proposal.

S1:1912–1919 forwards built[step], counts and the single estimate flag to record_step. S2:677–681 inserts prompt_hash(prompt), counts and flag. This proves unchanged source forwarding, not a DB execution or immutable-row witness. Pair framing remains outside this patch; known bare/pair hash limitations in S2:133–160 are preserved.

Independent literal arithmetic:2000→500;3800→950;4200→1050;900→225;20→5;12→3;0→1. The non-ASCII specimens have20 code points/64UTF8bytes and12 code points/18UTF8bytes, respectively. These are data arithmetic, not candidate-function tests. Root's already measured fictional specimen2608+2295=4903 code points/4931UTF8bytes yields1225 by this heuristic versus original1; I did not reread or reproduce its context. Neither number is actual provider tokens, a maximum or a charge.

## 3. B: independently supported known-output preservation

Original S1:1816–1822 reads tin/tout separately, enters fallback when dispatched and tin is None, estimates input and unconditionally overwrites tout. Example observed tin=None/tout29/out_chars0 therefore becomes estimated output0 under original+A. That overwrites a known supplied count.

B is exactly the separate guard:

    if tout is None:
        tout = slot.out_chars // 4

It is the551-byte supplemental diff in proposal:143–156, SHA25631099075b7ac3274bb6c8d7931d17eb05421cda5064972f6adaf9087b114e668. The primary sibling patch contains A only; A's correct sizing does not cure B.

| Fixed slot values at the separate reads | A alone | A+B | Flag |
|---|---|---|---|
| tinNone,toutNone,prompt_chars2000,out_chars0 | 500/0 | 500/0 | true |
| tinNone,tout29,prompt_chars2000,out_chars0 | 500/0: loses known29 | 500/29 | true |
| tinNone,tout29,prompt_chars2000,out_chars28 | 500/7: overwrites known29 | 500/29 | true |
| tinNone,tout0,prompt_chars2000,out_chars28 | 500/7: overwrites known zero | 500/0 | true |
| tin317,tout29 | 317/29 | 317/29 | false |
| tin0,tout0 | 0/0 | 0/0 | false |
| tin317,toutNone | 317/NULL | 317/NULL | false |
| no slot | NULL/NULL | NULL/NULL | false |

These are exact static branch consequences, not observations. A+B preserves known supplied output under missing input and known zero as distinct from missing. It leaves known-input/missing-output incomplete without adding an output-only estimator. A+B still does not certify arbitrary supplied CallResult counts as invoices.

## 4. Exact in-memory reconstruction evidence

Strict standard-library unified-diff parsing matched all deletion/context bytes and all declared hunk counts. No git apply, source write, module import or candidate execution occurred.

| Image or diff | Bytes | SHA256 |
|---|---:|---|
| A primary diff | 5436 | c9e1ecdc6611574ed00b5c5b9fef35da5baa2efb768ebf848f1d8d14a7c11ec9 |
| B supplemental diff | 551 | 31099075b7ac3274bb6c8d7931d17eb05421cda5064972f6adaf9087b114e668 |
| Original main pipeline | 116075 | cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2 |
| A image, memory only | 115401 | 23ff38d39270ab9c5322c792dbf70f696bf8b64d22023c2b78e7794dad506030 |
| A+B image, memory only | 115438 | a8d7a2252f2e60528c659506842e845fc10504090b95c8224d509d759799349e |

A hunks old291/19→new291/19;315/9→315/11;1784/35→1786/22. B against A1807/7→1807/8. A diff bytes equal the report's exact fenced A diff. Accounting executable AST is unchanged by A; B preserves its condition/input estimate/flag/seal and nests only the existing output estimate beneath tout-is-None. All generated source images remained in memory. No proposed image has landed or been executed.

## 5. Finite findings and exact cures

### PE-F1 — P1: dispatch marker overclaims injected callable invocation

S1:319 sets dispatched before character accounting320 and before call(...)329. That marker alone proves the worker reached that line. A scheduler pause or character-accounting failure before329 can leave marker=true without injected callable invocation. It proves neither request transport/provider acceptance nor usage/payment.

Affected original phrases:

- Proposal:53–54 / primary patch:15–16: prompt_chars counts supplied turn text “at callable entry”.
- Proposal:108–109 / primary patch:70–71: “The dispatch marker proves callable entry”.
- Proposal:190, PE13 expected observation: “Marker proves entry only”, without naming worker versus injected callable.
- Proposal:16's “enters the callable path” should be made explicitly the _run_step worker entry.

Required exact meaning: prompt_chars counts supplied text after step-worker entry and before the injected call; dispatched proves the worker reached its marker line, not that call(...) ran. Where PE13's fake actually runs and raises, an independent callable spy establishes that invocation; the marker does not. Preserve the explicit provider/billing/payment disclaimers. D/root acknowledged this finding; original bytes remain history. The fully verified W1–W5 erratum in section8 cures this finding at proposal-text level.

### PE-F2 — P2: bind exact common Prompt for controls expecting tin500

PE09/10/13/14 use fixed expected tin500 without repeating the2000-code-point Prompt. PE07's “long Prompt” also references500/0 as the unwanted substitution. This is a finite mandatory witness-plan correction, not an open source/policy blocker. Add exactly before the control table: “Unless a row explicitly declares a different prompt, PE07 and PE09–PE17 use Prompt(system='S'*1200,user='u'*800), exactly2000 Python Unicode code points. Any expectation of tin500 requires the worker to have completed that prompt sizing before the selected seal; reported known input/output still take precedence. A marker alone does not prove sizing or injected invocation.” PE01 remains that same explicit stimulus, and PE02/03/04/05/06 retain their own declared inputs. PE02's second stimulus is supplied exactly in proposal:224 as system3000/user1200→4200/1050. Existing numeric expectations are supported; no runtime result follows from an implied fixture.

### PE-F3 — P2: PE15 must identify the failure deadline

PE15 says interruption/deadline reached and “failed step remains failed”. S1:1744–1759 explicitly handles the card-landing deadline by landing then re-awaiting the same slots, not automatically failing them. This is a finite mandatory witness-plan correction, not a new founder choice or missing public source blocker. Replace the PE15 row exactly with:

    |PE15|Dispatched step reaches its actual existing hard-timeout abstention after completing default Prompt sizing, with no reported input/output usage|Actual matching hard-timeout abstention and accounting/seal path|tin500,tout0,estimatedtrue; preserve the actual abstention/cause and failed outcome. A card-landing deadline alone is not this stimulus and does not establish step failure. No cancellation, billing finality or successful operation claimed.|

The future witness binds the actual existing configured hard-timeout seam; this review chooses no new duration. Add exactly after the row: “A separate card-landing-deadline-only observation follows main1744–1759: land the card, then re-await the same active slots. It must retain whatever truthful later success/failure and known/missing usage actually occurs; reaching that deadline alone is not step failure.” This refines the existing PE15 scope; it is not a claim that an eighteenth control ran. This does not require new provider access or changed production timing.

### PE-F4 — P3: import locator

Proposal:24 says Prompt imported67. Current S1 imports it68. Finite mandatory citation correction: replace that sentence with “No new import: Prompt is already imported at pipeline68.” There is no missing import or required new dependency.

## 6. Seventeen-control disposition

All PE01–PE17 IDs are present exactly once. Each remains future evidence. No setup/import failure counts as behavioral RED; no copied size helper substitutes for actual module/seal forwarding.

| Control | Independent assessment |
|---|---|
| PE01 | Meaningful current-bug negative and corrected arithmetic positive:2000→500 versus tuple1. Real _run_step/accounting/seal seam must execute later. |
| PE02 | Meaningful both-turn contribution; fixed system3000/user800 and3000/user1200 give950/1050. Same Prompt object/fields must reach the injected callable. |
| PE03 | Bare900/empty compatibility225/1; no new system turn/hash rewrite. |
| PE04 | Declared code-point unit20/64bytes→5; byte16 is a wrong implementation of this heuristic. |
| PE05 | Combining-code-point preservation12/18bytes→3; normalization/grapheme substitution must fail. |
| PE06 | Both halves empty→minimum1 only; no acceptance/payment claim. |
| PE07 | Known317/29 retained; independently bind the “long Prompt” stimulus; supplied usage overrides heuristics. |
| PE08 | Known0/0 retained, false flag; missing differs from zero. |
| PE09 | Independent B defect: A loses29; A+B preserves29 with estimated input. Bind the2000-character stimulus explicitly. |
| PE10 | Independent B defect under conflicting out_chars28: retain29 rather than7. Bind stimulus. |
| PE11 | Honest remaining317/NULL,false behavior; cannot claim complete output usage. |
| PE12 | Real health refusal and thread-start RuntimeError paths leave no pending dispatched slot; NULL usage/latency/refusal remain truthful. No thread/runtime exercised here. |
| PE13 | Real fake-call raise can establish invocation only through its spy; marker alone is worker progress. Bind stimulus and corrected wording. |
| PE14 | Real StreamTruncated shape and chars_in_events seam must be separately bound before execution; future retained28→7, no provider-module inspection here. |
| PE15 | Failure expectation only for explicitly named hard/progress interruption; card-landing deadline alone does not prove failure. |
| PE16 | Meaningful real forwarding/hashing/served-model/outcome preservation; recording spy proves forwarding, not DB insertion/immutability. |
| PE17 | Meaningful disclosure/control of separately read late-slot uncertainty; does not establish atomicity or final billing. |

The controls detect the actual tuple and known-output defects, preserve supplied usage and zero, and distinguish code points/bytes/graphemes. Their actual fixed stimulus/seam/result evidence and independent execution verdict remain owed. These minor finite precision cures cannot be replaced by calling the unrun schedule a passing suite.

## 7. Limits and remaining landing work

Known-input/missing-output remains NULL/false. One row-level true flag means at least one heuristic was created; it cannot identify which column is estimated. False means this branch created no heuristic, not complete/final/coherent usage. Slot token/character fields can change during separate reads. A worker paused after its marker but before sizing/call can expose the initialized character counter; neither A nor B supplies an invocation receipt or atomic snapshot.

Completed/bare-output calls lacking usage may retain output heuristic0 because out_chars records truncation text, not every completed answer. That is a flagged estimate/unknown exposure, not measured zero billing. Unseen reasoning, discarded abort frames, service-specific billed categories, attempts/retries/re-execution, request caps, reservation and unresolved liability remain outside this correction. The seven-call injection seam is not a proven bound on requests inside an arbitrary supplied callable.

T0 applies this review only. The future patch is nontrivial production accounting logic; the accountable hand still owes its actual E2.1 cliff/tier declaration before editing, permitted dispatch/landing basis, implementation by its maker, independent real-seam witness data/tests, preserved legacy/outcome/hash/known-usage evidence, meaningful baseline failure and corrected positives, actual oracle and different checker signature. Only pipeline.py is the proposed product path; no automatic sealed-file/schema permission is inferred. Root's R220 product-dispatch posture and existing source holds remain.

A/B cannot satisfy Q22, measure expected full graded-fire cost, prove a numeric maximum, authorize paid work or free unresolved liability. No new provider/model selection or founder question is created here. Future source/runtime evidence remains separate from this static proposal review.

## 8. Wording erratum checkpoint

Read complete P/investigations/CODEX-PROMPT-ESTIMATE-WORDING-ERRATUM-2026-10-02.md:11818 bytes, SHA2561507adaf2279f6be763c40bbcb4115ed870c93f92e3953fe26d8362efcfaaf1e,204 lines. Its exact W1/W2/W3 comment replacements and W4/W5 prose/control replacements distinguish worker-marker reach, completed sizing and independently witnessed injected invocation.

Its embedded composed diff is5926 bytes, SHA256a46ed7ddd4e606bb754a72650058e037e460169d134d6596a09ad216cc546a3d, independently verified. Strict reconstruction against pinned original matched all hunks:291/19→291/19;315/9→315/11;1784/41→1786/30. The composed source exists ONLY in memory:115514 bytes SHA25673cbb5a8b51129567c766fd694e827a3999df9b1f5d48ec6337bad5f5a1230c9.

The exact composed image equals A+B with only the literal W1/W2/W3 replacements, and all nonblank/non-comment code lines equal A+B. There is no hidden additional executable delta. W4 explicitly states319-before320-before329; W5 uses an independent callable spy rather than the marker to establish invocation. The rewritten comments deny provider acceptance/billing/payment proof. PE-F1 is CURED at specification/text level by this separate erratum; original misleading bytes remain preserved history, not the composed recommendation.

PE-F2/PE-F3/PE-F4 remain finite mandatory wording/citation changes given literally in section5. Their absence prevents calling the original seventeen-row witness schedule fully precise, but does not invalidate the independently supported A/B code mechanism or require broader source access. Root may record qualified preparation and direct the maker to carry these exact corrections into the later frozen schedule. No runtime/control result or product acceptance is supplied here.

## 9. Closure

Only the named new review report is written. Original proposals, product and prior artifacts remain unchanged. No provider/router/held SQL/private/vault/account/config/Reading52 excluded content, corpus narrative/census, DB/container/network/API/socket/paid/install/source execution/import/test, commit/push or new agent. All displayed source text passed explicit phone/whole-line redaction; no fictional contact literals emitted. No guard refusal or candidate run. Parsed source snippets and arithmetic/diff checks are inert metadata evidence, never executed behavior.

Final source/diff checkpoint2026-10-02 02:14:36 UTC. Independent static verdict: A supported; B separately supported; exact A+B+W1–W5 composition supported; finite PE-F2/F3/F4 schedule/citation corrections mandatory before the frozen witness protocol is used; implementation, real-seam execution, whole-cost/Q22 and landing remain unproved. Stop for root preservation and actual implementation decisions; no next firing armed.
