"""Prepare a screened input or execute one job from the installed Linux guest."""
import argparse
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import time

if not sys.flags.isolated:
    sys.exit("guest workload requires isolated Python (-I)")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive_input import Refusal, extract, require
from workload import DATABASE, valid_database_reference

UID = GID = 1000
RUN = Path(f"/run/user/{UID}")
SOCKET = RUN / "docker.sock"
DOCKER_HOME = "/var/lib/libration-job"
DOCKER_ROOT = f"{DOCKER_HOME}/docker"
CONFIG = Path("/etc/libration/workload.json")
DATABASE_MANIFEST = Path("/etc/libration/database-manifest.json")
INDEX_TYPES = {"application/vnd.oci.image.index.v1+json",
               "application/vnd.docker.distribution.manifest.list.v2+json"}
MANIFEST_TYPES = {"application/vnd.oci.image.manifest.v1+json",
                  "application/vnd.docker.distribution.manifest.v2+json"}
WORK_PARENT = Path("/srv/libration-workload")
GUEST_DRIVER = "/opt/libration/road/runner/guest-workload/workload.py"
DEPENDENCIES = {"requirements_sha256": "road/requirements.txt", "package_sha256": "web/package.json",
                "package_lock_sha256": "web/package-lock.json"}
MAGIC = b"LIBRATION-VM-1\n"
PAYLOAD_MAGIC = b"LIBRATION-WORKLOAD-1\n"
RESULT_SIZE = 8 * 1024**2
MAX_PAYLOAD = RESULT_SIZE - len(MAGIC) - 5
PHASES = {"suite": 1, "oracle": 2, "vitest": 3}


def capture(command, *, limit, seconds, **kwargs):
    """Collect opaque combined output and the real wait status within one budget."""
    deadline = time.monotonic() + seconds
    data = bytearray()
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          **kwargs) as child:
        try:
            with selectors.DefaultSelector() as watch:
                watch.register(child.stdout, selectors.EVENT_READ)
                while True:
                    require(watch.select(max(0, deadline - time.monotonic())), "guest command timed out")
                    chunk = os.read(child.stdout.fileno(), min(65536, limit - len(data) + 1))
                    if not chunk:
                        break
                    data.extend(chunk)
                    require(len(data) <= limit, "guest command output exceeded its limit")
            return child.wait(timeout=max(0, deadline - time.monotonic())), bytes(data)
        finally:
            if child.poll() is None:
                child.kill()


def receipt(sha, phases):
    require(re.fullmatch(r"[0-9a-f]{40}", sha), "invalid guest checkout SHA")
    payload = bytearray(PAYLOAD_MAGIC + sha.encode("ascii") + b"\n")
    require([name for name, _, _ in phases] in (["suite"], ["oracle", "vitest"]), "invalid guest phase set")
    for name, status, data in phases:
        require((status in (0, 1) and data) or (name == "vitest" and status == 2 and not data),
                "invalid guest phase result")
        payload.extend(struct.pack(">BBI", PHASES[name], status, len(data)))
        payload.extend(data)
    if len(phases) == 2:
        require((phases[0][1] == 1) == (phases[1][1] == 2), "invalid Vitest phase state")
    require(len(payload) <= MAX_PAYLOAD, "guest result exceeded the receipt size")
    return MAGIC + struct.pack(">BI", int(any(status == 1 for _, status, _ in phases)), len(payload)), payload


def write_at(fd, data, offset):
    remaining = memoryview(data)
    while remaining:
        written = os.pwrite(fd, remaining, offset)
        require(written > 0, "guest result disk write failed")
        remaining = remaining[written:]
        offset += written


def block(stack, name, flags):
    fd = os.open(f"/dev/{name}", flags | os.O_NOFOLLOW | os.O_NONBLOCK)
    stack.callback(os.close, fd)
    info = os.fstat(fd)
    require(stat.S_ISBLK(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o077,
            "guest block device does not have root-only access")
    return fd


def read_root_asset(path, maximum):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022
                and info.st_size <= maximum, "guest workload asset is unsafe")
        data = source.read(maximum + 1)
    require(len(data) <= maximum, "guest workload asset exceeds its limit")
    return data


def verify_database_manifest(data, manifest_id, config_id):
    require(f"sha256:{hashlib.sha256(data).hexdigest()}" == manifest_id,
            "sealed database child manifest digest differs")
    child = json.loads(data)
    require(child["schemaVersion"] == 2 and child["config"]["digest"] == config_id,
            "sealed database child manifest does not bind the approved config")


