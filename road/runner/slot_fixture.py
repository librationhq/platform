"""Throwaway #657 acceptance fixture. Call only from the candidate's suite entry."""

import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys
from urllib.parse import urlencode
from uuid import uuid4

WORKTREE = Path("/worktree")
DRIVER = Path("/opt/libration/road/runner/guest-workload/workload.py")
DRIVER_SHA = "a154aa909e71972dcd9d83ce697f721ca4b67fadee43c81e468193f8f1135f9c"
SOCKET = Path("/var/run/docker.sock")
CLIENT = "/opt/libration/slot-fixture-empty-client"
WORKLOAD = "libration-workload:offline"
MARKER = ".libration-657-slot-marker"
CONTENT = b"Fictional parcel for example.edu\n"
VOLUME = "libration-657-fixture-volume"
VOLUME_LABEL = "org.libration.slot-fixture"
TAG = "libration-657-fixture:parcel"
SLEEPER = "libration-657-fixture-sleeper"
LIFETIME = 2100  # The protected driver gives each suite phase at most 1800 seconds.
WITNESS = "test_runner_657_slot_fixture"
WITNESS_SOURCE = (
    "from pathlib import Path\n"
    "import unittest\n\n"
    "class FictionalSlotWitness(unittest.TestCase):\n"
    "    def test_parcel_marker(self):\n"
    f"        self.assertEqual(Path({MARKER!r}).read_bytes(), {CONTENT!r})\n"
).encode()


