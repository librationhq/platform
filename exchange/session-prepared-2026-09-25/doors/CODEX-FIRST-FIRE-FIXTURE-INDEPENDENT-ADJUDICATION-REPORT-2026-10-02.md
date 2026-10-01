# Independent first-fire fixture adjudication

**Verdict:** accept B’s literal report for a narrow fictional access-issue rehearsal. **Refuse the proposed metadata and complete run-context admission as currently bound.** Neither the fixture nor its 292-byte rendering is ready to support a paid command.

I authored neither B’s fixture nor the two mandatory reports. This was a T0/off-cliff, report-only static review. GPT-6.1 Sol High was requested; served-model and effort telemetry were not exposed.

## 1. Exact fixture and metadata verdicts

| Item | Independent result | Consequence / smallest cure |
|---|---|---|
| `FF-R143-ACCESS-01` literal text | **ACCEPTED for the limited rehearsal.** UTF-8, final LF: **150 bytes**, SHA256 `4b23918cfdb28f97462d655a65869479967a5474d9fc91b32add707ab174e177`. | Preserve the reporter’s exact words. This accepts fictional input, not expected answers, corpus qualification or a complete context. |
| Declared rendering | **Arithmetic VERIFIED:** **292 bytes**, SHA256 `c9ef753c9af69b5e9111497acc358816d2b78d3d647b13870549e8fc9786f5f7`. The final LF produces the additional indented blank line. | This verifies the proposed renderer output only. It does not establish that admitted future rows produce those bytes. |
| Channel `web` | **REFUSED as proposed.** `corpus_harness.py:290–296` identifies the source-channel vocabulary: `member_web`, `operator_console`, `coordinator_relay`, `campus_email`, `outage_page`, `perception_self_report`, `member_sms`. `web` is absent. The case validator rejects channels outside that vocabulary. | A different maker must bind the intended fictional ingress to an existing lawful source-channel value and its actual row-writing path. Recompute and independently check the resulting rendering. Do not silently alias `web`. |
| Verification `unverified` | **UNBOUND; not declared schema-invalid here.** The renderer prints its argument, and the row reader uses stored `verification_tier`. However, the inspected `seat_the_case` path writes **`authenticated_member`** literally, not the proposed `unverified` (`corpus_harness.py:2516–2522`). | Identify the intended row-writing path and exact public schema authority. Either that path must lawfully preserve the selected tier, or the proposal must disclose its actual tier. Do not describe this helper as producing the proposed block. |
| Received timestamp | **ADMISSIBLE as explicitly fictional metadata**, not an observed receipt. The renderer formats to whole UTC seconds. | Bind the future stored value and its purpose. Preserve the distinction between a frozen fictional timestamp and actual process/usage observation times. |
| One report | **ADMISSIBLE intended scope; not observed state.** `_reports` renders every tenant-scoped report attached to the card, ordered by `received_at, report_id`. | Establish exactly one intended report in the future fixture context. The text proposal cannot prove row cardinality. |
| Reader locator | **Correction required.** The relevant `_reports` reader is **`prompts.py:716–760`**, with its SELECT at **754–759**. | Correct the brief/report’s `pipeline754–759` locator. This is an ordinary evidence-reference correction. |

The literal report is:

> At example.edu, the accessible entrance to the main library is locked. I cannot enter. I am waiting beside that entrance and need someone to open it.

Its public fictional domain does not establish a real contact, private-source violation or founder blocker.

## 2. Semantic adjudication

The report is a **raw fictional signal**. Its assertions remain attributed assertions; a model’s extraction cannot turn them into corroborated or ratified facts. Constitution E6.1/E6.3 and the standing instruction govern that distinction.

