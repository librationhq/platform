"""Attack on #1032 at bf12fed: leftovers of a second writer in the protected checkout pass the clean-builder check.

Fictional files and local Git only. As on the hosted builder after prefetch, the checkout is blobless and non-cone
sparse, it holds the approved inputs locally, and its origin is unavailable. The controls show that each new file or
edit alone is refused. The marked tests differ from a control by one leftover only, and both protected entries
still accept the checkout.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import provision_image
import recipe


class SecondWriterLeftovers(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        source, self.checkout, self.stage = root / "source", root / "builder", root / "stage"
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
        recipe.install_bytes(source, ".gitignore", b"__pycache__/\n")
        recipe.install_bytes(source, "road/runner/guest-image/fictional-step.sh", b"#!/bin/sh\necho fictional\n")
        self.git(source, "add", ".")
        approved = self.commit(source)
        selection = dict.fromkeys(("workload_revision", "dependency_revision", "wheel_lock_revision"), approved)
        selection.update(apt_snapshot="20261123T000000Z", docker_ce_version="29.5.0", containerd_version="2.4",
                         debian_key_fingerprint="A" * 40, docker_key_fingerprint="B" * 40)
        recipe.install_bytes(source, provision_image.SELECTION, json.dumps(selection).encode())
        self.git(source, "add", provision_image.SELECTION)
        self.revision = self.commit(source)
        self.pins = {**selection, "recipe_revision": self.revision}
        self.git(root, "clone", "-q", "--filter=blob:none", "--no-checkout", source.as_uri(), self.checkout)
        self.git(self.checkout, "config", "core.sparseCheckout", "true")
        self.git(self.checkout, "config", "core.sparseCheckoutCone", "false")
        (self.checkout / ".git/info/sparse-checkout").write_text("/road/runner/guest-image/\n")
        self.git(self.checkout, "checkout", "-q", "main")
        for name in (*recipe.RUNTIME_FILES, *recipe.DEPENDENCIES.values()):
            self.git(self.checkout, "show", f"{approved}:{name}")
        source.rename(root / "source-unavailable")
        self.folder = self.checkout / "road/runner/guest-image"
        # The untouched checkout passes both entries offline.
        provision_image.read_selection(self.checkout, self.revision)
        recipe.prepare(self.checkout, self.stage, self.pins)

    def git(self, directory, *args):
        return subprocess.run(["git", "-C", directory, *args], capture_output=True, check=True)

    def commit(self, directory):
        self.git(directory, "-c", "user.name=Fictional Builder", "-c", "user.email=builder@example.edu",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Fictional source")
        return self.git(directory, "rev-parse", "HEAD").stdout.decode().strip()

    def assert_refused(self):
        with self.assertRaisesRegex(ValueError, "protected builder must be clean"):
            provision_image.read_selection(self.checkout, self.revision)
        with self.assertRaisesRegex(ValueError, "protected builder must be clean"):
            recipe.prepare(self.checkout, self.stage, self.pins)

    def add_module(self):
        (self.folder / "fictional_unexpected.py").write_bytes(b"FICTIONAL = True\n")

    def edit_tracked(self):
        (self.folder / "fictional-step.sh").write_bytes(b"#!/bin/sh\necho changed by a second writer\n")

    def test_control_a_new_module_alone_is_refused(self):
        self.add_module()
        self.assert_refused()

    def test_control_a_tracked_edit_alone_is_refused(self):
        self.edit_tracked()
        self.assert_refused()

    @unittest.expectedFailure
    def test_an_untracked_ignore_file_in_the_builder_folder_does_not_hide_a_new_module(self):
        """A second writer adds a module and a .gitignore of `*`, which also ignores itself.

        EXPECTED_FAILURE: a second writer into the protected builder checkout before the build step (a workflow step, action or cache restore that writes into the workspace), or a claim that the clean-builder check defends against one
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        EXPECTED_FAILURE_PATH: .github/workflows/runner-guest-image.yml
        """
        self.add_module()
        (self.folder / ".gitignore").write_bytes(b"*\n")
        self.assert_refused()

    @unittest.expectedFailure
    def test_an_untracked_ignore_file_in_a_parent_folder_does_not_hide_a_new_module(self):
        """A second writer adds a module and an ignore rule for it in road/, which is outside the checked scope.

        EXPECTED_FAILURE: a second writer into the protected builder checkout before the build step (a workflow step, action or cache restore that writes into the workspace), or a claim that the clean-builder check defends against one
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        EXPECTED_FAILURE_PATH: .github/workflows/runner-guest-image.yml
        """
        self.add_module()
        (self.checkout / "road/.gitignore").write_bytes(b"/runner/guest-image/fictional_unexpected.py\n")
        self.assert_refused()

    @unittest.expectedFailure
    def test_an_assume_unchanged_bit_does_not_hide_a_tracked_edit(self):
        """A second writer marks a tracked builder file assume-unchanged in the index, then edits it.

        EXPECTED_FAILURE: a second writer into the protected builder checkout before the build step (a workflow step, action or cache restore that writes into the workspace), or a claim that the clean-builder check defends against one
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        EXPECTED_FAILURE_PATH: .github/workflows/runner-guest-image.yml
        """
        with patch.dict(os.environ, GIT_NO_LAZY_FETCH="1"):
            self.git(self.checkout, "update-index", "--assume-unchanged", "road/runner/guest-image/fictional-step.sh")
        self.edit_tracked()
        self.assert_refused()


if __name__ == "__main__":
    unittest.main()
