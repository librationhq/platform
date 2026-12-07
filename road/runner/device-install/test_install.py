"""Fictional device delivery through the same copy and commit operation."""
import hashlib
import importlib.util
import base64
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tarfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


class Installation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name).resolve()
        self.target = self.folder / "LibrationRunner"
        self.bundle = self.folder / "bundle"
        self.payload = self.bundle / "payload"
        self.host = self.payload / "libexec/host-v1"
        self.host.mkdir(parents=True)
        for directory in ("app", "state"):
            (self.payload / directory).mkdir()
        (self.host / "config.json").write_bytes(b'{"fictional":"configuration"}\n')
        self.app = module("apply")
        self.uid, self.gid = os.getuid(), os.getgid()
        self.signed = {"runner_uid": self.uid, "config_sha256": hashlib.sha256(
            (self.host / "config.json").read_bytes()).hexdigest(), "image": {"fictional": True}, "sources": {}}
        self.pin = self.app.make_manifest(self.bundle, self.signed)

    def apply(self):
        return self.app.install(self.bundle, self.pin, self.target, self.uid, self.gid, self.uid, self.gid)

    def test_interrupted_publication_retries_and_repeat_is_exact(self):
        original = os.rename

        def interrupted(was, becomes):
            if becomes == self.target:
                raise InterruptedError("fictional interruption before publication")
            return original(was, becomes)

        with patch.object(self.app.os, "rename", side_effect=interrupted):
            with self.assertRaises(InterruptedError):
                self.apply()
        self.assertFalse(self.target.exists())
        # Like an interruption that killed the process before its finally block.
        pending = self.target.with_name(".LibrationRunner-incoming")
        pending.mkdir(mode=0o700, exist_ok=True)
        (pending / "partial").write_bytes(b"partial fictional bytes")
        self.assertEqual(self.apply(), self.signed["config_sha256"])
        self.assertFalse(pending.exists())
        self.assertEqual(self.apply(), self.signed["config_sha256"])
        self.assertEqual((self.target / "app/_work").stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.target / "state/slot").stat().st_mode & 0o777, 0o700)
        self.assertFalse((self.target / "app/.runner").exists())

    def test_sealed_manifest_reserves_runtime_names_across_mac_aliases(self):
        entries = self.app.tree(self.payload)
        for name in ("app/.RUNNER", "app/_Work", "app/_TMP", "app/_DIAG",
                     "LISTENER.lock", "state/Slot", "state/.Registration-Import"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.app.validate_inventory({**entries, name: ["directory", 0o755]})
        with self.assertRaises(ValueError):
            self.app.validate_inventory({**entries, "app/Café": ["directory", 0o755],
                                         "app/Cafe\u0301": ["directory", 0o755]})

    def test_sealed_manifest_accepts_direct_vendor_alias_and_refuses_indirect_target(self):
        entries = self.app.tree(self.payload)
        entries.update({"app/bin": ["directory", 0o755], "app/lib": ["directory", 0o755],
                        "app/lib/tool": ["file", 0o755, "a" * 64],
                        "app/bin/tool": ["symlink", "../lib/tool"]})
        self.app.validate_inventory(entries)
        entries["app/bin/docs"] = ["symlink", "../lib"]
        entries["app/bin/readme"] = entries["app/readme"] = ["file", 0o644, "b" * 64]
        for target in ("tool", "docs/../readme"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.app.validate_inventory({**entries, "app/bin/other": ["symlink", target]})

    def test_runtime_archives_screen_link_metadata_before_extraction(self):
        for vendor in ("python", "runner"):
            prefix = "python/" if vendor == "python" else ""
            archive = self.folder / (vendor + ".tar.gz")
            with tarfile.open(archive, "w:gz") as writer:
                writer.addfile(tarfile.TarInfo(prefix + "bin/tool"))
                for alias, target in (("current", "tool"), ("default", "current")):
                    entry = tarfile.TarInfo(prefix + "bin/" + alias)
                    entry.type, entry.linkname = tarfile.SYMTYPE, target
                    writer.addfile(entry)
            destination = self.folder / vendor
            with self.subTest(vendor=vendor), patch.object(self.app.subprocess, "run") as extract:
                with self.assertRaises(ValueError):
                    getattr(self.app, "unpack_" + vendor)(archive, destination)
                extract.assert_not_called()
                self.assertFalse(destination.exists())

    def test_unsafe_or_changed_delivery_never_publishes(self):
        config = self.host / "config.json"
        config.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "delivery digest"):
            self.apply()
        self.assertFalse(self.target.exists())
        config.unlink()
        config.symlink_to(self.bundle / "bundle.json")
        with self.assertRaises((OSError, ValueError)):
            self.apply()
        self.assertFalse(self.target.exists())

    def test_existing_changed_install_and_unsafe_prefix_are_preserved(self):
        self.apply()
        changed = self.target / "app/unexpected"
        changed.touch()
        with self.assertRaisesRegex(ValueError, "installed inventory"):
            self.apply()
        self.assertTrue(changed.exists())
        alias = self.folder / "alias"
        alias.symlink_to(self.target)
        with self.assertRaises((ValueError, OSError)):
            self.app.install(self.bundle, self.pin, alias / "other", self.uid, self.gid, self.uid, self.gid)
        self.assertFalse((self.target / "other").exists())

    def test_public_cli_cannot_install_from_workstation_identity(self):
        if self.uid != 0:
            with self.assertRaisesRegex(ValueError, "Mac administrator"):
                self.app.production_account()

    def test_unknown_pending_path_is_preserved(self):
        pending = self.target.with_name(".LibrationRunner-incoming")
        pending.mkdir(mode=0o700)
        contents = pending / "unowned"
        contents.touch()
        with self.assertRaises(OSError):
            self.apply()
        self.assertTrue(contents.is_file())

    def test_registration_retries_an_interrupted_import_without_replacing_state(self):
        self.apply()
        home = self.folder / "fictional-home"
        source = home / ".libration-runner/registration-2.338.2"
        source.mkdir(parents=True, mode=0o700)
        for name in self.app.RECORDS:
            record = source / name
            record.write_bytes(b"ordinary fictional placeholder\n")
            record.chmod(0o600)

        def import_fictional():
            self.app.import_registration(self.bundle, self.pin, self.uid, self.gid,
                                         self.target, home, self.uid, self.gid)

        original = os.rename

        def interrupted(path, dest):
            if dest.name == ".credentials":
                raise InterruptedError("fictional interruption after one record")
            return original(path, dest)

        with patch.object(self.app.os, "rename", side_effect=interrupted):
            with self.assertRaises(InterruptedError):
                import_fictional()
        self.assertTrue((self.target / "app/.runner").is_file())
        self.assertFalse((self.target / "app/.credentials").exists())
        import_fictional()
        import_fictional()
        ordinary = self.app.ordinary

        def reject_record_read(path, *args):
            self.assertNotIn(path.name, self.app.RECORDS)
            return ordinary(path, *args)

        with patch.object(self.app, "ordinary", side_effect=reject_record_read):
            with self.assertRaisesRegex(ValueError, "installed inventory differs"):
                self.apply()
        (source / ".runner").write_bytes(b"a different fictional placeholder\n")
        with self.assertRaisesRegex(ValueError, "existing registration record differs"):
            import_fictional()

    def test_registration_stage_retries_without_reusing_or_discarding_a_copy(self):
        archive = self.folder / "release.tar.gz"
        with tarfile.open(archive, "w:gz") as writer:
            data = b"ordinary fictional config script\n"
            record = tarfile.TarInfo("config.sh")
            record.mode, record.size = 0o755, len(data)
            writer.addfile(record, io.BytesIO(data))
        pin = hashlib.sha256(archive.read_bytes()).hexdigest()
        target = self.folder / self.app.REGISTRATION

        def stage(preserve=False):
            self.app.prepare_registration(self.folder, archive, pin, self.uid, preserve_unregistered=preserve)

        with patch.object(self.app.os, "rename", side_effect=InterruptedError("ordinary fictional interruption")):
            with self.assertRaises(InterruptedError):
                stage()
        self.assertFalse(target.exists())
        stage()
        with self.assertRaisesRegex(ValueError, "already exists and was preserved"):
            stage()
        stage(preserve=True)
        preserved, = self.folder.glob(".registration-preserved-*/registration/config.sh")
        self.assertEqual(preserved.read_bytes(), data)
        (target / ".runner").write_bytes(b"ordinary fictional registration state\n")
        with self.assertRaisesRegex(ValueError, "existing registration state was preserved"):
            stage(preserve=True)
        self.assertTrue((target / ".runner").exists())

    def bootstrap_fixture(self):
        kit = self.folder / "fictional-kit"
        kit.mkdir()
        scripts = {name: b"fictional script bytes\n" for name in ("apply.py", "prepare.py")}
        for name, data in scripts.items():
            (kit / name).write_bytes(data)
        receipt = self.app.encoded({"schema": "libration-device-kit-v1", "blobs": {
            f"road/runner/device-install/{name}": base64.b64encode(data).decode("ascii")
            for name, data in scripts.items()}, "receipt": {}})
        (kit / "kit.json").write_bytes(receipt)
        archive = self.folder / "fictional-python.tar.gz"
        with tarfile.open(archive, "w:gz") as output:
            for name in ("python/bin/python3.14", "python/lib/python3.14/pathlib/__init__.py"):
                data = b"ordinary fictional runtime\n"
                entry = tarfile.TarInfo(name)
                entry.mode, entry.size = 0o755, len(data)
                output.addfile(entry, io.BytesIO(data))
        pin = hashlib.sha256(archive.read_bytes()).hexdigest()
        args = SimpleNamespace(kit=kit, kit_sha256=hashlib.sha256(receipt).hexdigest(), python_archive=archive,
                               runner_archive=self.folder / "runner", launcher=self.folder / "launcher",
                               image=self.folder / "image", output=self.folder / "output")
        return args, pin

    def test_offline_bootstrap_copies_verified_inputs_and_discards_interrupted_scratch(self):
        args, pin = self.bootstrap_fixture()
        paths = []

        def child(command, **options):
            runtime, kit = map(Path, command[6:8])
            paths.append(runtime.parent.parent)
            self.assertEqual(command[:5], [runtime / "bin/python3.14", "-I", "-S", "-B", "-c"])
            self.assertEqual(options["env"], {"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            self.assertEqual((kit / "kit.json").read_bytes(), (args.kit / "kit.json").read_bytes())
            self.assertEqual((kit / "apply.py").read_bytes(), (args.kit / "apply.py").read_bytes())
            self.assertEqual(Path(command[10]).read_bytes(), args.python_archive.read_bytes())
            self.assertEqual(options["cwd"].stat().st_mode & 0o777, 0o700)
            if len(paths) == 1:
                raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            self.app.bootstrap_assemble(args, pin, launch=child)
        self.assertFalse(paths[0].exists())
        self.assertFalse(args.output.exists())
        self.app.bootstrap_assemble(args, pin, launch=child)
        self.assertNotEqual(paths[0], paths[1])
        self.assertFalse(paths[1].exists())

    def test_offline_bootstrap_refuses_changed_script_or_archive_before_launch(self):
        args, pin = self.bootstrap_fixture()
        script = args.kit / "prepare.py"
        previous = script.read_bytes()
        for path in (script, args.python_archive):
            with self.subTest(path=path.name), patch.object(self.app, "unpack_python") as unpack:
                path.write_bytes(b"changed fictional bytes")
                with self.assertRaisesRegex(ValueError, "delivery digest differs"):
                    self.app.bootstrap_assemble(args, pin, launch=self.fail)
                unpack.assert_not_called()
                self.assertFalse(list(self.folder.glob("device-bootstrap-*")))
                script.write_bytes(previous)

    def test_apple_entry_refuses_bad_pins_and_child_rejects_an_external_prefix(self):
        args, _ = self.bootstrap_fixture()
        marker = self.folder / "fictional-script-ran"
        (args.kit / "prepare.py").write_text(f"open({str(marker)!r}, 'w').close()\n")
        command = [self.app.APPLE_PYTHON, "-I", "-S", "-B", HERE / "apply.py", "bootstrap-assemble",
                   args.kit, args.kit_sha256, *(getattr(args, name) for name in self.app.ASSEMBLY_PATHS)]
        result = subprocess.run(command, capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("delivery digest differs", result.stderr)
        result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", self.app.ASSEMBLY_ENTRY,
                                 self.folder / "private-runtime", args.kit],
                                capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("private Python version, prefix or standard library differs", result.stderr)
        self.assertFalse(marker.exists())
        self.assertFalse(args.output.exists())

    def test_documented_apple_entry_checks_the_script_before_interpreting_its_bytes(self):
        readme = (HERE / "README.md").read_text().split("## Assemble the physical packet", 1)[1]
        bootstrap = readme.split(" -I -S -B -c '\n", 1)[1].split("\n' ", 1)[0]
        script = self.folder / "fictional-apply.py"
        marker = self.folder / "fictional-script-ran"
        original = b"print('verified fictional entry')\n"
        script.write_bytes(original + f"open({str(marker)!r}, 'w').close()\n".encode())
        command = [self.app.APPLE_PYTHON, "-I", "-S", "-B", "-c", bootstrap, script,
                   hashlib.sha256(original).hexdigest()]
        result = subprocess.run(command, capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("device installer digest differs", result.stderr)
        self.assertFalse(marker.exists())
        script.write_bytes(original)
        result = subprocess.run(command, capture_output=True, text=True, env={}, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "verified fictional entry\n")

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
    def _pad_tar_block(data):
        rem = len(data) % tarfile.BLOCKSIZE
        return data + (b"\0" * (tarfile.BLOCKSIZE - rem) if rem else b"")

    def _write_pax_differential_tar_gz(self, path, header_type, pax_headers, raw_name, payload=b"fictional\n", extra_x=None):
        import gzip
        buf = io.BytesIO()
        pax_bytes = self._pax_record(pax_headers)
        hdr = tarfile.TarInfo("pax_header")
        hdr.type = header_type
        hdr.size = len(pax_bytes)
        buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
        if pax_bytes:
            buf.write(self._pad_tar_block(pax_bytes))
        if extra_x is not None:
            pax2 = self._pax_record(extra_x)
            hdr2 = tarfile.TarInfo("pax_header_2")
            hdr2.type = tarfile.XHDTYPE
            hdr2.size = len(pax2)
            buf.write(hdr2.tobuf(tarfile.USTAR_FORMAT))
            if pax2:
                buf.write(self._pad_tar_block(pax2))
        member = tarfile.TarInfo(raw_name)
        member.mode = 0o755
        member.size = len(payload)
        buf.write(member.tobuf(tarfile.USTAR_FORMAT))
        buf.write(self._pad_tar_block(payload))
        buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
        path.write_bytes(gzip.compress(buf.getvalue()))

    def test_unpack_vendor_rejects_pax_global_and_malformed_extended_headers(self):
        for vendor, safe_name in (("python", "python/bin/python3.14"), ("runner", "config.sh")):
            cases = (
                ("global_path_override", tarfile.XGLTYPE, {"path": safe_name}, "evil.txt", None),
                ("global_empty", tarfile.XGLTYPE, {}, safe_name, None),
                ("solaris_x", tarfile.SOLARIS_XHDTYPE, {"path": safe_name}, "evil.txt", None),
                ("stacked_x", tarfile.XHDTYPE, {"path": safe_name}, "ustar.txt", {"path": "evil.txt"}),
                ("empty_x_path", tarfile.XHDTYPE, {"path": ""}, safe_name, None),
            )
            for label, htype, headers, raw_name, extra_x in cases:
                with self.subTest(vendor=vendor, case=label):
                    archive = self.folder / f"{vendor}-{label}.tar.gz"
                    self._write_pax_differential_tar_gz(archive, htype, headers, raw_name, extra_x=extra_x)
                    destination = self.folder / f"dest-{vendor}-{label}"
                    with patch.object(self.app.subprocess, "run") as extract:
                        with self.assertRaises(ValueError):
                            getattr(self.app, "unpack_" + vendor)(archive, destination)
                        extract.assert_not_called()
                        self.assertFalse(destination.exists())

    def test_unpack_vendor_verifies_extracted_tree_against_tar_inventory(self):
        archive = self.folder / "runner-clean.tar.gz"
        data = b"ordinary fictional script\n"
        with tarfile.open(archive, "w:gz") as writer:
            entry = tarfile.TarInfo("config.sh")
            entry.mode, entry.size = 0o755, len(data)
            writer.addfile(entry, io.BytesIO(data))

        def inject_extra_file(cmd, **kwargs):
            dest = Path(cmd[cmd.index("-C") + 1])
            (dest / "config.sh").write_bytes(data)
            (dest / ".runner").write_bytes(b"injected\n")

        def tamper_bytes(cmd, **kwargs):
            dest = Path(cmd[cmd.index("-C") + 1])
            (dest / "config.sh").write_bytes(b"tampered fictional bytes!!\n")

        def inject_symlink(cmd, **kwargs):
            dest = Path(cmd[cmd.index("-C") + 1])
            (dest / "config.sh").symlink_to("/etc/hosts")

        for label, side_effect in (("extra_reserved", inject_extra_file),
                                   ("tampered_bytes", tamper_bytes),
                                   ("unexpected_symlink", inject_symlink)):
            with self.subTest(case=label):
                destination = self.folder / f"post-{label}"
                with patch.object(self.app.subprocess, "run", side_effect=side_effect):
                    with self.assertRaises(ValueError):
                        self.app.unpack_runner(archive, destination)
                self.assertFalse(destination.exists())

    def test_unpack_vendor_accepts_bsdtar_pax_long_dir_and_rejects_padding_or_dup_differentials(self):
        import gzip

        # [P0-A] Real bsdtar --format pax directory with >100-char path passes cleanly.
        src = self.folder / "pax-long-src"
        long_dir = src / "python" / ("segment_" + "a" * 55) / ("segment_" + "b" * 55)
        long_dir.mkdir(parents=True)
        (long_dir / "tool.py").write_bytes(b"print('ok')\n")
        pax_archive = self.folder / "bsdtar-pax-long.tar.gz"
        subprocess.run(
            ["/usr/bin/bsdtar", "-czf", str(pax_archive), "--format", "pax", "--no-mac-metadata", "--no-xattrs",
             "-C", str(src), "python"],
            env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
            check=True,
        )
        dest = self.folder / "bsdtar-pax-dest"
        self.app.unpack_python(pax_archive, dest)
        self.assertTrue((dest / "python" / ("segment_" + "a" * 55) / ("segment_" + "b" * 55) / "tool.py").is_file())

        # [P0-B] PAX x header with non-zero padding, embedded NUL truncation, or duplicate keys.
        def build_custom_pax(pax_payload, size_override=None, pad_byte=b"\0", raw_name="python/bin/tool"):
            buf = io.BytesIO()
            hdr = tarfile.TarInfo("pax_x")
            hdr.type = tarfile.XHDTYPE
            hdr.size = len(pax_payload) if size_override is None else size_override
            buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
            block_len = ((hdr.size + tarfile.BLOCKSIZE - 1) // tarfile.BLOCKSIZE) * tarfile.BLOCKSIZE
            padded = pax_payload + pad_byte * (block_len - len(pax_payload))
            buf.write(padded[:block_len])
            m = tarfile.TarInfo(raw_name)
            m.size = 0
            buf.write(m.tobuf(tarfile.USTAR_FORMAT))
            buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
            return gzip.compress(buf.getvalue())

        rec = self._pax_record({"path": "python/bin/tool"})
        dup_rec = rec + self._pax_record({"path": "python/bin/tool"})
        nul_rec = rec + b"\x00" + self._pax_record({"comment": "x"})
        for label, blob in (
            ("pax_nonzero_padding", build_custom_pax(rec, size_override=len(rec), pad_byte=b"X")),
            ("pax_embedded_nul", build_custom_pax(nul_rec)),
            ("pax_duplicate_key", build_custom_pax(dup_rec)),
        ):
            with self.subTest(case=label):
                p = self.folder / f"{label}.tar.gz"
                p.write_bytes(blob)
                with self.assertRaises(ValueError):
                    self.app.unpack_python(p, self.folder / f"out-{label}")

        # [P0-C] GNU LongLink (L) with non-zero padding or embedded NUL.
        def build_gnulong(payload, size_override, pad_tail=b""):
            buf = io.BytesIO()
            hdr = tarfile.TarInfo("././@LongLink")
            hdr.type = tarfile.GNUTYPE_LONGNAME
            hdr.size = size_override
            buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
            block_len = ((size_override + tarfile.BLOCKSIZE - 1) // tarfile.BLOCKSIZE) * tarfile.BLOCKSIZE
            data = payload + pad_tail
            buf.write(data.ljust(block_len, b"\0")[:block_len])
            m = tarfile.TarInfo("ustar_ignored")
            m.size = 0
            buf.write(m.tobuf(tarfile.USTAR_FORMAT))
            buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
            return gzip.compress(buf.getvalue())

        for label, blob in (
            ("gnu_nonzero_padding", build_gnulong(b"python/bin/a", 12, b"/../../evil\x00")),
            ("gnu_embedded_nul", build_gnulong(b"python/bin/a\x00evil\x00", 18)),
        ):
            with self.subTest(case=label):
                p = self.folder / f"{label}.tar.gz"
                p.write_bytes(blob)
                with self.assertRaises(ValueError):
                    self.app.unpack_python(p, self.folder / f"out-{label}")

        # [P2-3] Non-zero size on directory/symlink or disallowed tar typeflags (CONTTYPE, VOLHDR, DUMPDIR) must be refused.
        for label, mtype, linkname in (
            ("dir_nonzero_size", tarfile.DIRTYPE, ""),
            ("sym_nonzero_size", tarfile.SYMTYPE, "tool"),
            ("conttype_member", tarfile.CONTTYPE, ""),
            ("volhdr_member", b"V", ""),
            ("dumpdir_member", b"D", ""),
        ):
            with self.subTest(case=label):
                dir_buf = io.BytesIO()
                d = tarfile.TarInfo("python/bin/item")
                d.type = mtype
                d.linkname = linkname
                d.size = 5
                dir_buf.write(d.tobuf(tarfile.GNU_FORMAT if mtype in (b"V", b"D") else tarfile.USTAR_FORMAT))
                dir_buf.write(b"12345".ljust(tarfile.BLOCKSIZE, b"\0"))
                dir_buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
                p = self.folder / f"{label}.tar.gz"
                p.write_bytes(gzip.compress(dir_buf.getvalue()))
                with self.assertRaises(ValueError):
                    self.app.unpack_python(p, self.folder / f"out-{label}")

        # Strict ASCII-octal numeric header fields, unsigned checksum, and PAX size/uid/gid grammar.
        def build_numeric_tar(size_field=None, signed_ck=False, vendor_name="python/bin/decoy"):
            smug = tarfile.TarInfo("python/bin/smuggled")
            smug.size = 5
            smug_blob = smug.tobuf(tarfile.USTAR_FORMAT) + b"evil\n".ljust(tarfile.BLOCKSIZE, b"\0")
            decoy = tarfile.TarInfo(vendor_name)
            decoy.size = len(smug_blob)
            hdr = bytearray(decoy.tobuf(tarfile.USTAR_FORMAT))
            if size_field is not None:
                hdr[124:136] = size_field.ljust(12, b"\0")[:12]
            if signed_ck:
                hdr[297:301] = b"\x80\x80\x80\x80"
                hdr[148:156] = b"        "
                ck = sum(b - 256 if b >= 128 else b for b in hdr)
                hdr[148:156] = f"{ck:06o}\0 ".encode("ascii")
            else:
                hdr[148:156] = b"        "
                hdr[148:156] = f"{sum(hdr):06o}\0 ".encode("ascii")
            return gzip.compress(bytes(hdr) + smug_blob + b"\0" * (2 * tarfile.BLOCKSIZE))

        for label, kwargs in (
            ("size_underscore", {"size_field": b"0_000002000\0"}),
            ("size_plus", {"size_field": b"+" + b"0000002000\0"}),
            ("size_octal_prefix", {"size_field": b"0o2000\0"}),
            ("size_leading_lf", {"size_field": b"\n0000002000\0"}),
            ("size_base256", {"size_field": b"\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x04\x00"}),
            ("signed_checksum", {"signed_ck": True}),
        ):
            with self.subTest(numeric_case=label):
                p = self.folder / f"{label}.tar.gz"
                p.write_bytes(build_numeric_tar(**kwargs))
                with patch.object(self.app.subprocess, "run") as extract:
                    with self.assertRaises(ValueError):
                        self.app.unpack_python(p, self.folder / f"out-{label}")
                    extract.assert_not_called()

        for pax_key, pax_val in (
            ("size", "+1"), ("size", "1_0"), ("size", "-1"), ("size", "00001024"),
            ("size", str(1 << 64)), ("uid", str(1 << 63)),
            ("uid", "+0"), ("uid", "00"), ("mtime", "nan"), ("mtime", "inf"),
            ("mtime", "-1"), ("mtime", "1_000.5"), ("mtime", "0123"),
            ("SCHILY.realsize", "1024"), ("SCHILY.realsize", "-1"), ("SCHILY.realsize", str(1024**3)),
            ("SUN.holesdata", "0 0"), ("SCHILY.filetype", "regular"), ("SCHILY.fflags", "schg"),
            ("SCHILY.xattr.security.capability", "cap"), ("hdrcharset", "BINARY"),
        ):
            with self.subTest(pax_num=f"{pax_key}={pax_val}"):
                p = self.folder / f"pax-num-{pax_key.replace('.', '_')}-{pax_val.replace(' ', '_')}.tar.gz"
                p.write_bytes(build_custom_pax(self._pax_record({pax_key: pax_val})))
                with self.assertRaises(ValueError):
                    self.app.unpack_python(p, self.folder / f"out-pax-{pax_key.replace('.', '_')}-{pax_val.replace(' ', '_')}")

        # Real /usr/bin/bsdtar default-format archive (which emits LIBARCHIVE.xattr.com.apple.* with raw binary bytes)
        # and --format pax archive both pass cleanly.
        if Path("/usr/bin/bsdtar").is_file():
            for fmt_label, extra_flags in (("default", []), ("pax", ["--format", "pax"])):
                with self.subTest(bsdtar_format=fmt_label):
                    bsrc = self.folder / f"bsdtar-ok-{fmt_label}"
                    (bsrc / "python/bin").mkdir(parents=True)
                    (bsrc / "python/bin/tool.py").write_bytes(b"print('ok')\n")
                    barc = self.folder / f"bsdtar-ok-{fmt_label}.tar.gz"
                    subprocess.run(
                        ["/usr/bin/bsdtar", "-czf", str(barc), *extra_flags, "--no-mac-metadata",
                         "-C", str(bsrc), "python"],
                        env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
                        check=True,
                    )
                    dest_ok = self.folder / f"dest-bsdtar-ok-{fmt_label}"
                    self.app.unpack_python(barc, dest_ok)
                    self.assertEqual((dest_ok / "python/bin/tool.py").read_bytes(), b"print('ok')\n")

        # [P0] GNU.sparse.size=0 + GNU.sparse.offset=abc after a valid member (offset > 0) must not be swallowed as EOF.
        sparse_rec = self._pax_record({"GNU.sparse.size": "0", "GNU.sparse.offset": "abc"})
        first = tarfile.TarInfo("python/bin/ok")
        first.size = 2
        xh = tarfile.TarInfo("pax_sparse")
        xh.type, xh.size = tarfile.XHDTYPE, len(sparse_rec)
        smug = tarfile.TarInfo("python/bin/smuggled")
        smug.size = 4
        sparse_raw = (
            first.tobuf(tarfile.USTAR_FORMAT) + b"ok".ljust(tarfile.BLOCKSIZE, b"\0")
            + xh.tobuf(tarfile.USTAR_FORMAT) + sparse_rec.ljust(tarfile.BLOCKSIZE, b"\0")
            + smug.tobuf(tarfile.USTAR_FORMAT) + b"evil".ljust(tarfile.BLOCKSIZE, b"\0")
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        )
        p_sparse = self.folder / "pax-sparse-swallow.tar.gz"
        p_sparse.write_bytes(gzip.compress(sparse_raw))
        with patch.object(self.app.subprocess, "run") as extract:
            with self.assertRaises(ValueError):
                self.app.unpack_python(p_sparse, self.folder / "out-pax-sparse")
            extract.assert_not_called()

        # Valid GNU K-then-L symlink whose raw 100-byte header name ends with '/' must be accepted.
        prefix_dir = "python/" + "a" * 92
        target_rel = prefix_dir + "/target.py"
        link_rel = prefix_dir + "/link.py"
        link_tgt = "./" * 52 + "target.py"
        self.assertTrue(link_rel.encode("ascii")[:100].endswith(b"/"))
        kl_buf = io.BytesIO()
        gn_t = (target_rel + "\x00").encode("ascii")
        h = tarfile.TarInfo("././@LongLink")
        h.type, h.size = tarfile.GNUTYPE_LONGNAME, len(gn_t)
        kl_buf.write(h.tobuf(tarfile.GNU_FORMAT) + gn_t.ljust(((len(gn_t) + 511) // 512) * 512, b"\0"))
        tinfo = tarfile.TarInfo(target_rel[:100])
        tinfo.size = 3
        kl_buf.write(tinfo.tobuf(tarfile.GNU_FORMAT) + b"ok\n".ljust(512, b"\0"))
        for kind, payload in (
            (tarfile.GNUTYPE_LONGLINK, (link_tgt + "\x00").encode("ascii")),
            (tarfile.GNUTYPE_LONGNAME, (link_rel + "\x00").encode("ascii")),
        ):
            h = tarfile.TarInfo("././@LongLink")
            h.type, h.size = kind, len(payload)
            kl_buf.write(h.tobuf(tarfile.GNU_FORMAT) + payload.ljust(((len(payload) + 511) // 512) * 512, b"\0"))
        sinfo = tarfile.TarInfo(link_rel[:100])
        sinfo.type, sinfo.linkname = tarfile.SYMTYPE, link_tgt[:100]
        kl_buf.write(sinfo.tobuf(tarfile.GNU_FORMAT) + b"\0" * (2 * tarfile.BLOCKSIZE))
        kl_arc = self.folder / "gnu-k-then-l.tar.gz"
        kl_arc.write_bytes(gzip.compress(kl_buf.getvalue()))
        with tarfile.open(kl_arc, "r:gz", tarinfo=self.app._StrictTarInfo) as tr:
            kl_members = [(m.name, m.type, m.linkname) for m in tr]
        self.assertEqual(kl_members, [(target_rel, tarfile.REGTYPE, ""), (link_rel, tarfile.SYMTYPE, link_tgt)])


if __name__ == "__main__":
    unittest.main()
