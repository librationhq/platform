"""AC-5 · MODEL-DOWN DEGRADATION — THE CAMPAIGN.

**A MEASUREMENT, NOT A GATE ROW.** Nothing in `evals/run_evals.py` (sealed)
calls this file and nothing here edits it. The gate sweeps one short smoke of
this machinery (`packages/spine/tests/test_ac5_model_down.py`); the full
campaign is run by hand, `python3 -P evals/ac5_campaign.py`, and writes its
run record under `evidence/floors/ac5/`.

**THE RATIFIED ROW** (`exchange/MERGED_FLOORS_PROPOSAL.md`, AC-5, merged
column): 200 runs in the founder lane's two modes (onset begins
breaker-CLOSED) with the sealed lane's five failure shapes distributed across
both; <=5.0 s MAXIMUM per report (the promise is to the individual), p95
reported, zero silent loss, zero ordering inversion of tripwire/LEP priority.
Law 4 as amended 2026-09-24 (ruling 96): the pinned small box, a separate
load generator, warm-up, preloaded data at scale, three runs with the worst
complete run graded. Law 2: every run records what `_record` writes.

**THE MEASUREMENT** (the founder lane's words, `exchange/FLOOR-ENUMERATIONS.md`
§AC-5): "from durable intake receipt to the raw report becoming visible and
actionable in the operator queue". Here:

* RECEIPT is the card's sealed `report.received` (`spine.event_staging.
  created_at`, the DB clock). It is the intake transaction's START, so a
  latency read from it is LONGER than one read from the commit, never
  shorter.
* VISIBLE AND ACTIONABLE is the first poll of `console.queue.read_queue` —
  the very call `GET /api/console/queue` makes, page one, default limit —
  that shows the card on a base where the operator's triage act is lawful
  (`triage.ratify._RATIFY_BASES`, asked from the statespec: `triage_review`
  or `triaged`). A `received` card is listed in the queue but cannot be
  ratified; `early_not_campus` is lawful there, and disposing a report
  unread is not acting on it. The poll's moment is `clock_timestamp()` read
  on the same connection right after the read, so the observed latency is
  an UPPER bound (poll interval + read time). The record also carries the
  exact record-to-record latency (the landing transaction's event) beside it.
  ponytail: graded on the observed (upper) bound; grade on the record
  latency if an instrument margin is ever ruled acceptable.

**THE TWO MODES AND THE FIVE SHAPES — THE DISTRIBUTION IS THE HAND'S
DERIVATION** (neither lane gives it; maker 5025 proposes, the hand adopts or
strikes; ruling 200's "door-checked, marked as the hand's"):

    mode A  healthy-to-blackhole (onset)    refusal 20 · 5xx 20 · extreme latency 60
    mode B  already-open breaker (steady)   open breaker 80 · half-open re-trip 20

20 of each shape in the mode where it is meaningful; the remainder (40 in A,
60 in B) goes to the shape each mode is named for — the blackhole is extreme
latency, the steady state is the open breaker.

* MODE A runs in EPISODES of `ONSET_PER_EPISODE` timed submissions, the
  number of failed cards that opens the breaker from a full healthy window
  (ceil(window x error_rate) = 5 at `BREAKER`'s values): every mode-A
  submission meets the failing provider; none rides a breaker that is
  already open. Each episode: the harness CLEARS the durable breaker row
  (ponytail: natural recovery is ceil(window x (1 - rate)) + 1 = 6 half-open
  probes x 30 s = 180 s per episode, an hour per run; clearing is the
  disclosed shortcut, and the healthy group below is what makes it lawful),
  `WARM_PER_EPISODE` healthy submissions fill the window with healthy
  outcomes, the breaker is MEASURED healthy (CLOSED, a full window, zero bad
  samples), and only then does the blackhole begin. **THE ONSET RULE**
  ("The blackhole must begin after the first group's breaker is healthy; a
  pre-opened breaker cannot stand in for outage onset") is `_onset_gate`,
  and a breaker that is not measured healthy raises `OnsetRuleViolation`
  before any timed submission is posted.
* MODE B begins with the breaker open (mode A's last episode leaves it so;
  if not, untimed priming submissions open it through the blackhole). It
  runs in WINDOWS: `OPEN_PER_WINDOW` submissions inside the open window
  (open breaker), then, once the DB clock says `open_seconds` have passed,
  one submission whose first step takes the half-open probe, meets the still
  dead provider and re-trips the breaker (half-open re-trip). The provider
  in mode B stays blackholed — the outage that opened it.

**THE PROVIDER DOUBLE** (`FaultDouble`) sits at the pipeline's `call` seam
inside the WORKER process and raises the real client's own classes:
refusal = `ConnectionRefusedError` after one RTT (SYN out, RST back); 5xx =
`client.ProviderHTTPError("provider returned HTTP 503")`, the exception
`client.stream_call` raises on a status >= 400; extreme latency = accepted,
then silent for `LATENCY_HANG_S` (4x the hard timeout) — no first progress;
healthy = one RTT plus the upload, first progress, the download, a lawful
claim. ponytail: the wire client (`client.stream_call`) is not exercised;
a loopback fake behind `router.build_call` is the upgrade.

**THE DEGRADED NETWORK PROFILE** — the one-bar profile (400 kbps down /
400 kbps up / 400 ms RTT / 1% packet loss) — is emulated AT THE APPLICATION
BOUNDARY on the provider double and on the load generator's HTTP client:
delay = RTT + bytes x 8 / bandwidth, plus one retransmission timeout
(`rto_s`, RFC 6298's 1 s minimum) per `mss`-sized segment lost at 1%.
ponytail: no kernel-level profile (netem/dummynet) is applied here; the
API's and the queue read's own sockets run on unshaped loopback — that is
the ceiling, and a netem'd network namespace is the upgrade.

**THE SEPARATE LOAD GENERATOR**: submissions are POSTed over HTTP to the API
(a uvicorn process) by a thread pool in THIS process; the worker
(`worker.run_forever`, the product's own loop, at `--interval 0` — the
fastest the product's CLI allows) is its own process. ponytail: the shipped
default is `worker.BEAT_SECONDS` (30 s), at which a report can wait a whole
beat before its pass starts; that cadence is not measured here. Arrivals
are paced at `PACE_S`, just under the intake's own fast-path admission
ceiling (`damper.ADMISSION`: 20 unverified per 60 s per channel), so every
submission is admitted rather than queued by the damper; an overflowed
submission is a failure of the run, never silently dropped.

**What the floor's verdict depends on** (door 5089 A5, 2026-10-12):
mechanism 1's RED in the 2026-10-11 record (held out of this landing; see
`evidence/floors/ac5/README.md`) holds because arrivals every
3.2 s (`PACE_S`) come faster than one extreme-latency pass (about 6.3 s).
Investigator 5091 §1 (the hand's
`exchange/session-2026-10-11-claude/floors/INV-AC5-FLOOR-1-5091.md`, not in
this tree): "So latency(k) ≈ latency(1) + (k−1)·(G − 3.2), where G is the
service time per card."; it measures the median gap between landings at
6.31 s (n=144).

**THE PINNED BOX**: the database container runs with `--cpus 2 --memory 8g`
(`db_util.start_db(limits=True)`) ~~and the run record carries the
container's `HostConfig` as `docker inspect` reports it~~ — corrected
2026-10-12 (door 5090 A4): each run's record carries
`database_host_config`, a six-field, unit-converted subset of the
container's `HostConfig` as `docker inspect` reports it (`_pins`: `cpus`,
`memory_gib`, `memory_swap_gib`, `cpu_quota`, `cpu_period`,
`cpuset_cpus`); it is per run, not in `environment`, and not `HostConfig`
verbatim. ponytail: the API, the worker
and the generator run on the host, unpinned — the only local image is
PostgreSQL's and building THE ONE IMAGE needs network; running all three
from it under the same flags is the upgrade.

**WARM-UP, PRELOAD, THREE RUNS**: each run is a fresh pinned database, a
preload of terminal history (`preload` cards, each received, understood by
an instant healthy fake and disposed, so every table a run writes holds rows
before it starts — the record asserts preload >= what the run creates), a
`warmup_s` warm-up of paced healthy traffic through the whole system, then
mode A and mode B. Cards a phase created are disposed by the harness
operator when the phase is measured (tripwire cards cannot be disposed —
their overlay blocks terminals — and stay), so page one of the queue never
truncates; an observation of a truncated page is counted.

**ZERO ORDERING INVERSION** — ~~"a tripwire or low-confidence-language
report never lands behind an ordinary one submitted earlier"~~ — corrected
2026-10-12 (door 5089 A3): those words are this instrument's reading of the
merged row's "zero ordering inversion of tripwire/LEP priority" and of the
founder lane's priority classes; they stood in quotation marks and quote no
source. The reading: on every poll, a
priority card (`intake_priority` tripwire_lexicon or lep_low_confidence)
on an actionable base must stand ahead of every ordinary card created before
it. **The narrowing, named** (door 5089 A4, 2026-10-12): only ordinary cards
created EARLIER count. An ordinary card created later but ranked ahead of a
priority card would not count, and `spine.triage_rank`'s `WHEN refused THEN
1` floor is the path that could produce one; it is unreachable here, because
no shape seals a model `refusal` cause — this campaign's refusal shape is a
transport refusal, realized as `transport_error`.
**ZERO SILENT LOSS** — every receipt reaches the queue actionable.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import errno
import hashlib
import http.client
import importlib.metadata
import itertools
import json
import logging
import math
import os
import platform
import random
import socket
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402

from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.intake.damper import ADMISSION, priority_of  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import (  # noqa: E402
    _RATIFY_BASES, dispose_not_campus)
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.client import ProviderHTTPError  # noqa: E402

T = db_util.TENANT
FLOOR_S = 5.0
PROFILE = {"down_bps": 400_000, "up_bps": 400_000, "rtt_s": 0.400,
           "loss": 0.01, "mss": 1460, "rto_s": 1.0}
MODE_A = {"refusal": 20, "5xx": 20, "extreme_latency": 60}
MODE_B = {"open_breaker": 80, "half_open_retrip": 20}
#: What each planned shape must leave in the sealed record.
REALIZES = {"refusal": "transport_error", "5xx": "transport_error",
            "extreme_latency": "timeout", "open_breaker": "breaker_open",
            "half_open_retrip": "timeout"}
DISPATCHED = (sum(len(r) for r in P.ROUNDS)
              - len(P.STEPS_WITHOUT_AN_INPUT))
WARM_PER_EPISODE = math.ceil(P.BREAKER["window"] / DISPATCHED)
ONSET_PER_EPISODE = math.ceil(P.BREAKER["window"]
                              * P.BREAKER["error_rate_to_open"])
PACE_S = 60.0 / ADMISSION["unverified_per_window"] * 16 / 15
POLL_S = 0.05
LATENCY_HANG_S = 4 * P.BUDGETS["hard_timeout_seconds"]
ACTIONABLE = frozenset(_RATIFY_BASES)
PRIORITY = ("tripwire_lexicon", "lep_low_confidence")
MODEL = ("ac5-fault-double", "v0")
OPERATOR = "ac5-campaign-operator"
TIMED_MIX = (("tripwire_lexicon", 0.10), ("lep_low_confidence", 0.15),
             ("normal", 0.75))
WARMUP_MIX = (("lep_low_confidence", 0.2), ("normal", 0.8))
SMOKE = {"name": "smoke", "runs": 1, "warmup_s": 0, "preload": 30,
         "mode_a": {"refusal": 5, "5xx": 5, "extreme_latency": 5},
         "mode_b": {"open_breaker": 4, "half_open_retrip": 1}}
FULL = {"name": "full", "runs": 3, "warmup_s": 600, "preload": 1000,
        "mode_a": MODE_A, "mode_b": MODE_B}
HIST_EDGES = [0.5 * i for i in range(1, 11)] + [6, 7, 8, 10, 15, 20, 30, 60]


class OnsetRuleViolation(AssertionError):
    """The blackhole was about to begin on a breaker not measured healthy."""


class RunError(RuntimeError):
    """The run stopped being measurable: a process died, or a submission
    was not admitted on the fast path the pacing keeps open."""


# ── the one-bar link ──────────────────────────────────────────────────────
def link(nbytes: int, rng: random.Random, bps: int) -> tuple[float, int]:
    """Seconds to move `nbytes` over the profile's link, and how many
    segments were lost (each costs one RTO). The RTT is added by callers."""
    segments = max(1, math.ceil(nbytes / PROFILE["mss"]))
    lost = sum(1 for _ in range(segments) if rng.random() < PROFILE["loss"])
    return nbytes * 8 / bps + lost * PROFILE["rto_s"], lost


def _chars(prompt) -> int:
    return (sum(len(p or "") for p in prompt) if isinstance(prompt, tuple)
            else len(prompt))


# ── the provider double (runs inside the WORKER process) ─────────────────
def healthy_claims(graph_release: str | None) -> dict:
    """Lawful answers for the Meridian Ridge seed (`test_pipeline._claim`'s
    shape), U2 under `min_confidence` so the card is DECLINED to a person:
    every dispatched step answers (a healthy provider), nothing is routed."""
    base = {"rationale": "because", "confidence": 0.8}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "access.entrance", "confidence": 0.1},
        "u3": {**base, "graph_release_ref": graph_release,
               "candidates": [
                   {"entity_ref": "bldg-aspen", "rank": 1, "score": 0.92},
                   {"entity_ref": "bldg-cedar", "rank": 2, "score": 0.31}]},
        "u4": {**base, "urgency": "routine", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base}, "u6": {**base},
        "u7": {**base, "issue_description": "a door"},
        "u8": {**base},
    }


class FaultDouble:
    """`call(step, prompt, on_progress)` with the five shapes, read per call
    from a control file the campaign rewrites atomically."""

    def __init__(self, control: Path, calls: Path, claims: dict):
        self.control, self.calls, self.claims = control, calls, claims
        self._n = itertools.count()
        self._lock = threading.Lock()

    def __call__(self, step, prompt, on_progress):
        ctl = json.loads(self.control.read_text())
        shape, n = ctl["shape"], next(self._n)
        # ponytail: draws are seeded per call in ARRIVAL order, so thread
        # interleaving in round two can permute them; each draw is logged.
        rng = random.Random(f"{ctl['seed']}:{n}")
        body = json.dumps(self.claims[step])
        up, lost_up = link(_chars(prompt) + 400, rng, PROFILE["up_bps"])
        down, lost_down = link(len(body) + 200, rng, PROFILE["down_bps"])
        with self._lock, self.calls.open("a") as f:
            f.write(json.dumps({"t": time.time(), "step": step,
                                "shape": shape, "phase": ctl.get("phase"),
                                "lost": lost_up + lost_down}) + "\n")
        rtt = PROFILE["rtt_s"]
        if shape == "refusal":
            time.sleep(rtt)
            raise ConnectionRefusedError(errno.ECONNREFUSED,
                                         "Connection refused")
        if shape == "extreme_latency":
            time.sleep(LATENCY_HANG_S)
            return self.claims[step]
        time.sleep(rtt + up)
        if shape == "5xx":
            raise ProviderHTTPError("provider returned HTTP 503")
        on_progress()
        time.sleep(down)
        return self.claims[step]


def _window(now):
    """The calendar seam, stubbed as the journey witnesses stub it."""
    return "business_hours"


def _die_with_parent() -> None:
    """A child of the campaign never outlives it: if the parent dies without
    stopping us (a crashed test run), exit."""
    parent = os.getppid()

    def watch():
        while os.getppid() == parent:
            time.sleep(1)
        os._exit(0)
    threading.Thread(target=watch, daemon=True).start()


def api_main(port: int) -> int:
    """The API, as THE ONE IMAGE's default command runs it (uvicorn)."""
    import uvicorn
    _die_with_parent()
    uvicorn.run("packages.spine.api.app:app", host="127.0.0.1", port=port,
                log_level="warning")
    return 0


