"""Independent adversarial attack witness for PR #2372 Round 1 (head f216ed001384).

Fictional data and archives only. Exercises five live-proven blocking defects across
the hardened runner TAR verifiers, workload layer mutator, CI lock verifier, Docker
archive inspector, and Perl launchd service guard.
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
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
RUNNER_DIR = REPO_ROOT / "road/runner"


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pad512(data):
    rem = len(data) % tarfile.BLOCKSIZE
    return data + (b"\x00" * (tarfile.BLOCKSIZE - rem) if rem else b"")


def _fix_chksum(buf):
    raw = bytearray(buf)
    raw[148:156] = b"        "
    chk = sum(raw)
    raw[148:156] = f"{chk:06o}\x00 ".encode("ascii")
    return bytes(raw)


def _make_tar_header(name, *, mode=0o644, size=0, typeflag=b"0", linkname=b"", magic=b"ustar\x0000"):
    raw = bytearray(tarfile.BLOCKSIZE)
    raw[0:len(name)] = name[:100]
    raw[100:108] = f"{mode:07o}\x00".encode("ascii")
    raw[108:116] = b"0000000\x00"
    raw[116:124] = b"0000000\x00"
    raw[124:136] = f"{size:011o}\x00".encode("ascii")
    raw[136:148] = b"14524702000\x00"
    raw[156:157] = typeflag
    raw[157:157 + len(linkname)] = linkname[:100]
    raw[257:265] = magic[:8]
    return _fix_chksum(raw)


class RunnerHardeningAttack2372R1V1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.apply_mod = _load_module("attack_apply", RUNNER_DIR / "device-install/apply.py")
        cls.prepare_mod = _load_module("attack_prepare", RUNNER_DIR / "service/prepare.py")
        cls.recipe_mod = _load_module("attack_recipe", RUNNER_DIR / "guest-image/recipe.py")

    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="attack-2372-r1-v1-")
        self.addCleanup(scratch.cleanup)
        self.tmp = Path(scratch.name)

    def test_finding_1a_gnulong_l_then_k_symlink_with_byte_100_slash_is_accepted(self):
        """Valid GNU tar L-then-K symlink whose 100-byte raw ustar name ends with '/' must be accepted."""
        prefix_dir = "usr/local/" + "a" * 89
        target_path = prefix_dir + "/target"
        link_path = prefix_dir + "/mylink"
        link_target = "./" * 52 + "target"
        self.assertTrue(link_path.encode("ascii")[:100].endswith(b"/"))
        self.assertGreater(len(link_target), 100)

        buf = io.BytesIO()
        gn_target = (target_path + "\x00").encode("ascii")
        buf.write(_make_tar_header(b"././@LongLink", size=len(gn_target), typeflag=b"L", magic=b"ustar  \x00"))
        buf.write(_pad512(gn_target))
        buf.write(_make_tar_header(target_path.encode("ascii")[:100], size=3, typeflag=b"0", magic=b"ustar  \x00"))
        buf.write(_pad512(b"ok\n"))

        gn_name = (link_path + "\x00").encode("ascii")
        gn_link = (link_target + "\x00").encode("ascii")
        buf.write(_make_tar_header(b"././@LongLink", size=len(gn_name), typeflag=b"L", magic=b"ustar  \x00"))
        buf.write(_pad512(gn_name))
        buf.write(_make_tar_header(b"././@LongLink", size=len(gn_link), typeflag=b"K", magic=b"ustar  \x00"))
        buf.write(_pad512(gn_link))
        buf.write(_make_tar_header(
            link_path.encode("ascii")[:100],
            size=0,
            typeflag=b"2",
            linkname=link_target.encode("ascii")[:100],
            magic=b"ustar  \x00",
        ))
        buf.write(b"\x00" * (2 * tarfile.BLOCKSIZE))

        archive_path = self.tmp / "gnu-l-then-k.tar.gz"
        archive_path.write_bytes(gzip.compress(buf.getvalue()))

        # Confirm standard Python tarfile (and bsdtar when present) treat this archive as valid.
        with tarfile.open(archive_path, "r:gz") as std_tar:
            std_names = [(m.name, m.type, m.linkname) for m in std_tar]
        self.assertEqual(std_names, [(target_path, tarfile.REGTYPE, ""), (link_path, tarfile.SYMTYPE, link_target)])
        if Path("/usr/bin/bsdtar").is_file():
            listed = subprocess.run(["/usr/bin/bsdtar", "-tvf", str(archive_path)], capture_output=True, text=True)
            self.assertEqual(listed.returncode, 0, listed.stderr)

        # All three strict TAR verifiers must accept this valid L-then-K archive.
        with self.subTest(verifier="recipe.verify_payload"):
            try:
                self.recipe_mod.verify_payload(archive_path, "prefix")
            except ValueError as error:
                self.fail(f"recipe.verify_payload falsely rejected valid L-then-K archive: {error}")
        for label, tarinfo_cls in (
            ("apply._StrictTarInfo", self.apply_mod._StrictTarInfo),
            ("prepare._StrictTarInfo", self.prepare_mod._StrictTarInfo),
            ("recipe._GuestTarInfo", self.recipe_mod._GuestTarInfo),
        ):
            with self.subTest(verifier=label):
                try:
                    with tarfile.open(archive_path, "r:gz", tarinfo=tarinfo_cls) as strict_tar:
                        members = [(m.name, m.type, m.linkname) for m in strict_tar]
                except ValueError as error:
                    self.fail(f"{label} falsely rejected valid L-then-K archive: {error}")
                self.assertEqual(members, std_names)

    @unittest.skipUnless(
        sys.platform == "darwin" and Path("/usr/bin/python3").is_file() and Path("/usr/bin/bsdtar").is_file(),
        "Apple Python 3.9 and bsdtar are macOS-specific",
    )
    def test_finding_1b_apple_python39_apply_accepts_pax_and_gnutar_byte_100_slash(self):
        """Production Apple Python 3.9 apply.unpack_python must accept valid PAX/GNU archives with '/' at byte 100."""
        rel_path = "python/" + ("a" * 92) + "/file.py"
        self.assertTrue(rel_path.encode("ascii")[:100].endswith(b"/"))

        # 1. Standard Python tarfile PAX_FORMAT archive
        pax_arc = self.tmp / "py-pax-byte100.tar.gz"
        with tarfile.open(pax_arc, "w:gz", format=tarfile.PAX_FORMAT) as writer:
            member = tarfile.TarInfo(rel_path)
            member.mode = 0o644
            member.size = 3
            writer.addfile(member, io.BytesIO(b"ok\n"))

        # 2. Real /usr/bin/bsdtar --format gnutar archive
        src_tree = self.tmp / "src-gnutar"
        file_on_disk = src_tree / rel_path
        file_on_disk.parent.mkdir(parents=True)
        file_on_disk.write_bytes(b"ok\n")
        gnu_arc = self.tmp / "bsdtar-gnutar-byte100.tar.gz"
        subprocess.run(
            ["/usr/bin/bsdtar", "-czf", str(gnu_arc), "--format", "gnutar",
             "--no-mac-metadata", "--no-xattrs", "-C", str(src_tree), "python"],
            env={"COPYFILE_DISABLE": "1", "LC_ALL": "C"},
            check=True,
        )

        driver = (
            "import pathlib, sys; "
            f"sys.path.insert(0, {str(RUNNER_DIR / 'device-install')!r}); "
            "import apply; "
            "apply.unpack_python(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))"
        )
        for label, arc in (("python_pax_format", pax_arc), ("bsdtar_gnutar", gnu_arc)):
            with self.subTest(archive=label):
                dest = self.tmp / f"out-{label}"
                proc = subprocess.run(
                    ["/usr/bin/python3", "-B", "-c", driver, str(arc), str(dest)],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, f"Apple Python 3.9 rejected valid {label} archive:\n{proc.stderr}")
                self.assertEqual((dest / rel_path).read_bytes(), b"ok\n")

    def test_finding_2_add_workload_mount_target_rejects_post_eof_smuggled_members(self):
        """add_workload_mount_target must verify TAR EOF zero-block padding before appending."""
        layer = self.tmp / "workload.tar"
        base_buf = io.BytesIO()
        with tarfile.open(fileobj=base_buf, mode="w:") as writer:
            for name in (".", "var", "run", "run/lock"):
                entry = tarfile.TarInfo(name)
                entry.type = tarfile.DIRTYPE
                writer.addfile(entry)
            alias = tarfile.TarInfo("var/run")
            alias.type = tarfile.SYMTYPE
            alias.linkname = "/run"
            writer.addfile(alias)

        smuggled = (
            _make_tar_header(b"var/tmp/libration-transfer/fictional-secret", size=6)
            + _pad512(b"secret")
            + b"\x00" * (2 * tarfile.BLOCKSIZE)
        )
        layer.write_bytes(base_buf.getvalue() + b"\x00" * (4 * tarfile.BLOCKSIZE) + smuggled)

        with self.assertRaises(ValueError, msg="add_workload_mount_target accepted post-EOF smuggled TAR member"):
            self.recipe_mod.add_workload_mount_target(layer)

    @unittest.skipUnless(
        sys.platform == "darwin" and Path("/usr/bin/perl").is_file(),
        "runner-service.pl fixture guard uses macOS ls -lde",
    )
    def test_finding_3_runner_service_pl_refuses_enotdir_trailing_dot_symlinks(self):
        """runner-service.pl must refuse trailing '/.' symlinks to regular files that fail kernel stat() with ENOTDIR."""
        guard_bytes = (RUNNER_DIR / "service/runner-service.pl").read_bytes()
        root = self.tmp / "install"
        app = root / "app"
        for subdir in ("bin", "externals/node24/bin", "_work", "_diag", "_tmp"):
            path = app / subdir
            path.mkdir(parents=True)
            if subdir.startswith("_"):
                path.chmod(0o700)

        files = {
            "config.sh": (b"#!/bin/sh\n", 0o755),
            "bin/Runner.Listener": (b"fictional listener", 0o755),
            "bin/Runner.Worker": (b"fictional worker", 0o755),
            "bin/RunnerService.js": (b"fictional service", 0o644),
            "externals/node24/bin/node": (b"fictional node", 0o755),
        }
        inventory = {
            "bin": ["directory"],
            "externals": ["directory"],
            "externals/node24": ["directory"],
            "externals/node24/bin": ["directory"],
        }
        for rel, (data, mode) in files.items():
            file_path = app / rel
            file_path.write_bytes(data)
            file_path.chmod(mode)
            inventory[rel] = ["file", hashlib.sha256(data).hexdigest()]

        launcher = root / "libration-job-vm"
        launcher.write_bytes(b"fictional launcher")
        launcher.chmod(0o755)
        guard = root / "runner-service.pl"
        guard.write_bytes(guard_bytes)
        guard.chmod(0o644)
        lock = root / "listener.lock"
        lock.write_bytes(b"")
        lock.chmod(0o600)

        for label, extra_links in (
            ("direct_trailing_dot", {"bin/relative.link": "Runner.Listener/."}),
            ("direct_double_dot_seg", {"bin/relative.link": "Runner.Listener/./."}),
            ("chained_trailing_dot", {"bin/s1": "Runner.Listener", "bin/relative.link": "s1/."}),
        ):
            with self.subTest(case=label):
                created = []
                manifest_inv = dict(inventory)
                try:
                    for rel, target in extra_links.items():
                        link_path = app / rel
                        link_path.symlink_to(target)
                        created.append(link_path)
                        manifest_inv[rel] = ["symlink", target]
                    # Prove the macOS kernel itself rejects the symlink with ENOTDIR.
                    with self.assertRaises(NotADirectoryError):
                        os.stat(app / "bin/relative.link")

                    manifest = {
                        "archive_sha256": self.prepare_mod.RELEASE_SHA,
                        "guard_sha256": hashlib.sha256(guard_bytes).hexdigest(),
                        "launcher_sha256": hashlib.sha256(b"fictional launcher").hexdigest(),
                        "app": manifest_inv,
                    }
                    expected_path = root / "expected.json"
                    expected_path.write_bytes(json.dumps(manifest).encode("ascii"))
                    expected_path.chmod(0o644)

                    proc = subprocess.run(
                        ["/usr/bin/perl", str(guard), "verify-fixture", str(root.resolve())],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(
                        proc.returncode,
                        78,
                        f"runner-service.pl accepted ENOTDIR symlink {label}: stdout={proc.stdout!r} stderr={proc.stderr!r}",
                    )
                    self.assertIn("unsafe installed symlink", proc.stderr)
                finally:
                    for p in created:
                        p.unlink(missing_ok=True)

    def test_finding_4_verify_ci_lock_enforces_extras_and_matches_pip_space_delimiters(self):
        """verify_ci_lock must reject silently altered/dropped extras and tab-separated requirement hashes."""
        h = "a" * 64
        direct_with_extra = f"--require-hashes\n--only-binary=:all:\npsycopg[binary]==3.3.4 --hash=sha256:{h}\n".encode()
        lock_dropped_extra = f"--require-hashes\n--only-binary=:all:\npsycopg==3.3.4 --hash=sha256:{h}\n".encode()
        lock_added_extra = f"--require-hashes\n--only-binary=:all:\npsycopg[binary,pool]==3.3.4 --hash=sha256:{h}\n".encode()

        with self.subTest(case="dropped_required_extra"):
            with self.assertRaises(ValueError, msg="verify_ci_lock silently allowed dropping [binary] extra"):
                self.recipe_mod.verify_ci_lock(direct_with_extra, lock_dropped_extra)

        with self.subTest(case="added_unauthorized_extra"):
            with self.assertRaises(ValueError, msg="verify_ci_lock silently allowed adding [pool] extra"):
                self.recipe_mod.verify_ci_lock(direct_with_extra, lock_added_extra)

        # Unhashed direct spec vs lock with added extra
        with self.subTest(case="unhashed_direct_lock_adds_extra"):
            with self.assertRaises(ValueError, msg="verify_ci_lock silently allowed lock to add extra"):
                self.recipe_mod.verify_ci_lock(
                    b"httpx==0.28.1\n",
                    f"httpx[socks]==0.28.1 --hash=sha256:{h}\n".encode(),
                )

        # Tab between requirement and --hash diverges from pip break_args_options (splits only on ' ')
        tab_lock = f"httpx==0.28.1\t--hash=sha256:{h}\n".encode()
        with self.subTest(case="tab_between_pin_and_hash"):
            with self.assertRaises(ValueError, msg="verify_ci_lock accepted tab-delimited --hash rejected by pip"):
                self.recipe_mod.verify_ci_lock(b"httpx==0.28.1\n", tab_lock)

    def test_finding_5_tar_member_and_archive_id_reject_dot_slash_shadowing(self):
        """archive_id and tar_member must normalize '././' paths to refuse duplicate-member shadowing."""
        good_cfg = json.dumps({"os": "linux", "architecture": "arm64"}).encode("ascii")
        evil_cfg = json.dumps({"os": "linux", "architecture": "amd64"}).encode("ascii")
        good_man = json.dumps([{"Config": "good.json", "RepoTags": ["pgvector/pgvector:pg18"]}]).encode("ascii")
        evil_man = json.dumps([{"Config": "evil.json", "RepoTags": ["fictional.example.edu/other:tag"]}]).encode("ascii")

        docker_tar = self.tmp / "shadowed-docker.tar"
        with tarfile.open(docker_tar, "w:") as writer:
            for name, payload in (
                ("manifest.json", good_man),
                ("././manifest.json", evil_man),
                ("good.json", good_cfg),
                ("evil.json", evil_cfg),
            ):
                entry = tarfile.TarInfo(name)
                entry.size = len(payload)
                writer.addfile(entry, io.BytesIO(payload))

        with self.subTest(case="archive_id_shadowed_manifest"):
            with self.assertRaises(ValueError, msg="archive_id accepted shadowed ././manifest.json"):
                self.recipe_mod.archive_id(docker_tar, "pgvector/pgvector:pg18")

        evidence_tar = self.tmp / "shadowed-evidence.tar"
        good_ev = json.dumps({"packages": ["docker-ce-cli=1"]}).encode("ascii")
        evil_ev = json.dumps({"packages": ["tampered=9.9"]}).encode("ascii")
        with tarfile.open(evidence_tar, "w:") as writer:
            for name, payload in (
                ("./opt/libration/build-evidence.json", good_ev),
                ("././opt/libration/build-evidence.json", evil_ev),
            ):
                entry = tarfile.TarInfo(name)
                entry.size = len(payload)
                writer.addfile(entry, io.BytesIO(payload))

        with self.subTest(case="tar_member_shadowed_evidence"):
            with tarfile.open(evidence_tar, "r:", tarinfo=self.recipe_mod._StrictTarInfo) as archive:
                self.recipe_mod.verify_root_transfer_removed(archive)
                with self.assertRaises(ValueError, msg="tar_member accepted shadowed ././build-evidence.json"):
                    self.recipe_mod.tar_member(archive, "opt/libration/build-evidence.json", 1024 * 1024)


if __name__ == "__main__":
    unittest.main()
