"""Check package locks and report advisory matches without blocking on the watch."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


if __package__:
    from . import debian_images, suite
else:
    import debian_images, suite  # road/check-fast runs as a script


LOCKS = ("road/requirements.txt", "packages/spine/requirements-runtime.txt")
OPTIONS = {"--require-hashes", "--only-binary=:all:"}
PIN = re.compile(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?==([0-9][A-Za-z0-9_.!+-]*)")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[^@\s]+@sha256:[0-9a-f]{64}")
ADVISORY_ID = re.compile(r"[A-Za-z0-9-]+")
NPM_NAME = re.compile(r"(?:@[a-z0-9_.-]+/)?[a-z0-9_.-]+")
NPM_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
NPM_LOCK = "web/package-lock.json"
IMAGE_REFERENCE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/:@-]*")


def python_name(name):
    return re.sub(r"[-_.]+", "-", name).lower()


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
        name = python_name(pin[1])
        if name in pins:
            raise ValueError(f"{path.name} repeats {name}")
        pins[name] = pin[2]
    if options != OPTIONS or not pins:
        raise ValueError(f"{path.name} needs pinned wheels and hash-required installation")
    return pins


def docker_bases(tree):
    dockerfile = (tree / "Dockerfile").read_text(encoding="utf-8")
    return re.findall(r"^[ \t]*FROM[ \t]+(?:--platform=\S+[ \t]+)?(\S+)", dockerfile, re.I | re.M)


def check_locks(tree):
    tree = Path(tree)
    for name in LOCKS:
        try:
            locked_packages(tree / name)
        except (OSError, ValueError) as exc:
            return "FAIL", f"{name}: {exc}"
    images = docker_bases(tree)
    if not images or any(image.lower() != "scratch" and not IMAGE.fullmatch(image) for image in images):
        return "FAIL", "Dockerfile base images need a SHA-256 digest"
    try:
        database = suite.image(tree)
    except (OSError, SyntaxError, SystemExit):
        return "FAIL", "the test database image must be a static image reference with a SHA-256 digest"
    if not IMAGE.fullmatch(database):
        return "FAIL", "the test database image needs a SHA-256 digest"
    return "ok", "both Python locks require wheel hashes and the base and test database images carry digests"


def _version_advisories(package):
    name, version = package
    url = f"https://pypi.org/pypi/{quote(name, safe='')}/{quote(version, safe='')}/json"
    request = Request(url, headers={"User-Agent": "Libration-road", "Accept": "application/json",
                                    "Cache-Control": "no-cache"})
    try:
        with urlopen(request, timeout=8) as response:
            evidence = json.load(response)
        identity = evidence["info"]
        if python_name(identity["name"]) != name or identity["version"] != version:
            return None
        advisories = evidence["vulnerabilities"]
        if not isinstance(advisories, list) or any(not isinstance(item, dict) for item in advisories):
            return None
        identifiers = [item.get("id") for item in advisories if not item.get("withdrawn")]
        if any(not isinstance(item, str) or not ADVISORY_ID.fullmatch(item) for item in identifiers):
            return None
        return sorted(set(identifiers))
    except (OSError, ValueError, KeyError, TypeError, HTTPException):
        return None


def python_advisories(tree):
    inventory = defaultdict(list)
    notes = []
    for path in LOCKS:
        try:
            for package in locked_packages(tree / path).items():
                inventory[package].append(path)
        except (OSError, ValueError):
            notes.append(f"UNKNOWN PyPI: {path} could not be read as a hash lock")
    packages = sorted(inventory)
    with ThreadPoolExecutor(max_workers=8) as pool:
        evidence = list(pool.map(_version_advisories, packages))
    checked = sum(ids is not None for ids in evidence)
    total = sum(len(ids) for ids in evidence if ids is not None)
    if checked:
        notes.insert(0, f"PyPI: {total} advisory matches across {checked} checked locked versions")
    for (name, version), ids in zip(packages, evidence):
        subject = f"PyPI {name}=={version} ({', '.join(inventory[name, version])})"
        if ids is None:
            notes.append(f"UNKNOWN {subject}: no usable exact-release response")
        elif ids:
            notes.append(f"WARN {subject}: {', '.join(ids)}")
    return notes


def _registry_lock(sandbox):
    lock = json.loads((sandbox / "package-lock.json").read_bytes())
    packages = lock["packages"]
    if lock["lockfileVersion"] not in (2, 3) or not isinstance(packages, dict) or "" not in packages:
        raise ValueError("npm lock does not describe installed package nodes")
    for path, package in packages.items():
        if path == "":
            continue
        installed = path.rsplit("node_modules/", 1)
        resolved = urlsplit(package["resolved"])
        if (len(installed) != 2 or not NPM_NAME.fullmatch(installed[1])
                or not NPM_VERSION.fullmatch(package["version"])
                or resolved.scheme != "https" or resolved.netloc != "registry.npmjs.org"):
            raise ValueError("npm lock contains a package outside the public registry watch")
    return packages


def _npm_snapshot(tree, sandbox):
    for name in ("package.json", "package-lock.json"):
        (sandbox / name).write_bytes((tree / "web" / name).read_bytes())
    packages = _registry_lock(sandbox)
    # Audit only the snapshot and use public npm registry configuration.
    user, global_config = sandbox / "user.npmrc", sandbox / "global.npmrc"
    user.touch()
    global_config.touch()
    env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": str(sandbox)}
    # Preserve the host's ordinary public-network route without supplying credentials
    # or private package-manager configuration to the npm child.
    for name in ("http_proxy", "https_proxy", "all_proxy", "no_proxy"):
        for key in (name, name.upper()):
            if key not in os.environ:
                continue
            value = os.environ[key]
            if name != "no_proxy":
                route = urlsplit(value)
                if (route.scheme not in ("http", "https") or not route.hostname or route.username is not None
                        or route.password is not None or route.query or route.fragment or route.path not in ("", "/")):
                    continue
            env[key] = value
    result = subprocess.run(
        ["npm", "audit", "--json", "--package-lock-only", "--ignore-scripts", "--audit-level=info",
         "--registry=https://registry.npmjs.org", "--include=dev", "--include=optional", "--include=peer",
         "--fetch-retries=0", "--fetch-timeout=8000", f"--cache={sandbox / 'cache'}",
         f"--userconfig={user}", f"--globalconfig={global_config}"],
        cwd=sandbox, env=env, capture_output=True, timeout=12,
    )
    return result, packages


def _npm_versions(packages, name, nodes):
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("audit returned no affected install locations")
    versions = set()
    for path in nodes:
        package = packages[path]
        identity = package.get("name", path.rsplit("node_modules/", 1)[-1])
        version = package["version"]
        if identity != name or not NPM_VERSION.fullmatch(version):
            raise ValueError("audit node did not resolve to an exact lock version")
        versions.add(version)
    return sorted(versions)


def _npm_sources(via):
    if not isinstance(via, list) or not via:
        raise ValueError("audit returned no advisory source")
    labels = set()
    for item in via:
        if isinstance(item, str) and NPM_NAME.fullmatch(item):
            labels.add(f"via {item}")
        elif isinstance(item, dict) and type(item.get("source")) is int and item["source"] > 0:
            labels.add(f"advisory {item['source']}")
        else:
            raise ValueError("audit returned an unrecognized advisory source")
    return sorted(labels)


def node_advisories(tree):
    try:
        with TemporaryDirectory(prefix="libration-npm-audit-") as folder:
            sandbox = Path(folder)
            result, packages = _npm_snapshot(tree, sandbox)
        data = json.loads(result.stdout)
        vulnerabilities = data["vulnerabilities"]
        total = data["metadata"]["vulnerabilities"]["total"]
        if (data.get("error") is not None or not isinstance(vulnerabilities, dict) or type(total) is not int
                or total != len(vulnerabilities) or result.returncode != int(total > 0)):
            raise ValueError("audit did not complete with consistent totals")
        count = data["metadata"]["dependencies"]["total"]
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError, AttributeError):
        return [f"UNKNOWN npm registry ({NPM_LOCK}): audit or exact lock evidence unavailable"]

    expected = len(packages) - 1
    if type(count) is int and count == expected:
        notes = [f"npm registry: {total} affected packages reported across {count} locked nodes ({NPM_LOCK})"]
    else:
        notes = [f"UNKNOWN npm registry ({NPM_LOCK}): audit coverage count did not match {expected} locked nodes"]
    for name, vulnerability in sorted(vulnerabilities.items()):
        try:
            if not NPM_NAME.fullmatch(name) or vulnerability["name"] != name:
                raise ValueError("audit package name is invalid")
            versions = _npm_versions(packages, name, vulnerability["nodes"])
            sources = _npm_sources(vulnerability["via"])
        except (ValueError, KeyError, TypeError, AttributeError):
            label = name if NPM_NAME.fullmatch(name) else "unrecognized package"
            notes.append(f"UNKNOWN npm registry {label}: audit did not resolve to exact lock evidence")
            continue
        versions = ", ".join(f"{name}=={version}" for version in versions)
        notes.append(f"WARN npm registry {versions}: {'; '.join(sources)} (package-level audit sources)")
    return notes


def image_advisories(tree):
    references = defaultdict(list)
    notes = []
    try:
        bases = docker_bases(tree)
        if not bases:
            raise ValueError("no Dockerfile base image")
        for ref in bases:
            if ref.lower() != "scratch":
                references[ref].append("Dockerfile")
    except (OSError, ValueError):
        notes.append("UNKNOWN OCI Dockerfile: base image references unavailable")
    service = "packages/spine/tests/db_util.py"
    try:
        references[suite.image(tree)].append(service)
    except (OSError, ValueError, SyntaxError, SystemExit):
        notes.append(f"UNKNOWN OCI {service}: service image reference unavailable")
    for ref, paths in sorted(references.items()):
        declared_at = ", ".join(paths)
        if not IMAGE_REFERENCE.fullmatch(ref):
            notes.append(f"UNKNOWN OCI ({declared_at}): invalid image reference")
            continue
        if not IMAGE.fullmatch(ref):
            notes.append(f"UNKNOWN OCI {ref} ({declared_at}): missing immutable digest and advisory evidence")
            continue
        notes.extend(debian_images.advisories(ref))
    return notes


def watch(tree):
    tree = Path(tree)
    with ThreadPoolExecutor(max_workers=3) as pool:
        python = pool.submit(python_advisories, tree)
        node = pool.submit(node_advisories, tree)
        images = pool.submit(image_advisories, tree)
        notes = python.result() + node.result() + images.result()
    observed = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return "note", "\n".join([f"Advisory watch observed {observed}", *notes])
