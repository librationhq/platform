# Owned sealed-strand recovery entry

T0/off-cliff, exchange-only prospective source. No imports, application execution,
SQL, provider work, deployment or environment repair was performed. Independent
source review and actual owner/concurrency qualification remain pending.

This successor changes exactly the source-write import, one new
`_recover_sealed_strand_owned` wrapper, and `_understand`'s recovery call. The
original `_recover_sealed_strand` is byte-identical, including its completed-event
discriminator and ruled waiting-for-a-human behavior. The imported canonical
`_advance_to_triaged` is unchanged: it applies the existing model effect only
through its understanding-state CAS and raises when no row changed. It stages
no second completion event and never routes or replays a provider.

The wrapper requires an open, idle, autocommit legacy checkout and checks its
actual tenant without resetting any inherited GUC. It opens a fresh connection
using the explicit already-configured `draft_dsn`, enters the selected actual
`tenant_transaction`, then acquires shared source-write entry before calling the
old helper. No shared-to-exclusive upgrade occurs. The new owner rejects inherited
tenant/owner settings rather than laundering them. The original boolean is stored
inside the unit and returned only after owner exit and connection close. An owner,
query, fence, CAS, commit or cleanup error propagates to the existing per-card
failure path; that path does not replay the provider. A close failure can follow
an already successful commit, so lack of a reported success is not a universal
rollback claim. False retains the existing ordinary pipeline continuation.

`run_forever` already supplies its configured worker DSN through `draft_dsn`;
there is no connection introspection or ambient DSN discovery. The inherited
`_require_draft_database` name and drafting-specific missing-DSN error now also
serve this recovery entry. They remain unchanged rather than renaming the wider
worker interface. Arbitrary separate callers must still provide the correct
database; the wrapper does not independently prove two DSNs identify one cluster.

Static checks parsed the successor AST, compared the original recovery function
text exactly, restored every parent byte by reversing only the declared delta,
and found the normalized remainder AST identical. All other organs, ratification
query text, discriminator comments and counters are unchanged. These are source
checks, not tests or an independent implementation approval.

Shared source entry coordinates the selected participating source writers; it
does not serialize all staging/event publication, authenticate completion literals,
bind a completion to one exact machine pass or resolve multiworker selection
races. The unchanged CAS is the last write guard. Earlier queue selection, ordinary
machine start/step/seal/route phases and full import closure remain unqualified.
No new job, event, schema, role grant, retry schedule, automatic routing or policy
is introduced. The prior SQL-only ratification-visibility rehearsal is not evidence
for this Python wrapper. Required later evidence includes clean/invalid entry,
false/true/CAS refusal, owner/commit failure, source exclusion and parallel writers,
postcommit counting, and multiworker/publication schedules within a reviewed runtime.
