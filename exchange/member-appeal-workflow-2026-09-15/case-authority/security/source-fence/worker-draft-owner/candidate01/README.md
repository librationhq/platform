# Worker draft transaction preparation

T0/off-cliff exchange-only source preparation. No imports, tests, database,
worker, provider, send, deployment or landing ran.

This capture selects the complete member-card-proof-recovery worker as its
parent, retains its checkpoint import, `_seal` and trust wiring, and composes
the exact prepared liveness-compatible `_dispatch` plus its historical module
append. The new module append corrects the inherited claim that folding is last:
chain follows dispatch and precedes ratified/stale/page/mark. Source preservation
is not combined dependency or runtime qualification.

The two concrete draft callers, `_understand` and `_route_ratified`, now use one
small `_assess_and_draft_owned` adapter. `run_forever` passes its existing explicit
service DSN through `beat`; no credentials are reconstructed from connection
metadata and no environment fallback or new account is introduced. Direct beat
callers may omit that new optional argument, but each configured affected organ
then reports the existing explicit error form before querying its queue, calling
a model or routing a card. The internal organ methods require the keyword and
reject non-string/blank values immediately. Other organs keep running under the
existing isolation contract. Direct callers and tests must supply the argument
when they intend those organs to work. `run_forever` owns it, so it is not also a
caller-supplied entry in `**seams`.

Immediately before the new checkout, the actual worker connection must be idle,
autocommit, open and in the requested tenant. No existing context is cleared or
converted into an owner. A new connection uses the supplied DSN, then the selected
actual tenant_transaction owns exactly the deterministic assess-and-draft call.
The selected draft-entry factory acquires source X before assessment, lineage or
parent locks, including a zero-recipient seal. Nested writers are savepoints;
owner rollback and connection close happen before the per-card error catcher.
One draft's writes now commit or roll back together. Earlier model, route and
other organ commits survive. Provider, routing, send and proof loops are outside
this owner. No operator callback or new human authorization policy was added.

This does not solve all worker integration. In particular, an already-routed card
whose draft fails is not automatically revisited by these two queue predicates;
its visible per-card error is not a durable recovery mechanism. New checkout,
source acquisition and commit failures must be included in that recovery work.
Likewise, the supplied route result (owner/entities/urgency/safety flag) was read
before the new source fence. The fence serializes the factory's own database reads
but does not retroactively prove the earlier route/claims current. Current-source
validation or a properly bound handoff remains owed. These are concrete workflow
obligations, not claims resolved by an owned transaction.

The explicit DSN is trusted service configuration. Its identity/credentials,
ordinary-role grants, connection/statement deadlines, connection overhead, all
participating writers, lock schedules, full module/import closure and operational
retry behavior remain unqualified. Inherited tenant options on a new connection
are refused by the owner rather than silently repaired. The original worker
connection remains session-scoped for its unmigrated organs. No whole-worker
READ COMMITTED ownership, bounded-wait, idempotence, safety or production-readiness
claim follows from this capture. Parked packages and founder gates are unchanged.
