"""Exercise the image admission and boot wiring without assembling or booting Linux."""

import hashlib
import gzip
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock, patch

import recipe


HERE = Path(__file__).resolve().parent


def json_bytes(value):
    return json.dumps(value, sort_keys=True).encode()


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class ImageRecipeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def test_filesystem_preflight_verifies_the_imported_utf8_path(self):
        names = ("caf\u00e9.txt", "cafe\u0301.txt")
        files, reads = {}, []
        collapse = False

        def execute(*args, **kwargs):
            if "-d" in args:
                self.assertEqual(args[:3], ("/usr/bin/env", "LC_ALL=C.UTF-8", "mke2fs"))
                with tarfile.open(args[-2]) as archive:
                    for member in archive:
                        self.assertEqual(member.pax_headers["hdrcharset"], "BINARY")
                        self.assertEqual((member.uid, member.gid, member.mode), (1000, 1000, 0o600))
                        files[member.name] = archive.extractfile(member).read()
                self.assertEqual(set(files), set(names))
                self.assertNotEqual(files[names[0]], files[names[1]])
            elif args[0] == "debugfs":
                request, name = args[2].split(" /")
                if request == "cat":
                    reads.append(name)
                    return subprocess.CompletedProcess(args, 0, stdout=files[names[0] if collapse else name])
                self.assertEqual(request, "stat")
                self.assertIn(name, files)
                return subprocess.CompletedProcess(args, 0, stdout="Mode:  0600   User: 1000   Group: 1000")
            else:
                self.assertEqual(args[:2], ("e2fsck", "-fn"))

        recipe.filesystem_preflight(self.folder, execute)
        self.assertCountEqual(reads, names)
        self.assertEqual(list(self.folder.iterdir()), [])
        collapse = True
        with self.assertRaisesRegex(ValueError, "contents"):
            recipe.filesystem_preflight(self.folder, execute)

    def test_import_refuses_unmarked_non_ascii_pax_path_and_link_target(self):
        for link in (None, tarfile.SYMTYPE, tarfile.LNKTYPE):
            with self.subTest(link=link):
                path = self.folder / "ordinary.tar"
                with tarfile.open(path, "w") as archive:
                    member = tarfile.TarInfo("ordinary-link" if link else "cafe\u0301")
                    if link:
                        member.type, member.linkname = link, "cafe\u0301"
                    archive.addfile(member)
                execute = Mock()
                with self.assertRaisesRegex(ValueError, "PAX"):
                    recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
                execute.assert_not_called()

    def test_import_accepts_raw_ustar_link_targets(self):
        path = self.folder / "ordinary.tar"
        with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT, encoding="utf-8") as archive:
            for kind, name in ((tarfile.SYMTYPE, "symbolic"), (tarfile.LNKTYPE, "hard")):
                member = tarfile.TarInfo(name)
                member.type, member.linkname = kind, "cafe\u0301"
                archive.addfile(member)
        execute = Mock()
        recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
        execute.assert_called_once()

    def test_guest_archive_member_scope_and_single_volume_end(self):
        path = self.folder / "ordinary.tar"
        with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT, encoding="utf-8") as archive:
            member = tarfile.TarInfo("caf\u00e9")
            member.uid, member.gid, member.mode = 1000, 1000, 0o640
            archive.addfile(member)

        # Project inert parsed metadata onto a single ordinary file. No sparse or volume archive
        # is constructed, and the real filesystem importer never receives these test records.
        for kind, headers, global_headers, accepted in (
            (tarfile.REGTYPE, {"GNU.sparse.name": "caf\u00e9"}, {}, False),
            (tarfile.REGTYPE, {"GNU.sparse.name": "caf\u00e9", "hdrcharset": "BINARY"}, {}, True),
            (tarfile.REGTYPE, {"GNU.sparse.name": "caf\u00e9", "hdrcharset": "BINARY"},
             {"hdrcharset": "BINARY"}, False),
            (tarfile.REGTYPE, {"GNU.sparse.name": "plain"}, {}, True),
            (b"V", {}, {}, False),
            (b"M", {}, {}, False),
        ):
            with self.subTest(kind=kind, headers=headers, global_headers=global_headers):
                execute = Mock()
                with tarfile.open(path, "r:") as archive:
                    member = archive.firstmember
                    member.type, member.pax_headers = kind, headers
                    archive.pax_headers = global_headers
                    with patch.object(tarfile, "open", return_value=archive):
                        if accepted:
                            recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
                            execute.assert_called_once()
                            self.assertEqual((member.uid, member.gid, member.mode), (1000, 1000, 0o640))
                        else:
                            with self.assertRaises(ValueError):
                                recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
                            execute.assert_not_called()

        # The original TAR has standard zero padding. Plain trailing prose is outside its volume.
        execute = Mock()
        recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
        execute.assert_called_once()
        with path.open("ab") as stream:
            stream.write(bytes(tarfile.BLOCKSIZE))
        execute.reset_mock()
        recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
        execute.assert_called_once()
        with path.open("ab") as stream:
            stream.write(b"ordinary fictional note\n".ljust(tarfile.BLOCKSIZE, b" "))
        execute.reset_mock()
        with self.assertRaisesRegex(ValueError, "end|padding"):
            recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
        execute.assert_not_called()

    @unittest.skipUnless(sys.platform == "linux" and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted",
                         "requires the hosted Ubuntu fast job's libarchive-enabled e2fsprogs")
    def test_hosted_linux_round_trips_a_utf8_guest_path_in_ext4(self):
        recipe.filesystem_preflight(self.folder)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_image_roots_request_their_runtime_packages(self):
        for kind in ("guest", "workload"):
            with self.subTest(kind=kind):
                bootstrap = Mock()
                recipe.build_root(kind, self.folder, self.folder, self.folder / (kind + ".tar"),
                                  {"kernel_release": "1.0-arm64"}, bootstrap)
                include, = [arg.removeprefix("--include=") for arg in bootstrap.call_args.args
                            if isinstance(arg, str) and arg.startswith("--include=")]
                packages = include.split(",")
                self.assertIn("git", packages)
                self.assertIn("procps", packages)
                self.assertEqual("libatomic1" in packages, kind == "workload")

    def test_only_the_guest_tar_producer_marks_paths_as_bytes(self):
        for kind in ("workload", "guest"):
            with self.subTest(kind=kind):
                bootstrap = Mock()
                recipe.build_root(kind, self.folder, self.folder, self.folder / (kind + ".tar"),
                                  {"kernel_release": "1.0-arm64"}, bootstrap)
                args = bootstrap.call_args.args
                prefix = args[:args.index(recipe.MMDEBSTRAP)]
                self.assertEqual(prefix, ("/usr/bin/env", "TAR_OPTIONS=--pax-option=hdrcharset:=BINARY")
                                 if kind == "guest" else ())

    def test_oci_index_selects_exact_arm64_child_and_config(self):
        child = json_bytes({"config": {"digest": "sha256:" + "1" * 64}})
        index = json_bytes({"manifests": [
            {"digest": "sha256:" + "2" * 64, "platform": {"os": "linux", "architecture": "amd64"}},
            {"digest": digest(child), "platform": {"os": "linux", "architecture": "arm64", "variant": "v8"}},
        ]})
        pins = {"index": digest(index), "arm64": digest(child), "id": "sha256:" + "1" * 64}
        recipe.verify_oci(index, child, pins)
        with self.assertRaisesRegex(ValueError, "digest"):
            recipe.verify_oci(index, child + b"\n", pins)
        with self.assertRaisesRegex(ValueError, "Linux ARM64"):
            recipe.verify_oci(index, child, {**pins, "arm64": "sha256:" + "2" * 64})

    def test_archive_checks_config_bytes_architecture_and_tag(self):
        file = self.folder / "fictional.tar"
        config = json_bytes({"os": "linux", "architecture": "arm64"})
        name = digest(config)[7:] + ".json"
        manifest = json_bytes([{"Config": name, "RepoTags": ["pgvector/pgvector:pg18"], "Layers": []}])
        with tarfile.open(file, "w") as archive:
            for path, contents in ((name, config), ("manifest.json", manifest)):
                entry = tarfile.TarInfo(path)
                entry.size = len(contents)
                archive.addfile(entry, io.BytesIO(contents))
        self.assertEqual(recipe.archive_id(file, "pgvector/pgvector:pg18"), digest(config))
        with self.assertRaisesRegex(ValueError, "tag"):
            recipe.archive_id(file, "fictional.example.edu/other:tag")

    def test_approved_manifest_digest_checked_before_parse(self):
        file = self.folder / "pins.json"
        file.write_bytes(b"differently pinned fictional bytes")
        with self.assertRaisesRegex(ValueError, "approved manifest digest"):
            recipe.read_pins(file, "0" * 64)

    def write_clean_layer(self, folder, entries):
        layer = folder / "workload.tar"
        with tarfile.open(layer, "w") as archive:
            for name, kind, target in entries:
                member = tarfile.TarInfo(name)
                member.type, member.linkname = kind, target
                archive.addfile(member)
        return layer

    def test_sealed_workload_has_one_empty_mount_target_after_run_cleanup(self):
        entries = [("./run", tarfile.DIRTYPE, ""), ("./run/lock", tarfile.DIRTYPE, ""),
                   ("./var", tarfile.DIRTYPE, ""), ("./var/run", tarfile.SYMTYPE, "/run")]
        layer = self.write_clean_layer(self.folder, entries)
        output = self.folder / "seed.tar"
        manifest_id, config_id = recipe.workload_archive(layer, self.folder, output)
        with tarfile.open(output) as seed:
            def blob(ident):
                raw = seed.extractfile("blobs/sha256/" + ident[7:]).read()
                self.assertEqual(digest(raw), ident)
                return raw
            manifest = json.loads(blob(manifest_id))
            self.assertEqual(manifest["config"]["digest"], config_id)
            rootfs = gzip.decompress(blob(manifest["layers"][0]["digest"]))
            self.assertEqual(json.loads(blob(config_id))["rootfs"]["diff_ids"], [digest(rootfs)])
        with tarfile.open(fileobj=io.BytesIO(rootfs)) as sealed:
            self.assertEqual([m.name.removeprefix("./") for m in sealed],
                             ["run", "run/lock", "var", "var/run", "run/docker.sock"])
            target = sealed.getmembers()[-1]
            self.assertTrue(target.isfile())
            self.assertEqual((target.size, target.uid, target.gid, target.mode), (0, 0, 0, 0o644))

    def test_workload_archive_requires_clean_run_directory_and_debian_alias(self):
        dirs = [("run", tarfile.DIRTYPE, ""), ("var", tarfile.DIRTYPE, "")]
        alias = ("var/run", tarfile.SYMTYPE, "/run")
        for i, entries in enumerate((
            [dirs[1], alias], [("run", tarfile.SYMTYPE, "ordinary"), dirs[1], alias],
            [*dirs, alias, ("./run", tarfile.DIRTYPE, "")],
            [*dirs, alias, ("run/docker.sock", tarfile.REGTYPE, "")],
            [*dirs, alias, ("run/ordinary-state", tarfile.REGTYPE, "")],
            [*dirs, ("var/run", tarfile.DIRTYPE, "")],
        )):
            with self.subTest(entries=entries):
                folder = self.folder / str(i)
                folder.mkdir()
                layer = self.write_clean_layer(folder, entries)
                with self.assertRaisesRegex(ValueError, "workload .*mount target"):
                    recipe.workload_archive(layer, folder, folder / "seed.tar")

    def test_guest_hook_locks_root_with_debian_passwd(self):
        script = (HERE / "build-root.sh").read_text()
        workload, guest = script.split('else\n    test "$kind" = guest\n    /usr/sbin/groupadd')
        self.assertNotIn("passwd -l root", workload)
        self.assertEqual([shlex.split(line) for line in guest.splitlines() if "passwd -l root" in line],
                         [["/usr/bin/passwd", "-l", "root"]])

    def test_ci_lock_must_keep_the_candidate_direct_versions_and_hashes(self):
        direct = b"psycopg[binary]==3.3.4\nhttpx==0.28.1\n"
        pins = (b"--require-hashes\n--only-binary=:all:\npsycopg==3.3.4 --hash=sha256:" + b"1" * 64 +
                b"\nhttpx==0.28.1 --hash=sha256:" + b"2" * 64)
        recipe.verify_ci_lock(direct, pins)
        with self.assertRaisesRegex(ValueError, "candidate versions"):
            recipe.verify_ci_lock(direct, pins.replace(b"httpx==0.28.1", b"httpx==0.28.0"))
        with self.assertRaisesRegex(ValueError, "wheel hashes"):
            recipe.verify_ci_lock(direct, pins.rsplit(b" --hash", 1)[0])

    def test_candidate_lock_must_keep_the_same_wheel_hashes_and_options(self):
        lock = (b"--require-hashes\n--only-binary=:all:\nfictional==1.0.0 --hash=sha256:" + b"a" * 64 + b"\n")
        recipe.verify_ci_lock(lock, lock)
        for changed in (lock.replace(b"a" * 64, b"b" * 64), lock.replace(b"--require-hashes\n", b""),
                        lock.replace(b"--only-binary=:all:", b"--extra-index-url=https://example.edu/simple")):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                recipe.verify_ci_lock(changed, lock)

    def test_signed_package_archive_must_match_each_expected_payload(self):
        package = "fictional"
        name = package + ".deb"
        record = {package: {"version": "1.0.0", "filename": "pool/f/fictional.deb",
                            "sha256": hashlib.sha256(b"fictional bytes").hexdigest()}}
        recipe.write_json(self.folder / "apt-packages.json", record)
        for contents, succeeds in ((b"fictional bytes", True), (b"different bytes", False)):
            with tarfile.open(self.folder / "apt-debs.tar.gz", "w:gz") as archive:
                member = tarfile.TarInfo(name)
                member.size = len(contents)
                archive.addfile(member, io.BytesIO(contents))
            if succeeds:
                recipe.verify_apt_debs(self.folder, {package: "1.0.0"})
            else:
                with self.assertRaisesRegex(ValueError, "package payload"):
                    recipe.verify_apt_debs(self.folder, {package: "1.0.0"})

    def test_boot_wires_root_supervisor_and_rootless_daemon_separately(self):
        target = self.folder / "boot"
        recipe.stage_boot(target)
        boot = (target / "etc/systemd/system/libration-job.service").read_text()
        engine = (target / "etc/systemd/user/libration-docker.service").read_text()
        self.assertIn("Environment=PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", engine.splitlines())
        permissions = (target / "etc/udev/rules.d/99-libration-block.rules").read_text()
        self.assertIn("OnFailure=poweroff.target", boot)
        self.assertIn("Wants=systemd-logind.service", boot)
        self.assertTrue((target / "etc/systemd/system/user@.service.d/delegate.conf").is_file())
        preflight = (target / "usr/local/libexec/libration-boot-job").read_text()
        self.assertLess(preflight.index('test "$job_uid" = 1000'), preflight.index('systemctl start "$user_manager"'))
        self.assertIn("/run/user/1000/docker.sock", engine)
        exec_start, = (line.removeprefix("ExecStart=") for line in engine.splitlines() if line.startswith("ExecStart="))
        group_flags = [arg for arg in shlex.split(exec_start) if arg == "--group" or arg.startswith("--group=")]
        self.assertEqual(group_flags, ["--group=0"], "RootlessKit maps daemon GID 0 to the required guest socket GID 1000")
        self.assertIn("Delegate=yes", engine)
        self.assertIn("--feature=containerd-snapshotter=true", engine)
        self.assertLess(preflight.index(".RepoDigests"), preflight.index("docker create --pull=never"))
        self.assertLess(preflight.index('docker container rm "$smoke"'), preflight.index("supervisor.py run"))
        self.assertIn('KERNEL=="vd[abc]"', permissions)
        self.assertIn('MODE:="0600"', permissions)
        for name in ("build-root.sh", "boot-job.sh"):
            subprocess.run(["/bin/sh", "-n", HERE / name], check=True)

    def test_toolchain_member_cannot_leave_verified_prefix(self):
        file = self.folder / "prefix.tar.gz"
        with tarfile.open(file, "w:gz") as archive:
            entry = tarfile.TarInfo("usr/local/bin/fictional-tool")
            entry.type = tarfile.SYMTYPE
            entry.linkname = "../../../fictional-outside"
            archive.addfile(entry)
        with self.assertRaisesRegex(ValueError, "leaves its prefix"):
            recipe.verify_payload(file, "prefix")

    def test_direct_linux_boot_header_can_be_decoded_from_gzip(self):
        raw = b"\0" * 56 + b"ARM\x64" + b"fictional kernel header"
        self.assertEqual(recipe.kernel_image(gzip.compress(raw)), raw)
        with self.assertRaisesRegex(ValueError, "direct-boot ARM64"):
            recipe.kernel_image(b"not a boot image")

    def test_prepared_source_uses_only_approved_git_objects_and_files(self):
        checkout = self.folder / "source"
        checkout.mkdir()

        def git(*args):
            return subprocess.check_output(["git", "-C", checkout, *args], stderr=subprocess.PIPE, text=True).strip()

        def commit(message):
            git("add", "--all")
            git("-c", "user.name=Fictional Builder", "-c", "user.email=builder@example.edu", "-c",
                "commit.gpgsign=false", "commit", "-m", message)
            return git("rev-parse", "HEAD")

        git("init", "-b", "main")
        for name in recipe.RUNTIME_FILES:
            recipe.install_bytes(checkout, name, b"approved fictional runtime file\n")
        recipe.install_bytes(checkout, "road/requirements.txt", b"httpx==0.28.1\n")
        recipe.install_bytes(checkout, "web/package.json", b'{"name":"fictional"}')
        recipe.install_bytes(checkout, "web/package-lock.json", b'{"lockfileVersion":3}')
        recipe.install_bytes(checkout, "excluded-fixture", b"this file does not belong to the guest")
        approved_runtime = commit("Add fictional source inputs")
        recipe.install_bytes(checkout, "road/requirements.txt", b"httpx==0.28.1 --hash=sha256:" + b"1" * 64 + b"\n")
        approved_lock = commit("Pin the fictional wheel")
        (checkout / "road/runner/guest-workload/workload.py").write_bytes(b"uncommitted fictional change\n")

        pins = {"recipe_revision": approved_lock, "workload_revision": approved_runtime,
                "dependency_revision": approved_runtime, "wheel_lock_revision": approved_lock}
        target = self.folder / "stage"
        actual, lock = recipe.prepare(checkout, target, pins)
        self.assertEqual(actual["requirements_sha256"], hashlib.sha256(b"httpx==0.28.1\n").hexdigest())
        self.assertEqual(lock, recipe.sha(checkout / "road/requirements.txt"))
        driver = target / "workload/opt/libration/road/runner/guest-workload/workload.py"
        self.assertEqual(driver.read_bytes(), b"approved fictional runtime file\n")
        self.assertFalse(list(target.rglob("excluded-fixture")))


if __name__ == "__main__":
    unittest.main()
