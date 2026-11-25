"""Attack of #954 at 3cdc5aa1: three OPEN guard gaps, each an expected failure until it is cured.

Each test drives the public function behind an installer or projector entry on fictional bytes in a private
temporary folder. None registers, starts a service, signs in, or reaches a network.
"""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import apply
import prepare


def sha(data):
    return hashlib.sha256(data).hexdigest()


class SealedInventoryGuard(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.target = self.root / "LibrationRunner"
        self.ids = (os.getuid(), os.getgid(), os.getuid(), os.getgid())

    def packet(self, build):
        payload = self.root / "bundle/payload"
        host = payload / "libexec/host-v1"
        host.mkdir(parents=True)
        (payload / "app").mkdir()
        (payload / "state").mkdir()
        (host / "config.json").write_bytes(b'{"fictional":"configuration"}\n')
        build(payload / "app")
        approved = {"runner_uid": os.getuid(), "config_sha256": sha((host / "config.json").read_bytes())}
        return self.root / "bundle", apply.make_manifest(self.root / "bundle", approved)

    @unittest.expectedFailure
    def test_registration_record_in_another_letter_case_is_refused(self):
        """EXPECTED_FAILURE: validate_inventory refuses app/.runner but not app/.Runner, which the default case-insensitive APFS volume serves as app/.runner, so `apply` would install a registration record; it waits for a sealed inventory that carries such a name, which the pinned 2.338.2 runner archive does not (a new runner release pin, or a packet not produced by `prepare.py assemble`).
        EXPECTED_FAILURE_PATH: road/runner/device-install/apply.py
        EXPECTED_FAILURE_PATH: road/runner/service/prepare.py
        """
        bundle, pin = self.packet(lambda app: (app / ".Runner").write_bytes(b'{"fictional":"registration"}\n'))
        with self.assertRaisesRegex(ValueError, "writable state or registration"):
            apply.install(bundle, pin, self.target, *self.ids)
        self.assertFalse(os.path.lexists(self.target))

    @unittest.expectedFailure
    def test_link_chained_through_an_ancestor_link_stays_inside_the_install(self):
        """EXPECTED_FAILURE: validate_inventory and unpack_python check a link's target lexically, so a link whose path passes through another in-tree link to an ancestor directory passes as app/d/landing yet resolves beside the install; it waits for a sealed inventory or runtime archive that chains links this way, which the pinned 2.338.2 and 3.14.10 archives do not (a new release pin, or a packet not produced by `prepare.py assemble`).
        EXPECTED_FAILURE_PATH: road/runner/device-install/apply.py
        EXPECTED_FAILURE_PATH: road/runner/service/prepare.py
        """
        def build(app):
            (app / "d/e/f").mkdir(parents=True)
            (app / "d/landing").write_bytes(b"fictional\n")
            (app / "d/e/f/up").symlink_to("../..")
            (app / "x").symlink_to("d/e/f/up/../../../landing")

        bundle, pin = self.packet(build)
        try:
            apply.install(bundle, pin, self.target, *self.ids)
        except ValueError:
            return
        real = Path(os.path.realpath(self.target / "app/x"))
        self.assertTrue(real.is_relative_to(self.target), f"app/x resolves to {real.relative_to(self.root)}")


class ProtectedAncestry(unittest.TestCase):
    @unittest.expectedFailure
    def test_replacement_graft_cannot_admit_an_unprotected_source(self):
        """EXPECTED_FAILURE: prepare.git runs Git without GIT_NO_REPLACE_OBJECTS, so a refs/replace graft in the projection repository makes a commit outside protected main pass approved_plan and its blobs enter the kit; it waits for a projection repository that holds refs/replace/* or info/grafts, which a default clone does not (a mirror clone, or a fetch of that namespace).
        EXPECTED_FAILURE_PATH: road/runner/device-install/prepare.py
        """
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory).resolve()
            identity = ("-c", "user.name=Fictional", "-c", "user.email=fixture@example.edu")
            prepare.git(repo, "init", "-q", "-b", "main")

            def commit(subject):
                prepare.git(repo, *identity, "commit", "--allow-empty", "-qm", subject)
                return prepare.git(repo, "rev-parse", "HEAD").decode().strip()

            base = commit("Fictional base")
            head = commit("Protected fictional head")
            prepare.git(repo, "checkout", "-qb", "unprotected", base)
            other = commit("Unprotected fictional source")
            plan = {"protected_head": head, "sources": dict.fromkeys(prepare.SOURCE_KEYS, head),
                    "runner_uid": 501, "launcher_sha256": "a" * 64, "bridge_sha256": "b" * 64,
                    "image": {"head_sha": head, "run_id": 1, "run_attempt": 1, "inner_sha256": "c" * 64}}
            plan["sources"]["input"] = other
            with self.assertRaises(subprocess.CalledProcessError):
                prepare.approved_plan(repo, plan)
            prepare.git(repo, *identity, "replace", "--graft", head, base, other)
            with self.assertRaises(subprocess.CalledProcessError):
                prepare.approved_plan(repo, plan)


if __name__ == "__main__":
    unittest.main()
