# Served-model qualification — independent evidence review

2026-09-14. **Report-only, off-cliff T0. Verdict: ACCEPT AS BOUNDED CHARACTERIZATION AND ENFORCEMENT PREPARATION.** No blocking fidelity or evidence overclaim found in the final three-file packet identified below. This verdict qualifies no provider, deployment, model/version, backend, implementation or landing. The selected D5 rule remains unimplemented by the inspected current identity checks.

I authored none of the submitted probe or README. I validated the 13 explicit source paths as finite public repository files before opening them, checked their hashes, inspected the relevant source, and independently reproduced the offline probe. I wrote only this report. No product/canon/safeguard, Registry row, broader test suite, real provider, network, environment/secret value, database, corpus, protected source, vault or parked-package content was used or changed. I did not import the worker, router or living-loop test module; their applicable code was read as source. The three allowed package initializers were checked empty before the four understand modules were imported.

## Evidence that holds

The capture has **11 named synthetic metadata shapes**, eight OpenAI-compatible and three Anthropic-shaped. They are variations around the same fictional valid U4 response, not 11 real model trials or independent integrations. Both factories are actual source. Their transport function is replaced before invocation, so the factories build request bodies and assemble supplied decoded frame strings without sending anything.

The final probe executes the actual selected `_run_step` and `_await_round` definitions, with a completed-slot wait and a fake health recorder, then the actual `record_step` function against fake SQL. All 11 shapes produce `U4Urgency`, an `answered=True` health-record call, and an `understand.step_completed` staging INSERT argument. The strengthened probe explicitly verifies that both the ai_runs SQL parameter and step-event payload carry the retained served identity, and both requested-ID fields carry the fictional request ID. The local config-version argument is recorded separately. None of these observations establishes a committed row, transaction, RLS policy, folded event or worker outcome.

The retained identity and mismatch behavior are accurately reported:

| Observed input family | Result at this seam |
|---|---|
| Matching requested identity | Retained; no mismatch |
| Different nonempty identity | Retained; mismatch flagged; typed claim still accepted |
| Missing, empty or numeric identity | Retained as None; no mismatch |
| Whitespace-only identity | Retained verbatim as a nonempty string; mismatch flagged |
| Empty then requested identity | Requested identity retained; no mismatch |
| Different then requested identity | Final nonempty identity retained; earlier conflict absent from the comparison |
| Anthropic repeated message_start identities | Same last-nonempty overwrite at this parser seam |

The mismatch predicate is extracted as an actual AST statement rather than reconstructed in the harness. Its current test is `served is not None and served != model_for(step)[0]`. In the inspected `_run_pass` source it runs after `_seal`; it appends to `served_mismatch`, which does not itself enter `degraded`, `causes` or the final operator-route calculation. `_seal_pipeline` adds the metadata flag without turning it into degradation. This source finding supports the README's account of present behavior. The probe itself does **not** execute `_run_pass`, `_seal`, early landing, final route computation or the surrounding worker. Its separate serializer call manually supplies `pipeline_completed` and `continue`; the resulting `needs_operator=False` is therefore an input consequence, not independently derived successful pipeline routing.

Source also supports the configured-versus-observed distinction. `route_in_force` selects a ratified rank-zero requested route and checks the provider allowlist; the production `_ingredients` path separately requires its ratified price. `assemble_understanding` builds one wildcard-route call for the pass, passes the model ID into `build_call`, and retains the configured `(model_id, model_version)` for recording. Neither inspected provider factory sends a dedicated `model_version` request field or obtains an independent served-version field. An echoed model string may contain a provider's version spelling, but its equality with a request is not proof of the underlying deployment or weights.

Migration 0108 explicitly describes mismatch as a recorded fact rather than refusal and creates a nullable `model_served` column. The two relevant living-loop test bodies explicitly expect mismatch completion without degradation and no-echo completion with no mismatch flag. I read those tests; I did not run them or use their historical comments as a current runtime result. The source therefore identifies expectations that the selected enforcement change must deliberately replace while retaining honest provenance and null handling.

## Independent reproduction and instrument limits