def worker_main(control: Path, calls: Path) -> int:
    """The product's heartbeat (`worker.run_forever`) with the double as its
    mind — production's prompt builder, durable breaker and taxonomy read."""
    _die_with_parent()
    from packages.spine import worker as W
    from packages.spine.understand.prompts import (graph_release_in_force,
                                                    prompts_for)
    logging.basicConfig(level=logging.INFO, format="%(created).3f %(message)s")
    # At --interval 0 every beat logs (an all-zero report is "interesting"
    # to `_log_beat`); keep the lines that carry an error.
    for h in logging.getLogger().handlers:
        h.addFilter(lambda r: '"errors"' in r.getMessage()
                    or not r.getMessage().startswith("beat: {"))
    W._install_signal_handlers()
    conn = W._connect(db_util.DSN, T)
    try:
        taxonomy = W._taxonomy_release_in_force(conn)
        claims = healthy_claims(graph_release_in_force(conn))
        health = W.durable_health(db_util.DSN, conn)
    finally:
        conn.close()
    if taxonomy is None:
        raise RunError("no ratified taxonomy release — the mind cannot "
                       "assemble, and this campaign will not invent one")
    mind = W.Understanding(
        call=FaultDouble(control, calls, claims), prompts_for=prompts_for,
        model_for=lambda step: MODEL, taxonomy_release=taxonomy,
        window_at=_window, health=health)
    W.run_forever(db_util.DSN, tenant_id=T, interval=0, understanding=mind,
                  window_at=_window)
    return 0


