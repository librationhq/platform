"""Current model-identity seams only: fake stream, completed-slot, fake SQL.

No sockets, environment reads, provider/model calls, DB, corpus or product edits.
These are characterization inputs, not qualification fixtures or new policy.
"""
from __future__ import annotations
import sys
sys.dont_write_bytecode = True
import ast
from contextlib import nullcontext
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
NAMES = (
    "packages/__init__.py", "packages/spine/__init__.py",
    "packages/spine/understand/__init__.py",
    *(f"packages/spine/understand/{n}.py" for n in (
        "contracts", "runs", "client", "provider", "router", "pipeline")),
    "packages/spine/worker.py", "ARCHITECTURE.md",
    "db/migrations/0108_the_seal_carries_the_model_that_answered.sql",
    "packages/spine/tests/test_living_loop.py",
)
sources = {n: (ROOT / n).read_bytes() for n in NAMES}
assert all(sources[n] == b"" for n in NAMES[:3])
from packages.spine.understand import contracts as C, runs as R, client as L, provider as P

def selected(names, env):
    tree = ast.parse(sources["packages/spine/understand/pipeline.py"])
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    future = ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0)
    module = ast.fix_missing_locations(ast.Module(body=[future, *nodes], type_ignores=[]))
    exec(compile(module, "packages/spine/understand/pipeline.py", "exec"), env)
    return env

env = selected(["_run_step", "_await_round", "_seal_pipeline"], {
    "time": time, "json": json, "CallResult": L.CallResult,
    "CallAborted": L.CallAborted, "ABORT_CAUSES": L.ABORT_CAUSES,
    "StreamTruncated": L.StreamTruncated, "ProviderStreamError": L.ProviderStreamError,
    "chars_in_events": P.chars_in_events,
    "BUDGETS": {"hard_timeout_seconds": 30.0},
    "_wait_alive": lambda *a, **kw: None,  # completed-slot seam, no timing claim
    "Abstained": C.Abstained, "parse_response": R.parse_response,
    "MODEL_DECLINABLE_CAUSES": C.MODEL_DECLINABLE_CAUSES,
})

# Execute the actual single mismatch-recording statement, not a reconstructed
# comparison. This is NOT execution of _run_pass or its route computation.
tree = ast.parse(sources["packages/spine/understand/pipeline.py"])
mismatch_if = [n for n in ast.walk(tree) if isinstance(n, ast.If)
    and ast.unparse(n.test) == 'served is not None and served != model_for(step)[0]']
assert len(mismatch_if) == 1
mismatch_code = compile(ast.fix_missing_locations(ast.Module(
    body=mismatch_if, type_ignores=[])), "pipeline.py:mismatch-statement", "exec")

class Cursor:
    def __init__(self, conn): self.conn = conn
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql, params):
        assert sql.startswith(("INSERT INTO spine.ai_runs ", "INSERT INTO spine.event_staging "))
        self.conn.calls.append((sql, params))
    def fetchone(self): return ("00000000-0000-4000-8000-000000000152",)

class Connection:
    def __init__(self): self.calls = []
    def cursor(self): return Cursor(self)
    def transaction(self): return nullcontext()

def columns(call):
    sql, values = call
    names = [n.strip() for n in sql.split("(", 1)[1].split(")", 1)[0].split(",")]
    return dict(zip(names, values, strict=True))

REQUESTED = "fictional-release-A"
CLAIM = {"urgency": "routine", "safety_adjacent": False,
    "person_implicating": False, "rationale": "Fictional rehearsal only.", "confidence": 0.9}

def events(protocol, identities):
    text = json.dumps(CLAIM)
    if protocol == "openai_compat":
        frames = [{"choices": [{"delta": {"content": text if i == 0 else ""}}],
                   **({"model": identity} if identity is not None else {})}
                  for i, identity in enumerate(identities)]
    else:
        frames = [{"type": "message_start", "message": {
            **({"model": identity} if identity is not None else {})}}
            for identity in identities]
        frames.append({"type": "content_block_delta",
                       "delta": {"type": "text_delta", "text": text}})
    return [json.dumps(f) for f in frames]

