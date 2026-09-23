"""Prepare a numbering-only exchange overlay; never apply it to the repository."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PARENTS = {
    "exchange/r3-receipt-engagement-2026-09-15/v2/source-manifest.json":
        "8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57",
    "exchange/correction-staging-receipt-2026-09-15/source-manifest.json":
        "6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd",
    "exchange/dispatch-recovery-implementation-2026-09-15/source-manifest.json":
        "7b42a43a07849c2b615136a21bf7278c9830259f9ca036c6aa31339f056d1291",
}
CHECKPOINT = "exchange/correction-issuance-workflow-2026-09-15/storage-checkpoint-20"
RENAMES = {
    "db/migrations/0125_the_switch_names_its_actual_episode.sql":
        "db/migrations/0126_the_switch_names_its_actual_episode.sql",
    "db/migrations/0126_committed_cards_keep_their_holds.sql":
        "db/migrations/0127_committed_cards_keep_their_holds.sql",
    "db/migrations/0127_correction_snapshot_origin.sql":
        "db/migrations/0128_correction_snapshot_origin.sql",
    "db/migrations/0128_fold_outcomes_keep_their_actual_source.sql":
        "db/migrations/0129_fold_outcomes_keep_their_actual_source.sql",
    "db/migrations/0129_correction_operations_keep_their_input.sql":
        "db/migrations/0130_correction_operations_keep_their_input.sql",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verified(path, expected):
    data = (ROOT / path).read_bytes()
    assert digest(data) == expected, path
    return data


selected = {}
inputs = {}
for manifest_path, expected in PARENTS.items():
    manifest = json.loads(verified(manifest_path, expected))
    inputs[manifest_path] = expected
    own = set(manifest["own_targets"])
    for target, entry in manifest["files"].items():
        path, sha = entry["candidate_path"], entry["candidate_sha256"]
        verified(path, sha)
        inputs[path] = sha
        if target in selected and target not in own:
            assert selected[target][1] == sha, (manifest_path, target)
        else:
            selected[target] = (path, sha)

checkpoint_hashes_path = CHECKPOINT + "/source-hashes.json"
checkpoint_hashes = json.loads((ROOT / checkpoint_hashes_path).read_text())
inputs[checkpoint_hashes_path] = digest((ROOT / checkpoint_hashes_path).read_bytes())
for name, sha in checkpoint_hashes.items():
    path = CHECKPOINT + "/" + name
    verified(path, sha)
    inputs[path] = sha
    if name.startswith("files/"):
        target = name.removeprefix("files/")
        assert target not in selected, target
        selected[target] = (path, sha)

opening = "db/migrations/0125_the_review_opening_stays_private.sql"
opening_data = (ROOT / opening).read_bytes()
assert "VALUES ('0125'," in opening_data.decode()
assert not (ROOT / "db/migrations/0124_the_review_opening_stays_private.sql").exists()
assert opening not in selected
selected[opening] = (opening, digest(opening_data))
inputs[opening] = digest(opening_data)

patch = []
files = {}
changed = []
for old_target, (path, sha) in sorted(selected.items()):
    original = verified(path, sha).decode()
    target = RENAMES.get(old_target, old_target)
    replacements = []
    if old_target in RENAMES:
        old_version, new_version = Path(old_target).name[:4], Path(target).name[:4]
        replacements.append(("VALUES ('" + old_version + "',", "VALUES ('" + new_version + "',", 1))
        if old_version == "0125":
            replacements.append(("-- 0125", "-- 0126", 1))
        if old_version == "0129":
            replacements.append(("-- 0128 atomically", "-- 0129 atomically", 1))
    elif target == "packages/spine/tests/test_approval_review.py":
        replacements.append(("WHERE version='0124'", "WHERE version='0125'", 1))
    elif target == "packages/spine/tests/test_terminal_holds.py":
        replacements.append(("0126_committed_cards_keep_their_holds.sql",
                             "0127_committed_cards_keep_their_holds.sql", 1))
    candidate = original
    for before, after, count in replacements:
        assert candidate.count(before) == count, (old_target, before)
        candidate = candidate.replace(before, after)
    if replacements:
        resolved = OUT / "files" / target
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(candidate)
        candidate_path = str(resolved.relative_to(ROOT))
        changed.append(target)
        patch.extend(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True),
                                         fromfile="a/" + old_target, tofile="b/" + target))
    else:
        candidate_path = path
    if target.endswith(".py"):
        ast.parse(candidate, filename=target)
    assert target not in files, target
    files[target] = {
        "candidate_path": candidate_path,
        "candidate_sha256": digest(candidate.encode()),
        "selected_source_path": path,
        "selected_source_sha256": sha,
        "previous_target": old_target,
        "exact_replacements": replacements,
    }

assert len(files) == 67, len(files)
migrations = sorted(t for t in files if t.startswith("db/migrations/"))
assert [Path(t).name[:4] for t in migrations] == [f"{i:04}" for i in range(125, 131)]
assert len(changed) == 7, changed
for path, sha in inputs.items():
    verified(path, sha)
(OUT / "numbering-only.patch").write_text("".join(patch))
manifest = {
    "status": "Exchange-only numbering overlay; awaiting actual main 0124; not installation, integration or landing qualification",
    "inputs": inputs,
    "files": files,
    "own_targets": changed,
    "required_predecessor": "The actual P0-owned 0124 after it lands on main; not read or supplied here",
    "next_allocated_migration": "0131 report-origin foundation; not included until its candidate is ready",
    "known_refusals": "Frozen dispatch recovery reviews remain REFUSED; v2 cures are separate unfinished work",
    "unreviewed_component": "Correction operation storage-checkpoint-20 remains component evidence pending independent review",
    "patch_sha256": digest((OUT / "numbering-only.patch").read_bytes()),
    "composition_script_sha256": digest(Path(__file__).read_bytes()),
}
(OUT / "source-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps({"selected_targets": len(files), "numbering_changed_targets": changed,
                  "migrations": migrations, "input_hashes_preserved": len(inputs),
                  "manifest_sha256": digest((OUT / "source-manifest.json").read_bytes()),
                  "patch_sha256": manifest["patch_sha256"]}, indent=2))
