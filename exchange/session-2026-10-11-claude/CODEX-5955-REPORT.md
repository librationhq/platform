Private campaign record copy of /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5955/REPORT.md. Source SHA256: 256268f6f4900d7c49ff66a07b1c157f04b7c4cc40d59015ee926e17215fc951. Body below is unchanged. This is not public publication, source adoption or runtime acceptance.

# 5955 — source-only comparison of three execution routes

Status: COMPLETE source comparison; advisory recommendation only. No execution, adoption, permission, test result or qualification is established by this report. T2, off-cliff, STATIC. The original registered window is unchanged: mandatory 2026-10-23T06:51:07.984713Z; hard 2026-10-23T06:56:07.984713Z. The completion record supplies the actual finish time.

## Recommendation and decision boundary

First recommendation: prepare **C, an inert preload followed by root audit and a smaller dispatcher that independently hashes the exact source string it consumes**. Keep the existing per-command JavaScript recipe, evidence bridge, wrapper and sole child custodian. Move acquisition, bounded polling and reader-envelope inspection before the manual audit. Keep consumer SHA256, closed invocation and attempt checks in the execution-bearing dispatcher. This addresses the observed large-submission problem while preserving the current boundary: an unknown shell or bridge result prevents the next qualification stage.

Second recommendation: retain **A, the measured file-fed loader**, if C cannot demonstrate a materially smaller and clearer dispatcher without losing its checks. A has the most concrete source today and preserves the same per-command boundary, but its 10,730-byte trusted entry remains large. Its source-read fix does not solve authentication of arbitrary enclosing tool code, and dynamic evaluation in the actual host remains unproven.

**B, a dedicated native controller, is a separate architecture proposal, not the fallback after either route fails.** It can remove repeated shell/bridge transfers and make local stage state explicit. However, an internally advancing process cannot know that the host has lost or received an unknown result for its outer tool request. Preserving the existing external-result gate would require inter-stage acknowledgements or separate invocations. Otherwise the founder must knowingly authorize a different guarantee: internal evidence gates may advance while the outer tool outcome is unknown. Source simplicity alone does not justify that change.

This ranking is about assurance and maintenance. It is not permission to run C, retry 5941, replace refused reviewers 5935/5936, renew an expired unit or relabel old evidence. The three qualification programs remain separately selected, with complete actual evidence read and independent review before a later program. The old first-attempt wording must be replaced truthfully in any new proposal; it cannot be reused after 5941.

## Basis and limits of this review

I read the brief and registration, the listed feasibility/component reports and plans, the complete 5872 recipe, wrapper and evidence bridge, its contract and all three obligation matrices, the complete 5504 core, and the root's prospective 5953 phase sketch. Exact observed input identities are in INPUTS.json. The 5953 sketch is a design input, not independently adopted authority. Prior 5949 work is not treated as a completed comparison. An initially truncated aggregate text display was repaired by separate complete reads of the affected report/matrices.

No candidate was imported, evaluated, compiled or tested. No native capability, process, network or database probe ran. Existing reported byte measurements are checked as file data in this unit; behavioral claims below come from source inspection. Case declarations remain declarations, and model behavior would still be narrower than actual-host behavior. This report does not independently re-adjudicate every old test body.

## What must be preserved

The existing recipe makes a closed claim request, then performs quiet, load and finite stages. Each stage's real shell result is retained before interpretation; permitted polls observe only the original handle. The bridge records the complete transfer and validates it against the native evidence. A failure or unknown result may receive a bounded failure-only finish record, but cannot select the next stage. The next program is never automatically selected. See 5872/candidate/js_qualification_recipe.js:106,137 and js_evidence_bridge.py:114.

The wrapper validates exact source/native identities, exclusive lifetime claims, prior admissions and freshness before launching its fixed child. Completed evidence validation does not renew an expired entry check. The load check must be fresh at the finite entry; doing a lengthy root audit after load would recreate the original orchestration problem. Therefore C's preload audit belongs **before quiet**, not between load and finite. See capture_js.py:131,179,196,257,271.

The only child wait/signal custodian remains 5504's core. It retires wait authority on status consumption or unknown observation, preserves unknown process-group debt and does not manufacture success from a sentinel. The bridge has no independent cleanup authority. No proposed simplification may add a second waiter, numeric-PID retry or detached cleanup claim.

