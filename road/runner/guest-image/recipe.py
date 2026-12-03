"""Build the protected one-job ARM64 Linux image from approved input bytes."""

import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import posixpath
import re
import shlex
import shutil
import stat
import subprocess
import tarfile
import tempfile


HERE = Path(__file__).resolve().parent
DATABASE = "pgvector/pgvector:pg18"
WORKLOAD = "libration-workload:offline"
GIB = 1024**3
ROOT_SIZE = 8 * GIB
ASSETS = {"apt.sources", "python-prefix.tar.gz", "node-prefix.tar.gz", "wheelhouse.tar.gz", "npm-cache.tar.gz",
          "postgres.tar", "apt-debs.tar.gz", "apt-packages.json", *(f"{name}.{kind}.json" for name in ("python", "node", "postgres")
                           for kind in ("index", "arm64"))}
DEPENDENCIES = {"requirements_sha256": "road/requirements.txt", "package_sha256": "web/package.json",
                "package_lock_sha256": "web/package-lock.json"}
RUNTIME_FILES = ("road/runner/guest-workload/supervisor.py", "road/runner/guest-workload/archive_input.py",
                 "road/runner/guest-workload/workload.py", "road/runner/job_input.py", "road/scan.py", "road/tier.py",
                 "road/path_map.toml")
