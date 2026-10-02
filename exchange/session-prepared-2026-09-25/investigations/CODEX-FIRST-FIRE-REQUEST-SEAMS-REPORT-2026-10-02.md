# First-fire request seams: static investigation

**Status:** T0, off cliff, report-only. No product writes, imports, tests, runtime, provider calls, credentials, configuration reads, or held-source access.

**Conclusion:** The admitted code contains a real Anthropic transport and a real worker caller. It does **not** establish the proposed canonical per-step Haiku/Sonnet request binding or a bounded first-fire command. The worker imports the held router, selects one model for the whole pass, and runs a queue-processing beat. The public lower-level seams can accept an explicitly assembled callable, but that bounded producer and its controls remain to be supplied and independently checked.

All presented policy questions are now answered. Q22 remains unasked and full-cost gated. This investigation grants no fire or model authority and does not accept the separate official-model-facts report awaiting independent review.

## Provenance

Read the complete saved brief:

`exchange/session-prepared-2026-09-25/briefs/CODEX-FIRST-FIRE-REQUEST-SEAMS-2026-10-02.md`

- Bytes: **3,569**
- SHA256: **75ad350bdf78b25a82810d615187dcac78c3a1ef3ceee450f29804297e9ba713**

Product evidence came exclusively from exact `git -C C show origin/main:<path>` reads. Opening and closing `origin/main`:

**f05c1bc6be77437b03643cf3e9b7aac83a8eb36b**

The first admitted sources were client/provider/runs. Followed their literal pipeline/worker/walk/spend/prompt references through bounded source spans. No directory listing or broad source sweep was needed. Entire router and held cost SQL remained excluded, including recovery and projections.

## Concrete source and attempt matrix

All paths below are repository-relative blobs at the commit above.