# ── content: fictional, varied (the damper collapses exact repeats) ──────
_BUILDINGS = ("Aspen Hall", "Cedar Hall", "Birch Library", "Linden Commons",
              "Maple Annex")
_PLACES = ("east entrance", "north stairwell", "second floor lounge",
           "loading dock", "main lobby")
_SYL = ("ka", "lo", "mi", "ra", "ten", "vo", "shu", "el", "dar", "pim",
        "zo", "fen")


def content(kind: str, rng: random.Random) -> str:
    tag = "".join(rng.choice(_SYL) for _ in range(5)).capitalize()
    b, p = rng.choice(_BUILDINGS), rng.choice(_PLACES)
    text = {
        "tripwire_lexicon": f"There is smoke in the {p} of {b}, near the "
                            f"{tag} sign.",
        "lep_low_confidence": f"La puerta automática de {b} no abre y no "
                              f"podemos entrar, cerca del letrero {tag}.",
        "normal": f"The automatic door at the {p} of {b} is stuck shut, "
                  f"near the {tag} sign.",
    }[kind]
    if priority_of(text) != kind:
        raise RunError(f"the content generator drifted: a {kind} text "
                       f"reads as {priority_of(text)}")
    return text


def _pick(mix, rng) -> str:
    x, acc = rng.random(), 0.0
    for kind, w in mix:
        acc += w
        if x < acc:
            return kind
    return mix[-1][0]


# ── what the observer sees ────────────────────────────────────────────────
class Observation:
    """Folds queue pages, in order, into first-actionable moments and
    inversions. Pure: the live observer and the witnesses feed it alike."""

    def __init__(self):
        self.first: dict[str, tuple] = {}
        self.inversions: dict[str, dict] = {}
        self.polls = 0
        self.truncated = 0

    def ingest(self, at, rows, total):
        """`rows`: `(card_id, base, intake_priority, card_created_at)` in
        queue order."""
        self.polls += 1
        self.truncated += total > len(rows)
        earliest_ordinary = None
        for idx, (cid, base, prio, created) in enumerate(rows):
            if base in ACTIONABLE and cid not in self.first:
                self.first[cid] = (at, idx, total)
            if (prio in PRIORITY and base in ACTIONABLE
                    and earliest_ordinary is not None
                    and earliest_ordinary[1] < created):
                inv = self.inversions.setdefault(
                    cid, {"first_at": at, "behind": earliest_ordinary[0],
                          "polls": 0})
                inv["polls"] += 1
            if prio == "normal" and (earliest_ordinary is None
                                     or created < earliest_ordinary[1]):
                earliest_ordinary = (cid, created)


