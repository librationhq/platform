"""Exercise mmdebstrap's parent-side transfers and target-only customization with fictional files."""

import hashlib
import io
import os
from pathlib import Path
import shlex
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import recipe


class PrivateHookTransfer(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="fictional operator's scratch ")
        self.addCleanup(scratch.cleanup)
        self.private = Path(scratch.name)
        self.stage = self.private / "stage"
        self.inputs = self.private / "inputs"
        self.inputs.mkdir(mode=0o700)
        for name in ("workload", "guest", "build", "seed"):
            (self.stage / name).mkdir(parents=True)
        for name in ("apt.sources", "python-prefix.tar.gz", "node-prefix.tar.gz", "wheelhouse.tar.gz",
                     "npm-cache.tar.gz", "postgres.arm64.json", "postgres.tar", "unlisted"):
            (self.inputs / name).write_text("fictional " + name)
        self.debs = {"docker-ce-cli": b"fictional CLI", "docker-ce": b"fictional daemon"}
        records = {}
        with tarfile.open(self.inputs / "apt-debs.tar.gz", "w:gz") as archive:
            for name, data in self.debs.items():
                member = tarfile.TarInfo(name + ".deb")
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))
                records[name] = {"version": "1", "filename": name + ".deb", "sha256": hashlib.sha256(data).hexdigest()}
        recipe.write_json(self.inputs / "apt-packages.json", records)
        for name in ("build/requirements.hash.txt", "seed/workload.tar", "seed/workload.json",
                     "guest/boot-job", "workload/driver", "unlisted"):
            (self.stage / name).write_text("fictional " + name)

    def test_only_verified_cli_is_staged_for_workload(self):
        cli = self.stage / "docker-ce-cli.deb"
        recipe.verify_apt_debs(self.inputs, dict.fromkeys(self.debs, "1"), cli)
        self.assertEqual(cli.read_bytes(), self.debs["docker-ce-cli"])
        self.assertFalse((self.stage / "docker-ce.deb").exists())

    def test_direct_script_invocation_stops_before_any_write(self):
        # Intercept the first mkdir in the baseline, without touching the actual /var/tmp.
        self.private.joinpath("mkdir").write_text('#!/bin/sh\nprintf "mkdir\\n" > "$ATTEMPT"\nexit 1\n')
        self.private.joinpath("mkdir").chmod(0o755)
        cases = (("invalid", "x"), ("guest", "1.0-arm64"), ("workload", "../x-arm64"), ())
        for index, args in enumerate(cases):
            with self.subTest(args=args):
                attempt = self.private / f"attempt-{index}"
                result = subprocess.run(["/bin/sh", recipe.HERE / "build-root.sh", *args],
                                        env={"PATH": str(self.private), "ATTEMPT": str(attempt)}, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(attempt.exists(), "direct hook attempted a write")

    def test_private_sources_stay_on_operator_side_for_both_roots(self):
        # The fixture shell runs from the target and sees only paths relative to it.
        (self.private / "build-root.sh").write_text('set -eu\nls -1 var/tmp/libration-transfer > received\n'
                                                   'printf "%s %s\\n" "$1" "$2" > invocation\n')
        (self.stage / "docker-ce-cli.deb").write_bytes(self.debs["docker-ce-cli"])
        # This stand-in observes inherited descriptors, then runs the fictional script
        # with only its path rebased into an ordinary temporary directory.
        chroot = self.private / "chroot"
        chroot.write_text(f"#!{sys.executable}\n" + """
import errno, os, sys
try:
    os.fstat(int(os.environ["MMDEBSTRAP_HOOKSOCK"]))
except OSError as error:
    if error.errno != errno.EBADF:
        raise
else:
    sys.exit("parent transfer socket reached target command")
root, args = sys.argv[1], sys.argv[2:]
script = args.index("/bin/sh") + 1
args[script] = root + args[script]
os.chdir(root)
os.execv(args[0], args)
""")
        chroot.chmod(0o755)
        shared = {"build-root.sh", "python-prefix.tar.gz"}
        for kind, wanted in (
            ("workload", shared | {"workload", "build", "docker-ce-cli.deb", "node-prefix.tar.gz",
                                   "wheelhouse.tar.gz", "npm-cache.tar.gz"}),
            ("guest", shared | {"guest", "workload.tar", "workload.json", "apt-debs.tar.gz",
                                "postgres.tar", "postgres.arm64.json"}),
        ):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as target:
                root = Path(target)
                (root / "var/tmp").mkdir(parents=True)
                # Model the signed package's ordered special hooks. Only its parent may open a
                # private source. Ordinary target-side commands must never name that directory.
                def mmdebstrap(*args):
                    self.assertEqual(args[-1], self.inputs / "apt.sources")
                    for arg in args:
                        if not str(arg).startswith("--customize-hook="):
                            continue
                        command = arg.split("=", 1)[1]
                        words = shlex.split(command)
                        if words[0] == "copy-in":
                            dest = root / words[-1].lstrip("/")
                            self.assertEqual((root / "var/tmp/libration-transfer").stat().st_mode & 0o777, 0o700)
                            for source in map(Path, words[1:-1]):
                                if source.is_dir():
                                    shutil.copytree(source, dest / source.name)
                                else:
                                    shutil.copy2(source, dest / source.name)
                        else:
                            self.assertFalse(any(str(self.private) in word for word in words),
                                             "mapped hook cannot traverse operator directory")
                            self.assertIn(words[0], ("mkdir", "rm", "/usr/bin/python3"))
                            parent, child = socket.socketpair()
                            with parent, child:
                                fd = child.fileno()
                                subprocess.run(["/bin/sh", "-c", command, "hook", root], check=True, pass_fds=(fd,),
                                               env={"PATH": str(self.private) + ":" + os.defpath,
                                                    "MMDEBSTRAP_HOOKSOCK": str(fd)})

                with patch.object(recipe, "HERE", self.private):
                    recipe.build_root(kind, self.stage, self.inputs, self.stage / (kind + ".tar"),
                                      {"kernel_release": "1.0-arm64"}, mmdebstrap)
                self.assertEqual(set((root / "received").read_text().splitlines()), wanted)
                self.assertEqual((root / "invocation").read_text(), kind + " 1.0-arm64\n")
                self.assertFalse((root / "var/tmp/libration-transfer").exists())
        self.assertEqual(self.private.stat().st_mode & 0o777, 0o700)


if __name__ == "__main__":
    unittest.main()
