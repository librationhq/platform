"""Exercise the protected reader in a real blobless non-cone checkout, using only fictional files."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import provision_image
import recipe


class OfflineCheckout(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        source, self.checkout = root / "source", root / "builder"
        self.stage = root / "stage"
        # Only our local fictional repository can participate in setup.
        env = {"PATH": os.environ["PATH"], "HOME": str(root), "GIT_ALLOW_PROTOCOL": "file",
               "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_TERMINAL_PROMPT": "0"}
        self.enterContext(patch.dict(os.environ, env, clear=True))
        self.git(root, "init", "-q", "-b", "main", source)
        self.git(source, "config", "uploadpack.allowFilter", "true")
        for name in recipe.RUNTIME_FILES:
            recipe.install_bytes(source, name, b"fictional runtime data\n")
        lock = b"fictional==1 --hash=sha256:" + b"a" * 64 + b"\n"
        for name in recipe.DEPENDENCIES.values():
            recipe.install_bytes(source, name, lock if name.endswith(".txt") else b"{}\n")
        recipe.install_bytes(source, ".gitignore", b"*.fictional-root-output\n")
        recipe.install_bytes(source, "road/runner/guest-image/.gitignore", b"*.local-output\n")
        self.git(source, "add", ".")
        approved = self.commit(source)
        selection = dict.fromkeys(("workload_revision", "dependency_revision", "wheel_lock_revision"), approved)
        selection.update(apt_snapshot="20261123T000000Z", docker_ce_version="29.5.0",
                         containerd_version="2.4", debian_key_fingerprint="A" * 40, docker_key_fingerprint="B" * 40)
        recipe.install_bytes(source, provision_image.SELECTION, json.dumps(selection).encode())
        self.git(source, "add", provision_image.SELECTION)
        self.revision = self.commit(source)
        self.pins = {**selection, "recipe_revision": self.revision}
        self.git(root, "clone", "-q", "--filter=blob:none", "--no-checkout", source.as_uri(), self.checkout)
        self.git(self.checkout, "config", "core.sparseCheckout", "true")
        self.git(self.checkout, "config", "core.sparseCheckoutCone", "false")
        (self.checkout / ".git/info/sparse-checkout").write_text("/road/runner/guest-image/\n")
        self.git(self.checkout, "checkout", "-q", "main")
        for path in (*recipe.RUNTIME_FILES, *recipe.DEPENDENCIES.values()):
            self.git(self.checkout, "show", f"{approved}:{path}")
        self.git(self.checkout, "remote", "set-url", "origin", (root / "unavailable").as_uri())
        with patch.dict(os.environ, GIT_NO_LAZY_FETCH="1"):
            self.assertNotEqual(self.git(self.checkout, "cat-file", "-e", "HEAD:.gitignore", check=False).returncode, 0)

    def git(self, directory, *args, check=True):
        return subprocess.run(["git", "-C", directory, *args], capture_output=True, check=check)

    def commit(self, directory):
        self.git(directory, "-c", "user.name=Fictional Builder", "-c", "user.email=builder@example.edu",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Fictional source")
        return self.git(directory, "rev-parse", "HEAD").stdout.decode().strip()

    def test_offline_prepare_preserves_the_protected_projection(self):
        folder = self.checkout / "road/runner/guest-image"
        (folder / "generated.local-output").touch()
        (self.checkout / "unrelated-output").touch()
        provision_image.read_selection(self.checkout, self.revision)
        dependencies, _ = recipe.prepare(self.checkout, self.stage, self.pins)
        self.assertEqual(set(dependencies), set(recipe.DEPENDENCIES))
        # A caller's working index does not belong to the protected checkout.
        with patch.dict(os.environ, GIT_INDEX_FILE=str(self.stage / "unrelated-index")):
            provision_image.read_selection(self.checkout, self.revision)
            self.assertEqual(recipe.prepare(self.checkout, self.stage, self.pins)[0], dependencies)
        with self.assertRaisesRegex(ValueError, "recipe revision"):
            recipe.prepare(self.checkout, self.stage, {**self.pins, "recipe_revision": "1" * 40})

        self.git(self.checkout, "config", "status.showUntrackedFiles", "no")
        (self.checkout / ".git/info/exclude").write_text("ordinary-report\n")
        unexpected = folder / "ordinary-report"
        unexpected.touch()
        self.assert_dirty()
        unexpected.unlink()
        tracked = self.checkout / provision_image.SELECTION
        self.git(self.checkout, "config", "core.filemode", "false")
        mode = tracked.stat().st_mode & 0o777
        tracked.chmod(mode | 0o100)
        self.assert_dirty()
        tracked.chmod(mode)
        tracked.write_bytes(tracked.read_bytes() + b" ")
        self.assert_dirty()
        with patch.dict(os.environ, GIT_NO_LAZY_FETCH="1"):
            self.git(self.checkout, "add", provision_image.SELECTION)
        self.assert_dirty()
        tracked.unlink()
        self.assert_dirty()

    def assert_dirty(self):
        with self.assertRaisesRegex(ValueError, "clean|local changes"):
            recipe.prepare(self.checkout, self.stage, self.pins)
        with self.assertRaisesRegex(ValueError, "clean|local changes"):
            provision_image.read_selection(self.checkout, self.revision)
