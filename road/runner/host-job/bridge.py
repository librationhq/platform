"""Installed Mac entry for the isolated job and its screened GitHub steps."""
import argparse
from contextlib import ExitStack, contextmanager
import ctypes
import errno
import fcntl
import grp
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import tarfile
import time

if not sys.flags.isolated:
    sys.exit("host job: invoke the installed entry with isolated Python")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence import MAX_PAYLOAD, SHA, Refusal, archive_sha, project, require, unpack

PREFIX = Path("/Library/Application Support/LibrationRunner")
PACKAGE = PREFIX / "libexec/host-v1"
STATE = PREFIX / "state"
SLOT = STATE / "slot"
WORK_ROOT = PREFIX / "app/_work"
CHECKOUT = WORK_ROOT / "platform/platform"
PYTHON = PACKAGE / "bin/python3.14"
VM = PREFIX / "libration-job-vm"
ASSETS = PACKAGE / "assets"
PACKER = PACKAGE / "road/runner/job_input.py"
SELF = PACKAGE / "road/runner/host-job/bridge.py"
REQUIRED_FILES = (
    "run", "bin/python3.14", "road/runner/job_input.py", "road/runner/host-job/bridge.py",
    "road/runner/host-job/evidence.py", "road/scan.py", "road/tier.py", "road/path_map.toml", "tools/runner_shadow.py",
)
ASSET_NAMES = ("kernel.img", "initrd.img", "root.raw")
DIGEST = r"[0-9a-f]{64}"
DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
STATE_LIMIT = 2 * 1024**2
PYTHON_ARCHIVE_SHA256 = "167ad04069d3c43f087d995336e36b879ec2ad8dfcf99112c034350240d9ecdb"


class Parser(argparse.ArgumentParser):
    def error(self, _message):
        raise Refusal("invalid host job arguments")


def system_library():
    return ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)


def no_acl(fd):
    system = system_library()
    get_acl = system.acl_get_fd_np
    get_acl.argtypes = [ctypes.c_int, ctypes.c_int]
    get_acl.restype = ctypes.c_void_p
    system.acl_free.argtypes = [ctypes.c_void_p]
    ctypes.set_errno(0)
    acl = get_acl(fd, 0x100)  # Darwin ACL_TYPE_EXTENDED
    if acl:
        system.acl_free(acl)
        return False
    return ctypes.get_errno() == errno.ENOENT


def standard_account(uid):
    require(uid > 0 and uid == os.getuid() == os.geteuid(), "host job requires the installed standard runner account")
    system = system_library()
    user, group = (ctypes.c_ubyte * 16)(), (ctypes.c_ubyte * 16)()
    member = ctypes.c_int(1)
    require(system.mbr_uid_to_uuid(ctypes.c_uint(uid), user) == 0
            and system.mbr_gid_to_uuid(ctypes.c_uint(grp.getgrnam("admin").gr_gid), group) == 0
            and system.mbr_check_membership(user, group, ctypes.byref(member)) == 0 and member.value == 0,
            "runner account is not verified as a standard account")


@contextmanager
def directory(path, user_root=None):
    require(path.is_absolute() and ".." not in path.parts, "host job requires a canonical directory")
    with ExitStack() as stack:
        current = os.open("/", DIR)
        stack.callback(os.close, current)
        location = Path("/")
        for segment in path.parts[1:]:
            current = os.open(segment, DIR, dir_fd=current)
            stack.callback(os.close, current)
            location = location / segment
            owner = os.geteuid() if user_root and location.is_relative_to(user_root) else 0
            info = os.fstat(current)
            require(info.st_uid == owner and not info.st_mode & 0o022 and no_acl(current), "host directory ownership is unsafe")
        yield current


@contextmanager
def regular(path, owner, *, mode=None, bound=None, parent=None):
    fd = os.open(path, READ, dir_fd=parent)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_uid == owner and info.st_nlink == 1 and no_acl(fd)
                and (stat.S_IMODE(info.st_mode) == mode if mode is not None else not info.st_mode & 0o022)
                and (bound is None or info.st_size <= bound), "host job file is not a protected regular file")
        yield source


