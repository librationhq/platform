# Publication recovery candidate01 — independent source/test review

T0, off-cliff, report-only, 2026-09-23. I made none of these source or test
inputs. No target import, database, test, instrument, Git or parked-package
operation was performed. **REFUSED for selection in its present form.** The
fairness defect affects the module; two additional defects block the proposed
worker integration. Existing Q5 unit acceptance is not acceptance of this sweep.

## Exact basis

- `BINDINGS.json`: `f6cbe5c469a4b66e5f33338979f86a0acdfdfd5b4f98653edec2f699375139ff`.
- `source.patch`: `09722d331290cfe873b77495b87b6ccb476171973aa9503ee1d4055f331727eb`.
- `candidate01/publication_recovery.py`: `68a90a6e03979f1f5e5ed91fdb5bedfeee5d114d00fb64cca96cdbfb277bc8c7`.
- Disabled test draft: `1c886a9d23aac22a0d3db2198b8dd851180e0313f1a47dbfc2e542d2977f8621`.

I rehashed all 101 bound reference occurrences / 96 distinct paths, with no
mismatch, parsed all 85 proposed Python modules (11 empty packages), and
reproduced the full four-file unified patch exactly. Against unit preparation
v4, only the three declared aliases change and the two declared aliases are
added; none is removed. Existing 163 SQL inputs are retained, with one declared
disposable fault fixture proposed. No finite execution selector exists here.
All old evidence function ASTs remain unchanged; pipeline changes only its
runtime class/import; worker changes only `_understand` and `beat`.

## Findings and minimum cures

**F1 — P1: continuous higher arrivals can permanently starve old debt.**
`publication_recovery.py:147–195` wraps only after an empty continuation or a
consumed short page. Once an old refused/unconfirmed item is behind `_after`,
an ongoing stream that keeps each continuation page full prevents either
condition. The old item remains unreachable after its fault is removed. An
observation committed later with a key below the cursor has the same problem.
This contradicts the module's fair-visit claim and the interface's promised
revisitation; preserving the row alone does not cure starvation.

Retain an actual scope-bound upper key for each finite traversal. Discover that
key through the same scoped unpublished anti-join, enforce
`after < key <= upper`, and clear both scheduling keys when that finite range is
exhausted. The next traversal then sees older failures and below-cursor commits.
An empty initial range is a read snapshot, not enduring zero debt. Keep the
single deadline and actual-visit advancement; neither cursor is publication
proof. A blind page quota can instead starve the high tail. The current
33-item poison test demonstrates progress through a finite tail, but cannot
discriminate this defect. Add a finite, actually orchestrated continuing-tail
case that would keep candidate01's pages full while the old failure becomes
publishable; also retain a specific below-cursor commit witness.

**F2 — P1: publication precedes urgent work without sharing its clock.**
`worker.py:508–514` can spend five seconds sweeping before `_pending_cards`
(`:523`) or a new `run_pipeline` invocation. Pipeline creates `started_at` only
at `pipeline.py:1810`, then derives its 4.5-second landing deadline from that
later instant. Publication delay therefore lies outside the fallback clock.
An already waiting report can consume the entire ratified per-report AC-5
allowance before its understanding path even starts. The existing 30-second
beat and previously failed visibility evidence do not authorize adding this
delay. `GROUNDWORK.md:238` and `exchange/MERGED_FLOORS_PROPOSAL.md:57` retain
the individual five-second degradation requirement.

First qualify the corrected durable sweep as a separate module, leaving this
worker integration unselected. Its eventual scheduler must protect urgent
visibility work: either an explicitly owned independent scheduling path with
the same database/cleanup bounds, or a demonstrated shared urgent-work budget
and visibility priority. Merely moving the sweep to the end of `_understand`
does not protect a report arriving during that sweep. Do not reset the report's
deadline, enlarge it, or turn this prerequisite into an intake-visibility claim.

**F3 — P1: worker shutdown does not assume custody of the new connection.**
The module correctly retains its exact connection after failed close, including
a first process control followed by a second close control. However,
`run_forever:1779–1878` only reconciles the old runtime owner and closes the main
worker connection. `fictional_recovery_status:309–332` and
`fictional_cleanup_diagnostics:335–339` do not include `_publication`.
Consequently a once-run with an ordinary sweep-close failure can return with
that connection still open, and a control unwind has no final publication
cleanup retry or publication diagnostic. The next-sweep retry is not a shutdown
path. This is not a defect in preservation of the original control by the
standalone sweep; it is missing integration of its new resource obligation.

Add a bounded, separately locked publication shutdown operation that attempts
only its own retained connection, reports uncertain cleanup separately, and
preserves the original process-control object through a secondary cleanup
failure. Do not sweep/publish fresh evidence merely to close a connection, steal
an active sweep's connection, or fold publication debt into receipt semantics.
Exercise normal `once`, original-control/secondary-close failure, and subsequent
actual confirmed close with the existing worker shutdown guards intact.

## What the inspection does support

The scope-bound page query preserves tenant admission, scope checking and the
durable observation/publication anti-join. Its exact paired key ordering and
typed aware timestamp/UUID avoid a fabricated consumption marker. Existing-row
publication is independent of the receipt reconciler's early successful read,
current card head, human ratification and current qualification.

Each visit owns a separate deadline connection/tenant transaction for read,
write and at most one uncertainty read. An unsuccessful initial read cannot
authorize a write. Retries preserve the original observation UUID; an actual
association is the success witness. There is one shared monotonic five-second
budget, not 32 independent budgets. Mandatory local close may still run during
unwind; the packet honestly does not promise preemption of arbitrary native or
Python stalls. First-control preservation and same-state exclusion are coherent
in the inspected local paths. Results carry bounded class names, IDs and phases,
not exception prose, observation bodies, credentials or delivery assertions.

All eight proposed methods were read, including inherited fixture guards and
the actual COMMIT/idle relay. The relay selects the exact original tenant and
observation Bind, drops a real COMMIT acknowledgment once, and the test requires
one association/event with unchanged original attempt evidence. Controls target
actual frames; the second close-control test deliberately reinstalls tracing
from the still-active profile after the first trace exception disables tracing.
Callbacks inspect/schedule/inject named controls and do not invoke product
functions. The active-reconciliation test witnesses `runtime_busy`, not an
uncommitted receipt. The SQL poison trigger is restricted to the declared
fictional tenant/runner and selected publication IDs, without replacing a
product function. Fixed thread/peer waits make failure finite; they establish
no timing result until exercised.

These are useful disabled witnesses, not the full integration suite. The
README's remaining cases—real unresolved receipts beside durable debt,
raw-staging cleanup, complete beat surface and connection-open/control edges—
remain owed, together with F1–F3's discriminators. No test ran in this review.
