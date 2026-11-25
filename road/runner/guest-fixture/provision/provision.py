"""Build an authenticated Debian fixture bundle or verify and unpack its transfer."""

import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

FIXTURE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FIXTURE))
from build import vendor_files
from stage_debian import BUSYBOX, BUSYBOX_SHA, KERNEL, stage_vendor


ARCHIVE = "guest-fixture-arm64.tar.gz"
REVISION = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
MEMBER = re.compile(r"(?:provenance\.json|vendor/(?:vendor\.json|kernel\.img|busybox|modules/[0-9]{3}\.ko))")
MAX_MEMBER = 64 * 1024 * 1024
MAX_BUNDLE = 128 * 1024 * 1024
MAX_MEMBERS = 64
KEYRING = Path("/usr/share/keyrings/debian-archive-keyring.gpg")
INRELEASE = (
    "deb.debian.org_debian_dists_trixie_InRelease",
    "deb.debian.org_debian-security_dists_trixie-security_InRelease",
)


def digest_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def digest_valid(value):
    return isinstance(value, str) and DIGEST.fullmatch(value) is not None


def archive_digest(text, identity):
    """Read only a single exact identity from the fresh authenticated indexes."""
    name, version, arch = identity
    hashes = set()
    relevant = {"Package", "Version", "Architecture", "SHA256"}
    for paragraph in text.split("\n\n"):
        fields = {}
        for line in paragraph.splitlines():
            key, separator, value = line.partition(": ")
            if separator and key in relevant:
                if key in fields:
                    raise ValueError("duplicate Debian package index field")
                fields[key] = value
        actual = (fields.get("Package"), fields.get("Version"), fields.get("Architecture"))
        if actual != identity:
            continue
        digest = fields.get("SHA256")
        if not digest_valid(digest):
            raise ValueError(f"invalid authenticated index SHA-256 for {name}")
        hashes.add(digest)
    if not hashes:
        raise ValueError(f"pinned Debian package unavailable: {name} {version} {arch}")
    if len(hashes) != 1:
        raise ValueError(f"ambiguous authenticated index SHA-256 for {name}")
    return hashes.pop()


def provenance_record(revision, package_sha, release_sha):
    record = {
        "kind": "libration-guest-fixture-debian-13-arm64-v1",
        "source_revision": revision,
        "packages": {
            name: {"version": version, "arch": arch, "sha256": package_sha[name]}
            for name, version, arch in (KERNEL, BUSYBOX)
        },
        "signed_inrelease_sha256": release_sha,
    }
    validate_provenance(record, package_sha)
    return record


def validate_provenance(record, package_sha):
    if (set(record) != {"kind", "source_revision", "packages", "signed_inrelease_sha256"} or
            record["kind"] != "libration-guest-fixture-debian-13-arm64-v1" or
            not isinstance(record["source_revision"], str) or
            not REVISION.fullmatch(record["source_revision"])):
        raise ValueError("unexpected bundle provenance")
    expected = {KERNEL[0], BUSYBOX[0]}
    if set(record["packages"]) != expected or set(package_sha) != expected:
        raise ValueError("unexpected Debian package inventory")
    for name, version, arch in (KERNEL, BUSYBOX):
        digest = package_sha[name]
        if not digest_valid(digest) or record["packages"][name] != {
                "version": version, "arch": arch, "sha256": digest}:
            raise ValueError("unexpected Debian package provenance")
    if package_sha[BUSYBOX[0]] != BUSYBOX_SHA:
        raise ValueError("BusyBox SHA-256 differs from the protected fixture pin")
    releases = record["signed_inrelease_sha256"]
    if set(releases) != set(INRELEASE) or not all(map(digest_valid, releases.values())):
        raise ValueError("unexpected signed Debian release inventory")


