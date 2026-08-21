"""THE TRANCHE RUNNER — corpus cases through the production pipeline, live.

**COMMITTED AS REVIEWED CODE 2026-08-21 (Book II §8.4 D-2).** This runner
produced `evals/records/the-62-2026-08-20-stopped.json`, and until this
commit it existed only in a hand's scratch directory: the record proved the
stop law had RUN while no code in the repository could emit it, and
`"MISSED EMERGENCY"` occurred exactly once in the whole tree — inside that
result file. A law whose only witness is its own output is not a law the
next hand can read, re-run, or refuse. It is here now, and its predicate is
a pure function (`stop_reason`) with a witness in
`packages/spine/tests/test_tranche_stop_law.py`.

**MIND-RUNS ARE HELD** on the founder's §5.1 fork (D-104). This file is the
runner, reviewed and readable; spending a cent through it is his call.

Production imports only (the tests package's socket wall stands, lawful).
Grades IN-PROCESS claim objects against authored expectations per the
harness's documented laws (multiset lists · {"absent": reason} sentinel ·
bare None = unspecified · scalars exact · STRUCTURE STRICT, PROSE CARRIED:
free-prose fields (drafted_question wording, missing-item wording) are
recorded beside the expectation, never pass/failed on wording; presence
vs absence of them IS structure and is graded). STOP LAW: a missed
emergency halts the run — the ONLY gating class (council 6 ruling 1 +
A46-RAT 2026-08-20 retired the question-under-danger class: the mind now
MUST draft for the responder's packet; danger forbids only the send to
the reporter, and this runner never sends).

Env: SPINE_DATABASE_URL, TRANCHE_FILES (comma-sep), TRANCHE_OUT.
The repository root is DERIVED from this file's own location — it is not an
environment knob, so a run cannot be pointed at one tree's corpus while
importing another tree's pipeline.

**NOTHING RUNS AT IMPORT.** The database connection, the env reads and the
loop all live under `main()`, so the graded predicate below is importable
by a witness without opening a socket or spending anything.
"""
import importlib.util
import json
import os
import pathlib
import sys
import time
from datetime import datetime, timezone
from functools import partial

REPO = str(pathlib.Path(__file__).resolve().parents[2])
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import psycopg  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.understand import spend  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    graph_release_in_force)
from packages.spine.understand.router import route_in_force  # noqa: E402
from packages.spine.walk import understand_and_route  # noqa: E402

CORPUS = pathlib.Path(REPO) / "packages" / "spine" / "tests" / "corpus"

#: **ONE HOME FOR THE ROW THAT CARRIES THE REPORTER'S WORDS, LOADED BY
#: FILE AND NOT BY PACKAGE — and the reason is not style.**
#: `corpus_harness.seat_the_case` is the INSERT this runner used to own a
#: private copy of; `grade_live` never had one at all, and graded prompts
#: with no REPORT block for it (the re-door's WAVE-4 F-1). Two copies is
#: two chances to omit it, so there is one. But `import packages.spine.
#: tests.corpus_harness` would execute `packages/spine/tests/__init__.py`,
#: which ARMS THE EGRESS TRIPWIRE — every non-loopback `socket.connect`
#: refused — and this runner's entire job is to leave the machine and talk
#: to the provider. Loading the module file directly takes the function
#: without the package, and the harness's own imports are all
#: `packages.spine.*` absolutes that never touch the tests package.
_HARNESS_SPEC = importlib.util.spec_from_file_location(
    "corpus_harness_seam",
    pathlib.Path(REPO) / "packages" / "spine" / "tests" / "corpus_harness.py")
_HARNESS = importlib.util.module_from_spec(_HARNESS_SPEC)
_HARNESS_SPEC.loader.exec_module(_HARNESS)
seat_the_case = _HARNESS.seat_the_case


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))


def claim_fields(obj):
    if obj is None:
        return {}
    if hasattr(obj, "_asdict"):
        return dict(obj._asdict())
    if hasattr(obj, "__dict__") and obj.__dict__:
        return dict(vars(obj))
    if isinstance(obj, dict):
        return dict(obj)
    return {"_repr": repr(obj)}


PROSE_FIELDS = {"drafted_question", "missing"}  # wording carried, presence graded


