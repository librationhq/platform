# Qualification outcome amendment — preparation and evidence

14 September 2026. **Off-cliff T0, report-only.** This packet prepares the
exact change identified by the preceding
[served-model review](../served-model-qualification-preparation-2026-09-14/README.md).
It edits no implementation, canon, safeguard, Registry row or parked package.
Founder answer 12 is settled; the [candidate](AMENDMENT-CANDIDATE.md) remains
unratified. The seven existing AskUserTool requests remain pending at this draft.

## What changed the next action

Simply adding an abstention cause would lose information when qualification
loss coincides with a refusal, failed stream or late response. The current
pipeline derives its aggregate causes solely from each final claim's single
`cause`. The existing H-1 attempt/stage distinction supplies the appropriate
place for the separate evidence. No ensemble or alternate provider is needed.

Tracing those paths also found an existing adapter gap:

| Fictional response sequence | Current result at the measured runner seam |
|---|---|
| Anthropic-shaped valid U4 answer | `U4Urgency`; one successful health sample |
| Anthropic-shaped empty reply with `stop_reason: refusal` | `invalid_output`; refusal marker is not interpreted |
| OpenAI-compatible valid U4 answer | `U4Urgency`; one successful health sample |
| OpenAI-compatible `finish_reason: content_filter` | `transport_error` with `failure_kind: content_filter` |
| OpenAI-compatible upstream-error control | `transport_error` with `failure_kind: overloaded_error` |

Command: `python3 exchange/qualification-outcome-amendment-2026-09-14/characterize_failures.py`.
Exit 0; **five named sequences, eight explicit source hashes unchanged**.
The [capture](failure-characterization.json) comes from the
[probe](characterize_failures.py). The actual stream reader, adapter callbacks
and provider factories ran against in-memory HTTP responses. The actual
AST-selected `_await_round` and actual `parse_response` classified their results.
HTTP/socket/watchdog, completed-slot wait and health storage were fakes.
Network connection methods were denied. No secret, corpus, database, real
provider or full worker was used.

These frames characterize current handling of the stated inputs. They do not
establish what a real provider emits today, protocol qualification, deadlines,
concurrency, persistence, queue ordering, a safety handoff or a real outage.
The OpenAI-compatible exception path returned no `CallResult`, so its identity
and usage did not reach that return seam. That is **not evidence of zero
production cost**: the pipeline's separate estimate path was not executed.

The source corroborates the distinction: `provider._assemble` ignores the
Anthropic-shaped stop reason; `client.openai_error_of` recognizes the filter;
`stream_call` raises `ProviderStreamError`; `_await_round` classifies that
exception as transport failure. The genuine `CallAborted("refusal")` branch is
expressible and remains separate; these actual factory paths did not reach it.
This packet does not assert that no other caller can produce a refusal.

An independent reviewer reproduced all five rows, differing only in timestamp,
without overwriting the held JSON. That reviewer also caught an inaccurate
probe docstring saying no platform imports were used. The correction now says
no worker/application bootstrap or full-platform execution: four actual
understand modules are imported. Only the docstring changed after the recorded
run; no runtime behavior was changed or newly claimed from that correction.

## Recommendation and alternative

**First choice: ratify the coherent attempt/outcome amendment and implement it
as one reviewed feature with its existing refusal-handling cure.** One new
runner-owned cause expresses qualification withholding. A trusted attempt
receipt preserves the independent observations needed by safety, qualification
and metering. A separate proposed late-observation event makes genuinely late
facts consumable without pretending to redo the original inference or erasing
its settled outcome. The candidate preserves existing health sampling, queue
thresholds, budgets, human authority and the single-call plan.

This costs more than a string comparison: adapter metadata and failure paths,
record validation, queue/safety consumers and races all require implementation
and meaningful runtime evidence. That cost serves concrete needs. A person
must not lose the protected refusal path, an operator must know why assistance
is unavailable, and a later verifier must distinguish what the model said from
what the system permitted. Fixing only success responses would leave those
journeys incoherent.

The configuration of qualification records is reversible prospectively. The
new event vocabulary and already recorded evidence are enduring commitments;
they must be versioned and independently reviewed before introduction. Retain
all old events and migrations. This is why the exact semantics are brought
forward before product changes. Runtime proof that an existing literal can
carry late observations without misrepresenting them or confusing consumers
would favor that smaller representation; merely storing another ignored flag
would not.

