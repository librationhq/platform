#!/usr/bin/env python3
"""evals/mind_cost.py — dollars per report for the mind on Claude, measured
over recorded passes (ruling 253: "a $-per-report measurement before it is
switched on"; ruling 255: the per-report and per-minute rates derive from
measured cost).

    PYTHONPATH=. python3 evals/mind_cost.py [dump.sql]

Reads the `spine.ai_runs` COPY block of a pg_dump (default: the 47 recorded
passes of 2026-08-29), takes each step's SEALED token counts (estimated rows
included, as the ledger prices them; NULL rows are steps never dispatched),
and prices them at Anthropic's published rates for the model each step would
ask on Claude: `router.FIRST_PASS_STEPS` → `router.CLAUDE_FIRST_PASS`, every
other step → `router.CLAUDE_UNDERSTANDING`. No network, no database, no key.

**A PROXY, SAID ON EVERY RUN.** The recorded tokens are kimi-k3's, counted by
its tokenizer at its ratified "medium" reasoning; Claude's tokenizer and
claude-fable-5-1's always-on thinking will move both columns. The capped
sandbox run measures Claude itself; this prices the recorded shape.
"""
from __future__ import annotations

import pathlib
import statistics
import sys

from packages.spine.understand.pipeline import ROUNDS, STEPS_WITHOUT_AN_INPUT
from packages.spine.understand.router import (
    CLAUDE_FIRST_PASS, CLAUDE_PUBLISHED_USD_PER_MTOK, CLAUDE_UNDERSTANDING,
    FIRST_PASS_STEPS)
from packages.spine.worker import BEAT_SECONDS, CARDS_PER_BEAT, MAX_TOKENS_PER_STEP

DEFAULT = (pathlib.Path(__file__).resolve().parent / "records"
           / "the-47-mind-outputs-2026-08-29.sql")
COLUMNS = ("run_id", "tenant_id", "card_id", "step", "model_id",
           "model_version", "prompt_hash", "input_refs", "output",
           "confidence", "tokens_in", "tokens_out", "latency_ms",
           "source_refs", "created_at", "provider", "model_served",
           "tokens_estimated")


def model_for(step: str) -> str:
    return CLAUDE_FIRST_PASS if step in FIRST_PASS_STEPS else CLAUDE_UNDERSTANDING


def usd(step: str, t_in: int, t_out: int) -> float:
    rate_in, rate_out = CLAUDE_PUBLISHED_USD_PER_MTOK[model_for(step)]
    return t_in / 1e6 * rate_in + t_out / 1e6 * rate_out


def runs(path: pathlib.Path) -> list[dict]:
    """The `ai_runs` rows, refusing a dump whose column list is not the one
    this reader was written against (a silent shift would price the wrong
    column)."""
    rows, header = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if header is None:
            if line.startswith("COPY spine.ai_runs "):
                header = line
                if header != f"COPY spine.ai_runs ({', '.join(COLUMNS)}) FROM stdin;":
                    raise SystemExit(f"unexpected ai_runs columns: {header}")
            continue
        if line == "\\.":
            return rows
        rows.append(dict(zip(COLUMNS, line.split("\t"))))
    raise SystemExit("no ai_runs COPY block found")


def main(argv: list[str]) -> int:
    path = pathlib.Path(argv[1]) if len(argv) > 1 else DEFAULT
    rows = runs(path)
    priced = [r for r in rows if r["tokens_in"] != "\\N"]
    cards: dict[str, float] = {}
    for r in rows:
        cards.setdefault(r["card_id"], 0.0)
    print(f"source: {path.name} — {len(rows)} ai_runs rows, {len(cards)} "
          f"reports, {len(priced)} with tokens "
          f"({sum(r['tokens_estimated'] == 't' for r in priced)} estimated)")
    print("PROXY: kimi-k3 token counts priced at Claude's published rates "
          "(router.CLAUDE_PUBLISHED_USD_PER_MTOK); not a Claude measurement")
    print(f"{'step':<5}{'model':<18}{'rows':>5}{'mean_in':>9}{'mean_out':>9}"
          f"{'max_in':>8}{'usd_mean':>11}{'usd_max':>11}")
    max_in = {}
    for step in (s for rnd in ROUNDS for s in rnd):
        mine = [r for r in priced if r["step"] == step]
        if not mine:
            print(f"{step:<5}{'(never dispatched)':<18}")
            continue
        t_in = [int(r["tokens_in"]) for r in mine]
        t_out = [int(r["tokens_out"]) for r in mine]
        costs = [usd(step, a, b) for a, b in zip(t_in, t_out)]
        for r, c in zip(mine, costs):
            cards[r["card_id"]] += c
        max_in[step] = max(t_in)
        print(f"{step:<5}{model_for(step):<18}{len(mine):>5}"
              f"{statistics.mean(t_in):>9.0f}{statistics.mean(t_out):>9.0f}"
              f"{max(t_in):>8}{statistics.mean(costs):>11.6f}{max(costs):>11.6f}")
    per = sorted(cards.values())
    mean = statistics.mean(per)
    print(f"per report: mean ${mean:.4f}, median ${statistics.median(per):.4f}, "
          f"max ${per[-1]:.4f}, min ${per[0]:.4f}")
    # An estimated row can be a 1-in/0-out floor on a terminated call, so the
    # mean above understates; this one keeps only reports sealed whole.
    estimated = {r["card_id"] for r in priced if r["tokens_estimated"] == "t"}
    clean = [v for c, v in cards.items() if c not in estimated]
    print(f"per report, no estimated row: mean ${statistics.mean(clean):.4f} "
          f"over {len(clean)} reports, max ${max(clean):.4f}")
    dispatched = [s for rnd in ROUNDS for s in rnd if s not in STEPS_WITHOUT_AN_INPUT]
    ceiling = sum(usd(s, max_in.get(s, 0), MAX_TOKENS_PER_STEP) for s in dispatched)
    per_minute = CARDS_PER_BEAT * 60 / BEAT_SECONDS
    print(f"ceiling per report: ${ceiling:.4f} (output at MAX_TOKENS_PER_STEP="
          f"{MAX_TOKENS_PER_STEP} on each of {len(dispatched)} dispatched steps, "
          "input at the largest recorded per step)")
    print(f"passes per minute per worker at most: {per_minute:.0f} "
          f"(CARDS_PER_BEAT={CARDS_PER_BEAT} each BEAT_SECONDS={BEAT_SECONDS})")
    print(f"ceiling per minute: ${per_minute * ceiling:.2f}; at the mean "
          f"${per_minute * mean:.2f}")
    print(f"reports per $200 month: {200 / mean:.0f} at the mean, "
          f"{200 / statistics.mean(clean):.0f} at the no-estimate mean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