def validate_config(config):
    required = {"workload_image", "database_image", *DEPENDENCIES}
    require(isinstance(config, dict), "guest workload configuration is invalid")
    keys = set(config)
    require(required <= keys <= required | {"database_reference", "database_manifest"} and
            ("database_manifest" not in config or "database_reference" in config),
            "guest workload configuration is invalid")
    for image in ("workload_image", "database_image", "database_manifest"):
        if image in config:
            require(re.fullmatch(r"sha256:[0-9a-f]{64}", config[image]), "guest image ID is invalid")
    reference = config.setdefault("database_reference", DATABASE)
    require(valid_database_reference(reference), "configured database reference is invalid")
    require("@" not in reference or "database_manifest" in config,
            "pinned database index requires an approved ARM64 child manifest")


def load_config(tree):
    config = json.loads(read_root_asset(CONFIG, 4096))
    validate_config(config)
    if "database_manifest" in config:
        verify_database_manifest(read_root_asset(DATABASE_MANIFEST, 65536),
                                 config["database_manifest"], config["database_image"])
    for key, path in DEPENDENCIES.items():
        with (tree / path).open("rb") as source:
            found = hashlib.file_digest(source, "sha256").hexdigest()
        require(found == config[key], "checkout dependencies differ from the baked workload")
    return config


def docker_command(*words):
    return ["/usr/bin/docker", "--host", f"unix://{SOCKET}", *words]


def docker_capture(*words, limit=1024 * 1024, seconds=30):
    env = {"PATH": "/usr/bin:/bin", "HOME": DOCKER_HOME, "XDG_RUNTIME_DIR": str(RUN),
           "DOCKER_CONFIG": "/etc/libration/docker-client", "LC_ALL": "C"}
    return capture(docker_command(*words), limit=limit, seconds=seconds, env=env, cwd="/", user=UID, group=GID,
                   extra_groups=[])


def docker_json(*words):
    code, data = docker_capture(*words)
    require(code == 0, "prepared rootless daemon or required local image is unavailable")
    return json.loads(data)


def verify_daemon(config):
    directory, endpoint = RUN.lstat(), SOCKET.lstat()
    require(stat.S_ISDIR(directory.st_mode) and directory.st_uid == UID and stat.S_IMODE(directory.st_mode) == 0o700
            and stat.S_ISSOCK(endpoint.st_mode) and endpoint.st_uid == UID and endpoint.st_gid == GID
            and not endpoint.st_mode & 0o007, "guest engine socket is unsafe")
    with socket.socket(socket.AF_UNIX) as connection:
        connection.settimeout(5)
        connection.connect(str(SOCKET))
        _, uid, gid = struct.unpack("3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        require((uid, gid) == (UID, GID), "guest engine socket has an unexpected peer")
    info = docker_json("info", "--format", "{{json .}}")
    version = re.match(r"^(\d+)\.(\d+)\.", info["ServerVersion"])
    require(version and tuple(map(int, version.groups())) >= (29, 5) and "name=rootless" in info["SecurityOptions"]
            and info["CgroupVersion"] == "2" and info["CgroupDriver"] == "systemd" and info["OSType"] == "linux"
            and info["Architecture"] in {"arm64", "aarch64"} and info["DockerRootDir"] == DOCKER_ROOT
            and info["Containers"] == 0, "guest engine lacks the required fresh rootless Linux configuration")
    verify_images(config)


def verify_descriptor(image, digest, media_types):
    descriptor = image.get("Descriptor")
    require(isinstance(descriptor, dict) and image["Id"] == descriptor.get("digest") == digest
            and descriptor.get("mediaType") in media_types,
            "prepared database image descriptor differs")


def verify_images(config):
    inspect = ("image", "inspect", "--format", "{{json .}}")
    workload = docker_json(*inspect, config["workload_image"])
    require((workload["Id"], workload["Os"], workload["Architecture"]) ==
            (config["workload_image"], "linux", "arm64"),
            "prepared workload does not match the approved Linux ARM64 image ID")
    reference = config["database_reference"]
    _, _, index = reference.partition("@")
    if index:
        resolved = docker_json(*inspect, reference)
        verify_descriptor(resolved, index, INDEX_TYPES)
        names = (f"pgvector/pgvector@{index}", f"docker.io/pgvector/pgvector@{index}")
        references = resolved.get("RepoDigests")
        require(isinstance(references, list) and any(name in references for name in names),
                "prepared database index is not associated with the approved repository")
    if "database_manifest" in config:
        # Containerd-backed inspect reports target/manifest IDs, not the OCI
        # config ID. load_config verifies the exact child bytes bind that config.
        database = docker_json(*inspect, "--platform", "linux/arm64", reference)
        verify_descriptor(database, config["database_manifest"], MANIFEST_TYPES)
    else:
        database = docker_json(*inspect, reference)
        require(database["Id"] == config["database_image"], "prepared database config ID differs")
    require((database["Os"], database["Architecture"]) == ("linux", "arm64"),
            "prepared database image is not Linux ARM64")


def mutable_copy(source):
    parent = WORK_PARENT.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == 0 and not parent.st_mode & 0o022,
            "guest working directory parent is unsafe")
    work = WORK_PARENT / "work"
    shutil.copytree(source, work)
    for directory, _dirs, names in os.walk(work, topdown=False):
        for name in names:
            os.chown(Path(directory) / name, UID, GID, follow_symlinks=False)
        os.chown(directory, UID, GID, follow_symlinks=False)
    return work


