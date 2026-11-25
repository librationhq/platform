"""Prepare inert macOS service artifacts from the pinned runner release."""

import argparse
import hashlib
import json
import os
import plistlib
import posixpath
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile


INSTALL = "/Library/Application Support/LibrationRunner"
RELEASE_SHA = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"
LABEL = "org.libration.platform-runner"


def archive_inventory(archive):
    entries = {}
    with tarfile.open(fileobj=archive, mode="r:gz") as tar:
        for member in tar:
            path = PurePosixPath(member.name)
            if path == PurePosixPath(".") and member.isdir():
                continue
            name = path.as_posix()
            if (not path.parts or path.is_absolute() or ".." in path.parts or any(ord(c) < 32 for c in name) or
                    path.parts[0] in {".env", ".path", ".runner", ".credentials", ".credentials_rsaparams",
                                      ".runner_migrated", ".credentials_migrated", ".service", "_work", "_diag", "_tmp"}
                    or name in entries):
                raise ValueError("unexpected runner archive path")
            if member.isdir():
                entries[name] = ["directory"]
            elif member.isfile():
                with tar.extractfile(member) as file:
                    entries[name] = ["file", hashlib.file_digest(file, "sha256").hexdigest()]
            elif member.issym():
                target = member.linkname
                pointed_at = posixpath.normpath(posixpath.join(path.parent.as_posix(), target))
                if (not target or target.startswith("/") or pointed_at == ".." or
                        pointed_at.startswith("../") or any(ord(c) < 32 for c in target)):
                    raise ValueError("unsafe runner archive symlink")
                entries[name] = ["symlink", target]
            else:
                raise ValueError("unexpected runner archive entry type")
    for name in list(entries):
        for parent in PurePosixPath(name).parents:
            if parent != PurePosixPath(".") and entries.setdefault(parent.as_posix(), ["directory"]) != ["directory"]:
                raise ValueError("runner archive path traverses a non-directory")
    if len({name.casefold() for name in entries}) != len(entries):
        raise ValueError("case-colliding runner archive entries")
    if any(entries.get(name, [""])[0] != "file" for name in (
        "config.sh", "bin/Runner.Listener", "bin/Runner.Worker", "bin/RunnerService.js", "externals/node24/bin/node",
    )):
        raise ValueError("pinned archive is missing service files")
    return entries


def make_inventory(archive, launcher_digest, guard_digest, output):
    if not all(re.fullmatch(r"[0-9a-f]{64}", pin) for pin in (launcher_digest, guard_digest)):
        raise ValueError("expected approved launcher and guard SHA-256 digests")
    with archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != RELEASE_SHA:
            raise ValueError("official runner archive SHA-256 differs")
        source.seek(0)
        entries = archive_inventory(source)
    plan = {"archive_sha256": RELEASE_SHA, "launcher_sha256": launcher_digest, "guard_sha256": guard_digest,
            "app": entries}
    with output.open("x", encoding="ascii") as file:
        json.dump(plan, file, sort_keys=True, indent=2, ensure_ascii=True)
        file.write("\n")


def plists(output):
    output.mkdir(mode=0o700)
    spec = {
        "Label": LABEL,
        "ProgramArguments": ["/usr/bin/env", "-i", "/usr/bin/perl", f"{INSTALL}/runner-service.pl", "listen"],
        "RunAtLoad": True,
        "KeepAlive": {"SuccessfulExit": False},
        "ThrottleInterval": 30,
        "ExitTimeOut": 45,
        "Umask": 0o077,
    }
    for file, value in (("launch-agent.plist", spec), ("launch-daemon.plist", {**spec, "UserName": "libration-ci"})):
        path = output / file
        with path.open("xb") as data:
            plistlib.dump(value, data)
        subprocess.run(["/usr/bin/plutil", "-lint", path], check=True)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    plist_command = commands.add_parser("plists")
    plist_command.add_argument("output", type=Path)
    inventory_command = commands.add_parser("inventory")
    inventory_command.add_argument("archive", type=Path)
    inventory_command.add_argument("launcher_sha256")
    inventory_command.add_argument("guard_sha256")
    inventory_command.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "plists":
            plists(args.output)
        else:
            make_inventory(args.archive, args.launcher_sha256, args.guard_sha256, args.output)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"runner-service prepare: {error}\n")


if __name__ == "__main__":
    main()
