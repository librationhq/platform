"""Build a reviewable patch; never apply it to product files."""
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
entries = {}
chunks = []
for candidate in sorted((HERE / "files").rglob("*.py")):
    name = candidate.relative_to(HERE / "files").as_posix()
    source = ROOT / name
    before = source.read_bytes() if source.exists() else b""
    after = candidate.read_bytes()
    entries[name] = {
        "source_sha256": hashlib.sha256(before).hexdigest() if source.exists() else None,
        "candidate_sha256": hashlib.sha256(after).hexdigest(),
    }
    chunks.append(f"diff --git a/{name} b/{name}\n")
    if not source.exists():
        chunks.append("new file mode 100644\n")
    chunks.extend(difflib.unified_diff(
        before.decode().splitlines(keepends=True), after.decode().splitlines(keepends=True),
        fromfile=f"a/{name}" if source.exists() else "/dev/null", tofile=f"b/{name}"))
patch = "".join(chunks).encode()
(HERE / "candidate.patch").write_bytes(patch)
(HERE / "source-manifest.json").write_text(json.dumps({
    "files": entries, "patch_sha256": hashlib.sha256(patch).hexdigest(),
}, indent=2) + "\n")
print(json.dumps({"targets": len(entries), "patch_sha256": hashlib.sha256(patch).hexdigest()}))