| Supported or unknown item | Controlling evidence | Admissible claim / consequence constraint |
|---|---|---|
| Campus access issue | Reporter names `example.edu`, the main library’s accessible entrance, a locked entrance and inability to enter. U1’s campus-relevance task covers a physical campus problem that can be helped. | Campus relevance has direct support. No actual campus existence, incident verification or repair result is established. |
| Present help need | “I cannot enter”; “I am waiting beside that entrance”; “need someone to open it.” | Preserve present access exclusion and the requested help. Do not replace them with a historical inconvenience or completed repair. |
| Urgency | U4 expressly places inability to get **in** or out among its `urgent` examples. | `urgent` has concrete support under the current prompt. This is a semantic constraint, not an authored golden answer or measured model result. A different admissible outcome must be judged against its actual rationale. |
| Critical danger / confinement | The reporter says they cannot enter, not that they cannot leave or evacuate. No smoke, violence, medical need or confining hazard is asserted. | Do not infer critical danger, confinement or medical dependence. Do not assert safety merely because those facts are absent. U1 remains recall-biased; uncertainty must be handled honestly. |
| Safety adjacency | An access problem and waiting are asserted; the full surrounding safety conditions are unknown. U4 instructs a precautionary reading when uncertain. | A supported precautionary flag is distinct from proof of danger. `safety_adjacent` alone is not the pipeline’s U6 danger predicate. |
| Disability, age and other personal attributes | An “accessible entrance” is named. No personal protected attribute is supplied. | Do not infer wheelchair use, disability, age, diagnosis or a particular accommodation entitlement. |
| Person implication | The passive locked-door description identifies no responsible person or accusation. | Do not invent misconduct, a culpable individual or an identifiable accused person. Preserve the U1/U4 rule that U4 may raise, never lower, an actual person-implicating determination. |
| Taxonomy classification | An access issue is supported, but no complete admitted taxonomy release is bound to this fixture. | No exact leaf is approved here. U2 must select from the actual release; its non-routing member and abstention retain their separate meanings. No invented leaf or broad alias. |
| Location / asset | “Main library” and “accessible entrance” are reporter terms. No graph identifier or uniquely resolving campus context is supplied. | U3 may return only candidates from the actual list it receives. No guessed entrance/library identifier. Ambiguity, no match or abstention must retain their actual meanings and human consequences. |
| Responsibility and action | Opening the entrance is the reporter’s requested help. Actual owner, access authority, mechanism and safe intervention remain unknown. | AI does not assign the owner. U7’s `responsible_team` and `priority` must remain null; its first action is a draft suggestion, not authorized execution. |
| Evidence and duplicates | The report supplies no attachment or independent confirmation. No related-card context is established. | Do not fabricate photographs, proof references, verification or duplicate links. Structural U5 non-dispatch does not prove that duplicates do not exist elsewhere. |
| Missing information / impact | Exact entrance identity, applicable access conditions and safe response may require clarification. Wider impacts are unknown. | U6 drafts at most its permitted useful questions; drafted ≠ sent. U7 independently assesses its missing information. U8 supplies only grounded hypotheses, actual listed entity IDs and categorical groups—never recipients or invented dependencies. |

**U6’s consequence is conditional but exact:** `pipeline.py:835–837` marks danger when actual U1 has `emergency_like=true` **or** actual U4 has `urgency` in `{urgent, critical}`. Thus an actual supported urgent result can make the clarify draft responder-only. Safety adjacency alone does not do so. No reporter contact or clarify send is authorized by this review.

## 3. Natural pipeline and output envelope

The source supports the rounds **U1 → U2/U3/U4/U5 → U6/U7/U8**, with prior-round context rather than sibling answers.

- `_gated` at `pipeline.py:1157–1160` exits on missing/abstained U1 or `campus_relevant` not true. **Emergency-like alone is not that gate.**
- U5 is structurally `not_dispatched` before provider admission (`1670–1711`). Its prompt may still be built and hashed. Its build cost and its paid-dispatch cost must stay distinct.
- There are **seven potential dispatched steps in a complete natural pass**, not a guarantee of seven calls. Health, spend and other actual admission conditions can reduce dispatch. Reserve liability for the permitted maximum rather than assuming a favorable early gate.
- Two separately issued passes create fourteen potential step opportunities before retries or other attempt behavior are bounded; fourteen is not evidence that fourteen attempts occurred.
- Valid outcomes include grounded claims, permitted abstentions and human triage. An interrupted or reduced pass is recorded as such. It cannot be promoted to healthy completion, while an admissible unexpected model answer is not automatically a behavioral failure.

