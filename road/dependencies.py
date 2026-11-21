"""Check package locks and report advisory matches without blocking on the watch."""
from http.client import HTTPException
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode
from urllib.request import Request, urlopen


LOCKS = ("road/requirements.txt", "packages/spine/requirements-runtime.txt")
OPTIONS = {"--require-hashes", "--only-binary=:all:"}
PIN = re.compile(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?==([0-9][A-Za-z0-9_.!+-]*)")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[^@\s]+@sha256:[0-9a-f]{64}")
ADVISORY_ID = re.compile(r"GHSA-(?:[a-z0-9]{4}-){2}[a-z0-9]{4}")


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


def python_advisories(packages):
    query = urlencode({"ecosystem": "pip", "affects": ",".join(f"{name}@{version}" for name, version in sorted(packages)),
                       "per_page": 100})
    request = Request("https://api.github.com/advisories?" + query,
                      headers={"User-Agent": "Libration-road", "Accept": "application/vnd.github+json"})
    try:
        with urlopen(request, timeout=8) as response:
            advisories = json.load(response)
            more = 'rel="next"' in response.headers.get("Link", "")
        if not isinstance(advisories, list):
            return "Python advisories: unknown"
        identifiers = [item.get("ghsa_id") if isinstance(item, dict) else None for item in advisories]
        if any(not isinstance(item, str) or not ADVISORY_ID.fullmatch(item) for item in identifiers):
            return "Python advisories: unknown (incomplete advisory response)"
        suffix = " in the first page" if more else ""
        names = f" ({', '.join(sorted(set(identifiers)))})" if identifiers else ""
        return f"Python advisories: {len(advisories)} matches{suffix} for {len(packages)} locked versions{names}"
    except (OSError, ValueError, HTTPException):
        return "Python advisories: unknown (advisory API unavailable)"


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
