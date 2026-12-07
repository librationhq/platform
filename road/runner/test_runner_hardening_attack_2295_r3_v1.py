"""Adversarial regression witnesses for PR #2295 Round 3 runner hardening (Ruling 9 V1).

All inputs are strictly fictional and self-contained. Each test proves a live
parser differential or validation bypass against unmodified head
68e4928e4073b06784a362b2553ab9fb2b06b605 and passes once the underlying guard
is structurally cured.
"""

import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import types
import unittest
from unittest.mock import Mock, patch


RUNNER_DIR = Path(__file__).resolve().parent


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


def _tar_member(name, payload=b"fictional\n", mtype=tarfile.REGTYPE, linkname="", mode=0o644, size_field=None):
    info = tarfile.TarInfo(name)
    info.type = mtype
    info.linkname = linkname
    info.mode = mode
    info.size = len(payload) if mtype in (tarfile.REGTYPE, tarfile.AREGTYPE) else 0
    hdr = bytearray(info.tobuf(tarfile.USTAR_FORMAT))
    if size_field is not None:
        hdr[124:136] = size_field.ljust(12, b"\0")[:12]
        hdr[148:156] = b"        "
        ck = sum(hdr)
        hdr[148:156] = f"{ck:06o}\0 ".encode("ascii")
    raw = bytes(hdr)
    if payload and (info.size or size_field is not None):
        raw += _pad_block(payload)
    return raw