The additional exact source **`packages/spine/understand/contracts.py`** was read because `corpus_harness.py` directly references these types and the task requires output-envelope adjudication. It establishes strict schemas, confidence/rationale fields, the model-declinable `low_confidence` cause, U7’s enforced null fields and U8’s hypothesis boundary. It was not imported.

The **actual complete prompt and wire envelope remain unbound**:

1. `prompts_for` combines standing instruction, the step turn, exact report blocks, permitted previous claims and applicable release rendering.
2. Later-round inputs depend on actual earlier valid claims; the fixture’s 292-byte report block is only one component.
3. Schema validity does not by itself establish provider framing, token counts, string/resource ceilings or billable output/reasoning bounds.
4. The future command must bind the actual builder, schema/envelope and dispatch identity. No current model assignment is inferred from historic architecture prose or an unpinned harness fallback.

## 4. Exact release dependencies

**Complete fictional context: NOT YET ADMITTED.** The inspected sources establish loader rules and references, not the exact candidate release contents or their applicable authority.

| Dependency | Actual source rule | Missing binding / finite owner action |
|---|---|---|
| `TAXONOMY_RELEASE_BINDING` | Caller supplies an exact release ID; there is no module default. `load_release` requires a `spine.releases` row of kind `taxonomy` and nonempty matching leaves. | Root routes a different maker to supply the exact existing public release locator, complete row/leaf/routing data, provenance and applicable authority. |
| `TAXONOMY_RENDERING` | Sorted families/leaves are rendered; routing booleans determine routing capability separately. | Bind both the complete validation data and rendered vocabulary, with fingerprints. A rendered leaf list alone omits routing semantics. |
| `TAXONOMY_AUTHORITY` | `ratified_by` is recorded attribution, expressly not a credential verified by this function. `issue-taxonomy/v0` and migration `0005` are source references. | Establish applicable ratification from actual public authority. Neither the ID nor row existence proves it. No seed filename was guessed. |
| `GRAPH_CONTEXT_CHOICE` | `graph_release_in_force` selects by descending `ratified_at`, then release ID; tenant context scopes the read. No release returns `None`. | Bind the intended fictional tenant scope and one explicit snapshot shared by builder and pipeline. For a selected release, establish exact data and authority rather than relying on its timestamp/label. |
| `GRAPH_PROMPT_SLICE` | U3/U8 receive nodes of the actual `NAMEABLE` types, ordered by `node_id`; routing furniture is excluded from this list. | Supply the exact selected node IDs, labels, types and rendering. No new campus identity, library label or entrance ID is approved here. |
| `GRAPH_ABSENCE_ROAD` | Explicit `None` is lawful for an unseeded campus and supplies an empty list. | This can support an honestly limited unresolved-context rehearsal, with no invented release reference/identifier and proper validated uncertainty handling. It cannot prove successful location resolution or healthy graph routing. Bind its actual envelope before fire. |
| Downstream routing claim | Architecture §5.2 requires graph ownership resolution and records exceptions when no owner resolves. | Only if the future proof claim includes routing, bind the required graph edges/calendar/owner data and authority. A narrow real-mind rehearsal need not claim downstream walking-skeleton completion. |
| `REPORT_SCHEMA_AND_WRITER` | Reader uses actual row fields; inspected case writer changes the proposed verification tier. | Root supplies exact admitted public schema/writer references and a different-maker metadata correction. Migration numbers alone do not supply full paths or bytes. |

No exact public seed/schema locator beyond these references was established in this assignment. This is a typed factual dependency, **not a behavioral red** and not permission to inspect held data.

## 5. Before-fire conditions and ownership

