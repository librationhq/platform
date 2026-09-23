# Qualification outcome amendment — independent evidence review

2026-09-14. **Report-only, off-cliff T0. Verdict: ACCEPT FOR CONTINUED RESERVED-CANDIDATE REVIEW ON EVIDENCE FIDELITY.** No remaining blocking evidence overclaim found in the four files hash-bound below. This is a bounded evidence/candidate review, not ratification, implementation acceptance, model/provider qualification, the separate comprehensive adversarial stage or landing approval. The new cause, observation literal, shared-floor change and consumers remain proposed.

I authored none of the probe, README or candidate. I validated all eight explicit source paths before opening them, checked the three package initializers empty before imports, inspected the relevant provider/client/runner/type code, and independently reproduced the five-case probe. Only this report was written. No product, canon, safeguard, prior packet, Registry row, git state, database, corpus, network/provider, credential/environment value, protected source, vault or parked-package content was read or changed for this review. The probe imports four actual understand modules and AST-selects a pipeline function; it does not bootstrap the worker/application.

## Reproduced evidence and its actual boundary

The permitted probe was executed in an isolated Python process through `runpy.run_path`, intercepting `Path.write_text` into memory and asserting that its only requested destination was the held `failure-characterization.json`. The probe itself denies `socket.socket.connect` and `socket.create_connection`. Result: **exit 0 at 2026-09-14T04:54:50.345582Z; all five case records and every other result field identical to the held JSON except its measurement timestamp.** The held JSON remained unchanged. All eight source hashes matched at path validation, within the probe, and at report creation.

The actual `client.stream_call` read loop, protocol callbacks and provider factories execute here. Fake HTTP connection/response objects deliver small in-memory `data:` lines, including the protocol-specific terminal markers. The socket and watchdog are inert fakes. The response is then classified by the actual AST-selected `_await_round` and actual `parse_response`, using a manually assembled completed slot and fake wait/health collector. This is a stronger exercise of current frame/error handling than replacing `stream_call`, but it is still not real HTTP/provider qualification.

| Synthetic case | Reproduced result | Returned metadata / health call |
|---|---|---|
| Anthropic valid control | `U4Urgency` | Echo plus 7 input / 8 output tokens; `ok=True` |
| Anthropic empty refusal marker | `Abstained(invalid_output)` | Echo plus 7 input / 0 output tokens; `ok=False` |
| OpenAI-compatible valid control | `U4Urgency` | Echo plus 7 input / 8 output tokens; `ok=True` |
| OpenAI-compatible content filter | `Abstained(transport_error)`, `failure_kind=content_filter` | `ProviderStreamError`; no returned `CallResult`; `ok=False` |
| OpenAI-compatible upstream-error control | `Abstained(transport_error)`, `failure_kind=overloaded_error` | `ProviderStreamError`; no returned `CallResult`; `ok=False` |

The cause mechanism is supported by source. Anthropic `_assemble` reads text/usage/identity but ignores the supplied message-delta stop reason. The empty text reaches JSON/schema handling and becomes invalid output. `openai_error_of` recognizes `content_filter`, and the real stream loop raises `ProviderStreamError` before the factory can return a `CallResult`; `_await_round` handles that exception as transport error. The upstream-error control takes the same exception family with its distinct kind.

The current `CallAborted` vocabulary separately admits `refusal`, and `_await_round` can preserve that cause while recording a failure health sample. Therefore a blanket claim that no caller can produce refusal would be false. The README correctly says these measured factory paths do not reach it. It distinguishes the architecture-required refusal treatment from the missing adapter behavior rather than asserting the desired behavior is already implemented.

These five sequences vary only a fictional U4 exchange. They do not qualify a provider's actual current protocol, refusal semantics, guarantees or model/version. The synthetic model's name is not a qualification record. The actual read loop is exercised, but the fake response ignores its `readline(maximum)` argument and all frames are small; no size-bound result follows. The health latency is deliberately fixed to **1 ms** by fabricated slot timestamps, not measured network/provider performance. No real watchdog, first-progress, timeout, concurrency, half-open probe lease, `_run_step`, `_run_pass`, SQL, queue, UI, human handoff or safe fallback is exercised.

“No returned metadata” is specifically the absence of a returned `CallResult` on the exception paths. It does not prove zero recorded or billed cost. The pipeline's independent estimate path is outside this probe, and no metering read or ledger total was executed. Likewise, a successful health call in the fake collector does not establish a real breaker state change or provider qualification. The README and capture preserve these limits.

## Review findings and corrections

1. **Corrected evidence wording:** the initial probe docstring claimed no platform imports, although it imported real client/contracts/provider/runs modules. I reported this before candidate review. The current docstring correctly excludes worker/application bootstrap and full-platform execution. The README preserves the correction history. The runtime reproduction preceded this documentation-only edit; no second runtime result is claimed for the corrected docstring.
2. **Corrected human-authority ambiguity:** the earlier clause 10 could be read to make qualification withdrawal undo a separately human-ratified/edited decision. I flagged that risk. The current text expressly forbids automatic revocation, replay or undo of that human decision and preserves its own authority/correction/invalidation rules. Later automated reliance remains subject to qualification. This resolves the fidelity issue without granting new human or model authority.
3. **Corrected implementation implication:** clause 8 now calls the late-refusal safety consumer a requirement to implement and verify, rather than implying that existing adapters or application paths already consume it. README's map identifies prospective metering/safety work and openly leaves actual consumer joins for implementation review. The five cases prove none of those joins.
4. **Explicit floor amendment:** final clause 12 now discloses that clause 7 extends the guarded triage floor's trigger vocabulary while preserving the stated numerical condition and ordering. It no longer offers an unqualified “no safety-floor change” description of a prospective trigger change. D11 evaluation denominator/penalty decisions remain separate.

