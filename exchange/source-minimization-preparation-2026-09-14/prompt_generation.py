#!/usr/bin/env python3
"""Measure a prospective standing-instruction replacement entirely in memory.

No actual prompt/schema/guard/transcript writes, model runs or ratification.
Historical fingerprint comparison uses synthetic turn-only user contexts.
"""
from __future__ import annotations
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from packages.spine.understand.runs import Prompt, prompt_hash


def main():
    names = ("PROMPTS_RATIFICATION.md", "packages/spine/understand/prompts.py",
             "packages/spine/tests/test_replay.py")
    originals = {n: (ROOT/n).read_bytes() for n in names}
    code = ast.parse(originals[names[1]])
    literal_values = {}
    for node in code.body:
        target = (node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1
                  else node.target if isinstance(node, ast.AnnAssign) else None)
        if isinstance(target, ast.Name) and target.id in ("STANDING_INSTRUCTION", "STEP_TURNS", "REPORT_BLOCK_EXAMPLE"):
            literal_values[target.id] = ast.literal_eval(node.value)
    current = literal_values["STANDING_INSTRUCTION"]
    turns = literal_values["STEP_TURNS"]
    sheet = originals[names[0]].decode()
    active = re.findall(r"^```text\n(.*?)^```$", sheet, re.S | re.M)
    assert len(active) == 10
    assert active == [current, literal_values["REPORT_BLOCK_EXAMPLE"], *turns.values()]
    old = ("NEVER WRITE A PERSON'S NAME, ADDRESS, TELEPHONE NUMBER, OR EMAIL ADDRESS INTO\n"
           "YOUR ANSWER. Write about what happened and where, never about who.")
    assert current.count(old) == 1
    candidate_path = HERE/"standing-minimization-candidate.txt"
    candidate_fragment = candidate_path.read_text().rstrip("\n")
    candidate = current.replace(old, candidate_fragment)
    assert candidate != current

    def superseded_turn(step):
        found = re.findall(rf"^```superseded-{step}\n(.*?)^```$", sheet, re.S | re.M)
        assert len(found) == 1
        return found[0]

    legacy = ast.parse(originals[names[2]])
    named = [n for n in legacy.body if isinstance(n, ast.FunctionDef)
             and n.name == "_the_generation_this_transcript_was_recorded_against"]
    assert len(named) == 1
    amendments = next(ast.literal_eval(n.value) for n in legacy.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "AMENDED_SINCE_THE_RECORDING" for t in n.targets))
    env = {"AMENDED_SINCE_THE_RECORDING": amendments, "superseded_turn": superseded_turn,
           "P": SimpleNamespace(STEP_TURNS=turns)}
    exec(compile(ast.Module(body=named, type_ignores=[]), names[2], "exec"), env)
    historic = env["_the_generation_this_transcript_was_recorded_against"]
    comparisons = []
    for step, turn in turns.items():
        before = historic(step, Prompt(current, turn))
        after = historic(step, Prompt(candidate, turn))
        assert before.user == after.user
        assert after.system == candidate
        comparisons.append({
            "step": step,
            "user_bytes_same_after_existing_legacy_helper": before.user == after.user,
            "helper_retains_new_system": after.system == candidate,
            "synthetic_old_generation_sha256": prompt_hash(before).hex(),
            "synthetic_changed_generation_sha256": prompt_hash(after).hex(),
            "fingerprint_changed": prompt_hash(before) != prompt_hash(after),
        })
    assert all(row["fingerprint_changed"] for row in comparisons)
    assert all((ROOT/n).read_bytes() == data for n, data in originals.items())
    out = {
        "status": "prospective source-contract candidate only; unratified and unapplied",
        "direct_sources": {n: {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)} for n,b in originals.items()},
        "imported_local_source_set": "The runs/contracts/empty package initializers captured by characterization.json; no other local import.",
        "candidate_fragment_sha256": hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
        "standing_current": {"sha256": hashlib.sha256(current.encode()).hexdigest(), "bytes": len(current.encode())},
        "standing_candidate": {"sha256": hashlib.sha256(candidate.encode()).hexdigest(), "bytes": len(candidate.encode())},
        "active_block_count": len(active), "all_current_active_blocks_byte_equal": True,
        "other_nine_active_blocks_unchanged_by_proposed_replacement": True,
        "replacement_occurrences": 1,
        "synthetic_legacy_comparison": comparisons,
        "actual_direct_sources_unchanged": True,
        "limits": [
            "Only the standing instruction is proposed to change; these are not ratified final bytes.",
            "Synthetic turn-only contexts omit actual report data, slot filling and earlier claims.",
            "The old/current legacy helper was executed; no historical corpus payload or actual transcript was read or rehashed.",
            "Changed fingerprints demonstrate that current helper fails to restore an older system generation, not model behavior or corpus qualification.",
        ],
    }
    (HERE/"prompt-generation.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({"current_standing": out["standing_current"], "candidate_standing": out["standing_candidate"],
                      "current_active_blocks_equal": True, "synthetic_changed_fingerprints": len(comparisons),
                      "actual_sources_unchanged": True}, indent=2))


if __name__ == "__main__":
    main()
