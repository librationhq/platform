"""Independent adversarial attack witness for PR #2372 Round 2 (Verdict 2, head e8e5f093e173).

Fictional data and archives only. Proves that recipe.add_workload_mount_target()
(and end-to-end workload_archive() after verify_root_transfer_removed()) inspects
only raw lexical member paths and fails to resolve symlink or hardlink-to-symlink
aliases targeting the workload /run or /var/run tree before appending run/docker.sock.
"""

import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
RECIPE_PATH = REPO_ROOT / "road/runner/guest-image/recipe.py"


def _load_recipe():
    spec = importlib.util.spec_from_file_location("attack_recipe_2372_r2_v2", RECIPE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class WorkloadMountTargetAliasAttack2372R2V2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recipe = _load_recipe()

    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="attack-2372-r2-v2-")
        self.addCleanup(scratch.cleanup)
        self.tmp = Path(scratch.name)

    def _write_layer(self, filename, entries):
        layer = self.tmp / filename
        evidence = json.dumps({"packages": ["docker-ce-cli=5:29.5.0-1~debian.13~trixie"]}).encode("ascii")
        base_entries = [
            ("opt/libration/build-evidence.json", tarfile.REGTYPE, "", evidence),
            ("var", tarfile.DIRTYPE, "", b""),
            ("run", tarfile.DIRTYPE, "", b""),
            ("run/lock", tarfile.DIRTYPE, "", b""),
        ]
        with tarfile.open(layer, "w:") as writer:
            for name, kind, linkname, payload in (*base_entries, *entries):
                info = tarfile.TarInfo(name)
                info.type = kind
                info.linkname = linkname
                info.mode = 0o755 if kind == tarfile.DIRTYPE else 0o644
                info.size = len(payload)
                writer.addfile(info, io.BytesIO(payload) if payload else None)
        return layer

    def test_clean_workload_layer_with_benign_symlinks_remains_accepted(self):
        """Control: a clean workload layer with ordinary Debian symlinks must pass."""
        layer = self._write_layer(
            "clean-workload.tar",
            [
                ("var/run", tarfile.SYMTYPE, "/run", b""),
                ("usr/bin", tarfile.DIRTYPE, "", b""),
                ("usr/bin/sh", tarfile.REGTYPE, "", b"#!/bin/sh\n"),
                ("bin", tarfile.SYMTYPE, "usr/bin", b""),
            ],
        )
        with tarfile.open(layer, "r:", tarinfo=self.recipe._StrictTarInfo) as archive:
            self.recipe.verify_root_transfer_removed(archive)
        stage = self.tmp / "clean-stage"
        stage.mkdir()
        seed = self.tmp / "clean-seed.tar"
        manifest_id, config_id = self.recipe.workload_archive(layer, stage, seed)
        self.assertTrue(manifest_id.startswith("sha256:"))
        self.assertTrue(config_id.startswith("sha256:"))

    def test_finding_1_add_workload_mount_target_rejects_symlink_and_hardlink_aliases_into_run(self):
        """add_workload_mount_target must refuse symlink/hardlink aliases writing into run or var/run."""
        attack_cases = (
            (
                "direct_relative_symlink_retained_state",
                [
                    ("var/run", tarfile.SYMTYPE, "../run", b""),
                    ("alias", tarfile.SYMTYPE, "run", b""),
                    ("alias/ordinary-state", tarfile.REGTYPE, "", b"uncleaned fictional state\n"),
                    ("alias/lock/poison", tarfile.REGTYPE, "", b"poisoned lock state\n"),
                ],
            ),
            (
                "direct_relative_symlink_docker_sock_dir_collision",
                [
                    ("var/run", tarfile.SYMTYPE, "../run", b""),
                    ("alias", tarfile.SYMTYPE, "run", b""),
                    ("alias/docker.sock", tarfile.DIRTYPE, "", b""),
                    ("alias/docker.sock/blocker", tarfile.REGTYPE, "", b"blocks bind target\n"),
                ],
            ),
            (
                "direct_absolute_symlink_docker_sock_hijack",
                [
                    ("var/run", tarfile.SYMTYPE, "/run", b""),
                    ("alias", tarfile.SYMTYPE, "/run", b""),
                    ("alias/docker.sock", tarfile.SYMTYPE, "/etc/hostname", b""),
                ],
            ),
            (
                "chained_var_symlink_through_var_run_into_run",
                [
                    ("var/run", tarfile.SYMTYPE, "../run", b""),
                    ("v", tarfile.SYMTYPE, "var", b""),
                    ("v/run/ordinary-state", tarfile.REGTYPE, "", b"chained alias state\n"),
                ],
            ),
            (
                "hardlink_to_var_run_symlink_into_run",
                [
                    ("var/run", tarfile.SYMTYPE, "../run", b""),
                    ("sub", tarfile.DIRTYPE, "", b""),
                    ("sub/h", tarfile.LNKTYPE, "var/run", b""),
                    ("sub/h/ordinary-state", tarfile.REGTYPE, "", b"hardlinked symlink state\n"),
                ],
            ),
            (
                "symlink_into_run_lock_subdir",
                [
                    ("var/run", tarfile.SYMTYPE, "/run", b""),
                    ("lk", tarfile.SYMTYPE, "run/lock", b""),
                    ("lk/smuggled", tarfile.REGTYPE, "", b"smuggled under run/lock\n"),
                ],
            ),
        )

        for label, entries in attack_cases:
            with self.subTest(case=label):
                layer = self._write_layer(f"attack-{label}.tar", entries)
                # Confirm the archive first passes verify_root_transfer_removed() just like artifact().
                with tarfile.open(layer, "r:", tarinfo=self.recipe._StrictTarInfo) as archive:
                    self.recipe.verify_root_transfer_removed(archive)
                stage = self.tmp / f"stage-{label}"
                stage.mkdir()
                seed = self.tmp / f"seed-{label}.tar"
                with self.assertRaises(
                    ValueError,
                    msg=f"workload_archive/add_workload_mount_target accepted {label} aliasing into run",
                ):
                    self.recipe.workload_archive(layer, stage, seed)


if __name__ == "__main__":
    unittest.main()
