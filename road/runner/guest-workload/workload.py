"""Run one protected workflow phase as the workload user inside the pinned image."""
import argparse
import ast
import importlib.metadata
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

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


def run(args):
    dependencies()
    tree = Path.cwd()
    link = tree / "web/node_modules"
    if not args.node_modules.is_absolute() or not (args.node_modules / ".bin/vitest").is_file():
        raise ValueError("baked Node dependencies unavailable")
    if not link.is_symlink() or os.readlink(link) != str(args.node_modules):
        link.symlink_to(args.node_modules, target_is_directory=True)
    suite = [sys.executable, "road/suite.py"]
    if args.phase == "suite":
        expected = f"{DATABASE}\n".encode("ascii")
        with subprocess.Popen([*suite, "image", "--tree", "."], stdout=subprocess.PIPE) as image:
            try:
                if image.stdout.read(len(expected) + 1) != expected or image.wait(timeout=30):
                    raise ValueError("prepared database image does not match the suite")
            finally:
                if image.poll() is None:
                    image.kill()
        return subprocess.run([*suite, "run", "--tree", ".", "--job", f"{args.group}/8", "--workers", "2"]).returncode
    if args.phase == "oracle":
        oracle = ast.parse((tree / "db/apply_harness.py").read_bytes())
        declared = [node.value.value for node in oracle.body if isinstance(node, ast.Assign)
                    and any(isinstance(name, ast.Name) and name.id == "IMAGE" for name in node.targets)
                    and isinstance(node.value, ast.Constant)]
        if declared != [DATABASE]:
            raise ValueError("prepared database image does not match the oracle")
        return subprocess.run([*suite, "fixed", "--tree", "."]).returncode
    env = dict(os.environ, npm_config_offline="true")
    return subprocess.run(["npx", "vitest", "run"], cwd="web", env=env).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("suite", "oracle", "vitest"))
    parser.add_argument("--group", type=int, choices=range(1, 9))
    parser.add_argument("--node-modules", required=True, type=Path)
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
