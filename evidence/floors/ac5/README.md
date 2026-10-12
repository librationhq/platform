# `evidence/floors/ac5/` — AC-5 model-down campaign records

Written by `evals/ac5_campaign.py` (a measurement, not a gate row; its
docstring defines the modes, the shape distribution, the measurement, the
onset rule, the inversion rule and every ceiling). Each campaign writes two
files, named for its configuration and its UTC start:

- `ac5-<config>-<UTC>.json` — the run record (measurement law 2): the
  configuration and seed, UTC bounds, the environment (code SHA, schema and
  release ids, the fault double standing in for the model, dependency
  versions, the host~~, the pinned database's `HostConfig`~~), and per run the
  verdict with its reasons, the grade of each mode (maximum, p95, histogram,
  loss, inversions with their evidence, planned shapes not realized), raw
  counts, provider-call and retransmission counts, worker beat errors and
  harness errors. `artifacts` carries the digest of the second file.
- `ac5-<config>-<UTC>.submissions.jsonl` — one row per timed submission of
  every run: its planned and realized shape, priority class, the sealed
  receipt, the recorded landing and the observed-actionable moments (DB
  clock), both latencies, and its queue position.

Rows carry sequence ids, never card ids, contents or reporters. All data
is fictional (a disposable PostgreSQL container, the Meridian Ridge seed).
A record is what one machine measured once; it is not a gate verdict.

*Corrected 2026-10-12 (door 5090 A4):* the pinned database's `HostConfig` is
not in the environment. Each run carries `database_host_config`, a six-field,
unit-converted subset of it (`cpus`, `memory_gib`, `memory_swap_gib`,
`cpu_quota`, `cpu_period`, `cpuset_cpus`), not `HostConfig` verbatim.

*What mechanism 1's RED depends on (door 5089 A5, 2026-10-12):* arrivals
every 3.2 s (`settings.pace_s`, just under the intake's admission ceiling)
come faster than one extreme-latency pass (about 6.3 s). Investigator 5091
§1: "So latency(k) ≈ latency(1) + (k−1)·(G − 3.2), where G is the service
time per card." At a slower pace the later cards of an onset episode would
not queue in the same way; that pace was not measured.

*Where the instrument's words come from (door 5089 A2, 2026-10-12):* the
instrument quotes the founder lane through `exchange/FLOOR-ENUMERATIONS.md`,
the hand's file, which lands only when the founder keeps it (the hand's
reading of ruling 257, `exchange/RULINGS_2026-10-11.md`: "the file is marked
the hand's until he keeps or strikes it"). So this unit lands after it; if
he strikes it, the quoted lane words lose their basis.