def installed(config_pin):
    require(sys.platform == "darwin" and sys.version_info[:3] == (3, 14, 10) and Path(sys.executable) == PYTHON
            and Path(__file__).absolute() == SELF, "host job must use the fixed installed Mac entry")
    with directory(PACKAGE) as package:
        with regular("config.json", 0, parent=package, bound=16 * 1024) as source:
            raw = source.read(16 * 1024 + 1)
    require(hashlib.sha256(raw).hexdigest() == config_pin, "installed configuration does not match the approved digest")
    config = json.loads(raw)
    require(isinstance(config, dict) and set(config) == {"schema", "runner_uid", "files", "assets", "launcher_sha256", "python_archive_sha256"}
            and config["schema"] == "libration-host-v1" and config["python_archive_sha256"] == PYTHON_ARCHIVE_SHA256 and type(config["runner_uid"]) is int,
            "installed configuration is invalid")
    standard_account(config["runner_uid"])
    require(isinstance(config["files"], dict) and isinstance(config["assets"], dict)
            and set(config["files"]) == set(REQUIRED_FILES) and set(config["assets"]) == set(ASSET_NAMES)
            and all(isinstance(pin, str) and re.fullmatch(DIGEST, pin)
                    for pin in (*config["files"].values(), *config["assets"].values(), config["launcher_sha256"])),
            "installed bundle pins are invalid")
    for name in REQUIRED_FILES:
        path = PACKAGE / name
        with directory(path.parent) as parent, regular(path.name, 0, parent=parent, bound=128 * 1024**2) as source:
            require(hashlib.file_digest(source, "sha256").hexdigest() == config["files"][name], "installed tool digest differs")
    with directory(VM.parent) as parent, regular(VM.name, 0, parent=parent, bound=128 * 1024**2) as executable:
        require(hashlib.file_digest(executable, "sha256").hexdigest() == config["launcher_sha256"],
                "installed JobVM digest differs")
    return config


class Cancellation:
    """Record every request; raise immediately only while an owned tool is waiting."""
    def __init__(self):
        self.requested = False
        self.waiting = False

    def request(self, _signum, _frame):
        self.requested = True
        if self.waiting:
            self.waiting = False
            self.check()

    def check(self):
        require(not self.requested, "host job was interrupted")

    @contextmanager
    def tool_wait(self):
        try:
            self.waiting = True
            self.check()
            yield
        finally:
            self.waiting = False


def _is_reaped(child):
    return type(getattr(child, "returncode", None)) is int


def stop_child(child, *, reaped=False):
    reaped = reaped or _is_reaped(child)
    denied = None
    for signum in (signal.SIGTERM, signal.SIGKILL):
        signal_error = None
        group_signaled = False
        try:
            os.killpg(child.pid, signum)
        except ProcessLookupError:
            if not reaped:
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    denied = None
                    continue
            return
        except PermissionError as error:
            # Darwin can refuse killpg with EPERM while an owned child or descendant
            # is inside exit1() teardown (before SZOMB makes waitpid(WNOHANG) report it).
            if not reaped:
                try:
                    os.kill(child.pid, signum)
                except ProcessLookupError:
                    pass
                except PermissionError:
                    signal_error = error
        else:
            group_signaled = True
        if not reaped:
            wait_deadline = time.monotonic() + 5.0
            try:
                child.wait(timeout=max(0.001, min(5.0, wait_deadline - time.monotonic())))
            except subprocess.TimeoutExpired:
                denied = signal_error
                continue
            reaped = True
            denied = None
        drain_deadline = time.monotonic() + 5.0
        while True:
            try:
                os.killpg(child.pid, 0)
            except ProcessLookupError:
                return
            except PermissionError:
                pass
            else:
                if not group_signaled:
                    try:
                        os.killpg(child.pid, signum)
                    except ProcessLookupError:
                        return
                    except PermissionError:
                        pass
                    else:
                        group_signaled = True
                        drain_deadline = time.monotonic() + 5.0
            remaining = drain_deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(0.01, remaining))
    if denied is not None:
        raise denied
    raise Refusal("installed host tool did not stop")