## Candidate fidelity and consequential limits

The supplied settled answer 12 selects qualification of the actual served model/version, refusal or safe degradation of an unqualified change, and honest provider-guarantee limits. The candidate follows that direction: qualification governs admission and before-use acceptance; matching strings alone cannot grant eligibility; contradictory identity evidence cannot be overwritten; an independently evidenced deployment binding can matter without fabricating a missing echo; and model-authored JSON cannot confer qualification. It distinguishes an unknown identity on a failed attempt from proof that an unqualified model answered.

Separating the attempt's observations from the usable stage disposition addresses a real representational need. Current pipeline aggregation derives causes from the final claims' single cause; a single replacement label cannot by itself preserve coexisting refusal, transport, deadline and qualification facts. The candidate preserves those facts and makes unqualified positive claims unusable. This supports preparing a coherent outcome amendment; it does **not** by itself prove that the particular new event spelling or storage design is necessary or sufficient.

Clause 6 preserves the inspected distinction between provider-answer health and permission to use the answer. Qualification blocks before dispatch do not invent a health sample, and an otherwise schema-valid completed response can retain its existing successful health sample while use is withheld. Actual refusal/failure/invalid-output/expiry samples remain distinct, model-declinable causes remain unchanged, and an owned undispatched probe must be released rather than counted as an answer. These are proposed integrated guarantees, not exercised by the fixed fake collector.

The current candidate explicitly binds the admitted configuration/qualification generation through the before-wire boundary and requires a checked acceptance/publication ordering against withdrawal. It admits that those controls cannot guarantee against an unseen provider-side change. Stable snapshots, one-sample health behavior, cost adjustment, idempotent late observations and later human ownership all require real implementation/race evidence. An observation cannot be treated as a second accepted inference or evidence that a person saw guidance or received a handoff.

The proposed late-event consumer is consequential new work and remains separately subject to semantic and implementation review. Its stated constraints are appropriate to the selected boundary: a positive late result cannot reopen its settled attempt; refusal evidence cannot become an ignored audit flag; human-owned cards cannot be rolled backward; internal responsibility delivery must be visible and idempotent; no unauthorized outward send is created. The README also states that proof of a smaller existing-literal representation would favor it. This report grants no independent proof that current consumers already support either representation.

No new vendor, model/version, provider guarantee, automatic post-response fallback call, budget, secret, staff assignment, data purpose, recipient set or parked storage work is selected. The changed cause/literal/guard machinery remains expressly unratified and reserved. Test requirements are described as future acceptance, including cross-tenant/unauthorized receipts, privacy, actual metering, shared queue behavior, late data and concurrent withdrawal. The old five-case characterization must not be reported as any of those candidate tests.

## Scope limits for the prospective integration map

My current source scope is exactly the eight hashed files below. I did not open the newly named spend, intake, application, handoff, statespec, migration or shared-queue consumers in this task. Their detailed entry-point findings are the parent's separate source trace and the semantic review, not an independent runtime result of this evidence review. The README now labels its map as incomplete until actual consumer/caller/authorization/projection joins are specified and reviewed. I can accept its honest prospective status without claiming to have independently proved that map complete.

The exact amendment still needs its separate semantic disposition and founder act. Implementation, the reserved safeguard change, full oracle, independent implementation review and actual provider qualification remain owed. No new question or authority was supplied by this review; the pending asks and parked boundaries retain their existing status. If candidate bytes change after this capture, those changes require a new bounded recheck rather than inheriting this hash-bound verdict.

## Exact reviewed bytes

Final packet SHA-256 at report creation:

| File | SHA-256 |
|---|---|
| `README.md` | `45a66ab45f7440d4c362750cfd801ac773045a2ef12e5b05ad690aa0acd92548` |
| `AMENDMENT-CANDIDATE.md` | `9968ea755940f834fcc76e04eadcb82899f4bd7e19a4931ccf01e6bc5f873676` |
| `characterize_failures.py` | `92084e22756c1468c9bf56cc908e5324b8fcac3312e0d0d9922b16b64e33560f` |
| `failure-characterization.json` | `fca63cc01cf8ded900125ee8931749cba8bec31627cf9b3493eb258ac04144a5` |

Finite source SHA-256; all match the held failure-characterization:

| Repository path | SHA-256 |
|---|---|
| `packages/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/understand/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `packages/spine/understand/contracts.py` | `679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839` |
| `packages/spine/understand/runs.py` | `db6ee5b2522cb9da7f0a6859192837b70a67a7be0f6320faed100fbc1d22db0d` |
| `packages/spine/understand/client.py` | `7affff7973b5058c1202f24e8faa259eb337a909f02fb91e5cdc823d499286f8` |
| `packages/spine/understand/provider.py` | `655afe9a5720d628742cf849a1442ba014640a9b5f01bcbad86555768730b184` |
| `packages/spine/understand/pipeline.py` | `5737d224f79f50f9bf5ddafca119b462bef1f2b4d83d0616b4607ab21e3533e4` |
