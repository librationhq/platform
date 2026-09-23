"""Independent finite overlay preparation; no live candidate/source mutation."""
import hashlib, json, pathlib, shutil, subprocess, tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[2]
root = pathlib.Path(tempfile.mkdtemp(prefix="libration-d10-review-two-", dir="/private/tmp"))
paths = [
    "A43_PANEL_SENTENCES.md", "A44_PANEL_SENTENCES_2.md",
    "design/console/DESIGN.md", "design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html",
    ".github/workflows/ai-code-gates.yml",
    "packages/spine/tests/test_console_panel_sentences.py",
    "web/src/console/ConsoleShell.test.tsx",
]
paths += ["web/src/console/" + name for name in (
    "CaseRoom.tsx", "ConsoleShell.tsx", "Entry.tsx", "Ledger.tsx", "Storm.tsx",
    "Dispatch.tsx", "Holds.tsx", "Escalations.tsx", "Quarantine.tsx")]
for relative in paths:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((REPO / relative).read_bytes())
for patch, expected in (
    (HERE / "candidate.patch", "8f3a3a1b22ef6a47945914a71d35bd5b7221aa80336b35c844a1e034efa56082"),
    (HERE.parent / "product-cure.patch", "961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a"),
):
    assert hashlib.sha256(patch.read_bytes()).hexdigest() == expected
    for command in (["git", "apply", "--check", str(patch)], ["git", "apply", str(patch)]):
        subprocess.run(command, cwd=root, check=True)
for e in json.loads((root / "design/console/COPY_CATALOG.json").read_text())["entries"]:
    assert hashlib.sha256((root / "web/src/console" / e["surface"]).read_bytes()).hexdigest() == e["source_sha256"]
(root / "web/node_modules").mkdir(exist_ok=True)
shutil.copyfile(HERE / "review-two-probe.py", root / "review-two-probe.py")
record = {"root": str(root), "copied_public_paths": paths,
          "scope": "Finite source overlay only; no protected tree or credentials copied.",
          "candidate_sha256": "8f3a3a1b22ef6a47945914a71d35bd5b7221aa80336b35c844a1e034efa56082"}
(HERE / "review-two-overlay.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