def child_output(argv, scratch, timeout, cancel=None):
    cancel = cancel or Cancellation()
    cancel.check()
    deadline = time.monotonic() + timeout
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "HOME": str(scratch), "TMPDIR": str(scratch)}
    child = subprocess.Popen(argv, cwd=scratch, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, start_new_session=True)
    completed = False
    try:
        with child.stdout, cancel.tool_wait():
            output = bytearray()
            with selectors.DefaultSelector() as watch:
                watch.register(child.stdout, selectors.EVENT_READ)
                while True:
                    require(watch.select(max(0, deadline - time.monotonic())), "installed host tool timed out")
                    chunk = os.read(child.stdout.fileno(), 4096 - len(output) + 1)
                    if not chunk:
                        break
                    output.extend(chunk)
                    require(len(output) <= 4096, "installed host tool output exceeded its bound")
            try:
                status = child.wait(timeout=max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                raise Refusal("installed host tool timed out") from None
            completed = True
            return status, bytes(output)
    finally:
        if not completed:
            stop_child(child)
        else:
            try:
                os.killpg(child.pid, 0)
            except ProcessLookupError:
                pass
            except PermissionError:
                stop_child(child, reaped=True)
            else:
                stop_child(child, reaped=True)


def slot_lock(directory_fd, name, *, create):
    flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(name, flags | (os.O_CREAT if create else 0), 0o600, dir_fd=directory_fd)
    try:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o600
                and info.st_nlink == 1 and no_acl(fd), "host slot lock is unsafe")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BaseException:
        os.close(fd)
        raise
    return fd


def require_idle(slot):
    try:
        fd = slot_lock(slot, ".vm.lock", create=False)
    except FileNotFoundError:
        return
    except BlockingIOError:
        raise Refusal("the previous guest still holds the slot") from None
    os.close(fd)


def load_state(path):
    try:
        with regular(path, os.geteuid(), mode=0o600, bound=STATE_LIMIT) as source:
            return json.loads(source.read(STATE_LIMIT + 1))
    except FileNotFoundError:
        return None


def save_state(path, value, cancel=None):
    raw = json.dumps(value, separators=(",", ":")).encode("utf-8")
    require(len(raw) <= STATE_LIMIT, "screened phase state exceeds its bound")
    if cancel is not None:
        cancel.check()
    temporary = path.with_name(".state.tmp")
    if os.path.lexists(temporary):
        with regular(temporary, os.geteuid(), mode=0o600, bound=STATE_LIMIT):
            pass
        temporary.unlink()
    fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    try:
        output = os.fdopen(fd, "wb")
    except BaseException:
        os.close(fd)
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
        raise
    try:
        with output:
            output.write(raw)
            output.flush()
            os.fsync(output.fileno())
        if cancel is not None:
            cancel.check()
        temporary.replace(path)
    except BaseException:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
        raise


def clear_work(work):
    if os.path.lexists(work):
        with directory(work, SLOT) as fd:
            require(stat.S_IMODE(os.fstat(fd).st_mode) == 0o700 and shutil.rmtree.avoids_symlink_attacks,
                    "job scratch cannot be safely cleaned")
        shutil.rmtree(work)


def run_job(args, config, work, reader, cancel=None):
    require(args.checkout == CHECKOUT, "checkout is outside the protected runner workspace")
    with directory(args.checkout, WORK_ROOT):
        pass
    with directory(ASSETS) as parent:
        for name in ASSET_NAMES:
            with regular(name, 0, parent=parent, mode=0o444):
                pass
    status, _ = child_output(["/usr/bin/codesign", "--verify", "--strict", str(VM)], work, 30, cancel)
    require(status == 0, "installed JobVM signature verification failed")
    image = work / "input.raw"
    pack = [str(PYTHON), "-I", str(PACKER), "--checkout", str(args.checkout), "--sha", args.sha, "--job", args.job,
            "--output", str(image)]
    if args.group is not None:
        pack.extend(("--group", str(args.group)))
    code, token = child_output(pack, work, 90, cancel)
    digest = token.removesuffix(b"\n").decode("ascii", errors="replace")
    require(code == 0 and token.endswith(b"\n") and re.fullmatch(DIGEST, digest), "installed input packer refused the checkout")
    actual = archive_sha(image, digest, args.sha, args.job, args.group)
    result = work / "result"
    result.mkdir(mode=0o700)
    seconds = 1800 if args.job == "suite" else 1200
    vm = [str(VM), "run", str(SLOT), str(ASSETS), *(config["assets"][name] for name in ASSET_NAMES), str(image), digest,
          str(result), str(seconds)]
    code, _ = child_output(vm, work, seconds + 5, cancel)
    require(code in (0, 1), "JobVM did not complete with an ordinary guest result")
    with regular(result / "candidate.log", os.geteuid(), mode=0o600, bound=MAX_PAYLOAD) as source:
        checkout, phases = unpack(source.read(MAX_PAYLOAD + 1), actual, args.job, code)
    screened = []
    for name, status, data in phases:
        lines = None
        if status != 2:
            try:
                lines = project(name, status, data, args.group, reader)
            except Refusal:
                pass  # The named phase will fail without publishing the malformed evidence.
        screened.append([name, status, lines])
    return checkout, screened


