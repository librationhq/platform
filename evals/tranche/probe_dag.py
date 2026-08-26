"""THE DAG-SHAPED LATENCY PROBE (D-134 ruling 2 — his authorized spend).

The 62's two starved stops died at the LAW-QUOTED 4.0s first-progress
budget, and D-133's forensics showed the starvation living in the PARALLEL
round: u2 streamed while u3/u4 sat at zero beside it. A sequential probe
would therefore measure the wrong thing (the council's own addendum). This
probe mirrors the pipeline's dispatch shape per round: ONE solo call (round
1's u1), then FOUR concurrent calls (round 2 at its full width; today's
production width is three with u5 structurally skipped, so four bounds it
from above). N rounds; every call's time-to-first-progress recorded.

FIDELITY, STATED: the calls go through `router.build_call` — the SAME
factory, headers, streaming reader, and watchdog the pipeline uses; TWO
budgets are widened and both are stated: first-progress (production's
`BUDGETS["first_progress_seconds"]`; 4.0s at this probe's design time,
6.0s since the D-135 ruling) -> 30s (so the probe can SEE latencies beyond
the production budget instead of aborting at them) and the
hard timeout 30s -> 60s (a 30s first-progress budget inside a 30s hard
timeout would abort at the moment progress arrived). The prompt is synthetic filler
LENGTH-MATCHED to u1's real prefill (~1,280 tokens in, per the sealed
fire-2 row) because time-to-first-token scales with prefill; output is
capped tiny (32 tokens) so the whole probe stays in cents.

DIRECTION OF ERROR: this measures THIS ROUTER at THIS HOUR with a
neutral-content prompt of matched length — a distribution, not a
guarantee; content-dependent prefill effects and other hours' load are
outside it.

THE KEY NEVER APPEARS HERE. `build_call` reads it from the provider's own
env var (`.env` sourced by the wrapper); nothing prints it.

Run: set -a; . ./.env; set +a; python3 evals/tranche/probe_dag.py
Record: evals/records/dag-probe-<utc-date-time>.json (timestamped —
same-day re-runs never overwrite)
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import time
from datetime import datetime, timezone

REPO = str(pathlib.Path(__file__).resolve().parents[2])
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from packages.spine.understand.router import build_call  # noqa: E402
from packages.spine.understand.client import CallAborted  # noqa: E402
from packages.spine.understand.runs import Prompt  # noqa: E402
from packages.spine.understand.pipeline import BUDGETS  # noqa: E402

_BUDGET_MS = BUDGETS["first_progress_seconds"] * 1000.0

#: The ruled route — the tranche's own (D-094 key custody; D-128 ruling 1
#: fired the 62 on it; the sealed records carry the same pair verbatim).
#: A different provider/model would be a FORK and is not taken here.
PROVIDER = "fireworks"
MODEL = "accounts/fireworks/routers/kimi-k3-us"

ROUNDS = 6            # ruled 5-10; 6 rounds = 30 calls ≈ 40k tokens in
CONCURRENT = 4        # round 2 at full DAG width (today's width is 3)
PROBE_BUDGET_S = 30.0 # widened so >4.0s latencies are SEEN, not aborted
HARD_TIMEOUT_S = 60.0
MAX_OUT_TOKENS = 32

#: Neutral filler LENGTH-MATCHED to the sealed u1 row's prefill (1,280
#: tokens in). Four chars ~ one token -> 5,120 chars; the sentence is
#: 116 chars, so 44 repetitions land at ~5,104 chars
#: (~1,276 tokens). The ask at the end keeps output tiny.
_FILLER = ("campus continuity systems keep careful records of ordinary "
           "operational facts so that later readers can verify them. " * 44)
#: A real `Prompt` (runs.Prompt), NOT a dict — `_turns` type-checks for
#: the class and would otherwise ship the dict itself as the user turn's
#: content, which the provider 400s. The first probe run did exactly
#: that: 30/30 uniform ProviderHTTPError, zero tokens billed — a
#: clean-looking zero that was, as the law says, a question about the
#: TOOL.
PROMPT = Prompt(system=_FILLER,
                user="Reply with exactly this JSON and nothing else: "
                     '{"ok": true}')


def one_call(call, tag):
    """One probed call: dispatch → first on_progress → completion."""
    t0 = time.monotonic()
    first = [None]

    def on_progress(*_a, **_k):
        if first[0] is None:
            first[0] = time.monotonic() - t0

    row = {"tag": tag}
    try:
        result = call("probe", PROMPT, on_progress)
        row.update(outcome="completed",
                   tokens_in=result.tokens_in,
                   tokens_out=result.tokens_out,
                   model_served=result.model_served)
    except CallAborted as e:
        row.update(outcome=f"aborted:{e.cause}")
    except Exception as e:  # recorded, never swallowed silently
        row.update(outcome=f"error:{type(e).__name__}")
    row["first_progress_ms"] = (round(first[0] * 1000, 1)
                                if first[0] is not None else None)
    row["total_ms"] = round((time.monotonic() - t0) * 1000, 1)
    return row


def main() -> int:
    call = build_call(provider=PROVIDER, model=MODEL,
                      first_progress_seconds=PROBE_BUDGET_S,
                      hard_timeout_seconds=HARD_TIMEOUT_S,
                      max_tokens=MAX_OUT_TOKENS)
    rounds = []
    for r in range(1, ROUNDS + 1):
        solo = one_call(call, f"r{r}.solo")
        print(f"[{r}/{ROUNDS}] solo: {solo['outcome']} "
              f"first={solo['first_progress_ms']}ms", flush=True)
        results, threads = [None] * CONCURRENT, []
        for i in range(CONCURRENT):
            t = threading.Thread(
                target=lambda i=i: results.__setitem__(
                    i, one_call(call, f"r{r}.par{i + 1}")))
            threads.append(t)
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        for row in results:
            print(f"        {row['tag']}: {row['outcome']} "
                  f"first={row['first_progress_ms']}ms", flush=True)
        rounds.append({"solo": solo, "parallel": results})

    firsts = sorted(r["first_progress_ms"]
                    for rd in rounds
                    for r in [rd["solo"], *rd["parallel"]]
                    if r["first_progress_ms"] is not None)
    n = len(firsts)
    summary = {
        "n_measured": n,
        "n_total": ROUNDS * (1 + CONCURRENT),
        "min_ms": firsts[0] if n else None,
        "p50_ms": firsts[n // 2] if n else None,
        "p90_ms": firsts[int(n * 0.9)] if n else None,
        "max_ms": firsts[-1] if n else None,
        # over-budget counters follow the LIVE production budget, not a
        # number frozen at the probe's birth — the D-135 raise made the
        # hardcoded 4000 a stale threshold one sitting after it landed.
        "budget_ms": _BUDGET_MS,
        "over_budget": sum(1 for f in firsts if f > _BUDGET_MS),
        # F4: a call that aborts before ANY progress is the starvation
        # signature itself — it must headline, not hide in the rows.
        "n_aborted_before_progress": ROUNDS * (1 + CONCURRENT) - n,
        "solo_over_budget": sum(
            1 for rd in rounds
            if (rd["solo"]["first_progress_ms"] or 0) > _BUDGET_MS),
        "parallel_over_budget": sum(
            1 for rd in rounds for r in rd["parallel"]
            if (r["first_progress_ms"] or 0) > _BUDGET_MS),
    }
    record = {"ran_at": datetime.now(timezone.utc).isoformat(),
              "provider": PROVIDER, "model": MODEL,
              "probe_budget_s": PROBE_BUDGET_S,
              "prompt_prefill_chars": len(_FILLER),
              "direction_of_error": (
                  "this router at this hour, neutral filler of matched "
                  "prefill length; not a guarantee of other hours or "
                  "real prompt content"),
              "rounds": rounds, "summary": summary}
    out = (pathlib.Path(REPO) / "evals" / "records" /
           f"dag-probe-{datetime.now(timezone.utc):%Y-%m-%d-%H%M%S}.json")
    out.write_text(json.dumps(record, indent=1), encoding="utf-8")
    print("record:", out, flush=True)
    print(json.dumps(summary, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
