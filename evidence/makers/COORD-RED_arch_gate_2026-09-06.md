# The architecture gate went RED — `socket.gaierror`, three errors in shard 1

`land-capture-arch.txt`, 491 lines. **`RESULT: RED` — the oracle failed. Nothing
committed.** The tree still holds the landing exactly as the window built it.

## What the capture shows

```
• gate: spine-statespec        $ python3 evals/statespec_shards.py
✗ FAIL (exit 1)
  File ".../socket.py", line 846, in create_connection
  File ".../socket.py", line 983, in getaddrinfo
socket.gaierror: [Errno 8] nodename nor servname provided, or not known
Ran 1105 tests in 925.459s
FAILED (errors=3)
• shard 2/2: 58 modules  1011 tests   934.9s  ✓
statespec-shards: RED ❌ · 116 modules · 2116 tests · 2 shards · wall 934.9s
```

**Everything else in the oracle passed**, including `pii-lint` (the person-data gate,
the one this campaign has been RED on before), `canon-pins`, `db-apply`,
`notice-invariants`, `action-plane-typed` and `policy-floors`. Shard 2 passed clean.
The five drift checks and the card check passed.

**116 modules and 2,116 tests** — 113 + the three this landing adds, so the new
suites were collected by the oracle exactly as the banner claims.

## What it is not

- **Not a person-data defect.** `pii-lint` passed.
- **Not the three new suites.** They run green standalone — 140 tests, 4.9s — and
  the six network-capable modules of shard 1, run together with their own worker id,
  gave **242 tests, exit 0, zero `gaierror`**.
- **Not a logic failure.** `gaierror` on `getaddrinfo` is a name that would not
  resolve.

## What the capture could not tell me

The shard's own stdout was **buffered**: only the traceback tail reached the file, so
the three failing test ids are not in it. Two lines of the whole capture mention a
file and line, both inside CPython's `socket.py`. **A capture that buffers the thing
it is capturing is a gap in the record, and this is the second time this campaign has
hit it** — the same buffering hid the shard output during landing A's kills.

## In flight

Shard 1's full 58 modules re-running under worker 902 to name the three errors.
Until that returns I do not know whether this landing caused it, and I will not guess:
the honest options are a transient name-resolution failure on this machine during a
15-minute run, or a module in shard 1 that reaches the network and is normally
tolerant of failing to.

**The tree is untouched and re-gateable.** Nothing was committed; `fix_plan.md` is
still +263/−0 and the deletion is still unstaged.

---

## DIAGNOSED — a concurrency transient, not a defect in the landing

Shard 1's identical 58 modules, re-run alone under worker 902:

```
Ran 1105 tests in 948.623s
ERROR/FAIL lines: 0
gaierror:         0
```

**Same 1,105 tests. Three errors under the gate, zero alone.** The only difference is
concurrency: `statespec_shards.py` runs the shards in a `ThreadPoolExecutor`, so the
gate ran shard 1 and shard 2 at once, each churning its own Postgres container. Alone,
nothing contended and nothing failed to resolve.

`socket.gaierror: [Errno 8] nodename nor servname provided` is a **name that would not
resolve**, which is what fails first under that kind of load. Nothing in the landing
touches it: `pii-lint` passed, shard 2 passed, the three new suites pass standalone
(140 tests) and shard 1's six network-capable modules pass together (242 tests).

## The fix costs almost nothing

`SPINE_SHARDS=1` removes the concurrency entirely — one worker, one container, no
contention. The module's own measurements make this nearly free at this scale:

| shards | wall | source |
|---|---|---|
| 6 | 291s | the module's header, on this 10-core machine |
| 2 | **935s** | measured, this gate |
| 1 | ~1021s | the module's header, serial control |

**Two shards bought 86 seconds and cost a RED.** The partition is still deterministic
and `check_complete()` still refuses to run unless every discovered module lands in
exactly one shard, so N=1 runs the same 2,116 tests.

## What I am not claiming

I have not identified *which* three tests errored — the shard's stdout was buffered
and their ids never reached the capture. I know only that the same modules pass alone.
It is possible a specific test is flaky under concurrent load; that would be a
pre-existing condition of the suite, not of this landing, and it is not mine to
diagnose while a landing waits. **Recorded rather than resolved.**

---

## MY DIAGNOSIS WAS WRONG, AND THE RETRY PROVED IT

I wrote above that the RED was "a concurrency transient, not a defect in the landing"
and re-gated at `SPINE_SHARDS=1` calling the cost "almost nothing". Both halves were
wrong:

**It went RED again — `✗ TIMEOUT`.** Not a test failure at all. `run_evals.py:267`
runs each gate under `subprocess.run(..., timeout=1800)`, and the serial shard run
exceeded thirty minutes.

**Why my estimate was wrong.** I took the module header's *"1021s serial control"* and
treated it as this suite's serial cost. That figure was measured against **968 tests**.
This suite runs **2,116**. I extrapolated from a number whose population I had read
and not carried — the same failure as the "ten paths" relay, two hours apart.

## The three counts, now measured rather than assumed

| shards | wall | outcome | containers |
|---|---|---|---|
| 6 (default) | ~fast | **killed for memory** — landing A, twice | ~1 GiB of postgres |
| 2 | **935s** | completed; 3 `gaierror` once; **GREEN twice on landing A** | ~360 MiB |
| 1 | **>1800s** | **TIMEOUT** | one |

N=2 is the only count proven to fit both the memory ceiling and the 1800s timeout,
and it is what landed the evidence migration twice.

## What I still do not know

Whether the three `gaierror` errors at N=2 were a genuine flake. Shard 1's identical
1,105 tests pass alone, and landing A gated GREEN at N=2 twice with none — that is
evidence for a flake, not proof. **If N=2 REDs again on `gaierror`, I stop retrying
and investigate the failure itself rather than the shard count.** Said in advance so
it is not rationalised after.
