# Recorded-beat observer: fictional local source contract

This independent process observes `spine.tenants.last_beat_at`. That column
records completion, including beats whose organs failed or were unconfigured.
The observer does not identify the writer process, prove a deployment generation,
measure health, restart a worker, or reach a person. Since 0135 it does page the
campus's on-call seat when beats stop (see the alarm section, below): a page row
through the page lane, delivered over a fake SMS seam to the roster's named seat.
Every wire here is a fake, so that still reaches no person. The public `/healthz`
is unchanged; the console gains one gated read of the alarm's facts. No real alert
adapter or deployment exists here.
G-J4-c remains subject to separate review and admission; this document admits no
witness and promises no detection deadline or human response time.

## Entry and exact exit contract

Invoke `python -m packages.spine.operations.beat_watch COMMAND --config FILE`.
Commands are `init`, `run`, `status`, and `export`. `status` and `export` both
produce the complete versioned historical JSON artifact from a fresh read-only
reader. They do not certify that an observer is currently present.

| Exit | Meaning |
| --- | --- |
| 0 | Explicit initialization/readback succeeded, or the observation loop completed normally. Stale/unreadable source and refused/unknown/exhausted alerts may all accompany this exit. |
| 2 | Required configuration or invocation refused. |
| 3 | Required journal/storage unavailable, invalid, mismatched, already initialized, or failed during use. Acceptance may have happened before a failed result commit. |
| 4 | Another observer holds the process-lifetime lock. No probe or submission is performed by the refusing process. |
| 5 | Unexpected runtime failure. No source/receipt success is inferred. |

The standing loop has no default stop. `--once` executes one observation;
`--samples N` and/or `--run-budget SECONDS` give it a natural finite lifetime.
All use the same loop. The budget bounds admission of another observation, not
preemption of an in-flight probe or submission; each has its own bounds. Fresh
`--once` invocations cannot accumulate monotonic corroboration across processes.
There is no readiness endpoint or default monitoring mode.

## Required configuration

The JSON file contains exactly these fields, all explicit:

- `observer_id`, `tenant_id` (canonical UUID), `configured_generation`,
  `enabled` (boolean), `expected_since` (timezone-qualified timestamp), `mode`,
  `state_dir`, and `policy`.
- `mode` is `observation_only` or `fictional_local`. Only the latter permits
  messages, and additionally requires `receiver_id` and an absolute
  `socket_path` of at most 100 encoded bytes. Observation-only has no sink.
  There is no URL, redirect, proxy, provider plugin or ambient sender credential
  path. This source unit targets Darwin/Linux Unix-domain sockets and flock.
- `policy` has `policy_id`, `poll_seconds`, `stale_seconds`,
  `corroboration_seconds`, `startup_grace_seconds`, `clock_tolerance_seconds`,
  `connect_timeout_seconds`, `statement_timeout_seconds`, `io_timeout_seconds`,
  `retry_seconds`, `max_attempts`, and `alert_unavailable` (boolean).
- Durations must be finite and positive except grace and clock tolerance may be
  zero. Corroboration must not exceed stale duration. Connect timeout is an
  integer from 1 through 60; attempts an integer from 1 through 100. These are
  input bounds, not ratified timing policies. No production values are supplied.

`run` also requires `BEAT_WATCH_DSN`. It must name one numeric source address
(`hostaddr` or numeric `host`); service indirection and multiple hosts are refused.
This excludes DNS/multi-host wait ambiguity in this bounded unit. The connection
uses explicit connection timeout, statement timeout and per-operation libpq read
wait deadline. A fresh read-only session sets the ordinary tenant context, calls
`tenancy.assert_session_tenant`, then reads tenant identity, nullable mark and DB
clock in a single explicitly tenant-filtered query; that probe session stays
read-only (`default_transaction_read_only=on`). Since 0135, in `fictional_local`
mode with `enabled` true, a second, ordinary session on the same DSN and role
writes the observer's mark, the alarm's page and the delivery pass's rows (see
the alarm section). No new grant occurs: that session holds what 0116's
`spine_app` holds (witnessed on a login role with exactly that membership, RLS
binding). Observation-only and disabled observers write nothing to the monitored
database, so a read-only role suits them. `fictional_local` with `enabled` true
now needs a role that can write: on a role that cannot, the observer keeps
observing and sending its fictional messages and journals each refused write by
its type, claiming no page.

