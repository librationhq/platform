"""Check the stage and logical instruction that supply the image's default command."""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from packages.spine.tests import test_health_seam as health


class ShippingCommand(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        package = Path("packages/spine")
        (self.root / package).mkdir(parents=True)
        for name in ("pyproject.toml", "requirements-runtime.txt"):
            shutil.copyfile(health.REPO / package / name, self.root / package / name)
        self.image = (health.REPO / "Dockerfile").read_text()
        self.cmd = 'CMD ["uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000"]'
        self.assertIn(self.cmd, self.image)

    def check(self, image):
        (self.root / "Dockerfile").write_text(image)
        with patch.object(health, "REPO", self.root):
            case = health.DockerfileDeclaration()
            case.test_the_Dockerfiles_pins_MATCH_the_declared_dependencies()
            case.test_the_THREE_commands_ride_ONE_image()

    def test_a_continued_exec_form_runs_the_same_api(self):
        # Docker joins the escaped newline before parsing the JSON argv.
        wrapped = self.cmd.replace(', "--host"', ', ' + chr(92) + '\n     "--host"')
        self.check(self.image.replace(self.cmd, wrapped))

    def test_the_build_stages_default_does_not_start_the_runtime_api(self):
        self.check(self.image)
        misplaced = self.image.replace(self.cmd, "").replace(
            "WORKDIR /web", "WORKDIR /web\n" + self.cmd, 1)
        with self.assertRaises(AssertionError):
            self.check(misplaced)
