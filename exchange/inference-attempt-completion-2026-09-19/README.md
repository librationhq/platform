# Owned inference completions — preparation

T2 preparation under the founder's ratified Q5 direction. This packet changes
no product, canonical document, schema, threshold or landing. The initial eight
test methods were written before the candidate; independent source review led
to five additional cases. Static AST parsing passed; no test or target import
has executed.

`candidate01/pipeline.py` is a complete successor to the selected retained-pass
pipeline (`6c80bf368e17197a444962bdd56610b81c498a6519cc1cd661f56df148c2772c`).
It requires the companion complete client/provider candidates under
`inference-transport-observations-2026-09-19`, including `WireObservation` and
the shared closed `ERROR_CODES`. The root client is not a compatible selection.

The caller now owns transient immutable JSON output bytes and a single frozen
completion. Exception objects, tracebacks and mutable returned output containers
are not stored in that completion. The waiter captures one outcome before
health recording; subsequent metering reads that same snapshot. A completion
later than the shared hard deadline cannot be accepted just because its flag
is set when a sibling is eventually collected. Card visibility still hands the
pending call back without settling it. Existing liveness policy and budget
values are unchanged.

Missing input and output usage are estimated independently, preserving an
observed counterpart. Split prompts count the characters of both turns.
Closed diagnostic codes replace arbitrary exception text. A timely completed
refusal enters the existing refusal disposition. A refusal observed together
with a transport failure retains the failure and also enters the existing
pipeline cause summary, without counting the step twice.

The regression witnesses cover nested mutation after return, an already late
sibling, return after settlement, partial actual usage, split prompts,
exception mutation, arbitrary error text, unsupported output objects, partial
usage in the other direction, card-deadline re-await, observation-bearing
refusal/failure and prevalidated positive output compatibility.
They use fictional call seams and owned bounded threads; they do not replace
product callables, clocks, budgets or breaker settings. A finite independently
reviewed source/runtime selection is required before execution.

This is not a durable attempt protocol. Terminal/health atomicity across
processes, current qualification, request-generation binding, actual accepted
run association, reconciliation and the linked late refusal/metering consumers
remain unfinished. Late completion is retained transiently beside its original
settlement but is not yet durably consumed. The legacy row has one aggregate
estimated flag and 32-bit token columns; signed-64 observation values alone do
not solve those storage limitations. Existing raw served-identity recording
also needs the qualified, minimized persistence boundary. No real-person use,
provider qualification, full oracle or completed Q5 claim follows.