| Seam | Implemented mechanism and evidence | Remaining binding or control gap |
|---|---|---|
| Transport | `packages/spine/understand/client.py:509–678` constructs `http.client.HTTPConnection` or `HTTPSConnection`, connects, issues one JSON POST, and reads SSE `data:` frames. Anthropic adapter requires `message_stop` for terminal completion. Frame and accumulated-stream bounds are enforced. | This is a real transport implementation; this inspection establishes no live execution. The arbitrary injected `call` accepted by the pipeline need not use it. |
| Anthropic API | `provider.py:58–60,107–167` defaults to `api.anthropic.com:443`, TLS, `/v1/messages`, header `anthropic-version: 2023-06-01`, and API-key header. | Factory checks only that its supplied key is nonempty. That check does not establish funding or fresh fire consent. Its host/port/TLS overrides are arguments; the factory itself does not enforce loopback-only overrides. Claimed additional restrictions in held `build_call` remain unverified. |
| Actual request body | `provider.py:133–154` emits `model`, `max_tokens`, `stream: true`, one user message, and a top-level `system` field when supplied. `Prompt` preserves system/user separation through `_turns`, lines 34–50. | No model-version field, explicit thinking control, cache control, output schema, or `output_config` is emitted by this factory. Effective provider defaults remain separate from this implemented request shape. |
| SDK and schema | Provider uses standard-library HTTP and `json.loads`, not Anthropic SDK `messages.parse`. `runs.py:468–473` applies `CLAIM_TYPES[step].model_validate` locally after response receipt. Malformed JSON is returned as text and becomes invalid output. | Local Pydantic validation is implemented; provider-enforced structured output and SDK schema transformation are not implemented in this inspected factory. The selected SDK/structured-output proposal cannot inherit evidence from this raw transport. |
| Model argument origin | Factory closes over its supplied `model`; `step` does not select another model. `worker.py:2037–2044,2145–2179` obtains a wildcard route when `model=None`, passes `model[0]` once to `build_call`, and supplies `model_for=lambda step: model`. | Worker source binds **one model to every step of the pass**. Canonical Haiku/Sonnet per-step selection is not realized by this caller. Actual route-row values and held builder behavior were not inspected. An explicit model tuple is an override, not evidence of canonical selection. |
| Output cap and reasoning | `worker.py:1921` defines `MAX_TOKENS_PER_STEP=2048`; lines 2163–2173 pass it, first-progress 6 seconds, hard timeout 30 seconds, and `reasoning_effort="medium"` to held `build_call`. Public Anthropic factory requires and emits `max_tokens`. | The public factory supports a cap argument, and worker passes 2048 to its builder. Their connection through held code is unverified. Public Anthropic factory does not accept or emit `reasoning_effort`; no Anthropic thinking translation is established. Worker’s accompanying historic price arithmetic is not a current maximum proof. |
| Retry and fallback | Public Anthropic factory invokes `stream_call` once. Client has no automatic retry loop. Pipeline `_run_step`, lines 318–357, invokes the supplied `call` once per dispatched step. | These inspected layers add no retry or fallback. The supplied callable, particularly held `build_call`, could contain behavior this investigation cannot establish. “No SDK retry” follows for the raw factory; “no retry anywhere in the running process” does not. |
| Per-pass attempts | `pipeline.py:169–170,198,1685–1739` defines rounds U1; U2–U5; U6–U8. U5 is structurally skipped before health admission and thread creation. Each remaining admitted step gets one daemon thread. U1 gating can terminate later rounds. | At most seven calls to the supplied callable are spawned in one pass. This is a bound on seam invocations, not proven provider-request multiplicity inside the callable. It is also not a monetary bound. |
| Timeout and cancellation | Client watchdog shuts down its socket on its own deadline. Pipeline `_await_round`, lines 545–681, records failures; card-deadline handling at 1740–1759 re-awaits **the same slots**, without creating another call. | Pipeline wait expiration alone does not cancel an arbitrary injected callable. Its daemon thread can continue. Client socket shutdown establishes local termination behavior, not provider billing finality or zero unresolved exposure. |
| Usage and served model | `provider.py:63–104` reads initial `input_tokens`, latest cumulative `output_tokens`, and provider `message.model`. `CallResult` carries these through pipeline slots to `runs.record_step`. | Cache categories are not extracted. Missing usage is not an invoice or settlement result. Requested model and provider echo are stored separately; echo absence does not establish agreement, and echo is not a serving-implementation fingerprint. |
| Recorded run | `runs.py:552–561,670–681,691–707` records requested ID/version, prompt hash, inputs, output, input/output counts, estimate flag, latency, provider and served-model echo. | No per-provider-request attempt identity, full cache-category usage, monetary incurred charge, unresolved exposure, reservation, or settlement field is supplied by this seam. A recorded U-step is not necessarily every billable provider attempt. |
| Monthly spend gate | `pipeline.py:1647` checks before the pass. `spend.py:123–176,193–205` sums recorded token quantities using latest ratified pair prices or fallback rates, then compares month-to-date spend with the ceiling. | This is retrospective admission based on recorded spend. It does not reserve the proposed pass’s maximum, project its charge before admission, or enforce a cumulative first-fire envelope. Cached counts are absent from its sum. |
| Running-process entrypoint | `worker.py:2361–2467` exposes `python3 -m packages.spine.worker [--once] [--interval N]`, assembles understanding at boot, then calls `run_forever`. Lines 296–298 import held router symbols. | Existing worker command is statically identified, but importing/running it is outside this task’s walls. It is not a closed rehearsal command. |
| Queue and re-execution | Worker uses `CARDS_PER_BEAT=10`; `_pending_cards`, lines 474–478, selects tenant cards in `received` or `understanding`. `_understand` loops them, calls `understand_and_route`, and can draft afterward. `run_forever` repeats beats unless `once`. | `--once` means one beat, not one card or one request. Previous partially completed passes can be selected again. No inspected CLI option supplies a closed fictional cohort, a total provider-attempt limit, or a first-fire charge ceiling. Other worker organs also run. |

## Concrete defect affecting missing-usage estimates

**The production prompt’s input estimate counts tuple fields instead of characters.**

The source chain is direct:

