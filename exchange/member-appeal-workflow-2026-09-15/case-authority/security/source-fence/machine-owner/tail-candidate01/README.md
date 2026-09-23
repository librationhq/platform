# Prospective atomic machine tail

T0/off-cliff, exchange-only implementation preparation. No target imports,
providers, SQL, services, tests, integration or landing ran. The author prepared
the design and these sources; independent implementation review is still owed.

`understand_route_and_draft` explicitly replaces the old route-only walk entry.
There is no fallback alias, flag or callback mode. Its caller must adopt the
new name/contract. The named worker import/call is updated; other callers and
fixtures need deliberate inventory/adaptation before integration. No broader
caller scan was performed.

`run_pipeline` returns before the tail owns a transaction. The tail invokes no
provider call or wait; the prior daemon/timeout design does not establish that
every abandoned provider thread has completed. Sticky `landed=True` and
human-review exits retain their existing behavior and return `draft=None`.

The private deterministic helper checks the explicit persistence DSN and legacy
idle/autocommit tenant context, then opens a fresh connection and the selected
actual tenant owner. Source X precedes the unchanged advance CAS, actual route
resolution, and Assignment-only assessment/drafting. The selected route/draft
hooks reenter this owner; their nested transactions remain savepoints. Top-ranked
U3 entity, U2 leaf, U4 urgency/safety_adjacent, assigned owner, supplied clock and
calendar window are carried unchanged. Routing exceptions commit their existing
human queue with no draft. Zero recipients commits the actual assessment with a
null notice ID. The result returns only after owner commit and connection close.

Worker consumes this actual `draft` result instead of invoking a second factory.
The exact parent contained only one call to `_assess_and_draft_owned`; its unused
definition is removed only in this successor. Direct `assess_and_draft` remains
imported for the unchanged human-ratified tail. `understood` now counts completed
walk returns: a draft/commit refusal can leave durable pipeline records without
incrementing that counter. It does not mean no model work occurred.

A definite tail rollback leaves the earlier pipeline completion and understanding
card for existing narrow recovery: unclaimed triaged, waiting clock, named human
ratification. There is no provider replay or automatic retry of the failed draft.
Uncertain commit/close failure is not proof of rollback. No new event, schema,
job identity, source-reconstruction query or policy is introduced.

The selected pipeline is bound unchanged, not copied. The advance and both
recovery functions remain byte-identical; 27 worker definitions are unchanged.
Both exact parent patches and syntax were checked without importing targets.
Prior recovery tests remain bound to their original worker and are not passes
for this successor.

Source X does not establish earlier claims' freshness against a changed graph,
complete membership/declaration/publication participation, or a coherent exact
pass. Pipeline's session lease already ended before this tail. Matching explicit
configuration does not prove arbitrary DSNs name one cluster. Connection/fence
latency, concurrency, deferred failures, runtime/import closure and full caller
compatibility require separate evidence. Nothing here repairs the unavailable
runtime or qualifies production use.