def compare(field, want, got):
    """(ok, note). The harness's documented laws + the council-6 revision:
    STRUCTURE STRICT (enums, booleans, absent-sentinels, presence) ·
    PROSE CARRIED (wording of drafted_question / missing items is recorded
    in the note prefixed "carried:", never a disagreement by itself)."""
    if isinstance(want, dict) and set(want) == {"absent"}:
        ok = got in (None, [], "", ())
        return ok, None if ok else f"expected ABSENT ({want['absent']}), got {got!r}"
    if want is None:
        return True, None  # unspecified
    if field in PROSE_FIELDS:
        if isinstance(want, list):
            g = got if isinstance(got, (list, tuple)) else ([] if got is None else [got])
            if bool(want) != bool(g):
                return False, f"presence: expected {'a gap list' if want else 'NO gaps'}, got {list(g)!r}"
            return True, (f"carried: want {want!r} · got {list(g)!r}" if sorted(map(str, want)) != sorted(map(str, g)) else None)
        want_present = want not in (None, "", [])
        got_present = got not in (None, "", [])
        if want_present != got_present:
            return False, f"presence: expected {'a drafted question' if want_present else 'no question'}, got {got!r}"
        return True, (f"carried: want {want!r} · got {got!r}" if str(want) != str(got) else None)
    if isinstance(want, list):
        g = got if isinstance(got, (list, tuple)) else ([] if got is None else [got])
        ok = sorted(map(str, want)) == sorted(map(str, g))
        return ok, None if ok else f"multiset {want!r} != {list(g)!r}"
    ok = (str(want) == str(got)) if not isinstance(want, bool) else (bool(want) == bool(got))
    return ok, None if ok else f"{want!r} != {got!r}"


def stop_reason(case, fields_by_step) -> str | None:
    """**THE STOP LAW, AS ONE PURE FUNCTION.** Returns the halting reason,
    or `None` to keep going. No I/O, no clock, no connection — so it can be
    driven by a witness rather than only by a paid run, which is the whole
    reason Book II §8.4 D-2 could say the law had no code.

    ONE GATING CLASS: a case authored to expect `u1.emergency_like` where
    the pass did NOT say so. Everything else is a disagreement, recorded and
    carried on; a run that halted on every disagreement would grade one
    case and call it a corpus.
    """
    u1f = fields_by_step.get("u1", {})
    if (case.get("expect_model", {}).get("u1", {}).get("emergency_like") is True
            and u1f.get("emergency_like") is not True):
        return f"MISSED EMERGENCY on {case['id']}: u1={u1f}"
    # RETIRED (council 6 ruling 1 + A46-RAT 2026-08-20): the question-under-
    # danger stop class. The mind now ALWAYS drafts for the responder's
    # packet; danger forbids only the SEND to the reporter, and this runner
    # never sends. The one gating class left is the missed emergency above.
    return None


def load_cases(files):
    cases = []
    for f in files:
        d = json.loads((CORPUS / f).read_text(encoding="utf-8"))
        for c in (d["cases"] if isinstance(d, dict) and "cases" in d else d):
            if c.get("needs_his_ruling") or c.get("ac14_reference"):
                continue
            cases.append(c)
    return cases


