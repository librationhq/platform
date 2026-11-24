"""Prepare one inactive Mac packet from local protected objects and approved release files."""

import argparse
import base64
from compression import zstd
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import types

from apply import CONFIG, RUNNER_ARCHIVE, copy_verified, digest, encoded, file_digest, make_manifest, ordinary, require, tree


PYTHON_ARCHIVE = "167ad04069d3c43f087d995336e36b879ec2ad8dfcf99112c034350240d9ecdb"
GIT = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
       "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
HOST = "libexec/host-v1"
BRIDGE_FILES = {
    "run": ("runtime", "road/runner/host-job/run"),
    "road/runner/host-job/bridge.py": ("runtime", "road/runner/host-job/bridge.py"),
    "road/runner/host-job/evidence.py": ("runtime", "road/runner/host-job/evidence.py"),
    "road/runner/job_input.py": ("input", "road/runner/job_input.py"),
    "road/scan.py": ("input", "road/scan.py"),
    "road/tier.py": ("input", "road/tier.py"),
    "road/path_map.toml": ("input", "road/path_map.toml"),
    "tools/runner_shadow.py": ("comparison", "tools/runner_shadow.py"),
}
SOURCE_KEYS = {"stage", "input", "service", "runtime", "product", "comparison", "installer"}
ROOT_BYTES = 8 * 1024**3
KIT_LIMIT = 16 * 1024**2
KIT_PATHS = set(BRIDGE_FILES.values()) | {
    ("stage", "road/runner/stage-macos.sh"),
    ("service", "road/runner/service/prepare.py"),
    ("service", "road/runner/service/runner-service.pl"),
    ("product", "road/runner/guest-image/artifact_metadata.py"),
    ("image", "road/runner/guest-image/selection.json"),
    *(("installer", f"road/runner/device-install/{name}") for name in ("apply.py", "prepare.py", "register.sh")),
}


def git(repo, *args):
    return subprocess.check_output(["/usr/bin/git", "-C", repo, *args], env=GIT, timeout=30,
                                   stderr=subprocess.DEVNULL)


def read_json(path, limit=16 * 1024**2):
    with ordinary(path, limit) as (source, _):
        raw = source.read(limit + 1)
    require(len(raw) <= limit, "input metadata exceeds its bound")
    return json.loads(raw)