The 35 wrapper/bridge obligations, 19 production JavaScript obligations and 20 separately adapted orchestration obligations are distinct. Neither a production pass nor a model of the loader substitutes for the actual route, native qualification or the other case census.

## A — file-fed source inside the existing per-command route

The 5948 reader opens a bounded regular contract/payload through fixed paths, observes each buffer once, checks file identity around the read and emits a canonical bounded ASCII envelope. The entry validates the received envelope, independently hashes its received source and evaluates that same source string exactly once, then awaits the one closed program entry. This avoids hashing a disk file and later executing a separately transcribed copy. It does not eliminate trust in the fixed interpreter, reader, ancestors or enclosing entry.

The measured entry is 10,730 bytes; the original recipe is 12,588 bytes. The 5948 report decomposes the entry into header/input checks, a 2,037-byte SHA implementation, recursive DATA validation, envelope validation, reader observation and attempt/evaluation handling. Removing observation and recursive DATA checks alone still leaves a reported 7,389 bytes before replacement logic. Calling the current artifact a tiny loader would be inaccurate.

A has one useful cohesive boundary: after authentic reader results, the consumer checks the received source rather than believing an echoed digest. It retains the complete old recipe after source consumption. It also adds a reader request and its own unknown-result/poll path before the old claim. That first request must consume the new allowance, even if no old native claim exists yet.

A's limitations remain substantial:

- The template is unarmed, with unbound pins and no actual payload. It cannot be used as a current executable authorization.
- Direct evaluation in functions.exec is unproven. A refusal or unsupported capability is a stop, not permission to try another evaluator, native runtime or actor.
- A changed enclosing call can remove the checks, change their pins or make extra calls. A hash checked by code inside that same freely supplied call is not host enforcement of the enclosing call.
- store/load bookkeeping has no documented durability or atomic compare-and-set. A missing store key is not proof that the allowance was never spent.
- Wrapper and bridge still hash then reopen Python modules through importlib. The JavaScript payload's same-buffer property must not be advertised as solving every native source-consumption race.

Maintainability is acceptable if a single reviewed entry is retained and its independent obligations remain explicit. Its weakness is the continuing size of the exact execution-bearing submission and the number of custom serialization/hash/transport mechanisms it combines.

## C — inert preload, authentic audit, consumer-verified dispatch

The useful separation is temporal. The large phase-A call acquires **data only**. Root then reads its authentic complete submitted call and original result, checks the received payload identity against the prepared source, and records a bounded admission. Only afterward is phase B selected. A transcription error that merely corrupts or omits acquisition checks can then be caught before the intended qualification starts. This audit cannot undo unintended effects if a wrongly submitted phase-A call itself performed them; the actual preloader remains trusted to be inert.

### Concrete minimal contract

The smallest defensible entry cannot be specified as an honest byte count before source exists. It can be specified as a small, closed set of responsibilities. No executable candidate is created here.

1. Phase A uses one fixed read-only reader request with its permitted observation rules. It retains complete original results before interpretation. It may validate, store and display the inert source; it may not evaluate source, import target code, create a qualification claim or select quiet/load/finite.
2. Root reads the authentic actual phase-A call and complete original result. A model-generated reconstruction is not that evidence. Root checks the entire received source, byte length and independently computed digest; reader/native identities; exact binding/adoption/program; the prior spent allowance; and absence of any qualification effect. Root records admission to this one phase-B source/payload/program. This audit is a manual engineering boundary, not a new recurring founder question when a future grant explicitly covers it.
3. Phase B loads a **primitive string**, once, from a fixed location. It checks its bounded byte representation and independently computes SHA256 on that exact string. The expected digest, byte count, binding, adoption, fixed purpose and one program selector must be pinned by the reviewed admission/source, not trusted merely because adjacent mutable metadata says so.
4. Phase B consumes that verified local string once with the fixed evaluator/strict prefix/fixed export suffix and awaits only the one fixed entry. There is no second read, alternate path, alternate evaluator, automatic next program or retry.
5. A lifetime attempt record covers both phases and the existing downstream claim. Phase A's first tool request spends the attempt. A missing key, interrupted phase, lost admission or missing old native claim does not re-arm it. Phase B is single-use; uncertainty stops the whole selected program.
6. The original per-command recipe then operates unchanged in its control boundaries: claim, real shell results, bridge joins, preflight checks and independent program admissions. Phase A's audit occurs before those fresh checks, so it need not consume their validity windows.