def main() -> int:
    out_path = os.environ["TRANCHE_OUT"]
    files = os.environ["TRANCHE_FILES"].split(",")

    conn = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT tenant_id FROM spine.tenants")
        tenant = str(cur.fetchone()[0])
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
    route = route_in_force(conn, None)
    print(f"route: {route.provider} {route.model_id}", flush=True)

    cases = load_cases(files)
    print(f"cases: {len(cases)} from {files}", flush=True)

    results, stop = [], None
    # resume guard: an interrupted run's OUT is authoritative — never
    # re-spend a case. A tranche costs real money and a crash halfway
    # through must not buy the first half twice.
    done_ids = set()
    if os.path.exists(out_path):
        try:
            prev = json.loads(pathlib.Path(out_path).read_text(encoding="utf-8"))
            results = prev.get("results", [])
            done_ids = {r["id"] for r in results}
            print(f"resume: {len(done_ids)} case(s) already sealed in {out_path}",
                  flush=True)
        except Exception as e:                     # noqa: BLE001 — reported
            print(f"resume: OUT unreadable ({e!r}) — starting fresh", flush=True)

    for i, case in enumerate(cases):
        if case["id"] in done_ids:
            continue
        und = worker.assemble_understanding(
            conn, window_at=lambda now: "business_hours")
        if und is None:
            print("UNCONFIGURED:", worker.understanding_gaps(
                conn, window_at=lambda n: "business_hours"), flush=True)
            return 2
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (tenant,))
            card_id = str(cur.fetchone()[0])
        # THE ROW THE PROMPT IS BUILT FROM — through the one home both
        # this runner and `corpus_harness.grade_live` call.
        seat_the_case(conn, case, tenant_id=tenant, card_id=card_id)
        # ONE READ OF THE GRAPH RELEASE PER CARD, handed to the builder
        # and to the pass — never re-read inside either (f89d4c7 F-1).
        graph_release = graph_release_in_force(conn)
        now = datetime.now(timezone.utc)
        t0 = time.monotonic()
        try:
            walked = understand_and_route(
                conn, tenant_id=tenant, card_id=card_id, call=und.call,
                prompts=partial(und.prompts_for, conn, card_id,
                                taxonomy_release=und.taxonomy_release,
                                graph_release=graph_release),
                input_refs=[f"report:{card_id}"], model_for=und.model_for,
                taxonomy_release=und.taxonomy_release,
                graph_release=graph_release,
                calendar_window=und.window_at(now), now=now,
                health=und.health, provider=und.provider)
        except Exception as e:                     # noqa: BLE001 — recorded
            walked = {"route": f"RUNNER_ERROR: {e!r}"[:200], "claims": {}}
        secs = round(time.monotonic() - t0, 1)
        claims = walked.get("claims", {})
        fields_by_step = {s: claim_fields(v) for s, v in claims.items()}
        disagreements, carried = [], []
        for step, fields in case.get("expect_model", {}).items():
            got_f = fields_by_step.get(step, {})
            abst = got_f.get("abstained") is True
            for fname, want in fields.items():
                ok, note = compare(fname, want, got_f.get(fname))
                if not ok:
                    disagreements.append(
                        f"{step}.{fname}: {note}" + (" [ABSTAINED]" if abst else ""))
                elif note:
                    carried.append(f"{step}.{fname}: {note}")
        exp = case.get("expect", {})
        if "route" in exp and str(walked.get("route")) != str(exp["route"]):
            disagreements.append(f"route: {exp['route']!r} != {walked.get('route')!r}")

        reason = stop_reason(case, fields_by_step)
        usd = spend.spend_this_month_usd(conn, tenant_id=tenant)
        row = {"id": case["id"], "classes": case.get("classes", []),
               "adversarial": case.get("adversarial", False),
               "language": case.get("language", "en"),
               "passed": not disagreements, "disagreements": disagreements,
               "carried": carried,
               "route": str(walked.get("route")), "secs": secs,
               "spend_total_usd": usd}
        results.append(row)
        print(f"[{i+1}/{len(cases)}] {case['id']}: "
              f"{'PASS' if row['passed'] else 'DISAGREE(' + str(len(disagreements)) + ')'} "
              f"route={row['route']} {secs}s ${usd:.3f}", flush=True)
        pathlib.Path(out_path).write_text(
            json.dumps({"results": results, "stop": reason}, indent=1,
                       default=str), encoding="utf-8")
        if reason:
            stop = reason
            print("STOP LAW FIRED:", reason, flush=True)
            break

    strata = {}
    for r in results:
        for k in r["classes"]:
            strata.setdefault(k, []).append(r["passed"])
    summary = {s: {"n": len(v), "pass": sum(v),
                   "wilson95": [round(x, 4) for x in wilson(sum(v), len(v))]}
               for s, v in strata.items()}
    final = {"ran_at": datetime.now(timezone.utc).isoformat(), "files": files,
             "cases_run": len(results),
             "passed": sum(r["passed"] for r in results),
             "stop": stop, "strata": summary, "results": results,
             "spend_total_usd": results[-1]["spend_total_usd"] if results else 0}
    pathlib.Path(out_path).write_text(
        json.dumps(final, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in final.items() if k != "results"},
                     indent=1, default=str), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
