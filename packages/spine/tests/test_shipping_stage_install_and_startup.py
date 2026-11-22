"""The image selected by the release build must install the lock and start the API."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from click.testing import CliRunner
from uvicorn.main import main as uvicorn_cli
from uvicorn.server import Server

from packages.spine.tests import test_health_seam as health


class ShippingStage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        package = Path("packages/spine")
        (self.root / package).mkdir(parents=True)
        for name in ("pyproject.toml", "requirements-runtime.txt"):
            shutil.copyfile(health.REPO / package / name, self.root / package / name)
        image = (health.REPO / "Dockerfile").read_text()
        self.python_base = next(line for line in image.splitlines() if line.startswith("FROM python:"))
        self.image = image.replace(self.python_base, self.python_base + " AS installed", 1)

    def check(self, image):
        (self.root / "Dockerfile").write_text(image)
        with patch.object(health, "REPO", self.root):
            checks = health.DockerfileDeclaration()
            checks.test_the_Dockerfiles_pins_MATCH_the_declared_dependencies()
            checks.test_the_THREE_commands_ride_ONE_image()

    def test_the_shipping_image_must_receive_the_runtime_install(self):
        install = next(line for line in self.image.splitlines() if line.startswith("RUN pip install"))

        def after_install(base):
            return self.image.replace(install, f"{install}\n\n{base}\nWORKDIR /app", 1)

        self.check(after_install("FROM installed"))
        # All remaining source copies and the API command go into a fresh Python stage.
        # The separately named dependency stage has no descendants in the final image.
        with self.assertRaises(AssertionError):
            self.check(after_install(self.python_base))

    def test_the_final_stages_api_command_must_serve(self):
        cmd = next(line for line in self.image.splitlines() if line.startswith("CMD "))
        self.check(self.image + f"\nFROM installed\n{cmd}\n")
        args = json.loads(cmd.removeprefix("CMD "))[:2] + ["--version"]
        with patch.object(Server, "run", autospec=True) as run:
            result = CliRunner().invoke(uvicorn_cli, args[1:])
        self.assertEqual(result.exit_code, 0, result.output)
        run.assert_not_called()
        # A diagnostic left as the final stage's override prints a version and exits.
        with self.assertRaises(AssertionError):
            self.check(self.image + f"\nFROM installed\nCMD {json.dumps(args)}\n")