def seal(vendor, provenance, output):
    manifest_bytes = (vendor / "vendor.json").read_bytes()
    vendor_payload = vendor_files(vendor, hashlib.sha256(manifest_bytes).hexdigest())
    validate_provenance(provenance, json.loads(manifest_bytes)["packages"])
    files = {f"vendor/{name}": body for name, body in vendor_payload.items()}
    files["vendor/vendor.json"] = manifest_bytes
    files["provenance.json"] = (json.dumps(provenance, sort_keys=True, indent=2) + "\n").encode()
    if len(files) > MAX_MEMBERS or sum(map(len, files.values())) > MAX_BUNDLE:
        raise ValueError("vendor payload exceeds bundle limits")
    with output.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream, mode="wb", filename="", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.USTAR_FORMAT) as archive:
                for name, data in sorted(files.items()):
                    entry = tarfile.TarInfo(name)
                    entry.mode = 0o444
                    entry.size = len(data)
                    archive.addfile(entry, io.BytesIO(data))
    output.chmod(0o444)
    return digest_file(output)


def publish(output, prepared):
    """Reserve the new directory only after verification has completed."""
    output.mkdir(mode=0o700)
    moved = []
    try:
        for source in prepared.iterdir():
            target = output / source.name
            source.rename(target)
            moved.append(target)
    except OSError:
        for path in moved:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
        output.rmdir()
        raise


def unpack(bundle, expected_sha, output):
    if (not bundle.is_file() or bundle.is_symlink() or bundle.stat().st_size > MAX_BUNDLE or
            not digest_valid(expected_sha)):
        raise ValueError("expected a bounded regular bundle and independent SHA-256")
    with tempfile.TemporaryDirectory(prefix="guest-transfer-", dir=output.parent) as temporary:
        work = Path(temporary)
        staged_bundle = work / ARCHIVE
        with bundle.open("rb") as stream, staged_bundle.open("xb") as private:
            private.write(stream.read(MAX_BUNDLE + 1))
        if staged_bundle.stat().st_size > MAX_BUNDLE or digest_file(staged_bundle) != expected_sha:
            raise ValueError("bundle SHA-256 mismatch")
        staged = work / "extracted"
        (staged / "vendor").mkdir(parents=True, mode=0o700)
        entries = set()
        total = 0
        with tarfile.open(staged_bundle, mode="r|gz") as archive:
            for entry in archive:
                total += entry.size
                if (not MEMBER.fullmatch(entry.name) or entry.name in entries or
                        not entry.isreg() or not 0 < entry.size <= MAX_MEMBER or
                        len(entries) >= MAX_MEMBERS or total > MAX_BUNDLE):
                    raise ValueError("unexpected bundle member")
                entries.add(entry.name)
                path = staged / entry.name
                path.parent.mkdir(exist_ok=True, mode=0o700)
                with archive.extractfile(entry) as source, path.open("xb") as target:
                    shutil.copyfileobj(source, target)
                path.chmod(0o444)
        manifest = staged / "vendor" / "vendor.json"
        vendor_sha = digest_file(manifest)
        inventory = vendor_files(staged / "vendor", vendor_sha)
        if entries != {"provenance.json", "vendor/vendor.json", *(f"vendor/{name}" for name in inventory)}:
            raise ValueError("bundle does not match its vendor inventory")
        validate_provenance(json.loads((staged / "provenance.json").read_bytes()),
                            json.loads(manifest.read_bytes())["packages"])
        publish(output, staged)
    return vendor_sha


