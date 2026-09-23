#!/usr/bin/env python3
"""Generate prospective amendments; validate only in disposable source copies.

No git mutation, real-source write, oracle run, authority enactment or landing.
The finite SOURCE_NAMES tuple is the entire repository input population.
"""
from __future__ import annotations

import ast
import contextlib
import difflib
import hashlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCE_NAMES = (
    "fix_plan.md",
    "CAMPAIGN_CONTRACT.md",
    "exchange/STANDING_AUTHORITY.md",
    "evals/check_pins.py",
    "DECISIONS.md",
)
OLD_CONTRACT = "da40bbda9a43cdafac4cb6e9d34cf81df8fd77bcf2a83a45d1a1c3dacee08bf9"
OLD_CHECKER = "9d6764ac88e497425f2a2770a6fc0aa3e0e1b105c08d263b5e47e783e837f8bc"
SELECTION_HEADING = "## Buildout sequence and execution — selections recorded 2026-09-14"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def patch(before: dict[str, bytes], after: dict[str, bytes]) -> bytes:
    return "".join(
        line
        for name in SOURCE_NAMES
        if before[name] != after[name]
        for line in difflib.unified_diff(
            before[name].decode().splitlines(keepends=True),
            after[name].decode().splitlines(keepends=True),
            fromfile=f"a/{name}", tofile=f"b/{name}",
        )
    ).encode()


def ast_without_contract(source: bytes) -> str:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "CONTRACT_SHA256"
            for target in node.targets
        ):
            node.value = ast.Constant(value="CONTRACT_DIGEST_NORMALIZED")
    return ast.dump(tree, include_attributes=False)


