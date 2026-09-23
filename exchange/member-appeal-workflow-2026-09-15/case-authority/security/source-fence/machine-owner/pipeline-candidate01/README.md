# Prospective pipeline persistence ownership

T0/off-cliff, exchange preparation only. Root authored this candidate against the
named public pipeline/walk sources and the frozen recovery worker. No target
imports, application tests, providers, services, product edits or landings ran.

The worker's existing explicit `draft_dsn` becomes the required
`persistence_dsn` argument at walk and pipeline entry. Missing/blank configuration
and invalid legacy tenant/connection state refuse before acquiring the card
lease or attempting failure landing. No environment lookup, connection-metadata
DSN recovery, tenant reset or legacy write fallback is added.

One private context helper owns a fresh, idle autocommit connection, the selected
actual tenant transaction, and shared source entry. Four existing persistence
boundaries use it: start-state CAS, deadline landing, per-step recording, and
terminal pipeline staging/optional human-queue CAS. The spend-ceiling and
construction-failure paths carry the same argument. The existing record-step
savepoint is inside this outer owner. Returns and the `landed` flag follow owner
commit and connection close; an early return from the start-state CAS still
unwinds both contexts first.

Model callbacks, prompt construction, provider dispatch/waits, graph/taxonomy
reads and breaker operations remain outside these owners. The legacy session
retains the unchanged advisory card lease. `model_for` and payload construction
precede the relevant persistence context. Original SQL predicates, literals,
claim parsing, deadline values, grading, failure classification and best-effort
failure suppression are unchanged. Historical comments describing the previous
autocommit writes remain historical; the four current write bodies explicitly
use the new owned transaction.

## Evidence and limits

Root read the independent design and all three patches, checked named bindings,
parsed syntax without importing the modules, and compared every untouched
top-level definition byte for byte. Prompt-builder bodies and their import
closure were not investigated or changed. A first in-memory preparation attempt
stopped on an unmatched parenthesis before any candidate source was written;
the corrected preparation passed syntax parsing. These are source checks, not
application execution or qualification.

The fresh connections add connection/commit cost. Connect and source-lock waits
may delay the deadline landing. Checking the legacy session cannot atomically
bind a separate writer's commit to survival of that session's advisory lease.
No durable pass identity, source-read snapshot consistency, whole-writer
participation, multiworker recovery or timing guarantee is established.
Suppressed failure landing remains best effort. Close failure can follow a
successful commit and is not evidence of rollback. Explicit matching worker
configuration does not prove that arbitrary caller-supplied DSNs name one
database cluster.

The successful post-pipeline walk advance/route and subsequent draft still need
their own coordinated owner. This candidate does not make that flow usable with
the selected guards. Other direct callers and old test fixtures must be adapted
to the required argument when integration is authorized; no broad call-site scan
or silent compatibility fallback was performed. Selected dependencies and their
full runtime closure remain separate obligations. The prior seven recovery
tests remain bound to their original worker, not this successor.

Independent review and focused actual PostgreSQL tests remain owed. This packet
does not authorize dependency repair, integration, oracle execution or landing.