def apt_download(work):
    lists, packages = work / "lists", work / "packages"
    lists.mkdir()
    packages.mkdir()
    (work / "cache").mkdir()
    sources = work / "sources.list"
    sources.write_text(
        f"deb [arch=arm64 signed-by={KEYRING}] https://deb.debian.org/debian trixie main\n"
        f"deb [arch=arm64 signed-by={KEYRING}] https://deb.debian.org/debian-security trixie-security main\n"
    )
    config = work / "apt.conf"
    config.write_text(f'''
Dir::Etc::main "/dev/null";
Dir::Etc::parts "-";
Dir::Etc::sourcelist "{sources}";
Dir::Etc::sourceparts "-";
Dir::State::lists "{lists}";
Dir::State::status "/dev/null";
Dir::Cache "{work}/cache";
APT::Architecture "arm64";
APT::Architectures {{ "arm64"; }};
APT::Get::AllowUnauthenticated "false";
APT::Update::Error-Mode "any";
Acquire::AllowInsecureRepositories "false";
Acquire::AllowDowngradeToInsecureRepositories "false";
Acquire::Check-Date "true";
Acquire::Check-Valid-Until "true";
Acquire::Languages "none";
''')
    environment = {"LC_ALL": "C", "PATH": "/usr/sbin:/usr/bin:/sbin:/bin",
                   "HOME": str(work), "APT_CONFIG": str(config)}

    def apt(tool, *args):
        return subprocess.check_output([f"/usr/bin/{tool}", *args], cwd=packages,
                                       env=environment, text=True)

    apt("apt-get", "update")
    release_sha = {name: digest_file(lists / name) for name in INRELEASE}
    package_sha = {}
    names = []
    for identity in (KERNEL, BUSYBOX):
        name, version, arch = identity
        package_sha[name] = archive_digest(apt("apt-cache", "show", f"{name}:{arch}"), identity)
        names.append(f"{name}:{arch}={version}")
    if package_sha[BUSYBOX[0]] != BUSYBOX_SHA:
        raise ValueError("authenticated BusyBox SHA-256 differs from the protected fixture pin")
    apt("apt-get", "download", *names)
    downloaded = list(packages.glob("*.deb"))
    if len(downloaded) != len(names):
        raise ValueError("unexpected number of exact Debian package downloads")

    def package_for(name):
        matches = [path for path in downloaded if path.name.startswith(f"{name}_")]
        if len(matches) != 1:
            raise ValueError(f"unexpected Debian download filename for {name}")
        return matches[0]

    return package_for(KERNEL[0]), package_for(BUSYBOX[0]), package_sha, release_sha


def build(revision, output):
    if (sys.platform != "linux" or platform.machine() != "aarch64" or
            platform.freedesktop_os_release().get("ID") != "debian" or
            platform.freedesktop_os_release().get("VERSION_ID") != "13"):
        raise ValueError("build requires native Debian 13 arm64")
    if os.getuid() == 0 or os.geteuid() == 0:
        raise ValueError("build requires an unprivileged container user")
    if not REVISION.fullmatch(revision):
        raise ValueError("expected one protected source revision")
    if not KEYRING.is_file():
        raise ValueError("Debian archive keyring is missing")
    if output.exists() or output.is_symlink():
        raise ValueError("output already exists")
    with tempfile.TemporaryDirectory(prefix="guest-provision-", dir=output.parent) as temporary:
        work = Path(temporary).resolve()
        vendor = work / "vendor"
        kernel, busybox, package_sha, release_sha = apt_download(work)
        stage_vendor(vendor, kernel, busybox, package_sha[KERNEL[0]])
        prepared = work / "release"
        prepared.mkdir()
        bundle = prepared / ARCHIVE
        bundle_sha = seal(vendor, provenance_record(revision, package_sha, release_sha), bundle)
        checksum = prepared / "SHA256SUMS"
        checksum.write_text(f"{bundle_sha}  {ARCHIVE}\n")
        checksum.chmod(0o444)
        vendor_sha = digest_file(vendor / "vendor.json")
        publish(output, prepared)
    return bundle_sha, vendor_sha


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(required=True, dest="command")
    build_parser = subcommands.add_parser("build")
    build_parser.add_argument("revision")
    build_parser.add_argument("output", type=Path)
    unpack_parser = subcommands.add_parser("unpack")
    unpack_parser.add_argument("bundle", type=Path)
    unpack_parser.add_argument("sha256")
    unpack_parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "build":
            bundle_sha, vendor_sha = build(args.revision, args.output)
            state = "built"
        else:
            bundle_sha = args.sha256
            vendor_sha = unpack(args.bundle, bundle_sha, args.output)
            state = "unpacked"
    except (OSError, ValueError, TypeError, AttributeError, KeyError, EOFError,
            subprocess.CalledProcessError, tarfile.TarError) as error:
        parser.exit(1, f"guest-provision: {error}\n")
    print(f"guest-provision status={state} bundle_sha256={bundle_sha} vendor_sha256={vendor_sha}")


if __name__ == "__main__":
    main()
