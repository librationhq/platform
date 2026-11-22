"""The dependency guard must reject a lock that cannot install the image's command."""
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from packages.spine.tests import test_health_seam as health


class RuntimeCommandDeclaration(unittest.TestCase):
    def test_omitting_the_server_from_the_declaration_and_install_fails_the_health_check(self):
        check = health.DockerfileDeclaration(
            "test_the_Dockerfiles_pins_MATCH_the_declared_dependencies")
        check.test_the_Dockerfiles_pins_MATCH_the_declared_dependencies()

        project_path = Path("packages/spine/pyproject.toml")
        lock_path = Path("packages/spine/requirements-runtime.txt")
        image = (health.REPO / "Dockerfile").read_text()
        project = (health.REPO / project_path).read_text()
        self.assertIn('CMD ["uvicorn",', image)
        project, removed = re.subn(r'^\s*"uvicorn==[^"\n]+",\n', '', project, flags=re.M)
        self.assertEqual(removed, 1)

        with tempfile.TemporaryDirectory() as temp:
            tree = Path(temp)
            (tree / project_path.parent).mkdir(parents=True)
            (tree / project_path).write_text(project)
            if (health.REPO / lock_path).exists():
                lock = (health.REPO / lock_path).read_text()
                revised, omitted = re.subn(
                    r'^uvicorn==[^\n]*(?:\n[ \t]+--hash=[^\n]*)*\n?', '', lock, flags=re.M)
                self.assertEqual(omitted, 1)
                self.assertNotIn("uvicorn==", revised)
                (tree / lock_path).write_text(revised)
            else:
                # The older image installed its direct requirements inline.
                image = "\n".join(line for line in image.splitlines()
                                  if '"uvicorn==' not in line) + "\n"
            (tree / "Dockerfile").write_text(image)
            with patch.object(health, "REPO", tree), self.assertRaises(AssertionError):
                check.test_the_Dockerfiles_pins_MATCH_the_declared_dependencies()
