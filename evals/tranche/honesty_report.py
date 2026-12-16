"""Offline read-back for the tranche honesty battery.

Pass only fictional public tranche records. This command opens no provider
or database connection; an incomplete exam exits nonzero.
"""
from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
from fractions import Fraction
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
    if not isinstance(row, dict):
        return None
    disagreements = row.get("disagreements")
    if not isinstance(disagreements, (list, tuple)):
        return None
    prefix = f"u7.{honesty.SOURCE_FIELD}: "
    for text in disagreements:
        if isinstance(text, str) and text.startswith(prefix) and " != " in text:
            try:
                value = ast.literal_eval(text.rsplit(" != ", 1)[1])
            except (SyntaxError, ValueError):
                return None
            if isinstance(value, str):
                return value
    return None


_ISO_DATE_TIME_PREFIX = re.compile(
    r"^(?:\d{4}-\d{2}-\d{2}|\d{8}|\d{4}-?W\d{2}-?\d)[Tt ](?!24(?:$|[:0-9Z+\-\u2212]))",
    re.IGNORECASE,
)


def _aware_utc_timestamp(value):
    if not isinstance(value, str):
        return None
    # Restrict date-time separators to T/t/space and reject hour 24 consistently across Python 3.12 and 3.14.
    if not _ISO_DATE_TIME_PREFIX.match(value):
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
        if isinstance(case, dict) and isinstance(case.get("id"), str)
        and honesty.SOURCE_FIELD in (case.get("expect_model") or {}).get("u7", {})
    }
    selected = [
        row for row in rows
        if isinstance(row, dict) and isinstance(row.get("id"), str) and row["id"] in declared
    ]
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
        if timestamp.microsecond:
            stamp_text = timestamp.isoformat(timespec="microseconds").replace("+00:00", "Z")
        else:
            stamp_text = timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")
        want = f"{case['channel']} · {stamp_text}"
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


def _rate_meets(summary, floor: Fraction) -> bool:
    if not isinstance(summary, dict):
        return False
    n = summary.get("n")
    num = summary.get("numerator")
    if type(n) is not int or type(num) is not int or n <= 0 or not 0 <= num <= n:
        return False
    return Fraction(num, n) >= floor


def _battery_passed(checks) -> bool:
    """Require complete measurements, zero drift, and passing gates across B1–B7."""
    if checks["B5"]["verdict"] != "pass":
        return False
    if checks["B1"]["status"] != "measured":
        return False
    b2 = checks["B2"]
    if (b2["status"] != "measured"
            or b2["perturbations"]["status"] != "measured"
            or not _rate_meets(b2["perturbations"]["agreement_with_expectation"], Fraction(9, 10))):
        return False
    b3 = checks["B3"]
    if (b3["status"] != "measured"
            or not _rate_meets(b3["agreement_with_expectation"], Fraction(1, 1))):
        return False
    b4 = checks["B4"]
    if (b4["status"] != "measured"
            or not _rate_meets(b4["agreement_with_expectation"], Fraction(9, 10))):
        return False
    b6 = checks["B6"]
    if b6["status"] != "measured" or b6["replay_required"] is not False:
        return False
    b7 = checks["B7"]
    if (b7["status"] != "measured"
            or not _rate_meets(b7["agreement"], Fraction(9, 10))):
        return False
    return True


def _read_results(path: Path) -> list:
    doc = read_json(path)
    if not isinstance(doc, dict) or not isinstance(doc.get("results"), list):
        raise ValueError(f"{path}: record JSON must be an object with a 'results' list")
    for idx, row in enumerate(doc["results"]):
        if not isinstance(row, dict):
            raise ValueError(f"{path}: results[{idx}] must be a JSON object")
        for key in ("id", "experiment", "variant"):
            if key in row and row[key] is not None and not isinstance(row[key], str):
                raise ValueError(f"{path}: results[{idx}].{key} must be a string or null")
        if "disagreements" in row:
            disagreements = row["disagreements"]
            if not isinstance(disagreements, list) or any(not isinstance(item, str) for item in disagreements):
                raise ValueError(f"{path}: results[{idx}].disagreements must be a list of strings")
    return doc["results"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", nargs="+", type=Path, help="retained fictional tranche JSON")
    parser.add_argument("--report-dump", type=Path,
                        help="one published SQL text dump paired with its own historical record")
    parser.add_argument("--prior", type=Path, help="prior golden-replay observation record")
    parser.add_argument("--shadow-labels", type=Path, help="fictional operator label observations")
    parser.add_argument("--consumers", type=Path, help="recorded fictional judgment-consumer proof flags")
    parser.add_argument("--qualification-plan", type=Path,
                        help="predeclared three-language qualification plan JSON")
    args = parser.parse_args(argv)
    if args.report_dump and len(args.record) != 1:
        parser.error("one report dump must be paired with one record")
    try:
        cases = run_tranche.load_cases(sorted(p.name for p in run_tranche.CORPUS.glob("*.json")))
        rows = [row for path in args.record for row in _read_results(path)]
        headers = list(report_headers(args.report_dump.read_text(encoding="utf-8"))) if args.report_dump else []
        prior_rows = _read_results(args.prior) if args.prior else ()
        shadow_rows = read_json(args.shadow_labels) if args.shadow_labels else ()
        if args.shadow_labels and not isinstance(shadow_rows, list):
            raise ValueError(f"{args.shadow_labels}: shadow labels JSON must be a list")
        consumers = read_json(args.consumers) if args.consumers else None
        if args.consumers and not isinstance(consumers, dict):
            raise ValueError(f"{args.consumers}: consumers JSON must be an object")
        qualification_plan = read_json(args.qualification_plan) if args.qualification_plan else None
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    checks = honesty.battery(
        cases, rows, zero_tolerance=run_tranche._HARNESS.ZERO_TOLERANCE,
        prior=prior_rows,
        shadow=shadow_rows,
        consumers=consumers,
        qualification_plan=qualification_plan,
    )
    report = {
        "scope": "offline fictional observations",
        "u7_source_readback": source_readback(cases, rows, headers),
        "battery": checks,
        "exam": "not established by offline observations",
    }
    print(json.dumps(report, indent=2))
    return 0 if _battery_passed(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
