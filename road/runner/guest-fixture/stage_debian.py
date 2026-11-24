"""Stage boot bytes from two already authenticated Debian arm64 packages on Linux."""

import argparse
import gzip
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import struct
import subprocess
import tarfile
import tempfile

from build import sha256


RELEASE = "6.12.117+deb13-cloud-arm64"
KERNEL = (f"linux-image-{RELEASE}", "6.12.117-1", "arm64")
BUSYBOX = ("busybox-static", "1:1.37.0-6+b9", "arm64")
BUSYBOX_SHA = "c833be48abfa16bc19c4966ec93e289ff1ce5d2f1476cad3a57bd105378cd15c"
MODULE_SUFFIX = re.compile(r"\.ko(?:\.(?:xz|zst|gz))?$")


def inspect_package(path, expected, digest):
    if sha256(path.read_bytes()) != digest:
        raise ValueError(f"Debian package digest mismatch for {expected[0]}")
    fields = subprocess.check_output([
        "dpkg-deb", r"--showformat=${Package}\n${Version}\n${Architecture}\n", "--show", path,
    ], text=True)
    if tuple(fields.splitlines()) != expected:
        raise ValueError(f"unexpected Debian package identity for {expected[0]}")


def staged_name(name, kernel):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("unsafe archive member path")
    name = path.as_posix()
    if not kernel:
        return "busybox" if name in ("bin/busybox", "usr/bin/busybox") else None
    if name in (f"boot/vmlinuz-{RELEASE}", f"boot/config-{RELEASE}"):
        return name
    name = name.removeprefix("usr/")
    if name.startswith(f"lib/modules/{RELEASE}/") and (
            MODULE_SUFFIX.search(name) or PurePosixPath(name).name in
            {"modules.builtin", "modules.builtin.modinfo", "modules.order"}):
        return name
    return None


def read_package(package, destination, *, kernel):
    with subprocess.Popen(["dpkg-deb", "--fsys-tarfile", package], stdout=subprocess.PIPE) as source:
        with source.stdout, tarfile.open(fileobj=source.stdout, mode="r|") as archive:
            for entry in archive:
                name = staged_name(entry.name, kernel)
                if name is None:
                    continue
                if not entry.isfile() or not 0 < entry.size <= 64 * 1024 * 1024:
                    raise ValueError("expected bounded regular Debian archive member")
                target = destination / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as output, archive.extractfile(entry) as reader:
                    output.write(reader.read())
            while source.stdout.read(65536):
                pass
        if source.wait() != 0:
            raise ValueError("dpkg-deb could not read the authenticated package")


def drivers(stage, config):
    required = {
        "VIRTIO_BLK": "virtio_blk", "VFAT_FS": "vfat", "NLS_CODEPAGE_437": "nls_cp437",
        "NLS_ISO8859_1": "nls_iso8859-1",
    }
    def enabled(feature):
        return config.get(f"CONFIG_{feature}") in ("y", "m")

    transport = [name for key, name in (("VIRTIO_PCI", "virtio_pci"), ("VIRTIO_MMIO", "virtio_mmio"))
                 if enabled(key)]
    if not transport or not all(enabled(key) for key in required):
        raise ValueError("pinned kernel lacks a required fixture block or FAT driver")
    if any(config.get(f"CONFIG_{key}") != "y" for key in ("DEVTMPFS", "SYSFS", "BLK_DEV_INITRD", "RD_GZIP")):
        raise ValueError("pinned kernel lacks required built-in initramfs support")
    subprocess.run(["depmod", "-b", stage, RELEASE], check=True)
    empty_modprobe = stage / "empty-modprobe"
    empty_modprobe.mkdir()
    ordered = {}
    for name in (*transport, *required.values()):
        dependencies = subprocess.check_output(
            ["modprobe", "-C", empty_modprobe, "-d", stage, "-S", RELEASE, "--show-depends", name], text=True,
        )
        if not dependencies.strip():
            raise ValueError(f"no trusted kernel metadata for {name}")
        for line in dependencies.splitlines():
            fields = line.split()
            if len(fields) == 2 and fields[0] == "builtin":
                continue
            if len(fields) != 2 or fields[0] != "insmod":
                raise ValueError("unexpected modprobe output")
            path = Path(fields[1]).resolve(strict=True)
            if not path.is_relative_to(stage / "lib" / "modules" / RELEASE) or not MODULE_SUFFIX.search(path.name):
                raise ValueError("module path is outside the verified package")
            ordered[path] = None
    return ordered


def uncompress_module(path):
    match path.suffix:
        case ".xz":
            return lzma.decompress(path.read_bytes())
        case ".gz":
            return gzip.decompress(path.read_bytes())
        case ".zst":
            return subprocess.check_output(["zstd", "--decompress", "--stdout", "--quiet", path])
        case _:
            return path.read_bytes()


def static_arm64(data):
    if len(data) < 64 or data[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", data, 18)[0] != 183:
        return False
    start = struct.unpack_from("<Q", data, 32)[0]
    size, count = struct.unpack_from("<HH", data, 54)
    if start < 64 or size != 56 or not count or start + count * size > len(data):
        return False
    segments = {struct.unpack_from("<I", data, start + index * size)[0] for index in range(count)}
    return 1 in segments and 3 not in segments


def stage_vendor(output, kernel, busybox, kernel_sha):
    if not re.fullmatch(r"[0-9a-f]{64}", kernel_sha):
        raise ValueError("expected one pinned authenticated kernel package SHA-256")
    inspect_package(kernel, KERNEL, kernel_sha)
    inspect_package(busybox, BUSYBOX, BUSYBOX_SHA)
    with tempfile.TemporaryDirectory(prefix="debian-fixture-", dir=output.parent) as temporary:
        stage = Path(temporary).resolve()
        read_package(kernel, stage, kernel=True)
        read_package(busybox, stage, kernel=False)
        config_file = stage / "boot" / f"config-{RELEASE}"
        config = dict(line.split("=", 1) for line in config_file.read_text().splitlines()
                      if line.startswith("CONFIG_") and "=" in line)
        image = (stage / "boot" / f"vmlinuz-{RELEASE}").read_bytes()
        if image.startswith(b"\x1f\x8b"):
            image = gzip.decompress(image)
        if image[56:60] != b"ARM\x64":
            raise ValueError("expected a Linux arm64 kernel Image")
        shell = (stage / "busybox").read_bytes()
        if not static_arm64(shell):
            raise ValueError("expected an arm64 static BusyBox executable")
        files = {"kernel.img": image, "busybox": shell}
        files.update((f"modules/{index:03}.ko", uncompress_module(path))
                     for index, path in enumerate(drivers(stage, config)))
        output.mkdir(mode=0o700)
        for name, contents in files.items():
            target = output / name
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(contents)
            target.chmod(0o444)
        inventory = {"packages": {KERNEL[0]: kernel_sha, BUSYBOX[0]: BUSYBOX_SHA},
                     "files": {name: sha256(contents) for name, contents in files.items()}}
        manifest = output / "vendor.json"
        manifest.write_text(json.dumps(inventory, indent=2, sort_keys=True) + "\n")
        manifest.chmod(0o444)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel", type=Path)
    parser.add_argument("busybox", type=Path)
    parser.add_argument("kernel_sha256")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        stage_vendor(args.output.resolve(), args.kernel, args.busybox, args.kernel_sha256)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"guest-fixture: {error}\n")


if __name__ == "__main__":
    main()
