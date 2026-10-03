#!/usr/bin/env python3
"""Acquire only the exact public build inputs; never install or build."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: fetch.py NEW_ARTIFACT_DIRECTORY")
    lock = json.loads(Path(__file__).with_name("LOCK.json").read_text("utf-8"))
    dest = Path(sys.argv[1])
    dest.mkdir(mode=0o700, exist_ok=False)
    (dest / "apks").mkdir(mode=0o700)
    (dest / "keys").mkdir(mode=0o700)
    rows = [("apks/" + p["filename"], p) for p in lock["packages"]]
    rows.append(("keys/" + lock["signing_key"]["filename"], lock["signing_key"]))
    checks = []
    for relative, row in rows:
        request = urllib.request.Request(row["url"], headers={"User-Agent": "Libration-fixed-public-artifact-fetch/1"})
        with urllib.request.urlopen(request, timeout=60) as response:
            if response.status != 200 or not response.geturl().startswith("https://"):
                raise SystemExit("ARTIFACT_RESPONSE_REFUSED")
            content = response.read(row["bytes"] + 1)
        if len(content) != row["bytes"] or hashlib.sha256(content).hexdigest() != row["sha256"]:
            raise SystemExit("ARTIFACT_BYTES_REFUSED")
        with (dest / relative).open("xb") as stream:
            stream.write(content)
        checks.append(row["sha256"] + "  " + relative)
    (dest / "SHA256SUMS").write_text("\n".join(checks) + "\n", encoding="ascii")
    print("EXACT_ARTIFACT_SET_ACQUIRED; SIGNATURE_CHECK_AND_CONSTRUCTION_NOT_PERFORMED")


if __name__ == "__main__":
    main()
