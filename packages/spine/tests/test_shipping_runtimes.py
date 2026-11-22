"""The required product checks run on the runtimes named by the image."""
from pathlib import Path
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[3]
PRODUCT_JOBS = ("fast", "suite", "fixed")


class ShippingRuntimes(unittest.TestCase):
    def image_version(self, image):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        tags = re.findall(rf"^FROM +(?:--\S+ +)*{image}:(\d+(?:\.\d+)*)(?=[-@\s]|$)",
                          dockerfile, re.M | re.I)
        self.assertEqual(len(tags), 1, f"Dockerfile must name one versioned {image} base image")
        return tags[0]

    def test_each_product_job_uses_the_images_python_and_node(self):
        workflow = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        # Read the job blocks and setup steps by their indentation in checks.yml.
        blocks = re.split(r"^  ([\w-]+): *$", workflow.split("\njobs:\n", 1)[1], flags=re.M)
        jobs = dict(zip(blocks[1::2], blocks[2::2]))
        for image in ("python", "node"):
            version = self.image_version(image)
            for job in PRODUCT_JOBS:
                with self.subTest(job=job, runtime=image):
                    versions = []
                    for step in re.split(r"^      - ", jobs[job], flags=re.M)[1:]:
                        if re.search(rf"^(?:        )?uses: actions/setup-{image}@", step, re.M):
                            pin = re.search(rf"^          {image}-version: *(.*?) *(?:#.*)?$", step, re.M)
                            self.assertIsNotNone(pin, f"{job} must set {image}-version")
                            versions.append(pin[1].strip("'\x22"))
                    self.assertEqual(versions, [version], f"{job} must use the image's {image}")

    def test_the_package_floor_matches_the_images_python_minor(self):
        image_minor = ".".join(self.image_version("python").split(".")[:2])
        with (ROOT / "packages/spine/pyproject.toml").open("rb") as metadata:
            project = tomllib.load(metadata)["project"]
        self.assertEqual(project["requires-python"], f">={image_minor}")


if __name__ == "__main__":
    unittest.main()
