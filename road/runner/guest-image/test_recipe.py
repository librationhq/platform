"""Exercise the image admission and boot wiring without assembling or booting Linux."""

import base64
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

    def test_import_refuses_unmarked_non_ascii_ustar_paths_and_link_targets(self):
        for kind, name, linkname in (
            (tarfile.REGTYPE, "caf\u00e9", ""),
            (tarfile.SYMTYPE, "symbolic", "cafe\u0301"),
            (tarfile.LNKTYPE, "hard", "cafe\u0301"),
        ):
            with self.subTest(kind=kind, name=name, linkname=linkname):
                path = self.folder / "ordinary-ustar.tar"
                with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT, encoding="utf-8") as archive:
                    member = tarfile.TarInfo(name)
                    member.type, member.linkname = kind, linkname
                    archive.addfile(member)
                execute = Mock()
                with self.assertRaisesRegex(ValueError, "PAX"):
                    recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
                execute.assert_not_called()

        # Non-ASCII paths and link targets WITH per-member binary PAX headers are accepted.
        path = self.folder / "binary-pax.tar"
        with tarfile.open(path, "w", format=tarfile.PAX_FORMAT, encoding="utf-8") as archive:
            for kind, name, linkname in ((tarfile.SYMTYPE, "symbolic", "cafe\u0301"),
                                         (tarfile.LNKTYPE, "hard", "cafe\u0301")):
                member = tarfile.TarInfo(name)
                member.type, member.linkname = kind, linkname
                member.pax_headers["hdrcharset"] = "BINARY"
                archive.addfile(member)
        execute = Mock()
        recipe.populate_ext4(path, self.folder / "ordinary.ext4", execute)
        execute.assert_called_once()

    def test_guest_archive_member_scope_and_single_volume_end(self):
        path = self.folder / "ordinary.tar"
        with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT, encoding="utf-8") as archive:
            member = tarfile.TarInfo("plain.txt")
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
        pins = (b"--require-hashes\n--only-binary=:all:\npsycopg[binary]==3.3.4 --hash=sha256:" + b"1" * 64 +
                b"\nhttpx==0.28.1 --hash=sha256:" + b"2" * 64)
        recipe.verify_ci_lock(direct, pins)
        with self.assertRaisesRegex(ValueError, "candidate versions"):
            recipe.verify_ci_lock(direct, pins.replace(b"psycopg[binary]==3.3.4", b"psycopg==3.3.4"))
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

    @staticmethod
    def _pax_record(headers):
        out = b""
        for key, value in headers.items():
            body = f"{key}={value}\n".encode("utf-8")
            length = len(body) + 2
            while len(f"{length} ".encode("ascii") + body) != length:
                length = len(f"{length} ".encode("ascii") + body)
            out += f"{length} ".encode("ascii") + body
        return out

    @staticmethod
    def _pad_block(data):
        rem = len(data) % tarfile.BLOCKSIZE
        return data + (b"\0" * (tarfile.BLOCKSIZE - rem) if rem else b"")

    def _raw_pax_tar(self, header_type, pax_headers, raw_name, payload=b"fictional\n"):
        buf = io.BytesIO()
        pax_bytes = self._pax_record(pax_headers)
        hdr = tarfile.TarInfo("pax_header")
        hdr.type = header_type
        hdr.size = len(pax_bytes)
        buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
        if pax_bytes:
            buf.write(self._pad_block(pax_bytes))
        member = tarfile.TarInfo(raw_name)
        member.size = len(payload)
        buf.write(member.tobuf(tarfile.USTAR_FORMAT))
        buf.write(self._pad_block(payload))
        buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
        return buf.getvalue()

    def test_tar_verifiers_reject_pax_global_and_malformed_extended_headers(self):
        for label, htype, pax, raw_name in (
            ("global_path", tarfile.XGLTYPE, {"path": "usr/local/bin/tool"}, "evil.txt"),
            ("global_empty", tarfile.XGLTYPE, {}, "usr/local/bin/tool"),
            ("solaris_x", tarfile.SOLARIS_XHDTYPE, {"path": "usr/local/bin/tool"}, "evil.txt"),
            ("empty_x_path", tarfile.XHDTYPE, {"path": ""}, "usr/local/bin/tool"),
        ):
            with self.subTest(case=label):
                raw = self._raw_pax_tar(htype, pax, raw_name)
                gz_path = self.folder / f"pax-{label}.tar.gz"
                gz_path.write_bytes(gzip.compress(raw))
                with self.assertRaises(ValueError):
                    recipe.verify_payload(gz_path, "prefix")
                tar_path = self.folder / f"pax-{label}.tar"
                tar_path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    recipe.populate_ext4(tar_path, self.folder / "out.ext4", Mock())

        # [P0-A] PAX directory with trailing slash in PAX path= (e.g. >100-char dir from bsdtar/GNU tar) passes cleanly.
        long_rel = "usr/local/" + ("segment_" + "a" * 55) + "/" + ("segment_" + "b" * 55)
        dir_buf = io.BytesIO()
        dir_pax = self._pax_record({"path": long_rel + "/"})
        dh = tarfile.TarInfo("pax_dir")
        dh.type = tarfile.XHDTYPE
        dh.size = len(dir_pax)
        dir_buf.write(dh.tobuf(tarfile.USTAR_FORMAT))
        dir_buf.write(self._pad_block(dir_pax))
        dm = tarfile.TarInfo("usr/local/truncated")
        dm.type = tarfile.DIRTYPE
        dm.mode = 0o755
        dir_buf.write(dm.tobuf(tarfile.USTAR_FORMAT))
        dir_buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
        raw_dir_tar = dir_buf.getvalue()
        dir_gz = self.folder / "pax-trailing-slash-dir.tar.gz"
        dir_gz.write_bytes(gzip.compress(raw_dir_tar))
        recipe.verify_payload(dir_gz, "prefix")
        dir_tar = self.folder / "pax-trailing-slash-dir.tar"
        dir_tar.write_bytes(raw_dir_tar)
        exec_dir = Mock()
        recipe.populate_ext4(dir_tar, self.folder / "dir.ext4", exec_dir)
        exec_dir.assert_called_once()

        # Also exercise real /usr/bin/bsdtar --format pax when available on this host.
        if Path("/usr/bin/bsdtar").is_file():
            src = self.folder / "pax-long-prefix"
            long_dir = src / "usr/local" / ("segment_" + "a" * 55) / ("segment_" + "b" * 55)
            long_dir.mkdir(parents=True)
            (long_dir / "tool").write_bytes(b"ok\n")
            pax_gz = self.folder / "bsdtar-pax-prefix.tar.gz"
            subprocess.run(
                ["/usr/bin/bsdtar", "-czf", str(pax_gz), "--format", "pax", "--no-mac-metadata", "--no-xattrs",
                 "-C", str(src), "usr/local"],
                env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
                check=True,
            )
            recipe.verify_payload(pax_gz, "prefix")
            pax_tar = self.folder / "bsdtar-pax-guest.tar"
            subprocess.run(
                ["/usr/bin/bsdtar", "-cf", str(pax_tar), "--format", "pax", "--no-mac-metadata", "--no-xattrs",
                 "-C", str(src), "usr/local"],
                env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
                check=True,
            )
            execute = Mock()
            recipe.populate_ext4(pax_tar, self.folder / "long.ext4", execute)
            execute.assert_called_once()

        # GNU sparse 1.0 headers are forbidden uniformly across all tar verifiers.
        def build_sparse_10(pax_dict):
            sbuf = io.BytesIO()
            smap = b"1\n0\n4\n".ljust(tarfile.BLOCKSIZE, b"\0")
            sdata = b"abcd".ljust(tarfile.BLOCKSIZE, b"\0")
            sbody = smap + sdata
            spax = self._pax_record(pax_dict)
            xh = tarfile.TarInfo("pax_sparse")
            xh.type = tarfile.XHDTYPE
            xh.size = len(spax)
            sbuf.write(xh.tobuf(tarfile.USTAR_FORMAT))
            sbuf.write(self._pad_block(spax))
            sm = tarfile.TarInfo("GNUSparseFile.0/sparse.bin")
            sm.size = len(sbody)
            sbuf.write(sm.tobuf(tarfile.USTAR_FORMAT))
            sbuf.write(sbody)
            sbuf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
            return sbuf.getvalue()

        for label, pax_dict in (
            ("gnu_sparse_10", {
                "path": "GNUSparseFile.0/sparse.bin",
                "GNU.sparse.major": "1",
                "GNU.sparse.minor": "0",
                "GNU.sparse.name": "usr/share/sparse.bin",
                "GNU.sparse.realsize": "4096",
            }),
            ("gnu_sparse_10_reordered", {
                "GNU.sparse.major": "1",
                "GNU.sparse.minor": "0",
                "GNU.sparse.name": "usr/share/sparse.bin",
                "GNU.sparse.realsize": "4096",
                "path": "GNUSparseFile.0/sparse.bin",
            }),
        ):
            with self.subTest(case=label):
                sparse_tar = self.folder / f"{label}.tar"
                sparse_tar.write_bytes(build_sparse_10(pax_dict))
                with self.assertRaises(ValueError):
                    recipe.populate_ext4(sparse_tar, self.folder / f"{label}.ext4", Mock())

        # Reverse non-regular size smuggling (DIRTYPE/SYMTYPE with non-zero raw or PAX size) is refused.
        for label, mtype, use_pax in (
            ("dir_raw_size", tarfile.DIRTYPE, False),
            ("sym_raw_size", tarfile.SYMTYPE, False),
            ("dir_pax_size", tarfile.DIRTYPE, True),
        ):
            with self.subTest(case=label):
                rbuf = io.BytesIO()
                if use_pax:
                    pb = self._pax_record({"size": "512"})
                    ph = tarfile.TarInfo("pax_sz")
                    ph.type, ph.size = tarfile.XHDTYPE, len(pb)
                    rbuf.write(ph.tobuf(tarfile.USTAR_FORMAT))
                    rbuf.write(self._pad_block(pb))
                mi = tarfile.TarInfo("usr/local/decoy")
                mi.type = mtype
                mi.linkname = "other" if mtype == tarfile.SYMTYPE else ""
                mi.size = 0 if use_pax else 512
                rbuf.write(mi.tobuf(tarfile.USTAR_FORMAT))
                rbuf.write(b"\0" * tarfile.BLOCKSIZE)
                rbuf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
                p_gz = self.folder / f"{label}.tar.gz"
                p_gz.write_bytes(gzip.compress(rbuf.getvalue()))
                with self.assertRaises(ValueError):
                    recipe.verify_payload(p_gz, "prefix")

        # [P0-B] PAX x padding overread, embedded NUL, and duplicate hdrcharset key are refused.
        rec = self._pax_record({"path": "usr/local/bin/tool"})
        dup = self._pax_record({"hdrcharset": "BINARY"}) + self._pax_record({"hdrcharset": "UTF-8"})
        for label, payload, pad_byte in (
            ("pax_nonzero_pad", rec, b"Z"),
            ("pax_embedded_nul", rec + b"\x00" + self._pax_record({"comment": "x"}), b"\0"),
            ("pax_dup_hdrcharset", dup, b"\0"),
        ):
            with self.subTest(case=label):
                buf = io.BytesIO()
                hdr = tarfile.TarInfo("pax_x")
                hdr.type = tarfile.XHDTYPE
                hdr.size = len(payload)
                buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
                block_len = ((hdr.size + tarfile.BLOCKSIZE - 1) // tarfile.BLOCKSIZE) * tarfile.BLOCKSIZE
                buf.write((payload + pad_byte * (block_len - len(payload)))[:block_len])
                m = tarfile.TarInfo("usr/local/bin/tool")
                m.size = 0
                buf.write(m.tobuf(tarfile.USTAR_FORMAT))
                buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
                raw = buf.getvalue()
                p_gz = self.folder / f"{label}.tar.gz"
                p_gz.write_bytes(gzip.compress(raw))
                with self.assertRaises(ValueError):
                    recipe.verify_payload(p_gz, "prefix")
                p_tar = self.folder / f"{label}.tar"
                p_tar.write_bytes(raw)
                with self.assertRaises(ValueError):
                    recipe.populate_ext4(p_tar, self.folder / "out.ext4", Mock())

        # [P0-2] Concatenated gzip streams and trailing raw garbage after gzip footer are refused.
        good_tar_buf = io.BytesIO()
        with tarfile.open(fileobj=good_tar_buf, mode="w") as tw:
            m = tarfile.TarInfo("usr/local/bin/tool")
            m.size = 2
            tw.addfile(m, io.BytesIO(b"ok"))
        evil_tar_buf = io.BytesIO()
        with tarfile.open(fileobj=evil_tar_buf, mode="w") as tw:
            m = tarfile.TarInfo("etc/evil")
            m.size = 2
            tw.addfile(m, io.BytesIO(b"no"))
        for label, payload in (
            ("concat_gzip", gzip.compress(good_tar_buf.getvalue()) + gzip.compress(evil_tar_buf.getvalue())),
            ("trailing_garbage", gzip.compress(good_tar_buf.getvalue()) + b"GARBAGE"),
        ):
            with self.subTest(case=label):
                p_gz = self.folder / f"{label}.tar.gz"
                p_gz.write_bytes(payload)
                with self.assertRaises(ValueError):
                    recipe.verify_payload(p_gz, "prefix")

        # [P1-4] Symlink cycle in verify_payload("prefix") fails closed instead of looping.
        cyc_gz = self.folder / "symlink-cycle.tar.gz"
        with tarfile.open(cyc_gz, "w:gz") as tw:
            for name, target in (("usr/local/a", "b"), ("usr/local/b", "a")):
                info = tarfile.TarInfo(name)
                info.type, info.linkname = tarfile.SYMTYPE, target
                tw.addfile(info)
        with self.assertRaises(ValueError):
            recipe.verify_payload(cyc_gz, "prefix")

        # [P0-C] GNU L header with non-zero padding or embedded NUL is refused.
        for label, payload, size_override, pad_tail in (
            ("gnu_nonzero_pad", b"usr/local/a", 11, b"/../../evil\x00"),
            ("gnu_embedded_nul", b"usr/local/a\x00evil\x00", 17, b""),
        ):
            with self.subTest(case=label):
                buf = io.BytesIO()
                hdr = tarfile.TarInfo("././@LongLink")
                hdr.type = tarfile.GNUTYPE_LONGNAME
                hdr.size = size_override
                buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
                block_len = ((size_override + tarfile.BLOCKSIZE - 1) // tarfile.BLOCKSIZE) * tarfile.BLOCKSIZE
                buf.write((payload + pad_tail).ljust(block_len, b"\0")[:block_len])
                m = tarfile.TarInfo("ustar_ignored")
                m.size = 0
                buf.write(m.tobuf(tarfile.USTAR_FORMAT))
                buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
                p_gz = self.folder / f"{label}.tar.gz"
                p_gz.write_bytes(gzip.compress(buf.getvalue()))
                with self.assertRaises(ValueError):
                    recipe.verify_payload(p_gz, "prefix")

    def test_database_seed_rejects_duplicate_layer_blob_bypass(self):
        config = json_bytes({"os": "linux", "architecture": "arm64"})
        layer = b"fictional valid layer bytes"
        malicious = b"fictional evil unverified!"
        child = json_bytes({
            "schemaVersion": 2,
            "config": {"digest": digest(config), "size": len(config),
                       "mediaType": "application/vnd.oci.image.config.v1+json"},
            "layers": [{"digest": digest(layer), "size": len(layer),
                        "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip"}],
        })
        index = json_bytes({
            "schemaVersion": 2,
            "mediaType": "application/vnd.oci.image.index.v1+json",
            "manifests": [{"digest": digest(child), "size": len(child),
                           "platform": {"os": "linux", "architecture": "arm64"}}],
        })
        pins = {"index": digest(index), "arm64": digest(child), "id": digest(config)}
        tag = "docker.io/" + recipe.DATABASE
        oci_layout = json_bytes({"imageLayoutVersion": "1.0.0"})
        outer = json_bytes({"schemaVersion": 2, "manifests": [{
            "digest": pins["index"], "size": len(index),
            "mediaType": "application/vnd.oci.image.index.v1+json",
            "annotations": {"org.opencontainers.image.ref.name": tag, "io.containerd.image.name": tag},
        }]})

        # 1. Omit "blobs" dir and duplicate the layer blob (evil first, valid second).
        seed_path = self.folder / "dup-seed.tar"
        with tarfile.open(seed_path, "w") as archive:
            d = tarfile.TarInfo("blobs/sha256")
            d.type = tarfile.DIRTYPE
            archive.addfile(d)
            entries = [
                ("oci-layout", oci_layout),
                ("index.json", outer),
                ("blobs/sha256/" + pins["index"][7:], index),
                ("blobs/sha256/" + pins["arm64"][7:], child),
                ("blobs/sha256/" + pins["id"][7:], config),
                ("blobs/sha256/" + digest(layer)[7:], malicious),
                ("blobs/sha256/" + digest(layer)[7:], layer),
            ]
            for name, data in entries:
                info = tarfile.TarInfo(name)
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        with self.assertRaises(ValueError):
            recipe.verify_database_seed(seed_path, index, child, pins)

        # 2. Both required dirs present, still reject duplicate layer blob entries.
        seed_both = self.folder / "dup-seed-both-dirs.tar"
        with tarfile.open(seed_both, "w") as archive:
            for dname in ("blobs", "blobs/sha256"):
                d = tarfile.TarInfo(dname)
                d.type = tarfile.DIRTYPE
                archive.addfile(d)
            for name, data in entries:
                info = tarfile.TarInfo(name)
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        with self.assertRaises(ValueError):
            recipe.verify_database_seed(seed_both, index, child, pins)

    def test_ci_lock_rejects_comment_continuation_env_var_and_non_pep440_pins(self):
        h = b"1" * 64
        valid = b"--require-hashes\n--only-binary=:all:\nhttpx==0.28.1 --hash=sha256:" + h + b"\n"
        recipe.verify_ci_lock(valid, valid)
        # Real repository requirements.txt must also validate cleanly.
        real_lock = (HERE.parents[2] / "road/requirements.txt").read_bytes()
        recipe.verify_ci_lock(real_lock, real_lock)
        bad_cases = (
            # Comment line ending with backslash must NOT swallow the next directive.
            b"# innocent comment \\\n--extra-index-url https://evil.example/simple\n" + valid,
            # Inline '#' without leading whitespace is NOT a comment in pip.
            b"--require-hashes\n--only-binary=:all:\nhttpx==0.28.1#egg=evil --hash=sha256:" + h + b"\n",
            # Environment variable expansion syntax.
            b"--require-hashes\n--only-binary=:all:\nhttpx==${EVIL_VER} --hash=sha256:" + h + b"\n",
            b"--require-hashes\n--only-binary=:all:\nhttpx==0.28.${PATCH} --hash=sha256:" + h + b"\n",
            # Local version identifier (+local) is forbidden by public-only PEP 440.
            b"--require-hashes\n--only-binary=:all:\nhttpx==0.28.1+local --hash=sha256:" + h + b"\n",
            # Non-PEP440 version string.
            b"--require-hashes\n--only-binary=:all:\nhttpx==notaversion --hash=sha256:" + h + b"\n",
            # [P2-2] Unicode NBSP whitespace separator must be refused.
            ("--require-hashes\n--only-binary=:all:\nhttpx==0.28.1\u00a0--hash=sha256:" + "1" * 64 + "\n").encode("utf-8"),
            # BOMs, non-ASCII comments, and PEP 263 coding cookies are refused.
            b"\xef\xbb\xbf" + valid,
            b"# caf\xc3\xa9 comment\n" + valid,
            b"# coding: utf-7\n" + valid,
            b"\n# coding=latin-1\n" + valid,
        )
        for bad in bad_cases:
            with self.subTest(bad=bad[:60]), self.assertRaises(ValueError):
                recipe.verify_ci_lock(bad, bad)

    @staticmethod
    def _synthetic_pgp_key(seed_byte, *, extra_primary=False, corrupt_crc=False):
        def make_v4_pkt(sb):
            body = bytes([4, 0x67, 0x00, 0x00, sb, 1]) + b"\x00\x08\x01\x00\x08\x03"
            pkt = b"\x99" + len(body).to_bytes(2, "big") + body
            fpr = hashlib.sha1(pkt).hexdigest().upper()
            return pkt, fpr

        pkt1, fpr1 = make_v4_pkt(seed_byte)
        raw = pkt1 + (make_v4_pkt(seed_byte ^ 0xFF)[0] if extra_primary else b"")
        crc = recipe._crc24(raw)
        if corrupt_crc:
            crc ^= 1
        b64 = base64.b64encode(raw).decode("ascii")
        crc_b64 = "=" + base64.b64encode(crc.to_bytes(3, "big")).decode("ascii")
        block = (
            "Signed-By:\n"
            " -----BEGIN PGP PUBLIC KEY BLOCK-----\n"
            " .\n"
            f" {b64}\n"
            f" {crc_b64}\n"
            " -----END PGP PUBLIC KEY BLOCK-----\n"
        )
        return block, fpr1

    def test_apt_sources_requires_strict_deb822_stanzas_and_forbids_insecurity_flags(self):
        snapshot = "20261123T000000Z"
        pins = {"apt_snapshot": snapshot}
        debian_key, debian_fpr = self._synthetic_pgp_key(0x11)
        docker_key, docker_fpr = self._synthetic_pgp_key(0x22)
        fprs = {"debian": debian_fpr, "docker": docker_fpr}
        valid = (
            f"Types: deb\nURIs: https://snapshot.debian.org/archive/debian/{snapshot}/\n"
            "Suites: trixie\nComponents: main\nArchitectures: arm64\nCheck-Valid-Until: no\n" + debian_key + "\n"
            "Types: deb\nURIs: https://download.docker.com/linux/debian\n"
            "Suites: trixie\nComponents: stable\nArchitectures: arm64\n" + docker_key
        )
        recipe.verify_apt_sources(valid, pins, fingerprints=fprs)
        # Default selection.json fingerprints MUST reject synthetic non-matching keys.
        with self.assertRaises(ValueError):
            recipe.verify_apt_sources(valid, pins)

        # Swapped keys, concatenated dual primary keys, corrupted CRC, inline Signed-By value
        dual_key, _ = self._synthetic_pgp_key(0x11, extra_primary=True)
        bad_crc_key, _ = self._synthetic_pgp_key(0x11, corrupt_crc=True)
        swapped = valid.replace(debian_key, docker_key, 1)
        dual = valid.replace(debian_key, dual_key, 1)
        bad_crc = valid.replace(debian_key, bad_crc_key, 1)
        nonempty_signed_by = valid.replace("Signed-By:\n", "Signed-By: inline\n", 1)
        # Control characters and whitespace-only separator lines ([P1-B])
        with_bel = valid + "# \x07\n"
        with_ws_sep = valid.replace("\n\nTypes: deb\nURIs: https://download.docker.com", "\n   \nTypes: deb\nURIs: https://download.docker.com")
        # Comment-only spoofing + malicious URI
        spoofed_comments = (
            f"# https://snapshot.debian.org/archive/debian/{snapshot}/\n"
            "# https://download.docker.com/linux/debian\n"
            "# Signed-By:\n"
            "Types: deb\nURIs: http://evil.example/debian\nSuites: trixie\nComponents: main\n"
        )
        # Extra third-party stanza
        extra_stanza = valid + "\nTypes: deb\nURIs: https://evil.example/debian\nSuites: trixie\nComponents: main\nArchitectures: arm64\n" + docker_key
        # Multi-URI injection on one field
        multi_uri = valid.replace(
            "URIs: https://download.docker.com/linux/debian",
            "URIs: https://download.docker.com/linux/debian https://evil.example/debian",
        )
        # Plaintext HTTP downgrade
        http_uri = valid.replace("https://snapshot.debian.org", "http://snapshot.debian.org")
        # Insecurity fields with non-"yes" values and folded continuations
        bad_flags = (
            valid + "Trusted: true\n",
            valid + "Trusted: 1\n",
            valid + "Trusted:\n yes\n",
            valid + "Allow-Insecure: true\n",
            valid + "Allow-Weak: 1\n",
            valid + "Allow-Downgrade-To-Insecure: true\n",
            valid + "Trusted: no\n",
        )
        # Unpinned or empty Signed-By
        bad_key_path = valid.replace(debian_key, "Signed-By: /tmp/attacker.gpg\n", 1)
        empty_key = valid.replace(debian_key, "Signed-By:\n", 1)
        for bad in (
            swapped, dual, bad_crc, nonempty_signed_by, with_bel, with_ws_sep,
            spoofed_comments, extra_stanza, multi_uri, http_uri, bad_key_path, empty_key, *bad_flags,
        ):
            with self.subTest(bad=bad[-80:]), self.assertRaises(ValueError):
                recipe.verify_apt_sources(bad, pins, fingerprints=fprs)

    def test_verify_root_transfer_removed_normalizes_absolute_and_dotdot_paths(self):
        for bad_name in (
            "/var/tmp/libration-transfer/secret",
            "//var/tmp/libration-transfer/secret",
            "var/tmp/other/../libration-transfer/secret",
            "../var/tmp/libration-transfer/secret",
            "etc/../../var/tmp/libration-transfer/secret",
            "etc/../outside",
        ):
            with self.subTest(name=bad_name):
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode="w") as archive:
                    archive.addfile(tarfile.TarInfo(bad_name))
                buf.seek(0)
                with tarfile.open(fileobj=buf, mode="r:") as archive:
                    with self.assertRaises(ValueError):
                        recipe.verify_root_transfer_removed(archive)

        # [P2-1] Symlinks and hardlinks targeting the transfer directory (and unsafe hardlinks) are refused,
        # while legitimate Debian rootfs symlinks (/run, ../run) remain accepted.
        for kind, name, target in (
            (tarfile.SYMTYPE, "etc/leak", "/var/tmp/libration-transfer/secret"),
            (tarfile.SYMTYPE, "var/tmp/leak", "libration-transfer/secret"),
            (tarfile.LNKTYPE, "etc/hardleak", "var/tmp/libration-transfer/secret"),
            (tarfile.LNKTYPE, "etc/hardabs", "/etc/passwd"),
            (tarfile.LNKTYPE, "etc/harddotdot", "../etc/passwd"),
        ):
            with self.subTest(kind=kind, name=name, target=target):
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode="w") as archive:
                    info = tarfile.TarInfo(name)
                    info.type, info.linkname = kind, target
                    archive.addfile(info)
                buf.seek(0)
                with tarfile.open(fileobj=buf, mode="r:") as archive:
                    with self.assertRaises(ValueError):
                        recipe.verify_root_transfer_removed(archive)

        ok_buf = io.BytesIO()
        with tarfile.open(fileobj=ok_buf, mode="w") as archive:
            for name, target in (("var/run", "/run"), ("usr/lib/alias", "../share/tool")):
                info = tarfile.TarInfo(name)
                info.type, info.linkname = tarfile.SYMTYPE, target
                archive.addfile(info)
        ok_buf.seek(0)
        with tarfile.open(fileobj=ok_buf, mode="r:") as archive:
            recipe.verify_root_transfer_removed(archive)

        # [P1-1] Symlinked parent directory resolving into var/tmp followed by libration-transfer leaf
        # (both regular member `safe/libration-transfer` and symlink `a/b -> libration-transfer/secret`).
        for case, items in (
            ("parent_sym_to_transfer_leaf", [
                ("safe", tarfile.SYMTYPE, "var/tmp"),
                ("safe/libration-transfer", tarfile.REGTYPE, ""),
            ]),
            ("parent_sym_to_transfer_sym", [
                ("a", tarfile.SYMTYPE, "var/tmp"),
                ("a/b", tarfile.SYMTYPE, "libration-transfer/secret"),
            ]),
            ("chained_canonical_symlink_to_transfer", [
                ("a", tarfile.SYMTYPE, "var"),
                ("a/b", tarfile.SYMTYPE, "tmp"),
                ("a/b/libration-transfer/secret", tarfile.REGTYPE, ""),
            ]),
        ):
            with self.subTest(case=case):
                sbuf = io.BytesIO()
                with tarfile.open(fileobj=sbuf, mode="w") as archive:
                    for name, kind, target in items:
                        info = tarfile.TarInfo(name)
                        info.type, info.linkname = kind, target
                        archive.addfile(info)
                sbuf.seek(0)
                with tarfile.open(fileobj=sbuf, mode="r:") as archive:
                    with self.assertRaisesRegex(ValueError, "transfer directory"):
                        recipe.verify_root_transfer_removed(archive)

        # Positive tar typeflag allowlist rejects GNUTYPE_VOLHDR ('V'), GNUTYPE_DUMPDIR ('D'), GNUTYPE_MULTIVOL ('M').
        for label, bad_type in (("volhdr", b"V"), ("dumpdir", b"D"), ("multivol", b"M")):
            with self.subTest(disallowed_type=label):
                payload = tarfile.TarInfo("var/tmp/libration-transfer/secret").tobuf(tarfile.USTAR_FORMAT)
                vol = tarfile.TarInfo("vol-header")
                vol.type = bad_type
                vol.size = len(payload)
                raw_tar = vol.tobuf(tarfile.GNU_FORMAT) + payload + b"\0" * (2 * tarfile.BLOCKSIZE)
                with self.assertRaises(ValueError):
                    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode="r:", tarinfo=recipe._StrictTarInfo) as archive:
                        recipe.verify_root_transfer_removed(archive)
                with self.assertRaises(ValueError):
                    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode="r:", tarinfo=recipe._GuestTarInfo) as archive:
                        archive.getmembers()

    def test_tar_numeric_fields_pax_numbers_and_hardlink_to_symlink_transfer_guards(self):
        import gzip

        def pad(data):
            rem = len(data) % tarfile.BLOCKSIZE
            return data + (b"\0" * (tarfile.BLOCKSIZE - rem) if rem else b"")

        def raw_member(name, payload=b"ok\n", mtype=tarfile.REGTYPE, linkname="", size_field=None, signed_ck=False):
            info = tarfile.TarInfo(name)
            info.type, info.linkname = mtype, linkname
            info.size = len(payload) if mtype in (tarfile.REGTYPE, tarfile.AREGTYPE) else 0
            hdr = bytearray(info.tobuf(tarfile.USTAR_FORMAT))
            if size_field is not None:
                hdr[124:136] = size_field.ljust(12, b"\0")[:12]
            if signed_ck:
                hdr[297:301] = b"\x80\x80\x80\x80"
                hdr[148:156] = b"        "
                ck = sum(b - 256 if b >= 128 else b for b in hdr)
                hdr[148:156] = f"{ck:06o}\0 ".encode("ascii")
            elif size_field is not None:
                hdr[148:156] = b"        "
                hdr[148:156] = f"{sum(hdr):06o}\0 ".encode("ascii")
            out = bytes(hdr)
            if payload and (info.size or size_field is not None):
                out += pad(payload)
            return out

        smuggled = raw_member("etc/fictional.preload", b"fictional\n")
        bad_fields = (
            ("underscore", b"0_000002000\0"),
            ("plus", b"+" + b"0000002000\0"),
            ("octal_prefix", b"0o2000\0"),
            ("leading_lf", b"\n0000002000\0"),
            ("base256", b"\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x04\x00"),
            ("trailing_junk", b"0000002000\0x"),
        )
        for label, sf in bad_fields:
            with self.subTest(numeric_field=label):
                arc = self.folder / f"num-{label}.tar.gz"
                raw = (
                    raw_member("usr/local/bin/ok", b"ok\n")
                    + raw_member("usr/local/bin/decoy", smuggled, size_field=sf)
                    + b"\0" * (2 * tarfile.BLOCKSIZE)
                )
                arc.write_bytes(gzip.compress(raw))
                with self.assertRaises(ValueError):
                    recipe.verify_payload(arc, "prefix")

        # Signed-only checksum header and non-digit PAX size/uid/gid values must be refused.
        signed_arc = self.folder / "signed-ck.tar.gz"
        signed_arc.write_bytes(gzip.compress(
            raw_member("usr/local/bin/ok", b"ok\n", signed_ck=True) + b"\0" * (2 * tarfile.BLOCKSIZE)
        ))
        with self.assertRaises(ValueError):
            recipe.verify_payload(signed_arc, "prefix")

        for pax_key, pax_val in (
            ("size", "+1"), ("size", "1_0"), ("size", "-1"), ("size", "00001024"),
            ("size", str(1 << 64)), ("uid", str(1 << 63)),
            ("uid", "+0"), ("uid", "00"), ("gid", "1_0"), ("gid", "01"),
            ("mtime", "nan"), ("mtime", "inf"), ("mtime", "-inf"), ("mtime", "-1"),
            ("mtime", "+1000"), ("mtime", "1_000.5"), ("mtime", "0123"), ("atime", "1e5"), ("ctime", "nan"),
            ("SCHILY.realsize", "1024"), ("SCHILY.realsize", "-1"), ("SCHILY.realsize", str(1024**3)),
            ("SUN.holesdata", "0 0"), ("SCHILY.filetype", "regular"), ("SCHILY.fflags", "schg"),
            ("SCHILY.xattr.security.capability", "cap"), ("hdrcharset", "BINARY"),
        ):
            with self.subTest(pax_num=f"{pax_key}={pax_val}"):
                body = f"{pax_key}={pax_val}\n".encode("ascii")
                n = len(body) + 2
                while len(f"{n} ".encode("ascii") + body) != n:
                    n = len(f"{n} ".encode("ascii") + body)
                rec = f"{n} ".encode("ascii") + body
                xh = tarfile.TarInfo("pax_x")
                xh.type, xh.size = tarfile.XHDTYPE, len(rec)
                m = tarfile.TarInfo("usr/local/bin/ok")
                m.size = 1 if pax_key == "size" and pax_val == "+1" else (10 if pax_key == "size" and pax_val == "1_0" else 1)
                raw = (
                    raw_member("usr/local/bin/first", b"ok\n")
                    + xh.tobuf(tarfile.USTAR_FORMAT) + pad(rec)
                    + m.tobuf(tarfile.USTAR_FORMAT) + pad(b"x" * m.size)
                    + b"\0" * (2 * tarfile.BLOCKSIZE)
                )
                arc = self.folder / f"pax-{pax_key.replace('.', '_')}-{pax_val.replace('/', '_').replace(' ', '_')}.tar.gz"
                arc.write_bytes(gzip.compress(raw))
                with self.assertRaises(ValueError):
                    recipe.verify_payload(arc, "prefix")

        # Allowed binary Apple xattr (with NUL and non-UTF-8 bytes) in PAX passes cleanly.
        bin_xattr_body = b"LIBARCHIVE.xattr.com.apple.provenance=\x01\x00\xff\xfe\n"
        xn = len(bin_xattr_body) + 2
        while len(f"{xn} ".encode("ascii") + bin_xattr_body) != xn:
            xn = len(f"{xn} ".encode("ascii") + bin_xattr_body)
        bin_xattr_rec = f"{xn} ".encode("ascii") + bin_xattr_body
        xh_xa = tarfile.TarInfo("pax_xattr")
        xh_xa.type, xh_xa.size = tarfile.XHDTYPE, len(bin_xattr_rec)
        xa_arc = self.folder / "pax-binary-xattr.tar.gz"
        xa_arc.write_bytes(gzip.compress(
            xh_xa.tobuf(tarfile.USTAR_FORMAT) + pad(bin_xattr_rec)
            + raw_member("usr/local/bin/ok", b"ok\n")
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        ))
        recipe.verify_payload(xa_arc, "prefix")

        # [P0] GNU.sparse.size=0 + GNU.sparse.offset=abc after a valid member (offset > 0) must raise ValueError,
        # never be silently swallowed as clean EOF by TarFile.next() while bsdtar extracts the member.
        def pax_rec(pairs):
            out = b""
            for k, v in pairs:
                body = f"{k}={v}\n".encode("ascii")
                n = len(body) + 2
                while len(f"{n} ".encode("ascii") + body) != n:
                    n = len(f"{n} ".encode("ascii") + body)
                out += f"{n} ".encode("ascii") + body
            return out

        sparse_rec = pax_rec([("GNU.sparse.size", "0"), ("GNU.sparse.offset", "abc")])
        xh_sparse = tarfile.TarInfo("pax_sparse")
        xh_sparse.type, xh_sparse.size = tarfile.XHDTYPE, len(sparse_rec)
        sparse_raw = (
            raw_member("usr/local/bin/ok", b"ok\n")
            + xh_sparse.tobuf(tarfile.USTAR_FORMAT) + pad(sparse_rec)
            + raw_member("etc/fictional.smuggled", b"evil\n")
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        )
        sparse_arc = self.folder / "pax-sparse-swallow.tar.gz"
        sparse_arc.write_bytes(gzip.compress(sparse_raw))
        with self.assertRaises(ValueError):
            recipe.verify_payload(sparse_arc, "prefix")
        if Path("/usr/bin/bsdtar").is_file():
            ext_dir = self.folder / "bsdtar-sparse-ext"
            ext_dir.mkdir()
            res = subprocess.run(
                ["/usr/bin/bsdtar", "-xf", str(sparse_arc), "-C", str(ext_dir)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((ext_dir / "etc/fictional.smuggled").is_file())
            real_src = self.folder / "bsdtar-real-src"
            (real_src / "usr/local/bin").mkdir(parents=True)
            (real_src / "usr/local/bin/tool").write_bytes(b"ok\n")
            for fmt_label, extra_flags in (("default", []), ("pax", ["--format", "pax"])):
                real_arc = self.folder / f"bsdtar-real-{fmt_label}.tar.gz"
                subprocess.run(
                    ["/usr/bin/bsdtar", "-czf", str(real_arc), *extra_flags, "--no-mac-metadata",
                     "-C", str(real_src), "usr"],
                    env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
                    check=True,
                )
                recipe.verify_payload(real_arc, "prefix")
            # Live bsdtar honors SCHILY.realsize (expanding a 1-byte member to 1024 bytes), while verify_payload rejects it.
            rs_rec = pax_rec([("SCHILY.realsize", "1024")])
            xh_rs = tarfile.TarInfo("pax_realsize")
            xh_rs.type, xh_rs.size = tarfile.XHDTYPE, len(rs_rec)
            rs_arc = self.folder / "pax-realsize-live.tar.gz"
            rs_arc.write_bytes(gzip.compress(
                xh_rs.tobuf(tarfile.USTAR_FORMAT) + pad(rs_rec)
                + raw_member("usr/local/bin/sparse", b"a")
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            ))
            rs_ext = self.folder / "bsdtar-realsize-ext"
            rs_ext.mkdir()
            rs_res = subprocess.run(
                ["/usr/bin/bsdtar", "-xf", str(rs_arc), "-C", str(rs_ext)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(rs_res.returncode, 0, rs_res.stderr)
            self.assertEqual((rs_ext / "usr/local/bin/sparse").stat().st_size, 1024)
            with self.assertRaises(ValueError):
                recipe.verify_payload(rs_arc, "prefix")

        # Valid GNU K-then-L symlink with '/' at raw byte 100 is accepted by verify_payload.
        kl_dir = "usr/local/" + "a" * 89
        kl_target = kl_dir + "/target"
        kl_link = kl_dir + "/mylink"
        kl_link_tgt = "./" * 52 + "target"
        self.assertTrue(kl_link.encode("ascii")[:100].endswith(b"/"))
        kl_buf = io.BytesIO()
        for kind, payload in ((tarfile.GNUTYPE_LONGNAME, (kl_target + "\x00").encode("ascii")),):
            h = tarfile.TarInfo("././@LongLink")
            h.type, h.size = kind, len(payload)
            kl_buf.write(h.tobuf(tarfile.GNU_FORMAT) + pad(payload))
        t_m = tarfile.TarInfo(kl_target[:100])
        t_m.size = 3
        kl_buf.write(t_m.tobuf(tarfile.GNU_FORMAT) + pad(b"ok\n"))
        for kind, payload in (
            (tarfile.GNUTYPE_LONGLINK, (kl_link_tgt + "\x00").encode("ascii")),
            (tarfile.GNUTYPE_LONGNAME, (kl_link + "\x00").encode("ascii")),
        ):
            h = tarfile.TarInfo("././@LongLink")
            h.type, h.size = kind, len(payload)
            kl_buf.write(h.tobuf(tarfile.GNU_FORMAT) + pad(payload))
        s_m = tarfile.TarInfo(kl_link[:100])
        s_m.type, s_m.linkname = tarfile.SYMTYPE, kl_link_tgt[:100]
        kl_buf.write(s_m.tobuf(tarfile.GNU_FORMAT) + b"\0" * (2 * tarfile.BLOCKSIZE))
        kl_arc = self.folder / "gnu-k-then-l.tar.gz"
        kl_arc.write_bytes(gzip.compress(kl_buf.getvalue()))
        recipe.verify_payload(kl_arc, "prefix")

        # Canonical duplicate a/./b rejected by tar_member.
        dup_tar = self.folder / "canonical-dot-dup.tar"
        with tarfile.open(dup_tar, "w:") as tw:
            for name in ("opt/libration/build-evidence.json", "opt/./libration/build-evidence.json"):
                ti = tarfile.TarInfo(name)
                ti.size = 2
                tw.addfile(ti, io.BytesIO(b"{}"))
        with tarfile.open(dup_tar, "r:", tarinfo=recipe._StrictTarInfo) as tr:
            with self.assertRaises(ValueError):
                recipe.tar_member(tr, "opt/libration/build-evidence.json", 1024)

        # PEP 503 extra normalization accepted; duplicate extras rejected; real road/requirements.txt accepted.
        h = "b" * 64
        recipe.verify_ci_lock(
            f"--require-hashes\n--only-binary=:all:\npsycopg[BINARY]==3.3.4 --hash=sha256:{h}\n".encode(),
            f"--require-hashes\n--only-binary=:all:\npsycopg[binary]==3.3.4 --hash=sha256:{h}\n".encode(),
        )
        with self.assertRaises(ValueError):
            recipe.verify_ci_lock(
                f"psycopg[binary,BINARY]==3.3.4 --hash=sha256:{h}\n".encode(),
                f"psycopg[binary]==3.3.4 --hash=sha256:{h}\n".encode(),
            )
        real_reqs = (Path(__file__).resolve().parents[2] / "requirements.txt").read_bytes()
        recipe.verify_ci_lock(real_reqs, real_reqs)

        # Dangling PAX x header directly before EOF zero blocks must raise ValueError.
        dangling_rec = pax_rec([("path", "usr/local/bin/dangling")])
        xh_dang = tarfile.TarInfo("pax_dang")
        xh_dang.type, xh_dang.size = tarfile.XHDTYPE, len(dangling_rec)
        dang_arc = self.folder / "pax-dangling.tar.gz"
        dang_arc.write_bytes(gzip.compress(
            raw_member("usr/local/bin/ok", b"ok\n")
            + xh_dang.tobuf(tarfile.USTAR_FORMAT) + pad(dangling_rec)
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        ))
        with self.assertRaises(ValueError):
            recipe.verify_payload(dang_arc, "prefix")

        # Non-octal size rejected across verify_payload(wheels/npm), verify_root_transfer_removed, populate_ext4,
        # verify_apt_debs, and verify_database_seed.
        for kind, ok_name, decoy_name in (("wheels", "a.whl", "b.whl"), ("npm", "_cacache/a", "_cacache/b")):
            arc = self.folder / f"{kind}-badnum.tar.gz"
            arc.write_bytes(gzip.compress(
                raw_member(ok_name, b"ok\n") + raw_member(decoy_name, smuggled, size_field=b"0_000002000\0")
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            ))
            with self.assertRaises(ValueError):
                recipe.verify_payload(arc, kind)

        guest_bad = self.folder / "guest-badnum.tar"
        guest_bad.write_bytes(
            raw_member("etc/ok", b"ok\n")
            + raw_member("usr/share/decoy", raw_member("var/tmp/libration-transfer/s", b"x\n"), size_field=b"0_000002000\0")
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        )
        with self.assertRaises(ValueError):
            with tarfile.open(guest_bad, "r:", tarinfo=recipe._GuestTarInfo) as tr:
                recipe.verify_root_transfer_removed(tr)
        execute = Mock()
        with self.assertRaises(ValueError):
            recipe.populate_ext4(guest_bad, self.folder / "guest-badnum.ext4", execute)
        execute.assert_not_called()

        # Hardlink-to-symlink alias tracking in verify_root_transfer_removed (symlink chain, regular file, chained hl, forward hl).
        for label, entries in (
            ("hl_sym_chain", [
                ("var", tarfile.DIRTYPE, "", b""),
                ("var/tmp", tarfile.DIRTYPE, "", b""),
                ("s", tarfile.SYMTYPE, "var/tmp", b""),
                ("h", tarfile.LNKTYPE, "s", b""),
                ("x", tarfile.SYMTYPE, "h/libration-transfer/secret", b""),
            ]),
            ("hl_sym_file", [
                ("var", tarfile.DIRTYPE, "", b""),
                ("var/tmp", tarfile.DIRTYPE, "", b""),
                ("s", tarfile.SYMTYPE, "var/tmp", b""),
                ("h", tarfile.LNKTYPE, "s", b""),
                ("h/libration-transfer", tarfile.DIRTYPE, "", b""),
                ("h/libration-transfer/secret", tarfile.REGTYPE, "", b"secret\n"),
            ]),
            ("chained_hl_sym", [
                ("var", tarfile.DIRTYPE, "", b""),
                ("var/tmp", tarfile.DIRTYPE, "", b""),
                ("s", tarfile.SYMTYPE, "var/tmp", b""),
                ("h1", tarfile.LNKTYPE, "s", b""),
                ("h2", tarfile.LNKTYPE, "h1", b""),
                ("h2/libration-transfer/secret", tarfile.REGTYPE, "", b"secret\n"),
            ]),
            ("forward_hl_before_sym", [
                ("h", tarfile.LNKTYPE, "s", b""),
                ("s", tarfile.SYMTYPE, "var/tmp", b""),
                ("h/libration-transfer/secret", tarfile.REGTYPE, "", b"secret\n"),
            ]),
            ("empty_hardlink_target", [
                ("h", tarfile.LNKTYPE, "", b""),
            ]),
            ("dot_hardlink_target", [
                ("h", tarfile.LNKTYPE, ".", b""),
            ]),
            ("hl_ancestor_prefix_overwrite", [
                ("h", tarfile.LNKTYPE, "a/b/file", b""),
                ("a", tarfile.SYMTYPE, "var/tmp", b""),
            ]),
        ):
            with self.subTest(hardlink_alias=label):
                buf = io.BytesIO()
                with tarfile.open(fileobj=buf, mode="w") as tw:
                    for name, kind, target, data in entries:
                        ti = tarfile.TarInfo(name)
                        ti.type, ti.linkname, ti.size = kind, target, len(data)
                        tw.addfile(ti, io.BytesIO(data) if data else None)
                buf.seek(0)
                with self.assertRaises(ValueError):
                    with tarfile.open(fileobj=buf, mode="r:", tarinfo=recipe._GuestTarInfo) as tr:
                        recipe.verify_root_transfer_removed(tr)

    def test_workload_mount_target_blocks_symlink_hardlink_and_whiteout_aliases(self):
        base = [
            ("run", tarfile.DIRTYPE, "", b""),
            ("run/lock", tarfile.DIRTYPE, "", b""),
            ("var", tarfile.DIRTYPE, "", b""),
            ("var/run", tarfile.SYMTYPE, "/run", b""),
        ]

        def write_layer(path, entries):
            with tarfile.open(path, "w:") as tw:
                for name, kind, target, data in entries:
                    ti = tarfile.TarInfo(name)
                    ti.type, ti.linkname, ti.size = kind, target, len(data)
                    tw.addfile(ti, io.BytesIO(data) if data else None)

        # Benign Debian layer with var/lock -> /run/lock and bin -> usr/bin is accepted.
        clean_layer = self.folder / "clean-debian.tar"
        write_layer(clean_layer, [
            *base,
            ("var/lock", tarfile.SYMTYPE, "/run/lock", b""),
            ("usr", tarfile.DIRTYPE, "", b""),
            ("usr/bin", tarfile.DIRTYPE, "", b""),
            ("bin", tarfile.SYMTYPE, "usr/bin", b""),
        ])
        recipe.add_workload_mount_target(clean_layer)
        with tarfile.open(clean_layer, "r:", tarinfo=recipe._StrictTarInfo) as tr:
            self.assertEqual(tr.getnames()[-1], "run/docker.sock")

        attack_cases = (
            ("chained_symlink_into_run", [
                *base,
                ("a", tarfile.SYMTYPE, "b", b""),
                ("b", tarfile.SYMTYPE, "run", b""),
                ("a/state", tarfile.REGTYPE, "", b"evil\n"),
            ]),
            ("hardlink_to_var_run_symlink", [
                *base,
                ("h", tarfile.LNKTYPE, "var/run", b""),
                ("h/state", tarfile.REGTYPE, "", b"evil\n"),
            ]),
            ("deep_hardlink_to_relative_symlink_retargeted_to_run", [
                *base,
                ("d1", tarfile.DIRTYPE, "", b""),
                ("d1/d2", tarfile.DIRTYPE, "", b""),
                ("d1/d2/run", tarfile.DIRTYPE, "", b""),
                ("d1/d2/s", tarfile.SYMTYPE, "run", b""),
                ("h", tarfile.LNKTYPE, "d1/d2/s", b""),
                ("h/poison", tarfile.REGTYPE, "", b"evil\n"),
            ]),
            ("hardlink_targeting_run_lock", [
                *base,
                ("hl", tarfile.LNKTYPE, "run/lock", b""),
            ]),
            ("standalone_absolute_symlink_to_run", [
                *base,
                ("alias", tarfile.SYMTYPE, "/run", b""),
            ]),
            ("standalone_relative_symlink_to_docker_sock", [
                *base,
                ("sub", tarfile.DIRTYPE, "", b""),
                ("sub/alias", tarfile.SYMTYPE, "../run/docker.sock", b""),
            ]),
            ("standalone_symlink_to_var_run", [
                *base,
                ("alias", tarfile.SYMTYPE, "var/run", b""),
            ]),
            ("parent_dir_symlink_to_var_writing_run", [
                *base,
                ("v", tarfile.SYMTYPE, "var", b""),
                ("v/run/docker.sock", tarfile.REGTYPE, "", b"evil\n"),
            ]),
            ("root_symlink_writing_into_run", [
                *base,
                ("d", tarfile.SYMTYPE, ".", b""),
                ("d/run/state", tarfile.REGTYPE, "", b"evil\n"),
            ]),
            ("write_through_canonical_var_lock", [
                *base,
                ("var/lock", tarfile.SYMTYPE, "/run/lock", b""),
                ("var/lock/poison", tarfile.REGTYPE, "", b"evil\n"),
            ]),
            ("non_canonical_var_lock_via_parent_symlink", [
                *base,
                ("v", tarfile.SYMTYPE, "var", b""),
                ("v/lock", tarfile.SYMTYPE, "/run/lock", b""),
            ]),
            ("oci_whiteout_run", [
                *base,
                (".wh.run", tarfile.REGTYPE, "", b""),
            ]),
            ("oci_whiteout_var_run", [
                *base,
                ("var/.wh.run", tarfile.REGTYPE, "", b""),
            ]),
            ("oci_whiteout_via_var_symlink", [
                *base,
                ("v", tarfile.SYMTYPE, "var", b""),
                ("v/.wh.run", tarfile.REGTYPE, "", b""),
            ]),
            ("symlink_overwriting_existing_dir", [
                *base,
                ("a", tarfile.DIRTYPE, "", b""),
                ("a/foo", tarfile.REGTYPE, "", b"ok\n"),
                ("a", tarfile.SYMTYPE, "run", b""),
            ]),
            ("regular_file_overwriting_symlink", [
                *base,
                ("alias", tarfile.SYMTYPE, "usr", b""),
                ("alias", tarfile.REGTYPE, "", b"overwrite\n"),
            ]),
            ("non_dir_root_member", [
                *base,
                (".", tarfile.SYMTYPE, "/run", b""),
            ]),
        )
        for label, entries in attack_cases:
            with self.subTest(attack=label):
                bad = self.folder / f"attack-{label}.tar"
                write_layer(bad, entries)
                with self.assertRaisesRegex(ValueError, "workload .*mount target"):
                    recipe.add_workload_mount_target(bad)


if __name__ == "__main__":
    unittest.main()