class Refusal(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Refusal(message)


def missing(path):
    try:
        path.lstat()
    except FileNotFoundError:
        return True
    return False


def confined(tree, group, total, workers):
    if sys.platform != "linux":
        return False
    if Path.cwd() != WORKTREE and missing(DRIVER):
        return False
    require(Path.cwd() == Path(tree).resolve(strict=True) == WORKTREE and total == 8 and workers == 2,
            "guest worktree or suite selection differs")
    require(os.uname().machine in {"aarch64", "arm64"} and os.geteuid() == os.getegid() == 0
            and os.statvfs("/").f_flag & os.ST_RDONLY, "guest workload identity or read-only root differs")
    driver = DRIVER.lstat()
    require(stat.S_ISREG(driver.st_mode) and driver.st_uid == driver.st_gid == 0
            and driver.st_size < 16 * 1024 and not driver.st_mode & 0o022
            and hashlib.sha256(DRIVER.read_bytes()).hexdigest() == DRIVER_SHA,
            "baked workload driver differs")
    with Path(f"/proc/{os.getppid()}/cmdline").open("rb") as stream:
        parent = stream.read(4096).split(b"\0")
    require(len(parent) == 11 and parent[:7] == [
        b"/usr/local/bin/python3.14", b"-I", os.fsencode(DRIVER), b"suite", b"--node-modules",
        b"/opt/libration/node_modules", b"--database-reference",
    ] and re.fullmatch(rb"pgvector/pgvector:pg18(?:@sha256:[0-9a-f]{64})?", parent[7])
            and parent[8:] == [b"--group", str(group).encode(), b""],
            "protected parent workload invocation differs")
    status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
    require(int(status["CapEff"], 16) == 0 and status["NoNewPrivs"].strip() == "1",
            "guest capabilities or no-new-privileges differ")
    mounts = {fields[4]: fields[5].split(",") for line in Path("/proc/self/mountinfo").read_text().splitlines()
              if len(fields := line.split()) > 6}
    socket_target = SOCKET.resolve(strict=True)
    endpoint = SOCKET.stat()
    require("rw" in mounts.get(str(WORKTREE), ()) and socket_target == Path("/run/docker.sock")
            and (str(SOCKET) in mounts or str(socket_target) in mounts) and stat.S_ISSOCK(endpoint.st_mode)
            and endpoint.st_uid == endpoint.st_gid == 0 and not endpoint.st_mode & 0o007
            and missing(Path(CLIENT)), "guest private socket or worktree mount differs")
    return True


def github_hosted_linux(tree):
    if sys.platform != "linux":
        return False
    architecture = {"x86_64": "X64", "aarch64": "ARM64", "arm64": "ARM64"}.get(os.uname().machine)
    return (architecture is not None and os.environ.get("GITHUB_ACTIONS") == "true"
            and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted" and os.environ.get("RUNNER_OS") == "Linux"
            and os.environ.get("RUNNER_ARCH") == architecture
            and os.environ.get("GITHUB_WORKSPACE") == str(Path(tree).resolve(strict=True)))


def docker(*words, require_no_diagnostics=False):
    command = ["/usr/bin/docker", "--config", CLIENT, "--host", f"unix://{SOCKET}", *words]
    try:
        result = subprocess.run(command, env={"HOME": CLIENT, "PATH": "/usr/bin:/bin", "LC_ALL": "C"},
                                stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        raise Refusal("guest engine command failed") from None
    require(not require_no_diagnostics or not result.stderr, "guest engine scoped query returned diagnostics")
    return result.stdout


class VolumeConnection(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(SOCKET))


def volume_markers():
    # The pinned Docker CLI discards the daemon's volume list Warnings field.
    query = urlencode({"filters": json.dumps({"name": [f"^{VOLUME}$"]})})
    connection = VolumeConnection("localhost", timeout=15)
    try:
        connection.request("GET", f"/v1.44/volumes?{query}")
        response = connection.getresponse()
        require(response.status == 200, "scoped guest volume query failed")
        data = response.read(16 * 1024 + 1)
        require(len(data) <= 16 * 1024, "scoped guest volume reply exceeds its bound")
    except (OSError, http.client.HTTPException):
        raise Refusal("scoped guest volume query failed") from None
    finally:
        connection.close()
    reply = json.loads(data)
    require(isinstance(reply, dict) and set(reply) == {"Volumes", "Warnings"}
            and reply["Warnings"] in (None, []) and (reply["Volumes"] is None or isinstance(reply["Volumes"], list)),
            "scoped guest volume reply is incomplete or warned")
    markers = []
    for volume in reply["Volumes"] or []:
        require(isinstance(volume, dict), "scoped guest volume has invalid metadata")
        labels = volume.get("Labels") or {}
        require(isinstance(labels, dict), "scoped guest volume has invalid labels")
        markers.append((volume["Name"], volume["Driver"], volume["Scope"], labels.get(VOLUME_LABEL)))
    return markers


def image_markers():
    return docker("image", "ls", "--no-trunc", f"--filter=reference={TAG}", "--format={{.ID}}",
                  require_no_diagnostics=True)


def process_markers():
    return docker("container", "ls", "--all", "--no-trunc", f"--filter=name=^/{SLEEPER}$", "--format={{.ID}}",
                  require_no_diagnostics=True)


def inspect_image(reference):
    return json.loads(docker("image", "inspect", "--platform", "linux/arm64",
                             "--format=[{{json .Id}},{{json .Os}},{{json .Architecture}}]", reference))


def workload_image():
    image, system, architecture = inspect_image(WORKLOAD)
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", image) and (system, architecture) == ("linux", "arm64"),
            "prepared workload image is unavailable")
    # Host networking makes Moby default to the daemon hostname. Scope by the
    # approved local image and running state to locate the single workload.
    running = docker("container", "ls", "--no-trunc", f"--filter=ancestor={image}", "--filter=status=running",
                     "--format={{.ID}}", require_no_diagnostics=True)
    require(re.fullmatch(rb"[0-9a-f]{64}\n", running), "expected one running guest workload")
    ident = running.decode().strip()
    current = json.loads(docker(
        "container", "inspect", "--format=[{{json .Id}},{{json .Config.Image}},{{json .Path}},"
        "{{json .HostConfig.ReadonlyRootfs}},{{json .HostConfig.Privileged}},{{json .HostConfig.NetworkMode}}]", ident,
    ))
    require(current == [ident, image, "/usr/local/bin/python3.14", True, False, "host"],
            "running workload identity or confinement differs from local seed")
    return image


def verify(tree, image, sleeper, stamp):
    with (tree / MARKER).open("rb") as marker:
        require(marker.read(len(CONTENT) + 1) == CONTENT, "worktree marker differs")
    require(volume_markers() == [(VOLUME, "local", "local", stamp)], "fictional volume differs")
    require(image_markers() == image.encode() + b"\n" and inspect_image(TAG) == [image, "linux", "arm64"],
            "fictional image tag differs")
    require(process_markers() == sleeper.encode() + b"\n", "fictional sleeper is unavailable in its scoped list")
    running = json.loads(docker("container", "inspect", "--format=[{{json .Id}},{{json .State.Running}}]", SLEEPER))
    require(running == [sleeper, True], "fictional sleeper container is not running")
    require(docker("exec", SLEEPER, "/bin/cat", "/proc/1/cmdline") ==
            b"/bin/sleep\0" + str(LIFETIME).encode() + b"\0", "fictional sleeper process differs")
    require(docker("exec", SLEEPER, "/bin/cat", "/slot-fixture/parcel.txt") == CONTENT, "fictional volume file differs")


def start(tree, group, total, workers):
    if not confined(tree, group, total, workers):
        require(total != 8 or workers != 2 or github_hosted_linux(tree),
                "full slot trial requires a verified guest or GitHub-hosted Linux")
        return None
    tree = Path(tree)
    security = json.loads(docker("info", "--format={{json .SecurityOptions}}"))
    require(isinstance(security, list) and "name=rootless" in security, "guest engine is not rootless")
    witness = tree / "packages/spine/tests" / f"{WITNESS}.py"
    require(missing(tree / MARKER) and missing(witness), "worktree marker exists")
    require(volume_markers() == [], "volume marker exists")
    require(image_markers() == b"", "image marker exists")
    require(process_markers() == b"", "process marker exists")
    image = workload_image()
    with (tree / MARKER).open("xb") as marker:
        marker.write(CONTENT)
    stamp = uuid4().hex
    require(docker("volume", "create", "--driver=local", f"--label={VOLUME_LABEL}={stamp}", VOLUME) ==
            VOLUME.encode() + b"\n" and volume_markers() == [(VOLUME, "local", "local", stamp)],
            "fictional volume creation differed")
    docker("image", "tag", image, TAG)
    sleeper = docker("run", "--detach", f"--name={SLEEPER}", "--pull=never", "--network=none", "--read-only",
                     "--cap-drop=ALL", "--security-opt=no-new-privileges", "--entrypoint=/bin/sleep",
                     f"--mount=type=volume,source={VOLUME},target=/slot-fixture,volume-nocopy",
                     image, str(LIFETIME))
    require(re.fullmatch(rb"[0-9a-f]{64}\n", sleeper), "fictional sleeper creation differed")
    docker("exec", SLEEPER, "/bin/sh", "-c",
           "set -euC; umask 077; printf '%s\\n' 'Fictional parcel for example.edu' > /slot-fixture/parcel.txt")
    sleeper = sleeper.decode().strip()
    verify(tree, image, sleeper, stamp)
    with witness.open("xb") as module:
        module.write(WITNESS_SOURCE)
    return tree, image, sleeper, stamp
