"""Run one protected workflow phase as the workload user inside the pinned image."""
import argparse
import importlib.metadata
import os
from pathlib import Path
import re
import selectors
import shutil
import subprocess
import sys
import time

DATABASE = "pgvector/pgvector:pg18"
PYTHON_PACKAGES = ("psycopg", "psycopg-binary", "fastapi", "uvicorn", "procrastinate", "httpx")


def dependencies():
    for name in PYTHON_PACKAGES:
        importlib.metadata.version(name)
    node = subprocess.run(["node", "--version"], capture_output=True, check=True, timeout=10)
    if sys.version_info[:2] != (3, 14) or not re.fullmatch(rb"v26\.\d+\.\d+\n", node.stdout):
        raise ValueError("baked runtime version mismatch")
    if not shutil.which("npx") or (sys.platform == "linux" and not shutil.which("docker")):
        raise ValueError("baked runtime command unavailable")



def valid_database_reference(value):
    return isinstance(value, str) and re.fullmatch(rf"{re.escape(DATABASE)}(?:@sha256:[a-f0-9]{{64}})?", value)


def require_database_reference(command, reference):
    expected = f"{reference}\n".encode("ascii")
    deadline = time.monotonic() + 30
    received = bytearray()
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as child:
        try:
            with selectors.DefaultSelector() as watch:
                watch.register(child.stdout, selectors.EVENT_READ)
                while True:
                    if not watch.select(max(0, deadline - time.monotonic())):
                        raise ValueError("database reference query timed out")
                    block = os.read(child.stdout.fileno(), len(expected) + 1 - len(received))
                    if not block:
                        break
                    received.extend(block)
                    if not expected.startswith(received):
                        raise ValueError("prepared database image differs from the workload reference")
            if received != expected or child.wait(timeout=max(0, deadline - time.monotonic())):
                raise ValueError("prepared database image differs from the workload reference")
        finally:
            if child.poll() is None:
                child.kill()

def run(args):
    dependencies()
    tree = Path.cwd()
    link = tree / "web/node_modules"
    if not args.node_modules.is_absolute() or not (args.node_modules / ".bin/vitest").is_file():
        raise ValueError("baked Node dependencies unavailable")
    if not link.is_symlink() or os.readlink(link) != str(args.node_modules):
        link.symlink_to(args.node_modules, target_is_directory=True)
    suite = [sys.executable, "road/suite.py"]
    if args.phase != "vitest" and not valid_database_reference(args.database_reference):
        raise ValueError("invalid configured database reference")
    if args.phase == "suite":
        require_database_reference([*suite, "image", "--tree", "."], args.database_reference)
        return subprocess.run([*suite, "run", "--tree", ".", "--job", f"{args.group}/8", "--workers", "2"]).returncode
    if args.phase == "oracle":
        # Import only inside the isolated workload. run_path leaves the oracle's
        # main guard closed while resolving IMAGE as the ordinary oracle does.
        query = "import runpy; print(runpy.run_path('db/apply_harness.py')['IMAGE'])"
        require_database_reference([sys.executable, "-I", "-B", "-c", query], args.database_reference)
        return subprocess.run([*suite, "fixed", "--tree", "."]).returncode
    env = dict(os.environ, npm_config_offline="true")
    return subprocess.run(["npx", "vitest", "run"], cwd="web", env=env).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("suite", "oracle", "vitest"))
    parser.add_argument("--group", type=int, choices=range(1, 9))
    parser.add_argument("--node-modules", required=True, type=Path)
    parser.add_argument("--database-reference")
    args = parser.parse_args()
    if (args.phase == "suite") != (args.group is not None):
        parser.error("select a group only for a suite phase")
    try:
        if not (Path.cwd() / "road/suite.py").is_file():
            raise FileNotFoundError
        status = run(args)
    except (OSError, ValueError, SyntaxError, importlib.metadata.PackageNotFoundError, subprocess.SubprocessError):
        print("workload phase prerequisite unavailable", file=sys.stderr)
        return 70
    return status if status in (0, 1) else 70


if __name__ == "__main__":
    sys.exit(main())