Initial probe reproduction: exit 0 at **2026-09-14T04:35:38.391370Z**, all 11 rows identical to the then-current JSON after excluding only its measurement timestamp. I identified that its `model_served` output then came from the slot, while propagation into both SQL/event identity fields was supported by source but not asserted in the capture.

The parent strengthened the probe with explicit SQL-row and step-payload identity assertions. I read that final source and reran it at **2026-09-14T04:37:23.141751Z**: exit 0, all 11 strengthened rows and every non-timestamp result field identical to the final held JSON. Only `different_release_echo` and `whitespace_identity` were flagged. The 13 source hashes remained equal to the capture at final report creation.

For each reproduction I used `runpy.run_path` on the actual probe, with its one `Path.write_text` call intercepted into memory and restricted to the expected characterization path. I compared the captured JSON to the held file and verified that file remained unchanged. Socket `connect` and `create_connection` were patched to raise if attempted; neither fired. This retained the parent's evidence and avoided any product or additional artifact write. It is not a claim that a general sandbox audited every possible I/O operation.

The central limits are material:

- The synthetic frames bypass transport/SSE framing, terminal-marker validation, provider authentication, endpoint behavior and protocol legality. In particular, repeated Anthropic starts are parser inputs, not evidence that a real provider or transport emits or admits them.
- The completed-slot wait and health collector are fakes. Fast execution under these inputs does not qualify first-progress budgets, liveness, circuit behavior, concurrent replies or revocation races.
- The fake SQL transaction is a null context and inserts are only captured calls. The supplied `continue` serializer path avoids the real triage state mutation. No persistence or safe human fallback was exercised.
- The initial nonexistent `C.U4` name and empty ancestry input were harness errors. The packet discloses them; their historical timing is the parent's reported history, while the corrected `U4Urgency`/nonempty fictional-reference path is what I reproduced.
- No provider documentation, guarantee, version mapping, real model response or qualification corpus was examined. Python/library/environment bytes are not pinned by the 13-source manifest. Reproducing these deterministic seams is not served-model qualification.

## README fidelity and remaining acceptance

The supplied settled D5 direction is to qualify the actual served model/version, refuse or safely degrade an unqualified change, and admit provider guarantee limits. The README follows it without selecting a vendor or version, restoring requested-name-plus-drift-monitoring as an equivalent substitute, or claiming that the existing metadata flag enforces it.

The recommended boundary is sound as preparation: qualification must bind a concrete configuration and evidenced identity, validation must precede usable claim publication, later/conflicting identity evidence must not be erased, late responses need the same treatment, and disqualified executed calls must remain honestly metered. It retains accountable human handling, independently established safety signals, existing data-purpose/egress/approval limits and the budget/fallback boundary. It correctly declines to label operational identity failure as content refusal or provider outage simply to reuse an existing cause.

The qualification disposition and its health/floor treatment are still proposals requiring exact review; the sample `model_unqualified` spelling is not an enacted cause or event literal. The closed current `Abstained.cause` vocabulary supports that need. The packet does not use a new denominator, penalty or safety exemption to settle the pending grading question. The minimum verification it lists is future acceptance, not work done by these 11 cases.

Two readings must remain precise at implementation review. First, the required property is sufficient **identity evidence**, not necessarily a nonempty literal `model` field in every frame. The README's deployment-binding alternative correctly permits a reliable, reviewable binding rather than demanding an invented response field; this must not become an undocumented missing-echo bypass or an unsupported alias assumption. Second, the focused qualification-artifact checklist does not replace ARCHITECTURE H-3/H-4's broader manifest, signed qualification, policy inputs and application-recorded-versus-attested evidence ceilings. The README explicitly does not complete R8 or claim any such machinery exists.

The packet is ready to inform the next bounded preparation. Implemented qualification, safe degradation, actual provider guarantees and all runtime acceptance remain owed. The seven existing asks and the reserved implementation/landing boundaries remain pending. I did not independently inspect campaign-wide status or parked verdicts; those statements remain the parent's task context, not findings from this probe.

## Exact reviewed bytes

Packet SHA-256 at report creation:

