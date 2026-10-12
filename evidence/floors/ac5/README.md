# `evidence/floors/ac5/` — AC-5 model-down campaign records

Written by `evals/ac5_campaign.py` (a measurement, not a gate row; its
docstring defines the modes, the shape distribution, the measurement, the
onset rule, the inversion rule and every ceiling). Each campaign writes two
files, named for its configuration and its UTC start:

- `ac5-<config>-<UTC>.json` — the run record (measurement law 2): the
  configuration and seed, UTC bounds, the environment (code SHA, schema and
  release ids, the fault double standing in for the model, dependency
  versions, the host, the pinned database's `HostConfig`), and per run the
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
