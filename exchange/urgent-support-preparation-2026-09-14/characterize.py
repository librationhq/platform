"""Offline current-source characterization; no proposed behavior is implemented.

Fictional strings probe the lexicon, not clinical classification. Hand-authored
U1 objects probe schema acceptance, not a model. No database or provider calls.
The source manifest is a fixed permitted list; no protected citation is followed.
"""
from __future__ import annotations

import ast
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from pydantic import ValidationError
from packages.spine.intake.tripwire import TRIPWIRE_VERSION, tripwire_hit
from packages.spine.understand.contracts import U1Relevance

SOURCES = (
    "ARCHITECTURE.md",
    "exchange/RULINGS_2026-09-03.md",
    "packages/spine/intake/tripwire.py",
    "packages/spine/intake/intake.py",
    "packages/spine/understand/contracts.py",
    "packages/spine/understand/prompts.py",
    "packages/spine/understand/pipeline.py",
    "packages/spine/walk.py",
    "packages/spine/worker.py",
    "packages/spine/route/apply.py",
    "packages/spine/statespec/model.py",
    "packages/spine/triage/release.py",
    "packages/spine/api/app.py",
    "packages/spine/assign/store.py",
    "packages/spine/escalation.py",
    "packages/spine/paging.py",
    "web/src/ReportPage.tsx",
)


def field_reads(path: str) -> list[dict]:
    tree = ast.parse((ROOT / path).read_text())
    rows = []
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for node in ast.walk(fn):
            is_attr = isinstance(node, ast.Attribute) and node.attr == "emergency_like"
            is_getattr = (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "getattr"
                and len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and node.args[1].value == "emergency_like"
            )
            if is_attr or is_getattr:
                rows.append({"function": fn.name, "line": node.lineno})
    return rows


def main() -> None:
    target = OUT / "characterization.json"
    if target.exists():
        raise SystemExit("Capture already exists; retain it and choose a new run directory.")
    seed = {
        "rationale": "Fictional schema probe, not a model judgment.",
        "confidence": 0.8,
        "campus_relevant": True,
        "emergency_like": False,
        "category_hint": None,
        "person_implicating": True,
    }
    current = U1Relevance.model_validate(seed)
    proposed_errors = []
    try:
        U1Relevance.model_validate({**seed, "support_need": "protected_urgent_support"})
    except ValidationError as exc:
        proposed_errors = [{"location": list(e["loc"]), "type": e["type"]}
                           for e in exc.errors()]
    examples = (
        ("historical_no_age", "A member reports a past assault and asks for support."),
        ("historical_explicit_adult", "I am an adult. I was assaulted last year and want support."),
        ("historical_plus_present_lexicon", "I am an adult. I was assaulted last year. Someone is trapped in the stairwell now."),
        ("overdose_lexicon", "An overdose has happened in the fictional north hall."),
    )
    scope = (
        "packages/spine/understand/pipeline.py",
        "packages/spine/walk.py",
        "packages/spine/worker.py",
    )
    result = {
        "basis": "Current-source lexical/schema/static inspection only; no model, database, provider, or proposed route implementation.",
        "tripwire_version": TRIPWIRE_VERSION,
        "fictional_lexicon_probes": [
            {"id": name, "text": text, "hit": tripwire_hit(text)}
            for name, text in examples
        ],
        "u1_current_fields": sorted(U1Relevance.model_fields),
        "u1_existing_shape_accepted": current.emergency_like is False,
        "u1_new_support_field_rejected": proposed_errors,
        "emergency_field_ast_reads": {path: field_reads(path) for path in scope},
        "ast_scope_limit": "Only attribute/getattr reads in the three named modules. Not a repository-wide proof of no emergency consumer; strings, dynamic lookup, and other modules are not covered.",
        "source_sha256": {path: sha256((ROOT / path).read_bytes()).hexdigest()
                          for path in SOURCES},
    }
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "source_sha256"}, indent=2))
    print(f"captured_sources={len(SOURCES)}")


if __name__ == "__main__":
    main()
