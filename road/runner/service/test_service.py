"""Exercise offline service admission using only temporary fictional paths."""

import hashlib
import io
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tarfile
import tempfile
import unittest

from prepare import archive_inventory


HERE = Path(__file__).resolve().parent
INSTALL = "/Library/Application Support/LibrationRunner"
PIN = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ServiceTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.install = self.folder / "installed"
        self.app = self.install / "app"
        self.app.mkdir(parents=True)
        for name in ("_diag", "_work", "_tmp"):
            (self.app / name).mkdir(mode=0o700)
        self.lock = self.install / "listener.lock"
        self.lock.touch(mode=0o600)
        self.guard = self.write(self.install / "runner-service.pl", b"fictional installed guard")
        self.launcher = self.write(self.install / "libration-job-vm", b"fictional launcher", 0o755)
        self.config = self.write(self.app / "config.sh", b"fictional configuration script", 0o755)
        self.listener = self.write(self.app / "bin/Runner.Listener", b"fictional listener", 0o755)
        self.worker = self.write(self.app / "bin/Runner.Worker", b"fictional worker", 0o755)
        self.node = self.write(self.app / "externals/node24/bin/node", b"fictional node", 0o755)
        self.javascript = self.write(self.app / "bin/RunnerService.js", b"fictional javascript")
        (self.app / "bin/relative.link").symlink_to("Runner.Listener")
        app = {
            key: ["directory"] for key in ("bin", "externals", "externals/node24", "externals/node24/bin")
        }
        app.update({str(file.relative_to(self.app)): ["file", digest(file)]
                    for file in (self.config, self.listener, self.worker, self.node, self.javascript)})
        app["bin/relative.link"] = ["symlink", "Runner.Listener"]
        self.manifest = self.write(self.install / "expected.json", json.dumps({
            "archive_sha256": PIN, "guard_sha256": digest(self.guard),
            "launcher_sha256": digest(self.launcher), "app": app,
        }).encode())

    @staticmethod
    def write(path, contents, mode=0o644):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
        path.chmod(mode)
        return path

    def check(self, command="verify-fixture"):
        return subprocess.run(
            ["/usr/bin/env", "-i", "/usr/bin/perl", HERE / "runner-service.pl", command, self.install],
            capture_output=True, text=True,
        )

    @staticmethod
    def upstream_settings():
        return {
            "agentId": 123, "agentName": "platform-mac-01", "poolId": 45, "poolName": "platform-isolated",
            "disableUpdate": True, "serverUrl": "https://pipelines.actions.githubusercontent.com/fictional-slot/",
            "gitHubUrl": "https://github.com/librationhq", "workFolder": "_work", "isHostedServer": True,
            "useRunnerAdminFlow": True,
        }

    def check_registered(self, settings_bytes):
        self.write(self.app / ".runner", settings_bytes, 0o600)
        # Empty placeholders exercise only metadata. The guard never opens these records.
        for name in (".credentials", ".credentials_rsaparams"):
            self.write(self.app / name, b"", 0o600)
        result = self.check("verify-fixture-registered")
        self.assertEqual((self.app / ".runner").read_bytes(), settings_bytes)
        self.assertFalse(self.lock.read_bytes())
        return result

    def test_registered_guard_reads_pinned_runner_format(self):
        settings = json.dumps(self.upstream_settings(), indent=2).encode()
        for preamble in (b"\xef\xbb\xbf", b""):
            with self.subTest(preamble=bool(preamble)):
                result = self.check_registered(preamble + settings)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "runner-service: fixture layout verified\n")

    def test_registered_guard_refuses_wrong_routes_and_options(self):
        for key, value in (("gitHubUrl", "https://github.com/librationhq/platform"), ("poolName", "Default"),
                           ("agentName", "fictional-runner"), ("workFolder", "/fictional-work"),
                           ("disableUpdate", 1), ("ephemeral", "false"), ("ephemeral", True),
                           ("monitorSocketAddress", "0"), ("monitorSocketAddress", None), ("isHostedServer", False)):
            with self.subTest(key=key, value=value):
                settings = {**self.upstream_settings(), key: value}
                result = self.check_registered(json.dumps(settings).encode())
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn("registered settings differ from the approved slot", result.stderr)

    def test_registered_guard_refuses_ambiguous_routing_keys(self):
        settings = json.dumps(self.upstream_settings()).encode()
        for additional in (b'"poolName":"Default",', b'"PoolName":"Default",',
                           b'"pool\\u004eame":"Default",'):
            with self.subTest(key=additional):
                result = self.check_registered(b"{" + additional + settings[1:])
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn("ambiguous registered field", result.stderr)

    def test_registered_guard_requires_upstream_field_names_and_one_preamble(self):
        settings = json.dumps(self.upstream_settings()).encode()
        cases = (
            (settings.replace(b'"poolName"', b'"PoolName"'), "unexpected registered field"),
            (b'{"label":"platform-guest",' + settings[1:], "unexpected registered field"),
            (b"\xef\xbb\xbf\xef\xbb\xbf" + settings, "invalid installed JSON"),
        )
        for contents, message in cases:
            with self.subTest(message=message):
                result = self.check_registered(contents)
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn(message, result.stderr)

    def test_launcher_plists_are_native_inactive_outputs_for_two_distinct_domains(self):
        output = self.folder / "plists"
        subprocess.run([sys.executable, HERE / "prepare.py", "plists", output], check=True, capture_output=True)
        agent = plistlib.loads((output / "launch-agent.plist").read_bytes())
        daemon = plistlib.loads((output / "launch-daemon.plist").read_bytes())
        for path in output.iterdir():
            subprocess.run(["/usr/bin/plutil", "-lint", path], check=True, capture_output=True)
        self.assertEqual(agent["ProgramArguments"], ["/usr/bin/env", "-i", "/usr/bin/perl",
                                                    INSTALL + "/runner-service.pl", "listen"])
        self.assertEqual(daemon.pop("UserName"), "libration-ci")
        self.assertEqual(agent, daemon)
        self.assertNotIn("EnvironmentVariables", agent)
        self.assertNotIn("StandardOutPath", agent)

    def test_unpinned_archive_is_refused_before_any_output(self):
        output = self.folder / "unverified"
        archive = self.write(self.folder / "fictional.tar.gz", b"fictional archive")
        result = subprocess.run([sys.executable, HERE / "prepare.py", "inventory", archive,
                                 digest(self.launcher), digest(self.guard), output], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"official runner archive SHA-256 differs", result.stderr)
        self.assertFalse(output.exists())

    def test_installed_witness_needs_no_registration_files(self):
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "runner-service: fixture layout verified\n")
        self.assertFalse((self.app / ".runner").exists())

    def test_changed_listener_and_replaced_launcher_are_refused(self):
        before = self.listener.read_bytes()
        self.listener.write_bytes(b"fictional drift")
        self.assertIn("installed vendor inventory differs", self.check().stderr)
        self.listener.write_bytes(before)
        self.launcher.write_bytes(b"fictional launcher drift")
        self.assertIn("installed launcher digest differs", self.check().stderr)

    def test_unsafe_ancestor_is_refused(self):
        (self.app / "externals").chmod(0o775)
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unsafe installed directory", result.stderr)

    def test_extra_environment_file_and_writable_manifest_are_refused(self):
        override = self.write(self.app / ".env", b"FIXTURE_ONLY=1\n")
        self.assertIn("installed vendor inventory differs", self.check().stderr)
        override.unlink()
        self.manifest.chmod(0o666)
        self.assertIn("unsafe trusted file", self.check().stderr)

    def test_private_state_paths_cannot_be_links_or_share_the_lock(self):
        (self.app / "_tmp").rmdir()
        (self.app / "_tmp").symlink_to("_work")
        self.assertIn("unsafe writable state", self.check().stderr)
        (self.app / "_tmp").unlink()
        (self.app / "_tmp").mkdir(mode=0o700)
        os.link(self.lock, self.folder / "second-name")
        self.assertIn("unsafe writable state", self.check().stderr)

    def test_extra_acl_is_refused(self):
        subprocess.run(["/bin/chmod", "+a", "everyone allow append", self.javascript], check=True)
        self.assertIn("unexpected installed ACL", self.check().stderr)

    def test_fixture_path_cannot_be_used_for_listen(self):
        result = subprocess.run(
            ["/usr/bin/env", "-i", "/usr/bin/perl", HERE / "runner-service.pl", "listen", self.install],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected a fixed service command", result.stderr)

    def test_inventory_from_synthetic_archive_does_not_extract_files(self):
        files = ["config.sh", "bin/Runner.Listener", "bin/Runner.Worker", "bin/RunnerService.js",
                 "externals/node24/bin/node"]
        data = b"fictional archive content"
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w:gz") as archive:
            for name in files:
                item = tarfile.TarInfo(f"./{name}")
                item.size = len(data)
                archive.addfile(item, io.BytesIO(data))
            link = tarfile.TarInfo("bin/reference")
            link.type = tarfile.SYMTYPE
            link.linkname = "Runner.Listener"
            archive.addfile(link)
        stream.seek(0)
        before = set(self.folder.iterdir())
        inventory = archive_inventory(stream)
        self.assertEqual(inventory["bin/reference"], ["symlink", "Runner.Listener"])
        self.assertEqual(inventory["bin"], ["directory"])
        self.assertEqual(inventory["bin/Runner.Listener"], ["file", hashlib.sha256(data).hexdigest()])
        self.assertEqual(set(self.folder.iterdir()), before)

    def test_symlink_into_writable_private_dir_or_registration_is_refused(self):
        # 1. runner-service.pl refuses symlinks resolving to _work, _work/..., _tmp, _diag, or registration records.
        (self.app / "_work/payload").write_bytes(b"writable payload")
        for target in ("../_work", "../_work/payload", "../_work/future-file",
                       "../_work/../bin/Runner.Listener", "../_tmp", "../_diag",
                       "Runner.Listener/", "Runner.Listener/.", "Runner.Listener/..",
                       "Runner.Listener/./../bin/Runner.Listener"):
            with self.subTest(target=target):
                link = self.app / "bin/relative.link"
                link.unlink()
                link.symlink_to(target)
                manifest = json.loads(self.manifest.read_bytes())
                manifest["app"]["bin/relative.link"] = ["symlink", target]
                self.manifest.write_bytes(json.dumps(manifest).encode())
                result = self.check()
                self.assertEqual(result.returncode, 78, result.stdout)
                self.assertIn("unsafe installed symlink", result.stderr)

        # Chained symlink through writable _work (`bin/link_a -> ../_work`, `bin/relative.link -> link_a/../bin/Runner.Listener`).
        link_a = self.app / "bin/link_a"
        link_a.symlink_to("../_work")
        link = self.app / "bin/relative.link"
        link.unlink()
        link.symlink_to("link_a/../bin/Runner.Listener")
        manifest = json.loads(self.manifest.read_bytes())
        manifest["app"]["bin/link_a"] = ["symlink", "../_work"]
        manifest["app"]["bin/relative.link"] = ["symlink", "link_a/../bin/Runner.Listener"]
        self.manifest.write_bytes(json.dumps(manifest).encode())
        result = self.check()
        self.assertEqual(result.returncode, 78, result.stdout)
        self.assertIn("unsafe installed symlink", result.stderr)
        link_a.unlink()

        # 2. service/prepare.py archive_inventory also refuses archive symlinks into _work or reserved paths,
        # including intermediate traversal (`../_work/../bin/Runner.Listener`) or traversal through a symlink.
        for target in ("../_work", "../_work/payload", "../_work/../bin/Runner.Listener",
                       "../_tmp", "../.runner", "alias/../Runner.Listener"):
            with self.subTest(archive_target=target):
                stream = io.BytesIO()
                with tarfile.open(fileobj=stream, mode="w:gz") as archive:
                    for name in ("config.sh", "bin/Runner.Listener", "bin/Runner.Worker",
                                 "bin/RunnerService.js", "externals/node24/bin/node"):
                        item = tarfile.TarInfo(name)
                        item.size = 1
                        archive.addfile(item, io.BytesIO(b"x"))
                    alias = tarfile.TarInfo("bin/alias")
                    alias.type, alias.linkname = tarfile.SYMTYPE, "."
                    archive.addfile(alias)
                    sym = tarfile.TarInfo("bin/leak")
                    sym.type = tarfile.SYMTYPE
                    sym.linkname = target
                    archive.addfile(sym)
                stream.seek(0)
                with self.assertRaisesRegex(ValueError, "unsafe runner archive symlink"):
                    archive_inventory(stream)

        # Non-ASCII or DEL archive member path is refused.
        for bad_name in ("bin/caf\u00e9", "bin/bad\x7fname"):
            with self.subTest(bad_name=bad_name):
                stream = io.BytesIO()
                with tarfile.open(fileobj=stream, mode="w:gz") as archive:
                    item = tarfile.TarInfo(bad_name)
                    item.size = 1
                    archive.addfile(item, io.BytesIO(b"x"))
                stream.seek(0)
                with self.assertRaisesRegex(ValueError, "unexpected runner archive path"):
                    archive_inventory(stream)

    def test_registered_guard_validates_broker_server_urls(self):
        # Valid serverUrlV2 alongside serverUrl is accepted.
        valid_v2 = {**self.upstream_settings(), "serverUrlV2": "https://broker.actions.githubusercontent.com/"}
        result = self.check_registered(json.dumps(valid_v2).encode())
        self.assertEqual(result.returncode, 0, result.stderr)

        bad_urls = (
            "https://fictional.example.edu/",
            "http://pipelines.actions.githubusercontent.com/fictional-slot/",
            "https://pipelines.actions.githubusercontent.com.example.edu/",
            "https://user" + "@" + "pipelines.actions.githubusercontent.com/",
            "https://pipelines.actions.githubusercontent.com:8443/",
            "https://pipelines.actions.githubusercontent.com/?x=1",
            "https://pipelines.actions.githubu\u017fercontent.com/fictional-slot/",
            "https://\u212a.actions.githubusercontent.com/fictional-slot/",
            "",
            None,
        )
        for field in ("serverUrl", "serverUrlV2"):
            for url in bad_urls:
                with self.subTest(field=field, url=url):
                    settings = {**self.upstream_settings(), field: url}
                    result = self.check_registered(json.dumps(settings).encode())
                    self.assertEqual(result.returncode, 78, result.stdout)
                    self.assertIn("registered settings differ from the approved slot", result.stderr)

        # Missing both serverUrl and serverUrlV2 must be refused.
        missing = {k: v for k, v in self.upstream_settings().items() if k != "serverUrl"}
        result = self.check_registered(json.dumps(missing).encode())
        self.assertEqual(result.returncode, 78, result.stdout)
        self.assertIn("registered settings differ from the approved slot", result.stderr)

    def test_archive_inventory_rejects_pax_global_and_malformed_extended_headers(self):
        import gzip

        def pax_record(headers):
            out = b""
            for k, v in headers.items():
                body = f"{k}={v}\n".encode("utf-8")
                n = len(body) + 2
                while len(f"{n} ".encode("ascii") + body) != n:
                    n = len(f"{n} ".encode("ascii") + body)
                out += f"{n} ".encode("ascii") + body
            return out

        def pad(data):
            rem = len(data) % tarfile.BLOCKSIZE
            return data + (b"\0" * (tarfile.BLOCKSIZE - rem) if rem else b"")

        for label, htype, headers, raw_name in (
            ("global_path", tarfile.XGLTYPE, {"path": "config.sh"}, ".runner"),
            ("global_empty", tarfile.XGLTYPE, {}, "config.sh"),
            ("solaris_x", tarfile.SOLARIS_XHDTYPE, {"path": "config.sh"}, ".runner"),
            ("empty_x_path", tarfile.XHDTYPE, {"path": ""}, "config.sh"),
        ):
            with self.subTest(case=label):
                buf = io.BytesIO()
                pb = pax_record(headers)
                hdr = tarfile.TarInfo("pax_header")
                hdr.type = htype
                hdr.size = len(pb)
                buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
                if pb:
                    buf.write(pad(pb))
                m = tarfile.TarInfo(raw_name)
                m.size = 1
                buf.write(m.tobuf(tarfile.USTAR_FORMAT))
                buf.write(pad(b"x"))
                buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
                stream = io.BytesIO(gzip.compress(buf.getvalue()))
                with self.assertRaises(ValueError):
                    archive_inventory(stream)

        # [P0-A] PAX directory with trailing slash in PAX path= passes cleanly (plus live bsdtar when present).
        long_dir_rel = ("segment_" + "a" * 55) + "/" + ("segment_" + "b" * 55)
        buf = io.BytesIO()
        for rel in ("config.sh", "bin/Runner.Listener", "bin/Runner.Worker",
                    "bin/RunnerService.js", "externals/node24/bin/node"):
            item = tarfile.TarInfo(rel)
            item.size = 1
            buf.write(item.tobuf(tarfile.USTAR_FORMAT))
            buf.write(pad(b"x"))
        pb_dir = pax_record({"path": long_dir_rel + "/"})
        dh = tarfile.TarInfo("pax_dir")
        dh.type = tarfile.XHDTYPE
        dh.size = len(pb_dir)
        buf.write(dh.tobuf(tarfile.USTAR_FORMAT))
        buf.write(pad(pb_dir))
        dm = tarfile.TarInfo("truncated_dir")
        dm.type = tarfile.DIRTYPE
        buf.write(dm.tobuf(tarfile.USTAR_FORMAT))
        buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
        inv = archive_inventory(io.BytesIO(gzip.compress(buf.getvalue())))
        self.assertEqual(inv[long_dir_rel], ["directory"])

        if Path("/usr/bin/bsdtar").is_file():
            src = self.folder / "pax-runner-src"
            for rel in ("config.sh", "bin/Runner.Listener", "bin/Runner.Worker",
                        "bin/RunnerService.js", "externals/node24/bin/node"):
                p = src / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b"ok\n")
            long_dir = src / ("segment_" + "a" * 55) / ("segment_" + "b" * 55)
            long_dir.mkdir(parents=True)
            (long_dir / "data.txt").write_bytes(b"ok\n")
            pax_gz = self.folder / "runner-pax-long.tar.gz"
            subprocess.run(
                ["/usr/bin/bsdtar", "-czf", str(pax_gz), "--format", "pax", "--no-mac-metadata", "--no-xattrs",
                 "-C", str(src), "."],
                env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
                check=True,
            )
            with pax_gz.open("rb") as fh:
                inv = archive_inventory(fh)
            self.assertIn(long_dir_rel + "/data.txt", inv)

        # [P0-B] PAX x padding overread and duplicate key are refused.
        rec = pax_record({"path": "config.sh"})
        for label, payload, pad_byte in (
            ("pax_nonzero_pad", rec, b"X"),
            ("pax_dup_key", rec + rec, b"\0"),
        ):
            with self.subTest(case=label):
                buf = io.BytesIO()
                hdr = tarfile.TarInfo("pax_x")
                hdr.type = tarfile.XHDTYPE
                hdr.size = len(payload)
                buf.write(hdr.tobuf(tarfile.USTAR_FORMAT))
                block_len = ((hdr.size + tarfile.BLOCKSIZE - 1) // tarfile.BLOCKSIZE) * tarfile.BLOCKSIZE
                buf.write((payload + pad_byte * (block_len - len(payload)))[:block_len])
                m = tarfile.TarInfo("config.sh")
                m.size = 0
                buf.write(m.tobuf(tarfile.USTAR_FORMAT))
                buf.write(b"\0" * (2 * tarfile.BLOCKSIZE))
                with self.assertRaises(ValueError):
                    archive_inventory(io.BytesIO(gzip.compress(buf.getvalue())))

        # [P0-C] GNU L non-zero padding and embedded NUL are refused.
        for label, payload, size_override, pad_tail in (
            ("gnu_nonzero_pad", b"bin/tool", 8, b"/../../evil\x00"),
            ("gnu_embedded_nul", b"bin/tool\x00evil\x00", 14, b""),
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
                with self.assertRaises(ValueError):
                    archive_inventory(io.BytesIO(gzip.compress(buf.getvalue())))

        # Positive tar typeflag allowlist rejects GNUTYPE_VOLHDR ('V') and GNUTYPE_DUMPDIR ('D').
        for label, bad_type in (("volhdr", b"V"), ("dumpdir", b"D")):
            with self.subTest(disallowed_type=label):
                payload = tarfile.TarInfo(".runner").tobuf(tarfile.USTAR_FORMAT)
                vol = tarfile.TarInfo("vol-header")
                vol.type = bad_type
                vol.size = len(payload)
                raw_tar = vol.tobuf(tarfile.GNU_FORMAT) + payload + b"\0" * (2 * tarfile.BLOCKSIZE)
                with self.assertRaises(ValueError):
                    archive_inventory(io.BytesIO(gzip.compress(raw_tar)))

        # Strict ASCII-octal numeric header fields, unsigned checksum, and PAX size/uid/gid grammar.
        smug_runner = tarfile.TarInfo(".runner")
        smug_runner.size = 2
        smug_blob = smug_runner.tobuf(tarfile.USTAR_FORMAT) + pad(b"{}")
        for label, sf, signed_ck in (
            ("underscore", b"0_000002000\0", False),
            ("plus", b"+" + b"0000002000\0", False),
            ("octal_prefix", b"0o2000\0", False),
            ("leading_lf", b"\n0000002000\0", False),
            ("base256", b"\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x04\x00", False),
            ("signed_checksum", None, True),
        ):
            with self.subTest(numeric_case=label):
                decoy = tarfile.TarInfo("bin/decoy")
                decoy.size = len(smug_blob)
                hdr = bytearray(decoy.tobuf(tarfile.USTAR_FORMAT))
                if sf is not None:
                    hdr[124:136] = sf.ljust(12, b"\0")[:12]
                if signed_ck:
                    hdr[297:301] = b"\x80\x80\x80\x80"
                    hdr[148:156] = b"        "
                    ck = sum(b - 256 if b >= 128 else b for b in hdr)
                    hdr[148:156] = f"{ck:06o}\0 ".encode("ascii")
                else:
                    hdr[148:156] = b"        "
                    hdr[148:156] = f"{sum(hdr):06o}\0 ".encode("ascii")
                raw = bytes(hdr) + smug_blob + b"\0" * (2 * tarfile.BLOCKSIZE)
                with self.assertRaises(ValueError):
                    archive_inventory(io.BytesIO(gzip.compress(raw)))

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
                pb = pax_record({pax_key: pax_val})
                xh = tarfile.TarInfo("pax_x")
                xh.type, xh.size = tarfile.XHDTYPE, len(pb)
                m = tarfile.TarInfo("config.sh")
                m.size = 1
                raw = xh.tobuf(tarfile.USTAR_FORMAT) + pad(pb) + m.tobuf(tarfile.USTAR_FORMAT) + pad(b"x") + b"\0" * (2 * tarfile.BLOCKSIZE)
                with self.assertRaises(ValueError):
                    archive_inventory(io.BytesIO(gzip.compress(raw)))

        # [P0] GNU.sparse.size=0 + GNU.sparse.offset=abc after valid members (offset > 0) must not be swallowed as EOF.
        sparse_pb = pax_record({"GNU.sparse.size": "0", "GNU.sparse.offset": "abc"})
        xh = tarfile.TarInfo("pax_sparse")
        xh.type, xh.size = tarfile.XHDTYPE, len(sparse_pb)
        base_members = b""
        for rel in ("config.sh", "bin/Runner.Listener", "bin/Runner.Worker",
                    "bin/RunnerService.js", "externals/node24/bin/node"):
            it = tarfile.TarInfo(rel)
            it.size = 1
            base_members += it.tobuf(tarfile.USTAR_FORMAT) + pad(b"x")
        smug = tarfile.TarInfo(".runner")
        smug.size = 2
        sparse_raw = (
            base_members
            + xh.tobuf(tarfile.USTAR_FORMAT) + pad(sparse_pb)
            + smug.tobuf(tarfile.USTAR_FORMAT) + pad(b"{}")
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        )
        with self.assertRaises(ValueError):
            archive_inventory(io.BytesIO(gzip.compress(sparse_raw)))


if __name__ == "__main__":
    unittest.main()
