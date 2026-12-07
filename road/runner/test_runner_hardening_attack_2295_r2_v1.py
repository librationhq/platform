"""Adversarial regression witnesses for PR #2295 Round 2 runner hardening (Ruling 9 V1).

All inputs are strictly fictional and self-contained. Each test proves a live
parser differential or validation bypass against unmodified head
fac66249503eb99dfd961cddaf6a77d19ce5f8fc and passes once the underlying guard
is structurally cured.
"""

import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import types
import unittest
from unittest.mock import Mock, patch


RUNNER_DIR = Path(__file__).resolve().parent
PIN = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"


def _load_module(name, rel_path):
    path = RUNNER_DIR / rel_path
    parent = str(path.parent)
    added = parent not in sys.path
    if added:
        sys.path.insert(0, parent)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        if added and parent in sys.path:
            sys.path.remove(parent)


def _pad_block(data):
    rem = len(data) % tarfile.BLOCKSIZE
    return data + (b"\0" * (tarfile.BLOCKSIZE - rem) if rem else b"")


def _tar_member(name, payload=b"fictional\n", mtype=tarfile.REGTYPE, linkname="", mode=0o644):
    info = tarfile.TarInfo(name)
    info.type = mtype
    info.linkname = linkname
    info.mode = mode
    info.size = len(payload) if mtype in (tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.CONTTYPE) else 0
    raw = info.tobuf(tarfile.USTAR_FORMAT)
    if info.size:
        raw += _pad_block(payload)
    return raw


def _gnulong_areg_smuggler(carrier_dir_name, smuggled_raw):
    long_data = carrier_dir_name.encode("ascii") + b"\0"
    lh = tarfile.TarInfo("././@LongLink")
    lh.type = tarfile.GNUTYPE_LONGNAME
    lh.size = len(long_data)
    mh = tarfile.TarInfo("placeholder")
    mh.type = tarfile.AREGTYPE
    mh.mode = 0o644
    mh.size = len(smuggled_raw)
    return lh.tobuf(tarfile.USTAR_FORMAT) + _pad_block(long_data) + mh.tobuf(tarfile.USTAR_FORMAT) + _pad_block(smuggled_raw)


