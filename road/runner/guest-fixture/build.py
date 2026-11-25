"""Assemble disposable synthetic VM images on the Mac without opening a device."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess


HERE = Path(__file__).resolve().parent
INPUTS = {"success": "completed", "failure": "queued", "missing": "omit"}


def newc(entries):
    archive = bytearray()
    for inode, (name, mode, contents) in enumerate((*entries, ("TRAILER!!!", 0, b"")), 1):
        name = name.encode("ascii") + b"\0"
        links = 2 if stat.S_ISDIR(mode) else 1
        fields = (inode, mode, 0, 0, links, 0, len(contents), 0, 0, 0, 0, len(name), 0)
        archive.extend(b"070701" + b"".join(f"{field:08x}".encode("ascii") for field in fields))
        archive.extend(name)
        archive.extend(b"\0" * (-len(archive) % 4))
        archive.extend(contents)
        archive.extend(b"\0" * (-len(archive) % 4))
    return archive


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def vendor_files(folder, expected_digest):
    inventory = folder / "vendor.json"
    if folder.is_symlink() or inventory.is_symlink() or not inventory.is_file():
        raise ValueError("expected a regular vendor manifest")
    contents = inventory.read_bytes()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_digest) or sha256(contents) != expected_digest:
        raise ValueError("vendor manifest digest mismatch")
    manifest = json.loads(contents)["files"]
    if not isinstance(manifest, dict):
        raise ValueError("expected a digest inventory object")
    required = {"kernel.img", "busybox"}
    modules = sorted(manifest.keys() - required)
    if not required <= manifest.keys() or modules != [f"modules/{index:03}.ko" for index in range(len(modules))]:
        raise ValueError("unexpected vendor file inventory")
    verified = {}
    for name in sorted(manifest):
        path = folder / name
        if (not path.is_file() or path.is_symlink() or path.parent.is_symlink() or
                not 0 < path.stat().st_size <= 64 * 1024 * 1024):
            raise ValueError(f"invalid vendor file {name}")
        data = path.read_bytes()
        if sha256(data) != manifest[name]:
            raise ValueError(f"vendor digest mismatch for {name}")
        verified[name] = data
    return verified


def build(output, vendor, vendor_sha):
    files = vendor_files(vendor, vendor_sha) if vendor else {}
    output.mkdir(mode=0o700)
    root = output / "root.raw"
    with root.open("xb") as disk:
        disk.truncate(2880 * 512)
    subprocess.run(["/sbin/newfs_msdos", "-f", "1440", "-I", "0x4c524154", "-O", "LIBRVM", root], check=True)
    for scenario, status in INPUTS.items():
        padded = f"LIBRATION-FIXTURE-1 {status}\n".encode("ascii").ljust(512, b"\0")
        (output / f"{scenario}.raw").write_bytes(padded)

    entries = [(name, stat.S_IFDIR | 0o755, b"") for name in ("bin", "dev", "modules", "mnt", "proc", "sys")]
    entries.extend((name, stat.S_IFREG | 0o755, (HERE / source).read_bytes())
                   for name, source in (("init", "init.sh"), ("witness.sh", "witness.sh")))
    if vendor:
        (output / "kernel.img").write_bytes(files.pop("kernel.img"))
        entries.append(("bin/busybox", stat.S_IFREG | 0o755, files.pop("busybox")))
        entries.extend((name, stat.S_IFREG | 0o644, data) for name, data in files.items())
        archive = output / "initrd.img"
    else:
        archive = output / "initrd-source.cpio.gz"
    archive.write_bytes(gzip.compress(newc(entries), mtime=0))

    lines = []
    for file in sorted(output.iterdir()):
        file.chmod(0o444)
        lines.append(f"{sha256(file.read_bytes())}  {file.name}\n")
    sums = output / "SHA256SUMS"
    sums.write_text("".join(lines), encoding="ascii")
    sums.chmod(0o444)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="fresh directory created by this build")
    parser.add_argument("--vendor", type=Path, help="reviewed package staging with its authenticated digest inventory")
    parser.add_argument("--vendor-sha256", help="approved SHA-256 of the staging vendor.json")
    args = parser.parse_args()
    if (args.vendor is None) != (args.vendor_sha256 is None):
        parser.error("--vendor and --vendor-sha256 must be given together")
    try:
        build(args.output.resolve(), args.vendor, args.vendor_sha256)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"guest-fixture: {error}\n")


if __name__ == "__main__":
    main()