def job_step(args, config, reader, slot_fd, cancel=None):
    cancel = cancel or Cancellation()
    private = SLOT / "bridge"
    private.mkdir(mode=0o700, exist_ok=True)
    with directory(private, SLOT) as fd:
        require(stat.S_IMODE(os.fstat(fd).st_mode) == 0o700, "bridge state directory is not private")
    state, work = private / "state.json", private / "work"
    identity = [args.run_id, args.attempt, args.job, args.group]
    binding = [*identity, args.sha, args.config_sha256]
    old = load_state(state)
    if args.command == "prepare":
        require(old is None or old["binding"][:4] != identity, "this job attempt was already started")
        require_idle(slot_fd)
        clear_work(work)
        save_state(state, {"binding": binding, "phases": None, "next": 0})
        cancel.check()
        work.mkdir(mode=0o700)
        try:
            checkout, phases = run_job(args, config, work, reader, cancel)
        finally:
            require_idle(slot_fd)
            clear_work(work)
        cancel.check()
        save_state(state, {"binding": binding, "phases": phases, "next": 0}, cancel=cancel)
        try:
            cancel.check()
            print(checkout, flush=True)
            cancel.check()
        except BaseException:
            save_state(state, {"binding": binding, "phases": None, "next": 0})
            raise
        return 0
    require(old and old["binding"] == binding, "host step does not match the staged job attempt")
    if args.command == "cleanup":
        require_idle(slot_fd)
        clear_work(work)
        save_state(state, {"binding": binding, "phases": None, "next": 0})
        return 0
    phases, step = old["phases"], old["next"]
    require(isinstance(phases, list) and type(step) is int and 0 <= step < len(phases), "no unused phase evidence is available")
    phase, status, lines = phases[step]
    require(phase == args.phase and status in (0, 1), "host phase is skipped, out of order or mismatched")
    try:
        cancel.check()
        require(isinstance(lines, list) and all(isinstance(line, str) for line in lines), "phase evidence is incomplete")
        publish = project(phase, status, "\n".join(lines).encode("utf-8"), args.group, reader)
        cancel.check()
        old["next"] = step + 1
        save_state(state, old, cancel=cancel)
        for line in publish:
            cancel.check()
            print(line)
        cancel.check()
    except Refusal:
        save_state(state, {"binding": binding, "phases": None, "next": 0})
        raise
    return status


def options():
    parser = Parser(description=__doc__, add_help=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "emit", "cleanup"):
        command = commands.add_parser(name, add_help=False)
        command.add_argument("--run-id", required=True)
        command.add_argument("--attempt", required=True)
        command.add_argument("--sha", required=True)
        command.add_argument("--config-sha256", required=True)
        command.add_argument("--job", choices=("suite", "fixed"), required=True)
        command.add_argument("--group", type=int, choices=range(1, 9))
        if name == "prepare":
            command.add_argument("--checkout", type=Path, required=True)
        if name == "emit":
            command.add_argument("phase", choices=("suite", "oracle", "vitest"))
    args = parser.parse_args()
    require(re.fullmatch(r"[1-9][0-9]{0,19}", args.run_id) and re.fullmatch(r"[1-9][0-9]{0,8}", args.attempt)
            and re.fullmatch(SHA, args.sha) and re.fullmatch(DIGEST, args.config_sha256)
            and ((args.job == "suite") == (args.group is not None)), "invalid host job binding")
    return args


def main():
    try:
        args = options()
        config = installed(args.config_sha256)
        sys.path.insert(0, str(PACKAGE / "tools"))
        import runner_shadow
        os.umask(0o077)
        cancel = Cancellation()
        with ExitStack() as stack:
            for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                previous = signal.signal(signum, cancel.request)
                stack.callback(signal.signal, signum, previous)
            slot = stack.enter_context(directory(SLOT, SLOT))
            require(stat.S_IMODE(os.fstat(slot).st_mode) == 0o700, "host slot is not private")
            lock = slot_lock(slot, ".bridge.lock", create=True)
            stack.callback(os.close, lock)
            result = job_step(args, config, runner_shadow, slot, cancel)
        cancel.check()
        return result
    except Refusal as error:
        print(f"host job: {error}", file=sys.stderr)
    except (KeyError, TypeError, ValueError, OSError, ImportError, RecursionError, tarfile.TarError,
            subprocess.SubprocessError):
        print("host job: installation, state, or transport failure", file=sys.stderr)
    return 70


if __name__ == "__main__":
    sys.exit(main())