Keeping the existing approximately 2,037-byte SHA span in phase B plus primitive-string/length/binding/attempt/invocation checks could reduce the entry materially by removing reader calls, polling, canonical-envelope validation and recursive actual-result DATA validation. This is an architectural inference, **not a measured 3–4 KB implementation or a finding that the SHA code is qualified**. A future maker must measure the exact whole submitted call, and reviewers must reject a reduction achieved by silently moving executable trust into another unverified dynamic fragment.

### Why a digest label is insufficient

The proposed variant which merely loads a string and checks a length or stored digest label is weaker. An overwritten same-length string can retain the old label. Hashing source during phase A does not prove what phase B later consumes. An immutable host blob reference could provide a different solution, but no such API is documented here. A verifier loaded and evaluated from that same untrusted slot merely moves the bootstrap problem. Payload self-checks likewise cannot authenticate a payload that can remove its own check.

Consumer SHA256 binds consumption to the intended bytes under the trusted dispatcher. It does not authenticate the dispatcher itself. Even with that hash, the dispatcher still trusts exact submitted constants and evaluation framing, honest host tool behavior, faithful same-session store/load, and the root admission process. A digest is identity evidence, not permission.

### Admission and continuity need explicit limits

A `ready: true` field in mutable storage is not an authenticated founder grant or root audit. The admission must be an independently retrievable exact record whose authority chain is reviewed before use. The phase-B source must be adopted against that record before invocation. Its internal checks can reject inconsistent identities; they cannot prove an arbitrary surrounding module honored the process.

The documented store supports serializable values but does not promise immutability, durability, atomic claim or recovery after session loss. Therefore the initial contract should be single live controlling session, one owner, no competing dispatch, no resume after losing state, and preservation of the external attempt history. Store absence, competing mutation, missing authentic-call evidence or uncertain continuity means STOP. The grant must not claim cross-session recovery. A native durable claim can still protect the downstream child, but cannot retroactively prove that a pre-claim evaluation attempt never occurred.

Expected future refusal witnesses include same-length source mutation; missing/changed admission; wrong binding/adoption/program; extra reader fields or truncated/unknown original results; missing store; duplicate A or B; lost owner/session; wrong actual enclosing call; consumer digest mismatch; unsupported evaluation; evaluation failure before claim; and interruption after claim. Pure models can cover branch behavior. They cannot establish actual host storage semantics, authentic tool-call retrieval, dynamic-evaluation availability or unknown-result behavior.

C reduces the size of the dangerous final submission at the cost of an explicit audit/admission phase. It does **not** reduce every mechanism count: source reader, hash, storage and phase transition remain. Its maintenance advantage depends on keeping phase B closed and small, reusing the old recipe rather than inventing a second controller, and refusing duplicate stores/receipts/dispatch fallbacks. If those conditions fail, A is clearer.

## B — native controller with an explicit stage API

A native controller should expose explicit stage inputs and structured returned outcomes; it must not call the current `main()` three times while replacing `sys.argv`. The existing wrapper's process-wide assumptions are part of its safety contract, not inconvenient syntax.