Errors never echo configuration values, DSN, credentials or contacts. Persisted
config snapshots and fingerprints exclude DSN and filesystem/socket paths.
Configured generation is only a label; the observed tenant and mark are separate
facts. Source generation, expectation or policy changes require restarting with
a changed file. Each new snapshot and change is retained, never relabelled over
old decisions.

The fixture policy in `test_beat_watch.py` is accelerated fictional test input.
The receiver fixture runs as a separate finite process:
`python -m packages.spine.tests.beat_watch_receiver serve --state FILE --socket PATH --receiver-id LABEL --budget SECONDS`.
Its `export --state FILE` command reads its own durable accepted messages and
receipts. It is not a pager, operator, subscriber, device or real transport.

## Initialization, locking and durable history

Create an explicit state directory on operator-provided persistent storage;
then invoke `init` once. Initialization refuses an existing journal. Normal
run/status/export never recreates lost state. Missing or unreadable state is a
failure, because silent reinitialization would forget unknown acceptance and
retry history. A failed initialization may leave an incomplete file requiring
explicit operator reconciliation; no automatic deletion/reinitialization runs.

A stable `observer.lock` inode carries an exclusive non-expiring flock for the
whole initializer/observer lifetime. It is never unlinked on exit. This protects
one host and one state directory, not multiple hosts or independent paths.
SQLite uses rollback DELETE journal mode, `synchronous=FULL`, explicit short
transactions, immutable identity and append-only events. It is an application
journal, not a sealed spine proof. Existing proof verification says nothing
about this journal. Host/filesystem durability has not been established by the
local fixture. There is no history truncation or storage-exhaustion recovery.

Observation, decision, episode and message intent commit together. An attempt
start commits before bounded local I/O; its result commits after I/O. If intent
cannot commit, no submission occurs. If the result cannot commit, the process
fails nonzero and the started attempt remains outcome-unknown. A receiver may
have accepted. Stdout does not repair that uncertainty.

## Timing, startup and episodes

An explicitly enabled expectation is required for incidents. NULL with
observation-only/disabled configuration is ordinary absence. Missing visible
tenant, unreadable source and unavailable tenant context are distinct not-read
outcomes, never NULL/never-recorded. With `alert_unavailable` true, the incident
says “source observation unavailable,” not that a worker stopped.

For a nonnull unchanged mark, stale evidence is either:

1. source age **at or above** `stale_seconds`, with unchanged readable samples
   separated by at least `corroboration_seconds`; or
2. continuously observed unchanged duration of at least `stale_seconds` in one
   run. This second route explicitly labels source-age/clock uncertainty.

Read start/end monotonic brackets bound DB clock-delta comparisons with the
configured tolerance. Future marks, regressed marks and clock jumps retain raw
facts and uncertainty; regression records rebaseline. Unreadable time never
counts as observed unchanged. A fresh process gets a new timing epoch, preserves
history, discloses the unobserved gap, and reacquires a sample pair. Repeated
restarts may defer detection; this is a limit for independent supervision.

Startup grace preserves configured `expected_since` and cumulative continuously
observed NULL seconds across runs. A consistent source-clock pair can anchor
elapsed grace against `expected_since`; otherwise only saved observed coverage
counts. A future expectation does not spend startup grace. A readable NULL
interval that crosses `expected_since` contributes no observed grace: its earlier
sample was not yet inside the expectation. This conservatively excludes the
unproven partial interval; a consistent source-clock pair can still establish
that the actual configured grace elapsed. A return to NULL
after a known completion is a rebaseline/absent-mark condition, never a claim
that no completion was ever recorded. That prior-completion fact survives
restart within the configured epoch. Gaps do not create coverage. Configuration changes are recorded and
start a new expectation/policy epoch, rather than silently renewing grace.

One open episode is retained for the configured tenant. Reason changes do not
clear it. Recovery needs a consistent pair, the same source/policy epoch, a
credible mark strictly newer than the opening baseline, and current age
**strictly below** the stale bound. A larger still-old mark is progress only.
The confirming sample may repeat a fresh mark first seen during reacquisition;
an extra completion is not required. A NULL baseline can be resolved by a first
credible fresh completion; an unavailable probe uses the last recorded nonnull mark as
baseline when one exists, preserving it even after a NULL rebaseline. This is completion/observation resumption, never
whole-system recovery.

