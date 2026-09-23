# Publication cleanup-only preparation

T0/off-cliff, delegated maker preparation. **Disabled and unselected.** This adds only an explicit local resource-custody operation to a copy of frozen candidate02 recovery. No target import, SQL, test/runtime, Git, canon or parked-package action was performed. Candidate01's worker scheduling/shutdown integration remains refused; neither this API nor its tests repair or select that integration.

`cleanup_fictional_publications(state, *, primary=None)` accepts only the exact `PublicationRecovery` type. It takes the existing mutex without waiting. Busy means `{'status': 'busy', 'cleanup': 'owned_by_active_sweep'}`; it neither reads the active connection nor steals its closure. No DSN, tenant, scope, time budget, scheduling or background service is introduced.

After acquiring custody, it invokes the existing `_close_owned` on the exact retained inactive connection. That helper alone clears the connection after its actual `closed` property confirms closure. The new operation never opens a connection, enters a transaction, scans, publishes, dispatches or edits durable data. Existing binding, cursor and finite-cycle upper key are untouched.

The result is a fresh safe dictionary: `status` is `cleanup_confirmed` or `cleanup_unconfirmed`; `cleanup` is `confirmed` or `unconfirmed`; and `connection_retained` describes actual current custody. A failure includes only the existing bounded `error_kind`, with no exception text, DSN, SQL, receipt, body, tenant or observation ID. Invalid arguments return `configuration_refused`/`unavailable`. A fresh state with no connection can truthfully report confirmed resource cleanup without claiming publication/debt completion.

An ordinary close exception produces an unconfirmed result. If actual close completed before a later return fault, the first result preserves that error even though custody is cleared; a later call reads fresh state and can confirm cleanup. Earlier returned dictionaries remain unchanged. This is transient local resource state, not a second durable queue or an error-history ledger.

Process controls retain the existing helper's precedence: with an already-active primary process-control object, a later close control is recorded by safe class without replacing it. The caller still owns propagation of its original object, normally `except BaseException as primary: cleanup(..., primary=primary); raise`. With no primary control, a newly raised process control propagates as that exact object, including when the supplied primary is an ordinary `Exception`. The API always releases its mutex. It does not swallow a new control, replay a previous control on the next call, or pretend to implement a complete worker shutdown.

Mandatory `Connection.close()` retains the existing native/OS-stall limitation. There is no numeric Q, wall-time preemption or repeated loop here: one close attempt per invocation, then safe result or exact control propagation. A future supervisor must separately own threads, shared shutdown bounds and other resource cleanup. It must not call the publication sweep merely to retry closure.

## Disabled focused witnesses

The six proposed methods inherit the existing qualified fixture but select none of its unrelated tests. They construct retained connections through the real sweep's upper-read owner on a fresh fictional tenant. Named trace faults at the real `psycopg.Connection.close` entry or return produce actual open/closed resource outcomes; no connection, SQL response, clock or `closed` property is replaced.

- Fresh-state and exact-type validation perform no work.
- Cleanup during an actual active sweep returns busy and leaves that owner's actual connection open; its own release closes it.
- A second failed close preserves the same connection; the following real retry closes it and returns fresh confirmed state without resetting scope/cursors.
- A fault after actual close clears custody but reports that invocation's error, followed by fresh confirmed status.
- At an actual caller exception boundary, the original control object survives a second close control and remains the object re-raised.
- A new cleanup control propagates exactly with no primary or an ordinary primary, and a later cleanup proves the mutex was released.

Within cleanup calls the fixture chains the actual outer profile first and additionally refuses sweep, owner, visit, connection-open, execute and discovery/read/publication function entries. Its trace callbacks only schedule an existing owner, observe native state, or raise explicitly named faults; they do not call product or SQL from suppressed callback execution. A future exact instrument must bind that outer guard, record lifecycle/assembly allowances, disallow provider/worker/fold entry, verify no new connections/SQL during cleanup, and check profile/trace restoration and actual thread/resource cleanup. The proposed map preserves the UNIT-v4 source08 baseline, changes evidence to candidate02, and adds recovery plus this test: 85 aliases, 11 empty initializers, the existing 163 SQL inputs. No finite launcher or enabling file is provided.

These tests remain unexecuted. Publication behavior, concurrent supervisor lifecycle, active-native-thread shutdown, persistent/unknown COMMIT, ordinary-arrival visibility, Q choice, worker/card integration and protective human consumption/delivery remain independent work. Root's independent review is required before any selection.