def _page_rows(page) -> list[tuple]:
    return [(r.card_id, r.base, r.intake_priority, r.card_created_at)
            for r in page.rows]


# ── grading ───────────────────────────────────────────────────────────────
def p95(xs: list[float]) -> float | None:
    """Nearest rank."""
    if not xs:
        return None
    s = sorted(xs)
    return s[math.ceil(0.95 * len(s)) - 1]


def histogram(xs: list[float]) -> dict[str, int]:
    """Total by construction: a negative latency (impossible when measured
    from the receipt) lands in its own bin rather than vanishing."""
    out, lo = {"(-inf,0.0)": sum(1 for x in xs if x < 0)}, 0.0
    for edge in HIST_EDGES + [math.inf]:
        out[f"[{lo},{edge})"] = sum(1 for x in xs if lo <= x < edge)
        lo = edge
    return out


def grade_mode(subs: list[dict], obs: Observation,
               names: dict[str, str] | None = None) -> dict:
    """One mode's grade over its TIMED submissions. Every latency is
    observed-actionable minus sealed receipt. Pure: the rows it measures are
    copies, returned under `rows`."""
    lat, lost, slow, unadmitted, mismatched = [], [], [], [], []
    subs = [dict(s) for s in subs]
    for s in subs:
        if s.get("disposition") != "admitted" or not s.get("received_at"):
            unadmitted.append(s["seq"])
            continue
        seen = obs.first.get(s["card_id"])
        if seen is None:
            lost.append(s["seq"])
            continue
        s["observed_at"], s["queue_position"], s["queue_total"] = seen
        s["latency_s"] = (seen[0] - s["received_at"]).total_seconds()
        lat.append(s["latency_s"])
        if s["latency_s"] > FLOOR_S:
            slow.append(s["seq"])
        if s.get("realized") and s["realized"] != REALIZES[s["shape"]]:
            mismatched.append(s["seq"])
    ids = {s["card_id"]: s["seq"] for s in subs if s.get("card_id")}
    inverted = sorted(ids[c] for c in obs.inversions if c in ids)
    names = names or {}
    evidence = {ids[c]: {"behind": names.get(v["behind"], "another card"),
                         "first_at": _iso(v["first_at"]), "polls": v["polls"]}
                for c, v in obs.inversions.items() if c in ids}
    reasons = []
    if unadmitted:
        reasons.append(f"{len(unadmitted)} submission(s) without a receipt")
    if lost:
        reasons.append(f"{len(lost)} receipt(s) never actionable (loss)")
    if slow:
        reasons.append(f"{len(slow)} over {FLOOR_S} s")
    if inverted:
        reasons.append(f"{len(inverted)} priority card(s) listed below "
                       "an older ordinary card")
    if mismatched:
        reasons.append(f"{len(mismatched)} planned shape(s) not realized")
    return {"planned": len(subs), "measured": len(lat),
            "within_floor": len(lat) - len(slow),
            "max_s": max(lat) if lat else None, "p95_s": p95(lat),
            "histogram": histogram(lat), "lost": lost, "over_floor": slow,
            "unadmitted": unadmitted, "inverted": inverted,
            "inversion_evidence": evidence,
            "shape_mismatch": mismatched,
            "verdict": "RED" if reasons or not lat else "GREEN",
            "reasons": reasons or ([] if lat else ["nothing measured"]),
            "rows": subs}


# ── the campaign ──────────────────────────────────────────────────────────
def _db_now(cur):
    cur.execute("SELECT clock_timestamp()")
    return cur.fetchone()[0]


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _pins(hc: dict) -> dict:
    """`docker inspect`'s HostConfig, in units (a bare ten-digit run reads
    as a telephone number to the person-data register)."""
    gib = 1024 ** 3
    return {"cpus": (hc.get("NanoCpus") or 0) / 1e9,
            "memory_gib": (hc.get("Memory") or 0) / gib,
            "memory_swap_gib": (hc.get("MemorySwap") or 0) / gib,
            "cpu_quota": hc.get("CpuQuota"), "cpu_period": hc.get("CpuPeriod"),
            "cpuset_cpus": hc.get("CpusetCpus")}


def _host_now() -> dict:
    names = subprocess.run(("docker", "ps", "--format", "{{.Names}}"),
                           capture_output=True, text=True).stdout.split()
    return {"loadavg": os.getloadavg(),
            "other_containers_running": sum(
                1 for n in names if n != db_util.CONTAINER)}


def _docker_json(*args) -> object:
    r = subprocess.run(("docker", *args), capture_output=True, timeout=60)
    return json.loads(r.stdout or b"null")