Generation/policy/expectation changes and disablement do not recover an open
incident. An old-epoch episode remains visibly unresolved with
`recovery_status=suspended_configuration_changed`; this first unit has
no administrative-close operation or automatic migration of the baseline.
Returning to the original epoch allows credible recovery under its original
policy. A deliberate future reconciliation workflow is needed if that epoch is
retired permanently. Outstanding message acceptance history is retained.

## Acceptance, retry and readback schema

Each episode has an immutable opening message ID and at most one separate
recovery ID. Each attempt has another ID. Payloads describe recorded-time facts.
Retries reuse the exact payload and message ID; counts/caps survive restarts.
A restart rearms a bounded retry delay without granting extra attempts. Each
message keeps its original cap; policy changes do not increase old budgets.

Recovery submission waits for validated opening acceptance. If opening is
unknown/refused, that same opening is reconciled first. If exhausted, the
unaccepted history and unsent recovery remain visible. No contextless all-clear
is sent. A changed receiver identity does not silently redirect old messages.

The fictional receiver commits exact message bytes before returning its receipt.
Same ID/same payload returns the same receipt; differing payload is refused.
The adapter validates receipt ID, message/episode identity, receiver identity,
boundary kind and payload digest. Generic success is unknown. There is no
exactly-once external, delivery, device receipt or human acknowledgement claim.

Artifact version 1 contains `identity`, `runs`, `observations`, `episodes`,
`messages`, `attempts`, `alarms` (since 0135, additive; the version stays 1),
`last_good_sample`, `last_recorded_sample`, full ordered `events`,
`source_condition`, `alerting_state` and explicit `limits`. Observations contain
raw DB/mark facts, wall/monotonic brackets, policy/config identity, decision and
coverage state. Runs retain config snapshots, prior-run links and unknown gaps.
Episodes retain baseline, reason history and recovery facts. Messages expose
pending/refused/unknown/accepted/exhausted/blocked states; attempts retain start,
result and validated receipt. Last-good is historical when the current read
fails. Fresh readers do not call the evaluator to reconstruct an expected
answer; they materialize committed events.

## The stopped-beat alarm (0135)

In `fictional_local` mode with `enabled` true, after each observation:

- **The mark.** If the observation read the database, the observer stamps
  `spine.tenants.observer_run_id`, `observer_looked_at` (the database clock) and
  `observer_look_again_by`: now plus `stale_seconds + poll_seconds +
  connect_timeout_seconds + statement_timeout_seconds + io_timeout_seconds`, all
  from its own policy, so no product constant is introduced. One mark per campus,
  updated in place by the latest run. A run that ends on its own clears the
  deadline: a declared stop, not a silence.
- **The page.** While its open episode's current reason is a stopped beat
  (`no_completed_beat_recorded`, `unchanged_completion_with_clock_uncertainty`,
  `no_first_completion_observed`), it calls `paging.page_stopped_beat`: a
  `stopped_beat` page, any hour, card-free, ids, reason and times only. A later
  stop while an episode stays open across a configuration change is paged too,
  under an id made from the episode and that stop's mark. With no contact configured, the journal says
  `unconfigured: oncall_contact` and no row exists. `source_observation_unavailable`
  pages nothing: the page lane lives in the database the observer cannot reach.
- **The road out.** In the same session it runs one `page_delivery.beat` pass
  over `FictionalSmsSeam` (wire `fake_local_receiver`, over the same fictional
  socket; the receiver records the exact frame). Delivery normally runs as an
  organ inside the worker's beat, which has stopped; this pass is that same
  delivery, unchanged, with its one call to the wire in `_attempt`. A worker
  that resumes mid-pass sends each page once. While beats are stopped the pass
  delivers every due page of the campus, not only the alarm's. It stops when the
  episode recovers. Recovery writes no page and acknowledges nothing; a named
  human acknowledges by the console's existing route.
- **The journal** gains `alarm` events (the mark, the page outcome, the pass's
  counts and names, a failure by type), whenever an episode is stopped or a
  write failed. A failed write is retried on the next observation, never claimed.
  Every failure of the page lane stays in that record, an unimportable lane
  included, and the run goes on. A journal failure still exits 3 and an invalid
  port outcome still exits 5.
