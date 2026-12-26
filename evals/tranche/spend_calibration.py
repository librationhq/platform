"""Read attributed model usage from authorized fictional tranches.

Capture is part of the existing runner after a returned pass. The CLI
reads its saved JSON. Amounts use the stored route price and the
registered uncached-input/output rates applied to recorded token counts. They are not a provider invoice. A month should be remeasured with an authorized,
current-route study. These observations alone do not seat rate limits.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal
import json
from pathlib import Path


def _usd(value: Decimal) -> str:
    return format(value.normalize(), "f")


def _cost(tokens_in: int, tokens_out: int, rate_in: Decimal, rate_out: Decimal) -> Decimal:
    return (tokens_in * rate_in + tokens_out * rate_out) / 1_000_000


def capture_report(conn, *, tenant_id, card_id, started_at, completed: bool) -> dict:
    """The priced receipt, and on every path how many calls the provider itself measured.

    The money meter also counts calls that were cut off (0117), so it cannot say whether
    anything was answered. `measured_calls` can: `canary62` reads it, also for a pass that
    broke off. None means that the count could not be read.
    """
    return {**_price_report(conn, tenant_id=tenant_id, card_id=card_id,
                            started_at=started_at, completed=completed),
            "measured_calls": _measured_calls(conn, tenant_id, card_id)}


def _measured_calls(conn, tenant_id, card_id) -> int | None:
    import psycopg

    try:
        return conn.execute(
            "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
            "AND tokens_in IS NOT NULL AND NOT tokens_estimated", (tenant_id, card_id)).fetchone()[0]
    except psycopg.Error:
        return None


def _price_report(conn, *, tenant_id, card_id, started_at, completed: bool) -> dict:
    """Price measured calls sealed by this pass on its fresh fictional card."""
    if not completed:
        return {"status": "pending", "reason": "no_completed_pass"}

    import psycopg
    from packages.spine.understand.contracts import STEPS
    from packages.spine.understand.pipeline import NO_INPUT_KIND

    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT a.step, a.provider, a.model_id, a.model_served, "
                "a.tokens_in, a.tokens_out, a.tokens_estimated, a.created_at, "
                "p.usd_per_mtok_in, p.usd_per_mtok_out, p.ratified_at, p.source, "
                "a.output->>'cause' = 'not_dispatched' "
                "AND a.output->>'failure_kind' = %s AS structural_skip, "
                "e.created_at, CASE WHEN NOT (e.payload ? 'build_failed') "
                "THEN e.payload->'gated_at_u1' END "
                "FROM spine.ai_runs a JOIN spine.tenants t USING (tenant_id) "
                "JOIN spine.event_staging e USING (tenant_id, card_id) "
                "LEFT JOIN LATERAL ("
                "  SELECT usd_per_mtok_in, usd_per_mtok_out, ratified_at, source "
                "  FROM spine.ai_model_prices WHERE authority = 'FOUNDER_RATIFIED' "
                "  AND provider = a.provider AND model_id = a.model_id "
                "  AND ratified_at <= (a.created_at AT TIME ZONE 'UTC')::date "
                "  ORDER BY ratified_at DESC, price_id DESC LIMIT 1"
                ") p ON true WHERE t.synthetic AND a.tenant_id = %s AND a.card_id = %s "
                "AND e.literal IN ('understand.pipeline_completed', 'understand.pipeline_degraded') "
                "AND (SELECT count(*) FROM spine.reports r "
                "WHERE r.tenant_id = a.tenant_id AND r.card_id = a.card_id) = 1 "
                "ORDER BY a.step",
                (NO_INPUT_KIND, tenant_id, card_id),
            )
            rows = list(cur.fetchall())
    except psycopg.Error:
        return {"status": "pending", "reason": "usage_read_unavailable"}

    # Each conclusion joins once to every step on this fresh card. Missing or
    # repeated conclusions, and any missing or repeated step, cannot qualify.
    if not rows:
        return {"status": "pending", "reason": "incomplete_or_ambiguous_attribution"}
    completed_at, gated_at_u1 = rows[0][-2:]
    expected_steps = ["u1"] if gated_at_u1 is True else sorted(STEPS)
    if type(gated_at_u1) is not bool or [row[0] for row in rows] != expected_steps:
        return {"status": "pending", "reason": "incomplete_or_ambiguous_attribution"}
    calls = []
    for (step, provider, requested, served, ins, outs, estimated, at,
         rate_in, rate_out, price_date, price_source, skipped, _, _) in rows:
        if not started_at <= at <= completed_at:
            return {"status": "pending", "reason": "outside_pass_interval"}
        if skipped and ins is None and outs is None and served is None and not estimated:
            continue
        if (skipped or estimated or ins is None or outs is None or min(ins, outs) < 0 or
                not provider or not requested or requested != served or not price_source or
                rate_in is None or rate_out is None or price_date is None or
                any(not rate.is_finite() or rate < 0 for rate in (rate_in, rate_out))):
            return {"status": "pending", "reason": "usage_or_price_unqualified"}
        calls.append({
            "step": step, "provider": provider, "requested_route": requested,
            "served_model": served, "sealed_at": at.astimezone(timezone.utc).isoformat(),
            "input_tokens": ins, "output_tokens": outs, "usage_estimated": False,
            "input_usd_per_mtok": _usd(rate_in), "output_usd_per_mtok": _usd(rate_out),
            "price_source": price_source, "price_ratified_at": price_date.isoformat(),
            "priced_usd": _usd(_cost(ins, outs, rate_in, rate_out)),
        })
    if not calls:
        return {"status": "pending", "reason": "no_observed_calls"}
    return {"status": "observed", "class": "mind",
            "completed_at": completed_at.astimezone(timezone.utc).isoformat(), "calls": calls}


def _utc(value: str) -> datetime:
    clock = datetime.fromisoformat(value)
    if clock.utcoffset() is None:
        raise ValueError("usage timestamps need a timezone")
    return clock.astimezone(timezone.utc)


def _priced_call(call: dict) -> Decimal:
    ins, outs = call["input_tokens"], call["output_tokens"]
    if (type(ins) is not int or type(outs) is not int or min(ins, outs) < 0 or
            call.get("usage_estimated") is not False or
            not all(call.get(key) for key in (
                "provider", "requested_route", "served_model", "price_source", "price_ratified_at"))):
        raise ValueError("unqualified call")
    rate_in, rate_out = Decimal(call["input_usd_per_mtok"]), Decimal(call["output_usd_per_mtok"])
    if any(not rate.is_finite() or rate < 0 for rate in (rate_in, rate_out)):
        raise ValueError("invalid token rates")
    expected = _cost(ins, outs, rate_in, rate_out)
    if Decimal(call["priced_usd"]) != expected:
        raise ValueError("priced spend does not match the attributed tokens")
    return expected


def monthly_measurement(artifact: dict, *, month: str) -> dict:
    """Summarize one UTC month of completed reports and sealed provider calls.

    Unattributed counts input rows whose costs cannot be placed, including
    legacy cumulative-only rows that have no per-report completion time.
    """
    date.fromisoformat(month + "-01")
    report_costs = []
    minute_costs = defaultdict(Decimal)
    seen = set()
    unattributed = 0
    for result in artifact["results"]:
        case_id = result["id"]
        if not isinstance(case_id, str) or not case_id:
            raise ValueError("missing case attribution")
        if case_id in seen:
            raise ValueError("duplicate case attribution")
        seen.add(case_id)
        evidence = result.get("report_spend_evidence", {})
        if evidence.get("status") != "observed" or evidence.get("class") != "mind":
            unattributed += 1
            continue
        completed = _utc(evidence["completed_at"])
        calls = evidence["calls"]
        if not calls or len({call["step"] for call in calls}) != len(calls):
            raise ValueError("missing or duplicate step attribution")
        costs = []
        report_minutes = defaultdict(Decimal)
        for call in calls:
            sealed = _utc(call["sealed_at"])
            priced = _priced_call(call)
            if date.fromisoformat(call["price_ratified_at"]) > sealed.date() or sealed > completed:
                raise ValueError("usage is outside its attributed time")
            costs.append(priced)
            if sealed.date().isoformat()[:7] == month:
                report_minutes[sealed.replace(second=0, microsecond=0)] += priced
        # Earlier calibration artifacts priced the requested route even if
        # another model answered. That receipt cannot establish the cost.
        if any(call["requested_route"] != call["served_model"] for call in calls):
            unattributed += 1
            continue
        for minute, amount in report_minutes.items():
            minute_costs[minute] += amount
        if completed.date().isoformat()[:7] == month:
            report_costs.append(sum(costs, Decimal(0)))
    return {
        "month_utc": month,
        "observed_reports": len(report_costs),
        "unattributed_reports": unattributed,
        "observed_seal_minutes": len(minute_costs),
        "observed_report_max_usd": _usd(max(report_costs)) if report_costs else None,
        "observed_seal_minute_max_usd": _usd(max(minute_costs.values())) if minute_costs else None,
        "paid_review": "unqualified",
        "rate_limits": "pending",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--month", required=True, help="UTC month, YYYY-MM")
    args = parser.parse_args()
    try:
        artifact = json.loads(args.artifact.read_text(encoding="utf-8"))
        result = monthly_measurement(artifact, month=args.month)
    except (OSError, TypeError, ValueError, KeyError, AttributeError, ArithmeticError):
        parser.error("Unreadable or malformed model-spend evidence")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