def case(name, protocol, identities, expected_served, expected_mismatch):
    requests = []
    def fake_stream(**kw):
        # No transport executes. Do not capture authentication headers.
        requests.append(kw["body"])
        return {"events": events(protocol, identities)}
    factory = P.make_openai_compat_call if protocol == "openai_compat" else P.make_anthropic_call
    cap = {"max_completion_tokens": 128} if protocol == "openai_compat" else {"max_tokens": 128}
    with patch.object(P, "stream_call", fake_stream):
        call = factory(model=REQUESTED, api_key="fictional-probe-key-not-a-secret",
            first_progress_seconds=6.0, hard_timeout_seconds=30.0,
            host="127.0.0.1", port=1, tls=False, **cap)
        slot = SimpleNamespace(started=time.monotonic(), dispatched=threading.Event(),
            done=threading.Event(), progress_at=None, last_progress_at=None,
            exc=None, model_served=None, out_chars=0)
        env["_run_step"](call, "u4", R.Prompt("Fictional instruction.", "Fictional report."), slot)
    assert slot.done.is_set() and slot.exc is None
    assert slot.model_served == expected_served
    health = []
    results, abandoned = env["_await_round"]({"u4": slot},
        SimpleNamespace(record=lambda *a: health.append(a)), slot.started, {})
    assert not abandoned and health[0][0] is True
    parsed, latency = results["u4"]
    assert isinstance(parsed, C.U4Urgency)
    conn = Connection()
    R.record_step(conn, tenant_id="00000000-0000-4000-8000-000000000001",
        card_id="00000000-0000-4000-8000-000000000002", step="u4",
        model_id=REQUESTED, model_version="fictional-config-version",
        prompt=R.Prompt("Fictional instruction.", "Fictional report."),
        input_refs=["report:00000000-0000-4000-8000-000000000003"],
        response=parsed, provider="fictional-provider", model_served=slot.model_served)
    row, event = columns(conn.calls[0]), columns(conn.calls[1])
    assert event["literal"] == "understand.step_completed"
    step_payload = json.loads(event["payload"])
    assert row["model_served"] == slot.model_served
    assert step_payload["model_served"] == slot.model_served
    assert row["model_id"] == REQUESTED and step_payload["model_requested"] == REQUESTED
    scope = {"served": slot.model_served, "model_for": lambda step: (REQUESTED, "fictional-config-version"),
             "step": "u4", "served_mismatch": []}
    exec(mismatch_code, scope)
    mismatches = scope["served_mismatch"]
    assert bool(mismatches) is expected_mismatch
    # Explicitly chosen call parameters: this tests seal serialization, not
    # whether a complete worker/pipeline would derive this route and literal.
    event_conn = Connection()
    env["_seal_pipeline"](event_conn, "fictional-tenant", "fictional-card",
        "understand.pipeline_completed", [], [], False, "continue",
        served_mismatch=mismatches)
    pipeline_payload = json.loads(columns(event_conn.calls[0])["payload"])
    assert len(requests) == 1 and "model_version" not in requests[0]
    return {"name": name, "protocol": protocol, "identity_fields_in_frames": identities,
        "model_requested": REQUESTED, "model_served": slot.model_served,
        "parsed_type": type(parsed).__name__, "health_recorded_as_answered": health[0][0],
        "recorded_step_literal_argument": event["literal"],
        "recorded_served_identity_argument": row["model_served"],
        "recorded_step_event_identity_argument": step_payload["model_served"],
        "recorded_config_version_argument": row["model_version"],
        "request_body_keys": sorted(requests[0]), "mismatch_comparison_flag": bool(mismatches),
        "explicitly_completed_event_payload": pipeline_payload}

rows = [
    case("matching_release_echo", "openai_compat", [REQUESTED], REQUESTED, False),
    case("different_release_echo", "openai_compat", ["fictional-release-B"], "fictional-release-B", True),
    case("missing_identity", "openai_compat", [None], None, False),
    case("empty_identity", "openai_compat", [""], None, False),
    case("whitespace_identity", "openai_compat", ["   "], "   ", True),
    case("non_string_identity", "openai_compat", [42], None, False),
    case("empty_then_identified", "openai_compat", ["", REQUESTED], REQUESTED, False),
    case("conflicting_identity_then_requested", "openai_compat", ["fictional-release-B", REQUESTED], REQUESTED, False),
    case("anthropic_matching_echo", "anthropic", [REQUESTED], REQUESTED, False),
    case("anthropic_missing_echo", "anthropic", [None], None, False),
    case("anthropic_two_start_identities", "anthropic", ["fictional-release-B", REQUESTED], REQUESTED, False),
]
assert all((ROOT/n).read_bytes() == b for n, b in sources.items())
result = {"measured_at_utc": datetime.now(timezone.utc).isoformat(),
    "population": "Eleven fictional response-metadata shapes through real provider factories with stream_call replaced. Not provider calls or qualification cases.",
    "sources": {n: hashlib.sha256(b).hexdigest() for n,b in sources.items()},
    "sources_unchanged": True, "rows": rows,
    "instrument_corrections": [
        "First attempt referenced nonexistent C.U4 in a harness assertion; AttributeError stopped before SQL capture or result-file creation. Corrected to actual C.U4Urgency.",
        "Second attempt supplied empty input_refs; the existing ancestry guard refused before SQL capture or result-file creation. Added a fictional report source reference. Both were harness errors, not product defects.",
    ],
    "limits": [
        "No socket/HTTP, environment/secret, live model, database, corpus or product mutation.",
        "Actual selected _run_step/_await_round definitions; completed-slot wait and health collector are fakes; no latency/circuit qualification.",
        "Actual record_step and pipeline event serialization with fake SQL; no persistence, RLS, transactions or worker end-to-end qualification.",
        "The completed pipeline literal/continue route is supplied explicitly to the event serializer, not derived by running the full pipeline.",
        "Conflicting metadata frames are parser inputs, not claims that a real provider or transport accepts/emits such streams.",
        "Matching an echo is not proof of underlying weights/version; no provider guarantee examined or claimed.",
    ]}
(HERE/"characterization.json").write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps({"cases": len(rows), "sources": len(sources), "sources_unchanged": True,
    "mismatch_flagged": [r["name"] for r in rows if r["mismatch_comparison_flag"]],
    "all_cases_accepted_at_typed_step_boundary": all(r["parsed_type"] == "U4Urgency" for r in rows)}, indent=2))
