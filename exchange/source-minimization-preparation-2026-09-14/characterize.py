#!/usr/bin/env python3
"""Offline characterization of the existing pre-SQL boundary; not a cure.

Only fictional response markers. Captures SQL parameters without a database.
No provider calls, gate edits, corpus admissions or protected-source reads.
"""
from __future__ import annotations

import ast
from contextlib import nullcontext
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

# These three initializers were inspected and are empty. No other local module
# is imported; selected functions from the remaining files are compiled below.
SOURCE_NAMES = (
    "packages/__init__.py",
    "packages/spine/__init__.py",
    "packages/spine/understand/__init__.py",
    "packages/spine/understand/contracts.py",
    "packages/spine/understand/runs.py",
    "packages/spine/understand/pipeline.py",
    "packages/spine/understand/client.py",
    "packages/spine/understand/prompts.py",
)
sources = {name: (ROOT / name).read_bytes() for name in SOURCE_NAMES}
assert all(sources[name] == b"" for name in SOURCE_NAMES[:3])

from packages.spine.understand import contracts as C
from packages.spine.understand import runs as R

MARKER = "FICTIONAL PRIVATE HEALTH DETAIL"


def selected(name: str, members: list[str], env: dict) -> dict:
    """Execute named definitions only, with postponed annotations.

    This is a bounded function harness, not a run of the importing module.
    Every dependency supplied by the harness is listed in its call site.
    """
    tree = ast.parse(sources[name], filename=name)
    nodes = [node for node in tree.body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in members]
    assert {node.name for node in nodes} == set(members)
    future = ast.ImportFrom(module="__future__", names=[ast.alias(name="annotations")], level=0)
    module = ast.fix_missing_locations(ast.Module(body=[future, *nodes], type_ignores=[]))
    exec(compile(module, name, "exec"), env)
    return env


prompt_env = selected("packages/spine/understand/prompts.py", ["render_card_so_far"],
                      {"json": json, "_withhold_prose": R._withhold_prose})
client_env = selected("packages/spine/understand/client.py",
                      ["ProviderStreamError", "anthropic_error_of"], {"json": json})


class NotThisException(Exception):
    """Placeholder for unrelated branches which this harness does not enter."""


round_env = selected("packages/spine/understand/pipeline.py", ["_await_round"], {
    "Any": object,
    "BUDGETS": {"hard_timeout_seconds": 30.0},
    "_wait_alive": lambda *args, **kwargs: None,  # completed slot; no timing claim
    "Abstained": C.Abstained,
    "CallAborted": NotThisException,
    "StreamTruncated": NotThisException,
    "ProviderStreamError": client_env["ProviderStreamError"],
})


class Cursor:
    def __init__(self, conn):
        self.conn = conn

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params):
        assert sql.startswith(("INSERT INTO spine.ai_runs ", "INSERT INTO spine.event_staging "))
        self.conn.calls.append((sql, params))

    def fetchone(self):
        return ("00000000-0000-4000-8000-000000000142",)


class CaptureConnection:
    def __init__(self):
        self.calls = []

    def transaction(self):
        return nullcontext()

    def cursor(self):
        return Cursor(self)


def record(name: str, step: str, response, *, model_served="fictional-model-v1", note="") -> dict:
    conn = CaptureConnection()
    _, output = R.record_step(
        conn, tenant_id="00000000-0000-4000-8000-000000000001",
        card_id="00000000-0000-4000-8000-000000000002", step=step,
        model_id="fictional-model", model_version="v1",
        prompt=R.Prompt("fictional instruction", "fictional report"),
        input_refs=["report:00000000-0000-4000-8000-000000000003"],
        response=response, provider="fictional-provider", model_served=model_served)
    assert len(conn.calls) == 2
    # Derive positions from the actual INSERT column list. The first probe
    # incorrectly indexed output as slot 8 (confidence); it stopped before
    # producing a characterization. Named columns remove that assumption.
    def columns(call):
        sql, params = call
        names = [n.strip() for n in sql.split("(", 1)[1].split(")", 1)[0].split(",")]
        return dict(zip(names, params, strict=True))

    ai = columns(conn.calls[0])
    staging = columns(conn.calls[1])
    stored_output = json.loads(ai["output"])
    event = json.loads(staging["payload"])
    assert staging["literal"] in R.LITERALS.values()
    rendered = prompt_env["render_card_so_far"]({step: output})
    return {
        "name": name, "step": step, "outcome_type": type(output).__name__,
        "outcome_cause": getattr(output, "cause", None),
        "returned_claim_contains_marker": MARKER in output.model_dump_json(),
        "ai_output_contains_marker": MARKER in json.dumps(stored_output),
        "ai_model_served_contains_marker": MARKER in str(ai["model_served"]),
        "proof_event_contains_marker": MARKER in json.dumps(event),
        "card_so_far_contains_marker": MARKER in rendered,
        "ai_output": stored_output,
        "proof_literal": staging["literal"],
        "proof_event": event,
        "card_so_far": rendered,
        "note": note,
    }


