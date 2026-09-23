"""Offline current-code failure characterization; not a candidate implementation.

Fictional in-memory HTTP responses exercise the actual stream reader, protocol
callbacks and provider factories. The watchdog/socket and runner wait/health are
fakes. No network, secrets, database, corpus, worker/application bootstrap,
or full-platform execution is used.
"""
from __future__ import annotations

import ast
import datetime
import hashlib
import http.client
import json
from pathlib import Path
import socket
import sys
import time
from types import SimpleNamespace
from typing import Any

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SOURCES = (
    "packages/__init__.py", "packages/spine/__init__.py",
    "packages/spine/understand/__init__.py",
    "packages/spine/understand/contracts.py",
    "packages/spine/understand/runs.py",
    "packages/spine/understand/client.py",
    "packages/spine/understand/provider.py",
    "packages/spine/understand/pipeline.py",
)
before = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
          for name in SOURCES}
for name in SOURCES[:3]:
    assert (ROOT/name).read_bytes() == b"", "Unexpected initializer"

def deny_network(*args, **kwargs):
    raise AssertionError("The characterization must not open a socket")

socket.socket.connect = deny_network
socket.create_connection = deny_network

from packages.spine.understand import client as C
from packages.spine.understand import contracts as K
from packages.spine.understand import provider as P
from packages.spine.understand import runs as R


class MemoryWatchdog:
    def __init__(self, *args, **kwargs):
        self.cause = None
    def start(self):
        pass
    def progressed(self):
        pass
    def cancel(self):
        pass


class MemorySocket:
    def settimeout(self, value):
        pass


class MemoryResponse:
    status = 200
    def __init__(self, frames):
        self.lines = iter(("data: " + (frame if isinstance(frame, str)
                                     else json.dumps(frame)) + "\n").encode()
                          for frame in frames)
    def readline(self, maximum):
        return next(self.lines, b"")


class MemoryConnection:
    frames = []
    requests = []
    def __init__(self, *args, **kwargs):
        self.sock = MemorySocket()
    def connect(self):
        pass
    def request(self, method, path, body, headers):
        # Do not capture headers, including even the fictional key.
        parsed = json.loads(body)
        self.requests.append({"method": method, "model": parsed["model"]})
    def getresponse(self):
        return MemoryResponse(self.frames)
    def close(self):
        pass


C.http = SimpleNamespace(client=SimpleNamespace(
    HTTPConnection=MemoryConnection, HTTPSConnection=MemoryConnection,
    HTTPException=http.client.HTTPException, IncompleteRead=http.client.IncompleteRead))
C._Watchdog = MemoryWatchdog


class Health:
    def __init__(self):
        self.samples = []
    def record(self, ok, latency_ms=None):
        self.samples.append({"ok": ok, "latency_ms": latency_ms})


pipeline = ast.parse((ROOT/"packages/spine/understand/pipeline.py").read_text())
selected = [node for node in pipeline.body
            if isinstance(node, ast.FunctionDef) and node.name == "_await_round"]
assert len(selected) == 1
namespace = {
    "Any": Any, "ProviderHealth": Health, "BUDGETS": {"hard_timeout_seconds": 30},
    "_wait_alive": lambda *args, **kwargs: None,
    "_ms": lambda *args: 1, "Abstained": K.Abstained,
    "CallAborted": C.CallAborted, "ABORT_CAUSES": C.ABORT_CAUSES,
    "ProviderStreamError": C.ProviderStreamError, "StreamTruncated": C.StreamTruncated,
    "parse_response": R.parse_response, "MODEL_DECLINABLE_CAUSES": K.MODEL_DECLINABLE_CAUSES,
}
exec(compile(ast.Module(body=selected, type_ignores=[]),
             "selected_actual_await_round", "exec"), namespace)

MODEL = "fictional-qualified-release-a"
claim = {"rationale": "Fictional fixture", "confidence": 0.9,
         "urgency": "routine", "safety_adjacent": False, "person_implicating": False}
anthropic_start = {"type": "message_start", "message": {"model": MODEL,
                   "content": [], "usage": {"input_tokens": 7, "output_tokens": 0}}}
anthropic_stop = {"type": "message_stop"}
openai_start = {"model": MODEL, "choices": [],
               "usage": {"prompt_tokens": 7, "completion_tokens": 0}}