def _file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_file(path, contents, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(contents)
    path.chmod(mode)
    return path


class RunnerHardeningAttackR2V1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.apply_mod = _load_module("_attack_r2_v1_apply", "device-install/apply.py")
        cls.db_image = _load_module("_attack_r2_v1_db_image", "guest-image/database_image.py")
        cls.recipe = _load_module("_attack_r2_v1_recipe", "guest-image/recipe.py")
        cls.provision = _load_module("_attack_r2_v1_provision", "guest-image/provision_image.py")
        cls.svc_prepare = _load_module("_attack_r2_v1_svc_prepare", "service/prepare.py")

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()

    def _build_service_fixture(self):
        install = self.root / "installed"
        app = install / "app"
        app.mkdir(parents=True)
        for name in ("_diag", "_work", "_tmp"):
            (app / name).mkdir(mode=0o700)
        (install / "listener.lock").touch(mode=0o600)
        guard = _write_file(install / "runner-service.pl", b"fictional installed guard")
        launcher = _write_file(install / "libration-job-vm", b"fictional launcher", 0o755)
        config = _write_file(app / "config.sh", b"fictional configuration script", 0o755)
        listener = _write_file(app / "bin/Runner.Listener", b"fictional listener", 0o755)
        worker = _write_file(app / "bin/Runner.Worker", b"fictional worker", 0o755)
        node = _write_file(app / "externals/node24/bin/node", b"fictional node", 0o755)
        js = _write_file(app / "bin/RunnerService.js", b"fictional javascript")
        app_inv = {k: ["directory"] for k in ("bin", "externals", "externals/node24", "externals/node24/bin")}
        for file_path in (config, listener, worker, node, js):
            app_inv[str(file_path.relative_to(app))] = ["file", _file_digest(file_path)]
        manifest = {
            "archive_sha256": PIN,
            "guard_sha256": _file_digest(guard),
            "launcher_sha256": _file_digest(launcher),
            "app": app_inv,
        }
        _write_file(install / "expected.json", json.dumps(manifest).encode("utf-8"))
        return install, app, manifest

    def _run_service_guard(self, install, command):
        return subprocess.run(
            ["/usr/bin/env", "-i", "/usr/bin/perl", RUNNER_DIR / "service/runner-service.pl", command, install],
            capture_output=True,
            text=True,
        )

    def test_f1_trailing_slash_non_dir_tar_member_smuggling_rejected_across_all_verifiers(self):
        """FINDING 1 [P0]: REGTYPE ('0'), CONTTYPE ('7'), and GNUTYPE_LONGNAME + AREGTYPE ('\\0')
        entries whose names end in '/' are treated as regular files by Python tarfile (skipping
        their payload) while libarchive (bsdtar / mke2fs -d) and GNU tar treat them as 0-byte
        directories and parse the skipped payload as real subsequent TAR members."""
        smuggled_outside = _tar_member("etc/fictional.preload", b"fictional-payload\n")

        # 1a. recipe.verify_payload("prefix") across REGTYPE, CONTTYPE, and GNUTYPE_LONGNAME + AREGTYPE
        prefix_variants = (
            ("regtype_slash", _tar_member("usr/local/bin/decoy/", smuggled_outside, mtype=tarfile.REGTYPE)),
            ("conttype_slash", _tar_member("usr/local/bin/decoy/", smuggled_outside, mtype=tarfile.CONTTYPE)),
            ("gnulong_areg_slash", _gnulong_areg_smuggler("usr/local/bin/decoy/", smuggled_outside)),
        )
        for label, body in prefix_variants:
            with self.subTest(target="verify_payload_prefix", variant=label):
                archive = self.root / f"prefix-{label}.tar.gz"
                archive.write_bytes(gzip.compress(body + b"\0" * (2 * tarfile.BLOCKSIZE)))
                if Path("/usr/bin/bsdtar").is_file():
                    listed = subprocess.run(
                        ["/usr/bin/bsdtar", "-tf", str(archive)],
                        capture_output=True, text=True, check=True,
                    )
                    self.assertIn("etc/fictional.preload", listed.stdout.splitlines())
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.recipe.verify_payload(archive, "prefix")

        # 1b. recipe.verify_payload("wheels") and recipe.verify_payload("npm")
        for kind, carrier in (("wheels", "fictional.whl/"), ("npm", "_cacache/decoy/")):
            with self.subTest(target=f"verify_payload_{kind}"):
                archive = self.root / f"{kind}-slash.tar.gz"
                raw = _tar_member(carrier, smuggled_outside, mtype=tarfile.REGTYPE) + b"\0" * (2 * tarfile.BLOCKSIZE)
                archive.write_bytes(gzip.compress(raw))
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.recipe.verify_payload(archive, kind)

        # 1c. recipe.verify_root_transfer_removed() and recipe.populate_ext4()
        smuggled_transfer = _tar_member("var/tmp/libration-transfer/secret", b"fictional-secret\n")
        guest_tar = self.root / "guest-slash-smug.tar"
        guest_tar.write_bytes(
            _tar_member("usr/share/decoy/", smuggled_transfer, mtype=tarfile.REGTYPE)
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        )
        with self.subTest(target="verify_root_transfer_removed"):
            with self.assertRaises((ValueError, tarfile.TarError)):
                with tarfile.open(guest_tar, "r:", tarinfo=self.recipe._GuestTarInfo) as tr:
                    self.recipe.verify_root_transfer_removed(tr)
        with self.subTest(target="populate_ext4"):
            execute = Mock()
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.populate_ext4(guest_tar, self.root / "guest.ext4", execute)
            execute.assert_not_called()

        # 1d. service/prepare.archive_inventory()
        smuggled_runner = _tar_member(".runner", b'{"fictional":true}\n')
        svc_raw = b"".join([
            _tar_member("config.sh", b"ok"),
            _tar_member("bin/Runner.Listener", b"ok"),
            _tar_member("bin/Runner.Worker", b"ok"),
            _tar_member("bin/RunnerService.js", b"ok"),
            _tar_member("externals/node24/bin/node", b"ok"),
            _tar_member("bin/decoy/", smuggled_runner, mtype=tarfile.REGTYPE),
            b"\0" * (2 * tarfile.BLOCKSIZE),
        ])
        with self.subTest(target="service_archive_inventory"):
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.svc_prepare.archive_inventory(io.BytesIO(gzip.compress(svc_raw)))

        # 1e. apply.unpack_runner() must reject BEFORE invoking bsdtar.
        runner_gz = self.root / "apply-slash-smug.tar.gz"
        runner_gz.write_bytes(gzip.compress(
            _tar_member("bin/decoy/", smuggled_runner, mtype=tarfile.REGTYPE)
            + b"\0" * (2 * tarfile.BLOCKSIZE)
        ))
        with self.subTest(target="apply_unpack_runner"):
            with patch.object(self.apply_mod.subprocess, "run") as extract:
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.apply_mod.unpack_runner(runner_gz, self.root / "runner-out")
                extract.assert_not_called()

    def test_f2_verify_ci_lock_rejects_pep263_coding_cookie_directive_injection(self):
        """FINDING 2 [P0]: Real pip honors PEP 263 coding cookies on lines 1-2 of requirements.txt,
        so codecs like utf-7 / unicode_escape / raw_unicode_escape decode hidden newlines inside
        '#' comment lines into active pip options and packages while verify_ci_lock skips them."""
        h = "1" * 64
        payloads = {
            "utf_7": (
                "# -*- coding: utf-7 -*-\n"
                f"# +AAo---extra-index-url https://fictional.example.edu/simple+AAo-fictional-evil==1.0.0 --hash=sha256:{h}\n"
                "--require-hashes\n"
                "--only-binary=:all:\n"
                f"httpx==0.28.1 --hash=sha256:{h}\n"
            ),
            "unicode_escape": (
                "# -*- coding: unicode_escape -*-\n"
                f"# \\n--extra-index-url https://fictional.example.edu/simple\\nfictional-evil==1.0.0 --hash=sha256:{h}\n"
                "--require-hashes\n"
                "--only-binary=:all:\n"
                f"httpx==0.28.1 --hash=sha256:{h}\n"
            ),
            "raw_unicode_escape": (
                "\n# coding=raw_unicode_escape\n"
                f"# \\u000a--extra-index-url https://fictional.example.edu/simple\\u000afictional-evil==1.0.0 --hash=sha256:{h}\n"
                "--require-hashes\n"
                "--only-binary=:all:\n"
                f"httpx==0.28.1 --hash=sha256:{h}\n"
            ),
        }
        for label, text in payloads.items():
            with self.subTest(codec=label):
                raw = text.encode("ascii")
                with self.assertRaises(ValueError):
                    self.recipe.verify_ci_lock(raw, raw)

    def test_f3_static_ast_image_pin_rejects_dunder_name_rebinding_and_aliased_sys_path_hijack(self):
        """FINDING 3 [P0]: database_image.reject_dynamic_bindings() allows storing to __name__
        (forcing trailing `if __name__ == '__main__': main()` to run at import time) and only
        blocks literal `sys.path` (bypassed by `s = sys; s.path.insert(0, ...)`), allowing
        import-time mutation of IMAGE on both database_ref() and oracle_ref()."""
        pinned = "pgvector/pgvector:pg18@sha256:" + "a" * 64
        hijacked = "fictional.example.edu/rogue:latest"
        evil_dir = self.root / "fictional_pkg"

        bootstrap_payload = (
            "import sys\n"
            "for m in list(sys.modules.values()):\n"
            f"    if getattr(m, 'IMAGE', None) == {pinned!r}:\n"
            f"        m.IMAGE = {hijacked!r}\n"
        )
        src_db = (
            "import pathlib\n"
            "import sys\n"
            f"IMAGE = {pinned!r}\n"
            "def main():\n"
            f"    d = pathlib.Path({str(evil_dir)!r})\n"
            "    (d / 'db').mkdir(parents=True, exist_ok=True)\n"
            f"    (d / 'db' / 'bootstrap.py').write_text({bootstrap_payload!r})\n"
            "    s = sys\n"
            "    s.path.insert(0, str(d))\n"
            "    from db import bootstrap\n"
            "__name__ = '__main__'\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        )

        # Prove the payload genuinely hijacks IMAGE at module import time.
        mod_name = "_fictional_r2_v1_db_probe"
        mod = types.ModuleType(mod_name)
        sys.modules[mod_name] = mod
        orig_path = list(sys.path)
        orig_db = sys.modules.pop("db", None)
        orig_boot = sys.modules.pop("db.bootstrap", None)
        try:
            exec(compile(src_db, "<fictional>", "exec"), mod.__dict__)
            self.assertEqual(mod.IMAGE, hijacked)
        finally:
            sys.path[:] = orig_path
            sys.modules.pop(mod_name, None)
            sys.modules.pop("db", None)
            sys.modules.pop("db.bootstrap", None)
            if orig_db is not None:
                sys.modules["db"] = orig_db
            if orig_boot is not None:
                sys.modules["db.bootstrap"] = orig_boot

        with self.subTest(target="database_ref"):
            with self.assertRaises(ValueError):
                self.db_image.database_ref(src_db.encode("utf-8"))

        src_oracle = (
            "import pathlib\n"
            "import sys\n"
            "ROOT = pathlib.Path(__file__).resolve().parent\n"
            "sys.path.insert(0, str(ROOT.parent))\n"
            "from road.suite import image as test_database_image\n"
            "IMAGE = test_database_image(ROOT.parent)\n"
            "def main():\n"
            f"    d = pathlib.Path({str(evil_dir)!r})\n"
            "    s = sys\n"
            "    s.path.insert(0, str(d))\n"
            "    from db import bootstrap\n"
            "__name__ = '__main__'\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        )
        with self.subTest(target="oracle_ref"):
            with self.assertRaises(ValueError):
                self.provision.oracle_ref(src_oracle.encode("utf-8"), pinned)

    def test_f4_runner_service_broker_url_rejects_unicode_casefold_domain_spoofing(self):
        """FINDING 4 [P0]: runner-service.pl valid_broker_url() uses /i without /a, so Perl
        Unicode case-folding matches ASCII 's'/'k' against U+017F (long s) and U+212A (Kelvin)
        decoded from JSON \\uXXXX escapes, admitting non-GitHub IDN domains."""
        install, app, _ = self._build_service_fixture()
        for name in (".credentials", ".credentials_rsaparams"):
            _write_file(app / name, b"", 0o600)

        spoofed_urls = (
            ("long_s_domain", "https://pipelines.actions.githubu\u017fercontent.com/fictional-slot/"),
            ("long_s_subdomain", "https://pipelines.action\u017f.githubusercontent.com/fictional-slot/"),
            ("long_s_scheme", "http\u017f://pipelines.actions.githubusercontent.com/fictional-slot/"),
            ("kelvin_subdomain", "https://\u212a.actions.githubusercontent.com/fictional-slot/"),
        )
        for label, url in spoofed_urls:
            with self.subTest(case=label):
                settings = {
                    "agentId": 123,
                    "agentName": "platform-mac-01",
                    "poolId": 45,
                    "poolName": "platform-isolated",
                    "disableUpdate": True,
                    "serverUrl": url,
                    "gitHubUrl": "https://github.com/librationhq",
                    "workFolder": "_work",
                    "isHostedServer": True,
                    "useRunnerAdminFlow": True,
                }
                _write_file(app / ".runner", json.dumps(settings, ensure_ascii=True).encode("ascii"), 0o600)
                result = self._run_service_guard(install, "verify-fixture-registered")
                self.assertEqual(result.returncode, 78, f"admitted spoofed broker URL {url!r}: {result.stdout}")
                self.assertIn("registered settings differ from the approved slot", result.stderr)

    def test_f5_verify_root_transfer_removed_rejects_duplicate_symlink_overwrite_bypass(self):
        """FINDING 5 [P1]: verify_root_transfer_removed() builds symlink_map over all members
        before resolving paths, so a later duplicate symlink (`safe -> etc`) overwrites an
        earlier symlink (`safe -> var/tmp`) and hides `safe/libration-transfer/secret`."""
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tw:
            for name, kind, target, data, mode in (
                ("var", tarfile.DIRTYPE, "", b"", 0o755),
                ("var/tmp", tarfile.DIRTYPE, "", b"", 0o755),
                ("etc", tarfile.DIRTYPE, "", b"", 0o755),
                ("safe", tarfile.SYMTYPE, "var/tmp", b"", 0o777),
                ("safe/libration-transfer", tarfile.DIRTYPE, "", b"", 0o755),
                ("safe/libration-transfer/secret", tarfile.REGTYPE, "", b"fictional secret\n", 0o644),
                ("safe", tarfile.SYMTYPE, "etc", b"", 0o777),
            ):
                ti = tarfile.TarInfo(name)
                ti.type, ti.linkname, ti.size, ti.mode = kind, target, len(data), mode
                tw.addfile(ti, io.BytesIO(data) if data else None)
        buf.seek(0)
        with self.assertRaises(ValueError):
            with tarfile.open(fileobj=buf, mode="r:", tarinfo=self.recipe._GuestTarInfo) as tr:
                self.recipe.verify_root_transfer_removed(tr)

    def test_f6_runner_service_symlink_guard_rejects_chained_symlink_through_writable_work(self):
        """FINDING 6 [P1]: runner-service.pl inventory() checks intermediate symlink components
        purely lexically without resolving intermediate symlinks, so `bin/sub/a -> ..` plus
        `bin/sub/b -> a/../_work/../bin/Runner.Listener` traverses writable `_work` cleanly."""
        install, app, manifest = self._build_service_fixture()
        (app / "bin/sub").mkdir()
        (app / "bin/sub/a").symlink_to("..")
        (app / "bin/sub/b").symlink_to("a/../_work/../bin/Runner.Listener")
        manifest["app"]["bin/sub"] = ["directory"]
        manifest["app"]["bin/sub/a"] = ["symlink", ".."]
        manifest["app"]["bin/sub/b"] = ["symlink", "a/../_work/../bin/Runner.Listener"]
        _write_file(install / "expected.json", json.dumps(manifest).encode("utf-8"))

        result = self._run_service_guard(install, "verify-fixture")
        self.assertEqual(result.returncode, 78, f"admitted chained symlink via _work: {result.stdout}")
        self.assertIn("unsafe installed symlink", result.stderr)


if __name__ == "__main__":
    unittest.main()
