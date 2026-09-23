"""Independent finite verification of the frozen §22 coupling proposal.

Writes only review-one-* evidence and disposable fixtures; never a full oracle,
formal review, source edit, founder reseal, or amendment application to a repo.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORKFLOW = ".github/workflows/ai-code-gates.yml"
PATCH = HERE / "candidate.patch"
R12 = ROOT / "exchange/decision-enactment-2026-09-14/02-approved-sequence-authority-v2.patch"
D10 = HERE.parent / "evidence-candidate/candidate.patch"
sha = lambda b: hashlib.sha256(b).hexdigest()


def assignments(source):
    return {n.targets[0].id: ast.literal_eval(n.value)
            for n in ast.parse(source).body if isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id in {"CONTRACT_SHA256", "CANON_SECTION22_MANIFEST",
                                     "CANON_SECTION22_SHA256"}}


def blocks(source):
    """Independent strict paired-marker/fence parser, not either live extractor."""
    result, active, lines = {}, None, []
    for line in source.splitlines(keepends=True):
        marker = re.fullmatch(r"<!-- EXECUTABLE: (\S+) (BEGIN|END) -->\n", line)
        if marker:
            name, direction = marker.groups()
            if direction == "BEGIN":
                assert active is None and name not in result
                active, lines = name, []
            else:
                assert active == name
                assert lines[0] == lines[-1] == "```\n"
                assert all(not ln.startswith("```") for ln in lines[1:-1])
                result[name] = "".join(lines[1:-1]).encode()
                active, lines = None, []
        elif active is not None:
            lines.append(line)
    assert active is None
    return result


def stripped_ast(source):
    tree = ast.parse(source)
    tree.body = [n for n in tree.body if not (isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id in
                         {"CANON_SECTION22_MANIFEST", "CANON_SECTION22_SHA256"}
                         for t in n.targets))]
    return ast.dump(tree, include_attributes=False)


assert sha(PATCH.read_bytes()) == "379bd191e24fa2860589dc614ff1720afcdcaace9f0f9bf450967a3628ea588a"
assert sha(R12.read_bytes()) == "17d8a8804a37654a3fb8be74b86dd996e8474c460ad5f4c5e12bb1a321524bde"
assert sha(D10.read_bytes()) == "3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb"
names = ("3_Engineering.md", "evals/check_pins.py")
old = {n: (ROOT / n).read_bytes() for n in names}
new = {n: (HERE / "files" / n).read_bytes() for n in names}
expected_old = {
    names[0]: "b7fdd1ac58d6ebc8caf792dcdcd9dddd091df8b202f398f457864c931f5fc2ea",
    names[1]: "9d6764ac88e497425f2a2770a6fc0aa3e0e1b105c08d263b5e47e783e837f8bc",
}
assert {n: sha(b) for n, b in old.items()} == expected_old
assert [m.group(1) for m in re.finditer(r"^--- a/(.+)$", PATCH.read_text(), re.M)] == list(names)
evidence = {
    "scope": "Independent technical/record fidelity evidence only; no formal arc review, enactment or gate",
    "python": sys.version,
    "platform": sys.platform,
    "patch_sha256": sha(PATCH.read_bytes()),
    "r1r2_patch_sha256": sha(R12.read_bytes()),
    "d10_patch_sha256": sha(D10.read_bytes()),
    "inputs": expected_old,
    "outputs": {n: sha(b) for n, b in new.items()},
}

old_text, new_text = old[names[0]].decode(), new[names[0]].decode()
old_blocks, new_blocks = blocks(old_text), blocks(new_text)
assert set(old_blocks) == set(new_blocks) == {
    WORKFLOW, ".gitignore", "evals/run_evals.py", "evals/statespec_shards.py", "loop.sh"}
assert {n for n in old_blocks if old_blocks[n] != new_blocks[n]} == {WORKFLOW}
for name, body in old_blocks.items():
    assert (ROOT / name).read_bytes() == body
workflow = (HERE.parent / "evidence-candidate/files" / WORKFLOW).read_bytes()
assert workflow == new_blocks[WORKFLOW]
manifest = "".join(f"{sha(body)}  {name}\n" for name, body in sorted(new_blocks.items()))
before, after = assignments(old[names[1]]), assignments(new[names[1]])
assert after["CANON_SECTION22_MANIFEST"] == manifest
assert sha(manifest.encode()) == after["CANON_SECTION22_SHA256"] == "ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a"
assert before["CONTRACT_SHA256"] == after["CONTRACT_SHA256"] == "da40bbda9a43cdafac4cb6e9d34cf81df8fd77bcf2a83a45d1a1c3dacee08bf9"
assert stripped_ast(old[names[1]]) == stripped_ast(new[names[1]])
card = lambda t: re.findall(r"<!-- CARD:BEGIN -->(.*?)<!-- CARD:END -->", t, re.S)
assert len(card(old_text)) == len(card(new_text)) == 1
assert card(old_text) == card(new_text)
assert sha(card(new_text)[0].encode()) == "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"

row_start = "- **§22 executable manifest —"
old_rows = [ln for ln in old_text.splitlines() if ln.startswith(row_start)]
new_rows = [ln for ln in new_text.splitlines() if ln.startswith(row_start)]
assert len(old_rows) == len(new_rows) == 1
old_row, new_row = old_rows[0], new_rows[0]
assert new_row.startswith(row_start + " D10 COUPLING PROPOSAL, NOT ENACTED (2026-09-14).**")
assert new_text.count("> " + old_row + "\n") == 1
assert sha(old_row.encode()) == "e80ff60417b7ad483a2f29fa3842994e5ef555811c13a51e1b54b59fd4d2dcb1"
heading = "**D10 coupling proposal — 2026-09-14; prepared by Codex, not enacted.** "
assert new_text.count(heading) == 1
registry_begin = new_text.index(heading)
registry_end = new_text.index("\n", new_text.index(new_row, registry_begin))
registry = new_text[registry_begin:registry_end]
# Exact reversal is stronger than a line-count or selected-fragment comparison:
# every other constitutional byte, including all prior change marks, must survive.
reversed_text = new_text[:registry_begin] + old_row + new_text[registry_end:]
assert reversed_text.count(new_blocks[WORKFLOW].decode()) == 1
reversed_text = reversed_text.replace(new_blocks[WORKFLOW].decode(), old_blocks[WORKFLOW].decode(), 1)
assert reversed_text.encode() == old[names[0]]
machine_seals = re.findall(r"canonical-manifest sha256 \*\*`([a-f0-9]{64})`\*\*", new_row)
assert machine_seals == [after["CANON_SECTION22_SHA256"]]
pairs = re.findall(r"`([a-f0-9]{8})…  ([^`]+)`", new_row)
assert len(pairs) == 5 and len({name for _, name in pairs}) == 5
assert dict((name, prefix) for prefix, name in pairs) == {name: sha(body)[:8] for name, body in new_blocks.items()}
assert before["CANON_SECTION22_SHA256"] in registry
assert "historical claims, not newly verified events" in registry
assert "this proposal creates no ancestry or delegation" in registry

# Recover every original checker comment as well as every executable statement.
checker_reversed = new[names[1]].decode()
start = checker_reversed.index("#   2026-09-14 — D10 COUPLING PROPOSAL, NOT ENACTED.\n")
end = checker_reversed.index("# A §22 change re-seals by his hand", start)
checker_reversed = checker_reversed[:start] + checker_reversed[end:]
for key in ("CANON_SECTION22_SHA256",):
    checker_reversed = checker_reversed.replace(f'{key} = "{after[key]}"', f'{key} = "{before[key]}"', 1)
checker_reversed = checker_reversed.replace(sha(workflow), sha(old_blocks[WORKFLOW]), 1)
assert checker_reversed.encode() == old[names[1]]
evidence["static"] = {
    "strict_paired_blocks": {name: sha(body) for name, body in new_blocks.items()},
    "manifest": manifest,
    "manifest_seal": sha(manifest.encode()),
    "card_sha256": sha(card(new_text)[0].encode()),
    "old_row_sha256_without_newline": sha(old_row.encode()),
    "one_unquoted_unenacted_proposal_row_and_five_exact_machine_pairs": True,
    "old_registry_row_verbatim_under_quote_prefix": True,
    "entire_constitution_reconstructed_by_reversing_only_two_declared_regions": True,
    "entire_checker_reconstructed_by_reversing_two_constants_and_added_disclosure": True,
    "checker_ast_unchanged_outside_two_seal_constants": True,
    "contract_pin_unchanged": after["CONTRACT_SHA256"],
    "workflow_exactly_matches_separately_reviewed_d10_bytes": True,
}

env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "GIT_CEILING_DIRECTORIES": "/private/tmp:/tmp"}
captures = {}


def run(where, label, argv):
    result = subprocess.run(argv, cwd=where, env=env, capture_output=True, text=True, timeout=60)
    name = f"review-one-{label}.txt"
    (HERE / name).write_text(result.stdout + result.stderr)
    captures[label] = {"command": argv, "exit_code": result.returncode,
                       "capture": name, "capture_sha256": sha((HERE / name).read_bytes())}
    return result


with tempfile.TemporaryDirectory(prefix="review-one-s22-", dir="/private/tmp") as temp:
    overlay = Path(temp)
    for n, b in old.items():
        (overlay / n).parent.mkdir(parents=True, exist_ok=True)
        (overlay / n).write_bytes(b)
    assert run(overlay, "no-parent-git", ["git", "rev-parse", "--show-toplevel"]).returncode != 0
    assert run(overlay, "apply-check", ["git", "apply", "--check", str(PATCH)]).returncode == 0
    assert run(overlay, "apply", ["git", "apply", str(PATCH)]).returncode == 0
    assert {n: (overlay / n).read_bytes() for n in names} == new
    inputs = (
        "1_Vision.md", "CAMPAIGN_CONTRACT.md", "exchange/MERGED_FLOORS_PROPOSAL.md",
        "evals/run_evals.py", "evals/statespec_shards.py", "loop.sh", ".gitignore",
        "packages/spine/tests/test_section22_seal.py",
        "packages/spine/tests/test_console_notices.py", "packages/spine/tests/test_understand.py",
        "packages/spine/tests/test_policy_floors.py", "packages/spine/tests/test_fictional_register.py",
        "packages/spine/tests/test_pii.py",
    )
    evidence["finite_overlay_input_hashes"] = {}
    for n in inputs:
        body = (ROOT / n).read_bytes()
        evidence["finite_overlay_input_hashes"][n] = sha(body)
        (overlay / n).parent.mkdir(parents=True, exist_ok=True)
        (overlay / n).write_bytes(body)
    empty = ("README.md", "GROUNDWORK.md", "GROUNDWORK_VERIFICATION.md", "ARCHITECTURE.md",
             "DECISIONS.md", "FORKS.md", "RESEARCH.md", "fix_plan.md")
    for n in empty:
        (overlay / n).write_bytes(b"")
    evidence["explicit_empty_existence_fixtures"] = empty
    (overlay / WORKFLOW).parent.mkdir(parents=True, exist_ok=True)
    (overlay / WORKFLOW).write_bytes(workflow)
    test = "packages/spine/tests/test_section22_seal.py"
    result = run(overlay, "existing-seal-tests", [sys.executable, test, "-v"])
    assert result.returncode == 0 and "Ran 12 tests" in result.stderr
    result = run(overlay, "candidate-pins", [sys.executable, "evals/check_pins.py"])
    assert result.returncode == 0 and "§22 seal: ✓ intact" in result.stdout
    # Three finite negative controls; no subset is presented as a passing gate.
    (overlay / names[1]).write_bytes(old[names[1]])
    result = run(overlay, "new-block-old-seal", [sys.executable, "evals/check_pins.py"])
    assert result.returncode == 1 and "~ " + WORKFLOW in result.stdout
    (overlay / names[1]).write_bytes(new[names[1]])
    (overlay / names[0]).write_bytes(old[names[0]])
    result = run(overlay, "old-block-new-seal", [sys.executable, "evals/check_pins.py"])
    assert result.returncode == 1 and "~ " + WORKFLOW in result.stdout
    (overlay / names[0]).write_text(new_text.replace(new_row, old_row, 1))
    result = run(overlay, "stale-registry", [sys.executable, test,
                 "Section22Seal.test_T9_the_registry_row_agrees_with_the_seal_it_registers", "-v"])
    assert result.returncode == 1 and "ENFORCEMENT ROOT DISAGREE" in result.stderr

combined = []
for number, order in enumerate(((R12, PATCH), (PATCH, R12)), start=1):
    with tempfile.TemporaryDirectory(prefix="review-one-s22-compose-", dir="/private/tmp") as temp:
        folder = Path(temp)
        target = folder / names[1]
        target.parent.mkdir()
        target.write_bytes(old[names[1]])
        assert run(folder, f"compose-{number}-no-parent-git", ["git", "rev-parse", "--show-toplevel"]).returncode != 0
        for step, patch in enumerate(order, start=1):
            initial = target.read_bytes()
            result = run(folder, f"compose-{number}-{step}",
                         ["git", "apply", "--include=evals/check_pins.py", str(patch)])
            assert result.returncode == 0 and target.read_bytes() != initial
        combined.append(target.read_bytes())
assert combined[0] == combined[1]
combined_values = assignments(combined[0])
assert combined_values["CONTRACT_SHA256"] == "b0b4d5df36df9ef44511615c3ab826d25038f509f0b038e69098fe1185625d97"
assert combined_values["CANON_SECTION22_SHA256"] == after["CANON_SECTION22_SHA256"]
assert combined_values["CANON_SECTION22_MANIFEST"] == manifest
assert sha(combined[0]) == "82ffed773dc875c86165f8fd569dc9cb9cc8cacbd9914d891eac5ecf7c02f9be"
evidence["checker_hunks_composition"] = {
    "both_orders_same_bytes": True,
    "each_hunk_changed_bytes_in_directory_outside_git": True,
    "combined_checker_sha256": sha(combined[0]),
    "combined_contract_pin": combined_values["CONTRACT_SHA256"],
    "combined_section22_seal": combined_values["CANON_SECTION22_SHA256"],
    "scope": "Only checker hunks; not full R1/R2, prior ancestry, final D-078 binding, or landing qualification",
}
assert all((ROOT / n).read_bytes() == b for n, b in old.items())
assert sha(PATCH.read_bytes()) == evidence["patch_sha256"]
assert {n: (HERE / "files" / n).read_bytes() for n in names} == new
evidence["live_inputs_and_frozen_candidate_unchanged"] = True
evidence["captures"] = captures
evidence["probe_sha256"] = sha(Path(__file__).read_bytes())
(HERE / "review-one-results.json").write_text(json.dumps(evidence, indent=2) + "\n")
print(json.dumps({"status": "PASS: bounded technical and record fidelity checks",
                  "results_sha256": sha((HERE / "review-one-results.json").read_bytes()),
                  "test_count": 12, "negative_couplings_refused": 3,
                  "combined_checker_sha256": sha(combined[0])}, indent=2))