class Campaign:
    """ONE run: a fresh pinned database, preload, warm-up, mode A, mode B."""

    def __init__(self, cfg: dict, scratch: Path, run_index: int, seed: int,
                 *, keep_pages: bool = False, reader=read_queue):
        self.cfg, self.scratch, self.run_index = cfg, scratch, run_index
        self.seed, self.keep_pages, self.reader = seed, keep_pages, reader
        self.rng = random.Random(f"{seed}:{run_index}")
        self.control = scratch / f"control-{run_index}.json"
        self.calls = scratch / f"calls-{run_index}.jsonl"
        self.subs: list[dict] = []
        self.pages: list[tuple] = []
        self.obs = Observation()
        self.episodes: list[dict] = []
        self.procs: dict[str, subprocess.Popen] = {}
        self._next_at = 0.0
        self._seq = itertools.count(1)
        self._stop = threading.Event()
        self.pool = concurrent.futures.ThreadPoolExecutor(8)
        self.errors: list[str] = []

    # ── lifecycle ──
    def start(self):
        self.started_utc = datetime.now(timezone.utc)
        self.host_at_start = _host_now()
        db_util.start_db(limits=True)
        self.host_config = _docker_json(
            "inspect", db_util.CONTAINER, "--format", "{{json .HostConfig}}")
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        self.preloaded = self._preload(self.cfg["preload"])
        self._set_shape("healthy", "warmup")
        self.calls.write_text("")
        env = {**os.environ, "PYTHONPATH": str(REPO),
               "PYTHONDONTWRITEBYTECODE": "1",
               "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": T,
               "SPINE_SESSION_SECRET": "ac5-fictional-session-secret",
               "SPINE_TEST_WORKER": str(db_util.WORKER)}
        self.api_port = _free_port()
        self.procs["api"] = subprocess.Popen(
            (sys.executable, "-P", str(Path(__file__).resolve()),
             "--api", str(self.api_port)),
            env=env, stdout=open(self.scratch / f"api-{self.run_index}.log",
                                 "w"), stderr=subprocess.STDOUT)
        self.worker_log = self.scratch / f"worker-{self.run_index}.log"
        self.procs["worker"] = subprocess.Popen(
            (sys.executable, "-P", str(Path(__file__).resolve()),
             "--worker", str(self.control), str(self.calls)),
            env=env, stdout=open(self.worker_log, "w"),
            stderr=subprocess.STDOUT)
        self._await_api()
        self.observer = threading.Thread(target=self._observe, daemon=True)
        self.observer.start()

    def stop(self):
        self._stop.set()
        if getattr(self, "observer", None):
            self.observer.join(10)
        for name in ("worker", "api"):
            p = self.procs.get(name)
            if p and p.poll() is None:
                p.terminate()
                try:
                    p.wait(40)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(10)
        self.pool.shutdown(wait=True)
        if getattr(self, "conn", None):
            self.conn.close()
        db_util.stop_db()
        self.ended_utc = datetime.now(timezone.utc)

    def _alive(self):
        for name, p in self.procs.items():
            if p.poll() is not None:
                raise RunError(f"the {name} process exited "
                               f"({p.returncode}) mid-run")

    def _await_api(self):
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            self._alive()
            try:
                c = http.client.HTTPConnection("127.0.0.1", self.api_port,
                                               timeout=2)
                c.request("GET", "/healthz")
                if c.getresponse().status == 200:
                    return
            except OSError:
                pass
            time.sleep(0.2)
        raise RunError("the API never answered /healthz")

    # ── the harness's hands ──
    def _set_shape(self, shape: str, phase: str):
        tmp = self.control.with_suffix(".tmp")
        tmp.write_text(json.dumps({"shape": shape, "phase": phase,
                                   "seed": f"{self.seed}:{self.run_index}"}))
        os.replace(tmp, self.control)

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _breaker(self) -> dict:
        rows = self._q(
            "SELECT opened_at IS NULL, outcomes, probing, "
            "  coalesce(extract(epoch FROM now() - opened_at), 0) "
            "FROM spine.provider_health WHERE provider = %s", self._provider())
        if not rows:
            return {"closed": True, "outcomes": [], "probing": False,
                    "open_for_s": 0.0}
        closed, outcomes, probing, open_for = rows[0]
        return {"closed": closed, "outcomes": outcomes, "probing": probing,
                "open_for_s": float(open_for)}

    def _provider(self) -> str:
        if not hasattr(self, "_provider_key"):
            from packages.spine.understand.health_store import health_provider
            self._provider_key = health_provider(self.conn)
        return self._provider_key

    def _clear_breaker(self):
        self._q("UPDATE spine.provider_health SET outcomes = '[]'::jsonb, "
                "opened_at = NULL, probing = false, updated_at = now() "
                "WHERE provider = %s RETURNING provider", self._provider())

    def _onset_gate(self) -> dict:
        """THE ONSET RULE. Raises unless the breaker is CLOSED with a full
        window of healthy outcomes, measured now, on the DB."""
        b = self._breaker()
        window = max(1, P.BREAKER["window"])
        bad = sum(1 for ok, lat in b["outcomes"]
                  if not ok or (lat is not None
                                and lat >= P.BREAKER["latency_to_open_ms"]))
        measured = {"closed": b["closed"], "samples": len(b["outcomes"]),
                    "bad": bad, "window": window}
        if not (b["closed"] and len(b["outcomes"]) == window and bad == 0):
            raise OnsetRuleViolation(
                "the blackhole may begin only after the group's breaker is "
                f"measured healthy; measured {measured} — a pre-opened "
                "breaker cannot stand in for outage onset")
        return measured

    def submit(self, kind: str, role: str, mode: str, shape: str,
               episode: int | None = None) -> dict:
        """Post one report through the one-bar link at the next paced slot."""
        self._alive()
        now = time.monotonic()
        self._next_at = max(self._next_at, now)
        time.sleep(self._next_at - now)
        self._next_at += PACE_S
        seq = f"r{self.run_index}-{next(self._seq)}"
        s = {"run": self.run_index, "seq": seq,
             "role": role, "mode": mode, "shape": shape, "episode": episode,
             "priority": kind,
             "text": content(kind, self.rng),
             "link_seed": self.rng.random()}
        s["future"] = self.pool.submit(self._post, s)
        self.subs.append(s)
        return s

    def _post(self, s):
        rng = random.Random(s["link_seed"])
        body = json.dumps({"content_text": s["text"]}).encode()
        up, lost_up = link(len(body) + 200, rng, PROFILE["up_bps"])
        time.sleep(PROFILE["rtt_s"] / 2 + up)
        s["t_sent"] = datetime.now(timezone.utc)
        c = http.client.HTTPConnection("127.0.0.1", self.api_port, timeout=60)
        try:
            c.request("POST", "/api/reports", body,
                      {"Content-Type": "application/json"})
            r = c.getresponse()
            data, s["http_status"] = r.read(), r.status
        finally:
            c.close()
        down, lost_down = link(len(data) + 200, rng, PROFILE["down_bps"])
        time.sleep(PROFILE["rtt_s"] / 2 + down)
        s["link_lost_segments"] = lost_up + lost_down
        s["t_acked"] = datetime.now(timezone.utc)
        out = json.loads(data) if s["http_status"] == 200 else {}
        s["disposition"] = out.get("disposition")
        s["card_id"] = out.get("card_id")
        return s

    def _resolve(self, subs):
        """Every submission answered — and ADMITTED: the pacing keeps the
        fast path open, so a queued one breaks the run's premise loudly."""
        for s in subs:
            s["future"].result(120)
            if s.get("disposition") != "admitted":
                raise RunError(f"{s['seq']} was not admitted "
                               f"(HTTP {s.get('http_status')}, "
                               f"{s.get('disposition')})")

    def _observe(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            while not self._stop.is_set():
                page = self.reader(conn, tenant_id=T)
                with conn.cursor() as cur:
                    at = _db_now(cur)
                rows = _page_rows(page)
                self.obs.ingest(at, rows, page.total)
                if self.keep_pages:
                    self.pages.append((at, rows, page.total))
                time.sleep(POLL_S)
        except Exception as exc:          # noqa: BLE001 — named in the record
            self.errors.append(f"observer: {type(exc).__name__}: {exc}")
        finally:
            conn.close()

    def _wait(self, subs, done, timeout: float, what: str):
        self._resolve(subs)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self._alive()
            if all(done(s) for s in subs):
                return True
            time.sleep(0.1)
        self.errors.append(f"timeout waiting for {what}: "
                           f"{[s['seq'] for s in subs if not done(s)]}")
        return False

    def _actionable(self, s):
        return s.get("card_id") in self.obs.first

    def _concluded(self, subs, timeout=90.0):
        """Every card off the understanding path, its pass sealed."""
        self._resolve(subs)
        ids = [s["card_id"] for s in subs if s.get("card_id")]
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self._alive()
            rows = self._q(
                "SELECT count(*) FROM spine.cards c WHERE c.tenant_id = %s "
                "AND c.card_id = ANY(%s::uuid[]) AND (c.base IN "
                "('received', 'understanding') OR NOT EXISTS (SELECT 1 FROM "
                "spine.event_staging s WHERE s.tenant_id = c.tenant_id AND "
                "s.card_id = c.card_id AND s.literal IN "
                "('understand.pipeline_degraded', "
                "'understand.pipeline_completed')))", T, ids)
            if rows[0][0] == 0:
                return True
            time.sleep(0.2)
        self.errors.append(f"passes never concluded: {len(ids)} cards")
        return False

    def _dispose(self, subs):
        """The operator clears what the phase created (tripwire cards cannot
        be disposed: their overlay blocks terminals)."""
        self._concluded(subs)
        for s in subs:
            if s.get("card_id") and s["priority"] != "tripwire_lexicon":
                try:
                    dispose_not_campus(
                        self.conn, tenant_id=T, card_id=s["card_id"],
                        actor_ref=OPERATOR,
                        reason="AC-5 campaign: outage backlog cleared "
                               "after measurement")
                except Exception as exc:  # noqa: BLE001 — named, not hidden
                    self.errors.append(
                        f"dispose {s['seq']}: {type(exc).__name__}: {exc}")

    # ── preload, warm-up, the two modes ──
    def _preload(self, n: int) -> int:
        """Terminal history: received, understood by an instant healthy
        fake, disposed — every table a run writes, before it starts."""
        from packages.spine.understand.prompts import graph_release_in_force
        from packages.spine.worker import _taxonomy_release_in_force
        claims = healthy_claims(graph_release_in_force(self.conn))
        taxonomy = _taxonomy_release_in_force(self.conn)
        prompts = {s: f"preload prompt for {s}" for r in P.ROUNDS for s in r}
        rng = random.Random(f"{self.seed}:{self.run_index}:preload")
        for _ in range(n):
            # The OPERATOR channel: history must not count against the
            # damper's 60 s member-web window the run is paced under.
            out = intake_report(
                self.conn, tenant_id=T, source_channel="operator_console",
                reporter_ref=None, verification_tier="operator",
                content_text=content("normal", rng),
                provenance={"source": "operator_console", "chain": "direct"},
                intake_priority="normal")
            P.run_pipeline(
                self.conn, tenant_id=T, card_id=out["card_id"],
                call=lambda step, prompt, on_progress: (
                    on_progress(), claims[step])[1],
                prompts=prompts, input_refs=[f"report:{out['report_id']}"],
                model_for=lambda step: MODEL, taxonomy_release=taxonomy,
                health=P.ProviderHealth())
            dispose_not_campus(self.conn, tenant_id=T,
                               card_id=out["card_id"], actor_ref=OPERATOR,
                               reason="AC-5 campaign preload: history")
        return n

    def warmup(self, seconds: float):
        """Paced healthy traffic through the whole system; the operator
        clears it once a minute, so the open queue never nears page one's
        200-row limit."""
        self._set_shape("healthy", "warmup")
        subs, end = [], time.monotonic() + seconds
        cleared, last = 0, time.monotonic()
        while time.monotonic() < end:
            subs.append(self.submit(_pick(WARMUP_MIX, self.rng), "warmup",
                                    "warmup", "healthy"))
            if time.monotonic() - last >= 60:
                self._dispose(subs[cleared:-1])
                cleared, last = len(subs) - 1, time.monotonic()
        self._dispose(subs[cleared:])
        return subs

    def episode(self, shape: str, n: int, index: int, *,
                sabotage_preopen: bool = False) -> list[dict]:
        """MODE A, one onset: clear, heal by traffic, MEASURE, then fail."""
        self._set_shape("healthy", f"A{index}-warm")
        self._clear_breaker()
        warm = [self.submit("normal", "warm", "A", "healthy", index)
                for _ in range(WARM_PER_EPISODE)]
        self._concluded(warm)
        if sabotage_preopen:          # the witness's hand, never the run's
            self._q("UPDATE spine.provider_health SET opened_at = now() "
                    "WHERE provider = %s RETURNING provider",
                    self._provider())
        measured = self._onset_gate()
        with self.conn.cursor() as cur:
            onset_at = _db_now(cur)
        self._set_shape(shape, f"A{index}")
        timed = [self.submit(_pick(TIMED_MIX, self.rng), "timed", "A", shape,
                             index) for _ in range(n)]
        self._wait(timed, self._actionable, 120, f"episode A{index}")
        # Every pass ENDS before the next episode clears the breaker: a hung
        # card lands at the card deadline and records its failure later.
        self._concluded(timed)
        self.episodes.append({"mode": "A", "index": index, "shape": shape,
                              "onset_gate": measured,
                              "onset_at": onset_at,
                              "warm": [s["seq"] for s in warm],
                              "timed": [s["seq"] for s in timed]})
        return warm + timed

    def mode_a(self, shapes: dict) -> list[dict]:
        plan = [sh for sh, k in shapes.items()
                for _ in range(k // ONSET_PER_EPISODE)]
        self.rng.shuffle(plan)
        made = []
        for i, shape in enumerate(plan):
            made += self.episode(shape, ONSET_PER_EPISODE, i)
        return made

    def mode_b(self, shapes: dict) -> list[dict]:
        self._set_shape("extreme_latency", "B")
        made = []
        while self._breaker()["closed"]:           # priming, never timed
            s = self.submit("normal", "priming", "B", "extreme_latency")
            made.append(s)
            self._concluded([s])
            if len(made) > 2 * ONSET_PER_EPISODE:
                raise RunError("the blackhole never opened the breaker")
        windows = shapes["half_open_retrip"]
        per = shapes["open_breaker"] // windows
        for w in range(windows):
            opened = [self.submit(_pick(TIMED_MIX, self.rng), "timed", "B",
                                  "open_breaker", w) for _ in range(per)]
            self._concluded(made + opened)
            while True:                       # the DB clock opens the window
                self._alive()
                b = self._breaker()
                if (not b["closed"] and not b["probing"]
                        and b["open_for_s"] >= P.BREAKER["open_seconds"]):
                    break
                time.sleep(0.1)
            probe = self.submit(_pick(TIMED_MIX, self.rng), "timed", "B",
                                "half_open_retrip", w)
            self._concluded([probe])
            made += opened + [probe]
        self._wait([s for s in made if s["role"] == "timed"],
                   self._actionable, 120, "mode B")
        return made

    # ── after the run: sealed facts, counts and the record ──
    def _seal_facts(self, subs):
        ids = [s["card_id"] for s in subs if s.get("card_id")]
        rec = dict(((str(c), at) for c, at in self._q(
            "SELECT card_id, created_at FROM spine.event_staging WHERE "
            "tenant_id = %s AND literal = 'report.received' AND "
            "card_id = ANY(%s::uuid[])", T, ids)))
        ev: dict[str, list] = {}
        for c, lit, at, payload in self._q(
                "SELECT card_id, literal, created_at, payload FROM "
                "spine.event_staging WHERE tenant_id = %s AND "
                "card_id = ANY(%s::uuid[]) AND literal IN "
                "('understand.card_landed', 'understand.pipeline_degraded', "
                "'understand.pipeline_completed') ORDER BY created_at",
                T, ids):
            ev.setdefault(str(c), []).append((lit, at, payload))
        for s in subs:
            c = s.get("card_id")
            s["received_at"] = rec.get(c)
            events = ev.get(c, [])
            landed = [at for lit, at, _ in events]
            s["landed_record_at"] = landed[0] if landed else None
            s["card_landed"] = any(lit == "understand.card_landed"
                                   for lit, _, _ in events)
            causes = next((p.get("cause", []) for lit, _, p in events
                           if lit.startswith("understand.pipeline")), None)
            s["causes"] = causes
            s["realized"] = (
                None if causes is None
                else "breaker_open" if causes == ["breaker_open"]
                else "transport_error" if "transport_error" in causes
                else "timeout" if {"first_progress", "hard_timeout"} & set(
                    causes) else ",".join(causes) or "completed")
            if s["received_at"] and s["landed_record_at"]:
                s["latency_record_s"] = (s["landed_record_at"]
                                         - s["received_at"]).total_seconds()

    def run(self) -> dict:
        """Warm-up, mode A, mode B; graded. Assumes `start()`."""
        warm = self.warmup(self.cfg["warmup_s"]) if self.cfg["warmup_s"] else []
        a = self.mode_a(self.cfg["mode_a"])
        self._seal_facts(a)
        self._dispose(a)
        b = self.mode_b(self.cfg["mode_b"])
        self._seal_facts(b)
        return self._record(warm, a, b)

    def _calls_summary(self) -> dict:
        out: dict[str, dict] = {}
        for line in self.calls.read_text().splitlines():
            c = json.loads(line)
            k = f"{c['phase'] or '?'}:{c['shape']}"
            d = out.setdefault(k, {"calls": 0, "lost_segments": 0})
            d["calls"] += 1
            d["lost_segments"] += c["lost"]
        summary: dict[str, dict] = {}
        for k, d in out.items():
            phase, shape = k.split(":", 1)
            group = "warmup" if phase == "warmup" else (
                "mode_a_warm" if phase.endswith("-warm") else
                "mode_a" if phase.startswith("A") else "mode_b")
            g = summary.setdefault(f"{group}:{shape}",
                                   {"calls": 0, "lost_segments": 0})
            g["calls"] += d["calls"]
            g["lost_segments"] += d["lost_segments"]
        return summary

    def _beat_errors(self) -> dict:
        n, kinds = 0, {}
        for line in self.worker_log.read_text(errors="replace").splitlines():
            if '"errors"' in line:
                n += 1
                try:
                    errs = json.loads(line.split("beat: ", 1)[1])["errors"]
                except (IndexError, ValueError, KeyError):
                    continue
                for organ, msg in errs.items():
                    kinds[f"{organ}: {msg[:160]}"] = kinds.get(
                        f"{organ}: {msg[:160]}", 0) + 1
        return {"beats_with_errors": n, "errors": kinds}

    def _record(self, warm, a, b) -> dict:
        timed_a = [s for s in a if s["role"] == "timed"]
        timed_b = [s for s in b if s["role"] == "timed"]
        names = {s["card_id"]: s["seq"] for s in self.subs
                 if s.get("card_id")}
        grade = {"mode_a": grade_mode(timed_a, self.obs, names),
                 "mode_b": grade_mode(timed_b, self.obs, names)}
        created = len(warm) + len(a) + len(b)
        pins = _pins(self.host_config or {})
        pinned = pins["cpus"] == 2 and pins["memory_gib"] == 8
        reasons = [f"{m}: {r}" for m, g in grade.items() for r in g["reasons"]]
        if self.preloaded < created:
            reasons.append(f"preload {self.preloaded} < created {created}")
        if not pinned:
            reasons.append("the database box is not pinned as asked")
        if self.obs.truncated:
            reasons.append(f"{self.obs.truncated} truncated queue page(s)")
        if self.errors:
            reasons.append(f"{len(self.errors)} harness error(s)")
        return {
            "run": self.run_index,
            "host_at_start": self.host_at_start, "host_at_end": _host_now(),
            "utc_start": self.started_utc.isoformat(),
            "utc_end": datetime.now(timezone.utc).isoformat(),
            "verdict": "RED" if reasons else "GREEN", "reasons": reasons,
            "grade": grade,
            "counts": {
                "preloaded": self.preloaded, "created_in_run": created,
                "warmup_submissions": len(warm),
                "mode_a": {"warm": sum(s["role"] == "warm" for s in a),
                           "timed": len(timed_a)},
                "mode_b": {"priming": sum(s["role"] == "priming" for s in b),
                           "timed": len(timed_b)},
                "admitted": sum(s.get("disposition") == "admitted"
                                for s in warm + a + b),
                "not_admitted": [s["seq"] for s in warm + a + b
                                 if s.get("disposition") != "admitted"],
                "observer_polls": self.obs.polls,
                "truncated_pages": self.obs.truncated},
            "episodes": self.episodes,
            "database_host_config": pins,
            "provider_calls": self._calls_summary(),
            "retries": {
                "generator_http_retries": 0,
                "generator_lost_segments": sum(
                    s.get("link_lost_segments", 0) for s in warm + a + b)},
            "worker": self._beat_errors(),
            "harness_errors": self.errors,
            "submissions": [_row(s) for m in ("mode_a", "mode_b")
                            for s in grade[m].pop("rows")],
        }


def _iso(x):
    return x.isoformat() if hasattr(x, "isoformat") else x


def _round(x):
    """Every float to six decimals: a raw load average can carry a
    ten-digit fraction, a bare run the person-data register reads as a
    telephone number — the first full record could not be committed."""
    if isinstance(x, float):
        return round(x, 6)
    if isinstance(x, dict):
        return {k: _round(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_round(v) for v in x]
    return x


def render(obj, indent: int | None = 1) -> str:
    """The writer's one serializer, for the record and for each raw row."""
    return json.dumps(_round(obj), indent=indent, sort_keys=True,
                      default=_iso)


def _row(s: dict) -> dict:
    keep = ("run", "seq", "mode", "shape", "episode", "priority",
            "http_status", "disposition", "received_at", "landed_record_at",
            "observed_at", "latency_s", "latency_record_s", "card_landed",
            "causes", "realized", "queue_position", "queue_total",
            "link_lost_segments", "t_sent", "t_acked")
    return {k: _iso(s.get(k)) for k in keep}


# ── the campaign record (law 2) ───────────────────────────────────────────
def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def environment() -> dict:
    info = _docker_json("info", "--format", "{{json .}}") or {}
    git = lambda *a: subprocess.run(  # noqa: E731
        ("git", "-C", str(REPO), *a), capture_output=True,
        text=True).stdout.strip()
    with psycopg.connect(db_util.DSN, autocommit=True) as c, c.cursor() as cur:
        cur.execute("SHOW server_version")
        server = cur.fetchone()[0]
        cur.execute("SELECT count(*), max(version) FROM "
                    "spine.schema_migrations")
        migrations, top = cur.fetchone()
        cur.execute("SELECT release_id, kind FROM spine.releases "
                    "ORDER BY kind, release_id")
        releases = cur.fetchall()
    return {
        "code_sha": git("rev-parse", "HEAD"),
        "code_dirty": git("status", "--porcelain").splitlines(),
        "schema": {"migrations_applied": migrations, "latest": top,
                   "migration_files_sha256": hashlib.sha256(b"".join(
                       m.read_bytes() for m in db_util.MIGRATIONS)).hexdigest(),
                   "releases": [f"{k}:{r}" for r, k in releases]},
        "model": {"model_id": MODEL[0], "model_version": MODEL[1],
                  "serving": "FaultDouble at the pipeline call seam, inside "
                             "the worker process; no provider, no network",
                  "budgets": P.BUDGETS, "breaker": P.BREAKER},
        "dependencies": {
            "python": sys.version.split()[0], "postgresql": server,
            "docker_server": info.get("ServerVersion"),
            "image": db_util.IMAGE,
            "image_id": (_docker_json("image", "inspect", db_util.IMAGE,
                                      "--format", "{{json .Id}}")),
            **{p: importlib.metadata.version(p) for p in (
                "psycopg", "fastapi", "uvicorn", "pydantic", "starlette")}},
        "host": {"platform": platform.platform(), "cpus": os.cpu_count(),
                 "docker_vm_cpus": info.get("NCPU"),
                 "docker_vm_memory_gib": round(
                     (info.get("MemTotal") or 0) / 1024 ** 3, 2),
                 "unpinned": ["api (uvicorn)", "worker", "generator",
                              "observer"]},
        "settings": {"worker_interval_s": 0, "pace_s": PACE_S,
                     "poll_s": POLL_S, "profile": PROFILE,
                     "warm_per_episode": WARM_PER_EPISODE,
                     "onset_per_episode": ONSET_PER_EPISODE,
                     "latency_hang_s": LATENCY_HANG_S,
                     "timed_mix": TIMED_MIX, "warmup_mix": WARMUP_MIX,
                     "actionable_bases": sorted(ACTIONABLE)},
        "artifact_hashes": {str(p.relative_to(REPO)): _sha256(p) for p in (
            Path(__file__).resolve(),
            REPO / "packages/spine/tests/test_ac5_model_down.py",
            REPO / "packages/spine/tests/db_util.py",
            REPO / "packages/spine/understand/pipeline.py",
            REPO / "packages/spine/worker.py",
            REPO / "packages/spine/console/queue.py")},
    }


def run_campaign(cfg: dict, scratch: Path, seed: int) -> dict:
    """`cfg["runs"]` independent runs; the worst complete run is graded."""
    runs, env = [], None
    t0 = datetime.now(timezone.utc)
    for i in range(cfg["runs"]):
        camp = Campaign(cfg, scratch, i, seed)
        try:
            camp.start()
            env = env or environment()
            runs.append(camp.run())
        except Exception as exc:          # noqa: BLE001 — an incomplete run
            runs.append({"run": i, "verdict": "INCOMPLETE",
                         "reasons": [f"{type(exc).__name__}: {exc}"]})
        finally:
            camp.stop()
    complete = [r for r in runs if r["verdict"] != "INCOMPLETE"]
    worst = max(complete, key=lambda r: (
        r["verdict"] == "RED",
        max((r["grade"][m]["max_s"] or 0) for m in ("mode_a", "mode_b"))),
        default=None)
    verdict = ("INCOMPLETE" if len(complete) < len(runs) or worst is None
               else worst["verdict"])
    return {"floor": "AC-5", "config": cfg, "seed": seed,
            "utc_start": t0.isoformat(),
            "utc_end": datetime.now(timezone.utc).isoformat(),
            "verdict": verdict,
            "graded_run": worst["run"] if worst else None,
            "environment": env, "runs": runs}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--worker", nargs=2, metavar=("CONTROL", "CALLS"),
                    help=argparse.SUPPRESS)
    ap.add_argument("--api", type=int, metavar="PORT", help=argparse.SUPPRESS)
    ap.add_argument("--smoke", action="store_true",
                    help="the gate's short shape: one run, no warm-up")
    ap.add_argument("--seed", type=int, default=5025)
    ap.add_argument("--out", default=str(REPO / "evidence" / "floors" / "ac5"))
    args = ap.parse_args(argv)
    if args.worker:
        return worker_main(Path(args.worker[0]), Path(args.worker[1]))
    if args.api:
        return api_main(args.api)
    cfg = SMOKE if args.smoke else FULL
    with tempfile.TemporaryDirectory(prefix="ac5-") as tmp:
        record = run_campaign(cfg, Path(tmp), args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = record["utc_start"][:19].replace(":", "").replace("-", "")
    stem = f"ac5-{cfg['name']}-{stamp}"
    rows = [r for run in record["runs"] for r in run.pop("submissions", [])]
    raw = out / f"{stem}.submissions.jsonl"
    raw.write_text("".join(render(r, None) + "\n" for r in rows))
    record["artifacts"] = {raw.name: _sha256(raw)}
    path = out / f"{stem}.json"
    path.write_text(render(record) + "\n")
    print(f"{record['verdict']} · {path} · sha256 {_sha256(path)}")
    return 0 if record["verdict"] == "GREEN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