| File | SHA-256 |
|---|---|
| `README.md` | `5ee05b71e3249a0ddb5e6c908f9e64fa7cc4ed7b5cfbb4b73a5eaca431d269a9` |
| `characterize.py` | `83be092209a28bfdccea073d6d9698e930b0bc321a4a39630854877fe4ab4ca4` |
| `characterization.json` | `efdcdd44a86ac07cfef23de12a4cd854ce039f7ac9627c4375b56b053ee05511` |

Finite source SHA-256, all equal to final characterization.json:

| Repository path | SHA-256 |
|---|---|
| `packages/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/understand/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/understand/contracts.py` | `679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839` |
| `packages/spine/understand/runs.py` | `db6ee5b2522cb9da7f0a6859192837b70a67a7be0f6320faed100fbc1d22db0d` |
| `packages/spine/understand/client.py` | `7affff7973b5058c1202f24e8faa259eb337a909f02fb91e5cdc823d499286f8` |
| `packages/spine/understand/provider.py` | `655afe9a5720d628742cf849a1442ba014640a9b5f01bcbad86555768730b184` |
| `packages/spine/understand/router.py` | `b0e3a43471dd4ac88c96effb76632e653620601887a7179755f1e7b82317361b` |
| `packages/spine/understand/pipeline.py` | `5737d224f79f50f9bf5ddafca119b462bef1f2b4d83d0616b4607ab21e3533e4` |
| `packages/spine/worker.py` | `77f2e680c44b70d0f89690954b5a7640f301292770f84a9d824a1f6518880aef` |
| `ARCHITECTURE.md` | `8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f` |
| `db/migrations/0108_the_seal_carries_the_model_that_answered.sql` | `7c4fc29384280dcb6dcf25596a1148a9bee50ae690f62d38f1077a965a4f2da1` |
| `packages/spine/tests/test_living_loop.py` | `89f0377c2d20bc0bd9ce2cf048998de19f72a3ff7d0101786c72c6619b198873` |

## Final held README recheck — 2026-09-14

The parent subsequently clarified the README and held its final bytes. I read that final README in full, along with the newly authorized `independent-boundary-review.md`. The probe and characterization hashes remain equal to my prior capture; no further runtime execution was performed or needed for these documentation changes.

The README now explicitly distinguishes absent/malformed response fields from insufficient identity evidence under a qualified protocol and a separately verified deployment binding. It forbids fabricating the absent observed echo. It also explicitly says the identity checklist supplements the architecture's broader qualification, manifest, signature and evidence obligations. These additions resolve the two interpretation limits recorded above without selecting a provider or weakening the qualification boundary.

The appended queue clarification faithfully carries the independent boundary review's **prospective** proposal: include a distinct qualification-unavailable condition in the existing guarded unavailable-model branch while retaining the U1-or-four-degraded-steps condition, structural exclusions, separate actual-breaker branch, stronger tripwire/refusal priority, report/intake-tier guards and shared ordering. It explains why restoring present qualification must not erase the recorded condition of a card still waiting for a human. It neither turns qualification loss into a content emergency nor claims that successful transport supplies usable qualified understanding. The exact disposition, event propagation, health accounting and shared-view amendment remain explicitly reserved, and the necessary queue cases are named as not executed.

My review of that addition establishes its fidelity to the supplied independent source analysis and its honest proposal status. I did **not** open the three additional queue-source files (0018, 0113 and order.py), which were outside my 13-file source scope. Their present-rule trace is the boundary reviewer's finding; no independent SQL/runtime verification of the queue is claimed here. The final wording does not convert that source trace or this characterization into implemented safe degradation.

**Final verdict remains ACCEPT AS BOUNDED CHARACTERIZATION AND ENFORCEMENT PREPARATION. No blocking fidelity or evidence-overclaim finding.** Qualification enforcement, the exact reserved amendment, safe human/queue handling and real provider qualification remain owed; this is not implementation or landing approval.

Final additional reviewed hashes:

| File | SHA-256 |
|---|---|
| `README.md` | `0805d98cc7ae5350f66e8114c2ef9f07c2bec531d44cd879c955bbbcddff85ed` |
| `independent-boundary-review.md` | `52a1b7cc9649dbecad911b669fbc4d0cdfa29f3a36d97d4970a9b8e92597874c` |

The earlier README hash is preserved as review history; this final hash controls the final wording verdict.