| Existing source concern | Required native-controller treatment |
| --- | --- |
| `PENDING=[]`, process signal handlers and `sys.argv` in capture_js.py:20,358 | Separate immutable selected-program context, per-stage state and lifetime pending signals. A retained signal must stop later stages; resetting a list to continue would discard evidence. Arguments become explicit values, not rewritten process globals. |
| Fixed native identity and original handler expectations | State when identity is checked, which handlers are installed for the whole controller, and when restoration is proved. The current original-handler check cannot simply be called while a previous stage's handlers remain installed. |
| Core hash then importlib reopen at capture_js.py:399 | Either retain and disclose this exact trust boundary or separately propose consumption of the checked buffer. No claim that a file hash proves the reopened module's consumed bytes. |
| Core sole custody and `start_new_session=True` | One dedicated single-threaded controller calls the existing sole custodian directly. Launching wrappers as extra supervised children introduces nested custody and separate sessions; killing a wrapper group would not establish its child's group cleanup. No second wait/signal route. |
| Raw stream descriptors retired before close at capture_js.py:426 | Each stage owns its exact descriptors; close/fsync failures become terminal debt with no numeric-fd retry. Subsequent stages cannot inherit uncertain descriptor ownership. |
| Terminal and finalization publication | Return an outcome only after all required publication, directory synchronization and handler handling have actually completed. A provisionally successful record is not the native caller's final returned success. |
| Raw stdout forwarding after FINALIZATION, capture_js.py:472–496 | Preserve forwarding failures as failures. A new in-process interface must specify whether raw forwarding remains a gate, or replace it with an explicit native result/output contract. It must not manufacture an external ACTUAL-TOOL object from a function return. |
| Bridge joins original shell transcript to raw output | A new native record schema must honestly identify internal calls and their evidence. Original shell session handles, wall times and results do not exist per internal stage. Retain the real outer tool transcript separately. |
| Per-stage 30-second child / 35-second soft wrapper budgets | Define a new aggregate deadline, overhead allowance, cleanup debt and external observation budget. Three stage budgets can approach 105 seconds before extra work; the old one-request observation arrangement cannot be asserted adequate by reuse. Soft checks do not preempt a blocked fsync or arbitrary native call. |

The deepest difference is external uncertainty. In the existing route, the JavaScript caller receives and checks each tool result before asking for the next stage. In B, the controller can finish quiet and proceed to load/finite before the host receives the outer result, or while the host has lost its original handle. Local files cannot tell the process whether the host received an honest complete tool result. A return value from `run_stage` is not that external receipt.

There are only explicit choices here: retain separate host stage requests; add a reviewed external acknowledgement/lease protocol with its own liveness and expiry rules; or grant internal progression on native evidence despite possible outer-result uncertainty. The first retains more of the old mechanism. The second adds another distributed state machine and has no source justification as the simpler choice. The third changes the promise and needs a concrete founder decision. None follows from the earlier three-program approval.

B could become the preferable long-term architecture if internal native authority is intentionally chosen and qualified, especially where fewer serialization/bridge boundaries improve maintainability. That future possibility does not make it the best immediate route under the present external-result guarantee.

## Exact obligation disposition

The following mapping preserves every 35-case protection. “Retain” means retain its requirement and independently establish any changed source identity; it does not mean the case has run or passed. A/C still need additional loader/phase cases. For B, an explicitly changed evidence source is a proposal and cannot inherit the old verdict.