- **The worker's side.** `paging.sweep_pages` gains an any-hour arm: a mark past
  its deadline with no page yet writes one `observer_silent` page for that run. It
  runs only where the `page` organ runs, so it needs the campus window seam and an
  on-call contact. In process with a seam, the same beat's `page_delivery` organ
  delivers it. By the worker CLI as it stands that is two limits: with no campus
  timezone the organ does not run and nothing is written; with one, the row is
  written and nothing delivers it, because the CLI hands the beat no SMS seam. Such
  a page waits on the dispatch list.
- **The console** reads `GET /api/console/beat-alarm` (operator-gated): when the
  standing stopped-beat page was raised (an unanswered page first, then the newest),
  how far its delivery got (handed to the wire for a seat, refused, unknown, in
  flight, no seat set, held by the send freeze, not yet sent), who acknowledged
  it, and when the observer last looked. It decides no staleness; the `Last beat`
  row is unchanged. The rail reads it once at mount, as `Last beat` does, so a
  console left open shows the alarm on its next load. A failed read says `could
  not read`, never nothing.

Limits of the alarm, stated:

- **The send freeze.** The alarm's page is a page: under either switch it is
  written and held by name, nothing reaches the wire, and so a stopped worker
  wakes no one while a switch stands. The existing fictional receiver messages
  (opening/recovery) are not pages and are not governed by the freeze; they reach
  no person. Whether an alarm should ride a channel the freeze does not govern is
  the founder's question (ARCHITECTURE.md §8.1's kill-switch-state alarm is
  unbuilt).
- **The export.** The alarm's `page.sent` and `page.delivery_attempted` seals are
  card-free. Measured: once folded, a card export of that campus verifies RED at
  the coverage layer, in process and by the CLI; a campus with a delivered
  fold-quarantine page verifies the same RED at the base, and one with nothing
  card-free verifies GREEN. So the alarm adds that RED to a campus whose beats
  stop, until the proof-tenant-checkpoint unit lands.
- **Both dead.** An observer and a worker that are both dead wake no one. Nor does
  an observer that has never run, or one whose run ended on its own (which clears
  its deadline) and was not restarted. SIGTERM and SIGKILL clear nothing, so their
  deadline lapses and a living worker's page organ pages it.
- **Organs that fail.** A beat that completes with failed organs still stamps
  completion, so no episode opens: an organ that fails every beat reaches no one
  from here.
- **The database unreachable.** No mark, page or pass can be written; the journal
  records `source_observation_unavailable` and the existing fictional receiver
  message, and the page is written once the database returns and stays readable
  with the beat still stopped. Which episode it names depends on what the observer last read. One that
  read the mark before the outage keeps the outage's episode until a newer beat,
  and that episode takes the page. One that has never read keeps it only if the
  mark is already past the stale bound at the return; a mark younger than the
  bound ends it, and a stop read after that opens its own episode, which takes
  the page. A signed-in operator's reads all answer HTTP 500 (measured:
  `/health`, `/send-posture`, `/beat-alarm`), because the operator gate reads the
  database too; the health handler's `db_reachable: false` shows only past the gate.
  The rail then says `could not read` on both its `Sends` and `Beat alarm` rows, and
  `Last beat` is not drawn.
- **The page's own clock.** The stale arm (`page.stale_escalated`) is an organ of
  `beat`, so a passed ack deadline seals nothing while beats stop; the first beat
  after seals it. The page's next rung belongs to the escalation unit.
- **A slow observation** with many pending fictional messages can overrun its own
  deadline and be paged as silent.
- **One observer per campus** is assumed.

## Operating and revert limits

This source does not supply persistent volume ownership, task/scheduler setup,
real recipient configuration, a supervisor, host independence, storage
monitoring, human response or CI interpreter/platform evidence. Since 0135 the
observer sets itself a check-in deadline (below), and a living worker's page
organ pages an observer that misses it; an observer and a worker dead together
wake no one. Journal loss and journal failure still require independent
supervision.
An old journal row is not proof that somebody is still watching. The journal
has unbounded growth, and the first reader/runtime reconstructs history in memory;
large-history performance and retention are future operational work.

A source revert removes the new operations package, tests/fixture and this
contract, and regenerates the architecture map. A revert of the alarm alone is a
reviewed change that takes back its code; 0135's schema stays, because its page
rows, their seals and the mark columns are history that the rows already
written depend on. It must retain historical local
journals and receiver receipts; removing source never silently deletes them.
An ordinary independent review and a distinct bypass review, register/revert
record, gates and landing authority remain due before any landing.
