"""Adversarial regression witnesses for PR #2295 runner security hardening (Ruling 9 V1).

All inputs are strictly fictional and self-contained. Each test proves a live
parser differential or validation bypass against unmodified head b6ccd618128d8e71943c1137ffa3717c846e207e
and passes once the underlying guard is structurally cured.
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
REPO_ROOT = RUNNER_DIR.parents[1]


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
    info.size = len(payload) if mtype == tarfile.REGTYPE else 0
    raw = info.tobuf(tarfile.USTAR_FORMAT)
    if info.size:
        raw += _pad_block(payload)
    return raw


def _gnu_or_v7_prefix_member(prefix, name, payload=b"fictional\n", magic=b"ustar  \0"):
    info = tarfile.TarInfo(name)
    info.type = tarfile.REGTYPE
    info.mode = 0o644
    info.size = len(payload)
    hdr = bytearray(info.tobuf(tarfile.USTAR_FORMAT))
    prefix_bytes = prefix.encode("ascii")
    hdr[345:345 + len(prefix_bytes)] = prefix_bytes
    hdr[257:265] = magic
    hdr[148:156] = b"        "
    chksum = sum(hdr)
    hdr[148:156] = f"{chksum:06o}\0 ".encode("ascii")
    return bytes(hdr) + _pad_block(payload)


def _json_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _sha256_digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class RunnerHardeningAttackV1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.apply_mod = _load_module("_attack_v1_apply", "device-install/apply.py")
        cls.db_image = _load_module("_attack_v1_db_image", "guest-image/database_image.py")
        cls.recipe = _load_module("_attack_v1_recipe", "guest-image/recipe.py")
        cls.provision = _load_module("_attack_v1_provision", "guest-image/provision_image.py")
        cls.svc_prepare = _load_module("_attack_v1_svc_prepare", "service/prepare.py")

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def _build_seed_fixture(self):
        cfg = _json_bytes({"os": "linux", "architecture": "arm64"})
        layer = b"fictional valid layer bytes\n"
        child = _json_bytes({
            "schemaVersion": 2,
            "config": {
                "digest": _sha256_digest(cfg),
                "size": len(cfg),
                "mediaType": "application/vnd.oci.image.config.v1+json",
            },
            "layers": [{
                "digest": _sha256_digest(layer),
                "size": len(layer),
                "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip",
            }],
        })
        index = _json_bytes({
            "schemaVersion": 2,
            "mediaType": "application/vnd.oci.image.index.v1+json",
            "manifests": [{
                "digest": _sha256_digest(child),
                "size": len(child),
                "platform": {"os": "linux", "architecture": "arm64"},
            }],
        })
        pins = {
            "index": _sha256_digest(index),
            "arm64": _sha256_digest(child),
            "id": _sha256_digest(cfg),
        }
        tag = "docker.io/" + self.recipe.DATABASE
        oci_layout = _json_bytes({"imageLayoutVersion": "1.0.0"})
        outer = _json_bytes({
            "schemaVersion": 2,
            "manifests": [{
                "digest": pins["index"],
                "size": len(index),
                "mediaType": "application/vnd.oci.image.index.v1+json",
                "annotations": {
                    "org.opencontainers.image.ref.name": tag,
                    "io.containerd.image.name": tag,
                },
            }],
        })
        return cfg, layer, child, index, pins, oci_layout, outer

    def test_f1_gnu_and_v7_magic_with_ustar_prefix_differential_rejected_across_tar_verifiers(self):
        """FINDING 1 [P0]: GNU/V7 magic + USTAR prefix makes Python tarfile see prefix/name
        while GNU tar and bsdtar/libarchive ignore prefix and extract name directly."""
        # 1a. recipe.verify_payload("prefix") must reject GNU/V7 magic + prefix smuggling outside usr/local.
        for label, magic in (("gnu_magic", b"ustar  \0"), ("v7_magic", b"\0" * 8)):
            with self.subTest(target="verify_payload_prefix", magic=label):
                archive = self.root / f"prefix-{label}.tar.gz"
                raw = _gnu_or_v7_prefix_member("usr/local", "etc/fictional.preload", b"fictional\n", magic=magic)
                archive.write_bytes(gzip.compress(raw + b"\0" * (2 * tarfile.BLOCKSIZE)))
                if Path("/usr/bin/bsdtar").is_file():
                    listed = subprocess.run(
                        ["/usr/bin/bsdtar", "-tf", str(archive)],
                        capture_output=True, text=True, check=True,
                    )
                    self.assertEqual(listed.stdout.splitlines(), ["etc/fictional.preload"])
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.recipe.verify_payload(archive, "prefix")

        # 1b. recipe.verify_root_transfer_removed() & populate_ext4() must reject GNU magic + prefix
        # hiding var/tmp/libration-transfer/secret under a fake "safe/" prefix.
        guest_tar = self.root / "guest-gnuprefix.tar"
        guest_raw = _gnu_or_v7_prefix_member("safe", "var/tmp/libration-transfer/secret", b"fictional\n")
        guest_tar.write_bytes(guest_raw + b"\0" * (2 * tarfile.BLOCKSIZE))
        with self.subTest(target="verify_root_transfer_removed"):
            with self.assertRaises((ValueError, tarfile.TarError)):
                with tarfile.open(guest_tar, "r:", tarinfo=self.recipe._GuestTarInfo) as tr:
                    self.recipe.verify_root_transfer_removed(tr)
        with self.subTest(target="populate_ext4"):
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.populate_ext4(guest_tar, self.root / "guest.ext4", Mock())

        # 1c. service/prepare.archive_inventory() must reject GNU magic + prefix hiding .runner.
        svc_raw = b"".join([
            _tar_member("config.sh", b"ok"),
            _tar_member("bin/Runner.Listener", b"ok"),
            _tar_member("bin/Runner.Worker", b"ok"),
            _tar_member("bin/RunnerService.js", b"ok"),
            _tar_member("externals/node24/bin/node", b"ok"),
            _gnu_or_v7_prefix_member("bin", ".runner", b'{"fictional":true}'),
            b"\0" * (2 * tarfile.BLOCKSIZE),
        ])
        with self.subTest(target="service_archive_inventory"):
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.svc_prepare.archive_inventory(io.BytesIO(gzip.compress(svc_raw)))

        # 1d. apply.unpack_runner() must reject GNU magic + prefix BEFORE invoking bsdtar.
        runner_gz = self.root / "runner-gnuprefix.tar.gz"
        runner_gz.write_bytes(gzip.compress(
            _gnu_or_v7_prefix_member("safe", ".runner", b'{"fictional":true}') + b"\0" * (2 * tarfile.BLOCKSIZE)
        ))
        with self.subTest(target="apply_unpack_runner"):
            with patch.object(self.apply_mod.subprocess, "run") as extract:
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.apply_mod.unpack_runner(runner_gz, self.root / "runner-out")
                extract.assert_not_called()

    def test_f2_garbage_block_silent_stop_smuggling_rejected_across_tar_verifiers(self):
        """FINDING 2 [P0]: Python TarFile.next() silently stops on InvalidHeaderError after
        offset > 0, while bsdtar/libarchive retries past the bad block and extracts smuggled
        members with exit code 0."""
        garbage = b"X" * tarfile.BLOCKSIZE

        # 2a. recipe.verify_payload("prefix")
        with self.subTest(target="verify_payload_prefix"):
            pref_tar = (
                _tar_member("usr/local/bin/tool", b"ok\n")
                + garbage
                + _tar_member("etc/fictional-smuggled", b"smuggled\n")
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            )
            pref_gz = self.root / "pref-smug.tar.gz"
            pref_gz.write_bytes(gzip.compress(pref_tar))
            if Path("/usr/bin/bsdtar").is_file():
                listed = subprocess.run(
                    ["/usr/bin/bsdtar", "-tf", str(pref_gz)],
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("etc/fictional-smuggled", listed.stdout.splitlines())
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.verify_payload(pref_gz, "prefix")

        # 2b. recipe.verify_database_seed()
        with self.subTest(target="verify_database_seed"):
            cfg, layer, child, index, pins, oci_layout, outer = self._build_seed_fixture()
            layer_path = "blobs/sha256/" + _sha256_digest(layer)[7:]
            seed_raw = b"".join([
                _tar_member("blobs", mtype=tarfile.DIRTYPE),
                _tar_member("blobs/sha256", mtype=tarfile.DIRTYPE),
                _tar_member("oci-layout", oci_layout),
                _tar_member("index.json", outer),
                _tar_member("blobs/sha256/" + pins["index"][7:], index),
                _tar_member("blobs/sha256/" + pins["arm64"][7:], child),
                _tar_member("blobs/sha256/" + pins["id"][7:], cfg),
                _tar_member(layer_path, layer),
                garbage,
                _tar_member(layer_path, b"fictional smuggled layer overwrite\n"),
                b"\0" * (2 * tarfile.BLOCKSIZE),
            ])
            seed_path = self.root / "seed-smug.tar"
            seed_path.write_bytes(seed_raw)
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.verify_database_seed(seed_path, index, child, pins)

        # 2c. recipe.verify_apt_debs()
        with self.subTest(target="verify_apt_debs"):
            deb_dir = self.root / "apt-debs"
            deb_dir.mkdir()
            deb_bytes = b"fictional signed deb bytes"
            self.recipe.write_json(deb_dir / "apt-packages.json", {
                "fictional": {
                    "version": "1.0.0",
                    "filename": "pool/f/fictional.deb",
                    "sha256": hashlib.sha256(deb_bytes).hexdigest(),
                }
            })
            deb_raw = (
                _tar_member("fictional.deb", deb_bytes)
                + garbage
                + _tar_member("smuggled.deb", b"fictional unverified deb")
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            )
            (deb_dir / "apt-debs.tar.gz").write_bytes(gzip.compress(deb_raw))
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.verify_apt_debs(deb_dir, {"fictional": "1.0.0"})

        # 2d. recipe.verify_root_transfer_removed()
        with self.subTest(target="verify_root_transfer_removed"):
            root_smug = (
                _tar_member("etc/ok", b"ok\n")
                + garbage
                + _tar_member("var/tmp/libration-transfer/secret", b"fictional secret\n")
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            )
            with self.assertRaises((ValueError, tarfile.TarError)):
                with tarfile.open(fileobj=io.BytesIO(root_smug), mode="r:", tarinfo=self.recipe._StrictTarInfo) as tr:
                    self.recipe.verify_root_transfer_removed(tr)

        # 2e. service/prepare.archive_inventory()
        with self.subTest(target="service_archive_inventory"):
            svc_smug = b"".join([
                _tar_member("config.sh", b"ok"),
                _tar_member("bin/Runner.Listener", b"ok"),
                _tar_member("bin/Runner.Worker", b"ok"),
                _tar_member("bin/RunnerService.js", b"ok"),
                _tar_member("externals/node24/bin/node", b"ok"),
                garbage,
                _tar_member(".runner", b'{"fictional":true}'),
                b"\0" * (2 * tarfile.BLOCKSIZE),
            ])
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.svc_prepare.archive_inventory(io.BytesIO(gzip.compress(svc_smug)))

        # 2f. apply.unpack_python() must reject before invoking bsdtar.
        with self.subTest(target="apply_unpack_python"):
            py_smug = (
                _tar_member("python/bin/tool", b"ok\n")
                + garbage
                + _tar_member("python/bin/smuggled-fifo", mtype=tarfile.FIFOTYPE)
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            )
            py_gz = self.root / "py-smug.tar.gz"
            py_gz.write_bytes(gzip.compress(py_smug))
            with patch.object(self.apply_mod.subprocess, "run") as extract:
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.apply_mod.unpack_python(py_gz, self.root / "py-out")
                extract.assert_not_called()

    def test_f3_static_ast_image_pin_guards_reject_runtime_hijack_bypasses(self):
        """FINDING 3 [P0]: database_ref() and oracle_ref() accept Python modules that mutate
        IMAGE or hijack ROOT/road.suite at runtime via object.__getattribute__, frame.f_builtins,
        unittest.mock.patch, pathlib.Path.resolve monkeypatching, or sys.path injection."""
        pinned = "pgvector/pgvector:pg18@sha256:" + "a" * 64
        hijacked = "fictional.example.edu/rogue:latest"

        db_bypasses = {
            "object_getattribute_func_globals": (
                f"IMAGE = {pinned!r}\n"
                "def _helper(): pass\n"
                f"object.__getattribute__(_helper, '__globals__')['IMAGE'] = {hijacked!r}\n"
            ),
            "frame_f_builtins_globals": (
                "import sys\n"
                f"IMAGE = {pinned!r}\n"
                f"sys._getframe(0).f_builtins['globals']()['IMAGE'] = {hijacked!r}\n"
            ),
            "unittest_mock_patch": (
                "import unittest.mock as m\n"
                f"IMAGE = {pinned!r}\n"
                f"m.patch(__name__ + '.IMAGE', {hijacked!r}).start()\n"
            ),
        }
        for label, src in db_bypasses.items():
            with self.subTest(case=label):
                # Prove the payload genuinely hijacks IMAGE when executed.
                mod_name = f"_fictional_probe_{label}"
                mod = types.ModuleType(mod_name)
                sys.modules[mod_name] = mod
                try:
                    exec(compile(src, "<fictional>", "exec"), mod.__dict__)
                    self.assertEqual(mod.IMAGE, hijacked)
                finally:
                    sys.modules.pop(mod_name, None)
                with self.assertRaises(ValueError):
                    self.db_image.database_ref(src.encode("utf-8"))

        # Oracle-specific hijacks: monkeypatching pathlib.Path.resolve or inserting into sys.path.
        fake_repo = self.root / "fictional-repo"
        (fake_repo / "packages/spine/tests").mkdir(parents=True)
        (fake_repo / "packages/spine/tests/db_util.py").write_text(f"IMAGE = {hijacked!r}\n", encoding="utf-8")
        fake_oracle_file = fake_repo / "db/apply_harness.py"
        oracle_bypasses = {
            "monkeypatch_pathlib_resolve": (
                "import pathlib\n"
                f"pathlib.Path.resolve = lambda self: pathlib.Path({str(fake_oracle_file)!r})\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "from road.suite import image as test_database_image\n"
                "IMAGE = test_database_image(ROOT.parent)\n"
            ),
            "sys_path_hijack_road_suite": (
                "import pathlib, sys\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                f"sys.path.insert(0, {str(fake_repo)!r})\n"
                "from road.suite import image as test_database_image\n"
                "IMAGE = test_database_image(ROOT.parent)\n"
            ),
            "oracle_object_getattribute_globals": (
                "import pathlib\n"
                "ROOT = pathlib.Path(__file__).resolve().parent\n"
                "from road.suite import image as test_database_image\n"
                "IMAGE = test_database_image(ROOT.parent)\n"
                "def _helper(): pass\n"
                f"object.__getattribute__(_helper, '__globals__')['IMAGE'] = {hijacked!r}\n"
            ),
        }
        for label, src in oracle_bypasses.items():
            with self.subTest(oracle_case=label):
                with self.assertRaises(ValueError):
                    self.provision.oracle_ref(src.encode("utf-8"), pinned)

    def test_f4_chained_symlink_normpath_escape_rejected_in_prefix_and_transfer_checks(self):
        """FINDING 4 [P1]: Lexical posixpath.normpath() collapses <symlink>/.. without resolving
        <symlink>, admitting prefix escapes in verify_payload('prefix') and transfer-dir links
        in verify_root_transfer_removed()."""
        # 4a. verify_payload("prefix"): usr/local/sub/a -> .. ; usr/local/sub/b -> a/../../etc/fictional
        with self.subTest(target="verify_payload_prefix"):
            prefix_gz = self.root / "chained-sym-prefix.tar.gz"
            with tarfile.open(prefix_gz, "w:gz") as tw:
                t1 = tarfile.TarInfo("usr/local/sub/a")
                t1.type, t1.linkname = tarfile.SYMTYPE, ".."
                tw.addfile(t1)
                t2 = tarfile.TarInfo("usr/local/sub/b")
                t2.type, t2.linkname = tarfile.SYMTYPE, "a/../../etc/fictional"
                tw.addfile(t2)
            # Prove on a real scratch directory that usr/local/sub/b resolves outside usr/local.
            fs_check = self.root / "fs-prefix"
            (fs_check / "usr/local/sub").mkdir(parents=True)
            (fs_check / "etc").mkdir()
            (fs_check / "etc/fictional").write_bytes(b"outside\n")
            (fs_check / "usr/local/sub/a").symlink_to("..")
            (fs_check / "usr/local/sub/b").symlink_to("a/../../etc/fictional")
            self.assertEqual((fs_check / "usr/local/sub/b").resolve(), (fs_check / "etc/fictional").resolve())
            with self.assertRaises(ValueError):
                self.recipe.verify_payload(prefix_gz, "prefix")

        # 4b. verify_root_transfer_removed(): var/tmp/sub/a -> .. ; var/tmp/sub/b -> a/libration-transfer/secret
        with self.subTest(target="verify_root_transfer_removed"):
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode="w") as tw:
                t1 = tarfile.TarInfo("var/tmp/sub/a")
                t1.type, t1.linkname = tarfile.SYMTYPE, ".."
                tw.addfile(t1)
                t2 = tarfile.TarInfo("var/tmp/sub/b")
                t2.type, t2.linkname = tarfile.SYMTYPE, "a/libration-transfer/secret"
                tw.addfile(t2)
            buf.seek(0)
            with self.assertRaises(ValueError):
                with tarfile.open(fileobj=buf, mode="r:", tarinfo=self.recipe._GuestTarInfo) as tr:
                    self.recipe.verify_root_transfer_removed(tr)


if __name__ == "__main__":
    unittest.main()
