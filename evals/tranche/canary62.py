"""THE CANARY WRAPPER (D-136 ruling 1 — fire the 62 on a MEASURED wire).

The crawl council's finding: at bad hours the provider streams too slowly
for any lawful budget (7/10 cut mid-stream, 3/10 silent, $0 billed), so a
fire at such an hour spends the corpus measuring Fireworks' worst hour
instead of the mind. His ruling: before each fire an unbilled reachability
check; the first newly-run case is the CANARY — a CUT/$0 canary classifies
the hour as WIRE-BAD, exits WITHOUT burning a stop-law cycle, and retries
at the next window. A stop on a wire that showed real progress is a REAL
stop and comes to the council per ruling 4's cycle.

PURE HALF / DRIVER HALF, the tranche suite's own pattern: `classify_fire`
reads rows and returns the word; the driver loops fires. The stop LAW is
untouched — run_tranche halts exactly as before; this wrapper only decides
whether an hour's halt was the wire's or the mind's.

THE KEY NEVER APPEARS HERE (env only; reachability sends it as a header to
the provider's own models endpoint and prints only the status code).

Run detached (hours): caffeinate -dims python3 evals/tranche/canary62.py
Log: evals/records/canary62-log.txt (appended, timestamped by the DB clock
of each fire's own record; this script stamps attempt ordinals only).
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[2]
RECORDS = REPO / "evals" / "records"
LOG = RECORDS / "canary62-log.txt"
MAX_ATTEMPTS = 12          # ~half a day of hourly windows, then give up loudly
RETRY_SECONDS = 3600.0

WIRE_BAD = "WIRE_BAD"      # every new row cut by the card clock, ~nothing billed
PROGRESS = "PROGRESS"      # at least one new row shows the wire actually served
REAL_STOP = "REAL_STOP"    # the stop law fired on an hour that was serving
COMPLETE = "COMPLETE"      # 59/59, no stop
NO_NEW_ROWS = "NO_NEW_ROWS"


def classify_fire(prev_rows, record) -> str:
    """The pure word for one fire, from the record's own rows.

    A NEW row "shows the wire served" when its case PASSED, or its u1
    disagreement shows the machine SPOKE (a disagreement that is not an
    ABSTAINED line), or spend rose WITHIN this fire's own rows, on a
    row in which the provider itself measured a call — never against a
    prior fire's meter: each fire runs a fresh scratch DB, so
    `spend_total_usd` restarts near zero per fire and cross-fire deltas
    compare different clocks (the first door's F3; the earlier version
    tested a monotone meter the runner does not have). Direction of
    error: a wire that served one slow token before every cut still
    reads WIRE_BAD — this classifier protects the corpus from bad hours;
    it cannot certify a good one.
    """
    rows = record.get("results", [])
    new = rows[len(prev_rows):]
    if not new:
        return NO_NEW_ROWS
    def spoke(row):
        if row.get("passed"):
            return True
        u1 = [d for d in row.get("disagreements", [])
              if d.startswith("u1")]
        return bool(u1) and "ABSTAINED" not in u1[0]
    def billed_within_fire():
        # The meter also counts calls that were cut off (0117), so it is
        # read only on rows in which the provider measured a call. A row
        # from before that count existed has the meter alone.
        spends = [(r.get("spend_total_usd") or 0.0) for r in new
                  if (r.get("report_spend_evidence") or {}).get(
                      "measured_calls", True)]
        if spends and spends[0] > 0.001:
            return True
        return any(b - a > 0.001 for a, b in zip(spends, spends[1:]))
    any_served = any(spoke(r) for r in new) or billed_within_fire()
    if record.get("stop"):
        return REAL_STOP if any_served else WIRE_BAD
    if len(rows) >= 59:
        return COMPLETE
    return PROGRESS if any_served else WIRE_BAD


def _log(msg):
    line = f"[canary62] {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def _reachable() -> bool:
    key = os.environ.get("FIREWORKS_API_KEY", "").strip()
    req = urllib.request.Request(
        "https://api.fireworks.ai/inference/v1/models",
        headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            _log(f"reachability: HTTP {r.status}")
            return r.status == 200
    except Exception as e:  # status only, never the body/key
        _log(f"reachability: {type(e).__name__}")
        return False


SEALED = RECORDS / "the-62-2026-08-20-stopped.json"


def _today_out():
    """D-138 ruling 1: an explicit TRANCHE_OUT pins the whole campaign
    to ONE record across days (the final run's file), which is what the
    revival is FOR — the UTC-dated default remains for a fresh start."""
    explicit = os.environ.get("TRANCHE_OUT")
    if explicit:
        return pathlib.Path(explicit)
    import datetime
    d = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    return RECORDS / f"the-62-{d}.json"


def _prev_rows(out: pathlib.Path):
    """What the record will hold BEFORE this fire's first new row — the
    carry-aware read (the first door's F1): when OUT does not exist yet,
    `run62.sh` seeds it from the SEALED base (cases 1–2, whose rows bill
    a prior month's meter), so `prev` must be the sealed rows, never [].
    """
    if out.exists():
        return json.loads(out.read_text())["results"]
    if SEALED.exists():
        return json.loads(SEALED.read_text())["results"]
    return []


def main() -> int:
    for attempt in range(1, MAX_ATTEMPTS + 1):
        _log(f"attempt {attempt}/{MAX_ATTEMPTS}")
        if not _reachable():
            _log("wire unreachable — waiting for the next window")
            time.sleep(RETRY_SECONDS)
            continue
        # ONE pinned path per attempt (the first door's F2): run62.sh
        # stamps its own UTC date at ITS start, so a fire straddling
        # midnight would write day-D's file while a re-computed read
        # looked in day-D+1's — a real outcome silently dropped and the
        # next carry re-billing the tranche. TRANCHE_OUT pins the path
        # for the fire AND the post-read; run62's own seal-guard still
        # refuses the sealed path (ours never names it).
        out = _today_out()
        prev = _prev_rows(out)
        env = dict(os.environ, TRANCHE_OUT=str(out))
        r = subprocess.run(["bash", str(REPO / "evals/tranche/run62.sh")],
                           capture_output=True, text=True, env=env)
        (RECORDS / "canary62-lastfire.txt").write_text(
            r.stdout[-8000:] + "\n--- stderr ---\n" + r.stderr[-2000:],
            encoding="utf-8")
        if not out.exists():
            _log("no record written — treating as wire-bad window")
            time.sleep(RETRY_SECONDS)
            continue
        record = json.loads(out.read_text())
        word = classify_fire(prev, record)
        _log(f"fire classified: {word} "
             f"(rows {len(record.get('results', []))}, "
             f"stop={'yes' if record.get('stop') else 'no'})")
        if word == COMPLETE:
            _log("THE 62 COMPLETED — postmortem is next")
            return 0
        if word == REAL_STOP:
            _log("REAL STOP on a serving wire — ruling 4's cycle counts "
                 "this one; the council path opens")
            return 2
        if word == PROGRESS:
            _log("progress without completion — refiring now")
            continue
        # WIRE_BAD or NO_NEW_ROWS: the hour is bad; no stop-cycle burn
        _log("wire-bad window — sleeping to the next")
        time.sleep(RETRY_SECONDS)
    _log("attempt budget exhausted — paging is the caller's duty")
    return 3


if __name__ == "__main__":
    sys.exit(main())
