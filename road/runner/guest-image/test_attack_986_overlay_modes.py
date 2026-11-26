"""Attack on #986 (judge-986-300a76a): the image's top directories take their mode from the builder's umask.

Before the repair, `recipe.prepare` staged each root's overlay with modes inherited from the builder umask.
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
    def test_overlay_directories_that_land_on_system_directories_ignore_the_builder_umask(self):
        with tempfile.TemporaryDirectory() as scratch:
            checkout = Path(scratch) / "source"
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
            # Each of these directories is copied onto a system directory by build-root.sh.
            landing = {"guest": ("", "etc", "opt", "usr", "usr/local"), "workload": ("", "opt")}
            for mask in (0o022, 0o027, 0o077, 0o002):
                with self.subTest(umask=oct(mask)):
                    stage = Path(scratch) / f"stage-{mask:o}"
                    stage.mkdir(mode=0o700)
                    private = stage / "guest/opt/libration/seed"
                    private.mkdir(parents=True)
                    private.chmod(0o700)
                    previous = os.umask(mask)
                    try:
                        recipe.prepare(checkout, stage, pins)
                    finally:
                        os.umask(previous)
                    modes = {f"{kind}:/{name}": oct(stat.S_IMODE((stage / kind / name).stat().st_mode))
                             for kind, names in landing.items() for name in names}
                    self.assertEqual(modes, dict.fromkeys(modes, "0o755"))
                    # Only the directories used to install overlay files have an image mode.
                    self.assertEqual(stat.S_IMODE(stage.stat().st_mode), 0o700)
                    self.assertEqual(stat.S_IMODE(private.stat().st_mode), 0o700)
                    self.assertEqual(stat.S_IMODE((stage / "build").stat().st_mode), 0o777 & ~mask)
                    for kind in landing:
                        root = stage / kind
                        for path in root.rglob("*"):
                            if path == private:
                                continue
                            mode = 0o755 if path.is_dir() or path.name == "libration-boot-job" else 0o644
                            self.assertEqual(stat.S_IMODE(path.stat().st_mode), mode, path.relative_to(root))


if __name__ == "__main__":
    unittest.main()
