"""Compose exact R3/R4 static text and a proposed U1 schema without applying it.

Only explicit public sources and reviewed exchange candidates are read. This
does not build prompts, parse a new-model answer, run replay, qualify a model,
change a safeguard, or inspect recordings. JSON is prospective source material.
"""
from __future__ import annotations

import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCE_PATHS = (
    "PROMPTS_RATIFICATION.md",
    "packages/spine/understand/prompts.py",
    "packages/spine/understand/contracts.py",
    "exchange/intake-decision-preparation-2026-09-14/U1-TURN-CANDIDATE.txt",
    "exchange/intake-decision-preparation-2026-09-14/U4-TURN-CANDIDATE.txt",
    "exchange/source-minimization-preparation-2026-09-14/standing-minimization-candidate.txt",
    "exchange/u1-input-generation-preparation-2026-09-14/INPUT-CONTRACT-CANDIDATE.md",
)
STEPS = tuple(f"u{i}" for i in range(1, 9))


def digest(value: bytes) -> str:
    return sha256(value).hexdigest()


def read_allowed(relative: str) -> bytes:
    assert relative in SOURCE_PATHS
    path = ROOT / relative
    assert not path.is_symlink()
    assert path.resolve().is_relative_to(ROOT)
    assert all(not ancestor.is_symlink() for ancestor in path.parents
               if ancestor != ROOT and ancestor.is_relative_to(ROOT))
    return path.read_bytes()


