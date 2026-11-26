"""Attack on #986 (judge-986-300a76a): the image's top directories take their mode from the builder's umask.

`recipe.prepare` stages each root's overlay with `Path.mkdir`, so the staged directories get 0777 & ~umask.
build-root.sh then installs the overlay with `cp -a --no-preserve=ownership "$transfer/$kind/." /`, which
keeps every source directory's mode, including that of the overlay's top directory, which becomes `/`. The
same applies to `/etc`, `/opt`, `/usr` and `/usr/local`. With GNU cp 9.11 and umask 027, `/` and `/etc` became
0750. Fictional data only; no network, no root.
"""
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

import recipe


class OverlayModes(unittest.TestCase):
    @unittest.expectedFailure
    def test_overlay_directories_that_land_on_system_directories_ignore_the_builder_umask(self):
        """EXPECTED_FAILURE: The protected builder runs recipe.prepare with a umask other than 0022.
        EXPECTED_FAILURE_PATH: road/runner/guest-image/recipe.py
        EXPECTED_FAILURE_PATH: road/runner/guest-image/build-root.sh
        EXPECTED_FAILURE_PATH: .github/workflows/runner-guest-image.yml
        """
        with tempfile.TemporaryDirectory() as scratch:
            checkout, stage = Path(scratch) / "source", Path(scratch) / "stage"
            checkout.mkdir()

            def git(*args):
                return subprocess.check_output(["git", "-C", checkout, *args], stderr=subprocess.PIPE, text=True).strip()

            git("init", "-b", "main")
            for name in recipe.RUNTIME_FILES:
                recipe.install_bytes(checkout, name, b"fictional runtime file\n")
            recipe.install_bytes(checkout, "road/requirements.txt", b"httpx==0.28.1 --hash=sha256:" + b"1" * 64 + b"\n")
            recipe.install_bytes(checkout, "web/package.json", b'{"name":"fictional"}')
            recipe.install_bytes(checkout, "web/package-lock.json", b'{"lockfileVersion":3}')
            git("add", "--all")
            git("-c", "user.name=Fictional Builder", "-c", "user.email=builder@example.edu", "-c",
                "commit.gpgsign=false", "commit", "-m", "Add fictional source inputs")
            head = git("rev-parse", "HEAD")
            pins = dict.fromkeys(("recipe_revision", "workload_revision", "dependency_revision", "wheel_lock_revision"), head)
            previous = os.umask(0o027)
            try:
                recipe.prepare(checkout, stage, pins)
            finally:
                os.umask(previous)
            # Each of these source directories is copied onto an existing directory of the image by build-root.sh.
            landing = {"guest": ("", "etc", "opt", "usr", "usr/local"), "workload": ("", "opt")}
            modes = {f"{kind}:/{name}": oct(stat.S_IMODE((stage / kind / name).stat().st_mode))
                     for kind, names in landing.items() for name in names}
            self.assertEqual(modes, dict.fromkeys(modes, "0o755"))


if __name__ == "__main__":
    unittest.main()
