"""Independently reconstruct only the combined candidate's finite public files."""
import hashlib, json, pathlib, re, shutil, subprocess, tempfile

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
REPO = BASE.parents[1]
bundle = BASE / "evidence-candidate"
verification = json.loads((bundle / "verification.json").read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(HERE / "cure.patch") == "b1e035e1937a2ec48bba5e0276bf9200023c343cc7090b68c2b2ceae30495c83"
assert sha(bundle / "candidate.patch") == verification["patch_sha256"] == "3aa43154130e874fc1f0d066bd09f09fe79dc847337c0974de593d19bd4de8cb"
for path, digest in verification["inputs"].items():
    assert sha(BASE / path) == digest
assert sha(bundle / "guard-output.txt") == verification["guard"]["capture_sha256"]
for path, binding in verification["targets"].items():
    assert sha(bundle / "files" / path) == binding["candidate_sha256"]
    original = REPO / path
    assert (sha(original) if original.exists() else None) == binding["source_sha256"]

root = pathlib.Path(tempfile.mkdtemp(prefix="libration-d10-v3-review-two-", dir="/private/tmp"))
paths = set(verification["targets"])
paths.update({"web/src/console/ConsoleShell.test.tsx", "design/console/DESIGN.md",
              "design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html"})
paths.update("web/src/console/" + name for name in (
    "CaseRoom.tsx", "ConsoleShell.tsx", "Entry.tsx", "Ledger.tsx", "Storm.tsx",
    "Dispatch.tsx", "Holds.tsx", "Escalations.tsx", "Quarantine.tsx"))
for relative in sorted(paths):
    original, target = REPO / relative, root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if original.exists(): target.write_bytes(original.read_bytes())
for patch in [bundle / "candidate.patch", BASE / "product-cure.patch"]:
    for flags in [["--check"], []]:
        subprocess.run(["git", "apply", *flags, str(patch)], cwd=root, check=True)
for relative, binding in verification["targets"].items():
    assert sha(root / relative) == binding["candidate_sha256"]

old = json.loads((BASE / "v2/COPY_CATALOG.json").read_text())
new = json.loads((root / "design/console/COPY_CATALOG.json").read_text())
assert old["version"] == new["version"]
assert len(old["entries"]) == len(new["entries"]) == 17
digests = {}
for before, after in zip(old["entries"], new["entries"]):
    without = lambda entry: {key: value for key, value in entry.items() if key != "reviews"}
    assert without(before) == without(after)
    assert before["reviews"] == []
    assert after["reviews"] == ([] if after["authority"] == "founder-adopted" else verification["review_references"])
    assert sha(root / "web/src/console" / after["surface"]) == after["source_sha256"]
    digests[after["key"]] = hashlib.sha256(json.dumps(without(after), sort_keys=True,
        separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
assert digests == verification["unchanged_entry_digests"]
for order, reference in zip(["one", "two"], verification["review_references"]):
    original = BASE / f"v2/independent-review-{order}.md"
    copied = root / reference["path"]
    assert copied.read_bytes() == original.read_bytes()
    assert sha(copied) == reference["sha256"]

(root / "web/node_modules/typescript").mkdir(parents=True)
shutil.copyfile(HERE / "review-two-probe.py", root / "review-two-probe.py")
for name in ["console_strings.cjs", "test_console_panel_sentences.py"]:
    shutil.copyfile(BASE / "v2" / name, root / ("v2-" + name))
record = {"root": str(root), "copied_public_paths": sorted(paths),
          "combined_patch_sha256": sha(bundle / "candidate.patch"),
          "cure_sha256": sha(HERE / "cure.patch"),
          "all_eight_target_hashes_reconstructed": True,
          "all_seventeen_entry_digests_and_nonreview_fields_unchanged": True,
          "actual_v2_reports_copied_verbatim": True,
          "references": verification["review_references"],
          "scope": "Read-only reconstruction, no protected files or credential copies; no actual catalog or reference mutation."}
(HERE / "review-two-overlay.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