ENGINE = {"containerd.io", "docker-ce", "docker-ce-cli", "docker-ce-rootless-extras"}
SHA = r"[0-9a-f]{64}"
DIGEST = rf"sha256:{SHA}"
COMMIT = r"[0-9a-f]{40}"
MMDEBSTRAP = "/usr/bin/mmdebstrap"
# Executable in Ubuntu Resolute's signed mmdebstrap 1.5.7-3 package.
MMDEBSTRAP_SHA256 = "c8a55d9731e81c00a78db8824854a099adbdb516f83f88b6d546d4d17b03ea1a"
TOOLS = (MMDEBSTRAP, "mke2fs", "e2fsck", "debugfs", "zstd", "git")
BUILD_ENV = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"}
GIT_ENV = {**BUILD_ENV, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_NO_REPLACE_OBJECTS": "1"}
COMMON = ("ca-certificates,libbz2-1.0,libexpat1,libffi8,libgdbm6t64,libgdbm-compat4t64,liblzma5,libreadline8t64,"
          "libsqlite3-0,libssl3t64,libuuid1,libzstd1,zlib1g")


def sha(file):
    with file.open("rb") as reader:
        return hashlib.file_digest(reader, "sha256").hexdigest()


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def checked(condition, text):
    if not condition:
        raise ValueError(text)


def verify_bootstrap(expected):
    executable = Path(MMDEBSTRAP)
    info = executable.lstat()
    checked(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o755 and
            info.st_uid == 0 and info.st_gid == 0 and sha(executable) == expected,
            "installed Ubuntu mmdebstrap differs from the verified package")


def set_keys(obj, keys):
    return isinstance(obj, dict) and set(obj) == set(keys)


def verify_oci(index_bytes, child_bytes, pins):
    checked(digest(index_bytes) == pins["index"], "OCI index digest differs")
    index, child = json.loads(index_bytes), json.loads(child_bytes)
    choices = [item["digest"] for item in index["manifests"] if
               item.get("platform", {}).get("os") == "linux" and
               item["platform"].get("architecture") == "arm64" and
               item["platform"].get("variant", "v8") == "v8"]
    checked(choices == [pins["arm64"]], "OCI index lacks the approved single Linux ARM64 image")
    checked(digest(child_bytes) == pins["arm64"] and child["config"]["digest"] == pins["id"],
            "OCI child or configuration digest differs")


def tar_member(archive, name, maximum):
    choices = [member for member in archive.getmembers() if member.name.removeprefix("./") == name]
    checked(len(choices) == 1 and choices[0].isfile() and 0 < choices[0].size <= maximum,
            "expected one bounded regular archive member")
    with archive.extractfile(choices[0]) as reader:
        return reader.read()


def archive_id(path, tag):
    with tarfile.open(path, "r:*") as archive:
        members = json.loads(tar_member(archive, "manifest.json", 1024 * 1024))
        checked(len(members) == 1, "expected one Docker archive image")
        entry = members[0]
        tags = entry["RepoTags"]
        checked(tags in ([tag], ["docker.io/" + tag], ["docker.io/library/" + tag]), "Docker archive tag differs")
        name = PurePosixPath(entry["Config"])
        checked(not name.is_absolute() and ".." not in name.parts, "unsafe Docker config path")
        raw = tar_member(archive, name.as_posix(), 1024 * 1024)
        config = json.loads(raw)
        checked((config["os"], config["architecture"]) == ("linux", "arm64"), "expected Linux ARM64 Docker archive")
        return digest(raw)


def read_pins(file, expected):
    checked(file.is_file() and not file.is_symlink() and file.stat().st_size <= 65536 and sha(file) == expected,
            "approved manifest digest differs")
    pins = json.loads(file.read_bytes())
    keys = {"version", "recipe_revision", "workload_revision", "dependency_revision", "wheel_lock_revision",
            "apt_snapshot", "kernel_release", "apt_packages", "images", "assets", "database_reference"}
    checked(set_keys(pins, keys) and pins["version"] == 2, "invalid image build manifest")
    checked(all(re.fullmatch(COMMIT, pins[key]) for key in keys if key.endswith("_revision")), "invalid source revision")
    checked(re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", pins["apt_snapshot"]), "expected dated Debian snapshot")
    release = pins["kernel_release"]
    checked(re.fullmatch(r"[0-9][0-9.a-z+~-]+-arm64", release), "expected Debian ARM64 kernel release")
    packages = pins["apt_packages"]
    checked(set_keys(packages, ENGINE | {"linux-image-" + release}) and
            all(re.fullmatch(r"[0-9a-zA-Z.:+~_-]+", version) for version in packages.values()), "unlocked Debian packages")
    for name in ENGINE - {"containerd.io"}:
        version = re.match(r"^(?:\d+:)?(\d+)\.(\d+)\.\d+", packages[name])
        checked(version and tuple(map(int, version.groups())) >= (29, 5), "rootless engine requires Docker 29.5+")
    checked(set_keys(pins["images"], {"python", "node", "postgres"}) and all(
        set_keys(image, {"index", "arm64", "id"}) and all(re.fullmatch(DIGEST, x) for x in image.values())
        for image in pins["images"].values()), "expected approved image descriptors")
    checked(pins["database_reference"] in {DATABASE, DATABASE + "@" + pins["images"]["postgres"]["index"]},
            "database reference differs from the local tag or approved registry index")
    checked(set_keys(pins["assets"], ASSETS) and all(re.fullmatch(SHA, x) for x in pins["assets"].values()),
            "expected approved input file hashes")
    return pins


def verify_assets(folder, pins, workload_cli=None):
    total = 0
    for name, wanted in sorted(pins["assets"].items()):
        path = folder / name
        checked(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= 2 * GIB and sha(path) == wanted,
                f"approved input digest differs for {name}")
        total += path.stat().st_size
    checked(total <= 3 * GIB, "approved inputs exceed the builder disk budget")
    for name, kind in (("python-prefix.tar.gz", "prefix"), ("node-prefix.tar.gz", "prefix"),
                       ("wheelhouse.tar.gz", "wheels"), ("npm-cache.tar.gz", "npm")):
        verify_payload(folder / name, kind)
    for name, image in pins["images"].items():
        verify_oci((folder / f"{name}.index.json").read_bytes(), (folder / f"{name}.arm64.json").read_bytes(), image)
    source = (folder / "apt.sources").read_text()
    checked(f"snapshot.debian.org/archive/debian/{pins['apt_snapshot']}/" in source and
            "https://download.docker.com/linux/debian" in source and "Signed-By:" in source and
            not re.search(r"(?im)^\s*(?:Trusted|Allow-Insecure|Allow-Weak|Allow-Downgrade-To-Insecure):\s*yes", source),
            "expected authenticated Debian snapshot and Docker package sources")
    verify_apt_debs(folder, pins["apt_packages"], workload_cli)
    verify_database_seed(folder / "postgres.tar", (folder / "postgres.index.json").read_bytes(),
                         (folder / "postgres.arm64.json").read_bytes(), pins["images"]["postgres"])


def write_layout(layout, descriptor, tag):
    annotation = {"org.opencontainers.image.ref.name": tag, "io.containerd.image.name": tag}
    write_json(layout / "oci-layout", {"imageLayoutVersion": "1.0.0"})
    write_json(layout / "index.json", {"schemaVersion": 2, "manifests": [{**descriptor, "annotations": annotation}]})


def tar_layout(layout, target):
    with tarfile.open(target, "w") as archive:
        for name in ("oci-layout", "index.json", "blobs"):
            archive.add(layout / name, arcname=name)


def verify_database_seed(path, index, child, pins):
    verify_oci(index, child, pins)
    manifest = json.loads(child)
    config = manifest["config"]
    checked(0 < config["size"] <= 1024**2 and 0 < len(manifest["layers"]) <= 32, "unsupported database image shape")
    expected = {"blobs/sha256/" + pins["index"][7:]: len(index), "blobs/sha256/" + pins["arm64"][7:]: len(child)}
    for item in (config, *manifest["layers"]):
        checked(re.fullmatch(DIGEST, item["digest"]) and type(item["size"]) is int and 0 < item["size"] <= GIB,
                "invalid database image descriptor")
        expected["blobs/sha256/" + item["digest"][7:]] = item["size"]
    with tarfile.open(path, "r:") as archive:
        members = archive.getmembers()
        files = {member.name for member in members if member.isfile()}
        checked(files == {*expected, "oci-layout", "index.json"} and len(members) == len(files) + 2 and
                all(member.isfile() or member.isdir() and member.name in {"blobs", "blobs/sha256"} for member in members),
                "unexpected database OCI archive layout")
        layout = json.loads(tar_member(archive, "oci-layout", 1024))
        outer = json.loads(tar_member(archive, "index.json", 8192))
        tag = "docker.io/" + DATABASE
        checked(layout == {"imageLayoutVersion": "1.0.0"} and outer == {"schemaVersion": 2, "manifests": [{
            "digest": pins["index"], "size": len(index), "mediaType": json.loads(index)["mediaType"],
            "annotations": {"org.opencontainers.image.ref.name": tag, "io.containerd.image.name": tag}}]},
            "database seed does not name the original tagged index")
        for name, size in expected.items():
            member = archive.getmember(name)
            with archive.extractfile(member) as reader:
                checked(member.size == size and hashlib.file_digest(reader, "sha256").hexdigest() == name.rsplit("/", 1)[1],
                        "database seed blob differs from the approved descriptor")
        metadata = json.loads(tar_member(archive, "blobs/sha256/" + pins["id"][7:], 1024**2))
        checked((metadata["os"], metadata["architecture"]) == ("linux", "arm64"), "database config is not Linux ARM64")


def verify_apt_debs(folder, packages, workload_cli=None):
    records = json.loads((folder / "apt-packages.json").read_bytes())
    checked(set_keys(records, packages), "expected the signed package records")
    remaining = {name + ".deb": name for name in packages}
    with tarfile.open(folder / "apt-debs.tar.gz", "r|gz") as archive:
        for member in archive:
            checked(member.name in remaining and member.isfile() and 0 < member.size <= GIB,
                    "unexpected signed package archive member")
            name = remaining.pop(member.name)
            record = records[name]
            checked(set_keys(record, {"version", "filename", "sha256"}) and
                    record["version"] == packages[name], "signed package version differs")
            with archive.extractfile(member) as file:
                if name == "docker-ce-cli" and workload_cli is not None:
                    with workload_cli.open("xb") as cli:
                        shutil.copyfileobj(file, cli)
                    actual = sha(workload_cli)
                else:
                    actual = hashlib.file_digest(file, "sha256").hexdigest()
                checked(actual == record["sha256"], "signed package payload digest differs")
    checked(not remaining, "signed package archive is incomplete")


def verify_payload(file, kind):
    names, links = set(), set()
    with tarfile.open(file, "r|gz") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            if not path.parts and member.isdir():
                continue
            checked(path.parts and not path.is_absolute() and ".." not in path.parts and path not in names,
                    "unsafe staged archive path")
            if kind == "prefix":
                in_prefix = path.parts[:2] == ("usr", "local")
                checked(in_prefix or (path.as_posix() == "usr" and member.isdir()), "unexpected toolchain prefix")
                if member.issym():
                    target = PurePosixPath(posixpath.normpath(posixpath.join(path.parent.as_posix(), member.linkname)))
                    checked(target.parts[:2] == ("usr", "local"), "staged toolchain link leaves its prefix")
                    links.add(path)
                else:
                    checked(not member.mode & 0o7022, "unsafe toolchain prefix permissions")
            elif kind == "npm":
                checked(path.parts[0] == "_cacache", "unexpected npm cache member")
            else:
                checked(len(path.parts) == 1 and path.suffix == ".whl" and member.isfile(), "expected loose wheel files")
            checked(member.isdir() or member.isfile() or path in links, "unsupported staged archive member type")
            names.add(path)
    checked(names and not any(any(parent in links for parent in path.parents) for path in names),
            "staged archive writes through a symlink or is empty")


def canonical_package(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def verify_ci_lock(direct, lock):
    def requirements(contents):
        joined = contents.decode().replace("\\\n", " ")
        return [line.split("#", 1)[0].strip() for line in joined.splitlines() if line.split("#", 1)[0].strip()]

    def pinned(line):
        match = re.fullmatch(r"([a-zA-Z0-9_.-]+)(?:\[[a-zA-Z0-9_,.-]+\])?==([^\s;]+)(.*)", line)
        checked(match, "expected exact CI dependency versions")
        return canonical_package(match[1]), match[2], match[3].strip()

    allowed_options = {"--require-hashes", "--only-binary=:all:"}

    def read(contents):
        entries, options = {}, set()
        for line in requirements(contents):
            if line.startswith("--"):
                checked(line in allowed_options and line not in options, "unexpected CI lock option")
                options.add(line)
                continue
            name, version, raw = pinned(line)
            checked(name not in entries, "duplicate CI dependency")
            checked(not raw or re.fullmatch(rf"--hash=sha256:{SHA}(?:\s+--hash=sha256:{SHA})*", raw),
                    "expected one version and wheel hashes for every locked CI dependency")
            entries[name] = (version, frozenset(raw.split()))
        checked(entries, "CI dependency input is empty")
        return entries, options

    selected, lock_options = read(lock)
    candidate, candidate_options = read(direct)
    checked(all(hashes for _, hashes in selected.values()), "expected wheel hashes for every locked CI dependency")
    if candidate_options or any(hashes for _, hashes in candidate.values()):
        checked(candidate == selected and candidate_options == lock_options, "CI lock changes candidate hashes or options")
    else:
        checked(all(name in selected and selected[name][0] == version for name, (version, _) in candidate.items()),
                "CI lock changes the candidate versions")


def git(repo, *args, env=GIT_ENV):
    return subprocess.check_output(["git", "-c", "core.fsmonitor=false", "-C", repo, *args], env=env)


def require_clean_builder(repo):
    scope = ("--", "road/runner/guest-image")
    tracked = git(repo, "-c", "core.fileMode=true", "status", "--porcelain", "--untracked-files=no", *scope)
    # Only the projected .gitignore rules can exempt new files, independently
    # of an operator's global excludes, .git/info/exclude or status preferences.
    untracked = git(repo, "ls-files", "--others", "--exclude-per-directory=.gitignore", *scope)
    checked(not tracked and not untracked, "protected builder must be clean")


def git_bytes(repo, ref, path):
    return git(repo, "show", f"{ref}:{path}")


def install_bytes(root, name, data, mode=0o644, *, image_overlay=False):
    path = root / name
    if image_overlay:
        # cp -a carries these directories into the image, including its root.
        for parent in reversed(Path(name).parents):
            directory = root / parent
            directory.mkdir(mode=0o755, parents=True, exist_ok=True)
            checked(stat.S_ISDIR(directory.lstat().st_mode), "image overlay ancestor must be a direct directory")
            directory.chmod(0o755)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    path.chmod(mode)


def stage_boot(root):
    for name in ("libration-job.service", "libration-docker.service", "boot-job.sh"):
        target = {"libration-job.service": "etc/systemd/system/libration-job.service",
                  "libration-docker.service": "etc/systemd/user/libration-docker.service",
                  "boot-job.sh": "usr/local/libexec/libration-boot-job"}[name]
        install_bytes(root, target, (HERE / name).read_bytes(), 0o755 if name.endswith(".sh") else 0o644,
                      image_overlay=True)
    install_bytes(root, "etc/udev/rules.d/99-libration-block.rules",
                  b'SUBSYSTEM=="block", KERNEL=="vd[abc]", OWNER:="root", GROUP:="root", MODE:="0600"\n', image_overlay=True)
    install_bytes(root, "etc/systemd/system/user@.service.d/delegate.conf",
                  b"[Service]\nDelegate=cpu cpuset io memory pids\n", image_overlay=True)


def prepare(repo, stage, pins):
    actual = git(repo, "rev-parse", "HEAD").decode().strip()
    checked(actual == pins["recipe_revision"], "checkout does not match the approved recipe revision")
    require_clean_builder(repo)
    for name in RUNTIME_FILES:
        contents = git_bytes(repo, pins["workload_revision"], name)
        install_bytes(stage / "guest", "opt/libration/" + name, contents, image_overlay=True)
        if name.endswith("/workload.py"):
            install_bytes(stage / "workload", "opt/libration/" + name, contents, image_overlay=True)
    files = {key: git_bytes(repo, pins["dependency_revision"], name) for key, name in DEPENDENCIES.items()}
    lock = git_bytes(repo, pins["wheel_lock_revision"], "road/requirements.txt")
    verify_ci_lock(files["requirements_sha256"], lock)
    install_bytes(stage / "build", "requirements.hash.txt", lock)
    for key in ("package_sha256", "package_lock_sha256"):
        install_bytes(stage / "build", DEPENDENCIES[key], files[key])
    stage_boot(stage / "guest")
    return {key: digest(data)[7:] for key, data in files.items()}, digest(lock)[7:]


def run(*args, **kwargs):
    return subprocess.run(args, check=True, env=BUILD_ENV, **kwargs)


def populate_ext4(archive_path, disk, execute, *options):
    # libarchive may normalize a PAX name or link target while converting from UTF-8.
    # Require the producer's per-member binary marker before importing those bytes.
    with tarfile.open(archive_path, "r:") as archive:
        for member in archive:
            checked(member.isreg() or member.isdir() or member.islnk() or member.issym() or member.isdev(),
                    "unsupported guest archive member type")
            headers = member.pax_headers
            if any(not headers.get(key, "").isascii() for key in ("path", "linkpath", "GNU.sparse.name")):
                checked(headers.get("hdrcharset") == "BINARY" and "hdrcharset" not in archive.pax_headers,
                        "non-ASCII guest path or link target lacks a per-member binary PAX header")
        # The pinned GNU tar and Python preflight writer terminate with two zero blocks, then
        # pad to a 20-block record. Read one extra block to detect an overlong tail in bounded I/O.
        archive.fileobj.seek(archive.offset)
        block = tarfile.BLOCKSIZE
        padding = archive.fileobj.read(tarfile.RECORDSIZE + 2 * block)
        checked(2 * block <= len(padding) <= tarfile.RECORDSIZE + block and len(padding) % block == 0
                and not any(padding), "guest archive did not end with single-volume zero padding")
    execute("/usr/bin/env", "LC_ALL=C.UTF-8", "mke2fs", "-t", "ext4", "-F", "-q",
            *options, "-d", archive_path, disk)


def filesystem_preflight(stage, execute=run):
    """Prove that byte-distinct guest names keep their own contents and identity."""
    files = {"caf\u00e9.txt": b"fictional swan\n", "cafe\u0301.txt": b"fictional wren\n"}
    archive_path = stage / "preflight.tar"
    with tarfile.open(archive_path, "w", format=tarfile.PAX_FORMAT) as archive:
        for name, contents in files.items():
            member = tarfile.TarInfo(name)
            member.pax_headers["hdrcharset"] = "BINARY"
            member.uid = member.gid = 1000
            member.mode = 0o600
            member.size = len(contents)
            archive.addfile(member, io.BytesIO(contents))
    disk = stage / "preflight.raw"
    with disk.open("xb") as file:
        file.truncate(16 * 1024**2)
    populate_ext4(archive_path, disk, execute)
    for name, contents in files.items():
        info = execute("debugfs", "-R", f"stat /{name}", disk, text=True, capture_output=True).stdout
        checked(re.search(r"\bUser:\s+1000\s+Group:\s+1000\b", info) and re.search(r"\bMode:\s+0600\b", info),
                "builder ext4 tool did not preserve the guest file identity")
        data = execute("debugfs", "-R", f"cat /{name}", disk, capture_output=True).stdout
        checked(data == contents, "builder ext4 tool changed a guest filename or its contents")
    execute("e2fsck", "-fn", disk)
    archive_path.unlink()
    disk.unlink()


def build_root(kind, stage, inputs, output, pins, execute):
    extra = ("bash,git,openssl,perl,findutils,procps,tar,gzip,util-linux,libatomic1" if kind == "workload" else
             "git,procps,systemd-sysv,udev,dbus-user-session,uidmap,initramfs-tools,busybox,kmod,iproute2,slirp4netns,iptables,e2fsprogs")
    include = ",".join((COMMON, extra))
    transfer = "/var/tmp/libration-transfer"
    sources = [HERE / "build-root.sh", stage / kind, inputs / "python-prefix.tar.gz"]
    if kind == "workload":
        sources += [stage / "docker-ce-cli.deb", stage / "build", inputs / "node-prefix.tar.gz",
                    inputs / "wheelhouse.tar.gz", inputs / "npm-cache.tar.gz"]
    else:
        checked(kind == "guest", "unknown image root")
        sources += [inputs / "apt-debs.tar.gz", inputs / "postgres.tar", inputs / "postgres.arm64.json",
                    stage / "seed/workload.json", stage / "seed/workload.tar"]
    # copy-in's original-user listener can read private build directories. The mapped
    # worker receives only the named inputs and never needs to traverse their parents.
    copy_in = shlex.join(["copy-in", *map(str, sources), transfer])
    # The ordinary hook inherits mmdebstrap's parent-side transfer capability. Close
    # that descriptor before entering the target or executing any package program.
    enter = shlex.join(["/usr/bin/python3", "-I", "-S", "-c",
                        'import os, sys; os.close(int(os.environ["MMDEBSTRAP_HOOKSOCK"])); '
                        'os.execvp("chroot", ["chroot", *sys.argv[1:]])'])
    customize = shlex.join(["/usr/bin/env", "-i", "HOME=/root", "PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                            "LC_ALL=C", "/bin/sh", transfer + "/build-root.sh", kind, pins["kernel_release"]])
    # GNU tar writes the final guest archive. Ask it to label its pathname bytes at the source.
    prefix = ("/usr/bin/env", "TAR_OPTIONS=--pax-option=hdrcharset:=BINARY") if kind == "guest" else ()
    execute(*prefix, MMDEBSTRAP, "--mode=unshare", "--architectures=arm64", "--variant=minbase", "--format=tar",
        '--aptopt=Acquire::AllowInsecureRepositories "false"', '--aptopt=APT::Get::AllowUnauthenticated "false"',
        f"--include={include}", f'--customize-hook=mkdir -m 0700 "$1{transfer}"', f"--customize-hook={copy_in}",
        f'--customize-hook={enter} "$1" {customize}', f'--customize-hook=rm -r "$1{transfer}"',
        "trixie", output, inputs / "apt.sources")


def add_workload_mount_target(layer):
    # mmdebstrap cleans /run after customization. Add the empty bind target to
    # the finished tar, before hashing the layer, without retaining runtime state.
    with tarfile.open(layer, "a:") as archive:
        seen = set()
        error = "expected clean workload directories for the private-socket mount target"
        for member in archive.getmembers():
            path = PurePosixPath(member.name)
            checked(not path.is_absolute() and ".." not in path.parts, error)
            name = path.as_posix()
            if name in {".", "var"} or path.is_relative_to("run") or path.is_relative_to("var/run"):
                checked(name not in seen, error)
                seen.add(name)
                if name == "var/run":
                    checked(member.issym() and member.linkname in {"/run", "../run"}, error)
                else:
                    checked(name in {".", "var", "run", "run/lock"} and member.isdir(), error)
        checked({"run", "var", "var/run"} <= seen, error)
        target = tarfile.TarInfo("run/docker.sock")
        target.uid = target.gid = 0
        target.mode = 0o644
        archive.addfile(target)


def workload_archive(layer, stage, output):
    add_workload_mount_target(layer)
    layout = stage / "workload-oci"
    blobs = layout / "blobs" / "sha256"
    blobs.mkdir(parents=True)
    with layer.open("rb") as source, (layout / "compressed").open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0, compresslevel=3) as encoded:
            shutil.copyfileobj(source, encoded)
    compressed = layout / "compressed"
    compressed_hash = sha(compressed)
    compressed.rename(blobs / compressed_hash)

    def blob(data, media_type):
        raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
        ident = digest(raw)
        (blobs / ident[7:]).write_bytes(raw)
        return {"mediaType": media_type, "digest": ident, "size": len(raw)}

    config = blob({"architecture": "arm64", "os": "linux", "config": {},
                   "rootfs": {"type": "layers", "diff_ids": ["sha256:" + sha(layer)]}},
                  "application/vnd.oci.image.config.v1+json")
    media = "application/vnd.oci.image.manifest.v1+json"
    manifest = blob({"schemaVersion": 2, "mediaType": media, "config": config,
                     "layers": [{"mediaType": "application/vnd.oci.image.layer.v1.tar+gzip",
                                 "digest": "sha256:" + compressed_hash, "size": (blobs / compressed_hash).stat().st_size}]}, media)
    write_layout(layout, manifest, "docker.io/library/" + WORKLOAD)
    tar_layout(layout, output)
    return manifest["digest"], config["digest"]


def kernel_image(contents):
    if contents.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=io.BytesIO(contents)) as compressed:
            contents = compressed.read(256 * 1024**2 + 1)
    checked(contents[56:60] == b"ARM\x64" and len(contents) <= 256 * 1024**2, "expected direct-boot ARM64 Linux Image")
    return contents


def verify_root_transfer_removed(archive):
    checked(not any(PurePosixPath(member.name).is_relative_to("var/tmp/libration-transfer")
                    for member in archive.getmembers()), "image retains the temporary transfer directory")


def artifact(stage, inputs, output, pins, dependencies, lock, execute):
    workload = stage / "workload.tar"
    guest = stage / "guest.tar"
    build_root("workload", stage, inputs, workload, pins, execute)
    with tarfile.open(workload) as archive:
        verify_root_transfer_removed(archive)
        workload_versions = json.loads(tar_member(archive, "opt/libration/build-evidence.json", 1024 * 1024))
    (stage / "seed").mkdir()
    image_id, workload_config = workload_archive(workload, stage, stage / "seed/workload.tar")
    workload.unlink()
    shutil.rmtree(stage / "workload-oci")
    write_json(stage / "seed/workload.json", {**dependencies, "workload_image": image_id,
                                             "database_reference": pins["database_reference"],
                                             "database_manifest": pins["images"]["postgres"]["arm64"],
                                             "database_image": pins["images"]["postgres"]["id"]})
    build_root("guest", stage, inputs, guest, pins, execute)
    release = pins["kernel_release"]
    with tarfile.open(guest) as archive:
        verify_root_transfer_removed(archive)
        kernel = kernel_image(tar_member(archive, "boot/vmlinuz-" + release, 256 * 1024**2))
        initrd = tar_member(archive, "boot/libration-initrd.img", 256 * 1024**2)
        guest_versions = json.loads(tar_member(archive, "opt/libration/build-evidence.json", 1024 * 1024))
    for name, version in pins["apt_packages"].items():
        checked(f"{name}={version}" in guest_versions["packages"], "unpacked guest package version differs")
    checked("docker-ce-cli=" + pins["apt_packages"]["docker-ce-cli"] in workload_versions["packages"],
            "unpacked workload engine client version differs")
    output.mkdir(mode=0o700)
    (output / "kernel.img").write_bytes(kernel)
    (output / "initrd.img").write_bytes(initrd)
    root = stage / "root.raw"
    with root.open("xb") as file:
        file.truncate(ROOT_SIZE)
    populate_ext4(guest, root, execute, "-L", "LIBRATION", "-m", "1")
    execute("e2fsck", "-fn", root)
    for binary in ("newuidmap", "newgidmap"):
        details = execute("debugfs", "-R", f"stat /usr/bin/{binary}", root, text=True, capture_output=True).stdout
        checked(re.search(r"\bUser:\s+0\s+Group:\s+0\b", details) and re.search(r"\bMode:\s+04[0-7]{3}\b", details),
                "rootless UID/GID helper ownership or setuid bit is absent")
    assets = {name: sha(output / name) for name in ("kernel.img", "initrd.img")}
    assets["root.raw"] = sha(root)
    packed = output / "root.raw.zst"
    execute("zstd", "-T2", "-8", root, "-o", packed)
    checks = {name: sha(output / name) for name in ("kernel.img", "initrd.img", "root.raw.zst")}
    checked(sum((output / name).stat().st_size for name in checks) <= 3 * GIB, "compressed image exceeds its transfer budget")
    tools = {Path(name).name: execute(name, flag, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.strip()
             for name, flag in ((MMDEBSTRAP, "--version"), ("mke2fs", "-V"), ("zstd", "--version"))}
    write_json(output / "build.json", {"pins": pins, "source_lock_sha256": lock, "dependencies": dependencies,
                                       "workload_image_id": image_id, "workload_config_id": workload_config,
                                       "assets": assets, "transfer": checks, "workload_versions": workload_versions,
                                       "guest_versions": guest_versions, "uncompressed_root_bytes": ROOT_SIZE,
                                       "builder_tools": tools})
    for file in output.iterdir():
        file.chmod(0o444)


def build(repo, inputs, approved_digest, output, execute=run):
    checked(platform.system() == "Linux" and platform.machine() == "aarch64" and os.geteuid() != 0,
            "build requires unprivileged native ARM64 Linux")
    if execute is run:
        checked(all(shutil.which(tool, path=BUILD_ENV["PATH"]) for tool in TOOLS), "native builder tools are unavailable")
        verify_bootstrap(MMDEBSTRAP_SHA256)
    checked(not output.exists() and not output.is_symlink() and shutil.disk_usage(output.parent).free >= 8 * GIB,
            "build needs a fresh output path and 8 GiB of free builder disk")
    pins = read_pins(inputs / "pins.json", approved_digest)
    with tempfile.TemporaryDirectory(prefix="guest-image-", dir=output.parent) as scratch:
        stage = Path(scratch)
        verify_assets(inputs, pins, stage / "docker-ce-cli.deb")
        dependencies, lock = prepare(repo, stage, pins)
        filesystem_preflight(stage, execute)
        pending = stage / "deliverable"
        artifact(stage, inputs, pending, pins, dependencies, lock, execute)
        pending.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("validate-inputs", "build"))
    parser.add_argument("repo", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("pins_sha256")
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        if args.mode == "build":
            checked(args.output, "build requires an output path")
            build(args.repo.resolve(), args.inputs.resolve(), args.pins_sha256, args.output.absolute())
        else:
            checked(args.output is None, "validation does not produce a disk image")
            pins = read_pins(args.inputs / "pins.json", args.pins_sha256)
            verify_assets(args.inputs, pins)
            with tempfile.TemporaryDirectory() as scratch:
                dependencies, lock = prepare(args.repo, Path(scratch), pins)
            print(json.dumps({"dependencies": dependencies, "wheel_lock_sha256": lock}, sort_keys=True))
    except (OSError, TypeError, KeyError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"guest image: {error}\n")


if __name__ == "__main__":
    main()