def main() -> None:
    sources = {name: read_allowed(name) for name in SOURCE_PATHS}
    source_hashes = {name: digest(value) for name, value in sources.items()}
    assert source_hashes[SOURCE_PATHS[3]] == "0fb946ecd7b27536549e2256b1a1631dda38bb7f67ae17a0afb3824a6dc19dae"
    assert source_hashes[SOURCE_PATHS[4]] == "c1036ae27a6e8b8bac2cc9bc281d20eddd36729556ec04888a853bcadab37548"
    assert source_hashes[SOURCE_PATHS[5]] == "66e8a9745eea9cae7e4f0f88268f9462acd1904815cef927a2eeb9af0ca119d9"
    assert source_hashes[SOURCE_PATHS[6]] == "ddfa80b83b4f4df68b759106a0361ac3c8961a4d382f245008f18510a669cbd6"

    names = {"STANDING_INSTRUCTION", "STEP_TURNS", "REPORT_BLOCK_EXAMPLE"}
    values = {}
    for node in ast.parse(sources[SOURCE_PATHS[1]]).body:
        target = (node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1
                  else node.target if isinstance(node, ast.AnnAssign) else None)
        if isinstance(target, ast.Name) and target.id in names:
            assert target.id not in values
            values[target.id] = ast.literal_eval(node.value)
    assert set(values) == names
    assert tuple(values["STEP_TURNS"]) == STEPS
    previous = {
        "standing_instruction": values["STANDING_INSTRUCTION"],
        "report_block_example": values["REPORT_BLOCK_EXAMPLE"],
        **values["STEP_TURNS"],
    }
    active = re.findall(r"^```text\n(.*?)^```$", sources[SOURCE_PATHS[0]].decode(), re.M | re.S)
    assert len(active) == 10
    assert active == list(previous.values())

    original_fragment = (
        "NEVER WRITE A PERSON'S NAME, ADDRESS, TELEPHONE NUMBER, OR EMAIL ADDRESS INTO\n"
        "YOUR ANSWER. Write about what happened and where, never about who."
    )
    assert previous["standing_instruction"].count(original_fragment) == 1
    proposed = deepcopy(previous)
    proposed["standing_instruction"] = previous["standing_instruction"].replace(
        original_fragment, sources[SOURCE_PATHS[5]].decode().rstrip("\n")
    )
    proposed["u1"] = sources[SOURCE_PATHS[3]].decode()
    proposed["u4"] = sources[SOURCE_PATHS[4]].decode()
    input_candidate = sources[SOURCE_PATHS[6]].decode()
    for key, fence in (("report_source_frame", "candidate-report-frame"),
                       ("u1_context_header", "candidate-context-header")):
        matches = re.findall(r"^```" + fence + r"\n(.*?)^```$", input_candidate, re.M | re.S)
        assert len(matches) == 1
        proposed[key] = matches[0]
    assert proposed["report_source_frame"] == "REPORT SOURCE {report_ref}\n"

    # The actual current schema is an honest baseline, not the proposed parser.
    for relative in ("packages/__init__.py", "packages/spine/__init__.py",
                     "packages/spine/understand/__init__.py"):
        p = ROOT / relative
        assert not p.is_symlink() and p.read_bytes() == b""
    sys.path.insert(0, str(ROOT))
    from packages.spine.understand.contracts import U1Relevance
    current_schema = U1Relevance.model_json_schema()
    assert "support_need" not in current_schema["properties"]
    next_schema = deepcopy(current_schema)
    support_values = ["none", "protected_urgent_support_candidate", "needs_human_assessment"]
    next_schema["properties"]["support_need"] = {
        "enum": support_values, "title": "Support Need", "type": "string",
    }
    next_schema["required"].append("support_need")
    baseline_again = deepcopy(next_schema)
    del baseline_again["properties"]["support_need"]
    baseline_again["required"].remove("support_need")
    assert baseline_again == current_schema
    assert next_schema["properties"]["category_hint"] == current_schema["properties"]["category_hint"]

    changed = [k for k in previous if previous[k] != proposed[k]]
    added = [k for k in proposed if k not in previous]
    unchanged = [k for k in previous if previous[k] == proposed[k]]
    assert changed == ["standing_instruction", "u1", "u4"]
    assert added == ["report_source_frame", "u1_context_header"]
    assert len(unchanged) == 7
    assert all(read_allowed(name) == content for name, content in sources.items())
    out = {
        "status": "Unratified prospective R3 plus separately pending R4 source composition; not an active or qualified runtime generation.",
        "sources_sha256": source_hashes,
        "current_ten_active_blocks_byte_equal": True,
        "previous_active_texts": previous,
        "proposed_static_texts": proposed,
        "text_changes": {"changed": changed, "added": added, "unchanged": unchanged},
        "text_digests": {
            key: {
                "old_sha256": digest(previous[key].encode()) if key in previous else None,
                "new_sha256": digest(value.encode()),
                "old_bytes": len(previous[key].encode()) if key in previous else None,
                "new_bytes": len(value.encode()),
            } for key, value in proposed.items()
        },
        "current_u1_json_schema": current_schema,
        "proposed_u1_json_schema": next_schema,
        "schema_boundary": "Only required support_need is added here. Existing field schemas and requiredness are preserved. This JSON-schema proposal is not a running Pydantic model or a qualification of its coercion, parser, abstention, historical selection or consumers.",
        "wire_boundary": "These are full static component strings, retaining terminal newlines. Actual new framing/joining, report/context snapshots, prior claims, source ancestry, permissions, schemas and provider qualification remain the INPUT-CONTRACT candidate's implementation obligations. Static component equality is not equality of rendered calls.",
        "history_boundary": "The previous active static text set is preserved. This is not a resolver for every earlier historical system/schema/serializer generation; existing superseded archives and recordings remain untouched.",
        "authority_boundary": "No founder authorship or ratification citation is fabricated. R4's exact source amendment is still pending, and this composition does not answer it or enact R3.",
        "sources_unchanged": True,
    }
    artifact = HERE / "proposed-texts.json"
    artifact.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "current_blocks_equal": True,
        "previous_static_components": len(previous),
        "proposed_static_components": len(proposed),
        "changed": changed, "added": added, "unchanged": unchanged,
        "proposed_json_sha256": digest(artifact.read_bytes()),
        "sources_unchanged": True,
        "scope": "Static composition and a proposed additive schema; no runtime, replay, model or landing claim.",
    }, indent=2))


if __name__ == "__main__":
    main()