def main() -> None:
    base = {"rationale": "The fictional lift is stopped.", "confidence": 0.8}
    u4 = {**base, "rationale": MARKER, "urgency": "critical",
          "safety_adjacent": True, "person_implicating": True}
    u8 = {**base, "affected_entities": [], "suggested_recipient_groups": [MARKER]}
    u7 = {**base, "issue_description": "The fictional lift is stopped.",
          "duplicate_links": [MARKER], "proof_trail_from_intake": [MARKER]}
    u5 = {**base, "candidates": [{"card_ref": MARKER, "rank": 1,
                                 "evidence": "Same fictional condition."}]}
    rows = [
        record("named_prose_withheld_but_typed_safety_retained", "u4", u4),
        record("u8_group_string_survives", "u8", u8,
               note="Entity list empty. No entity-membership or routing claim; group validator accepts this string."),
        record("u7_reference_strings_survive", "u7", u7),
        record("u5_reference_string_survives_at_record_boundary", "u5", u5,
               note="Standard pipeline structurally skips U5 today; this probes its record boundary, not a current live U5 call."),
        record("unrequested_key_refused", "u4", {**u4, "private_notes": MARKER}),
        record("model_written_failure_kind_refused", "u1",
               {"abstained": True, "cause": "low_confidence", "failure_kind": MARKER}),
    ]
    error_frame = json.dumps({"type": "error", "error": {"type": MARKER, "message": "fictional error"}})
    error_parts = client_env["anthropic_error_of"](error_frame)
    health_calls = []
    slot = SimpleNamespace(started=1.0, done_at=1.01,
                           exc=client_env["ProviderStreamError"](*error_parts))
    out, remaining = round_env["_await_round"](
        {"u1": slot}, SimpleNamespace(record=lambda *args: health_calls.append(args)), 1.0, {})
    assert not remaining and len(health_calls) == 1
    provider_output, _ = out["u1"]
    rows.append(record("provider_error_type_becomes_retained_runner_kind", "u1", provider_output,
                       note="Selected actual parser/round definitions with an already-completed fake slot and fake health recorder. No wire, timing, provider behavior or database claim."))
    rows.append(record("provider_model_identity_echo_reaches_output_metadata_and_event", "u4",
                       {**u4, "rationale": "Help is needed."}, model_served=MARKER,
                       note="Direct record_step metadata input; no real provider emitted this identity. Served-model qualification remains a separate selected work item."))

    by_name = {row["name"]: row for row in rows}
    withheld = by_name["named_prose_withheld_but_typed_safety_retained"]
    assert withheld["returned_claim_contains_marker"]
    assert not withheld["ai_output_contains_marker"] and not withheld["card_so_far_contains_marker"]
    assert withheld["ai_output"]["urgency"] == "critical"
    assert withheld["ai_output"]["person_implicating"] is True
    for name in ["u8_group_string_survives", "u7_reference_strings_survive", "u5_reference_string_survives_at_record_boundary"]:
        assert by_name[name]["ai_output_contains_marker"] and by_name[name]["card_so_far_contains_marker"]
        assert not by_name[name]["proof_event_contains_marker"]
    for name in ["unrequested_key_refused", "model_written_failure_kind_refused"]:
        assert by_name[name]["outcome_cause"] == "invalid_output"
        assert not by_name[name]["ai_output_contains_marker"]
    assert rows[-2]["ai_output_contains_marker"]
    assert rows[-2]["outcome_cause"] == "transport_error"
    assert rows[-1]["ai_model_served_contains_marker"] and rows[-1]["proof_event_contains_marker"]

    changed = [name for name, original in sources.items() if (ROOT/name).read_bytes() != original]
    assert not changed, changed
    source_manifest = {name: {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
                       for name, data in sources.items()}
    result = {
        "measured_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "offline characterization of existing behavior; no implementation or qualification",
        "population": "Eight named fictional input shapes; not eight model runs or database tests.",
        "sources": source_manifest,
        "rows": rows,
        "provider_error_shape": {"parsed_kind": error_parts[0], "health_observations": health_calls},
        "actual_source_files_unchanged": True,
        "limitations": [
            "SQL parameters captured with a fake connection; persistence/RLS/triggers/erasure not exercised.",
            "U5 case tests a dormant producer's boundary, not current standard-pipeline dispatch.",
            "render_card_so_far was invoked directly for each shape; no claim each output is consumed by a later current DAG step.",
            "Provider parser/round characterization uses selected actual definitions and disclosed fake timing/health dependencies.",
            "No real model behavior, special-category detection accuracy, provider error behavior or clinical outcome measured.",
            "No parked storage implementation read, changed or duplicated.",
        ],
    }
    (HERE/"characterization.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps({"cases": len(rows), "actual_sources_unchanged": True,
        "stored_marker_cases": [r["name"] for r in rows if r["ai_output_contains_marker"]],
        "proof_event_marker_cases": [r["name"] for r in rows if r["proof_event_contains_marker"]]}, indent=2))


if __name__ == "__main__":
    main()
