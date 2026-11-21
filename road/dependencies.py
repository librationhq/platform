"""Check package locks and report advisory matches without blocking on the watch."""
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote
from urllib.request import Request, urlopen


LOCKS = ("road/requirements.txt", "packages/spine/requirements-runtime.txt")
OPTIONS = {"--require-hashes", "--only-binary=:all:"}
PIN = re.compile(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?==([0-9][A-Za-z0-9_.!+-]*)")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[^@\s]+@sha256:[0-9a-f]{64}")
ADVISORY_ID = re.compile(r"[A-Za-z0-9-]+")


def locked_packages(path):
    options = set()
    pins = {}
    text = path.read_text(encoding="utf-8").replace("\\\n", " ")
    for number, line in enumerate(text.splitlines(), 1):
        words = line.split()
        if not words or words[0].startswith("#"):
            continue
        if len(words) == 1 and words[0] in OPTIONS:
            options.add(words[0])
            continue
        pin = PIN.fullmatch(words[0])
        if not pin or len(words) < 2 or any(not HASH.fullmatch(word) for word in words[1:]):
            raise ValueError(f"{path.name} logical line {number} needs an exact version and SHA-256 hashes")
        name = re.sub(r"[-_.]+", "-", pin[1]).lower()
        if name in pins:
            raise ValueError(f"{path.name} repeats {name}")
        pins[name] = pin[2]
    if options != OPTIONS or not pins:
        raise ValueError(f"{path.name} needs pinned wheels and hash-required installation")
    return pins


def check_locks(tree):
    tree = Path(tree)
    for name in LOCKS:
        try:
            locked_packages(tree / name)
        except (OSError, ValueError) as exc:
            return "FAIL", f"{name}: {exc}"
    dockerfile = (tree / "Dockerfile").read_text(encoding="utf-8")
    images = re.findall(r"^[ \t]*FROM[ \t]+(?:--platform=\S+[ \t]+)?(\S+)", dockerfile, re.I | re.M)
    if not images or any(image.lower() != "scratch" and not IMAGE.fullmatch(image) for image in images):
        return "FAIL", "Dockerfile base images need a SHA-256 digest"
    return "ok", "both Python locks require wheel hashes and the Dockerfile base images carry digests"


def _version_advisories(package):
    name, version = package
    url = f"https://pypi.org/pypi/{quote(name, safe='')}/{quote(version, safe='')}/json"
    request = Request(url, headers={"User-Agent": "Libration-road", "Accept": "application/json"})
    try:
        with urlopen(request, timeout=8) as response:
            advisories = json.load(response)["vulnerabilities"]
        if not isinstance(advisories, list) or any(not isinstance(item, dict) for item in advisories):
            return None
        identifiers = [item.get("id") for item in advisories if not item.get("withdrawn")]
        if any(not isinstance(item, str) or not ADVISORY_ID.fullmatch(item) for item in identifiers):
            return None
        return set(identifiers)
    except (OSError, ValueError, KeyError, TypeError, HTTPException):
        return None


def python_advisories(packages):
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(_version_advisories, sorted(packages)))
    identifiers = sorted({identifier for response in responses if response is not None for identifier in response})
    missing = sum(response is None for response in responses)
    names = f" ({', '.join(identifiers)})" if identifiers else ""
    if missing:
        return (f"Python advisories: unknown for {missing} of {len(packages)} locked versions. "
                f"Available PyPI matches: {len(identifiers)}{names}")
    return f"Python advisories: {len(identifiers)} matches for {len(packages)} locked versions{names}"


def node_advisories(tree):
    try:
        result = subprocess.run(["npm", "audit", "--json", "--package-lock-only", "--ignore-scripts",
                                 "--include=dev", "--include=optional", "--include=peer"],
                                cwd=tree / "web", capture_output=True, timeout=12)
        total = json.loads(result.stdout)["metadata"]["vulnerabilities"]["total"]
        if type(total) is int and total >= 0:
            return f"npm advisories: {total} matches"
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
        pass
    return "npm advisories: unknown (audit unavailable)"


def watch(tree):
    tree = Path(tree)
    try:
        packages = {(name, version) for path in LOCKS for name, version in locked_packages(tree / path).items()}
        python = python_advisories(packages)
    except (OSError, ValueError):
        python = "Python advisories: unknown (lock unreadable)"
    return "note", f"{python}. {node_advisories(tree)}. image advisories: unknown (no image scan in this check)"