1. `runs.py:95–130` defines `Prompt` as a two-field `NamedTuple`: `system`, `user`.
2. `prompts.py:712–713` returns that `Prompt` for the production builder.
3. `pipeline.py:320` assigns `slot.prompt_chars = len(prompt)`.
4. When input usage is absent, lines 1819–1822 assign:
   - `tokens_in = max(1, slot.prompt_chars // 4)`
   - `tokens_out = slot.out_chars // 4`
   - `tokens_estimated = True`

**Static consequence:** for the production `Prompt`, `len(prompt)` is 2, so this branch estimates **one input token regardless of the system/user text lengths**. No product execution was used to derive this.

Further limitations remain even after correcting that defect: character division is an estimate, reasoning deltas are omitted from `chars_in_events`, and `CallAborted` does not carry received frames for partial-output counting. The present estimate cannot support a proved maximum or complete incurred-charge account.

## Real mechanism versus fake evidence

Three different things must remain distinguishable:

- **Bare-output fake:** pipeline accepts an ordinary output object instead of `CallResult`; it provides no provider usage or served-model echo. Its missing-usage branch can create flagged estimates.
- **Real factory against local fake server:** injected host/port/TLS can exercise the actual HTTP/SSE assembly and transport. This can establish request shape and failure handling against that server.
- **Funded provider execution:** neither the implementation’s existence nor statements about historical witnesses establish this assignment’s configured, served, billed, or settled facts.

Provider’s opening statement that nothing in production builds a real call is stale relative to the visible worker assembly. Conversely, worker docstrings asserting router guarantees cannot substitute for inspection of the excluded implementation.

## Smallest remaining producer and controls

The lower-level public seams are structurally usable: `make_anthropic_call(model=…, max_tokens=…, …)` returns the callable shape that `run_pipeline(call=…, model_for=…, …)` accepts. The pipeline also accepts an explicit card ID and prompt producer. That is enough to identify where a bounded producer can attach.

**The admitted existing worker entrypoint is unsuitable as that producer:** it imports held code, uses a wildcard model for the entire pass, selects queued cards, and performs additional worker actions. This finding makes no claim that another suitable entrypoint is absent elsewhere.

The smallest concrete missing work is:

1. **An exact unheld producer binding:** closed fictional card/cohort and repeat count; explicit per-step canonical model IDs/versions; actual public factory or selected SDK path; matching `model_for`; request schema and output/thinking/cache settings.
2. **Attempt controls at the callable boundary:** count each actual provider request, enforce retry/fallback/re-execution limits, prevent further admission after the finite limit, and preserve charge uncertainty when local execution ends.
3. **A charge envelope beside the existing meter:** account for the proposed request maxima, already incurred charge and unresolved exposure before admission; preserve provider usage categories; correct the tuple-length estimate defect. The retrospective monthly gate is insufficient for that function.
4. **The R138/R143 evidence sequence:** first make the exact producer and controls reviewable through local fake seams, then supply the exact proposed command, expectation and proof for fresh founder fire consent. No credentials need to be revealed to prepare that artifact.

These are concrete implementation and evidence gaps. They are not reasons to defer ordinary public model/pricing facts or ask the founder another routine engineering-choice question.

## Source fingerprints

| Canonical source | Bytes | SHA256 |
|---|---:|---|
| `client.py` | 33,457 | `7affff7973b5058c1202f24e8faa259eb337a909f02fb91e5cdc823d499286f8` |
| `provider.py` | 16,149 | `655afe9a5720d628742cf849a1442ba014640a9b5f01bcbad86555768730b184` |
| `runs.py` | 38,195 | `1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac` |
| `pipeline.py` | 116,075 | `cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2` |
| `worker.py` | 142,549 | `8402f79f3c37fbe1f4123717f9700fdabded45e60ce74220da62321376190d3d` |
| `walk.py` | 13,401 | `a3a2302da83f292abb816ac387052947c411ad8bf14c87c1bfdd5e9430fbc9f3` |
| `spend.py` | 11,039 | `7344284c6b50cd1592668539f156f2004c778a0a4b18af9ee820762b17a641d0` |
| `prompts.py` | 41,007 | `de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e` |

**Recorded stop:** finite source investigation complete. No command armed or executed; no fire readiness claimed.