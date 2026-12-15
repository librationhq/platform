#!/usr/bin/env python3
"""Capture one screened GET-only GitHub cohort sweep through an authorized App wrapper."""

import argparse
from datetime import timezone
from email.parser import HeaderParser
from email.utils import parsedate_to_datetime
import json
import math
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import time

REPO = "librationhq/platform"
RUN = ('{id,workflow_id,path,repository:{full_name:.repository.full_name},run_attempt,status,conclusion,'
       'event,head_branch,head_sha,referenced_workflows:[.referenced_workflows[]? | {path,sha}]}')
JOB = ('{id,run_id,run_attempt,name,status,conclusion,created_at,started_at,completed_at,runner_id,runner_name,'
       'runner_group_id,runner_group_name,labels,steps:[.steps[]? | {number,name,status,conclusion}]}')
PAGE = "?per_page=100&page=1"


MAX_RESPONSE_BYTES = 4 * 1024 * 1024
COMMAND_TIMEOUT = 45
STATUS_LINE_RE = re.compile(r"HTTP/[!#$%&'*+\-.^_`|~0-9A-Za-z]+[ \t]+200(?:[ \t]+[\t\x20-\x7e]*)?")
HEADER_LINE_RE = re.compile(r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+:[\t\x20-\x7e]*")
REL_PARAM_RE = re.compile(r'(?i)(?:^|[;\s,])rel\s*=\s*(?:"([^"]*)"|([^\s;,]+))')


def _has_next_link(headers):
    for quoted, bare in REL_PARAM_RE.findall(",".join(headers)):
        if "next" in (quoted or bare).lower().split():
            return True
    return False


def _reject_json_constant(token):
    raise ValueError(f"non-finite JSON number: {token}")


def _parse_finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"non-finite JSON number: {token}")
    return value


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def _run_bounded(command, *, max_bytes, timeout):
    deadline = time.monotonic() + timeout
    proc = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    chunks = []
    total = 0
    limit = max_bytes + 1
    try:
        assert proc.stdout is not None
        fd = proc.stdout.fileno()
        os.set_blocking(fd, False)
        with selectors.DefaultSelector() as sel:
            sel.register(fd, selectors.EVENT_READ)
            while total < limit:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(command, timeout)
                if not sel.select(remaining):
                    raise subprocess.TimeoutExpired(command, timeout)
                try:
                    data = os.read(fd, min(65536, limit - total))
                except BlockingIOError:
                    continue
                if not data:
                    break
                chunks.append(data)
                total += len(data)
        if total > max_bytes:
            raise ValueError("response exceeds bound")
        remaining = max(0.0, deadline - time.monotonic())
        returncode = proc.wait(timeout=remaining)
    except BaseException:
        if proc.poll() is None:
            try:
                proc.kill()
            except ProcessLookupError:
                pass
        proc.wait()
        raise
    finally:
        if proc.stdout is not None:
            proc.stdout.close()
    if returncode != 0:
        raise subprocess.CalledProcessError(returncode, command)
    return b"".join(chunks)


def get(app, path, query):
    command = [str(app), "api", "--method", "GET", "--include", "--header", "Cache-Control: no-cache",
               path, "--jq", query]
    return response(command)


def response(command):
    """Require one fresh HTTP 200 and a complete JSON response from the scoped command."""
    raw = _run_bounded(command, max_bytes=MAX_RESPONSE_BYTES, timeout=COMMAND_TIMEOUT)
    parts = re.split(rb"\r?\n\r?\n", raw, maxsplit=1)
    if len(parts) != 2:
        raise ValueError("malformed HTTP response")
    head, body = parts
    lines = re.split(r"\r?\n", head.decode("ascii"))
    if len(lines) < 2:
        raise ValueError("malformed HTTP response")
    status, header_lines = lines[0], lines[1:]
    if not STATUS_LINE_RE.fullmatch(status):
        raise ValueError("expected fresh 200")
    for line in header_lines:
        if not HEADER_LINE_RE.fullmatch(line):
            raise ValueError("malformed HTTP header")
    fields = HeaderParser().parsestr("\n".join(header_lines))
    if fields.defects or fields.get_payload() or len(fields) != len(header_lines):
        raise ValueError("malformed HTTP headers")
    if _has_next_link(fields.get_all("link", [])):
        raise ValueError("cohort exceeds one returned page")
    dates = fields.get_all("date", [])
    if len(dates) != 1 or (observed := parsedate_to_datetime(dates[0])).tzinfo is None:
        raise ValueError("expected one timezone-aware response Date")
    parsed = json.loads(
        body,
        object_pairs_hook=_unique_fields,
        parse_constant=_reject_json_constant,
        parse_float=_parse_finite_float,
    )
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