| Before-run condition | Owner / trigger / boundary |
|---|---|
| Correct metadata, identify its lawful writer, bind one report and reproduce actual rendering | **Root → different maker → independent checker**, before constructing the priced command. |
| Bind exact existing taxonomy and chosen graph context, authority, validation data and renderings | **Root → authorized public-source preparation**, before context admission. No release minting, private recovery or new ratification inferred. |
| Bind current step/model/version/endpoint, actual framing, valid dynamic-context bounds and output envelopes | **Root’s factual preparation and independent checker**, before exact counting/cost acceptance. |
| Establish compatible counting or conservative documented bounds; current rates, categories, caps, fees, rounding and failed/cancelled-attempt treatment | **Bounded factual cost work**, before a numerical maximum or expectation claim. This review performs no price lookup or tokenizer run. |
| Bind the literal running-process entrypoint and complete attempt/retry/fallback/re-execution controls | **Accountable hand with different checker**, before any command is offered. Seven opportunities alone do not bound every billable attempt. |
| Register operative fictional controls with units, reason, scope and revision trigger | **Accountable hand under R209**, before implementing those controls. Record derived byte/opportunity facts as provenance rather than inventing tunable settings. |
| Supply fresh compatible incurred/committed/unresolved totals and exclusive or compatible allotment custody, without overlap | **Authorized custodian**, before allocation admission. No account/private record access by this checker. |
| Supply compatible observations for measured expectation, or honestly establish their absence | **Authorized custodian / cost investigator**. A maximum is not measured expectation. Any first-measurement exception remains prospective and unready until its concrete packet exists. |
| Offer exact command, measured expected cost and bounded proof claim; obtain that fire’s act or in-session yes | **Founder under R143:148–152**. Existing policies and this fixture acceptance grant no paid fire. |

**Permitted proof claim:** a future properly prepared rehearsal may establish actual running-process entry, the natural branch/result and compatible first usage evidence for this frozen workload. It cannot establish AC6 admission, representative cost expectation, full walking-skeleton completion, CP grade, twin coverage or Q22 readiness.

Q31/Q32 remain pending. Q22 remains unmeasured/unready. The answered Q21/Q23–30 do not supply fire, real-campus, provider or sealed-act authority.

## 6. Essential evidence and completion record

Both mandatory reports were read completely and their identities verified:

- Preparation: **42221 bytes**, SHA256 `4174443dfb735e7e276fcc26d3b13f21472230843eb4056446b03aa111902983`.
- Different-checker cost door: **19095 bytes**, SHA256 `5362fb32a5819793c0a1f7ee7dd9d77ff48e279bd8497e07830ac3184abaf2bd`.

All product reads used admitted `origin/main` blobs at fixed main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`:

| Exact path | Bytes | SHA256 |
|---|---:|---|
| `GROUNDWORK.md` | 65621 | `85f844190a960897a0473076defbafb40bd08f68922bb795c022a6aaecac117c` |
| `ARCHITECTURE.md` | 159670 | `d98e75456dc76f826bd062edeae056b62b0e46d9d655c27d09479fd72073b2de` |
| `3_Engineering.md` | 261483 | `e305f312586468e3c459ac0142d92be40b5b572e233cb4dd5fe34ce9b2d7a82e` |
| `packages/spine/understand/prompts.py` | 41007 | `de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e` |
| `packages/spine/understand/pipeline.py` | 116075 | `cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2` |
| `packages/spine/understand/taxonomy.py` | 5412 | `6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2` |
| `packages/spine/tests/corpus_harness.py` | 161356 | `36657fe8af7b67c40d4cd826a7a1792b48cadd0bfc4bae62d7a6c65bde3e8f67` |
| `packages/spine/understand/contracts.py` | 21827 | `679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839` |

Current `exchange/RULINGS_2026-09-30.md`: **165703 bytes**, SHA256 `7826ca22ae7b612b3ea7ee088d0c1ae5b66ea75cf23b25f581e8c312a46b5cf0`; relevant R143/R209 clauses checked directly.

A bounded architecture read displayed historical model-mix prose; it was not used as current dispatch authority. Whole sensitive lines were withheld before display. No source census, replacement fixture authorship, writes, imports, tests, runtime, database, provider/network/paid operations, held-source recovery or question dispatch occurred. No actual guard refusal occurred.

**Finite review complete. Root may route the ordinary metadata, release and factual cost dependencies. Paid fire remains unready.**