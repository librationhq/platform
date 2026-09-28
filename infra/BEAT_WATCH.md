# Recorded-beat observer: fictional local source contract

This independent process observes `spine.tenants.last_beat_at`. That column
records completion, including beats whose organs failed or were unconfigured.
The observer does not identify the writer process, prove a deployment generation,
measure health, restart a worker, or reach a person. The fact-only console and
public `/healthz` are unchanged. No real alert adapter or deployment exists here.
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
clock in a single explicitly tenant-filtered query. No persistent monitored-DB
write or new grant occurs. Deployment must supply a suitably limited DB role.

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
`messages`, `attempts`, `last_good_sample`, `last_recorded_sample`, full ordered `events`,
`source_condition`, `alerting_state` and explicit `limits`. Observations contain
raw DB/mark facts, wall/monotonic brackets, policy/config identity, decision and
coverage state. Runs retain config snapshots, prior-run links and unknown gaps.
Episodes retain baseline, reason history and recovery facts. Messages expose
pending/refused/unknown/accepted/exhausted/blocked states; attempts retain start,
result and validated receipt. Last-good is historical when the current read
fails. Fresh readers do not call the evaluator to reconstruct an expected
answer; they materialize committed events.

## Operating and revert limits

This source does not supply persistent volume ownership, task/scheduler setup,
real recipient configuration, a supervisor/check-in deadline, host independence,
storage monitoring, human response or CI interpreter/platform evidence. Observer
absence, hangs, journal loss and journal failure require independent supervision.
An old journal row is not proof that somebody is still watching. The journal
has unbounded growth, and the first reader/runtime reconstructs history in memory;
large-history performance and retention are future operational work.

A source revert removes the new operations package, tests/fixture and this
contract, and regenerates the architecture map. It must retain historical local
journals and receiver receipts; removing source never silently deletes them.
An ordinary independent review and a distinct bypass review, register/revert
record, gates and landing authority remain due before any landing.
