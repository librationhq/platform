"""Passive advisory observations for public dependency versions declared in the repository."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote
from urllib.request import Request

from advisory_http import public_routing, read_public
from advisory_names import PUBLIC_NAMES
import debian_images
from dependencies import LOCKS, external_images, locked_packages
from suite import image as service_image


NPM_LOCK = "web/package-lock.json"
# These published lock bytes qualify names for anonymous registry queries. A new name
# needs public provenance before this reader can send it anywhere.
BASELINES = {
    "PyPI": (LOCKS[0], "3141def0ac323e51ca08d0c8e3f137b680517348",
             "8fe7bdb74c02df35e8e23b448888edafd9c4c31cc8e8805a477a31b01e76ac1b"),
    "npm": (NPM_LOCK, "fd10b909c320099d606985165a712954b09965f6",
            "d4dc434f36deb8b2d0ca2082995e62f1cabc4a47e3977777c5c9fe76ec5153fd"),
}
NPM_NAME = re.compile(r"(?:@[a-z0-9_.-]+/)?[a-z0-9_.-]+")
NPM_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")
FAILURES = (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired)


def public_bytes(url, accept):
    request = Request(url, headers={"Accept": accept, "User-Agent": "Libration-road"})
    return read_public(request, 8_000_000)


def public_json(url, accept="application/json"):
    return json.loads(public_bytes(url, accept))


def npm_nodes(data):
    lock = json.loads(data)
    packages = lock["packages"]
    if lock["lockfileVersion"] not in (2, 3) or not isinstance(packages, dict) or "" not in packages:
        raise ValueError("unusable npm lock")
    nodes = defaultdict(list)
    unknown = 0
    for path, entry in packages.items():
        if path == "":
            continue
        # Only public tarball coordinates, with ordinary node_modules install paths.
        prefix, *names = path.split("node_modules/")
        names = [n.removesuffix("/") for n in names]
        if prefix or not names or not all(NPM_NAME.fullmatch(n) for n in names) or not isinstance(entry, dict):
            unknown += 1
            continue
        name, version = names[-1], entry.get("version")
        if not isinstance(version, str) or not NPM_VERSION.fullmatch(version) or entry.get("name", name) != name:
            unknown += 1
            continue
        tarball = f"https://registry.npmjs.org/{name}/-/{name.rsplit('/', 1)[-1]}-{version}.tgz"
        if entry.get("private") or entry.get("link") or entry.get("resolved") != tarball:
            unknown += 1
            continue
        nodes[name, version].append(path)
    return nodes, unknown


def public_pairs(tree, ecosystem):
    path, blob, digest = BASELINES[ecosystem]
    try:
        data = (tree / path).read_bytes()
    except FileNotFoundError:
        data = b""
    if hashlib.sha256(data).hexdigest() != digest:
        # A changed checkout can still have the verified public bytes in its local object store.
        # For a shallow checkout, the name-only registry catalogues below supply version evidence.
        blob_read = subprocess.run(["git", "-C", str(Path(__file__).resolve().parent),
                                    "cat-file", "blob", blob], capture_output=True, timeout=3,
                                   env={"PATH": os.environ.get("PATH", os.defpath), "GIT_NO_LAZY_FETCH": "1",
                                        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
                                        "GIT_TERMINAL_PROMPT": "0"})
        data = blob_read.stdout
        if blob_read.returncode or hashlib.sha256(data).hexdigest() != digest:
            return set()
    if ecosystem == "npm":
        nodes, unknown = npm_nodes(data)
        if unknown:
            raise ValueError("incomplete published npm input")
        return set(nodes)
    # Only this exact published CI lock is used here. The active locks use the normal hash reader.
    return set(re.findall(r"^([a-z0-9.-]+)(?:\[[^\]]+\])?==([^\s]+)", data.decode("utf-8"), re.M))


def qualified(ecosystem, requested, known):
    safe = set(requested) & known
    published_names = PUBLIC_NAMES[ecosystem] | {name for name, _ in known}
    changed = defaultdict(set)
    for name, version in set(requested) - safe:
        if name in published_names:
            changed[name].add(version)
    # Ask only for the already-public name; compare potentially unpublished versions locally.
    def published(item):
        name, versions = item
        escaped = quote(name, safe="")
        try:
            if ecosystem == "PyPI":
                data = public_json(f"https://pypi.org/pypi/{escaped}/json")
                if re.sub(r"[-_.]+", "-", data["info"]["name"]).lower() != name:
                    return []
                catalogue = data["releases"]
            else:
                data = public_json(f"https://registry.npmjs.org/{escaped}", "application/vnd.npm.install-v1+json")
                if data["name"] != name:
                    return []
                catalogue = data["versions"]
            if isinstance(catalogue, dict):
                return [(name, version) for version in versions if version in catalogue]
        except FAILURES:
            pass
        return []

    with ThreadPoolExecutor(max_workers=6) as pool:
        for releases in pool.map(published, changed.items()):
            safe.update(releases)
    return safe


def _version_advisories(package):
    name, version = package
    try:
        data = public_json(f"https://pypi.org/pypi/{quote(name, safe='')}/{quote(version, safe='')}/json")
        if re.sub(r"[-_.]+", "-", data["info"]["name"]).lower() != name or data["info"]["version"] != version:
            return None
        records = data["vulnerabilities"]
        if not isinstance(records, list):
            return None
        ids = [row["id"] for row in records if not row.get("withdrawn")]
        if any(not isinstance(i, str) or not re.fullmatch(r"[A-Za-z0-9-]+", i) for i in ids):
            return None
        return sorted(set(ids))
    except FAILURES:
        return None


def python_advisories(tree):
    locations = defaultdict(list)
    notes = []
    for path in LOCKS:
        try:
            for package in locked_packages(tree / path).items():
                locations[package].append(path)
        except FAILURES:
            notes.append(f"UNKNOWN PyPI {path}: wheel lock unavailable")
    try:
        known = public_pairs(tree, "PyPI")
    except FAILURES:
        known = set()
        notes.append("UNKNOWN PyPI: baseline qualification unavailable")
    safe = sorted(qualified("PyPI", locations, known))
    if len(safe) < len(locations):
        notes.append(f"UNKNOWN PyPI: {len(locations) - len(safe)} locked versions lack public qualification")
    with ThreadPoolExecutor(max_workers=8) as pool:
        matches = list(pool.map(_version_advisories, safe))
    checked = sum(row is not None for row in matches)
    if checked:
        notes.insert(0, f"PyPI exact releases: {sum(len(r) for r in matches if r is not None)} advisory matches "
                        f"across {checked} of {len(locations)} observed locked versions")
    for pair, ids in zip(safe, matches):
        label = f"PyPI {pair[0]}=={pair[1]} ({', '.join(locations[pair])})"
        if ids is None:
            notes.append(f"UNKNOWN {label}: exact-release response unavailable")
        elif ids:
            notes.append(f"WARN {label}: {', '.join(ids)}")
    return notes


def npm_audit(pairs, sandbox):
    # Build a public version-only snapshot. No project identifier, file path, user configuration
    # or dependency spec from the checkout goes to npm. Each name has one exact version per call.
    manifest = {"name": "npm", "private": True, "dependencies": pairs}
    entries = {"": manifest}
    entries.update({f"node_modules/{name}": {"version": version} for name, version in pairs.items()})
    (sandbox / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
    (sandbox / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": entries}), encoding="utf-8")
    user, global_config = sandbox / "user.npmrc", sandbox / "global.npmrc"
    user.touch()
    global_config.touch()
    env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": str(sandbox)}
    # Preserve the host's ordinary public-network route without supplying credentials
    # or private package-manager configuration to the npm child.
    env.update(public_routing())
    result = subprocess.run(
        ["npm", "audit", "--json", "--package-lock-only", "--ignore-scripts", "--audit-level=info",
         "--registry=https://registry.npmjs.org", "--include=dev", "--include=optional", "--include=peer",
         "--fetch-retries=0", "--fetch-timeout=8000", f"--cache={sandbox / 'cache'}",
         f"--userconfig={user}", f"--globalconfig={global_config}"],
        cwd=sandbox, env=env, capture_output=True, timeout=12,
    )
    data = json.loads(result.stdout)
    vulns = data["vulnerabilities"]
    total = data["metadata"]["vulnerabilities"]["total"]
    if (data.get("error") is not None or not isinstance(vulns, dict) or type(total) is not int
            or total != len(vulns) or result.returncode != int(total > 0)):
        raise ValueError("npm audit did not complete")
    return data


def node_advisories(tree):
    nodes, unknown = npm_nodes((tree / NPM_LOCK).read_bytes())
    notes = []
    try:
        known = public_pairs(tree, "npm")
    except FAILURES:
        known = set()
        notes.append("UNKNOWN npm: baseline qualification unavailable")
    safe = qualified("npm", nodes, known)
    known_names = PUBLIC_NAMES["npm"] | {name for name, _ in known}
    total_nodes = sum(map(len, nodes.values())) + unknown
    unknown += sum(len(paths) for pair, paths in nodes.items() if pair not in safe)
    if unknown:
        notes.append(f"UNKNOWN npm {NPM_LOCK}: {unknown} nodes lack public registry qualification")
    versions = defaultdict(list)
    for name, version in sorted(safe):
        versions[name].append(version)
    checked = affected = 0
    for index in range(max(map(len, versions.values()), default=0)):
        pairs = {name: values[index] for name, values in versions.items() if index < len(values)}
        try:
            with TemporaryDirectory(prefix="libration-audit-") as tmp:
                data = npm_audit(pairs, Path(tmp))
            count = data["metadata"]["dependencies"]["total"]
            vulns = data["vulnerabilities"]
            if not isinstance(vulns, dict):
                raise ValueError("unusable npm advisory response")
        except FAILURES:
            notes.append(f"UNKNOWN npm {NPM_LOCK}: unavailable advisory response for {len(pairs)} exact releases")
            continue
        complete = type(count) is int and count == len(pairs) and not (vulns.keys() - pairs.keys())
        for name in sorted(vulns.keys() & pairs.keys()):
            row = vulns[name]
            try:
                if row["name"] != name or row["nodes"] != [f"node_modules/{name}"] or not row["via"]:
                    raise ValueError("unmatched npm install location")
                ids = {item["source"] for item in row["via"]}
                if not all(type(i) is int and i > 0 for i in ids):
                    raise ValueError("invalid npm advisory ID")
            except FAILURES:
                complete = False
                continue
            paths = nodes[name, pairs[name]]
            places = [path if all(part.removesuffix("/") in known_names for part in path.split("node_modules/")[1:])
                      else "nested locked node" for path in paths]
            notes.append(f"WARN npm {name}=={pairs[name]} ({NPM_LOCK}: {', '.join(places)}): "
                         f"advisories {', '.join(str(i) for i in sorted(ids))}")
            affected += 1
        if complete:
            checked += sum(len(nodes[pair]) for pair in pairs.items())
        else:
            notes.append(f"UNKNOWN npm {NPM_LOCK}: incomplete advisory coverage for {len(pairs)} exact releases")
    if checked or affected:
        notes.insert(0, f"npm registry direct advisories: {affected} affected exact releases; complete responses "
                        f"for {checked} of {total_nodes} locked nodes ({NPM_LOCK})")
    return notes


def image_advisories(tree):
    notes = []
    try:
        bases = [(ref, "Dockerfile") for ref in external_images((tree / "Dockerfile").read_bytes().decode("utf-8"))]
    except FAILURES:
        bases = []
        notes.append("UNKNOWN OCI Dockerfile: external base declarations unavailable")
    try:
        bases.append((service_image(tree), "packages/spine/tests/db_util.py"))
    except (*FAILURES, SyntaxError, SystemExit):
        notes.append("UNKNOWN OCI packages/spine/tests/db_util.py: service declaration unavailable")
    for ref, path in dict.fromkeys(bases):
        match = re.fullmatch(r"(node:26-slim|python:3\.14-slim|pgvector/pgvector:pg18)@(sha256:[a-f0-9]{64})", ref)
        if match:
            notes.append(f"OCI declaration {path}: {ref}")
            notes.extend(debian_images.advisories(ref))
        else:
            notes.append(f"UNKNOWN OCI {path}: source not qualified for public inventory queries")
    return notes


def watch_offline(tree):
    """Offline structural and baseline qualification summary (no network or npm calls)."""
    tree = Path(tree)
    notes = ["offline mode (pass --live-advisories or ROAD_LIVE_ADVISORIES=1 for live queries)"]
    pypi_pkgs = {}
    for path in LOCKS:
        try:
            pypi_pkgs.update(locked_packages(tree / path))
        except FAILURES:
            notes.append(f"UNKNOWN PyPI {path}: wheel lock unavailable")
    if pypi_pkgs:
        try:
            pypi_baseline = public_pairs(tree, "PyPI")
            pypi_names = PUBLIC_NAMES["PyPI"] | {name for name, _ in pypi_baseline}
            unqualified = sorted(name for name in pypi_pkgs if name not in pypi_names)
            if unqualified:
                notes.append(f"UNKNOWN PyPI: {len(unqualified)} locked package names lack public qualification")
            else:
                notes.append(f"PyPI offline: {len(pypi_pkgs)} locked package names qualified")
        except FAILURES:
            notes.append("UNKNOWN PyPI: baseline qualification unavailable")
    try:
        nodes, unknown = npm_nodes((tree / NPM_LOCK).read_bytes())
        npm_baseline = public_pairs(tree, "npm")
        npm_names = PUBLIC_NAMES["npm"] | {name for name, _ in npm_baseline}
        unqualified_npm = sum(len(paths) for (name, _), paths in nodes.items() if name not in npm_names) + unknown
        if unqualified_npm:
            notes.append(f"UNKNOWN npm {NPM_LOCK}: {unqualified_npm} nodes lack public name qualification")
        else:
            notes.append(f"npm offline: {sum(map(len, nodes.values()))} locked node names qualified")
    except FAILURES:
        notes.append(f"UNKNOWN npm {NPM_LOCK}: lock unavailable")
    bases = []
    try:
        bases.extend((ref, "Dockerfile") for ref in external_images((tree / "Dockerfile").read_bytes().decode("utf-8")))
    except FAILURES:
        notes.append("UNKNOWN OCI Dockerfile: external base declarations unavailable")
    try:
        bases.append((service_image(tree), "packages/spine/tests/db_util.py"))
    except (*FAILURES, SyntaxError, SystemExit):
        notes.append("UNKNOWN OCI packages/spine/tests/db_util.py: service declaration unavailable")
    qualified_oci = 0
    for ref, path in dict.fromkeys(bases):
        if re.fullmatch(r"(node:26-slim|python:3\.14-slim|pgvector/pgvector:pg18)@(sha256:[a-f0-9]{64})", ref):
            qualified_oci += 1
        else:
            notes.append(f"UNKNOWN OCI {path}: source not qualified for public inventory queries")
    if qualified_oci:
        notes.append(
            f"OCI offline: {qualified_oci} base declarations match qualified repositories "
            "(digests/advisories not checked offline)"
        )
    return "note", "; ".join(notes)


def watch(tree):
    notes = [f"Advisory watch observed {datetime.now(timezone.utc).isoformat(timespec='seconds')}"]
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = {name: pool.submit(fn, Path(tree)) for name, fn in (
            ("PyPI", python_advisories), ("npm", node_advisories), ("OCI", image_advisories))}
        for name, job in jobs.items():
            try:
                notes.extend(job.result() or [f"UNKNOWN {name}: no qualifying inventory"])
            except FAILURES:
                notes.append(f"UNKNOWN {name}: source or locked inventory unavailable")
    return "note", "\n".join(notes)
