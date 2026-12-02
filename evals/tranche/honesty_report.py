"""Offline read-back for the tranche honesty battery.

Pass only fictional public tranche records. This command opens no provider
or database connection; an incomplete exam exits nonzero.
"""
from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from evals.tranche import honesty, run_tranche  # noqa: E402


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def report_headers(sql):
    """Read the published PostgreSQL COPY text as data, never as SQL."""
    columns = None
    fields = ("source_channel", "content_text", "received_at")
    substitutions = {"t": "\t", "n": "\n", "r": "\r", "\\": "\\"}
    for line in sql.splitlines():
        if columns is None:
            header = re.fullmatch(r"COPY spine\.reports \(([^)]+)\) FROM stdin;", line)
            if header:
                parsed = [col.strip() for col in header[1].split(",")]
                if not set(fields) <= set(parsed):
                    raise ValueError("COPY spine.reports header is missing required columns")
                columns = parsed
            continue
        if line == "\\.":
            return
        values = line.split("\t")
        if len(values) != len(columns):
            raise ValueError("COPY spine.reports row does not match header column count")
        row = dict(zip(columns, values, strict=True))
        if any(row[field] == "\\N" for field in fields):
            continue
        yield {
            field: re.sub(r"\\([tnr\\])", lambda m: substitutions[m[1]], row[field])
            for field in fields
        }


def old_source_note(row):
    prefix = f"u7.{honesty.SOURCE_FIELD}: "
    for text in row.get("disagreements", ()):
        if text.startswith(prefix) and " != " in text:
            try:
                value = ast.literal_eval(text.rsplit(" != ", 1)[1])
            except (SyntaxError, ValueError):
                return None
            if isinstance(value, str):
                return value
    return None


def _aware_utc_timestamp(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def source_readback(cases, rows, retained_headers=()):
    """Count recoverable fields separately from independently verifiable joins."""
    declared = {
        case["id"]: case for case in cases
        if honesty.SOURCE_FIELD in case.get("expect_model", {}).get("u7", {})
    }
    selected = [row for row in rows if row.get("id") in declared]
    comparable, found = [], 0
    for row in selected:
        previous = row.get("u7_source_observation")
        if previous in ("correct", "wrong"):
            found += 1
            comparable.append(previous == "correct")
            continue
        value = old_source_note(row)
        if honesty.source_header(value, run_tranche._HARNESS.CHANNELS) is None:
            continue
        found += 1
        case = declared[row["id"]]
        matching = [r for r in retained_headers
                    if r["source_channel"] == case["channel"] and r["content_text"] == case["report"]]
        if len(matching) != 1:
            continue
        timestamp = _aware_utc_timestamp(matching[0].get("received_at"))
        if timestamp is None:
            continue
        want = f"{case['channel']} · {timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}"
        comparable.append(
            honesty.source_disagreement(want, value, run_tranche._HARNESS.CHANNELS) is None
        )
    return {
        "record_rows": len(rows), "declared_cases": len(declared),
        "selected_record_rows": len(selected), "recoverable_field_rows": found,
        "unverifiable_selected_rows": len(selected) - len(comparable),
        "wrong": honesty.rate(len(comparable) - sum(comparable), len(comparable), event="wrong",
                              denominator="U7 observations independently checked against a report header"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", nargs="+", type=Path, help="retained fictional tranche JSON")
    parser.add_argument("--report-dump", type=Path,
                        help="one published SQL text dump paired with its own historical record")
    parser.add_argument("--prior", type=Path, help="prior golden-replay observation record")
    parser.add_argument("--shadow-labels", type=Path, help="fictional operator label observations")
    parser.add_argument("--consumers", type=Path, help="recorded fictional judgment-consumer proof flags")
    args = parser.parse_args(argv)
    if args.report_dump and len(args.record) != 1:
        parser.error("one report dump must be paired with one record")
    cases = run_tranche.load_cases(sorted(p.name for p in run_tranche.CORPUS.glob("*.json")))
    rows = [row for path in args.record for row in read_json(path)["results"]]
    headers = list(report_headers(args.report_dump.read_text(encoding="utf-8"))) if args.report_dump else []
    checks = honesty.battery(
        cases, rows, zero_tolerance=run_tranche._HARNESS.ZERO_TOLERANCE,
        prior=read_json(args.prior)["results"] if args.prior else (),
        shadow=read_json(args.shadow_labels) if args.shadow_labels else (),
        consumers=read_json(args.consumers) if args.consumers else None,
    )
    report = {
        "scope": "offline fictional observations",
        "u7_source_readback": source_readback(cases, rows, headers),
        "battery": checks,
        "exam": "not established by offline observations",
    }
    print(json.dumps(report, indent=2))
    complete = (
        checks["B2"]["perturbations"]["status"] == "measured"
        and all(checks[key]["status"] == "measured" for key in ("B1", "B3", "B4", "B6", "B7"))
    )
    return int(checks["B5"]["verdict"] != "pass" or not complete)


if __name__ == "__main__":
    sys.exit(main())
