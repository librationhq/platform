#!/usr/bin/env python3
"""Capture one screened GET-only GitHub cohort sweep through an authorized App wrapper."""

import argparse
from datetime import timezone
from email.parser import Parser
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = "librationhq/platform"
RUN = ('{id,workflow_id,path,repository:{full_name:.repository.full_name},run_attempt,status,conclusion,'
       'event,head_branch,head_sha,referenced_workflows:[.referenced_workflows[]? | {path,sha}]}')
JOB = ('{id,run_id,run_attempt,name,status,conclusion,created_at,started_at,completed_at,runner_id,runner_name,'
       'runner_group_id,runner_group_name,labels,steps:[.steps[]? | {number,name,status,conclusion}]}')
PAGE = "?per_page=100&page=1"


MAX_RESPONSE_BYTES = 4 * 1024 * 1024
REL_PARAM_RE = re.compile(r'(?i)(?:^|[;\s,])rel\s*=\s*(?:"([^"]*)"|([^\s;,]+))')


def _has_next_link(headers):
    for quoted, bare in REL_PARAM_RE.findall(",".join(headers)):
        if "next" in (quoted or bare).lower().split():
            return True
    return False


def _reject_json_constant(token):
    raise ValueError(f"non-finite JSON number: {token}")


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def get(app, path, query):
    command = [str(app), "api", "--method", "GET", "--include", "--header", "Cache-Control: no-cache",
               path, "--jq", query]
    return response(command)


def response(command):
    """Require one fresh HTTP 200 and a complete JSON response from the scoped command."""
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=45, check=True)
    if len(result.stdout) > MAX_RESPONSE_BYTES:
        raise ValueError("response exceeds bound")
    parts = re.split(rb"\r?\n\r?\n", result.stdout, maxsplit=1)
    if len(parts) != 2:
        raise ValueError("malformed HTTP response")
    head, body = parts
    status, headers = head.decode("ascii").split("\n", maxsplit=1)
    if not re.fullmatch(r"HTTP/\S+\s+200(?:\s+[^\r\n]+)?\s*", status):
        raise ValueError("expected fresh 200")
    fields = Parser().parsestr(headers)
    if _has_next_link(fields.get_all("link", [])):
        raise ValueError("cohort exceeds one returned page")
    dates = fields.get_all("date", [])
    if len(dates) != 1 or (observed := parsedate_to_datetime(dates[0])).tzinfo is None:
        raise ValueError("expected one timezone-aware response Date")
    parsed = json.loads(body, object_pairs_hook=_unique_fields, parse_constant=_reject_json_constant)
    if not isinstance(parsed, dict):
        raise ValueError("expected JSON object response")
    return observed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), parsed


def rows(page, name):
    if not isinstance(page, dict):
        raise ValueError("incomplete page")
    values = page[name]
    if type(page["total_count"]) is not int or not isinstance(values, list) or page["total_count"] != len(values) or len(values) >= 100:
        raise ValueError("incomplete page")
    return values


def collect(app, workflow_id):
    prefix = f"repos/{REPO}/actions"
    path = f"{prefix}/workflows/{workflow_id}/runs{PAGE}"
    query = "{total_count,workflow_runs:([.workflow_runs[] | " + RUN + "] | sort_by(.id))}"
    start, list_at_start = get(app, path, query)
    cohort = rows(list_at_start, "workflow_runs")
    attempts = []
    dates = []
    for run in cohort:
        run_id, count = run["id"], run["run_attempt"]
        if type(run_id) is not int or run_id < 1 or type(count) is not int or not 1 <= count <= 999 - len(attempts):
            raise ValueError("invalid or excessive run attempts")
        for attempt in range(1, count + 1):
            route = f"{prefix}/runs/{run_id}/attempts/{attempt}"
            attempt_date, record = get(app, route, RUN)
            jobs_date, jobs = get(app, f"{route}/jobs{PAGE}", "{total_count,jobs:([.jobs[] | " + JOB + "] | sort_by(.id))}")
            rows(jobs, "jobs")
            dates.extend((attempt_date, jobs_date))
            attempts.append({"run": record, "jobs": jobs})
    end, list_at_end = get(app, path, query)
    if list_at_start != list_at_end or end < start or any(not start <= date <= end for date in dates):
        raise ValueError("inventory changed during sweep")
    return {"observed_from": start, "observed_to": end, "runs": list_at_end, "attempts": attempts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gh-app", type=Path, required=True)
    parser.add_argument("--workflow-id", type=int, required=True)
    args = parser.parse_args()
    try:
        if not args.gh_app.is_absolute() or args.workflow_id <= 0:
            raise ValueError("invalid app path or workflow ID")
        value = collect(args.gh_app, args.workflow_id)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, RecursionError):
        print("slot export: screened cohort could not be collected completely", file=sys.stderr)
        return 1
    print(json.dumps(value, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
