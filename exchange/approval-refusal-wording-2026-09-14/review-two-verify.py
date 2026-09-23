"""Independent finite static verification; no product or database mutation."""
import ast, copy, hashlib, json, pathlib, subprocess, tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
manifest = json.loads((HERE / "source-manifest.json").read_text())
verification = json.loads((HERE / "verification.json").read_text())
expected_paths = {"packages/spine/notify/compose.py", "packages/spine/tests/test_approval_review.py"}
assert set(manifest["files"]) == expected_paths
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(HERE / "candidate.patch") == manifest["patch_sha256"] == "578610058c757972ce8cbe2a0089e357c10b56d245ce270cd3808ea0408a07e2"
for path, digest in verification["evidence_sha256"].items():
    assert sha(HERE / path) == digest, path
for path, bindings in manifest["files"].items():
    assert sha(REPO / path) == bindings["source_sha256"], path
    assert sha(HERE / "candidate" / pathlib.Path(path).name) == bindings["candidate_sha256"], path

old_text = (REPO / "packages/spine/notify/compose.py").read_text()
new_text = (HERE / "candidate/compose.py").read_text()
old = ast.parse(old_text)
new = ast.parse(new_text)
before = "The notice or its audience changed after your review. Nothing was approved. Review it again before confirming."
after = "This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming."
changed = [node for node in ast.walk(new) if isinstance(node, ast.Constant) and node.value == after]
assert len(changed) == 1
changed[0].value = before
assert ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False)

def tests(text):
    tree = ast.parse(text)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "ApprovalReview")
    return {node.name: node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")}
old_tests = tests((REPO / "packages/spine/tests/test_approval_review.py").read_text())
new_tests = tests((HERE / "candidate/test_approval_review.py").read_text())
assert set(old_tests) == set(new_tests)
changed_tests = sorted(name for name in old_tests if ast.dump(old_tests[name], include_attributes=False) != ast.dump(new_tests[name], include_attributes=False))
assert changed_tests == sorted([
    "test_concurrent_snapshot_winner_refuses_old_same_count_review",
    "test_key_rotation_stales_review_without_changing_visible_content",
    "test_review_from_another_notice_is_not_transferable",
    "test_session_change_requires_the_new_operator_to_review",
])
with tempfile.TemporaryDirectory(prefix="libration-refusal-review-two-") as temp:
    root = pathlib.Path(temp)
    for path in expected_paths:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((REPO / path).read_bytes())
    for arguments in (["--check"], []):
        subprocess.run(["git", "apply", *arguments, str(HERE / "candidate.patch")], cwd=root, check=True)
    for path, bindings in manifest["files"].items():
        assert sha(root / path) == bindings["candidate_sha256"]

record = {
    "role": "independent reviewer two; T0/off-cliff finite preparation",
    "candidate_patch_sha256": sha(HERE / "candidate.patch"),
    "manifest_bindings": manifest["files"],
    "all_recorded_evidence_hashes_match": True,
    "compose_ast_difference": "Exactly one constant: the mismatch ValueError sentence; normalization restores identical AST.",
    "test_methods_before_and_after": len(new_tests),
    "changed_existing_methods": changed_tests,
    "temporary_patch_application": "Both exact target hashes reconstructed successfully; no live source/index/ref mutation.",
    "database_testing": "Audited the exact driver and raw 3-RED / 15-GREEN captures; no database rerun by this reviewer.",
    "fresh_dependency_hashes_for_review_context_only": {
        path: sha(REPO / path) for path in [
            "packages/spine/api/console_api.py", "packages/spine/approval_lock.py",
            "packages/spine/notify/approval_review.py", "packages/spine/tests/db_util.py",
        ]
    },
}
(HERE / "review-two-verification.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
