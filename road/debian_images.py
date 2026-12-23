"""Observe OSV matches for the published Debian package inventory of an exact image configuration."""
from http.client import HTTPException
import json
import re
from urllib.request import Request

from advisory_http import read_public


# This publisher revision records the image indices used for the shipping runtimes.
# A changed pin needs a matching publisher record before it can receive coverage.
REPO_INFO = "e444562d7ccf1753d8be414ec7b0b3186fd38f6e"
CONTENTS = "https://api.github.com/repos/docker-library/repo-info/contents/repos"
OSV = "https://api.osv.dev/v1/querybatch"
PIN = re.compile(r"(node|python):([A-Za-z0-9][A-Za-z0-9_.-]*)@(sha256:[0-9a-f]{64})")
IMAGE_ID = re.compile(r"^-\s+Image ID: `(sha256:[0-9a-f]{64})`$", re.M)
PACKAGE = re.compile(r"### `dpkg` source package: `([a-z0-9][a-z0-9+.-]*)=([0-9][0-9A-Za-z.+~:-]*)`")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*")


def read(request):
    # Bounded public metadata only. Neither the image nor its layers are downloaded.
    return read_public(request, 2_000_000)


def inventory(name, tag, digest):
    def published(kind):
        url = f"{CONTENTS}/{name}/{kind}/{tag}.md?ref={REPO_INFO}"
        req = Request(url, headers={"Accept": "application/vnd.github.raw+json", "User-Agent": "Libration-road"})
        return read(req).decode("utf-8")

    index, *platforms = published("remote").split("\n### ")
    if re.findall(rf"^\$ docker pull {name}@(sha256:[0-9a-f]{{64}})$", index, re.M) != [digest]:
        raise ValueError("publisher index differs from the lock")
    amd64 = [block for block in platforms if block.partition("\n")[0] == f"`{name}:{tag}` - linux; amd64"]
    if len(amd64) != 1 or not re.search(r"^RUN # debian\.sh --arch 'amd64' out/ 'trixie' '@[0-9]+'$", amd64[0], re.M):
        raise ValueError("no verified Debian 13 linux/amd64 platform")
    config = IMAGE_ID.findall(amd64[0])
    local = published("local")
    if len(config) != 1 or IMAGE_ID.findall(local) != config or "- Arch: `linux`/`amd64`" not in local.splitlines():
        raise ValueError("published inventory is for a different configuration")
    sections = local.split("## `dpkg` (`.deb`-based packages)\n")
    if len(sections) != 2:
        raise ValueError("no unique dpkg inventory")
    packages = {}
    for heading in sections[1].split("\n## ", 1)[0].splitlines():
        if heading.startswith("### "):
            match = PACKAGE.fullmatch(heading)
            if not match or match[1] in packages:
                raise ValueError("unrecognized or repeated source package in inventory")
            packages[match[1]] = match[2]
    if not packages:
        raise ValueError("empty dpkg inventory")
    return config[0], packages


def advisories(ref):
    pin = PIN.fullmatch(ref)
    if not pin:
        return [f"UNKNOWN OCI {ref}: no verified platform package inventory and advisory results for linux/amd64 or linux/arm64"]
    subject = f"{ref} linux/amd64 Debian:13 dpkg source packages"
    notes = []
    try:
        config, packages = inventory(*pin.groups())
        notes.append(f"OCI inventory {ref} linux/amd64: docker-library/repo-info@{REPO_INFO}, config {config}; OSV Debian:13")
        queries = [{"package": {"ecosystem": "Debian:13", "name": name}, "version": version}
                   for name, version in packages.items()]
        request = Request(OSV, data=json.dumps({"queries": queries}).encode(),
                          headers={"Content-Type": "application/json", "User-Agent": "Libration-road"})
        rows = json.loads(read(request))["results"]
        if not isinstance(rows, list) or len(rows) != len(queries):
            raise ValueError("OSV coverage count differs from the inventory")
        checked = matches = 0
        for (name, version), row in zip(packages.items(), rows, strict=True):
            label = f"{subject} {name}=={version}"
            if not isinstance(row, dict) or row.keys() - {"vulns", "next_page_token"}:
                notes.append(f"UNKNOWN OCI {label}: unrecognized OSV response")
                continue
            vulns = row.get("vulns", [])
            if not isinstance(vulns, list) or any(
                not isinstance(v, dict) or not isinstance(v.get("id"), str) or not IDENTIFIER.fullmatch(v["id"])
                for v in vulns
            ):
                notes.append(f"UNKNOWN OCI {label}: unusable OSV advisory identifiers")
                continue
            ids = sorted({v["id"] for v in vulns})
            matches += len(ids)
            if ids:
                notes.append(f"WARN OSV {label}: {', '.join(ids)}")
            if row.get("next_page_token"):
                notes.append(f"UNKNOWN OCI {label}: further OSV pages remain")
            else:
                checked += 1
        if checked == len(packages):
            notes.insert(0, f"OCI {subject}: {matches} OSV matches across {checked} exact source-package versions")
        else:
            notes.insert(0, f"UNKNOWN OCI {subject}: complete OSV responses for {checked} of {len(packages)} versions")
    except (OSError, HTTPException, ValueError, KeyError, TypeError):
        notes.append(f"UNKNOWN OCI {subject}: exact publisher inventory or sufficient OSV coverage unavailable")
    notes.append(f"UNKNOWN OCI {ref}: linux/arm64 inventory and linux/amd64 software outside dpkg were not assessed")
    return notes