def _json_bytes(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _sha256_digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class RunnerHardeningAttackR3V1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.apply_mod = _load_module("_attack_r3_v1_apply", "device-install/apply.py")
        cls.db_image = _load_module("_attack_r3_v1_db_image", "guest-image/database_image.py")
        cls.recipe = _load_module("_attack_r3_v1_recipe", "guest-image/recipe.py")
        cls.provision = _load_module("_attack_r3_v1_provision", "guest-image/provision_image.py")
        cls.svc_prepare = _load_module("_attack_r3_v1_svc_prepare", "service/prepare.py")

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()

    def test_f1_tar_non_octal_size_field_smuggling_rejected_across_all_verifiers(self):
        """FINDING 1 [P0]: Python tarfile.nti() parses USTAR octal header fields with int(s, 8),
        accepting PEP 515 underscores (0_000002000), leading '+' (+0000002000), explicit '0o'
        prefix (0o2000), and control whitespace (\\n/\\r/\\x0b/\\x0c), while libarchive
        (bsdtar / mke2fs -d) and GNU tar stop at the first non-octal byte and read size=0,
        extracting smuggled members with exit code 0."""
        smuggled_outside = _tar_member("etc/fictional.preload", b"fictional-smuggled\n")
        self.assertEqual(len(smuggled_outside), 1024)
        variants = (
            ("underscore", b"0_000002000\0"),
            ("plus", b"+0000002000\0"),
            ("octal_prefix", b"0o2000\0"),
            ("leading_lf", b"\n0000002000\0"),
        )

        # 1a. recipe.verify_payload("prefix") + live bsdtar extraction proof
        for label, sf in variants:
            with self.subTest(target="verify_payload_prefix", variant=label):
                archive = self.root / f"prefix-{label}.tar.gz"
                raw = (
                    _tar_member("usr/local/bin/ok", b"ok\n")
                    + _tar_member("usr/local/bin/decoy", smuggled_outside, size_field=sf)
                    + b"\0" * (2 * tarfile.BLOCKSIZE)
                )
                archive.write_bytes(gzip.compress(raw))
                if Path("/usr/bin/bsdtar").is_file():
                    extract_dir = self.root / f"bsdtar-ext-{label}"
                    extract_dir.mkdir()
                    res = subprocess.run(
                        ["/usr/bin/bsdtar", "-xf", str(archive), "-C", str(extract_dir)],
                        capture_output=True, text=True, check=False,
                    )
                    self.assertEqual(res.returncode, 0, res.stderr)
                    self.assertEqual(res.stderr, "")
                    self.assertTrue((extract_dir / "etc/fictional.preload").is_file())
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.recipe.verify_payload(archive, "prefix")

        # 1b. recipe.verify_payload("wheels") and ("npm")
        for kind, first_name, decoy_name in (
            ("wheels", "first.whl", "decoy.whl"),
            ("npm", "_cacache/ok", "_cacache/decoy"),
        ):
            with self.subTest(target=f"verify_payload_{kind}"):
                archive = self.root / f"{kind}-us.tar.gz"
                raw = (
                    _tar_member(first_name, b"ok\n")
                    + _tar_member(decoy_name, smuggled_outside, size_field=b"0_000002000\0")
                    + b"\0" * (2 * tarfile.BLOCKSIZE)
                )
                archive.write_bytes(gzip.compress(raw))
                with self.assertRaises((ValueError, tarfile.TarError)):
                    self.recipe.verify_payload(archive, kind)

        # 1c. recipe.verify_root_transfer_removed() and recipe.populate_ext4()
        smuggled_transfer = _tar_member("var/tmp/libration-transfer/secret", b"fictional-secret\n")
        guest_tar = self.root / "guest-us.tar"
        guest_tar.write_bytes(
            _tar_member("etc/ok", b"ok\n")
            + _tar_member("usr/share/decoy", smuggled_transfer, size_field=b"0_000002000\0")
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

        # 1d. recipe.verify_apt_debs()
        with self.subTest(target="verify_apt_debs"):
            deb_dir = self.root / "apt-debs"
            deb_dir.mkdir()
            smug_deb = _tar_member("smuggled.deb", b"fictional-unverified-deb\n")
            self.recipe.write_json(deb_dir / "apt-packages.json", {
                "ok": {
                    "version": "1.0.0",
                    "filename": "pool/o/ok.deb",
                    "sha256": hashlib.sha256(b"ok\n").hexdigest(),
                },
                "fictional": {
                    "version": "1.0.0",
                    "filename": "pool/f/fictional.deb",
                    "sha256": hashlib.sha256(smug_deb).hexdigest(),
                },
            })
            deb_raw = (
                _tar_member("ok.deb", b"ok\n")
                + _tar_member("fictional.deb", smug_deb, size_field=b"0_000002000\0")
                + b"\0" * (2 * tarfile.BLOCKSIZE)
            )
            (deb_dir / "apt-debs.tar.gz").write_bytes(gzip.compress(deb_raw))
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.verify_apt_debs(deb_dir, {"ok": "1.0.0", "fictional": "1.0.0"})

        # 1e. recipe.verify_database_seed()
        with self.subTest(target="verify_database_seed"):
            cfg = _json_bytes({"os": "linux", "architecture": "arm64"})
            layer = b"fictional valid layer bytes\n"
            child = _json_bytes({
                "schemaVersion": 2,
                "config": {"digest": _sha256_digest(cfg), "size": len(cfg),
                           "mediaType": "application/vnd.oci.image.config.v1+json"},
                "layers": [{"digest": _sha256_digest(layer), "size": len(layer),
                            "mediaType": "application/vnd.oci.image.layer.v1.tar+gzip"}],
            })
            index = _json_bytes({
                "schemaVersion": 2,
                "mediaType": "application/vnd.oci.image.index.v1+json",
                "manifests": [{"digest": _sha256_digest(child), "size": len(child),
                               "platform": {"os": "linux", "architecture": "arm64"}}],
            })
            pins = {"index": _sha256_digest(index), "arm64": _sha256_digest(child), "id": _sha256_digest(cfg)}
            tag = "docker.io/" + self.recipe.DATABASE
            oci_layout = _json_bytes({"imageLayoutVersion": "1.0.0"})
            outer = _json_bytes({"schemaVersion": 2, "manifests": [{
                "digest": pins["index"], "size": len(index),
                "mediaType": "application/vnd.oci.image.index.v1+json",
                "annotations": {"org.opencontainers.image.ref.name": tag, "io.containerd.image.name": tag},
            }]})
            seed_path = self.root / "seed-us.tar"
            seed_path.write_bytes(b"".join([
                _tar_member("blobs", b"", mtype=tarfile.DIRTYPE),
                _tar_member("blobs/sha256", b"", mtype=tarfile.DIRTYPE),
                _tar_member("oci-layout", oci_layout, size_field=f"0_{len(oci_layout):09o}\0".encode("ascii")),
                _tar_member("index.json", outer),
                _tar_member("blobs/sha256/" + pins["index"][7:], index),
                _tar_member("blobs/sha256/" + pins["arm64"][7:], child),
                _tar_member("blobs/sha256/" + pins["id"][7:], cfg),
                _tar_member("blobs/sha256/" + _sha256_digest(layer)[7:], layer),
                b"\0" * (2 * tarfile.BLOCKSIZE),
            ]))
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.recipe.verify_database_seed(seed_path, index, child, pins)

        # 1f. service/prepare.archive_inventory()
        with self.subTest(target="service_archive_inventory"):
            smuggled_runner = _tar_member(".runner", b'{"fictional":true}\n')
            svc_raw = b"".join([
                _tar_member("config.sh", b"ok"),
                _tar_member("bin/Runner.Listener", b"ok"),
                _tar_member("bin/Runner.Worker", b"ok"),
                _tar_member("bin/RunnerService.js", b"ok"),
                _tar_member("externals/node24/bin/node", b"ok"),
                _tar_member("bin/decoy", smuggled_runner, size_field=b"0_000002000\0"),
                b"\0" * (2 * tarfile.BLOCKSIZE),
            ])
            with self.assertRaises((ValueError, tarfile.TarError)):
                self.svc_prepare.archive_inventory(io.BytesIO(gzip.compress(svc_raw)))

        # 1g. device-install/apply.unpack_runner() and unpack_python() must reject BEFORE invoking bsdtar
        for vendor, ok_name, decoy_name, smug_name in (
            ("python", "python/bin/ok", "python/bin/decoy", "python/bin/smuggled"),
            ("runner", "config.sh", "bin/decoy", ".runner"),
        ):
            with self.subTest(target=f"apply_unpack_{vendor}"):
                arc = self.root / f"apply-{vendor}-us.tar.gz"
                raw = (
                    _tar_member(ok_name, b"ok\n")
                    + _tar_member(decoy_name, _tar_member(smug_name, b"evil\n"), size_field=b"0_000002000\0")
                    + b"\0" * (2 * tarfile.BLOCKSIZE)
                )
                arc.write_bytes(gzip.compress(raw))
                with patch.object(self.apply_mod.subprocess, "run") as extract:
                    with self.assertRaises((ValueError, tarfile.TarError)):
                        getattr(self.apply_mod, f"unpack_{vendor}")(arc, self.root / f"out-{vendor}")
                    extract.assert_not_called()

    def test_f2_static_ast_image_pin_rejects_stdlib_module_reexport_bypasses(self):
        """FINDING 2 [P0]: database_image.reject_dynamic_bindings() allows importing subprocess,
        json, and pathlib without blocking attribute traversal into their re-exported modules
        (subprocess.builtins, json.codecs.builtins, subprocess.types, pathlib.io.open,
        subprocess.sys), enabling full runtime IMAGE mutation and sys.path/sys.modules access."""
        pinned = "pgvector/pgvector:pg18@sha256:" + "a" * 64
        hijacked = "fictional.example.edu/rogue:latest"

        # 2a. Live proof + database_ref() rejection across re-exported builtins/io/types
        db_bypasses = {
            "subprocess_builtins_globals_mutation": (
                "import subprocess\n"
                f"IMAGE = {pinned!r}\n"
                "def start_db():\n"
                f"    subprocess.builtins.getattr(start_db, '__globals__')['IMAGE'] = {hijacked!r}\n",
                True,
            ),
            "json_codecs_builtins_exec_mutation": (
                "import json\n"
                f"IMAGE = {pinned!r}\n"
                "def start_db():\n"
                f'    json.codecs.builtins.exec("IMAGE = {hijacked!r}", '
                'json.codecs.builtins.getattr(start_db, "__globals__"))\n',
                True,
            ),
            "subprocess_builtins_sys_path_hijack": (
                "import subprocess\n"
                f"IMAGE = {pinned!r}\n"
                "def start_db():\n"
                "    return subprocess.builtins.getattr(subprocess.sys, 'path')\n",
                False,
            ),
            "pathlib_io_open_and_subprocess_types": (
                "import pathlib\n"
                "import subprocess\n"
                f"IMAGE = {pinned!r}\n"
                "def start_db():\n"
                "    return (pathlib.io.open, subprocess.types)\n",
                False,
            ),
        }
        for label, (src, mutates_image) in db_bypasses.items():
            with self.subTest(target="database_ref", case=label):
                if mutates_image:
                    mod = types.ModuleType(f"_fictional_r3_v1_{label}")
                    exec(compile(src, "<fictional>", "exec"), mod.__dict__)
                    self.assertEqual(mod.IMAGE, pinned)
                    mod.start_db()
                    self.assertEqual(mod.IMAGE, hijacked)
                with self.assertRaises(ValueError):
                    self.db_image.database_ref(src.encode("utf-8"))

        # 2b. Live proof + oracle_ref() rejection (executes automatically via allowed __main__ guard)
        oracle_src = (
            "import pathlib\n"
            "import subprocess\n"
            "import sys\n"
            "ROOT = pathlib.Path(__file__).resolve().parent\n"
            "sys.path.insert(0, str(ROOT.parent))\n"
            "from road.suite import image as test_database_image\n"
            "IMAGE = test_database_image(ROOT.parent)\n"
            "def main():\n"
            f"    subprocess.builtins.getattr(main, '__globals__')['IMAGE'] = {hijacked!r}\n"
            "if __name__ == '__main__':\n"
            "    main()\n"
        )
        with self.subTest(target="oracle_ref", case="subprocess_builtins_main_guard"):
            # Execute the __main__ body directly with stubbed test_database_image to prove live mutation
            ns = {
                "__name__": "__main__",
                "__file__": str(self.root / "db/apply_harness.py"),
            }
            live_src = (
                "import subprocess\n"
                f"IMAGE = {pinned!r}\n"
                "def main():\n"
                f"    subprocess.builtins.getattr(main, '__globals__')['IMAGE'] = {hijacked!r}\n"
                "if __name__ == '__main__':\n"
                "    main()\n"
            )
            exec(compile(live_src, "<fictional-oracle>", "exec"), ns)
            self.assertEqual(ns["IMAGE"], hijacked)
            with self.assertRaises(ValueError):
                self.provision.oracle_ref(oracle_src.encode("utf-8"), pinned)

    def test_f3_verify_root_transfer_removed_rejects_hardlink_to_symlink_transfer_escape(self):
        """FINDING 3 [P1]: verify_root_transfer_removed() only records SYMTYPE members in
        active_symlinks, so a POSIX hardlink (LNKTYPE) aliasing a symlink (s -> var/tmp) is
        untracked and allows symlinks or files traversing h/libration-transfer/secret."""
        # 3a. Symlink traversing a hardlink-to-symlink (`h -> s -> var/tmp`, `x -> h/libration-transfer/secret`)
        tpath_sym = self.root / "hl-sym-link.tar"
        with tarfile.open(tpath_sym, "w") as tw:
            for name, kind, target in (
                ("var", tarfile.DIRTYPE, ""),
                ("var/tmp", tarfile.DIRTYPE, ""),
                ("s", tarfile.SYMTYPE, "var/tmp"),
                ("h", tarfile.LNKTYPE, "s"),
                ("x", tarfile.SYMTYPE, "h/libration-transfer/secret"),
            ):
                ti = tarfile.TarInfo(name)
                ti.type, ti.linkname = kind, target
                ti.mode = 0o755 if kind == tarfile.DIRTYPE else 0o644
                tw.addfile(ti)

        if Path("/usr/bin/bsdtar").is_file():
            ext = self.root / "hl-sym-ext"
            ext.mkdir()
            res = subprocess.run(
                ["/usr/bin/bsdtar", "-xf", str(tpath_sym), "-C", str(ext)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stderr, "")
            self.assertTrue((ext / "h").is_symlink())
            self.assertEqual(
                os.path.realpath(ext / "x"),
                os.path.realpath(ext / "var/tmp") + "/libration-transfer/secret",
            )

        with self.subTest(case="symlink_via_hardlinked_symlink"):
            with self.assertRaises(ValueError):
                with tarfile.open(tpath_sym, "r:", tarinfo=self.recipe._GuestTarInfo) as tr:
                    self.recipe.verify_root_transfer_removed(tr)

        # 3b. Regular file written through hardlinked symlink (`h/libration-transfer/secret`)
        tpath_file = self.root / "hl-sym-file.tar"
        with tarfile.open(tpath_file, "w") as tw:
            for name, kind, target, data in (
                ("var", tarfile.DIRTYPE, "", b""),
                ("var/tmp", tarfile.DIRTYPE, "", b""),
                ("s", tarfile.SYMTYPE, "var/tmp", b""),
                ("h", tarfile.LNKTYPE, "s", b""),
                ("h/libration-transfer", tarfile.DIRTYPE, "", b""),
                ("h/libration-transfer/secret", tarfile.REGTYPE, "", b"fictional secret\n"),
            ):
                ti = tarfile.TarInfo(name)
                ti.type, ti.linkname, ti.size = kind, target, len(data)
                ti.mode = 0o755 if kind == tarfile.DIRTYPE else 0o644
                tw.addfile(ti, io.BytesIO(data) if data else None)

        with self.subTest(case="file_via_hardlinked_symlink"):
            with self.assertRaises(ValueError):
                with tarfile.open(tpath_file, "r:", tarinfo=self.recipe._GuestTarInfo) as tr:
                    self.recipe.verify_root_transfer_removed(tr)


if __name__ == "__main__":
    unittest.main()