**Second choice: keep affected automated understanding unavailable and use the
existing human-handling path while revising this amendment.** This preserves
the selected qualification boundary and avoids an enduring schema choice
before it is satisfactory. It increases operator load, delays the complete
platform and still requires honest disclosure that model qualification is
unfinished. It is credible as an interim state, not equivalent completion.
Requested-name matching plus later drift detection was explicitly declined;
relabelling qualification failure as content refusal or transport error is
also inadequate. Those are not offered as equivalent alternatives.

No model, provider guarantee, price, operating threshold, paid service, secret,
staff appointment or real-data crossing is selected. The existing D11 grading
question remains separate. Source minimization and the parked P0 storage work
are coordinated dependencies, not authorization to duplicate or advance them.

## Affected implementation and acceptance boundaries

| Existing source | Required prospective work |
|---|---|
| `ARCHITECTURE.md` §§5.1, 5.1a, 5.7, H-1/H-3/H-4 | Append the exact ratified amendment and preserve historical identity/pass-through rules as history. |
| `understand/contracts.py` and `runs.py` | Add only the runner-owned cause; keep model-declinable causes unchanged; require trusted, attempt-bound qualification before accepted recording. |
| `understand/client.py`, `provider.py` | Preserve bounded identity, refusal, usage and failure observations on both return and error paths; correctly interpret qualified protocol refusal signals. |
| `understand/pipeline.py`, `router.py`, `worker.py` | Bind admission and acceptance; keep one stable attempt snapshot, truthful disposition, health accounting and cause union; gate late results and preserve human ownership. |
| New versioned migration, using 0002's event-literal mechanism and 0113's shared floor | Admit the proposed observation event and guarded qualification cause, with validated late-refusal consumption and no second queue rule. Migration numbering is assigned at actual implementation; shipped migrations are not edited. |
| `statespec/model.py` closed literals and refinement evidence | Carry the versioned event consistently. A ledger observation is not silently made a card-state transition. |
| `understand/spend.py::_priced_spend` | Its current total reads original `ai_runs` rows only. Add the linked-adjustment projection and consume it once per attempt under the existing run-month and pricing rules; an extra event alone changes no spend total. |
| `intake/intake.py`, `api/app.py::deflection_rendered`, `triage/release.py::confirm_handoff`, and the worker safety integration | Current inspected paths set the initial tripwire overlay, record an actually rendered deflection, and record a human-confirmed handoff. They do not establish a consumer of model-refusal observations. Implement the actual governed safety-signal consumer owed by C4-12/answer 20, covering both initial and late evidence, without treating a received event as proof that a person saw guidance or was handed off. |
| Existing relevant tests and full oracle | Replace historical mismatch acceptance expectations through the reserved safeguard lane, retain null/provenance honesty, and exercise actual integrated behavior. |

Paths in the table beginning `understand/` are under `packages/spine/`; it is
a change-impact map, not a claim that these changes are already made or that
this preparation read every existing consumer. The inspected current metering
and handoff entry points above locate the required integration work; they do
not qualify it. The implementation manifest must name the actual new consumer,
its callers and authorization/projection boundaries, and its ordinary code
review must verify those joins. No new named oracle row is proposed.

The later acceptance suite must establish:

* Actual stable/mapped qualified identity succeeds; insufficient, conflicting,
  expired, revoked or inapplicable qualification blocks both direct recording
  and dependent use. Explicit fictional records cannot enable production bypass.
* Admission blocks take no wire/health sample; completed withheld responses,
  real failures and owned probes follow the exact one-sample rules.
* Refusal plus identity loss or a later broken stream preserves each fact and
  the required safety path. Unqualified positive claims never become actions.
* U1 loss, a lone non-U1 loss, three/four distinct degraded steps, structural
  U5 exclusion, non-LEP intake, strongest merged-card tier and recovery leave
  the shared queue at the stipulated rank in both consumers.
* Early card visibility, attempt expiry, late refusal, duplicate observation,
  concurrent withdrawal and a human-edited/moved card cannot rewrite settled
  outcomes, lose responsibility, or introduce unauthorized sends.
* Actual usage, estimates and later adjustments remain distinct and sum one
  attempt once; foreign-tenant and unauthorized receipt/qualification writes
  are refused; protected material does not leak into evidence or projections.

These are future acceptance conditions. The five current-code sequences prove
none of those integrated candidate behaviors. The full oracle, independent
implementation review and real sandbox/provider qualification remain owed.

## Status

The exact candidate is undergoing independent semantic/evidence review. It is
not a founder ruling, a committed authority record or implementation approval.
No new AskUserTool question has been sent at this draft. Dependent reserved
changes remain stopped; independent authorized preparation may continue.
The approval cure and all four campaign packages remain unchanged and unlanded
by this work. Doctrine's HOLD remains the founder's alone.