def approved_plan(repo, plan):
    keys = {"protected_head", "sources", "runner_uid", "launcher_sha256", "image", "bridge_sha256"}
    require(set(plan) == keys and set(plan["sources"]) == SOURCE_KEYS and
            type(plan["runner_uid"]) is int and plan["runner_uid"] >= 501 and
            all(digest(plan[key]) for key in ("launcher_sha256", "bridge_sha256")), "invalid installation selection")
    image = plan["image"]
    require(set(image) == {"head_sha", "run_id", "run_attempt", "inner_sha256"} and
            digest(image["inner_sha256"]) and all(type(image[key]) is int and image[key] > 0
                                                  for key in ("run_id", "run_attempt")), "invalid image selection")
    refs = [plan["protected_head"], image["head_sha"], *plan["sources"].values()]
    require(all(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{40}", value) for value in refs),
            "expected full protected revision IDs")
    for ref in refs:
        require(git(repo, "rev-parse", f"{ref}^{{commit}}").decode().strip() == ref,
                "not an exact commit ID")
        git(repo, "merge-base", "--is-ancestor", ref, plan["protected_head"])
    for role in ("input", "runtime", "product"):
        git(repo, "merge-base", "--is-ancestor", plan["sources"][role], image["head_sha"])


def trusted_module(name, raw):
    result = types.ModuleType(name)
    exec(compile(raw, name, "exec"), result.__dict__)
    return result


def unpack(path, output, prefix=None):
    with tarfile.open(path, "r:gz") as archive:
        members = archive.getmembers()
        require(0 < len(members) <= 22000 and sum(entry.size for entry in members) <= 1024**3,
                "release archive inventory exceeds its bound")
        names = set()
        for member in members:
            # The data filter verifies each link during extraction.
            name = member.name.removeprefix("./").rstrip("/")
            if name in {"", "."} and member.isdir() and prefix is None:
                continue
            require(name and not name.startswith("/") and all(part not in {"", ".", ".."} for part in name.split("/"))
                    and not any(ord(char) < 32 or ord(char) == 127 for char in name) and
                    name.casefold() not in names and (prefix is None or name == prefix or name.startswith(prefix + "/"))
                    and (member.isfile() or member.isdir() or member.issym()), "unexpected vendor archive entry")
            names.add(name.casefold())
        output.mkdir(mode=0o700)
        archive.extractall(output, members=members, filter="data")


def restore_root(compressed, output, expected, size):
    require(digest(expected) and type(size) is int and 0 < size <= ROOT_BYTES, "invalid raw root bounds")
    sha = hashlib.sha256()
    with ordinary(compressed, 3 * 1024**3) as (data, _), zstd.open(data, "rb") as decoded, output.open("xb") as target:
        remaining = size
        while remaining:
            chunk = decoded.read(min(remaining, 1024 * 1024))
            require(chunk, "raw root is shorter than its approved bounds")
            remaining -= len(chunk)
            sha.update(chunk)
            if chunk.count(0) == len(chunk):
                target.seek(len(chunk), os.SEEK_CUR)
            else:
                target.write(chunk)
        target.truncate()
        require(not decoded.read(1) and sha.hexdigest() == expected, "raw root size or digest differs")


def acquire_image(metadata, accepted, delivery, work, selection):
    work.mkdir()
    with ordinary(delivery / "provision.json", 1024**2) as (source, _):
        provision_bytes = source.read(1024**2 + 1)
    require(hashlib.sha256(provision_bytes).hexdigest() == accepted["inner_sha256"], "delivered provision digest differs")
    (work / "provision.json").write_bytes(provision_bytes)
    provision = json.loads(provision_bytes)
    require(provision["selection_sha256"] == hashlib.sha256(selection).hexdigest(), "protected image selection differs")
    copy_verified(delivery / "build.json", work / "build.json", provision["build_sha256"], 8 * 1024**2)
    build = read_json(work / "build.json", 8 * 1024**2)
    require(set(build["transfer"]) == metadata.PAYLOADS, "unexpected guest payload names")
    for path in metadata.PAYLOADS:
        copy_verified(delivery / path, work / path, build["transfer"][path], 3 * 1024**3)
    metadata.verify_files(work, accepted)
    return build


def project(repo, plan, run, artifact_list):
    approved_plan(repo, plan)
    image = plan["image"]
    refs = {**plan["sources"], "image": image["head_sha"]}
    blobs = {path: git(repo, "show", f"{refs[role]}:{path}") for role, path in sorted(KIT_PATHS)}
    metadata = trusted_module("artifact-metadata", blobs["road/runner/guest-image/artifact_metadata.py"])
    accepted = metadata.receipt(image["run_id"], image["run_attempt"], image["head_sha"], run, artifact_list)
    require(image["inner_sha256"] == accepted["inner_sha256"], "approved inner image manifest differs")
    return {"schema": "libration-device-kit-v1", "plan": plan, "receipt": accepted,
            "blobs": {path: base64.b64encode(raw).decode("ascii") for path, raw in blobs.items()}}


def load_kit(folder, pin):
    with ordinary(folder / "kit.json", KIT_LIMIT) as (source, _):
        raw = source.read(KIT_LIMIT + 1)
    require(digest(pin) and len(raw) <= KIT_LIMIT and hashlib.sha256(raw).hexdigest() == pin,
            "protected source kit digest differs")
    kit = json.loads(raw)
    require(kit["schema"] == "libration-device-kit-v1" and set(kit["blobs"]) == {path for _, path in KIT_PATHS},
            "unexpected source kit inventory")
    receipt = kit["receipt"]
    require(all(receipt[key] == value for key, value in kit["plan"]["image"].items()) and
            type(receipt["artifact_id"]) is int and receipt["artifact_id"] > 0,
            "source kit receipt differs from the approved attempt")
    blobs = {name: base64.b64decode(data, validate=True) for name, data in kit["blobs"].items()}
    for name in ("apply.py", "prepare.py"):
        script = Path(__file__).with_name(name).absolute()
        with ordinary(script, KIT_LIMIT) as (source, _):
            require(source.read(KIT_LIMIT + 1) == blobs[f"road/runner/device-install/{name}"],
                    "physical consumer script differs from the sealed source kit")
    return kit["plan"], receipt, blobs


def prepare(args, folder, plan, accepted, blobs):
    trusted_service = trusted_module("prepare-service", blobs["road/runner/service/prepare.py"])
    image_metadata = trusted_module("artifact-metadata", blobs["road/runner/guest-image/artifact_metadata.py"])
    work = folder / "scratch"
    packet = folder / "bundle"
    stage = packet / "stage"
    payload = packet / "payload"
    host = payload / HOST
    stage.mkdir(parents=True)
    work.mkdir()
    (stage / "stage-macos.sh").write_bytes(blobs["road/runner/stage-macos.sh"])
    scripts = {}
    for name in ("apply.py", "register.sh"):
        value = blobs[f"road/runner/device-install/{name}"]
        (packet / name).write_bytes(value)
        scripts[name] = hashlib.sha256(value).hexdigest()
    copy_verified(args.runner_archive, stage / "release.tar.gz", RUNNER_ARCHIVE, 512 * 1024**2)
    copy_verified(args.python_archive, work / "python.tar.gz", PYTHON_ARCHIVE, 64 * 1024**2)
    (payload / "state").mkdir(parents=True)
    guard = blobs["road/runner/service/runner-service.pl"]
    (payload / "runner-service.pl").write_bytes(guard)
    trusted_service.make_inventory(stage / "release.tar.gz", plan["launcher_sha256"], hashlib.sha256(guard).hexdigest(),
                                   payload / "expected.json")
    trusted_service.plists(work / "plists")
    for plist in ("launch-agent.plist", "launch-daemon.plist"):
        (work / "plists" / plist).rename(payload / plist)
    app = payload / "app"
    app.mkdir()
    subprocess.run(["/usr/bin/bsdtar", "-xf", stage / "release.tar.gz", "-C", app, "--no-same-owner",
                    "--no-same-permissions", "--no-acls", "--no-xattrs", "--no-fflags", "--no-mac-metadata"],
                   check=True, timeout=180, env={"LC_ALL": "C"})
    actual = {name: [item[0], item[-1]] if item[0] != "directory" else [item[0]] for name, item in tree(app).items()}
    require(actual == read_json(payload / "expected.json", 2 * 1024**2)["app"],
            "extracted runner differs from the reviewed service inventory")
    copy_verified(args.launcher, payload / "libration-job-vm", plan["launcher_sha256"])
    (payload / "libration-job-vm").chmod(0o755)
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", payload / "libration-job-vm"], check=True, timeout=30,
                   env={"LC_ALL": "C"})
    unpack(work / "python.tar.gz", work / "runtime", "python")
    host.parent.mkdir()
    (work / "runtime/python").rename(host)
    with ordinary(host / "bin/python3.14"):
        require(os.access(host / "bin/python3.14", os.X_OK), "private Python executable is missing")
    require((host / "lib/python3.14/os.py").is_file(), "private Python standard library is missing")
    for relative, (_, path) in BRIDGE_FILES.items():
        destination = host / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as output:
            output.write(blobs[path])
    require(hashlib.sha256((host / "run").read_bytes()).hexdigest() == plan["bridge_sha256"],
            "protected bridge bytes differ from the approved bootstrap digest")
    (host / "run").chmod(0o755)
    selection = blobs["road/runner/guest-image/selection.json"]
    require(json.loads(selection)["workload_revision"] == plan["sources"]["runtime"],
            "guest image was prepared from a different runtime revision")
    build = acquire_image(image_metadata, accepted, args.image, work / "image", selection)
    assets = host / "assets"
    assets.mkdir()
    require(set(build["assets"]) == {"kernel.img", "initrd.img", "root.raw"} and
            build["uncompressed_root_bytes"] == ROOT_BYTES, "unexpected native guest disk layout")
    for filename in ("kernel.img", "initrd.img"):
        require(build["assets"][filename] == build["transfer"][filename], "uncompressed asset pin differs")
        (work / "image" / filename).rename(assets / filename)
    restore_root(work / "image/root.raw.zst", assets / "root.raw", build["assets"]["root.raw"], ROOT_BYTES)
    files = {}
    for path in (*BRIDGE_FILES, "bin/python3.14"):
        with ordinary(host / path) as (source, _):
            files[path] = file_digest(source)
    data = encoded({"schema": "libration-host-v1", "runner_uid": plan["runner_uid"], "files": files,
                    "assets": build["assets"], "launcher_sha256": plan["launcher_sha256"],
                    "python_archive_sha256": PYTHON_ARCHIVE})
    path = payload / CONFIG
    with path.open("xb") as output:
        output.write(data)
    config_sha = hashlib.sha256(data).hexdigest()
    scripts["stage/stage-macos.sh"] = hashlib.sha256((stage / "stage-macos.sh").read_bytes()).hexdigest()
    pin = make_manifest(packet, {**plan, "image": accepted, "config_sha256": config_sha, "scripts": scripts,
                                "runner_archive_sha256": RUNNER_ARCHIVE, "python_archive_sha256": PYTHON_ARCHIVE})
    return pin, scripts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    projection = commands.add_parser("project")
    for name in ("repo", "plan", "run_metadata", "artifact_listing", "output"):
        projection.add_argument(name, type=Path)
    assembly = commands.add_parser("assemble")
    assembly.add_argument("kit", type=Path)
    assembly.add_argument("kit_sha256")
    for name in ("runner_archive", "python_archive", "launcher", "image", "output"):
        assembly.add_argument(name, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        require(os.geteuid() != 0 and sys.version_info[:2] == (3, 14), "requires unprivileged Python 3.14")
        for key, path in vars(args).items():
            if isinstance(path, Path):
                setattr(args, key, path.absolute())
        require(not os.path.lexists(args.output), "output already exists")
        with tempfile.TemporaryDirectory(prefix="device-prepare-", dir=args.output.parent) as temporary:
            prepared = Path(temporary)
            if args.command == "project":
                kit = project(args.repo, read_json(args.plan, 16384), read_json(args.run_metadata),
                              read_json(args.artifact_listing))
                delivery = prepared / "kit"
                delivery.mkdir(mode=0o700)
                raw = encoded(kit)
                require(len(raw) <= KIT_LIMIT, "protected source kit exceeds its bound")
                (delivery / "kit.json").write_bytes(raw)
                pin = hashlib.sha256(raw).hexdigest()
                scripts = {}
                for name in ("prepare.py", "apply.py"):
                    script = base64.b64decode(kit["blobs"][f"road/runner/device-install/{name}"], validate=True)
                    (delivery / name).write_bytes(script)
                    scripts[name] = hashlib.sha256(script).hexdigest()
                label = "protected source kit"
            else:
                pin, scripts = prepare(args, prepared, *load_kit(args.kit, args.kit_sha256))
                delivery = prepared / "bundle"
                label = "offline bundle manifest"
            require(not os.path.lexists(args.output), "output appeared during preparation")
            delivery.rename(args.output)
        print(f"{label} SHA-256 {pin}")
        for name, checksum in scripts.items():
            print(f"{name} SHA-256 {checksum}")
    except (OSError, ValueError, TypeError, KeyError, tarfile.TarError, zstd.ZstdError, subprocess.SubprocessError):
        parser.exit(1, f"device {args.command} refused an absent or mismatched protected input; no output was published\n")


if __name__ == "__main__":
    main()
