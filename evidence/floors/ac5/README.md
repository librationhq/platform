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
instrument's docstring cites the founder lane through
`exchange/FLOOR-ENUMERATIONS.md`. That file belongs to the hand and can
land only once the founder adopts it; until he adopts or strikes it, it
stays with the hand. This is how the hand reads ruling 257. This paragraph
formerly pointed to `exchange/RULINGS_2026-10-11.md` for that ruling, yet
main's copy of that file opens no ruling 257; main names the ruling beside
this file in its record (`exchange/RULINGS_2026-10-14.md:45`). So this unit
lands after that file; should the founder strike it, the lane words the
instrument cites would have no basis.

*The record does not stand alone (door 5089 A1, 2026-10-12).* Five
departures from the floor as written are disclosed in the instrument's
docstring and not, in words, in the JSON; a reader of the record alone
would miss them:

1. **The breaker is cleared before each mode-A episode** by the harness,
   then healed by two healthy submissions and measured healthy before the
   blackhole begins; natural recovery (about 180 s per episode) was not used.
2. **The one-bar network profile is applied at the application boundary**
   — on the provider double and on the load generator's HTTP client — not
   at the kernel; the API's and the queue read's own sockets are unshaped
   loopback.
3. **The API, the worker and the generator run on the host, unpinned**;
   only the database container is pinned (`--cpus 2 --memory 8g`).
4. **The shipped worker cadence is not measured**: the worker runs at
   `--interval 0`, not the shipped 30 s beat (`worker.BEAT_SECONDS`).
5. **The real wire client is not exercised**: the fault double sits at the
   pipeline's `call` seam and raises the client's own exception classes.

*The host was shared.* In every run of the 2026-10-11 record
(`ac5-full-20261011T191605.json`, held out of this landing; see below), five
other containers were running
(`other_containers_running: 5` at each run's start and end), and the load
average rose to 27–32 by the last run's end (`[27.013672, 32.144531,
31.291992]`). Whether the marginal overruns (5 of 36 first onset cards, 7 of
60 half-open probe cards) are load-driven is not established.

*The 2026-10-11 record is held out of this landing (maker 6529, 2026-10-27).*
The two files of that run are not in this tree. Their grade lines (each
run's `reasons` and each mode's `reasons`) carry, word for word, a phrase
that also stands in a ruling's text, and ruling 241
(`exchange/RULINGS_2026-10-11.md:29`) keeps such text out of what this
repository publishes. A capture is never edited, so the record cannot be
re-worded; no test reads it; and a full campaign (about 1 h 44 min, on a
quiet pinned box) cannot be re-run inside this cure. The submissions file
goes with the record because only the record carries its digest and the
code, configuration and seed that produced its rows.

| file | bytes | sha256 | git blob |
|---|---|---|---|
| `ac5-full-20261011T191605.json` | 44,927 | `b11f034cc55f64675875a44fef6eecef2846afd20148e71bcdfed6d23be2fc6d` | `f356b91619cb0686d3d7655f2e99e162e467fce8` |
| `ac5-full-20261011T191605.submissions.jsonl` | 360,224 | `870e32f782c89082b89621488d2b2a5fa314f6a170a75c638761c3680fbfd0a9` | `fb632aefbba44bf2d9f3db724a00fd713afc69c6` |

Both blobs stand unchanged at `74144a0c5` (`claude/ac5-model-down-recut-6453`)
and at `ffa1b9009` (`claude/ac5-model-down-5025`), and in this branch's own
history up to the commit that removes them. The tool's inversion grade line
is re-worded in the same cure, so the next record it writes no longer
carries that phrase; a fresh full campaign on a quiet host is a separate
unit. The paragraphs above that describe the 2026-10-11 run describe these
held files.
