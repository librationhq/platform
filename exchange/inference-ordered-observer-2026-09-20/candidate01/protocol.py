"""Relocated existing attempt policy constants, not a new policy source.

These exact selected assignments move out of the legacy pipeline dependency.
The eventual worker must import this same module, removing duplicate active
assignments. The attempt helper still compares this exact vector/DAG/U5 state
with the fixed SQL protocol before operations. See source spans in BINDINGS.
"""

BREAKER = {
    "window": 10,
    "error_rate_to_open": 0.5,
    #: A REAL SAMPLE FLOOR. At the old floor of two, one error was
    #: exactly 50%, so the SECOND call opened the circuit whatever it
    #: said, and one transient 503 cost a card its work-order packet,
    #: its clarify draft and its impact hypothesis.
    "min_samples": 4,
    "open_seconds": 30.0,
    #: §5.1's OWN WORDS ARE "a provider health state (rolling error +
    #: latency window) opens the circuit" — and until Movement 4 the
    #: latency half was recorded on every outcome and read by NOTHING
    #: (the reckoning's economist: a provider serving every call
    #: successfully but glacially never opened the circuit and burned
    #: 3-4x spend with no operator signal). A call slower than this
    #: threshold counts toward opening exactly as an error does, over the
    #: same window, floor and rate. 20s was INVENTED-DISCLOSED at M4 and
    #: is **FOUNDER-RATIFIED since 2026-08-28** (the window-hour sitting,
    #: in council: "Ratify 20 s" — the ruling's own words, committed in
    #: `evals/records/door-wh1-the-window-hour-2026-08-28.md` — between
    #: the measured healthy and degraded bands). The checkable ground (the M4 door re-cited this;
    #: the first cut said "D-137 measurements", whose record carries no
    #: latency figures): `evals/records/the-62-2026-08-25-fire2-airuns.csv`
    #: measures a healthy completion at 8,845 ms and a degraded one at
    #: 18,450 ms, and fix_plan's D-137 section records router TTFT swings
    #: to 21-23 s. The 30s hard cap is the per-call backstop §5.1 says
    #: must never be the detection mechanism.
    "latency_to_open_ms": 20000.0,
    #: THE PROBE LEASE. A half-open probe (`DbProviderHealth.admit`) marks
    #: `probing=true` before the wire call; only `record`/`release_probe`
    #: clear it. If the process that took the probe DIES mid-call (deploy,
    #: OOM, SIGKILL) or throws before it reports, `probing` was stranded
    #: DURABLY and every later `admit` refused forever — Understand dark
    #: fleet-wide until a human ran manual SQL (the reckoning's OPERATOR
    #: HIGH). A probe legitimately holds the token for AT MOST one U-step
    #: wire call, bounded by the 30s hard budget; a probe older than this
    #: lease is a dead holder, so `admit` re-takes it and the latch
    #: self-heals. 120s = 4x the hard cap: no live call runs that long.
    "probe_lease_seconds": 120.0,
}

ROUNDS: tuple[tuple[str, ...], ...] = (
    ("u1",), ("u2", "u3", "u4", "u5"), ("u6", "u7", "u8"))

STEPS_WITHOUT_AN_INPUT: frozenset[str] = frozenset({"u5"})