def main() -> None:
    base = {name: (ROOT / name).read_bytes() for name in SOURCE_NAMES}
    assert digest(base["CAMPAIGN_CONTRACT.md"]) == OLD_CONTRACT, "Contract moved: rebase and review."
    assert digest(base["evals/check_pins.py"]) == OLD_CHECKER, "Checker moved: rebase and review."
    assert all(data.endswith(b"\n") for data in base.values())
    assert SELECTION_HEADING.encode() not in base["fix_plan.md"], "Record already exists: reconcile first."
    fragments = {
        name: (HERE / name).read_bytes()
        for name in ("selections-record.md", "contract-addendum.md", "standing-addendum.md")
    }
    stage1 = dict(base)
    stage1["fix_plan.md"] += fragments["selections-record.md"]
    stage2 = dict(stage1)
    stage2["CAMPAIGN_CONTRACT.md"] += fragments["contract-addendum.md"]
    stage2["exchange/STANDING_AUTHORITY.md"] += fragments["standing-addendum.md"]
    contract_sha = digest(stage2["CAMPAIGN_CONTRACT.md"])
    old_assignment = f'CONTRACT_SHA256 = "{OLD_CONTRACT}"\n'.encode()
    assert base["evals/check_pins.py"].count(old_assignment) == 1
    correction = (
        "# 2026-09-14 continuation: the history above's 'this value' was da40bbda…\n"
        "# (v1.21). The constant below now binds the software-sequence amendment;\n"
        "# D-078's appended continuation records this contract and final checker.\n"
        f'CONTRACT_SHA256 = "{contract_sha}"\n'
    ).encode()
    stage2["evals/check_pins.py"] = base["evals/check_pins.py"].replace(old_assignment, correction)
    checker_sha = digest(stage2["evals/check_pins.py"])
    pin_table = (
        "| Amendment artifact | SHA-256 of the proposed final bytes |\n"
        "|---|---|\n"
        f"| `CAMPAIGN_CONTRACT.md` | `{contract_sha}` |\n"
        f"| `evals/check_pins.py`, including the updated constant and history correction | `{checker_sha}` |\n"
    )
    stage2["DECISIONS.md"] += (
        "\n---\n\n"
        "## D-078 continuation — buildout sequence amendment bytes (prepared 2026-09-14)\n\n"
        "This points back to D-078's START MANIFEST and pin-history discipline; it does not replace an earlier value or open a new D-series decision. The selections are recorded in the prior `fix_plan.md` heading, “Buildout sequence and execution — selections recorded 2026-09-14”. The corresponding amendment text is appended to `CAMPAIGN_CONTRACT.md` and `exchange/STANDING_AUTHORITY.md`. Standing-authority rule 36 requires the selections record in the citing landing's base (or a permitted prior founder artifact); the recording landing is not its own authority.\n\n"
        "**Status when prepared: prospective byte record, not a performed amendment or gate verdict.** The contract and enforcement-root changes belong to one founder-written amendment act. Actual enactment, authorship, reviews, oracle, commit and any execution-start instruction require their own dated evidence in `fix_plan.md`; this preparation supplies none of those events.\n\n"
        + pin_table
        + "\nThe pre-amendment source values measured for this preparation were `"
        + OLD_CONTRACT + "` for the contract and `" + OLD_CHECKER
        + "` for the checker. Any change to either proposed final file requires recomputing its digest and updating the coupled record before the amendment lands. The checker verifies the contract pin; it does not read this continuation to verify its own recorded hash. Independent byte recomputation remains necessary. No Card, Vision, floors, §22 executable block or §22 manifest value changes in this narrow amendment.\n"
    ).encode()
    stage2["fix_plan.md"] += (
        "\n---\n\n"
        "## Buildout sequence amendment — preparation record 2026-09-14\n\n"
        "The paired software-sequence and standing-authority amendments implement the prior selections heading above. D-078's appended continuation records their contract/checker byte bindings. **This is the preparation record, not an actual landing banner, a green oracle claim or a decision-session closure.**\n\n"
        "At the actual enactment, append the prior-base decision-record citation, written amendment authority, resulting commit and genuine founder authorship evidence, applicable independent reviews, full oracle capture, and recomputed contract/checker digests. Do not fill those fields with preparation checks, a merge click or an agent's account of somebody else's authority. The decision-record landing must already be in the amendment landing's base; two patches in one initial commit do not establish that chronology.\n\n"
        "**Explicit stop recorded at preparation:** broader post-session execution has not begun. Pending consequential questions remain pending; no appointment, field acceptance, privileged setup, activation or parked-package action is inferred. The next dependent action is the authorized amendment ceremony with actual evidence, followed by the actual session-close/start event. Independent authorized preparation may continue.\n"
    ).encode()
    patches = {
        "01-record-selections.patch": patch(base, stage1),
        "02-sequence-and-authority.patch": patch(stage1, stage2),
    }
    for name, data in patches.items():
        (HERE / name).write_bytes(data)

    checks = []
    with tempfile.TemporaryDirectory(prefix="libration-sequence-candidate-") as tmp:
        fixture = Path(tmp)
        for name, data in base.items():
            path = fixture / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

        def apply(name: str, check: bool = False) -> subprocess.CompletedProcess[str]:
            argv = ["git", "apply"] + (["--check"] if check else []) + [str(HERE / name)]
            result = subprocess.run(argv, cwd=fixture, text=True, capture_output=True)
            checks.append({"patch": name, "check_only": check, "returncode": result.returncode,
                           "stdout": result.stdout, "stderr": result.stderr})
            return result

        assert apply("02-sequence-and-authority.patch", True).returncode != 0
        assert {n: (fixture / n).read_bytes() for n in SOURCE_NAMES} == base
        assert apply("01-record-selections.patch", True).returncode == 0
        assert apply("01-record-selections.patch").returncode == 0
        assert {n: (fixture / n).read_bytes() for n in SOURCE_NAMES} == stage1
        assert apply("02-sequence-and-authority.patch", True).returncode == 0
        assert apply("02-sequence-and-authority.patch").returncode == 0
        assert {n: (fixture / n).read_bytes() for n in SOURCE_NAMES} == stage2
        assert ast_without_contract(base["evals/check_pins.py"]) == ast_without_contract(stage2["evals/check_pins.py"])
        assert all(stage2[n].startswith(base[n]) for n in SOURCE_NAMES if n != "evals/check_pins.py")

        capture = io.StringIO()
        with contextlib.redirect_stdout(capture):
            module = runpy.run_path(str(fixture / "evals/check_pins.py"))
            assert module["CONTRACT_SHA256"] == contract_sha
            positive = module["_pin"](str(fixture / "CAMPAIGN_CONTRACT.md"), contract_sha, "candidate-contract", "prospective fixture only")
            negative_path = fixture / "changed-contract.md"
            negative_path.write_bytes(stage2["CAMPAIGN_CONTRACT.md"] + b"\nchanged fixture\n")
            negative = module["_pin"](str(negative_path), contract_sha, "candidate-contract-negative", "expected refusal in disposable fixture")
        assert positive is True and negative is False

    unchanged = {name: digest((ROOT / name).read_bytes()) == digest(base[name]) for name in SOURCE_NAMES}
    assert all(unchanged.values()), "Actual source moved during preparation."
    write_json("candidate-bytes.json", {
        "status": "prospective, unratified, unapplied to actual source; no commits",
        "source_population": {n: {"sha256": digest(base[n]), "bytes": len(base[n])} for n in SOURCE_NAMES},
        "fragments": {n: {"sha256": digest(b), "bytes": len(b)} for n, b in fragments.items()},
        "stage1": {n: digest(b) for n, b in stage1.items()},
        "stage2": {n: digest(b) for n, b in stage2.items()},
        "patches": {n: {"sha256": digest(b), "bytes": len(b)} for n, b in patches.items()},
        "scope": "5 actual source files read; only preparation-directory artifacts written outside disposable fixture",
    })
    write_json("verification.json", {
        "status": "mechanical preparation checks only; full oracle and enactment not run",
        "patch_application": checks,
        "disposable_stage_bytes_match_generated_bytes": True,
        "markdown_edits_append_only": True,
        "checker_ast_identical_except_contract_constant": True,
        "pin_positive": positive,
        "pin_negative_expected_refusal": not negative,
        "pin_output": capture.getvalue(),
        "actual_source_unchanged": unchanged,
        "limits": ["Patch-order refusal tests file context, not commit ancestry or authority.",
                   "No full oracle, review approval, founder authorship, landing or session closure established.",
                   "No reads outside the finite source and fragment lists; no model, database, provider or protected-source operation."],
    })
    print(json.dumps({"prospective_contract_sha256": contract_sha,
                      "prospective_checker_sha256": checker_sha,
                      "mechanical_checks": "passed", "actual_sources_unchanged": unchanged}, indent=2))


if __name__ == "__main__":
    main()