| ID | Protection retained by A/C | B disposition |
| --- | --- | --- |
| R01 | Closed child argv | Explicit stage API must generate the same closed argv. |
| R02 | Normal approval, no reusable prefix per shell request | Outer request replaces per-stage requests only by a new grant; disclose removed approval boundaries. |
| R03 | Fixed native hash/resolution | Retain for controller and each selected runtime. |
| R04 | Runtime/environment identity | Retain with explicit persistent-process handler state. |
| R05 | Noncircular bootstrap | New controller must not certify itself from its own output. |
| R06 | Fresh quiet/load entry checks | Retain at actual internal stage entry. |
| R07 | Completed evidence does not renew freshness | Retain. |
| R08 | Exclusive partial claim spends allowance | Retain lifetime scope; A/C additionally spend at preload/read attempt. |
| R09 | Complete original object equality/unknown fields | Keep real outer result; internal result schema is distinct and needs new review. |
| R10 | Original poll handle, earlier output, truncation | Outer tool only; loss of intermediate host gates must be disclosed. |
| R11 | Transfer shape, duplicate/nonfinite rejection | Internal record encoding still needs strict shape; no fabricated external transfer. |
| R12 | Actual main path, sole core custodian | Requalify real stage API; no nested waiter. |
| R13 | Unknown group debt, no second custodian | Retain across controller stop and finalization. |
| R14 | Stream close failure, no retry | Retain stage descriptor ownership. |
| R15 | Postflight source/native drift | Retain each stage and final controller closure. |
| R16 | Stdout forwarding failure | Preserve or expressly replace with a new native completion/output contract. |
| R17 | Signal-handler restoration failure | Requalify program-level restoration and stage transition rules. |
| R18 | Exact fixture census | Retain separate exact censuses. |
| R19 | Evidence bridge has no custody | Any remaining evidence component must remain noncustodial. |
| R20 | Fixed lifetime across recuts | Retain; new path/hash cannot re-arm a spent obligation. |
| R21 | Aliased cell refuses before effect | Retain for controller and stage cells. |
| R22 | Finished cell cannot be reused | Retain. |
| R23 | Runtime observation is not qualification | Retain. |
| R24 | Complete raw/tool evidence joins | Keep outer authentic transcript plus explicitly internal stage records; no relabeling. |
| R25 | Source snapshot drift | Retain; specify checked versus consumed bytes. |
| R26 | Prior actual admission positive/drift | Retain manual program boundary. |
| R27 | Model runtime equals admitted observation | Retain. |
| R28 | Production pass cannot replace route cases | Retain; add native-controller cases rather than delete adapted-JS obligations. |
| R29 | Future/occupied stage gates | Retain in explicit state machine. |
| R30 | Closed fully awaited outer module | A/C replace outer source binding honestly; B needs closed controller entry and final outer observation. |
| R31 | Finite finish does not retest completed freshness | Retain evidence/entry distinction. |
| R32 | Positive/changed-file source binding | Requalify all new consumption boundaries. |
| R33 | Actual main → actual bridge across three stages | A/C retain; B needs actual stage-API → actual internal-record flow, separately named. |
| R34 | Actual emitted obsolete key rejected | Retain against whichever exact new schema is selected. |
| R35 | Actual emitted missing key rejected | Retain against whichever exact new schema is selected. |

Production Q01–Q19 stay a separate 19-case census: Q01 positive triplet; Q02 closed requests/no extra custodian; Q03 stage failures stop; Q04 actual object/poll provenance; Q05 raw Unicode/newlines/extra fields; Q06 occupied/partial claim; Q07 threshold authority; Q08 approval/bridge expiry prevents finite; Q09 bounded observation/interruption/size; Q10 source/record refusals; Q11 subject separation and review gates; Q12 no manual renewal; Q13 no generated repetition; Q14 no relabeling under new source; Q15 actual-route qualification still owed; Q16 dense arrays; Q17 sparse/extra arrays refused; Q18 custom array prototypes/hooks refused; Q19 ordinary-object prototype hooks/accessors refused.

The adapted J01–J19 obligations retain those corresponding subjects under their own fixed binding, and J20 retains bootstrap separation with no automatic Node observation/model program choice. For A/C their recipe remains the execution route, with changed outer binding and new loader cases. For B these original production/adapted obligations remain visible and outstanding; they do not qualify the new controller. New native equivalents particularly for failures, actual provenance, expiry and observation (Q/J03,04,08,09) require explicit acceptance mapping. Where the external intermediate observation no longer exists, the requirement is changed, not “covered by an internal return.”

## What a future permission would change

For C, a concrete proposal must name exact adopted phase-A and phase-B source, reader/payload/binding/admission identities, program selectors, first-attempt consumption across both phases, shell request inventory, observation limits, single-session ownership, unsupported-evaluation stop, no retry/resume, and the complete qualification sequence. It must expressly supersede incompatible old outer-module/first-attempt text while preserving old failures. It must explain the trusted enclosing calls and host limitations in ordinary language. The present source work does not grant this permission.

For A the same need for a fresh attempt, exact source and evaluator qualification remains, without the new manual phase boundary. For B the proposal must additionally disclose reduced external per-stage approvals/results, explicit stage API, native evidence schema, pending-signal/stream/finalization behavior and aggregate resource/observation budget. If internal progression despite an unknown outer result is selected, that change must be stated directly.

Next authorized work is source preparation and independent review within a newly bounded unit if the accountable hand selects it. No route can establish actual readiness by adding more source reports alone. Actual qualification, any capability observation and all publication remain held until their exact lawful process permits them. This unit ends at the completed source comparison; it arms no execution or unscheduled follow-on.