def phases_for(selected, config, work):
    names = ("suite",) if selected["job"] == "suite" else ("oracle", "vitest")
    phases = []
    remaining = MAX_PAYLOAD - len(PAYLOAD_MAGIC) - 41 - len(names) * 6
    for name in names:
        if phases and phases[-1][1] == 1:
            phases.append((name, 2, b""))
            break
        driver = [GUEST_DRIVER, name, "--node-modules", "/opt/libration/node_modules"]
        if name != "vitest":
            driver.extend(("--database-reference", config["database_reference"]))
        if name == "suite":
            driver.extend(("--group", str(selected["group"])))
        code, data = docker_capture(
            "run", "--rm", "--pull=never", "--network=host", "--read-only", "--user=0:0", "--cap-drop=ALL",
            "--security-opt=no-new-privileges=true", "--tmpfs=/tmp:rw,nosuid,nodev", "--workdir=/worktree",
            "--env=CI=true", "--env=HOME=/tmp", "--env=DOCKER_HOST=unix:///var/run/docker.sock",
            "--env=PATH=/usr/local/bin:/usr/bin:/bin", f"--mount=type=bind,src={work},dst=/worktree",
            f"--mount=type=bind,src={SOCKET},dst=/var/run/docker.sock",
            "--entrypoint=/usr/local/bin/python3.14", config["workload_image"], "-I", *driver,
            seconds=1800, limit=remaining)
        require(code in (0, 1) and data, "guest workload did not produce an ordinary test result")
        phases.append((name, code, data))
        remaining -= len(data)
    return phases


def run_guest():
    require(sys.platform == "linux" and os.uname().machine in {"arm64", "aarch64"} and os.geteuid() == 0,
            "installed guest workload requires Linux ARM64 guest root")
    require({path.name for path in Path("/sys/class/net").iterdir()} == {"lo"}, "guest exposed a network interface")
    with ExitStack() as stack:
        block(stack, "vda", os.O_RDONLY)
        input_fd = block(stack, "vdb", os.O_RDONLY)
        result_fd = block(stack, "vdc", os.O_RDWR)
        require(fcntl.ioctl(input_fd, 0x125e, bytes(4)) == struct.pack("=I", 1), "guest input disk is writable")
        require(fcntl.ioctl(result_fd, 0x80081272, bytes(8)) == struct.pack("=Q", RESULT_SIZE)
                and os.pread(result_fd, len(MAGIC), 0) == bytes(len(MAGIC)), "guest result disk is not fresh")
        private = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="libration-", dir="/run")))
        stream = stack.enter_context(os.fdopen(os.dup(input_fd), "rb"))
        selected = extract(stream, private)
        config = load_config(private / "tree")
        verify_daemon(config)
        work = mutable_copy(private / "tree")
        header, data = receipt(selected["sha"], phases_for(selected, config, work))
        write_at(result_fd, data, len(header))
        os.fsync(result_fd)
        write_at(result_fd, header, 0)
        os.fsync(result_fd)


def prepare(input_path, target):
    parent = target.parent.lstat()
    require(stat.S_ISDIR(parent.st_mode) and parent.st_uid == os.geteuid() and stat.S_IMODE(parent.st_mode) == 0o700
            and not os.path.lexists(target), "use a new destination in a private staging directory")
    with tempfile.TemporaryDirectory(prefix=".prepare-", dir=target.parent) as scratch:
        prepared = Path(scratch) / "prepared"
        prepared.mkdir(mode=0o700)
        fd = os.open(input_path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as source:
            require(stat.S_ISREG(os.fstat(source.fileno()).st_mode), "prepare expects a regular fixture archive")
            extract(source, prepared)
        prepared.rename(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run")
    fixture = commands.add_parser("prepare")
    fixture.add_argument("input", type=Path)
    fixture.add_argument("target", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "run":
            run_guest()
        else:
            prepare(args.input, args.target)
    except Refusal as exc:
        print(f"guest workload: {exc}", file=sys.stderr)
        return 70
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print("guest workload: preparation, engine, or device failure", file=sys.stderr)
        return 70
    return 0


if __name__ == "__main__":
    sys.exit(main())
