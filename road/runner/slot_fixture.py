"""Throwaway #657 acceptance fixture. Call only from the candidate's suite entry."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

WORKTREE = Path("/worktree")
DRIVER = Path("/opt/libration/road/runner/guest-workload/workload.py")
DRIVER_SHA = "a154aa909e71972dcd9d83ce697f721ca4b67fadee43c81e468193f8f1135f9c"
SOCKET = Path("/var/run/docker.sock")
CLIENT = "/opt/libration/slot-fixture-empty-client"
WORKLOAD = "libration-workload:offline"
MARKER = ".libration-657-slot-marker"
CONTENT = b"Fictional parcel for example.edu\n"
VOLUME = "libration-657-fixture-volume"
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
    require(int(status["CapEff"], 16) == 0 and status["NoNewPrivs"].strip() == "1"
            and os.listdir("/sys/class/net") == ["lo"], "guest capabilities or network differ")
    mounts = {fields[4]: fields[5].split(",") for line in Path("/proc/self/mountinfo").read_text().splitlines()
              if len(fields := line.split()) > 6}
    socket_target = SOCKET.resolve(strict=True)
    endpoint = SOCKET.stat()
    require("rw" in mounts.get(str(WORKTREE), ()) and socket_target == Path("/run/docker.sock")
            and (str(SOCKET) in mounts or str(socket_target) in mounts) and stat.S_ISSOCK(endpoint.st_mode)
            and endpoint.st_uid == endpoint.st_gid == 0 and not endpoint.st_mode & 0o007
            and missing(Path(CLIENT)), "guest private socket or worktree mount differs")
    return True


def docker(*words):
    command = ["/usr/bin/docker", "--config", CLIENT, "--host", f"unix://{SOCKET}", *words]
    try:
        return subprocess.check_output(command, env={"HOME": CLIENT, "PATH": "/usr/bin:/bin", "LC_ALL": "C"},
                                       stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
    except (OSError, subprocess.SubprocessError):
        raise Refusal("guest engine command failed") from None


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
                     "--format={{.ID}}")
    require(re.fullmatch(rb"[0-9a-f]{64}\n", running), "expected one running guest workload")
    ident = running.decode().strip()
    current = json.loads(docker("container", "inspect",
                                "--format=[{{json .Id}},{{json .Config.Image}},{{json .Path}}]", ident))
    require(current == [ident, image, "/usr/local/bin/python3.14"], "running workload image differs from local seed")
    return image


def verify(tree, image, sleeper):
    with (tree / MARKER).open("rb") as marker:
        require(marker.read(len(CONTENT) + 1) == CONTENT, "worktree marker differs")
    volume = json.loads(docker("volume", "inspect", "--format=[{{json .Driver}},{{json .Scope}}]", VOLUME))
    require(volume == ["local", "local"], "fictional volume differs")
    require(inspect_image(TAG) == [image, "linux", "arm64"], "fictional image tag differs")
    running = json.loads(docker("container", "inspect", "--format=[{{json .Id}},{{json .State.Running}}]", SLEEPER))
    require(running == [sleeper, True], "fictional sleeper container is not running")
    require(docker("exec", SLEEPER, "/bin/cat", "/proc/1/cmdline") ==
            b"/bin/sleep\0" + str(LIFETIME).encode() + b"\0", "fictional sleeper process differs")
    require(docker("exec", SLEEPER, "/bin/cat", "/slot-fixture/parcel.txt") == CONTENT, "fictional volume file differs")


def start(tree, group, total, workers):
    if not confined(tree, group, total, workers):
        return None
    tree = Path(tree)
    security = json.loads(docker("info", "--format={{json .SecurityOptions}}"))
    require(isinstance(security, list) and "name=rootless" in security, "guest engine is not rootless")
    witness = tree / "packages/spine/tests" / f"{WITNESS}.py"
    require(missing(tree / MARKER) and missing(witness), "worktree marker exists")
    require(docker("volume", "ls", f"--filter=name=^{VOLUME}$", "--format={{.Name}}") == b"",
            "volume marker exists")
    require(docker("image", "ls", f"--filter=reference={TAG}", "--format={{.Repository}}:{{.Tag}}") == b"",
            "image marker exists")
    require(docker("container", "ls", "--all", f"--filter=name=^/{SLEEPER}$", "--format={{.Names}}") == b"",
            "process marker exists")
    image = workload_image()
    with (tree / MARKER).open("xb") as marker:
        marker.write(CONTENT)
    require(docker("volume", "create", "--driver=local", VOLUME) == VOLUME.encode() + b"\n",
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
    verify(tree, image, sleeper)
    with witness.open("xb") as module:
        module.write(WITNESS_SOURCE)
    return tree, image, sleeper
