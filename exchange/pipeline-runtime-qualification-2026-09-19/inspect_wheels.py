"""Inspect the finite staged archives without importing their packages."""
import base64
import csv
from email.parser import BytesParser
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
from zipfile import ZipFile

PACKET = Path(__file__).resolve().parent
SCRATCH = Path(PACKET.joinpath("SCRATCH.txt").read_text().strip())
EXPECTED = {
    "fastapi-0.141.1-py3-none-any.whl",
    "pydantic-2.13.5-py3-none-any.whl",
    "pydantic_core-2.46.5-cp312-cp312-macosx_11_0_arm64.whl",
    "annotated_types-0.8.0-py3-none-any.whl",
    "typing_extensions-4.16.0-py3-none-any.whl",
    "typing_inspection-0.4.4-py3-none-any.whl",
}


def inspect(path):
    result = {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "bytes": path.stat().st_size, "unsafe_paths": [], "symlinks": [],
              "special_files": [], "startup_hooks": [], "bytecode": [],
              "entry_points": [], "native_files": [], "unhashed_members": [],
              "record_verified": 0}
    with ZipFile(path) as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate archive member")
        files = {i.filename: i for i in infos if not i.is_dir()}
        for item in infos:
            name = item.filename
            parts = PurePosixPath(name).parts
            if name.startswith("/") or ".." in parts or "\\" in name:
                result["unsafe_paths"].append(name)
            mode = item.external_attr >> 16
            if stat.S_ISLNK(mode):
                result["symlinks"].append(name)
            if stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR):
                result["special_files"].append(name)
            if name.endswith(".pth") or PurePosixPath(name).name in ("sitecustomize.py", "usercustomize.py"):
                result["startup_hooks"].append(name)
            if name.endswith((".pyc", ".pyo")):
                result["bytecode"].append(name)
            if name.endswith(".dist-info/entry_points.txt"):
                result["entry_points"].append({"path": name, "text": archive.read(name).decode()})
            if name.endswith((".so", ".dylib", ".dll", ".pyd")):
                data = archive.read(name)
                result["native_files"].append({"path": name, "bytes": len(data),
                                               "sha256": hashlib.sha256(data).hexdigest()})
        records = [n for n in files if n.endswith(".dist-info/RECORD")]
        metadata = [n for n in files if n.endswith(".dist-info/METADATA")]
        wheels = [n for n in files if n.endswith(".dist-info/WHEEL")]
        if not (len(records) == len(metadata) == len(wheels) == 1):
            raise ValueError("Unexpected wheel metadata cardinality")
        rows = list(csv.reader(io.StringIO(archive.read(records[0]).decode())))
        if len(rows) != len({row[0] for row in rows}):
            raise ValueError("Duplicate RECORD member")
        if set(row[0] for row in rows) != set(files):
            raise ValueError("RECORD/archive member disagreement")
        for name, encoded, size in rows:
            data = archive.read(name)
            if not encoded:
                if name != records[0] or size:
                    raise ValueError("Unexpected unhashed member")
                result["unhashed_members"].append(name)
                continue
            algorithm, digest = encoded.split("=", 1)
            if algorithm != "sha256":
                raise ValueError("Unexpected RECORD digest algorithm")
            actual = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
            if actual != digest or len(data) != int(size):
                raise ValueError("RECORD digest/size mismatch")
            result["record_verified"] += 1
        meta = BytesParser().parsebytes(archive.read(metadata[0]))
        result.update(name=meta["Name"], version=meta["Version"],
                      requires_python=meta["Requires-Python"],
                      requires_dist=meta.get_all("Requires-Dist", []),
                      wheel=archive.read(wheels[0]).decode(), files=len(files))
    return result


paths = sorted(SCRATCH.joinpath("wheels").glob("*.whl"))
if {p.name for p in paths} != EXPECTED:
    raise ValueError("Finite wheel inventory changed")
results = [inspect(path) for path in paths]
PACKET.joinpath("WHEEL-INSPECTION.json").write_text(json.dumps(results, indent=2) + "\n")
for item in results:
    print(json.dumps(item))
if any(item[key] for item in results for key in
       ("unsafe_paths", "symlinks", "special_files", "startup_hooks", "bytecode", "entry_points")):
    raise SystemExit("Archive requires further review")