cases = [
    ("anthropic_valid_control", "anthropic", [anthropic_start,
     {"type": "content_block_delta", "delta": {"type": "text_delta", "text": json.dumps(claim)}},
     {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 8}},
     anthropic_stop]),
    ("anthropic_empty_refusal", "anthropic", [anthropic_start,
     {"type": "message_delta", "delta": {"stop_reason": "refusal"}, "usage": {"output_tokens": 0}},
     anthropic_stop]),
    ("openai_valid_control", "openai", [openai_start,
     {"model": MODEL, "choices": [{"delta": {"content": json.dumps(claim)}, "finish_reason": None}]},
     {"model": MODEL, "choices": [{"delta": {}, "finish_reason": "stop"}],
      "usage": {"prompt_tokens": 7, "completion_tokens": 8}}, "[DONE]"]),
    ("openai_content_filter", "openai", [openai_start,
     {"model": MODEL, "choices": [{"delta": {}, "finish_reason": "content_filter"}]}, "[DONE]"]),
    ("openai_provider_error_control", "openai", [openai_start,
     {"error": {"type": "overloaded_error", "message": "Fictional unavailable service"}}, "[DONE]"]),
]
rows = []
for name, protocol, frames in cases:
    MemoryConnection.frames = frames
    MemoryConnection.requests = []
    common = dict(model=MODEL, api_key="fictional-key-not-a-secret",
                  first_progress_seconds=6, hard_timeout_seconds=30,
                  host="127.0.0.1", port=1, tls=False)
    call = (P.make_anthropic_call(**common, max_tokens=256) if protocol == "anthropic"
            else P.make_openai_compat_call(**common, max_completion_tokens=256))
    response = None
    exc = None
    try:
        response = call("u4", "Fictional report at example.edu", lambda: None)
    except Exception as caught:
        exc = caught
    assert len(MemoryConnection.requests) == 1
    slot = SimpleNamespace(started=0.0, done_at=0.001, exc=exc,
                           result=response.output if response else None)
    health = Health()
    out, abandoned = namespace["_await_round"]({"u4": slot}, health, 0.0, {})
    assert abandoned == {} and len(health.samples) == 1
    parsed, latency = out["u4"]
    rows.append({
        "case": name, "protocol": protocol,
        "outcome_type": type(parsed).__name__,
        "cause": parsed.cause if isinstance(parsed, K.Abstained) else None,
        "failure_kind": parsed.failure_kind if isinstance(parsed, K.Abstained) else None,
        "exception_type": type(exc).__name__ if exc else None,
        "call_result_returned": response is not None,
        "returned_model_identity": response.model_served if response else None,
        "returned_tokens_in": response.tokens_in if response else None,
        "returned_tokens_out": response.tokens_out if response else None,
        "health_samples": health.samples,
        "request": MemoryConnection.requests[0],
    })

expected = {
    "anthropic_valid_control": (None, True),
    "anthropic_empty_refusal": ("invalid_output", False),
    "openai_valid_control": (None, True),
    "openai_content_filter": ("transport_error", False),
    "openai_provider_error_control": ("transport_error", False),
}
for row in rows:
    cause, healthy = expected[row["case"]]
    assert row["cause"] == cause and row["health_samples"] == [{"ok": healthy, "latency_ms": 1}], row
after = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in SOURCES}
assert before == after
result = {
    "measured_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "population": "Five fictional in-memory HTTP response sequences: two valid controls, two policy-refusal shapes, one upstream-error control.",
    "sources": before, "sources_unchanged": before == after,
    "rows": rows,
    "instrument": "Actual client.stream_call, adapter callbacks and provider factories; actual AST-selected _await_round and actual parse_response. HTTP/socket/watchdog and completed runner wait/health replaced with in-memory fakes. Network connect denied.",
    "limits": "No real provider/protocol guarantee, socket, timeout/concurrency behavior, _run_pass, SQL, queue, persistence or safe fallback was qualified. Synthetic identity and usage are observed only at the returned CallResult seam; loss on exceptions is not a claim that the production seal records zero cost, because its estimation path was not run.",
}
destination = Path(__file__).with_name("failure-characterization.json")
destination.write_text(json.dumps(result, indent=2)+"\n")
print(json.dumps({"cases": len(rows), "sources": len(before),
                  "sources_unchanged": before == after,
                  "outcomes": {row['case']: row['cause'] for row in rows}}, indent=2))
